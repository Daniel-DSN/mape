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

## Implementação no hub (multiusuário)

Um AppKey = UM endpoint. Cada usuário do hub tem PRÓPRIO app AEOP,
então cada um registra no AppConsole a URL:

    {base_do_painel}/v1/webhook/aliexpress/{app_key}

O app_key no path é PÚBLICO — ele só roteia; a parede é a assinatura
HMAC verificada com o secret DAQUELE usuário (`user_apis`).

### Passo a passo (o painel mostra a URL pronta na página APIs):
1. Painel → APIs → salvar chaves → a URL de push aparece com botão copiar
2. AliExpress AppConsole → Message Push → colar a URL
3. Marcar os message_types de pedido: 1, 5, 6, 8, 10, 12, 18, 41
4. Testing Callback → deve responder `{"received": true}`

### Contrato implementado:
- Assinatura sobre bytes crus (hex lowercase) → 401 em mismatch
- Idempotência: hash sha256 do corpo cru na tabela `push_messages`
  (at-least-once do lado de lá = exactly-once do lado de cá)
- Processamento grava em `orders` via `update_fulfillment` (states,
  tracking, issue) — nunca 5xx por erro de negócio
- Duplicata pós-processada: ACK sem reprocessar
- Reconciliação (fallback do doc): `python -m mape push-drain`
  re-aplica as linhas pendentes do outbox; `--stats` só mostra saúde

### Classificação (`core/message_push.py` — puro, sem I/O):
- Tabela seller (1..42) + tipos 15/18/22/40 → FulfillmentState /
  PaymentState / issue_status / tracking
- Dropship (53): strings (`PLACE_ORDER_SUCCESS`, `SELLER_SEND_GOODS`,
  `FINISH`, `IN_CANCEL`…) → mesmos estados
- Tipos não mapeados: ACK + audit + nota no outbox (nunca travar)
