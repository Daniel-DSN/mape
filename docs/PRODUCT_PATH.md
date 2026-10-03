# A Jornada do Produto — o caminho completo da ponta a ponta

Um produto no Mape tem duas dimensões: **estádio** (pipeline) e **estoque** (verificação).  
O mapa abaixo usa a fonte de verdade: `runtime/orchestrator.py` + `core/pipeline.py` + `runtime/pdv.py` + `runtime/dropship.py`.

```{exec}
sourced
   │  sourced from: supplier catalog (CSV) ou AliExpress (DS APIs)
   │  por: orchestrator.source_from_trend()
   ▼
   priced
   │  priced por: formula.minimum_viable_price (nenhum preço inválido)
   ▼
   listed
   │  published no marketplace (hoje: mock + API de produtos)
   ▼
   sold
   │  por: process_order recebe o OrderEvent → snapshot puro
   │  → 9 leis validam → PROCEED → venda registrada
   ▼
verified
   │  verified = margem reconhecida; pode pedir fornecedor
   ▼
dispatched
   │  dropship.placed (a supplier order existe e envia direto ao cliente)
   ▼
delivered
   │  shipment checker diz: entregue
   ▼
settled
   │  settle_order fecha o livro: receita, custo, comissão — auditável

──────────────────────────────────────────────────────────────────

Quedas (nunca restauradas pelo programa, só por lei humana):
  quarantined ← spike de custo, violação de lei, ou lista branca
  returned    ← devolução CDC (process_return, posting, livro real)
  cancelled   ← caso terminal (fraude, revoked)

Especial PDV (não marketplace):
  settled direto sem escrow — dinheiro vivo, unidades em mãos.
```

## O produto por dentro (StoredProduct, congelado)

```python
@dataclass(frozen=True)
class StoredProduct:
    sku, title, description, category_id,
    dimensions,            # cm×cm×cm + gramas para o frete
    unit_cost_cents,       # CUSTO real do fornecedor no dia
    channel,               # "mercadolivre" | "counter" | ...
    stage,                 # sourced|priced|listed|sold|verified|...
    stage_before_quarantine,   # de volta ao vivo se liberado
    suggested_price_cents, # o preço calculado pela fórmula
    images, keywords,
    stock_min, reorder_point, daily_sales_rate,
```

**Invariantes que nunca falham:**
- `stage` nunca retrocede sem `stage_before_quarantine` guardado
- `suggested_price_cents` vem APENAS de `formula.minimum_viable_price` — nunca de config
- qualquer mudaça de estágio passa por audit trail no `OrderHistory`

## Momento da verdade: onde cada padrão estraga a jornada

| Padrão | Se falhar, o produto… |
|---|---|
| **checkpoint/laws** | vira venda com margem negativa →DRE mente |
| **Unit of Work** | some no livro mas dinheiro circula → perda sem registro |
| **Rate limiter/budget** | bazuca o account: ML BAN por consulta heavy |
| **Router supplier** | paga mais caro no mesmo SKU → margem invisível |
| **Ledger bloqueado (UoW)** | money was set without products →apo = liberdade de tráfego |

## O que concorrencia não é (resposta ponderada)

**Conluo entre fornecedores** (router atomizar por preço/estoque) — coberto
**Preço do concorrente no marketplace** — ainda **fora do API**, requer análise humana
(hoje todo anti-concorrência vive em `benchmark --market-price`).

O ponto de borda real: **o mundo inteiro** não é transacional. A grid mora nos únicos lugares onde afirma PASS e gasto agora: **UoW em PDV e em contabilidade**.
