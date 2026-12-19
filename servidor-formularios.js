// Servidor de referência para o novo site da Rodoviária do Tejo.
// Sem dependências externas. Node 18+.   Uso:  node servidor-formularios.js
//
// O que faz
//   1. serve a página (com cabeçalhos de segurança e CSP também por cabeçalho HTTP);
//   2. recebe os 3 formulários (orçamento, reclamação/sugestão, perdidos e achados);
//   3. valida tudo no servidor, guarda cada pedido e avisa a equipa responsável por e-mail (SMTP com TLS);
//   4. permite exportar as respostas em CSV (protegido por token), para analisar em Excel.
//
// O que NÃO faz (a decidir com a empresa): HTTPS (feito pelo alojamento/proxy à frente),
// cópias de segurança, prazo de conservação dos dados, responder aos clientes.
//
// Variáveis de ambiente (todas opcionais, exceto onde dito)
//   PORT, HOST                       porta (3000) e interface (127.0.0.1)
//   HTML_FILE, DATA_DIR              ficheiro da página e pasta das respostas
//   PUBLIC_ORIGIN                    ex.: https://www.exemplo.pt  (origem aceite nos envios; recomendado em produção)
//   TRUST_PROXY=1                    se estiver atrás de um proxy que defina X-Forwarded-For
//   HSTS=1                           envia Strict-Transport-Security (só com HTTPS ativo)
//   RATE_MAX                         pedidos por IP em 10 minutos (5)
//   ADMIN_TOKEN                      (mín. 24 caracteres) ativa GET /admin/export/<formulario>.csv
//   SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_SECURE=1   (465 = TLS direto; outras portas = STARTTLS obrigatório)
//   MAIL_FROM                        remetente dos avisos
//   MAIL_TO_ORCAMENTO, MAIL_TO_RECLAMACAO, MAIL_TO_PERDIDOS     destinatários (separados por vírgula)
//   MAIL_INCLUDE_DATA=0              o e-mail traz só o aviso e o número do pedido, sem dados pessoais (por omissão traz tudo)
//   MAIL_MAX_PER_HOUR                limite global de avisos por hora (60); acima disso guarda mas não envia

'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const net = require('net');
const tls = require('tls');
const os = require('os');

const env = process.env;
const PORT = Number(env.PORT || 3000);
// Em alojamentos como o Render (que definem RENDER e PORT) tem de ouvir em todas as interfaces; em local, só em 127.0.0.1.
const HOSTED = Boolean(env.RENDER || env.PORT);
const HOST = env.HOST || (HOSTED ? '0.0.0.0' : '127.0.0.1');
const HTML_FILE = env.HTML_FILE || path.join(__dirname, 'index.html');
const DATA_DIR = env.DATA_DIR || path.join(__dirname, 'dados');
const PUBLIC_ORIGIN = env.PUBLIC_ORIGIN ? new URL(env.PUBLIC_ORIGIN).origin : '';
const TRUST_PROXY = env.TRUST_PROXY ? env.TRUST_PROXY === '1' : Boolean(env.RENDER);
const HSTS = env.HSTS === '1';
const MAX_BODY = 20 * 1024;
const RATE_MAX = Number(env.RATE_MAX || 5);
const RATE_WINDOW_MS = 10 * 60 * 1000;
const ADMIN_TOKEN = env.ADMIN_TOKEN && env.ADMIN_TOKEN.length >= 24 ? env.ADMIN_TOKEN : '';
if (env.ADMIN_TOKEN && !ADMIN_TOKEN) console.error('ADMIN_TOKEN ignorado: tem de ter pelo menos 24 caracteres.');
const MAIL_MAX_PER_HOUR = Number(env.MAIL_MAX_PER_HOUR || 60);
const MAIL_INCLUDE_DATA = env.MAIL_INCLUDE_DATA !== '0';

// ---------------------------------------------------------------- esquemas
// Tabelas sem protótipo: um nome como "constructor" ou "__proto__" não encontra nada.
const SCHEMAS = Object.assign(Object.create(null), {
  orcamento: {
    titulo: 'Pedido de orçamento',
    required: ['nome_do_responsavel', 'e_mail', 'telefone', 'origem', 'destino'],
    optional: ['empresa', 'data_de_partida', 'hora_de_partida', 'data_de_regresso', 'hora_de_regresso', 'n_de_pessoas', 'informacoes_adicionais'],
  },
  reclamacao: {
    titulo: 'Sugestão ou reclamação',
    required: ['nome', 'e_mail', 'telefone', 'tipo', 'assunto', 'descricao'],
    optional: ['empresa', 'se_escolheu_outros_diga_qual'],
    enums: {
      tipo: ['Sugestão', 'Reclamação'],
      assunto: ['Horários', 'Condições das viaturas', 'Condições dos terminais', 'Atitudes e comportamentos', 'Outros'],
    },
  },
  perdidos: {
    titulo: 'Perdidos e achados',
    required: ['nome', 'e_mail', 'telefone', 'data_da_viagem', 'descricao_do_objeto'],
    optional: ['origem', 'destino', 'hora'],
  },
});
const MAIL_TO_ENV = { orcamento: 'MAIL_TO_ORCAMENTO', reclamacao: 'MAIL_TO_RECLAMACAO', perdidos: 'MAIL_TO_PERDIDOS' };
const LONG = new Set(['informacoes_adicionais', 'descricao', 'descricao_do_objeto']);
const SAFE_EMAIL = /^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$/;
const RE = {
  telefone: /^\+?[0-9 ]{6,20}$/,
  data: /^\d{4}-\d{2}-\d{2}$/,
  hora: /^\d{2}:\d{2}$/,
  numero: /^\d{1,3}$/,
};
const DATE_FIELDS = new Set(['data_de_partida', 'data_de_regresso', 'data_da_viagem']);
const TIME_FIELDS = new Set(['hora_de_partida', 'hora_de_regresso', 'hora']);

function validDate(v) {
  if (!RE.data.test(v)) return false;
  const d = new Date(v + 'T00:00:00Z');
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0, 10) === v;
}
function validTime(v) {
  if (!RE.hora.test(v)) return false;
  const [h, m] = v.split(':').map(Number);
  return h < 24 && m < 60;
}

// Remove caracteres de controlo. Nos campos de uma linha, quebras de linha viram espaço
// (evita injeção em cabeçalhos de e-mail e em ficheiros CSV).
function clean(v, max, multiline) {
  let s = String(v).normalize('NFC').replace(/[^\P{Cc}\n\r\t]|\p{Cf}|\p{Zl}|\p{Zp}/gu, '');
  s = multiline ? s.replace(/\r\n?/g, '\n') : s.replace(/[\r\n\t]+/g, ' ');
  return s.trim().slice(0, max);
}

function validate(body) {
  const name = body && body.formulario;
  const schema = typeof name === 'string' ? SCHEMAS[name] : undefined;
  if (!schema) return { erro: 'Pedido inválido.' };
  if (body.consentimento !== 'on') return { erro: 'É necessário aceitar o tratamento dos dados.' };
  const out = {};
  for (const k of [...schema.required, ...schema.optional]) {
    const raw = body[k];
    const req = schema.required.includes(k);
    if (raw === undefined || raw === null || raw === '') {
      if (req) return { erro: 'Preencha todos os campos obrigatórios.' };
      continue;
    }
    if (typeof raw !== 'string') return { erro: 'Pedido inválido.' };
    const v = clean(raw, LONG.has(k) ? 2000 : 120, LONG.has(k));
    if (!v) { if (req) return { erro: 'Preencha todos os campos obrigatórios.' }; continue; }
    if (k === 'e_mail' && !SAFE_EMAIL.test(v)) return { erro: 'O e-mail não parece válido.' };
    if (k === 'telefone' && !RE.telefone.test(v)) return { erro: 'O telefone não parece válido.' };
    if (DATE_FIELDS.has(k) && !validDate(v)) return { erro: 'Data inválida.' };
    if (TIME_FIELDS.has(k) && !validTime(v)) return { erro: 'Hora inválida.' };
    if (k === 'n_de_pessoas' && !RE.numero.test(v)) return { erro: 'Número de pessoas inválido.' };
    if (schema.enums && schema.enums[k] && !schema.enums[k].includes(v)) return { erro: 'Pedido inválido.' };
    out[k] = v;
  }
  return { dados: out, formulario: name };
}

// ---------------------------------------------------------------- utilitários HTTP
const SEC = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'X-Frame-Options': 'DENY',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Resource-Policy': 'same-origin',
  'X-Permitted-Cross-Domain-Policies': 'none',
};
if (HSTS) SEC['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains';

function send(res, status, obj, extra) {
  const data = JSON.stringify(obj);
  res.writeHead(status, {
    ...SEC,
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(data),
    'Cache-Control': 'no-store',
    ...extra,
  });
  res.end(data);
}

function clientIp(req) {
  if (TRUST_PROXY) {
    const xff = String(req.headers['x-forwarded-for'] || '').split(',').pop().trim(); // o último valor é o que o nosso proxy acrescentou
    if (xff) return xff;
  }
  return req.socket.remoteAddress || 'desconhecido';
}

function limiter(max, windowMs) {
  const hits = new Map();
  return (ip) => {
    const now = Date.now();
    if (hits.size > 5000) for (const [k, v] of hits) if (!v.some((t) => now - t < windowMs)) hits.delete(k);
    if (hits.size > 20000) hits.clear();
    const list = (hits.get(ip) || []).filter((t) => now - t < windowMs);
    list.push(now);
    hits.set(ip, list);
    return list.length > max;
  };
}
const formLimited = limiter(RATE_MAX, RATE_WINDOW_MS);
const adminLimited = limiter(10, RATE_WINDOW_MS);

// Defesa contra CSRF: o envio tem de vir da nossa própria página.
function sameOrigin(req) {
  const site = req.headers['sec-fetch-site'];
  if (site && site !== 'same-origin') return false;
  const origin = req.headers.origin;
  if (!origin) return false;
  if (PUBLIC_ORIGIN) return origin === PUBLIC_ORIGIN;
  try { return new URL(origin).host === req.headers.host; } catch (_) { return false; }
}

// ---------------------------------------------------------------- guardar
fs.mkdirSync(DATA_DIR, { recursive: true, mode: 0o700 });
const fileOf = (f) => path.join(DATA_DIR, `${f}.jsonl`);

// ---------------------------------------------------------------- e-mail (SMTP com TLS, sem dependências)
const smtpCfg = {
  host: env.SMTP_HOST || '',
  port: Number(env.SMTP_PORT || (env.SMTP_SECURE === '1' ? 465 : 587)),
  user: env.SMTP_USER || '',
  pass: env.SMTP_PASS || '',
  implicit: env.SMTP_SECURE === '1' || Number(env.SMTP_PORT) === 465,
  from: env.MAIL_FROM || '',
};
function addrList(v) { return String(v || '').split(',').map((s) => s.trim()).filter(Boolean); }
const MAIL_TO = Object.assign(Object.create(null), {});
for (const [f, e] of Object.entries(MAIL_TO_ENV)) {
  const l = addrList(env[e]);
  const bad = l.filter((a) => !SAFE_EMAIL.test(a));
  if (bad.length) console.error(`${e}: endereço inválido ignorado (${bad.join(', ')})`);
  MAIL_TO[f] = l.filter((a) => SAFE_EMAIL.test(a));
}
const MAIL_ON = Boolean(smtpCfg.host && SAFE_EMAIL.test(smtpCfg.from));

function lineReader(sock) {
  let buf = ''; let error = null; const waiters = [];
  const take = () => {
    const lines = buf.split('\r\n');
    for (let i = 0; i < lines.length - 1; i++) {
      if (/^\d{3}( |$)/.test(lines[i])) {
        const resp = lines.slice(0, i + 1);
        buf = lines.slice(i + 1).join('\r\n');
        return { code: Number(resp[0].slice(0, 3)), text: resp.join('\n') };
      }
    }
    return null;
  };
  const flush = () => { let m; while (waiters.length && (m = take())) waiters.shift().res(m); };
  const fail = (e) => { error = error || e; while (waiters.length) waiters.shift().rej(error); };
  const onData = (d) => { buf += d; if (buf.length > 65536) return fail(new Error('resposta SMTP demasiado grande')); flush(); };
  const onErr = (e) => fail(e);
  const onClose = () => fail(new Error('ligação SMTP fechada'));
  sock.setEncoding('utf8');
  sock.on('data', onData); sock.on('error', onErr); sock.on('close', onClose);
  return {
    next: () => new Promise((res, rej) => { if (error) return rej(error); waiters.push({ res, rej }); flush(); }),
    detach: () => { sock.off('data', onData); sock.off('error', onErr); sock.off('close', onClose); },
  };
}

const b64 = (s) => Buffer.from(s, 'utf8').toString('base64');
const wrap76 = (s) => s.replace(/(.{76})/g, '$1\r\n');
function buildMessage({ from, to, subject, text, replyTo }) {
  const h = [
    `From: ${from}`,
    `To: ${to.join(', ')}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`,
    `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@${from.split('@')[1]}>`,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=utf-8',
    'Content-Transfer-Encoding: base64',
    'Auto-Submitted: auto-generated',
  ];
  if (replyTo && SAFE_EMAIL.test(replyTo)) h.push(`Reply-To: ${replyTo}`);
  return h.join('\r\n') + '\r\n\r\n' + wrap76(b64(text)) + '\r\n';
}

async function smtpSend(msg) {
  const { host, port, user, pass, implicit, from } = smtpCfg;
  const deadline = setTimeout(() => sock && sock.destroy(new Error('SMTP: tempo esgotado')), 20000);
  let sock = implicit ? tls.connect({ host, port, servername: host }) : net.connect({ host, port });
  try {
    let rd = lineReader(sock);
    const expect = async (ok, label) => {
      const r = await rd.next();
      if (!ok.includes(r.code)) throw new Error(`SMTP ${label}: ${r.text.slice(0, 120)}`);
      return r;
    };
    const cmd = async (line, ok, label) => { sock.write(line + '\r\n'); return expect(ok, label); };
    await expect([220], 'saudação');
    const me = (os.hostname().replace(/[^A-Za-z0-9.-]/g, '') || 'localhost');
    await cmd(`EHLO ${me}`, [250], 'EHLO');
    if (!implicit) {
      await cmd('STARTTLS', [220], 'STARTTLS');
      rd.detach();
      sock.removeAllListeners('data');
      sock = tls.connect({ socket: sock, servername: host });
      await new Promise((res, rej) => { sock.once('secureConnect', res); sock.once('error', rej); });
      rd = lineReader(sock);
      await cmd(`EHLO ${me}`, [250], 'EHLO');
    }
    if (user) await cmd(`AUTH PLAIN ${b64(`\0${user}\0${pass}`)}`, [235], 'AUTH');
    await cmd(`MAIL FROM:<${from}>`, [250], 'MAIL FROM');
    for (const t of msg.to) await cmd(`RCPT TO:<${t}>`, [250, 251], 'RCPT TO');
    await cmd('DATA', [354], 'DATA');
    const raw = buildMessage({ from, ...msg }).replace(/\r\n\./g, '\r\n..').replace(/^\./, '..');
    await cmd(raw + '.', [250], 'fim da mensagem');
    try { sock.write('QUIT\r\n'); } catch (_) { /* ignorar */ }
  } finally {
    clearTimeout(deadline);
    sock.destroy();
  }
}

let mailWindow = [];
async function notify(registo) {
  if (!MAIL_ON) return;
  const to = MAIL_TO[registo.formulario] || [];
  if (!to.length) return;
  const now = Date.now();
  mailWindow = mailWindow.filter((t) => now - t < 3600000);
  if (mailWindow.length >= MAIL_MAX_PER_HOUR) { console.error('Limite de avisos por hora atingido; pedido guardado sem aviso.'); return; }
  mailWindow.push(now);
  const schema = SCHEMAS[registo.formulario];
  let text = `${schema.titulo} recebido pelo site.\nNúmero: ${registo.id}\nData: ${registo.recebido_em}\n`;
  if (MAIL_INCLUDE_DATA) {
    text += '\n' + Object.entries(registo.dados).map(([k, v]) => `${k}: ${v}`).join('\n') + '\n';
  } else {
    text += '\nOs dados estão guardados no servidor.\n';
  }
  try {
    await smtpSend({ to, subject: `Site: ${schema.titulo}`, text, replyTo: MAIL_INCLUDE_DATA ? registo.dados.e_mail : undefined });
  } catch (e) {
    console.error('Falha ao enviar o aviso por e-mail (o pedido ficou guardado):', e.message);
  }
}

// ---------------------------------------------------------------- pedidos
function handlePost(req, res) {
  if (!sameOrigin(req)) return send(res, 403, { erro: 'Pedido não autorizado.' });
  if (!/^application\/json\b/i.test(req.headers['content-type'] || '')) return send(res, 415, { erro: 'Pedido inválido.' });
  if (formLimited(clientIp(req))) return send(res, 429, { erro: 'Demasiados pedidos. Tente mais tarde ou ligue 249 78 78 78.' }, { 'Retry-After': '600' });
  if (Number(req.headers['content-length'] || 0) > MAX_BODY) return send(res, 413, { erro: 'Pedido demasiado grande.' }, { Connection: 'close' });
  let size = 0; const chunks = []; let aborted = false;
  req.on('data', (c) => {
    if (aborted) return;
    size += c.length;
    if (size > MAX_BODY) { aborted = true; send(res, 413, { erro: 'Pedido demasiado grande.' }, { Connection: 'close' }); req.destroy(); return; }
    chunks.push(c);
  });
  req.on('error', () => { aborted = true; });
  req.on('end', () => {
    if (aborted) return;
    try {
      let body;
      try { body = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch (_) { return send(res, 400, { erro: 'Pedido inválido.' }); }
      if (!body || typeof body !== 'object' || Array.isArray(body)) return send(res, 400, { erro: 'Pedido inválido.' });
      // Armadilha para robôs: campo escondido; se vier preenchido, finge sucesso e não guarda.
      if (typeof body.website === 'string' && body.website !== '') return send(res, 201, { ok: true });
      const r = validate(body);
      if (r.erro) return send(res, 400, { erro: r.erro });
      const registo = { id: crypto.randomUUID(), recebido_em: new Date().toISOString(), formulario: r.formulario, consentimento: true, dados: r.dados };
      fs.appendFile(fileOf(r.formulario), JSON.stringify(registo) + '\n', { mode: 0o600 }, (err) => {
        if (err) { console.error('Erro ao guardar um pedido.'); return send(res, 500, { erro: 'Não foi possível enviar. Ligue 249 78 78 78.' }); }
        send(res, 201, { ok: true, id: registo.id });
        notify(registo); // depois de responder: um e-mail lento não atrasa o cliente
      });
    } catch (e) {
      console.error('Erro inesperado num pedido:', e.message);
      if (!res.headersSent) send(res, 500, { erro: 'Não foi possível enviar. Ligue 249 78 78 78.' });
    }
  });
}

const csvCell = (v) => {
  let s = v === undefined || v === null ? '' : String(v);
  if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; // neutraliza fórmulas no Excel/Calc
  return '"' + s.replace(/"/g, '""') + '"';
};

function handleExport(req, res, form) {
  const auth = String(req.headers.authorization || '');
  const given = Buffer.from(auth.startsWith('Bearer ') ? auth.slice(7) : '');
  const want = Buffer.from(ADMIN_TOKEN);
  const ok = given.length === want.length && crypto.timingSafeEqual(given, want);
  if (adminLimited(clientIp(req)) && !ok) return send(res, 429, { erro: 'Demasiadas tentativas.' });
  if (!ok) return send(res, 401, { erro: 'Não autorizado.' }, { 'WWW-Authenticate': 'Bearer' });
  const schema = SCHEMAS[form];
  if (!schema) return send(res, 404, { erro: 'Não encontrado.' });
  fs.readFile(fileOf(form), 'utf8', (err, txt) => {
    if (err && err.code !== 'ENOENT') return send(res, 500, { erro: 'Erro.' });
    const cols = [...schema.required, ...schema.optional];
    const rows = [['id', 'recebido_em', ...cols].map(csvCell).join(',')];
    for (const line of (txt || '').split('\n')) {
      if (!line) continue;
      try { const r = JSON.parse(line); rows.push([r.id, r.recebido_em, ...cols.map((c) => r.dados && r.dados[c])].map(csvCell).join(',')); } catch (_) { /* linha inválida ignorada */ }
    }
    const data = '﻿' + rows.join('\r\n') + '\r\n';
    res.writeHead(200, { ...SEC, 'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': `attachment; filename="${form}.csv"`, 'Cache-Control': 'no-store', 'Content-Length': Buffer.byteLength(data) });
    res.end(data);
  });
}

function servePage(req, res) {
  fs.readFile(HTML_FILE, 'utf8', (err, html) => {
    if (err) { res.writeHead(500, { ...SEC, 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('Erro.'); }
    const page = html.replace('<meta name="form-endpoint" content="">', '<meta name="form-endpoint" content="/api/formulario">');
    // A mesma política da página, também por cabeçalho (permite frame-ancestors, que a meta não suporta).
    const m = /<meta http-equiv="Content-Security-Policy" content="([^"]+)"/.exec(html);
    const csp = m ? `${m[1]}; frame-ancestors 'none'` : "default-src 'none'; frame-ancestors 'none'";
    res.writeHead(200, { ...SEC, 'Content-Security-Policy': csp, 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-cache' });
    res.end(req.method === 'HEAD' ? undefined : page);
  });
}

const server = http.createServer((req, res) => {
  try {
    const url = (req.url || '/').split('?')[0];
    if (url === '/api/formulario') {
      if (req.method !== 'POST') return send(res, 405, { erro: 'Método não permitido.' }, { Allow: 'POST' });
      return handlePost(req, res);
    }
    const ex = /^\/admin\/export\/([a-z]+)\.csv$/.exec(url);
    if (ex && ADMIN_TOKEN) {
      if (req.method !== 'GET') return send(res, 405, { erro: 'Método não permitido.' }, { Allow: 'GET' });
      return handleExport(req, res, ex[1]);
    }
    if (url === '/healthz' && (req.method === 'GET' || req.method === 'HEAD')) { res.writeHead(200, { ...SEC, 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }); return res.end(req.method === 'HEAD' ? undefined : 'ok'); }
    if (url === '/' && (req.method === 'GET' || req.method === 'HEAD')) return servePage(req, res);
    res.writeHead(404, { ...SEC, 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Não encontrado.');
  } catch (e) {
    console.error('Erro inesperado:', e.message);
    if (!res.headersSent) { res.writeHead(500, SEC); }
    res.end();
  }
});
server.headersTimeout = 10000;
server.requestTimeout = 15000;
server.keepAliveTimeout = 5000;
server.maxHeadersCount = 50;
server.maxRequestsPerSocket = 100;
server.on('clientError', (_e, socket) => { if (socket.writable) socket.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n'); });

process.on('uncaughtException', (e) => { console.error('Erro fatal:', e.message); process.exit(1); });
process.on('unhandledRejection', (e) => { console.error('Promessa rejeitada:', e && e.message); });
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => server.close(() => process.exit(0)));

server.listen(PORT, HOST, () => {
  console.log(`A servir em http://${HOST}:${PORT}`);
  console.log(`Aviso por e-mail: ${MAIL_ON ? 'ativo' : 'desligado (falta SMTP_HOST / MAIL_FROM)'} · exportação CSV: ${ADMIN_TOKEN ? 'ativa' : 'desligada'}`);
});
