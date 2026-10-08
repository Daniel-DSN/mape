# AliExpress — Seller Authorization (OAuth 2.0) — doc oficial absorvida

> Fonte: doc 1358 + Authorization Process (doc.htm?docId=118729#/?docId=1366)

## O fluxo canônico ("Code for token")
1. **URL de autorização:**
   https://api-sg.aliexpress.com/oauth/authorize?response_type=code&force_auth=true&redirect_uri=${callback}&client_id=${appkey}
   - client_id = nosso AppKey (549672) | redirect_uri HTTPS obrigatório.
2. Seller selecciona país, entra com conta, clica "Sign in And Authorize".
3. A plataforma devolve ao callback: `code` — **expira em 30 minutos!**
4. `/auth/token/create` com o code (ação GOP pública — implemented).
5. Salvar `access_token` + `refresh_token`.

## Campos do Token (o que a doc ensina)
| Campo | Significado |
|---|---|
| havana_id | **a identidade ESTÁVEL do usuário** (para ISV migrados: o antigo user_id) |
| access_token / refresh_token | credenciais |
| expires_in | TTL do access token |
| refresh_expires_in | TTL do refresh (NÃO se reset num refresh! a doc é explícita) |
| expires_in=3153599922 (sample) | ~100 ANOS — token de teste raríssimo |
| user_nick, account, seller_id, locale | metadados do seller |
| account_platform | seller_center (vendedores) |

## Regras de negócio da doc:
- **Se não expirou, não reautoris**: o token vive; o seller não precisa clicar de novo.
- **refresh_expires_in = 0** → não dá para refrescar mais: re-autorização obrigatória.
- Recomendado: refresh ~30 min antes da expiração do ACCESS token.
- Depois que o refresh token expira: reautorização completa.
- uuid: se usado, tem que ser O MESMO entre authorize e token (o bug que caçamos).

## Estratégia por categoria de app (Auth Management):
- Access Token Duration: 1 dia (nossa app documentada)
- Refresh Token Duration: 2 dias
- Authorized Page: mostrada por defeito
- Authorized User Limit: 5 (sandbox) — produção: sem limite

## Alinhamento com o doc oficial (revisão 2026-10-08)

### TTLs por estado do app
| Estado | access_token | refresh_token |
|---|---|---|
| Teste (antes do launch) | 1 dia | 2 dias |
| Lançado (online) | 30 dias | 60 dias |

- refresh_token: 30 dias de uso, máximo absoluto 60 dias. `refresh_expires_in = 0`
  → só reautorização (o gateway já recusa com PermissionError e aponta
  `auth-aliexpress`).
- Renovar 30 min antes de expirar o access — margem 1800s já implementada.

### A resposta do /auth/token/refresh pode trazer nulls
O PRÓPRIO exemplo do doc responde `"access_token": null, "refresh_token": null`.
Null NÃO substitui o atual: o `refresh()` só adota valores não vazios
(`or current`) — os TTLs reportados (`expires_in`, `refresh_expires_in`)
são adotados. Teste: `test_doc_sample_null_tokens_do_not_wipe_the_session`.

### force_auth=true foi removido do fluxo do painel
O doc de manutenção de token diz "usuário não precisa reautorizar antes de
expirar". `force_auth=true` (do exemplo de URL) força a tela de login toda
vez e anula o reuso de sessão do navegador — a URL do painel
(`GET /v1/apis/aliexpress/authorize-url`) e o CLI `auth-aliexpress --browser`
omitem a flag de propósito.
