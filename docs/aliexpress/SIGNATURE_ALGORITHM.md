# AliExpress — Signature Algorithm (doc oficial, verbatim depurado)

> Fonte: API calling process (#/?docId=118729); protocol GOP HMAC-SHA256

## DUAS categorias de API — DIFERIRÊM-SO no endpoint E no sign:

### System interfaces (Authorization = "System Tool"): apenas /auth/token/*
- URL: https://api-sg.aliexpress.com/rest{api_path}?{query}
- Sign string: **{api_path} + sorted(params)** — api_path vai na FRENTE

### Business interfaces (TODAS as outras):
- Doc oficial (1369): URL https://api-sg.aliexpress.com/sync?method={api_path}&{query}
  - Sign string: **sorted(params incluindo method={api_path})** — o path é só um parâmetro
  - ⚠ Resposta no envelope LEGADO:
    `{"aliexpress_ds_text_search_response": {"code":"00", "products":{"selection_search_product":[...]}}}`
- **O que o Mape usa (verificado AO VIVO em 2026-10-03)**: o protocolo GOP,
  o mesmo das system interfaces, também aceita as business:
  - URL: https://api-sg.aliexpress.com/rest{api_path}?{query}  (api_path SEM "/" no meio:
    `/restaliexpress.ds.text.search`)
  - Sign: **{api_path} + sorted(params)** (prefixo, igual system)
  - Resposta no envelope MODERNO: `{"code":"0","data":{"products":[...]}}`
    — é esse que `AliexpressTranslator._extract_result` lê.
  - `partner_id` é opcional (funciona com e sem).

## Regras do sign (as EXATAS):
1. Sort por ASCII (case-sensitive lexicográfico: '-'=0x2D, '_'=0x5F)
2. Concatena chave+valor sem separadores (bar2foo1foo_bar3foobar4)
3. Params com byte array são EXCLUÍDOS do sign (mas viajam na request)
4. Params vazios são EXCLUÍDOS (areNotEmpty)
5. HMAC-SHA256(secret, string) → **hex UPPERCASE** (byte2hex with leading 0s)
6. sign e params com byte array nunca entram no sign
7. json/xml: resposta JSON quando format desejado

## O ACHADO QUE SALVOU NOSSO place_order:
A doc mostra o nome com underscores separadores de "dto":
**param_place_order_request4_open_api_d_t_o** ← d_t_o!
O servidorERRO devolvido citava: 'param_place_order_request4_open_api_d_t_o'
Nós enviávamos: 'param_place_order_request4_open_api_dto' → "not supplied"
(serivo o servidor NÃO conta o detalhe — mas o nome é verificável pelo DSL do dto)

## System params em TODA chamada:
- app_key                (Application key)
- sign_method            ('sha256')
- sign                   (a assinatura upper-hex)
- timestamp              (milissegundos epoch)
- partner_id             (opcional — o Mape envia 'iop-sdk-java'; testado sem ele)
- access_token           (sempre quando a API exige / None quando é auth)

## Verificação ao vivo (2026-10-03, conta real, só leitura)
- Assinatura: HMAC-SHA256 CONFIRMADA contra o valor da doc 1366
  (`hmac(helloworld, ...)` = `35607762342831B6...` ✓ e
  `F7F7926B67316C9D...` ✓) — o prefixo é só para api_path com "/".
- `AliexpressClient` real: search + product.get retornando dados de produção.

## URL Base: https://api-sg.aliexpress.com (Singapura — a global)
Produção = o mesmo endereço; dados reais (a doc avisa: cuidado com escrita).
