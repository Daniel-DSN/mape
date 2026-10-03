# AliExpress Order Guide — trade order lifecycle (doc absorvida)

## O fluxo canônico (Sincronização de pedidos Sellers)
1. aliexpress.trade.seller.orderlist.get — lista por janela/status (paginada)
2. aliexpress.trade.new.redefining.findorderbyid — detalhe por ID
3. Julgar por order_status + endReason (NUNCA status só)

## order_status mapa:
1 PLACE_ORDER_SUCCESS   (criado, aguardando pago)
2 PAYMENT_PROCESSING     (pode voltar a pagar se falhar)
3 WAIT_SELLER_EXAMINE_MONEY
4 RISK_CONTROL          (pagando, sob risco)
5 RISK_CONTROL_HOLD
6 WAIT_SELLER_SEND_GOODS → GATILHO dropship fulfillment
7 SELLER_PART_SEND_GOODS (parcial)
8 WAIT_BUYER_ACCEPT_GOODS (entregue, aguarda confirmação)
9 FINISH                 (ler endReason!)
10 IN_CANCEL             (cancel pendente confirmação seller)

## endReason (só quando FINISH):
OK = buyer_accept_goods | buyer_accept_goods_timeout
✗ COD: cod_pre_payment_failure, cco_audit_*, fulfillment_*
✗ Buyer: buyerCannotPayment, buyerDonotwantOrder, ...
✗ Risk: risk_reject_closed, security_close*, AER_security_close
✗ System: buyer_pay_timeout, seller_send_goods_timeout...

⚠ endReason vem dentro de child_order.extend_map (string JSON) — PARSE.

## Dropshipping Order Create (DS API):
Method: aliexpress.ds.order.create — param: param_place_order_request4_open_api_d_t_o
(the underscores inside "dto" são REAIS — o servidor rejeita o nome normal!)

DTO:
  out_order_id       — idempotência (24h, recomendado REQUIRED)
  logistics_address  — {address, address2, city, contact_person(OBRIG. p/ CPF BR),
                        country, cpf(OBRIG. BR!), full_name, phone..., province, zip}
  product_items      — [{product_id, product_count, sku_attr, logistics_service_name,
                         order_memo  ← NOSSA MARCA/no-invoice note}]
  payment            — {pay_currency, try_to_pay (DS precisa auth DS antes de true!)}
  trade_extra_param  — business_model (wholesale/retail)
  ds_extend_request / promotion (promoção codes)

## Autopay doc: try_to_pay=true só se conta autorizada como DS
