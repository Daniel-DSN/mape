# AliExpress — Onboarding do usuário (hub funcional)

Do zero ao token válido, na ordem certa. O hub renova o token
sozinho depois; seu papel é os passos 1–4 (uma vez) e o clique de
autorização.

## 1. Conta de comprador (a mesma que fará dropshipping)

- Crie em https://www.aliexpress.com — pode usar **"Continue with
  Google"**, é a forma mais prática de reutilizar no passo 5.

## 2. Conta de desenvolvedor (AEOP)

- Acesse https://openservice.aliexpress.com e entre com a MESMA conta.
- Conclua o perfil de desenvolvedor e escolha a categoria
  **Dropshipping Developer** (Individual aceita sem CNPJ).
- Aguarde a revisão da AliExpress (2–5 dias úteis) — detalhes em
  [`GETTING_STARTED.md`](GETTING_STARTED.md).

## 3. App na Open Platform

- My Applications → **Create App** → preencha nome e descrição.
- Configure o **redirect URI** do app como
  `http://localhost:8888/callback` (ou o seu callback público).
- Copie **App Key** e **App Secret**.

## 4. Variáveis de ambiente (`.env`)

```bash
MAPE_AE_APP_KEY=...
MAPE_AE_APP_SECRET=...
MAPE_AE_REDIRECT_URI=http://localhost:8888/callback
```

Sem esses valores o `auth-aliexpress` aborta e reimprime este guia.

## 5. Perfil de browser autenticado (uma vez)

```bash
python -m mape auth-aliexpress --browser --setup
```

Uma janela do Chrome abre em `data/browser-profile/`. Faça login no
AliExpress dentro dela (conta Google vale). Feche a janela ao terminar.
O perfil persiste — nas próximas autenticações você não loga de novo.

## 6. Autorizar a API

```bash
python -m mape auth-aliexpress --browser
```

A página da AliExpress reconhece a sessão do passo 5; você clica em
**Sign in And Authorize**. O hub captura `?code=` do redirect e troca
por tokens automaticamente.

Alternativa manual (sem Chrome): copie o código do redirect e rode
`python -m mape auth-aliexpress --code <código>`.

## 7. Uso normal do hub

- Todo comando renova o access token automaticamente ~30 min antes
  de expirar (`_ensure_valid_token`).
- Forçar renovação agora: `python -m mape refresh-aliexpress`
- Ver saúde do token: `python -m mape status`

Se aparecer `IllegalRefreshToken`, o refresh expirou
(`refresh_expires_in_seconds`): volte ao passo 6.

## Dependências do ambiente

```bash
uv pip install -e ".[browser]"   # playwright
```

O Chrome precisa ser o do sistema (`channel="chrome"`), não o
Chromium empacotado — assim o perfil fica mais próximo de uma sessão
real do usuário.

## 8. Message Push (webhook de pedidos)

Depois de chaves + autorização, o painel (página **APIs**) mostra a
URL de push com botão copiar. Cole-a no AppConsole da AliExpress
(Message Push), marque os message_types de pedido (1, 5, 6, 8, 10,
12, 18, 41) e use **Testing Callback** — a resposta deve ser
`{"received": true}`.

A partir daí os status dos seus pedidos AE chegam sozinhos: pago,
enviado, entregue, cancelado — gravados direto no pedido. Duplicatas
são ignoradas; reconciliação manual: `python -m mape push-drain`.

> Nota de certificado: o doc oficial exige HTTPS com certificado
> OV/EV (DV não aceito). O Vercel usa DV — teste com o Testing
> Callback; se rejeitar, use domínio próprio com OV.
