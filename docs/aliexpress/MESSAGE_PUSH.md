# AliExpress Message Push (Webhook) — doc oficial absorvida

## O serviço
- A plataforma empurra mudanças de status de pedido para NOSSA callback URL (HTTPS).
- Antes: polling caro → rate limiting. Agora: push atualizado em tempo real.
- Um AppKey = UM endpoint de push. Vários apps por seller recebem tudo.

## REGRAS DURAS (produção)
- Callback precisa responder 200 OK em **500ms** ou conta como falha
- Falha → retry em 30 min, máximo 12 tentativas, depois suspende
- Failure rate > 50% → push SUSPENSO naquele endpoint
- Recomendado: ENFILEIRAR e processar depois (nunca trabalho síncrono)
- HTTPS com certificado OV/EV (DV e self-signed NÃO aceitos)
- Idempotência obrigatória (duplicatas acontecem — trade_order_id é a chave)
- Assinatura é opcional mas recomendada: verificar antes de confiar
- Smart retry: antes de retry, verificam o estado mais recente

## Assinatura do callback (header Authorization):
    Authorization = hex_lower(HMAC-SHA256(app_key + raw_body, app_secret))
    ⚠ LOWERCASE hex (diferente da assinatura de API que é UPPERCASE!)
    ⚠ VERIFICAR o RAW BODY — nunca re-serializar o JSON (ordem dos campos muda → assinatura morre)

## Message payload:
{
  "havana_id": "17379911544",     (user_id stable id on new platform)
  "seller_id": "200042360",       (o seller dono do pedido)
  "message_type": 1,              (o tipo da tabela abaixo)
  "data": {...},                  (muda por tipo)
  "timestamp": 1650435537,
  "site": "ae_global"
}

## Tabela de message_type (os que nos importam):
 0  = TEST AE PUSH (validação do endpoint)
 1  = pedido criado (PLACE_ORDER_SUCCESS) — O GATILHO DO DROPSHIP
 2  = risk control 24h
 3  = waiting seller verification
 5  = pedido entra em cancelamento
 6  = waiting for shipping
 8  = seller partially ships
 10 = waiting buyer receive
 12 = TRANSACTION SUCCESSFUL — entrega confirmada
 20 = reverse status (devolução)
 31-39 = QD refund/payment events
 41 = payment successfully
 42 = AE-JIT PO cancelada
 15 = product deleted
 18 = waybill number change
 22 = logistics video dump
 40 = video audit message

## Estratégia Mape:
- Nosso /v1/webhook/aliexpress recebe, verifica assinatura, empilha o evento
- message_type 1 (order created) → orchestrator.process_order (mesmo fluxo ML)
- Todos os eventos: audit com raw (com assinatura validada)
- Se cache expirou → reconciliation de markers no scheduler (pull complementar)
