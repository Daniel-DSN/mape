# AliExpress — Signature Algorithm (doc oficial, verbatim depurado)

> Fonte: API calling process (#/?docId=118729); protocol GOP HMAC-SHA256

## DUAS categorias de API — DIFERIRÊM-SO no endpoint E no sign:

### System interfaces (Authorization = "System Tool"): apenas /auth/token/*
- URL: https://api-sg.aliexpress.com/rest{api_path}?{query}
- Sign string: **{api_path} + sorted(params)** — api_path vai na FRENTE

### Business interfaces (TODAS as outras):
- URL: https://api-sg.aliexpress.com/sync?method={api_path}&{query}
- Sign string: **sorted(params incluindo method={api_path})** — o path é só um parâmetro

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

## System params obrigatórios em TODA chamada:
- app_key                (Application key)
- sign_method            ('sha256')
- sign                   (a assinatura upper-hex)
- timestamp              (milissegundos epoch)
- partner_id             ('IOP-2026-EN')
- access_token           (sempre quando a API exige / None quando é auth)

## URL Base: https://api-sg.aliexpress.com (Singapura — a global)
Produção = o mesmo endereço; dados reais (a doc avisa: cuidado com escrita).
