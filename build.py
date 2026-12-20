import json
S="https://www.rodotejo.pt/"
U=S+"wp-content/uploads/"

lines=[
 ("Laranja","#d96a0b","Santarém – Lisboa",U+"rapida_linha_laranja.pdf",
  ["Lisboa (Campo Grande, Terminal 2)","Cartaxo","Santarém","Almeirim","Alpiarça","Chamusca"]),
 ("Vermelha","#c62f35","Rio Maior – Lisboa",U+"rapida_linha_vermelha.pdf",
  ["Lisboa (Campo Grande, Terminal 2)","Lisboa (Gare do Oriente, Cais 29)","Alcoentre","Vale de Judeus","Rio Maior"]),
 ("Verde","#23804a","Caldas da Rainha – Lisboa",U+"rapida_linha_verde.pdf",
  ["Lisboa (Campo Grande, Terminal 2)","Bombarral","Óbidos","Caldas da Rainha (Expoeste)","Caldas da Rainha (Terminal Rodoviário)"]),
 ("Azul","#1f6fb2","Peniche – Lourinhã – Lisboa",U+"rapida_linha_azul.pdf",
  ["Lisboa (Campo Grande, Terminal 2)","Carrasqueira","Marteleira","Lourinhã","Seixal","Praia da Areia Branca","Casal do Alto da Foz","Alto do Veríssimo","Geraldes","Peniche (Tribunal)","Peniche (Gare)"]),
]
closed="Encerrada"
def wk(h): return [("Dias úteis",h),("Sáb., dom. e feriados",closed)]
terms=[
 ("Abrantes","Terminal Rodoviário, Rua Vale do Aipo, 2200-392","968 692 113","móvel",wk("07h30–18h00")),
 ("Alcoentre","Rua Conselheiro Arouca, 2065-016","","",[("Bilheteira","Temporariamente encerrada")]),
 ("Almeirim","Posto de Turismo de Almeirim","243 333 200","fixa",wk("09h00–18h00")),
 ("Azambuja","Estrada N3, junto à estação da CP","243 333 200","fixa",wk("06h30–11h30 · 12h30–18h45")),
 ("Cartaxo","Largo Vasco da Gama, 31, 2070-048","243 333 200","",wk("06h30–18h00")),
 ("Fátima","Av. D. José Alves Correia da Silva, 2495-402","249 787 878","fixa",[("Dias úteis","06h45–21h00"),("Sáb., dom. e feriados","07h00–21h00")]),
 ("Ourém","Rua Dr. Agostinho Barroso Gonçalves, 2490-552","249 787 878","fixa",wk("08h00–12h00 · 13h00–17h00")),
 ("Rio Maior","Av. Dr. Mário Soares, 2040-413","243 996 003","fixa",wk("06h30–19h30")),
 ("Santarém","Av. do Brasil, 41 a 57, 2005-136","243 333 200","fixa",[("Segunda a quinta","06h00–20h00"),("Sexta","06h00–20h45"),("Sábado","08h30–12h30 · 15h30–19h30"),("Dom. e feriados","08h30–12h30 · 16h30–20h30")]),
 ("Sertã","Av. Padre Manuel Antunes, 4 e 6, 6100-601","","",wk("08h00–12h00 · 14h00–18h00")),
 ("Tomar","Av. Combatentes da Grande Guerra, 2300-533","924 450 001","móvel",wk("06h50–07h00 · 08h30–19h00")),
 ("Torres Novas","Rua do Nogueiral, 2350-413","249 810 704","fixa",[("Dias úteis","06h15–19h30"),("Sábado","07h45–12h00 · 13h45–17h15"),("Domingo","10h15–12h45 · 13h45–19h15")]),
]

def ext(u,t,c="link"): return f'<a class="{c}" href="{u}" target="_blank" rel="noopener">{t} ↗</a>'
def card(t,p,l=""): return f'<article class="card"><h3>{t}</h3><p>{p}</p>{l}</article>'
def faq(q,a): return f'<details><summary>{q}</summary><p>{a}</p></details>'

line_cards="".join(f'<article class="card line" style="--l:{c}"><span class="tag">Rápida {n}</span><h3>{r}</h3><p>{" · ".join(s)}</p><a class="link" href="#horarios/{n.lower()}">Ver linha</a></article>' for n,c,r,u,s in lines)

term_cards="".join(
 f'<article class="card term" data-n="{n}"><h3>{n}</h3><p>{a}</p><dl>'+"".join(f"<div><dt>{d}</dt><dd>{h}</dd></div>" for d,h in hs)+"</dl>"+
 (f'<p><a class="link" href="tel:+351{t.replace(" ","")}">{t}</a>{"<br><small>chamada para a rede "+k+" nacional</small>" if k else ""}</p>' if t else "")+"</article>"
 for n,a,t,k,hs in terms)



# Horários e preços lidos do PDF oficial de cada Rápida (ver nota no fim). Só entra aqui o que consta no PDF.
HOR={"Vermelha":dict(
 vig_h="13 de abril de 2026", vig_p="1 de janeiro de 2026", dias="Dias úteis",
 sentidos=[("Rio Maior → Lisboa",[("Rio Maior","06:50"),("Vale de Judeus","07:10"),("Alcoentre","07:15"),("Lisboa (Gare do Oriente)","08:00"),("Lisboa (Campo Grande)","08:15")]),
           ("Lisboa → Rio Maior",[("Lisboa (Campo Grande)","18:30"),("Lisboa (Gare do Oriente)","18:45"),("Alcoentre","19:30"),("Vale de Judeus","19:35"),("Rio Maior","19:55")])],
 precos=[("Rio Maior → Lisboa (Campo Grande)",["9,55","4,80","7,65","8,15","13,85","83,55","95,30"]),
         ("Alcoentre → Lisboa (Campo Grande)",["9,20","4,60","7,35","7,80","13,85","82,05","93,80"])],
 notas=["Horários sujeitos a alterações nos períodos de férias e épocas festivas.",
        "Meio bilhete: para crianças dos 4 aos 12 anos. Menores de 4 anos viajam grátis.",
        "O passe combinado permite usar também os serviços do Metro e da Carris em Lisboa (Coroa L).",
        "Preços no âmbito do PART, o Programa de Apoio à Redução Tarifária.",
        "O bilhete de ida e volta só existe para viagens com origem ou destino em Lisboa, e a volta tem de ser feita no mesmo dia.",
        "Preço promocional do bilhete de ida e volta até 31 de dezembro de 2026.",
        "Os preços estão sujeitos a alterações. Confirme a validade junto das bilheteiras.",
        "O bilhete (inteiro, meio, jovem, 3.ª idade e ida e volta) pode ser comprado a bordo ou nas bilheteiras da RodoLezíria."])}
PCOLS=["Inteiro","Meio","3.ª idade","Jovem","Ida e volta","Mensal normal","Mensal combinado"]
def hor_card(n,c,r,st):
    h=HOR[n]
    dirs="".join(f'<div><h4>{t}</h4><table class="hr"><tr><th>Paragem</th><th>Hora</th></tr>'+"".join(f"<tr><td>{p}</td><td>{x}</td></tr>" for p,x in rows)+"</table></div>" for t,rows in h["sentidos"])
    pr='<div class="scroll"><table><tr><th>Percurso</th>'+"".join(f"<th>{x}</th>" for x in PCOLS)+"</tr>"+"".join(f"<tr><th>{o}</th>"+"".join(f"<td>{v} €</td>" for v in vals)+"</tr>" for o,vals in h["precos"])+"</table></div>"
    nt="".join(f"<li>{x}</li>" for x in h["notas"])
    return (f'<article class="card line full" id="linha-{n.lower()}" tabindex="-1" style="--l:{c}"><span class="tag">Rápida {n}</span><h3>{r}</h3>'
      f'<p class="note">{h["dias"]}. Horário em vigor desde {h["vig_h"]}.</p><div class="hgrid">{dirs}</div>'
      f'<h4>Preços</h4><p class="note">Preços em vigor desde {h["vig_p"]}.</p>{pr}<ul class="notes">{nt}</ul></article>')

def route_svg():
    ys=[78,152,226,300]; x0,x1=128,446
    out=['<svg viewBox="0 0 500 360" role="img" aria-label="Esquema das quatro linhas Rápidas a partir de Lisboa">']
    for (n,c,r,u,st),y in zip(lines,ys):
        inter=st[1:]; k=len(inter)
        end=r.split("–")[-1].strip() if False else None
        term={"Laranja":"Chamusca","Vermelha":"Rio Maior","Verde":"Caldas da Rainha","Azul":"Peniche"}[n]
        pts=[x0+(x1-x0)*(i+1)/k for i in range(k)]
        d=f"M60 190 C 96 190 92 {y} {x0-16} {y} L {x1} {y}"
        g=f'<a class="rt" href="#horarios/{n.lower()}" aria-label="Rápida {n}, {k} paragens a partir de Lisboa, até {term}"><title>Rápida {n}</title>'
        g+=f'<path class="hitarea" d="{d}"/><path class="tk" pathLength="1" stroke="{c}" d="{d}"/>'
        for i,(px,name) in enumerate(zip(pts,inter)):
            cls="end" if i==k-1 else "dot"; rad=9 if i==k-1 else 6
            g+=f'<circle class="{cls}" cx="{px:.1f}" cy="{y}" r="{rad}" stroke="{c}"><title>{name}</title></circle>'
        g+=f'<text class="nm" x="{x0-16}" y="{y-20}">Rápida {n}</text><text x="{x1+14}" y="{y-20}" text-anchor="end">{term}</text></a>'
        out.append(g)
    out.append('<circle class="hub" cx="60" cy="190" r="15"/><text class="hubt" x="30" y="236">Lisboa</text></svg>')
    return "".join(out)

IC={"ticket":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16a1 1 0 0 1 1 1v3a2 2 0 0 0 0 4v3a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-3a2 2 0 0 0 0-4V7a1 1 0 0 1 1-1z"/><path d="M14 6v12" stroke-dasharray="2 2.5"/></svg>',
"pin":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
"bus":'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="3.5" width="16" height="13.5" rx="3"/><path d="M4 11h16M8 21v-4M16 21v-4"/><circle cx="8.5" cy="14" r=".7"/><circle cx="15.5" cy="14" r=".7"/></svg>',
"phone":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/></svg>'}
home=f'''
<div class="hero"><div class="wrap hero-grid"><div class="hero-main">
<h1>Para onde vai hoje?</h1>
<p class="lead">Ligações Rápidas a Lisboa, carreiras interurbanas e urbanas no centro do país.</p>
<form id="finder" class="finder">
<label>De<select id="from"></select></label>
<button type="button" id="swap" aria-label="Trocar origem e destino">⇄</button>
<label>Para<select id="to"></select></label>
<button class="btn">Ver ligação Rápida</button>
</form>
<div id="result" aria-live="polite"></div>
</div>
<figure class="routes">{route_svg()}<figcaption>Esquema das linhas Rápidas e das suas paragens, sem escala. Escolha uma linha para ver o detalhe.</figcaption></figure>
</div></div>
<div class="wrap">
<div class="quick">
<a href="#bilhetes"><i>{IC["ticket"]}</i><span><b>Bilhetes e passes</b><em>Tipos, descontos e cartões</em></span></a>
<a href="#terminais"><i>{IC["pin"]}</i><span><b>Bilheteiras</b><em>Moradas e horários</em></span></a>
<a href="#alugueres"><i>{IC["bus"]}</i><span><b>Alugar autocarro</b><em>Grupos, escolas e empresas</em></span></a>
<a href="#ajuda"><i>{IC["phone"]}</i><span><b>Apoio ao cliente</b><em>249 78 78 78 · 8h–21h</em></span></a>
</div>
<h2>Rápidas para Lisboa</h2><div class="grid">{line_cards}</div>
<h2>Notícias e avisos</h2><p><a class="link" href="#noticias">Ver todas as notícias</a></p>
<h2>Compre e carregue no telemóvel</h2>
<div class="band"><p>Na app <b>Moov-u</b> pode consultar horários, comprar bilhetes e carregar o passe mensal.</p>{ext("https://moov-u.pt/app.html","Conhecer a app","btn")}</div>
</div>'''

import unicodedata,re
def slug(l):
    n="".join(c for c in unicodedata.normalize("NFD",l) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+","_",n.lower()).strip("_")
def field(l,t="text",req=True,full=False):
    r=" required" if req else ""
    c=' class="full"' if full else ""
    nm=slug(l)
    ac={"nome":"name","nome_do_responsavel":"name","e_mail":"email","telefone":"tel","empresa":"organization"}.get(nm,"off")
    x=f'<textarea name="{nm}" rows=4 maxlength=2000 autocomplete="off"{r}></textarea>' if t=="area" else f'<input name="{nm}" type="{t}" autocomplete="{ac}"{r}{" maxlength=120" if t in ("text","email","tel") else ""}>'
    return f'<label{c}>{l}{" *" if req else ""}{x}</label>'
def select(l,o): return f'<label>{l} *<select name="{slug(l)}" required><option value="">Selecione…</option>'+"".join(f"<option>{v}</option>" for v in o)+"</select></label>"
def form(f,kind): return f'<form class="form" method="post" action="#" data-form="{kind}">{f}<div class="hp" aria-hidden="true"><label>Não preencher<input name="website" tabindex="-1" autocomplete="off"></label></div><label class="check full"><input type="checkbox" name="consentimento" required> Aceito o tratamento dos dados para resposta a este pedido (<a class="link" href="#privacidade">Política de privacidade</a>). *</label><button>Enviar</button><p class="msg full" role="status"></p></form>'
urb=[("Santarém",""),("Torres Novas",""),("Tomar",""),("Abrantes",""),("Cartaxo",""),("Fátima – Ourém",""),("Leiria","")]
DESC={"Santarém":"Rede urbana (Scalabus).","Torres Novas":"Rede urbana (TUT).","Tomar":"Rede urbana (TUT).","Abrantes":"Rede urbana (TUA).","Cartaxo":"Rede urbana (TUC).","Fátima – Ourém":"Rede urbana de Fátima-Ourém.","Leiria":"Rede urbana (Mobilis), operada pela Rodoviária do Lis."}
ucards="".join(card(n,DESC.get(n,"Rede urbana."),ext(u,"Site do serviço") if u else '<span class="soon">Horários a integrar</span>') for n,u in urb)
horarios=f"""<div class="wrap"><h1>Horários e linhas</h1>
<h2>Rápidas</h2><div class="grid">{"".join(hor_card(n,c,r,st) if n in HOR else f'<article class="card line" id="linha-{n.lower()}" tabindex="-1" style="--l:{c}"><span class="tag">Rápida {n}</span><h3>{r}</h3><ol class="stops">'+"".join(f"<li>{x}</li>" for x in st)+'</ol><span class="soon">Horários a integrar</span></article>' for n,c,r,u,st in lines)}</div>
<h2>Urbanas</h2><div class="grid">{ucards}</div>
<h2>Interurbanas</h2><p>Carreiras interurbanas em 18 concelhos: Abrantes, Almeirim, Alpiarça, Alvaiázere, Azambuja, Cartaxo, Chamusca, Constância, Ferreira do Zêzere, Golegã, Entroncamento, Mação, Rio Maior, Santarém, Sardoal, Tomar, Torres Novas e Vila Nova da Barquinha, e ligação ao Carregado (concelho de Alenquer). Para horários, ligue <a class="link" href="tel:+351249787878">249 78 78 78</a> (8h–21h, rede fixa nacional).</p>
<p class="note">Os horários podem mudar nas férias escolares e épocas festivas.</p></div>"""

zonas=[("Até 150 km","3,50 3,90 4,80 5,90 7,10 8,40 9,50 12,30"),("150–250 km","3,80 4,30 5,80 7,40 8,60 9,60 10,70 14,10"),("250–350 km","4,70 5,50 7,00 8,90 10,10 12,70 16,40 21,50"),("350–500 km","4,90 5,70 8,20 10,10 11,70 13,20 20,00 24,00"),("Mais de 500 km","6,20 6,80 9,60 11,70 13,50 15,50 22,00 26,00")]
cols=["Envelopes","0–1 kg","1–2 kg","2–5 kg","5–10 kg","10–15 kg","15–20 kg","20–25 kg"]
tab="<div class='scroll'><table><tr><th>Distância</th>"+"".join(f"<th>{c}</th>" for c in cols)+"</tr>"+"".join(f"<tr><th>{z}</th>"+"".join(f"<td>{p} €</td>" for p in v.split())+"</tr>" for z,v in zonas)+"</table></div>"
encomendas=f"""<div class="wrap"><h1>Despacho de encomendas</h1><p class="lead">Preços com IVA incluído. Máximo de 25 kg por volume.</p>{tab}
<p class="note">Disponível entre localidades com posto de venda com despachante, no envio e na receção.</p><a class="btn" href="#terminais">Ver terminais</a></div>"""

def acc(t,resumo,itens):
    li="".join(f"<li>{i}</li>" for i in itens)
    return f'<details class="card acc"><summary><h3>{t}</h3><p>{resumo}</p><span class="more">Ver condições</span></summary><ul>{li}</ul></details>'
B=[
("Bilhete simples","Uma viagem, para o percurso escolhido.",["Para clientes ocasionais.","Válido para uma só viagem, entre a origem e o destino comprados.","Compra-se a bordo ou nas bilheteiras dos terminais, exceto a de Lisboa.","O pagamento por Multibanco só é possível nos terminais."]),
("Meio bilhete","Crianças até aos 12 anos.",["Para crianças com 12 anos ou menos.","Menores de 4 anos viajam grátis, desde que não ocupem lugar.","Válido para uma viagem, no percurso comprado."]),
("Ida e volta","Ida e regresso no mesmo dia.",["Para clientes das carreiras interurbanas.","Ida e volta válidas no mesmo dia.","Rápidas Verde e Azul: não se aplica em viagens com origem ou destino Lisboa.","Rápidas Laranja e Vermelha: só se aplica em viagens com origem ou destino Lisboa."]),
("Cartão Jovem e Estudante","Bilhete com desconto nas Rápidas.",["Para quem apresenta o Cartão Jovem ou o Cartão de Estudante.","Só nas Rápidas e em percursos com origem ou destino Lisboa.","Válido para uma viagem, no percurso comprado."]),
("3.ª idade","Para quem tem 65 anos ou mais.",["Para pessoas com 65 anos ou mais.","Só nas Rápidas e em percursos com origem ou destino Lisboa.","Compra-se a bordo ou nas bilheteiras dos terminais, exceto a de Lisboa."]),
("Pré-comprados","Conjuntos de 6 ou 22 viagens.",["Pensados para quem viaja 2 a 3 vezes por semana.","Só nas Rápidas Verde e Azul.","Vendem-se apenas nas bilheteiras dos terminais, exceto a de Lisboa.","Podem ser carregados no cartão VIVA TEJO ou no VIVA Viagem.","Bilhetes comprados antes de uma revisão tarifária mantêm-se válidos 15 dias após a revisão."]),
]
P=[
("Passe mensal","Viagens ilimitadas entre dois locais.",["Para quem viaja entre a mesma origem e destino mais de 3 vezes por semana, num mês de calendário.","Viagens ilimitadas nesse percurso, e só nesse. O preço depende dos quilómetros da carreira.","Carrega-se nos terminais, de dia 21 do mês anterior a dia 20 do mês do passe (por exemplo, para fevereiro, de 21 de janeiro a 20 de fevereiro).","É obrigatório o cartão VIVA TEJO."]),
("Combinado com Lisboa","Rápida mais Metro e Carris.",["Para quem tem origem ou destino Lisboa, só nas Rápidas a Lisboa.","Permite usar também o Metro e a Carris, na Coroa L.","Carrega-se no cartão VIVA TEJO, nos terminais, de dia 21 a dia 20.","É obrigatório o cartão VIVA TEJO."]),
("VIA Azul & Verde","Livre-trânsito entre as duas Rápidas.",["Para utilizadores das Rápidas Azul e Verde.","Permite viajar nas duas linhas, qualquer que seja a origem ou o destino.","Carrega-se no cartão VIVA TEJO ou Lisboa VIVA, com o passe mensal normal ou combinado, nos terminais da Rodoviária do Oeste.","Carregamento de dia 21 a dia 20."]),
("Circula PT","Desconto de 50% ou 25% no passe mensal.",["Portaria n.º 322-A/2024, em vigor desde 1 de janeiro de 2025, para títulos mensais.","Escalão A, 50%: beneficiários do complemento solidário para idosos ou do rendimento social de inserção, e pessoas com incapacidade igual ou superior a 60% (com atestado multiusos).","Escalão B, 25%: reformados e pensionistas, beneficiários de certos apoios e agregados, quando os valores forem iguais ou inferiores a 1,2 IAS.","Validade de 12 meses. Com atestado multiusos vitalício, o desconto vale 5 anos.","Documentos: cartão de cidadão; declaração de rendimentos e nota de liquidação; declarações das entidades competentes; cópia do atestado multiusos, quando aplicável."]),
("Antigo Combatente e viúvas","Passe intermodal gratuito.",["Para antigos combatentes com cartão e viúvas ou viúvos de antigo combatente (Lei n.º 46/2020).","Pede-se na bilheteira de um terminal, com: requisição VIVA TEJO (se não tiver cartão), requerimento do Passe Antigo Combatente (do IMT), certidão de domicílio fiscal, cartão de antigo combatente e documento de identificação civil e fiscal.","Recarrega-se todos os meses nas bilheteiras, com a cópia do requerimento carimbada pela empresa e o cartão."]),
("Passe escolar","Comparticipação para alunos elegíveis.",["Para alunos da escolaridade obrigatória que vivam a mais de 3 km da escola (com refeitório) ou 4 km (sem refeitório).","Comparticipação de 100% no ensino básico e de 50% no secundário.","Requer-se na matrícula. A emissão do cartão e o carregamento são pedidos pela escola ou pelo município à Rodoviária do Tejo."]),
("Jovens estudantes","Passe gratuito no percurso casa-escola.",["Gratuito para jovens dos 4 aos 23 anos, no percurso casa-escola (Portaria n.º 7-A/2024, alterada pela 307-A/2024).","A adesão faz-se com o Requerimento de adesão à gratuitidade IMT.","Para condições e prazos, ligue 249 78 78 78."]),
]
C=[
("VIVA TEJO · 7 €","Cartão pessoal para passes e pré-comprados.",["Pessoal, usado só pelo titular, com até 4 títulos diferentes.","Pede-se num terminal (exceto Lisboa), com a requisição, um documento de identificação e uma fotografia recente a cores, tipo passe, com fundo liso.","Estudantes pagam 3,50 € (50%). A emissão demora até 10 dias úteis.","Carrega-se nos terminais, na app Moov-u ou, excecionalmente, a bordo.","Válido 6 anos. Garantia de 2 anos: se avariar sem dano visível, a troca é gratuita."]),
("VIVA Viagem · 1 €","Cartão para quem viaja ocasionalmente.",["Válido 1 ano a partir da compra.","Pode ser carregado várias vezes durante a validade.","Só guarda um tipo de título ocasional de cada vez.","Vende-se e carrega-se apenas nas bilheteiras. A máquina a bordo mostra as viagens restantes."]),
]
def grp(l): return '<div class="rows">'+"".join(acc(*x) for x in l)+'</div>'
bilhetes=f"""<div class="wrap"><h1>Bilhetes e passes</h1>
<p class="lead">Bilhete para viagens ocasionais, passe para quem viaja com regularidade. Toque num cartão para ver as condições.</p>
<div class="band"><p><b>Compre bilhetes e carregue o passe no telemóvel.</b><br>A app Moov-u permite comprar bilhetes e recarregar o passe.</p>{ext("https://moov-u.pt/app.html","Comprar na app Moov-u","btn")}</div>
<h2>Bilhetes</h2>{grp(B)}<h2>Passes</h2>{grp(P)}<h2>Cartões</h2>{grp(C)}
<p class="note">Para saber os preços, ligue 249 78 78 78 (8h–21h, rede fixa nacional) ou dirija-se a uma bilheteira.</p></div>"""

terminais=f'''<div class="wrap"><h1>Bilheteiras e terminais</h1>
<p class="lead">Terminais e bilheteiras da Rodoviária do Tejo, com morada, telefone e horário.</p>
<label class="search">Procurar localidade<input id="q" type="search" placeholder="Ex.: Santarém"></label>
<div class="grid">{term_cards}</div><p id="none" hidden>Nenhum terminal encontrado.</p></div>'''

alugueres=f'''<div class="wrap"><h1>Aluguer de autocarros com motorista</h1>
<p class="lead">Viagens nacionais e internacionais, ocasionais (uma só viagem) ou regulares.</p><div class="grid">
{card("Eventos","Despedidas de solteiro, casamentos, batizados, excursões religiosas ou culturais e piqueniques.")}
{card("Grupos","Viagens de turismo para grupos de amigos ou familiares.")}
{card("Escolas","Visitas de estudo, transporte casa-escola e viagens de finalistas.")}
{card("Empresas e associações","Empresas, associações e agências de viagens e turismo.")}
{card("Soluções à medida","Transporte para congressos, seminários, convenções e feiras, e transporte coletivo de crianças e jovens.")}
</div>
<h2>Contactos para orçamento</h2><div class="grid wide">
{card("Santarém",'<a class="link" href="mailto:alugueres.santarem@rodoleziria.pt">alugueres.santarem@rodoleziria.pt</a><br>Telefone 243 333 200')}
{card("Torres Novas",'<a class="link" href="mailto:alugueres.torresnovas@rmtejo.pt">alugueres.torresnovas@rmtejo.pt</a><br>Telefone 249 810 708')}
</div>
<h2>Pedir orçamento</h2>{form(field("Nome do responsável")+field("Empresa",req=False)+field("E-mail","email")+field("Telefone","tel")+field("Origem")+field("Destino")+field("Data de partida","date",False)+field("Hora de partida","time",False)+field("Data de regresso","date",False)+field("Hora de regresso","time",False)+field("N.º de pessoas","number",False)+field("Informações adicionais","area",False,True),"orcamento")}
<p class="note">RNAVT n.º 7883 · RNAAT n.º 737/2018</p></div>'''

hist=[("1860","Origem na empresa Claras, em Torres Novas."),("1975","Com 499 autocarros, é nacionalizada e passa para a Rodoviária Nacional."),("1991","Nasce a Rodoviária do Tejo, S.A., privatizada em 1993."),("2015","A Rodoviária do Oeste assume a atividade na zona Oeste."),("2016","Surge a Rodoviária do Lis."),("2021","Surgem a RMTejo e a RodoLezíria.")]
empresa='<div class="wrap"><h1>Uma história que começa em 1860</h1><ol class="time">'+"".join(f"<li><b>{a}</b><span>{t}</span></li>" for a,t in hist)+'</ol><h2>Trabalhar connosco</h2><p>Há oportunidades para motoristas, com apoio na obtenção da carta de categoria D e/ou CAM.</p><p>Requisitos preferenciais: carta de categoria D, CAM/CQM válido, certificado para transporte coletivo de crianças, experiência anterior e disponibilidade imediata. É exigida residência na zona.</p>'+'<p>Candidatura espontânea válida por um ano. Para informações, ligue <a class="link" href="tel:+351249787878">249 78 78 78</a>.</p>'+'</div>'

ajuda=f'''<div class="wrap"><h1>Apoio ao cliente</h1>
<div class="band"><p><b class="big">249 78 78 78</b><br>Todos os dias, 8h–21h · chamada para a rede fixa nacional</p><a class="btn" href="tel:+351249787878">Ligar</a></div>
<p>Sede: Rua do Nogueiral, Edifício Galinha, 2350-413 Torres Novas · 249 810 700 · <a class="link" href="mailto:rodotejo@rodotejo.pt">rodotejo@rodotejo.pt</a></p>
<h2>Perguntas frequentes</h2>
{faq("Onde compro um bilhete?","A bordo, nas bilheteiras ou na app Moov-u.")}
{faq("Posso pagar com Multibanco a bordo?","Não. O pagamento por Multibanco só é possível nos terminais.")}
{faq("Onde carrego o passe?","Nos terminais ou na app Moov-u.")}
{faq("Viajo em grupo nas Rápidas. O que faço?","Para 5 ou mais pessoas, escreva para rapidas@rodotejo.pt com pelo menos 2 dias de antecedência, indicando data, hora, percurso, número de pessoas e um telefone.")}
<h2>Sugestões e reclamações</h2><p>Indique data, hora, carreira e número do veículo, se se aplicar.</p>
{form(field("Nome")+field("Empresa",req=False)+field("E-mail","email")+field("Telefone","tel")+select("Tipo",["Sugestão","Reclamação"])+select("Assunto",["Horários","Condições das viaturas","Condições dos terminais","Atitudes e comportamentos","Outros"])+field("Se escolheu Outros, diga qual",req=False)+field("Descrição","area",True,True),"reclamacao")}
<p>{ext("https://www.livroreclamacoes.pt/","Livro de reclamações eletrónico")}</p>
<h2>Perdidos e achados</h2><p>Para uma resposta mais rápida, dirija-se a um terminal. Os pedidos feitos neste formulário são respondidos entre as 9h e as 18h.</p>
{form(field("Nome")+field("E-mail","email")+field("Telefone","tel")+field("Data da viagem","date")+field("Origem",req=False)+field("Destino",req=False)+field("Hora","time",False)+field("Descrição do objeto","area",True,True),"perdidos")}</div>'''

def tc(a): return "".join(card(t,p) for t,p in a)
noticias='<div class="wrap"><h1>Notícias e avisos</h1><div class="grid">'+tc([
("Suspensão de serviços · 11/11/2026","Alterações ao funcionamento dos transportes a 11 de novembro, por motivos de segurança."),
("Serviços RNE · 11/11/2026","Não será realizado nenhum serviço RNE nesse dia, por segurança de passageiros e motoristas."),
("Nova app Moov-u","Versão renovada para consultar horários, comprar bilhetes e carregar o passe."),
("Recrutamento de motoristas","Apoio na obtenção da carta de categoria D e/ou CAM, com contrato a tempo inteiro ou parcial.")])+'</div></div>'
condicoes='<div class="wrap"><h1>Condições de utilização</h1><p class="lead">Resumo das regras de viagem.</p><div class="grid">'+tc([
("Título de transporte","Valide o título à entrada e mantenha-o até ao fim da viagem. Quem não tiver título compra o bilhete ao motorista, a bordo, e deve apresentá-lo ao fiscal sempre que lhe for pedido."),
("Crianças","Menores de 4 anos viajam grátis, desde que não ocupem lugar. Dos 4 aos 12 anos pagam meio bilhete."),
("Bagagem","Pode levar gratuitamente bagagem pessoal até 20 kg, nos termos do art.º 12.º do Decreto-Lei n.º 9/2015, de 15 de janeiro. Bagagem fora destas condições está sujeita a tarifário próprio."),
("Carrinhos de bebé","Permitidos se a viatura tiver bagageira com espaço disponível. Peça autorização ao responsável da estação ou ao motorista antes de o colocar. A empresa não se responsabiliza por danos. O bebé tem de ser transportado ao colo, e não dentro do carrinho."),
("Animais de companhia","Só podem viajar acompanhados e com comprovativo de cumprimento dos requisitos sanitários. Não podem mostrar sinais de doença, agressividade ou falta de asseio, nem ocupar qualquer banco, e têm de ir em caixa própria. A entrada depende de bilhete e do critério do motorista."),
("Cães de assistência","Devem exibir o distintivo regulamentar em local visível. O passageiro deve comprovar o adestramento do cão e o seguro de responsabilidade civil sempre que lhe for pedido."),
("Bicicletas, trotinetas, pranchas e skates","Precisam de autorização expressa do condutor, que deve ser pedida ao responsável da estação ou ao motorista antes de colocar o artigo na bagageira. A empresa não se responsabiliza por danos, e o dono responde pelos que causar durante o transporte."),
("Comportamento a bordo","Não ponha os pés nos assentos nem os danifique. Reduza o ruído, incluindo música e conversas telefónicas. Não coma, não beba nem fume. Não deixe lixo. Não danifique paragens, viaturas, assentos, informação ou outros bens da empresa."),
("Fotografia e vídeo","Não é permitido filmar ou fotografar os serviços do operador ou os seus colaboradores em exercício de funções, nem publicar esse material, sem autorização explícita da empresa."),
("Objetos encontrados","Entregue-os ao motorista, que os deposita nas instalações da empresa para devolução ao proprietário.")])+'</div></div>'
faturas=f'''<div class="wrap"><h1>Faturas online</h1><p class="lead">Pedido de fatura de bilhetes. Os títulos da RNE não são tratados neste portal.</p>
<ol class="steps"><li>Tenha à mão o bilhete ou talão de compra.</li><li>Registe-se no portal, criando a conta com os dados pessoais e de faturação.</li><li>No separador "Pedido fatura", indique o local da compra, a data e hora e o número do título de transporte.</li><li>A fatura é enviada para o e-mail associado à sua conta.</li></ol>
<p>O pedido deve ser feito nos 5 dias úteis seguintes à compra. A informação pode só estar disponível no dia seguinte.</p>
{ext("https://faturasonline.rodotejo.pt/","Pedir fatura","btn")}
<p class="note">Faturas de títulos RNE: <a class="link" href="mailto:cliente@rne.pt">cliente@rne.pt</a></p></div>'''
def legal(t): return f'<div class="wrap"><h1>{t}</h1><p class="lead">Texto oficial a fornecer pela empresa.</p></div>'
about='<h2>Missão</h2><p>Aumentar a qualidade de vida das populações, através da prestação de serviços adequados às diferentes necessidades de deslocação, contribuindo para a preservação do equilíbrio ambiental.</p><h2>Valores</h2><div class="grid">'+tc([("O cliente em primeiro lugar","Tudo aquilo que fazemos deve ter por finalidade contribuir para a satisfação do cliente."),("Acreditar nas pessoas","Em ambiente estimulante e participativo acreditamos na capacidade, lealdade e dedicação de todos."),("Espírito empreendedor","Valorizamos a iniciativa, o assumir de responsabilidades, o saber motivar e delegar. Os bons e os maus resultados são sempre de uma equipa."),("Comunicação","Todos temos que saber falar e saber ouvir, pelo que é fundamental a existência de uma comunicação franca.")])+'</div><h2>Certificação</h2><p>Serviços urbanos, interurbanos, alugueres, expressos e internacionais.</p><div class="grid">'+tc([("ISO 9001:2015","Gestão da qualidade."),("ISO 14001:2015","Gestão ambiental."),("ISO 45001:2019","Gestão da saúde e segurança no trabalho.")])+'</div>'
empresa=empresa.replace('<h2>Trabalhar connosco</h2>',about+'<h2>Trabalhar connosco</h2>')

pages=[("inicio","Início",home),("horarios","Horários",horarios),("bilhetes","Bilhetes e passes",bilhetes),("terminais","Bilheteiras",terminais),("encomendas","Encomendas",encomendas),("alugueres","Alugueres",alugueres),("empresa","Empresa",empresa),("ajuda","Ajuda",ajuda)]
extra=[("noticias","Notícias",noticias),("condicoes","Condições de utilização",condicoes),("faturas","Faturas online",faturas),("privacidade","Política de privacidade",legal("Política de privacidade")),("cookies","Política de cookies",legal("Política de cookies"))]
nav="".join(f'<a href="#{i}">{t}</a>' for i,t,_ in pages)
body="".join(f'<section id="p-{i}" class="page">{h}</section>' for i,_,h in pages+extra)

css='''
:root{--navy:#21368b;--blue:#146eb2;--sun:#f9b934;--red:#ee4034;--bg:#f2f4f7;--paper:#fff;--ink:#0f1b2d;--mut:#55657a;--bd:#d9e0e8;
--l1:#d96a0b;--l2:#c62f35;--l3:#23804a;--l4:#1f6fb2;--stripe:linear-gradient(90deg,var(--l1) 0 25%,var(--l2) 25% 50%,var(--l3) 50% 75%,var(--l4) 75%)}
*{box-sizing:border-box;margin:0}
html{scroll-behavior:smooth}
body{font:17px/1.65 Inter,"Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;background:var(--bg);color:var(--ink);-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
.wrap{width:min(1180px,100% - 40px);margin:auto}
.page{display:none;padding-bottom:96px}.page.on{display:block}
p{max-width:72ch}
.top{background:var(--navy);color:#dfe5f7;font-size:14px}.top .wrap{padding:9px 0}.top a{color:#fff;font-weight:600}
header{background:var(--paper);position:relative}
header{border-bottom:1px solid var(--bd)}
header .wrap{display:flex;gap:20px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:14px 0}
.brand{display:block}.brand img{display:block;height:60px;width:auto}
nav{display:flex;gap:2px;overflow-x:auto;max-width:100%;scrollbar-width:none}nav::-webkit-scrollbar{display:none}
nav a{white-space:nowrap;padding:9px 13px;border-radius:6px;text-decoration:none;color:var(--ink);font-weight:500;font-size:16px}
nav a:hover{background:#e9eef6}nav a[aria-current]{background:var(--navy);color:#fff}
h1{font-size:clamp(2.1rem,4.6vw,3.4rem);line-height:1.06;letter-spacing:-.03em;font-weight:800;color:var(--navy);margin:48px 0 14px;max-width:20ch}
h2{font-size:1.55rem;line-height:1.2;letter-spacing:-.015em;font-weight:750;color:var(--navy);margin:60px 0 20px;display:flex;align-items:center;gap:16px}
h2::after{content:"";flex:1;height:1px;background:var(--bd)}
h3{font-size:1.06rem;line-height:1.3;font-weight:700;letter-spacing:-.005em}
.lead{font-size:1.2rem;line-height:1.55;color:var(--mut);margin-bottom:26px;max-width:58ch}
.link{color:var(--blue);font-weight:600;text-underline-offset:3px}.link:hover{color:var(--navy)}
.note{margin:22px 0;color:var(--mut);font-size:.9rem}
/* entrada */
.hero{background:var(--navy);color:#fff;padding:46px 0 96px;position:relative;overflow:hidden}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center}
.hero h1{color:#fff;margin:0 0 14px;font-size:clamp(2.4rem,5.4vw,4.2rem);max-width:12ch}
.hero .lead{color:#c9d3ee}
.finder{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:end;background:var(--paper);color:var(--ink);padding:20px;border-radius:10px;border-top:4px solid var(--sun)}
.finder .btn{grid-column:1/-1}
#swap{background:#eef2f7;color:var(--navy);width:48px;padding:0;font-size:20px}
#swap:hover{background:#e0e7f1}
#result>div{margin-top:14px;background:var(--paper);color:var(--ink);padding:16px 20px;border-radius:8px;border-left:6px solid var(--l,var(--sun))}
.routes{margin:0}.routes svg{display:block;width:100%;height:auto;overflow:visible}
.routes figcaption{font-size:.85rem;color:#a9b6dc;margin-top:12px}
.routes a{cursor:pointer}.routes a:focus-visible{outline:none}.routes a:focus-visible .tk{stroke-width:11}
.rt .hitarea{fill:none;stroke:transparent;stroke-width:40;pointer-events:stroke}
.rt .tk,.rt .dot,.rt .end,.rt text{pointer-events:none}
.rt .tk{fill:none;stroke-width:8;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0;transition:stroke-width .15s}
.rt:hover .tk{stroke-width:11}
.rt .dot{fill:var(--navy);stroke-width:3.5}.rt .end{fill:#fff;stroke-width:4}
.rt text{fill:#fff;font:600 17px/1 Inter,"Segoe UI",system-ui,sans-serif}.rt .nm{fill:#b9c5e8;font-weight:500;font-size:15px}
.hub{fill:#fff;stroke:var(--sun);stroke-width:5}.hubt{fill:#fff;font:800 20px Inter,"Segoe UI",system-ui,sans-serif}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes pop{from{opacity:0}to{opacity:1}}
.rt .tk{animation:draw 1.1s cubic-bezier(.3,.7,.2,1) both}.rt:nth-of-type(2) .tk{animation-delay:.12s}.rt:nth-of-type(3) .tk{animation-delay:.24s}.rt:nth-of-type(4) .tk{animation-delay:.36s}
.rt .dot,.rt .end,.rt text{animation:pop .5s ease-out .9s both}
/* atalhos */
.quick{display:grid;grid-template-columns:repeat(4,1fr);margin-top:-48px;position:relative;background:var(--paper);border:1px solid var(--bd);border-radius:10px;overflow:hidden}
.quick a{display:flex;gap:14px;align-items:flex-start;padding:22px 22px;text-decoration:none;color:var(--ink);border-left:1px solid var(--bd)}
.quick a:first-child{border-left:0}.quick a:hover{background:#f6f8fb}
.quick i{flex:none;width:44px;height:44px;border-radius:8px;background:var(--navy);color:#fff;display:grid;place-items:center}
.quick svg{width:24px;height:24px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.quick b{display:block;font-size:1.02rem;line-height:1.3}.quick em{display:block;font-style:normal;color:var(--mut);font-size:.9rem;line-height:1.4;margin-top:3px}
/* blocos */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.card{background:var(--paper);border:1px solid var(--bd);border-radius:8px;padding:22px;display:flex;flex-direction:column;gap:8px}.card[hidden]{display:none}
.card p{color:#2b3a4e}.card>.link{margin-top:auto}
.card p,.card a{overflow-wrap:anywhere}
.grid.wide{grid-template-columns:repeat(auto-fill,minmax(340px,1fr))}
.line{position:relative;padding-left:28px;overflow:hidden}.line::before{content:"";position:absolute;left:0;top:0;bottom:0;width:8px;background:var(--l)}
.tag{align-self:start;background:var(--l);color:#fff;border-radius:99px;padding:2px 13px;font-size:.85rem;font-weight:700}
.stops{list-style:none;padding:4px 0 4px 4px;margin:4px 0;border-left:3px solid var(--l);margin-left:5px}
.stops li{position:relative;padding:3px 0 3px 22px;font-size:.95rem}
.stops li::before{content:"";position:absolute;left:-9px;top:.78em;width:11px;height:11px;border-radius:50%;background:#fff;border:3px solid var(--l)}
.line.hit{box-shadow:0 0 0 3px var(--l),0 10px 30px #0f1b2d26;outline:none}
.line:focus{outline:none}
.soon{align-self:start;margin-top:auto;background:#eef1f5;border-radius:99px;padding:3px 13px;font-size:.82rem;color:var(--mut)}
.band{background:var(--navy);color:#fff;border-radius:10px;padding:26px 28px;display:flex;gap:20px;justify-content:space-between;align-items:center;flex-wrap:wrap;margin:0 0 20px;border-left:8px solid var(--sun)}
.band p{color:#dbe3f8}.band b{color:#fff}.big{font-size:2.2rem;line-height:1.1;letter-spacing:-.02em;color:#fff}
button,.btn{font:inherit;font-weight:700;cursor:pointer;border:0;border-radius:6px;min-height:48px;padding:0 22px;background:var(--sun);color:#1b1500;display:inline-flex;align-items:center;justify-content:center;text-decoration:none;transition:filter .15s}
button:hover,.btn:hover{filter:brightness(.94)}button:active,.btn:active{filter:brightness(.88)}
#finder .btn,.form button{background:var(--blue);color:#fff}
.chips{display:flex;flex-wrap:wrap;gap:10px}.chip{background:var(--paper);border:1px solid var(--bd);border-radius:6px;padding:10px 16px;text-decoration:none;color:var(--navy);font-weight:600}.chip:hover{border-color:var(--blue)}
/* listas de condições */
.rows{border-top:2px solid var(--navy)}
.acc{display:block;background:transparent;border:0;border-bottom:1px solid var(--bd);border-radius:0;padding:0}
.acc summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:minmax(190px,.9fr) 2fr auto;gap:8px 24px;align-items:baseline;padding:20px 8px}
.acc summary::-webkit-details-marker{display:none}.acc summary h3{margin:0}.acc summary p{color:var(--mut);margin:0}
.acc summary:hover{background:#eaeff5}
.more{color:var(--blue);font-weight:600;font-size:.92rem;white-space:nowrap}.more::after{content:"  +";font-weight:700}
.acc[open] .more::after{content:"  –"}.acc[open] summary{background:#e7edf5}
.acc ul{margin:0;padding:6px 8px 26px calc(8px + 1.4em);display:flex;flex-direction:column;gap:7px;max-width:78ch;background:#e7edf5}
.acc[open]{border-bottom-color:var(--navy)}
/* terminais */
dl div{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid #edf1f5;padding:5px 0}dt{font-size:.88rem;color:var(--mut)}dd{font-weight:600;text-align:right}
.search{display:block;max-width:380px;margin-bottom:26px}
/* campos */
label{font-size:.85rem;font-weight:600;color:#2b3a4e}
select,input,textarea{display:block;width:100%;height:48px;margin-top:5px;padding:0 13px;border:1px solid #b9c6d3;border-radius:6px;font:inherit;background:#fff;color:var(--ink)}
textarea{height:auto;padding:12px 13px}
select:focus,input:focus,textarea:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 3px #2e6fb833}
.form{display:grid;grid-template-columns:1fr 1fr;gap:16px;background:var(--paper);padding:26px;border-radius:8px;border:1px solid var(--bd);border-top:4px solid var(--blue)}
.full{grid-column:1/-1}.check{display:flex;gap:10px;align-items:flex-start;font-weight:500;font-size:.9rem}.check input{width:auto;height:auto;margin-top:4px;flex:none}
.form button{justify-self:start}.msg{margin:0;min-height:1.4em;font-weight:600;color:var(--navy)}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.steps{list-style:none;padding:0;counter-reset:s;display:grid;gap:12px;margin-bottom:22px}
.steps li{counter-increment:s;display:flex;gap:16px;align-items:flex-start;background:var(--paper);border:1px solid var(--bd);border-radius:8px;padding:16px 18px}
.steps li::before{content:counter(s);flex:none;width:30px;height:30px;border-radius:50%;background:var(--navy);color:#fff;display:grid;place-items:center;font-weight:700;font-size:.92rem}
.scroll{overflow-x:auto;background:var(--paper);border:1px solid var(--bd);border-radius:8px}
table{border-collapse:collapse;width:100%;white-space:nowrap}th,td{padding:13px 16px;border-bottom:1px solid var(--bd);text-align:left}
tr:first-child th{background:var(--navy);color:#fff;font-weight:600}tr:nth-child(even) td,tr:nth-child(even) th{background:#f7f9fb}tr:first-child th{background:var(--navy)!important}
th:first-child{position:sticky;left:0}
details{background:var(--paper);border:1px solid var(--bd);border-radius:8px;padding:16px 20px;margin-bottom:10px}summary{cursor:pointer;font-weight:600}details p{margin-top:10px;color:#2b3a4e}
.time{list-style:none;padding:0;margin:8px 0 0 7px;border-left:3px solid var(--bd)}
.time li{position:relative;padding:8px 0 22px 30px}.time li::before{content:"";position:absolute;left:-10px;top:15px;width:17px;height:17px;border-radius:50%;background:var(--paper);border:4px solid var(--blue)}
.time b{display:block;font-size:1.5rem;letter-spacing:-.02em;color:var(--navy);line-height:1.2}
footer{background:var(--navy);color:#c9d3ee;padding:44px 0 36px;font-size:.95rem;position:relative}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:32px}.cols div{display:flex;flex-direction:column;gap:7px}
.cols h4{color:#fff;font-size:1rem;margin-bottom:4px}footer a{color:#fff;text-underline-offset:3px}footer a:hover{color:var(--sun)}
.legal{display:flex;flex-wrap:wrap;gap:22px;border-top:1px solid #ffffff2e;margin-top:34px;padding-top:20px}
:focus-visible{outline:3px solid #e08a00;outline-offset:2px}
@media(max-width:960px){.hero-grid{grid-template-columns:1fr;gap:36px}.quick{grid-template-columns:1fr 1fr}.quick a:nth-child(3){border-left:0}.quick a:nth-child(n+3){border-top:1px solid var(--bd)}}
@media(max-width:720px){.finder{grid-template-columns:1fr}#swap{width:100%}.form{grid-template-columns:1fr}.hero{padding:30px 0 80px}.acc summary{grid-template-columns:1fr auto}.acc summary p{grid-column:1/-1;order:3}.grid.wide{grid-template-columns:1fr}h2{margin-top:48px}}
@media(max-width:520px){.quick{grid-template-columns:1fr}.quick a{border-left:0!important;border-top:1px solid var(--bd)}.quick a:first-child{border-top:0}.brand img{height:52px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.rt .tk,.rt .dot,.rt .end,.rt text{animation:none!important}}
.line.full{grid-column:1/-1}.line.full h4{margin:18px 0 6px;font-size:1rem;color:var(--navy)}
.hgrid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.hgrid>div{min-width:0}
table.hr{background:var(--paper);border:1px solid var(--bd);border-radius:8px;overflow:hidden}table.hr td:last-child,table.hr th:last-child{text-align:right;font-weight:700}
.notes{margin:14px 0 0;padding-left:1.2em;display:flex;flex-direction:column;gap:5px;font-size:.92rem;color:#2b3a4e}
@media(max-width:720px){.hgrid{grid-template-columns:1fr}}
'''

js='''
const L=__L__,$=s=>document.querySelector(s),A=$('#from'),B=$('#to');
const stops=[...new Set(L.flatMap(l=>l[4]))].sort((a,b)=>a.localeCompare(b,'pt'));
for(const s of stops){A.add(new Option(s));B.add(new Option(s))}
A.value='Santarém';B.value='Lisboa (Campo Grande, Terminal 2)';
$('#swap').onclick=()=>{[A.value,B.value]=[B.value,A.value];$('#result').innerHTML=''};
A.onchange=B.onchange=()=>$('#result').innerHTML='';
$('#finder').onsubmit=e=>{e.preventDefault();
 const m=A.value===B.value?[]:L.filter(l=>l[4].includes(A.value)&&l[4].includes(B.value));
 $('#result').innerHTML=m.length?m.map(l=>`<div style="--l:${l[1]}"><b>Rápida ${l[0]}</b> · ${l[2]}<br><a class="link" href="#horarios/${l[0].toLowerCase()}">Ver paragens da linha</a></div>`).join(''):
 `<div>${A.value===B.value?'Escolha uma origem e um destino diferentes.':'Não há uma Rápida direta nesta lista. Ligue 249 78 78 78 (8h–21h, rede fixa nacional).'}</div>`};
const n=s=>s.normalize('NFD').replace(/\\p{M}/gu,'').toLowerCase();
$('#q').oninput=e=>{let c=0;document.querySelectorAll('.term').forEach(t=>{t.hidden=!n(t.dataset.n).includes(n(e.target.value));c+=!t.hidden});$('#none').hidden=c>0};
const EP=document.querySelector('meta[name="form-endpoint"]').content;
document.querySelectorAll('.form').forEach(f=>f.onsubmit=async e=>{e.preventDefault();
 const m=f.querySelector('.msg'),btn=f.querySelector('button');
 if(!EP){m.textContent='Versão de demonstração: o envio ainda não está ligado. Nenhum dado foi enviado.';return}
 const d={formulario:f.dataset.form};new FormData(f).forEach((v,k)=>{d[k]=v});
 btn.disabled=true;m.textContent='A enviar…';
 const ac=new AbortController(),to=setTimeout(()=>ac.abort(),15000);
 try{const r=await fetch(EP,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d),credentials:'omit',cache:'no-store',redirect:'error',referrerPolicy:'no-referrer',signal:ac.signal});
  const j=await r.json().catch(()=>({}));
  if(r.ok){f.reset();m.textContent='Pedido enviado. Obrigado.'}
  else m.textContent=j.erro||'Não foi possível enviar. Tente novamente ou ligue 249 78 78 78.'}
 catch(_){m.textContent='Não foi possível enviar. Tente novamente ou ligue 249 78 78 78.'}
 clearTimeout(to);btn.disabled=false});
function go(){let h=location.hash.slice(1).split('/'),id=h[0]||'inicio';if(!document.getElementById('p-'+id))id='inicio';
 document.querySelectorAll('.page').forEach(p=>p.classList.toggle('on',p.id==='p-'+id));
 document.querySelectorAll('nav a').forEach(a=>a.hash==='#'+id?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
 document.querySelectorAll('.line.hit').forEach(e=>e.classList.remove('hit'));
 const t=id==='horarios'&&h[1]&&document.getElementById('linha-'+h[1]);
 if(t){t.classList.add('hit');t.scrollIntoView({block:'center'});t.focus({preventScroll:true})}else scrollTo(0,0)}
addEventListener('hashchange',go);go();
'''.replace("__L__",json.dumps([[l[0],l[1],l[2],"",l[4]] for l in lines],ensure_ascii=False))

import hashlib,base64
csp="default-src 'none'; script-src 'sha256-"+base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()+"'; style-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'; connect-src 'self'"
html=f'''<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="form-endpoint" content=""><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="{csp}"><title>Rodoviária do Tejo</title><style>{css}</style></head><body>
<div class="top"><div class="wrap">Linha de apoio <a href="tel:+351249787878">249 78 78 78</a> (chamada para a rede fixa nacional)</div></div><header><div class="wrap"><a class="brand" href="#inicio"><img src="data:image/png;base64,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" alt="Rodoviária do Tejo"></a><nav aria-label="Principal">{nav}</nav></div></header>
<main>{body}</main>
<footer><div class="wrap"><div class="cols">
<div><h4>Contactos</h4><a href="tel:+351249787878">249 78 78 78</a><small>8h–21h · rede fixa nacional</small><a href="mailto:rodotejo@rodotejo.pt">rodotejo@rodotejo.pt</a><span>Rua do Nogueiral, Edifício Galinha<br>2350-413 Torres Novas</span></div>
<div><h4>Serviços</h4><a href="#horarios">Horários e linhas</a><a href="#bilhetes">Bilhetes e passes</a><a href="#terminais">Bilheteiras</a><a href="#alugueres">Alugueres</a><a href="#encomendas">Encomendas</a></div>
<div><h4>Apoio</h4><a href="#ajuda">Perguntas, reclamações e perdidos</a><a href="#condicoes">Condições de utilização</a><a href="#faturas">Faturas online</a></div>
<div><h4>Empresa</h4><a href="#empresa">Quem somos</a><a href="#noticias">Notícias e avisos</a><a href="#empresa">Trabalhar connosco</a></div></div>
<div class="legal"><a href="https://www.livroreclamacoes.pt/" target="_blank" rel="noopener">Livro de reclamações ↗</a><a href="#privacidade">Privacidade</a><a href="#cookies">Cookies</a><span>© 2026 Rodoviária do Tejo</span></div></div></footer>
<script>{js}</script></body></html>'''
open("index.html","w",encoding="utf-8").write(html)
print(len(html))
