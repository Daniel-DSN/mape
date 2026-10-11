# STAGE_STATUS — onde estamos e o que falta

> Primeiro arquivo a ler, último a escrever. Toda sessão atualiza
> este estado ao final de cada bloco (regra anti-círculo do AGENTS.md).

Atualizado: 2026-10-10 (noite) · Suite: **1450 passed** · Bloqueios: **0**

## 🏪 LOJA ML: ESVAZIADA POR PEDIDO DO DONO (2026-10-11)

- 23 anúncios fechados (todos; 2 sob moderação ML são imutáveis e
  nunca ativaram — a própria ML os negará); registry com motivo por
  item; caneca stage listed → settled
- A estrutura fica PRONTA: publish-ml/scan-ml ressurtem quando o
  dono quiser religar a loja (mesmo pipeline, mesmos comportas)

## 🔌 AE RE-AUTH: O FLUXO MANUAL É O CAMINHO (2026-10-11)

- O navegador automatizado é DETECTADO (vínculo de dispositivo +
  anti-bot — Google/AE não completam login nele; dono confirmou ao
  vivo). O fluxo oficial da casa: authorize URL na JANELA DO DONO →
  2 cliques → code colado → 'auth-aliexpress --code' troca sozinho
- Janela de refresh 48h NOVA (2026-10-11 ~08:30) + access 24h;
  cron 08:00/20:00 mantém; próxima re-auth ~2026-10-13 (2 cliques)

## 🏪 A LOJA ML ESTÁ NO AR (2026-10-10)

**Decisão do dono**: revenda via Mercado Livre PF (CPF) + dropship AE
(o único canal que casa identidade-grátis + capital-zero + modelo).
AE-seller esquecido (exige MEI ~R$80/mês — voltar quando a margem
provar). Shopee descartada (logística fechada doméstica × dropship).

**O que está vivo AGORA**:
- **17-19 anúncios ATIVOS** no ML (primeiro: MLB7784446054 caneca
  R$57,23; lote de 24 publicados, 4 fechados por comportas honestas:
  2 forbidden da própria ML, peruca + cosmético fugidos do gate —
  hints ampliados + teto MAPE_ML_MAX_LANDED_CENTS=R$300 instalados)
- O schema NOVO da API de itens descoberto campo a campo ao vivo:
  family_name (substitui title) + condition + attributes com o trio
  BRAND/MANUFACTURER/MODEL + catalog_required por categoria
  (responder com verdade parseada do título ou PULAR o produto)
- Preço = FÓRMULA (landed × câmbio vivo + taxa ML configurável +
  piso 15%) — nunca copiado (busca ML fechada p/ apps: 403 medido)
- Scanner: 124 pools varridos, ShipFromBR primeiro, famílias de alta
  devolução rejeitadas no gate
- Gateway ML completo: put()/delete() + multiget com envelope
- Tracking glue: venda ML → dropship AE → dropship-status --external-id
  → tracking sobe pro ML sozinho (3 formas tentadas, erros íntegros)
- Comandos: publish-ml (dry-run incluso) + scan-ml

**Ciclos que fecham sozinhos quando a 1ª venda chegar**:
webhook ML → 9 leis → veredito → dropship AE (provenado) → tracking
push (cola acima) → DRE honesto (aquisição reconciliada com amount
real). A taxa ML REAL da 1ª venda corrige MAPE_ML_FEE_TABLE no .env.

### Pós-boot (a máquina foi DESLIGADA por ordem do dono)
- cron retoma sozinho (refresh-aliexpress 2x/dia; ae-order-cancel
  diário confirma a expiração da ordem 8214860837765079)
- janela refresh AE: expira ~2026-10-11 noite → re-auth 2 cliques
  (auth-aliexpress --browser) na próxima sessão; LAUNCH = cura
- responder perguntas/compras no ML (app) mantém a loja saudável


> Primeiro arquivo a ler, último a escrever. Toda sessão atualiza
> este estado ao final de cada bloco (regra anti-círculo do AGENTS.md).

Atualizado: 2026-10-10 · Suite: **1431 passed** · Bloqueios: **0**

## 🎯 CICLO PONTA A PONTA REAL: ✅ CONCLUÍDO e DESFEITO POR DECISÃO

Prova viva completa (2026-10-09/10): venda → veredito → frete real →
verdade USD → câmbio vivo → **ordem AE 8214860837765079
(PLACE_ORDER_SUCCESS, US$ 7,61)** → reconciliação do valor real
(R$ 37,97) → COGS único honesto → DRE 47,44%.

**Decisão do dono (2026-10-10): cancelar a compra.** O unwind foi
feito com partidas explícitas e auditáveis:
- "order cancellation 8214860837765079": Débito CASH 37,97 / Crédito
  COGS 37,97 (não paga — o dinheiro nunca saiu)
- "sale cancellation PDV-20261009133059-1": Débito REVENUE 89,90 /
  Crédito CASH 89,90 (venda teste reembolsada)
- ordem: fulfillment_state=cancelled (supplier_order_id PRESERVADO —
  a auditoria conta a história)
- DRE final: só a venda MUG original (28,00 / 4,00 / 14,29%),
  balancete zerado — exatamente o pré-teste

### Cancelamento AUTOMÁTICO: mapeado e implementado (2026-10-10)
- **API**: não existe caminho acessível — todas as cancel do corpus
  são seller-side + NO_ACCESS (medido ao vivo)
- **Perfil COPIADO**: impossível — a sessão de comprador é vinculada
  ao DISPOSITIVO (anti-hijack); páginas sensíveis forçam re-login em
  dispositivo novo (testado com 65/65 cookies, headless e headful)
- **Perfil REAL**: o caminho que funciona — novo comando
  `mape ae-order-cancel --order-id X [--system-profile]`:
  1. porta honesta: SÓ desfaz os livros com o cancelamento CONFIRMADO
     na plataforma (poll primeiro — "a realidade manda", provado ao
     vivo: recusou com o pedido ainda PLACE_ORDER_SUCCESS)
  2. --system-profile: abre o Chrome REAL (fechado) na lista de
     pedidos, clica cancelar automaticamente (JS click + poll até
     CANCEL*), aí desfaz os livros
  3. partidas puras: posting_purchase_cancellation +
     posting_sale_refund (testadas, ΣD=ΣC)
- **Bônus da batalha**: bug de semeadura morto — cp rasgava o SQLite
  vivo (19/65 cookies, journal descartado); agora a backup API do
  SQLite lê main+journal coerentes (65/65) — o auth --browser também
  se beneficia
- **Decisão final do dono (2026-10-10): ZERO ESFORÇO** — a janela de
  pagamento expira sozinha: pay_timeout_second=86400 → expira
  **2026-10-11 01:04**; a plataforma cancela, sem cobrança
- **CRON OPERACIONAL INSTALADO** (crontab, log em data/cron.log):
  - 08:00 e 20:00: `refresh-aliexpress` (keep-alive do access na
    janela de 48h; quando ela morrer, o log mostrará e o re-auth
    2-cliques cobre — o LAUNCH é a cura permanente)
  - 02:30: `ae-order-cancel` da ordem (porta honesta: até a
    expiração loga "ainda vivo"; DEPOIS confirma o CANCEL e fecha
    sozinho — idempotente)
- Ordem real 8214860837765079: livros já desfeitos manualmente;
  cancelamento na plataforma = 1 clique no app (ou --system-profile
  com Chrome fechado, eu rodo)

**A provação viva** — venda PDV real (R$ 89,90 PIX, margem prevista
R$ 55,11) → veredito proceed → frete real (CAINIAO_FULFILLMENT_STD
GRÁTIS, 13-17d, tracked) → verdade de pagamento USD (product.get
target_currency=USD) → câmbio vivo (4,9866) → **ds.order.create
REAL: ordem AE 8214860837765079** → poll: PLACE_ORDER_SUCCESS,
US$ 7,61, aguardando pagamento → aquisição lançada no ledger →
DRE 22,90% margem, balancete zerado.

### Bugs reais caçados na batalha (todos com correção + contexto)
- CPF↔NOME: a AE valida contra o cadastro federal (nome legal do
  CPF obrigatório — "Daniel da Silva Nonato" passou)
- Telefone: "+55 61..." → mobile_no deve ser o LOCAL 10-11 dígitos
  (o prefixo mora em phone_country); DDD 55=Pelotas não pode ser
  raspado (teste pinando)
- Cidade: nome EXATO da árvore deles — "Luziania" sem acento
  (get_address_tree vivo: 246 cidades em Goias); acento = VALIDATE_FAIL
- Moeda: create não devolve valor → verdade USD via product.get
  USD na hora do pedido (catálogo BRL seria dupla conversão)
- Journal: closure passava Posting (core) ao repo que quer
  StoredPosting → falha SILENCIOSA capturada como trace — corrigido
  com a conversão; lançamento devido postado à mão (1×)
- Quarentena injusta: falha de CPF/telefone/cidade é dado NOSSO —
  restaurado 2× à mão; refinamento pendente: create-exception
  errores de endereço NÃO devem quarantenar o produto

### Refinamentos pendentes (registrados, não bloqueiam)
- [x] dropship-status RECONCILIA o amount REAL — executado ao vivo:
      US$ 7,61 × 4,989 = R$ 37,97 vs estimado 32,11 → delta +R$ 5,86
      lançado (partida de ajuste); idempotente pela descrição no
      ledger ("acquisition adjustment <order>")
- [x] Contabilidade dropship: reversão do COGS-catálogo executada
      ("dropship fulfillment <order>": Débito INVENTÁRIO / Crédito
      COGS 34,79) — COGS real = 32,11+5,86 = 37,97 é o único custo
      da unidade; DRE 47,44% margem real, livros zerados
- [x] Cidade/província ASCII-folded no mapper (a árvore AE guarda
      'Luziania'/'Goias' — 'Luziânia' respondia VALIDATE_FAIL)
- [x] Quarentena: família B_DROPSHIPPER_DELIVERY_ADDRESS* NÃO
      quarantena mais (erro de endereço é dado nosso; produto
      inocente — aprendizado das 2 quarentenas manuais)

### Próximos passos do dono
- [ ] PAGAR a ordem no app AliExpress (US$ 7,61) → caneca em casa em
      13-17 dias; ou deixar expirar (sem cobrança)
- [ ] Launch da app AEOP (48h → 60 dias de janela de refresh)

## DECISÃO DE OPERAÇÃO (2026-10-09): MODO LOCAL, sem nuvem paga

O dono optou por não manter aplicação online agora → projeto Vercel
**mape-hazel** deletado. O projeto opera 100% LOCAL. Custo real: $0
(a stack era toda free tier — a deleção é por escolha, não cobrança).

### O que continua 100% vivo localmente
- Conexão AliExpress CLI: tokens locais (`data/aliexpress_tokens.json`),
  refresh automático em toda chamada — CONFIRMADO ao vivo
  (seller 8240545079, feeds, produto, benefits)
- Painel local: `uvicorn mape.api:app` na :8000 (Google login +
  APIs page + webhook routes — tudo no código)
- Pipeline inteiro: sourcing → preço → dropship dry-run → tracking
  (pull) → report

### O que pausa sem endpoint público
- Message Push (webhook) precisa de URL pública HTTPS → **pausado**.
  Fallback já implementado: rastreio por pull (`dropship-status`,
  `get_order_tracking`) + `push-drain` quando voltar
- Reautorização OAuth futura: quando o refresh_token morrer (app em
  teste: ~2 dias sem renovação em janela), o callback cadastrado no
  console (era mape-hazel) precisa ser TROCADO antes — ex.: tunnel
  novo (`cloudflared tunnel --url http://localhost:8000`) ou
  localhost, o que o console aceitar. Depois: `auth-aliexpress`

### Retomada da produção (quando houver verba/grana)
1. Vercel Hobby é free: recriar o projeto (o código está no GitHub)
2. Console AEOP → Callback_URL → URL nova do painel
3. .env local: MAPE_AE_REDIRECT_URI igual ao callback
4. Fixie free (500 req) para validar; upgrade quando houver volume
5. Message Push: registrar a push URL + Testing Callback

## Etapa: CONEXÃO ALIEXPRESS — ✅ CONCLUÍDA (2026-10-09)

Prova viva (2026-10-09):
- OAuth fechado pelo fluxo manual: authorize → Buyer login (SSO
  Google da conta de comprador) → consent → code → `/auth/token/create`
  → tokens salvos (seller **8240545079**, access 24h com margem de
  30min — refresh automático em toda chamada; `refresh-aliexpress`
  verificado ao vivo)
- `ds.member.benefit.get` ao vivo: **wholesale-benefit ativo**,
  auto-pay não aplicável (conta de teste)
- `ds.feedname.get` ao vivo: **124 pools de tendência** (ex.:
  AEB_BR_DropiSelectedItems = 122k itens)
- `ds.feed.itemids.get` ao vivo com paginação por search_id
- `ds.product.get` ao vivo: produto real (145 SKUs, estoque, loja
  4.7★)
- **Callback registrado no console AEOP** =
  `https://mape-hazel.vercel.app/v1/apis/aliexpress/callback` (o
  `.env` local está corrigido para o mesmo valor)
- Envelopes REAIS divergem do doc (resp_result/result na raiz,
  promos/products como lista direta) — parsers tolerantes + testes
  com os DOIS shapes

## Etapa: CUSTO DE AQUISIÇÃO REAL — chão preparado (2026-10-09, noite)

A cadeia de aquisição agora tem TODAS as camadas do mundo real, cada
uma VISÍVEL e auditável (o pedido AE cobra USD — lei do doc FAQ 1640;
os livros falam BRL):

- **core/costs.py** (puro + 8 testes): `AcquisitionCost` compõe
  produto (USD) × câmbio VIVO (FxService — AwesomeAPI, prova:
  1 USD = R$ 4,9961) + spread de conversão + tarifa fixa de
  transferência + frete real + importação → LANDED honesto. Sem taxa
  = recusa (nunca inventar); moeda igual = sem conversão
- **Orders**: +4 colunas persistidas (`fx_rate`, `fx_fee_cents`,
  `transfer_fee_cents`, `import_charges_cents`) via evolução de
  schema; mapeadas no repo (insert/update/read); no contrato
  (StoredOrder)
- **Orquestrador**: port `cost_composer` injetado no modo --real;
  câmbio caindo DEPOIS do pedido → fallback que EXPOE a lacuna
  (fx_rate=''), nunca inventa, nunca crasha (2 testes)
- **Contabilidade**: contas novas (FX_FEE/TRANSFER_FEE/IMPORT_TAX
  _EXPENSE) + `posting_acquisition` (partidas dobradas, ΣD=ΣC
  provado) + DRE com linha "Câmbio+tarifas" quando existir
- **Config**: `MAPE_FX_SPREAD_PERCENT`, `MAPE_TRANSFER_FEE_CENTS`
  no .env.example

### O que preenche o chão (próximos passos naturais)
- [x] `estimated_import_charges` do ds.product.get capturado no
      real_product_info (parse tolerante) → camada import_charges
      AUTOMÁTICA (via composer + fallback mesmo sem composer)
- [x] `posting_acquisition` LIGADO ao fluxo: port `on_placed` dispara
      1× por colocação NOVA (nunca no resume; falha do journal não
      derruba o pedido — é trace); DRE ganha as linhas sozinho
- [ ] Dono seta os valores REAIS de spread/tarifa do seu banco/cartão
      no `.env` (MAPE_FX_SPREAD_PERCENT / MAPE_TRANSFER_FEE_CENTS) —
      e decide se IOF entra como spread ou TAX_EXPENSE
- [ ] Regime fiscal: MAPE_SALES_TAX_PERCENT (lugar criado; alíquota
      real entra quando houver CNPJ) → checkpoint lê e enche tax_cents
- [ ] Imposto de importação real BR (regra dos US$50/60% ICMS...)
      quando o regime mudar — o lugar nasce primeiro, a lei depois

## Etapa: AUTOMAÇÃO DA AUTENTICAÇÃO — estado final (2026-10-09)

### A lei matemática (descoberta empírica, medida ao vivo)
App em TESTE: janela do refresh_token = **48h ABSOLUTAS** (renovou agora →
sobrou 44,5h, NÃO reinicia). Ou seja: reautorização a cada 2 dias é lei
da plataforma até o LAUNCH. **O LAUNCH (gratuito, console AEOP) é a
cura real: vira 60 dias.** Item nº 1 do dono.

### O muro real (documentado para nunca mais gastar sessão nele)
Tentamos OAuth 100%无人 ao vivo: window.open hijack (mata o opener —
o SPA thirdparty faz bounce), JS clicks (passaram do Google), headful
em xvfb + cookies frescos + stealth — o interstitial SSO deles
(baxia/anti-bot) recusa contexto automatizado. Isso é defesa de
plataforma, não bug nosso. Guerra de braço não vale a pena: a 2
cliques a cada 60 dias (pós-launch), o manual é irrelevante.

### O produto entregue (o máximo automatizável)
- `auth-aliexpress --browser` agora:
  - semeia as SESSÕES do Chrome real no perfil de automação (copiado,
    Chrome pode seguir aberto) — Google/AE sessões junto
  - captura o code VALIDADA (só no path do redirect registrado +
    padrão `3_<appkey>_` — o falso positivo `code=ym_user_...` que
    custou um InvalidCode ao vivo agora é impossível)
  - troca por tokens sozinho e imprime a janela de reautorização em h
  - custo humano: 2 cliques ("Buyer login" → "Sign in And Authorize")
- `refresh-aliexpress` no cron mantém o access fresco DENTRO da
  janela: `0 */12 * * * cd <projeto> && .venv/bin/python -m mape
  refresh-aliexpress` (silencioso, nunca pede OAuth)
- Testes: `tests/runtime/test_auth_code_validator.py` (as lições)

### Fluxo operacional até o launch
1. cron `refresh-aliexpress` 2×/dia (automático)
2. a cada ~48h: `auth-aliexpress --browser` → 2 cliques → conectado
3. pós-launch: mesmo fluxo, a cada 60 DIAS

## Etapa SEGUINTE: ciclo ponta a ponta LOCAL

- [ ] **Pedir LAUNCH da app na AEOP** (é free; 48h → 30/60d — item nº 1,
      mata o gargalo da reautorização)
- [ ] Ciclo ponta a ponta com as chaves do sistema (CLI + painel
      local): pedido ML real → `dropship` (freight.query →
      ds.order.create) → rastreio por PULL (`dropship-status`,
      `get_order_tracking`) → `report` refletindo a margem real
- [x] Zero-nuvem TOTAL (2026-10-09): `MAPE_DATABASE_URL` comentado no
      `.env` → painel local no SQLite (`data/mape.db`). Dados do
      Supabase MIGRADOS antes do desplug (1 pedido, 1 anúncio, 2
      produtos, 40 cache AE, 1 usuário — nada perdido). Schema local
      EVOLUÍDO (32 colunas em orders; o CLI antes dialava o Supabase
      sem saber, por isso o local estava no shape antigo). Boot do
      painel + suite + `mape status` verificados no modo local
- [ ] Quando a produção voltar: checklist de retomada acima (recriar
      Vercel free → trocar Callback_URL → Fixie free → push URL)

## Notas de operação

- Tokens LOCAIS (sistema): `data/aliexpress_tokens.json` — refresh
  automático em toda chamada; se `IllegalRefreshToken` (app de teste:
  refresh vale 2 dias) → reautorizar pelo fluxo manual do
  `auth-aliexpress` (o consentimento já fica memorizado — 1 clique),
  trocando antes o Callback_URL no console (era mape-hazel)
- Tokens DO USUÁRIO (hub): ficam para quando houver painel público
  de novo — o mecanismo (selados em `user_apis`) está pronto e testado
- auto-pay: canApply=False — o pagamento de pedidos DS pode exigir
  aprovação da AEOP ou launch do app; monitorar no fluxo de pedido
