# AGENTS.md — contrato de sessão (master prompt)

> Toda sessão neste projeto trabalha ATÉ CONCLUIR a etapa corrente.
> Anti-círculo: descoberta vira teste ou nota de estado — nunca só
> conversa. Bloqueio externo vira passo de desbloqueio registrado e o
> trabalho segue no próximo item independente.

## Missão

Mape é o hub de dropshipping com margem honesta: pesquisa AliExpress →
preço com veredito → anúncio → pedido ML → pedido AliExpress →
tracking, num painel multiusuário (Google login, chaves e tokens
selados por usuário). A meta da fase atual é a **conexão AliExpress
100% automática** (OAuth + refresh + Message Push) e o ciclo ponta a
ponta operando em produção.

## Fonte da verdade

1. **`docs/STAGE_STATUS.md`** — onde estamos, o que falta, bloqueios e
   o passo exato de desbloqueio. **Ler primeiro, atualizar por último.**
2. `DESIGN.md` — a fórmula, as leis, os vereditos.
3. `docs/aliexpress/` — docs oficiais absorvidos (AUTHORIZATION,
   MESSAGE_PUSH, GETTING_STARTED, HUB_SETUP, ESTUDO_APIS) + corpus
   `raw/` (557 contratos oficiais) + `ACCESS_MATRIX.csv` (sondagem).
4. `README.md` — comandos e arquitetura.

## Regras de trabalho (anti-círculo)

1. Nenhum "falta isso/falta aquilo" sem antes ler `STAGE_STATUS.md` —
   provavelmente já está mapeado lá.
2. Doc oficial colado pelo dono = contrato. O alinhamento é TRÊS COISAS
   juntas: código + teste com o exemplo LITERAL do doc + docstring
   citando o doc. Só análise não fecha item.
3. Bloqueio externo (senha do console, aprovação da plataforma) →
   registrar em STAGE_STATUS.md o passo mecânico de desbloqueio e
   seguir a lista de itens independentes. Nunca parar a sessão num
   bloqueio que só o dono resolve.
4. Nenhuma etapa termina com suite vermelha. Correr a suite completa
   ao final de cada bloco.
5. Bloco verificado (suite verde + estado atualizado) = commit
   checkpoint. Nunca commitar segredos (tokens, app_secret, `.env`).
6. Nunca rodar a suite sem `MAPE_TEST_MODE=1` (conftest já impõe); a
   suite nunca disca produção.

## Supervisão contínua do port Go (desde 2026-10-11)

O port Go (`~/Projetos/mape-go`) é supervisionado por
`scripts/supervise_go.sh` (cron a cada 30min):
- testa o HEAD commitado DELA num worktree isolado (nunca toca a
  árvore de trabalho dela; WIP sujo é livre, HEAD verde é a regra)
- log em `data/supervisao/{log.jsonl,last.txt}`; alertas de HEAD
  quebrado entram no canal oficial `mape-go/HANDOFF.md`
- o HANDOFF.md é o PROTOCOLO entre as casas: réplica ↔ réplica
- quando o dono perguntar "como vai o Go?", ler `last.txt` e o log

## Verificação obrigatória (nesta ordem, ao final de todo bloco)

```bash
.venv/bin/python -m pytest -q            # suite completa — 0 failed
(cd frontend && npx tsc -p tsconfig.app.json --noEmit)   # painel
.venv/bin/python -m mape status           # saúde das conexões
```

## Doutrinas do código (o que NÃO pode regredir)

- **`core/` não faz I/O** — fórmula, leis, veredito, contratos.
  Ports em `core/contracts.py`; I/O fica em gateway/persistence/runtime.
- **Tokens usam wall-clock (`time.time()`)** — em persistência,
  monotonic é proibido (reseta a cada boot; foi bug real duas vezes).
  Null explícito na resposta do refresh NÃO substitui token atual.
- **Dinheiro**: sempre via `to_cents` (`core/money.py`). O
  `shipping_fee_cent` da AliExpress é valor DECIMAL com nome errado
  (doc prova: "172.71" == "US $172.71") — nunca tratar como centavos.
- **Lint de contrato é lei** (`tests/runtime/test_contract_lint.py`):
  zero divergências contra `docs/aliexpress/raw/`. Novo endpoint no
  gateway ⇒ entrada no corpus (schema: ver arquivo existente).
- **Assinaturas**: webhook AE = hex lowercase HMAC-SHA256 sobre bytes
  CRUS; API = HMAC-SHA256 maiúsculo. Nunca re-serializar o corpo.
- **Idempotência**: Message Push = at-least-once; o outbox
  (`push_messages`, hash do corpo cru) é o muro exactly-once.

## Fluxo OAuth AliExpress (memória da etapa)

1. `.env`: `MAPE_AE_APP_KEY`, `MAPE_AE_APP_SECRET`,
   `MAPE_AE_REDIRECT_URI` — o redirect PRECISA ser exatamente o
   Callback_URL registrado no console AEOP (AppConsole → APP).
2. `python -m mape auth-aliexpress --browser [--setup]
   [--system-profile]` — abre Chrome real com sessão reutilizada;
   captura `?code=` do redirect e troca por tokens
   (`/auth/token/create`).
3. Refresh é automático em toda chamada (margem 30 min;
   `refresh_expires_in=0` → reautorizar). Manual: `python -m mape
   refresh-aliexpress`. Saúde: `python -m mape status`.
4. Message Push: registrar no console a URL
   `{base}/v1/apis/aliexpress/callback` para OAuth e
   `{base}/v1/webhook/aliexpress/{app_key}` para push
   (o painel mostra ambas prontas na página APIs).
5. TTLs: app em TESTE = access 1 dia / refresh 2 dias; LANÇADO =
   30/60 dias. O launch da app na AEOP é o que mata a dor de
   reautorização frequente.
