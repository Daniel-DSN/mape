# STAGE_STATUS — onde estamos e o que falta

> Primeiro arquivo a ler, último a escrever. Toda sessão atualiza
> este estado ao final de cada bloco (regra anti-círculo do AGENTS.md).

Atualizado: 2026-10-09 · Suite: **1393 passed** · Bloqueios: **0**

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

## Etapa SEGUINTE: hub em produção + ciclo ponta a ponta

- [x] Push das 24 commits → **deploy novo no ar** (2026-10-09, verificado
      pelo probe: `POST /v1/webhook/aliexpress/x` → 401 = rota nova
      presente; smoke de auth/callback/status verde no mape-hazel)
- [ ] DONO, no console AEOP → **IP Whitelist** (a página `#/ip/whiteList`
      que você visitou): ver O QUE está cadastrado. Se houver IPs lá,
      o painel de produção (Vercel = egress dinâmico) NUNCA passa —
      resposta crua confirmada: `InvalidAppKey` do Vercel com a MESMA
      chave que funciona de casa (2026-10-09). Caminhos: (a) limpar a
      whitelist se o app permitir (test apps às vezes exigem ≥1 IP) ou
      (b) colocar um IP fixo de proxy e setar `MAPE_AE_PROXY_URL` no
      Vercel (Fixie/VPS) — o gateway já suporta (deploy pendente de
      confirmação)
- [ ] DONO, no painel (https://mape-hazel.vercel.app): logar com
      Google → página **APIs** → salvar chaves AE (549672 + secret) →
      **Autorizar** (o redirect agora bate: consentimento reusa a
      sessão do navegador, 1 clique) → o painel mostra conectado +
      **URL de push** pronta
- [ ] DONO, no console AEOP (openservice.aliexpress.com → APP 549672
      → Message Push): colar a URL de push do painel, marcar os
      message_types de pedido (1, 5, 6, 8, 10, 12, 18, 41) e usar
      **Testing Callback** (deve responder `{"received": true}`)
- [ ] Webhooks reais chegando → `mape push-drain` na agenda
- [ ] Pedir LAUNCH da app na AEOP (TTLs 2d → 30/60d — mata a
      reautorização a cada 2 dias)
- [ ] Ciclo ponta a ponta com as chaves DO USUÁRIO (hub): pedido ML
      real → dropship (freight.query → order.create) → tracking via
      webhook → `report` refletindo a margem real

## Notas de operação

- Tokens LOCAIS (sistema): `data/aliexpress_tokens.json` — refresh
  automático em toda chamada; se `IllegalRefreshToken` (app de teste:
  refresh vale 2 dias) → reautorizar pelo fluxo manual do
  `auth-aliexpress` (o consentimento já fica memorizado — 1 clique)
- Tokens DO USUÁRIO (hub/produção): selados em `user_apis` no
  Supabase — ainda vazios (o painel precisa do deploy novo + o
  usuário salvar as chaves lá)
- auto-pay: canApply=False — o pagamento de pedidos DS pode exigir
  aprovação da AEOP ou launch do app; monitorar no fluxo de pedido
