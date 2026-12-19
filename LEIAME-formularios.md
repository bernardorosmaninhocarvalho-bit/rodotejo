# Formulários do novo site: para onde vão as respostas

## Resposta curta
As respostas vão para um **servidor da própria empresa**, no mesmo domínio do site. Não passam pelo Google Forms nem por nenhum serviço de terceiros.

1. O cliente carrega em **Enviar**. A página envia os dados para `/api/formulario`, no próprio domínio.
2. O servidor **valida tudo** (campos obrigatórios, e-mail, telefone, datas, tamanhos). Não confia no que o navegador verificou.
3. O pedido fica **guardado**, um ficheiro por tipo, na pasta `dados/`: `orcamento.jsonl`, `reclamacao.jsonl`, `perdidos.jsonl`. Cada pedido tem número, data e hora, e o consentimento dado.
4. A **equipa responsável recebe um e-mail** de aviso. Cada tipo tem os seus próprios destinatários, por exemplo orçamentos para a equipa comercial e reclamações para o apoio ao cliente.
5. Para **analisar**, quem tiver o token de administração exporta um CSV (abre em Excel) com `GET /admin/export/<tipo>.csv`. O CSV neutraliza fórmulas (`=`, `+`, `-`, `@`).

Por que não Google Forms: os dados de clientes (nome, telefone, e-mail, queixas) iriam para uma empresa terceira, o que exige acordos de tratamento de dados (RGPD), obriga a abrir a política de segurança do site a um domínio externo e deixa a empresa sem controlo sobre onde ficam os dados.

## O que a empresa tem de decidir
- Quem recebe cada tipo de pedido (`MAIL_TO_ORCAMENTO`, `MAIL_TO_RECLAMACAO`, `MAIL_TO_PERDIDOS`) e quem responde ao cliente.
- A conta de e-mail de envio (SMTP) e o endereço de remetente.
- Se o e-mail leva os dados todos ou só o aviso (`MAIL_INCLUDE_DATA=0`). O e-mail é um canal menos seguro que o servidor, por isso, para reclamações, pode convir enviar só o aviso.
- Quanto tempo se guardam os dados, quem tem acesso e como se apagam a pedido do titular. Ficam registados nome, e-mail, telefone e o texto escrito, mas **não o IP**.
- Cópias de segurança da pasta `dados/` e HTTPS no alojamento.
- O texto da política de privacidade, que é um placeholder.
- O Livro de Reclamações continua a ser um canal legal à parte.

## Como pôr a funcionar
Node 18+, sem instalar nada. Com a página e o servidor na mesma pasta:

```
PUBLIC_ORIGIN=https://www.dominio-da-empresa.pt \
SMTP_HOST=smtp.empresa.pt SMTP_PORT=465 SMTP_SECURE=1 SMTP_USER=... SMTP_PASS=... \
MAIL_FROM=site@empresa.pt \
MAIL_TO_ORCAMENTO=comercial@empresa.pt MAIL_TO_RECLAMACAO=apoio@empresa.pt MAIL_TO_PERDIDOS=perdidos@empresa.pt \
ADMIN_TOKEN=<texto aleatório com 24+ caracteres> \
TRUST_PROXY=1 HSTS=1 \
node servidor-formularios.js
```
- Sem `SMTP_HOST` e `MAIL_FROM`, o servidor guarda os pedidos mas não envia e-mails.
- Sem `ADMIN_TOKEN`, a exportação CSV não existe (responde 404).
- Para demonstração local: `node servidor-formularios.js` e abrir http://127.0.0.1:3000. Se a página for aberta diretamente do ficheiro, os formulários ficam em modo de demonstração e não enviam nada.
- Uma lista completa das variáveis está no cabeçalho do ficheiro `servidor-formularios.js`.

## Medidas de segurança no servidor
- **Validação no servidor** com lista fechada de campos por formulário: só são aceites e guardados os campos previstos. Os limites de tamanho e o formato do e-mail, do telefone, das datas (incluindo datas inexistentes) e das horas são verificados. Os valores dos campos de escolha são verificados contra a lista permitida.
- **Anti-CSRF**: um envio só é aceite se vier da própria página (verifica `Origin` e `Sec-Fetch-Site`). Com `PUBLIC_ORIGIN` definido, só essa origem é aceite.
- **Injeção em e-mail e CSV**: nos campos de uma linha as quebras de linha viram espaço e os caracteres de controlo e de direção de texto são removidos. O assunto dos e-mails é fixo, sem texto do cliente. O corpo vai codificado. Os destinatários vêm só da configuração. O CSV protege contra fórmulas.
- **Tabelas sem protótipo**: um pedido com `"formulario":"constructor"` já não derruba o servidor, e é recusado (corrigi este erro na versão anterior, testado).
- **Limite de pedidos** por IP, limite global de e-mails por hora (`MAIL_MAX_PER_HOUR`), corpo máximo de 20 KB, tempos limite de ligação e de pedido.
- **Armadilha para robôs** (campo escondido).
- **Exportação**: token em comparação de tempo constante, sem token configurado o endereço não existe, tentativas falhadas limitadas por IP.
- **E-mail por SMTP com TLS obrigatório**: as credenciais nunca viajam sem TLS, e a validação do certificado do servidor está sempre ativa. Se o envio de e-mail falhar, o pedido já está guardado e o cliente recebe a confirmação na mesma.
- **Cabeçalhos HTTP**: CSP (a mesma da página, mais `frame-ancestors 'none'`), `nosniff`, `no-referrer`, `X-Frame-Options`, `Permissions-Policy`, COOP/CORP e, opcionalmente, HSTS.
- **Ficheiros**: a pasta `dados/` com permissões 700 e os ficheiros com 600. Os erros são registados sem dados do cliente, e o processo termina se houver uma falha grave (para o supervisor o reiniciar).

## O que foi testado
Testado aqui, em local: validação e recusas, anti-CSRF, injeção de linha nova, tentativa de fórmula no CSV, `constructor` e `__proto__`, pedido demasiado grande, tipo de conteúdo errado, limites de pedidos, token certo e errado, envio de e-mail com TLS direto (porta 465) e com STARTTLS (porta 587) contra um servidor de e-mail de teste, envio ponta a ponta a partir da própria página num navegador real.
**Não testado**: um servidor SMTP real da empresa, HTTPS e proxy reais, carga alta.

## Render (pré-publicação)
- Tipo: **Web Service**, ambiente Node. Comando de arranque: `npm start`.
- O servidor deteta o Render (variáveis `RENDER` e `PORT`) e ouve em todas as interfaces, confiando no proxy do Render. Verificação de saúde: `/healthz`.
- Variáveis no painel do Render (nunca no repositório): `HSTS=1`, `PUBLIC_ORIGIN=https://<endereço-do-render>`, mais as de e-mail e `ADMIN_TOKEN` quando forem definidas.
- A porta é dada pelo Render através de `PORT`, que o servidor já lê.
- O disco do Render é apagado a cada novo arranque, a menos que se junte um disco persistente. Sem ele, as respostas guardadas perdem-se.
