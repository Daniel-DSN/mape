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

- [ ] Push das ~23 commits locais → deploy Vercel atualizado (o
      painel de produção está 22+ commits atrás: sem push_url na
      página APIs, sem correções de frete/dinheiro)
- [ ] No painel (mape-hazel): logar → APIs → salvar chaves AE →
      autorizar (agora com redirect batendo, o consentimento reusa
      a sessão do navegador) → copiar URL de push → AppConsole →
      Message Push → Testing Callback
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
