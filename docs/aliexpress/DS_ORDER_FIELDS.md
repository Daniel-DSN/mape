# DS Order Create — os dados necessários (doc oficial capturada)

> Gatekeeper fiscal do BR que travou nosso sandbox: valida CPF × data de
> nascimento contra o REGISTRO da conta AliExpress que está comprando.
> Nosso empréstimo é conta USA (aetest28) → overflow: mismatch eterno.

## 1. A API — param obrigatório (LITERAL, com underscore dentro):
    param_place_order_request4_open_api_d_t_o  (já corrigido no gateway)

## 2. Estrutura do DTO:

```json
{
  "out_order_id": "MAPE-0001",           // ⚠ recomendado REQUIRED
                                          // (idempotência 24h)
  "logistics_address": {
    "country": "BR",                     // REQUIRED (ISO 2 letras)
    "province": "Minas Gerais",          // REQUIRED — NOME INTEIRO, não sigla
                                          // (a doc: "Minas Gerais" not "MG";
                                          //  exemplo oficial: "Mosco")
    "city": "São Paulo",                 // REQUIRED
    "address": "Rua X, 100",             // REQUIRED (ML manda "address1")
    "address2": "",                      // opcional
    "zip": "01234-567",
    "contact_person": "Nome Completo",   // REQUIRED no BR (name check CPF)
    "full_name": "Nome Completo",
    "cpf": "XXXXXXXXXXX",                // REQUIRED no BR — SÓ dígitos
    "mobile_no": "31999999999",          // ← NÃO existe "phone" aqui
    "phone_country": "55",
    "locale": "", "tax_number": "",
    "passport_no...": "só quando aplicável",
    "is_foreigner": "", "vat_no": "", "tax_company": ""
  },
  "product_items": [{
    "product_id": 1005010588781328,      // REQUIRED (do search)
    "product_count": 1,                  // REQUIRED
    "sku_attr": "14:1052",               // do ds.product.get (""não único sku)
    "logistics_service_name": "...",     // documento ds.freight.query
    "order_memo": "SEM FATURA AE / MARCA MINHA"  // ← NOSSO BRANDING
  }]
}
```

O DTO é SÓ isso (out_order_id + logistics_address + product_items).
Os extras do dropship viajam num SEGUNDO parâmetro de formulário:

```jsonc
// parâmetro separado: ds_extend_request
{
  "payment": {
    "pay_currency": "USD",               // FAQ 1640: "please leave
                                          // pay_currency as USD"
    "try_to_pay": "false"                 // STRING; true SÓ com conta DS
  },
  "trade_extra_param": {
    "birthday": "01022026"                // ddMMyyyy — OBRIGATÓRIO p/ BR
                                           // (doc ds.order.create)
  }
}
```

> Corrigido na auditoria 2026-10-03: `payment` estava DENTRO do DTO
> (a doc lista `payment` como filho de `ds_extend_request`, nunca de
> `param_place_order_request4_open_api_d_t_o`).
> Corrigido na mecânica 2026-10-04: `pay_currency` passou a USD (FAQ
> 1640) e `birthday` entrou — CLI: `mape dropship --birthday 01022026`.

## 3. O que a VALIDAÇÃO BR lê (o bloqueio atual)
```
A API mistura as DUAS camadas:
  - Contact/cpf/logistics = entrega do cliente final ✓ recebida OK
  - O "dono da conta" (= aetest28, EUA) vs CPF brasileiro → NO MATCH

ERRO: B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_BIRTHDAY_NO_MATCH
= a validação executiva adere no cadastro da COMPRADORA (account)
```

## 4. O caminho que DESbloqueia (ordem correta):
1. Criar conta AliExpress do Daniel (compradora real), cadastro BR
2. Registrar CPF + data de nascimento NO PERFIL da conta
3. Autorizar ESSA conta no app Mape (mesmo OAuth, conta sua)
4. Seller Center → Dropshipping → "I'm a Dropshipper" (libera try_to_pay)
5. Pedido com CPF/DOB reais ✓ bate o cadastro ✓ pedido passa

## 5. Verificação final hard (a prova de que está tudo pronto):
```bash
mape auth-aliexpress           → tokens da CONTA DO DANIEL (BR)
mape catalog-aliexpress --keyword X
mape dropship --order-id ML-XXX --real
```
