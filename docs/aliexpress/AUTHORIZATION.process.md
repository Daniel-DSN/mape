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
