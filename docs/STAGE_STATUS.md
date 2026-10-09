# STAGE_STATUS — onde estamos e o que falta

> Primeiro arquivo a ler, último a escrever. Toda sessão atualiza
> este estado ao final de cada bloco (regra anti-círculo do AGENTS.md).

Atualizado: 2026-10-09 · Suite: **1393 passed** · Bloqueios: **0**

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

## Etapa SEGUINTE: ciclo ponta a ponta LOCAL (sem depender de nuvem)

- [ ] Ciclo ponta a ponta com as chaves do sistema (CLI + painel
      local): pedido ML real → `dropship` (freight.query →
      ds.order.create) → rastreio por PULL (`dropship-status`,
      `get_order_tracking`) → `report` refletindo a margem real
- [ ] Pedir LAUNCH da app na AEOP (é free; TTLs 2d → 30/60d — mata a
      reautorização a cada 2 dias)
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
