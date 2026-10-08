# STAGE_STATUS — onde estamos e o que falta

> Primeiro arquivo a ler, último a escrever. Toda sessão atualiza
> este estado ao final de cada bloco (regra anti-círculo do AGENTS.md).

Atualizado: 2026-10-08 · Suite: **1391 passed** · Bloqueio ativo: **1** (externo)

## Etapa corrente: FECHAMENTO DA CONEXÃO ALIEXPRESS

### [x] Concluído (cada item tem teste ou comando verificável)

- [x] Tokens em wall-clock (`time.time`) — bug monotonic corrigido no
      gateway E no store por usuário (`_token_from_raw`)
- [x] `refresh()` imune a nulls explícitos (exemplo literal do doc);
      `force_auth` removido do fluxo do painel
- [x] CLI de autorização por navegador: `auth-aliexpress --browser
      [--setup] [--system-profile]` (Playwright + Chrome real)
- [x] `refresh-aliexpress` (reload manual) + `status` mostra AE
- [x] Message Push multiusuário: `POST /v1/webhook/aliexpress/{app_key}`
      + outbox `push_messages` (idempotência) + `mape push-drain`
- [x] Painel mostra URL de push pronta (APIsPage) com instruções
- [x] Frete: bug 100x corrigido (`shipping_fee_cent` é DECIMAL);
      árvore de frete grátis (`mayHavePFS`/threshold) implementada
- [x] Endpoints novos: `get_feednames`, `get_feed_item_ids`,
      `get_member_benefits`; `provinceCode`/`cityCode` no freight;
      `remove_personal_benefit` no product.get
- [x] Lint de contrato sem ponto cego (chamadas `method=` auditadas);
      corpus +2 (`feedname.get`, `address.get`)

### [~] BLOQUEIO ÚNICO (externo — só o dono resolve; 30 segundos)

O `redirect_uri` registrado no console AEOP não bate com NENHUM dos
**12 candidatos testados** (authorize responde "does not match" para
todos): trycloudflare do `.env` (+/v1/apis...), localhost:8888
(http/https/127.0.0.1/sem-path), :3000, mape.vercel.app (3 paths),
mape-dsn.vercel.app. O callback é inadivinhável — provavelmente um
tunnel antigo (efêmero) ou hash do Vercel.

**Viagens já feitas (não repetir):**
- Histórico do Chrome: OAuth de 2026-10-03 não passou pelo browser
  (só app ISV 500054 do portal); console visitado hoje mas a sessão
  não copiável (SSO do portal trava em "Seller login")
- CLI vercel instalado porém LOGGED OUT (sem auth.json/keyring)
- audit.jsonl, shell history, docs: nada do callback

**Desbloqueio — o dono escolhe UMA (30s):**
1. **Mais rápido**: rodar `python -m mape auth-aliexpress --setup` no
   PERFIL DO CONSOLE não é preciso — basta responder ao agente o
   valor do campo **Callback_URL** (AppConsole → APP 549672), ou
2. logar em https://openservice.aliexpress.com e LER/ATUALIZAR o
   Callback_URL (ideal: `https://<domínio-vercel>/v1/apis/aliexpress/
   callback` — durável), ou
3. `vercel login` no terminal (desbloqueia `vercel ls` e o domínio
   de produção do item abaixo)

**Depois disso o agente fecha sozinho**: corrigir `.env` →
`auth-aliexpress --browser` (perfil com sessão viva) → consent →
code → `create_token` → probe ao vivo → status "connected".

### [ ] Próximos itens (independentes do bloqueio — em ordem)

- [ ] Achar o domínio real do deploy Vercel (project `mape`,
      prj_ioMY15…) e confirmar `/v1/apis/aliexpress/callback` lá
- [ ] Push das ~22 commits locais → deploy atualizado no Vercel
- [ ] Agendar `mape push-drain` (reconciliação do outbox) após
      webhooks reais começarem a chegar
- [ ] Pedir LAUNCH da app na AEOP (TTLs 2d → 30/60d; mata a dor)
- [ ] Validar certificado do domínio contra o requisito OV/EV do
      Message Push (Testing Callback do console)

## Etapa SEGUINTE (após conexão): ciclo ponta a ponta no painel

- [ ] Pedido ML real → `dropship` (freight.query → order.create) com
      as chaves do USUÁRIO (hub), não as do sistema
- [ ] Tracking chegando via webhook → `orders.tracking_*`
- [ ] `report` diário refletindo o ciclo real de margem
