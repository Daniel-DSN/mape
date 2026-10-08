# Estudo das APIs AliExpress — onde está o lucro

> Fonte: 557 contratos em `docs/aliexpress/raw/` (197 EN do portal global +
> 360 ZH do portal chinês, baixados de `/handler/share/apidoc/getApiCategoryMixed`
> e `/handler/share/apidoc/getApi?cid=&path=&methodType=`).
> Uso atual: **27/557** APIs.
>
> **Regra de ouro deste documento:** um caminho listado aqui é um *contrato
> lido*, não uma suposição. Onde a doc traz código de erro, o erro está
> citado — é ele que diz se a operação pode silenciar ou precisa explodir.

## Índice

- [0. Como gerar acesso (a parte que trava tudo)](#0-como-gerar-acesso)
- [B1. Preço, margem e frete](#b1-preço-margem-e-frete)
- [B2. Promoções](#b2-promoções)
- [B3. Listing e conversão](#b3-listing-e-conversão)
- [B4. Operação e risco](#b4-operação-e-risco)
- [B5. Escala multi-país](#b5-escala-multi-país)
- [O que NÃO investir](#o-que-não-investir)
- [Ondas de implementação](#ondas-de-implementação)

---

## 0. A MATRIZ REAL — medida ao vivo em 2026-10-07

`docs/aliexpress/ACCESS_MATRIX.csv` — **568 APIs sondadas contra a
plataforma**, sem token: a plataforma responde o ESCOPO antes da
SESSÃO, então `InsufficientPermission` e `MissingParameter` são
respostas de permissão (veredito ACCESS: a plataforma reclamou do
corpo, não do escopo). O `probe-api --permission-only` automatiza isso
e é retomável.

**Resultado: 31 ACCESS · 525 NO_ACCESS · 11 NO_PATH · 1 ERROR.**

O que o app PODE chamar (todo o resto está bloqueado pelo grupo
`AliExpress-dropship` — ver console: só `System Tool` + `AliExpress-dropship`,
status **Test**):

**O núcleo DS que já usamos** — `ds.text.search`, `ds.product.get`,
`ds.freight.query`, `ds.order.create`, `ds.order.afterpay`,
`ds.order.tracking.get`, `trade.ds.order.get`, `/auth/token/*`.

**O que NUNCA usamos e PODE chamar — as alavancas reais:**

| API | O que dá | Por que importa |
|---|---|---|
| `aliexpress.logistics.buyer.freight.calculate` | frete REAL do lado do comprador, por destino | **é a Onda 5 inteira**: substitui a estimativa `ML_PLANNING_SHIPPING_CENTS` por cotação real, via uma API que o app TEM |
| `aliexpress.product.ladder.price.calculate` / `.update` | preço **escalonado por quantidade** | desconto por volume com o portão de margem do `promo` |
| `aliexpress.product.wholesale.query` / `.supplySigned` | preço de atacado | mais um dado de custo real |
| `aliexpress.ds.feed.itemids.get` | feed de recomendação | estava na lista de fluxos originais (recommend/feed) |
| `aliexpress.ds.image.searchV2` | busca por imagem | sourcing sem keyword |
| `aliexpress.ds.product.specialinfo.get` | dados extras do produto | enriquece o listing |
| `aliexpress.customize.product.*` (4) | customização de produto | capacidades novas |
| `aliexpress.member.ds.orderdata.save` | dados de pedido do membro | integração pós-venda |
| `com.aliexpress.pay.auth` / `pay.group` | pagamento | fecha a trinca cotação→pedido→pagamento |

**O que está bloqueado (525):** todo o lado vendedor POP — as Ondas 1–6
do estudo (`solution.*`, `postproduct.*`, `marketing.*`,
`product.diagnosis.*`, `product.freight.price.*`, `trade.redefining.*`,
`trade.seller.order.*`, `logistics.redefining.*`, `global.*`,
`evaluation.*`, `pop.choice.*`, `freight.redefining.*`). O código
construído nelas fica **dormant** — correto contra o contrato, pronto
para ligar quando o app ganhar o grupo de permissão.

**`/ai/*` (11): `NO_PATH` no gateway global** — o portal que serve
api-sg não conhece esses paths com credencial assinada (sem credencial
responde `MissingParameter`, com credencial responde
`InvalidApiPath`/`NO_PATH`); 1 respondeu `ResultMappingException`
(path existe, mapeamento quebrado). IA de listing só no portal CN ou
com o app certo.

**Bugs REAIS que a medição encontrou no código (já corrigidos):**
1. `_query_qualifications` fazia **POST** em APIs `get`-only
   (`category.qualifications.list`) — provado ao vivo: POST →
   `UnsupportedHTTPMethod`, GET → `InsufficientPermission`. Nunca
   funcionaria para nenhum app.
2. `order_list` enviava filtros fora do `param1` onde a doc os declara.
3. `delete_promotion_products` usava o nome de DTO errado
   (`param_limited_disc_product_input_dto` ≠
   `param_aeop_limited_disc_product_id_d_t_o`).
4. `price_task_detail` enviava `currency`, que o contrato não declara.

O **contract lint** (`tests/runtime/test_contract_lint.py` +
`runtime/commands/contract_lint.py`) mantém o gateway em ZERO
divergências contra os 557 contratos, offline. Os quatro bugs acima
foram pegos por ele ou pela sondagem — nenhum por leitura de código.

---

## B1. Preço, margem e frete

### B1.1 O gap real: preço/estoque unitário por SKU

Hoje o gateway usa **batch** (`aliexpress.solution.batch.product.*.update`,
`gateway/aliexpress.py:520` e `:535`), 20 produtos por chamada. O batch
devolve `update_success` booleano e **engole o motivo da recusa**. As APIs
unitárias devolvem o motivo:

| API | Params | Saída |
|---|---|---|
| `postproduct.redefining.editsingleskuprice` | REQ `product_id`, `sku_id`, `sku_price`; opt `sale_price` | `modify_count`, `error_code`, `error_details[]` |
| `offer.product.skuprices.edit` | `product_id`, `sku_id_price_map` (`{"id1":price1}`) | `modify_count`, `success` |
| `postproduct.redefining.editsingleskustock` | `product_id`, `sku_id`, `ipm_sku_stock` | `modify_count` |
| `postproduct.redefining.editmutilpleskustocks` | `product_id`, `sku_stocks` (`{"id":n}`) | `modify_count` + erros |

**A taxonomia que o batch esconde** (citada da própria doc):

```
1307001032  The merchant does not have the permission to ship
13080013    It's necessary to add the retail price
13080044    The daily promotional price must be 50% greater than ...
ISP ERROR   SKU零售价低于货值            ← preço de venda ABAIXO do valor de custo
            商品处于审核中/锁价          ← em auditoria / preço travado
13656018    卖家账号操作权限已被平台暂停   ← permissão suspensa
isv.13CHK_SKU_LOGISTIC_ATTR_EMPTY  atributos logísticos mudaram — recarregar
```

Consequência prática: hoje um preço que a plataforma **rejeita** por estar
abaixo do valor de custo passa por sucesso. Com a API unitária, a
recusa vira um erro nomeado — e "abaixo do valor de custo" é
informação de negócio (margem insuficiente), não exceção técnica.

Bônus: `sku_price` e `sale_price` são campos separados. O batch trata
preço como um valor só; o unitário separa **preço de venda** de **preço
promocional** — que é exatamente o par que uma promoção manipula (B2).

⚠️ `offer.product.edit` exige o objeto **completo**: a doc avisa que se
qualquer campo for omitido no envio, a API **rejeita**. Editar "só o
preço" por ali significa reenviar o produto inteiro.

### B1.2 Diagnóstico de preço e frete (as APIs mais novas: 2026-03-06)

| API | O que faz |
|---|---|
| `product.task.product.list` | Lista tarefas de produto → devolve `task_id` |
| `product.task.type.query` | Tipos de tarefa |
| `product.price.task.detail` | Diagnóstico: `suggestion_list[]`, `percent` (melhoria), `price_diagnosis_problem_desc[]`, `md5hash` (reenviar assim), `new_logistics_template` |
| `product.freight.price.detail` | Diagnóstico de **frete** por SKU: `suggest_country_list`, `special_type` (pure electric, weak magnetic), `error_message` |
| `product.freight.price.save` | **Aplica** o frete sugerido (`sku_freight_mapping_list[]`) |
| `product.price.line.calculate` | Calcula a regra de cobrança de frete exposta |
| `freight.redefining.calculatefreight` | Simulação de frete por peso/dimensão: REQ `height`, `weight`, `count`, `freight_template_id`, `is_custom_pack_weight`, `width`, `length`, `country` → `service_name`, `freight`, `standard_freight` |
| `freight.redefining.recommendFreightTemplate` | **AI** — recommend template por SKU. Parâmetros `compressFlag`/`compressedData` comprimidos; erro `ISV_GRAY_CHECK_FAILED` (gray-list) |

Isto fecha o ciclo mais caro do negócio: hoje o frete do anúncio é uma
**estimativa** (`ML_PLANNING_SHIPPING_CENTS`). A plataforma tem o modelo
real, por SKU, com sugestão de melhoria e lista de países. Com acesso, o piso de
preço passa a ser um dado, não uma suposição.

### B1.3 Ler o que está realmente salvo

`offer.product.query` (QPS 20 por seller) devolve o produto inteiro:
`product_status_type` (`onSelling/offline/auditing/editingRequired`),
`ws_display` (motivo da baixa: `user_offline`, `expire_offline`,
`punish_offline`, `violate_offline`), **`aeop_national_quote_configuration`**
(a config de preço por país efetivamente salva), `hscode`, `tax_type`,
`ladder_price` (preço escalonado por quantidade), `aeop_qualification_struct_list`,
`add_unit`/`add_weight`/`base_unit` (venda a peso).

Duas utilizações imediatas:
1. **`auditing` é estado que o pipeline precisa respeitar** antes de
   batch-editar preço/estoque.
2. `aeop_national_quote_configuration` fecha a verificação do que o
   `listing_factory` **pretende** salvar contra o que **está** salvo.

---

## B2. Promoções

Dez APIs. A alavanca mais direta de margem do seller POP.

### Leitura (saber o que está em promoção)

| API | Params | Devolve |
|---|---|---|
| `marketing.storepromotions.list` | REQ `promotion_type`, `current_page`, `page_size`; opt `promotion_name`, `promotion_id`, `status` | `data_list[]`: `promotion_id`, `status` (`NotStarted/Ongoing/Invalid/Finished`), `start_time`, `end_time` |
| `marketing.storepromotions.querybyproduct` | `product_id` | `promotion_list[]` **do produto** |
| `marketing.storepromotion.products.query` | REQ `promotion_id`, `page_no`, `page_size` | `product_list[]` da atividade |
| `marketing.redefining.getactlist` | `status` (`not_started/releasing/release_end/closed`), faixa de datas | `activity_list[]` de cupons |
| `marketing.redefining.findsellercouponactivity` | — | cupons do seller |

`promotion_type` aceita: `ProductDiscount`, `BundleDeals`, `GroupBuy`,
`OrderQuantityDiscount`, `OrderPriceDiscount`, `FreeShipping`.

### Escrita (criar/ajustar)

| API | Params | Erros que importam |
|---|---|---|
| `marketing.limitdiscountpromotion.create` | REQ `promotion_name`, `promotion_start_time`, `promotion_end_time`, `has_promo` | `40031` sem permissão · `GMP-F-0010` período < N dias · `GMP-F-0005` início no passado · `GMP-B-0400` sem investimento |
| `marketing.limitdiscountpromotion.edit` | — | — |
| `marketing.limiteddiscountpromotion.addpromotionproduct` | REQ `promotion_id`, `product_objects[]` | `40001`/`40011` product id illegal; retorno traz `conflict_products[]` |
| `marketing.limitdiscountpromotionproduct.edit` | REQ `promotion_id`, `product_objects[]`; opt `store_club_discount_rate` | idem |
| `marketing.limitdiscountpromotionproduct.del` | — | — |

### Como isso vira mecanismo, não bot

O motor já tem o que decide: `compute_margin` (`core/formula.py`) e
`MARGIN_FLOOR_PERCENT` (`market/arbitrage.py`). Regra implementada em
`market/promotions.py`:

> Promoção só é criada se `net_margin` **depois** do desconto continuar
> acima de `MARGIN_FLOOR_PERCENT`. O desconto é um **input** do cálculo,
> nunca um ajuste depois.

`evaluate_discount` pergunta a `cash_flow.calculate_cash_flow` — a mesma
função que precifica toda outra venda — em vez de criar uma segunda
fórmula de margem. Se as duas divergissem, este módulo estaria errado;
derivar do cash_flow torna isso impossível por construção.

`max_safe_discount_percent` responde "quanto posso dar?" por **lower
bound** (a viabilidade é monotonicamente crescente em `discount`, já que
`discount` é o que o comprador paga). Resolvido sobre `evaluate_discount`,
não por fórmula fechada: o cash_flow desconta comissão, taxa de
pagamento, saque e provisão de devolução, e uma fórmula derivada à mão
divergiria dos livros assim que qualquer um desses mudasse.

### 🔴 A armadilha do `discount` (o achado mais caro do estudo)

A doc **não declara** a semântica. A única definição é o exemplo dela:
`product_discount_list: [{"discount": 90, "terminal": "MOBILE"}]`.
Na convenção do comércio chinês (打9折), **90 = o comprador paga 90%** —
10% de desconto.

Isto é o **oposto** de `bulk_discount` em `offer.product.post`, onde a
doc é explícita: *"打68折则存32"* (guarda 100−68). Mandar `10` onde
esperava-se `90` é um corte de 90% no preço — e nenhum erro aparece.

Por isso a conversão mora em **uma** função nomeada (`pay_percent`), e
`promotion_object` **valida no ponto de construção**: um `discount` 0 ou
>100 nunca chega à API como número aceito em silêncio.

`conflict_products[]` no retorno entra em `PromotionWrite`: com conflito,
`applied` é **False**, mesmo com `is_success: true`. Uma chamada que
"deu certo" pode ter deixado o produto fora da promoção — e silêncio ali
é margem que se perde sem ninguém ver.

### Executando (`python -m mape promo`)

A sequência é a documentada — criar a promoção, **depois** adicionar os
produtos (promoção sem produto não é desconto) — e cada etapa tem uma
garantia:

```bash
python -m mape promo --product-id 1000005237852 \
    --list-price 19.99 --supplier-cost 7.50 --freight 3.00      # dry-run
python -m mape promo --product-id 1000005237852 \
    --list-price 19.99 --supplier-cost 7.50 --freight 3.00 --apply
```

1. **Dry-run por padrão.** O comando gasta margem; `--apply` é ato
   deliberado. Sem ele, só imprime o veredito.
2. **O portão roda ANTES da rede.** Uma recusa nunca chega à
   AliExpress — criar a promoção e só então descobrir que a margem não
   fecha deixaria uma promoção viva que ninguém pode bancar.
3. **A confirmação é uma releitura.** Após adicionar, o comando chama
   `product_promotions` e confere que a plataforma agora lista o
   produto. Confiar na própria标志 de sucesso da escrita é exatamente
   a suposição que perdeu margem antes.

Saída típica:

```
  Produto 1000005237852 | lista 19.99 | custo 7.50 | frete 3.00
  desconto máximo seguro: 75% (o comprador paga 75%, ou seja 25% off)
  ✓ 14.99 (−5.00) | net 2.26 (20.28%) | sobra 2.26 acima do piso
```

⚠️ **O `discount` ainda não foi validado ao vivo.** A conversão vem do
exemplo da doc, não de uma chamada real. Antes de `--apply` em
produção, criar uma promoção de teste com `--apply` e conferir o preço
na plataforma.

---

## B3. Listing e conversão

### B3.1 Geração de texto por IA

| API | REQ | Opt | Notas |
|---|---|---|---|
| `ai/product/title/generation` | `targetLanguage`, `productName`, `productCategory[]` | `productDescription`, `generateCounts` (1–6), `productKeyword[]`, `itemSpec` | até 6 variações |
| `ai/product/description/generation` | `targetLanguage`, `productTitle`, `productCategory` | `productKeyWords[]`, `itemSpecs` (CPV `K:V`), `productDescription` | doc: "提升商品转化率" |
| `ai/multimodal/product/feature/extraction` | `requestParams{imageUrl \| imageBase64}`, `platform` (`AliExpress`) | `productTitle` | **infere categoria e atributos da foto** |

Erros (idênticos nos três): `501` rate limit · `700` invalid input ·
`801` model failed · `1000` sensitive data · `1001` content control ·
`1002` risk filter. `703`/`701`/`704` são só de imagem.

Encaixe: `designer/listing_factory.py` monta hoje `solution.product.post`
com o texto que veio do DS. `targetLanguage` casa com o
`MarketContext.language` do listing multi-país — a mesma peça de texto,
gerada por idioma, é o que a doc promete.
`feature/extraction` ataca o ponto mais frágil do `offer.product.post`:
`aeop_ae_product_propertys` (atributos obrigatórios, erro
`isv.07004007...`).

✅ **Transporte: o mesmo GOP (verificado ao vivo).** Uma sondagem sem
credencial em `{BASE}/rest/ai/product/title/generation` respondeu **200**
com o envelope GOP (`{"type":"ISV","code":"MissingParameter","message":
"...app_key..."}`), enquanto as variações sem `/rest` deram 404. Ou
seja: `{BASE}/rest{path}` — o `_post` assinado existente serve, sem
cliente novo. (Minha hipótese anterior de "precisa de cliente
separado" estava errada; o dado do sonda corrigiu.)

`chargeable: true` é a outra metade da história e rege o módulo
(`designer/ai_copy.py`):
- **valida antes de ligar.** `productName` e `productCategory` são REQ;
  ligar para ser recusado gasta cota à toa.
- **cache por hash das entradas** (`data/ai_cache/`): re-rodar um
  listing não re-compra o mesmo texto. Cache danificado = miss, cache
  não gravável = lentidão (nunca falha de listing).
- **seis variantes custam uma chamada** (`generateCounts` 1–6), não seis.
- **501 (rate limit) é retentado; 700/801/1000/1001/1002 não.** Uma
  recusa permanente repetida só gasta cota para receber a mesma
  resposta.
- O envelope **não é o do GOP**: sucesso não tem `code`, tem
  `resCode`/`success`/`data`. Ler com as regras do GOP daria toda
  resposta como falha.

### B3.2 Imagem (26 APIs `/ai/image/*`)

`background/generation/batch`, `image/removal`, `cropping`, `cut/out`,
`cut/iframe`, `super/resolution`, `translation` (traduz texto na imagem),
`specify/detection`, `Human/Detection`, `virtual/try/online` +
`virtual/model/generation/batch`, `livechat/translation/and/polishment`,
`text/marco/translator`, `review/auto/reply`, `marketing/generate`.

Todas `chargeable`. Relevância comercial: **remoção de fundo** e
**super-resolution** atacam a qualidade de foto — o principal driver de
conversão em marketplace, e `offer.product.post` exige JPEG <5MB, >800×800,
razão 1:1–1:1:3.

### B3.3 Gate de qualidade

| API | Devolve |
|---|---|
| `product.diagnosis.queryProblem` | tipos de problema (`problem_type`, `problem_description`) |
| `product.diagnosis.pageQueryProblem` | `operate_status` (0 pendente), `optimization_suggestion`, `product_impact`, `product_id`, `main_picture` |
| `product.diagnosis.result.list` | `optimized_product_list`, `total_count` |

Cada `optimization_suggestion` é a plataforma dizendo o que aumenta
conversão no produto. Implementado em `market/quality.py`:

- **O portão roda DEPOIS de montar o payload e ANTES de postar.** Um
  produto bloqueado ainda gera payload salvo para o operador corrigir à
  mão — o portão recusa PUBLICAR, não preparar.
- `operate_status` 3 (已忽略, ignorado pelo seller) **não bloqueia**: a
  plataforma já registra que um humano olhou e aceitou. Um portão que
  recusasse viraria a decisão de uma pessoa.
- Status 0/1/2 bloqueiam, com a sugestão da plataforma no motivo.
- **Ausência de diagnóstico não é aprovação.** Produto fora da fila
  publica com `known=False` e o motivo dizendo que é ausência — porque
  um portão de qualidade quebrado não pode parar um pipeline que
  funciona (e é esse medo que faz as pessoas ignorarem o portão).
- A fila vem **inteira em uma chamada** e é indexada em memória
  (`queue_gate`). Buscar a fila por produto seria N× as chamadas pela
  mesma resposta.
- Se o portão **lançar exceção**, o resultado é `unknown` — nunca uma
  queda do publisher.

```bash
python -m mape quality --types                  # o que a plataforma verifica
python -m mape quality --status 0               # a fila de pendentes
python -m mape listing-factory --sku AE-1005 --quality-gate --publish
```

⚠️ Só vale para **produtos POP seus** (não para produto DS de terceiro).

`postproduct.redefining.findaeproductprohibitedwords` (título, keywords,
atributos, descrição) está marcada *"暂停维护，返回空集合"* — retorna vazio.
Serve como aviso, **não** como bloqueio.

---

## B4. Operação e risco

### B4.1 Pedido (seller POP) — complementa o `ds.order.afterpay`

`trade.redefining.findorderbaseinfo` devolve `order_status`, **`fund_status`**
(`NOT_PAY/PAY_SUCCESS/WAIT_SELLER_CHECK`), **`issue_status`**
(`NO_ISSUE/IN_ISSUE/END_ISSUE`), **`frozen_status`** (`NO_FROZEN/IN_FROZEN`),
`loan_status` (放款), `logistics_status`. Também
`findorderlistsimplequery`, `findordertradeinfo`, `findorderreceiptinfo`.

**`issue_status=IN_ISSUE` é uma ordem com disputa aberta** — mexe no lucro
e o motor de margem precisa saber. Hoje a linha do pedido guarda
`landed_cost_cents` e `realized_margin_cents` (`core/contracts.py`) mas
não tem um campo de disputa.

### B4.1b O que a disputa faz com a margem (implementado)

`issue_status = IN_ISSUE` significa que a plataforma pode reter o
valor. A margem que Mape registra (`realized_margin_cents`) **deixa de
ser do vendedor** — e isso não estava em lugar nenhum: a linha do
pedido tinha custo e margem, não o estado de risco. Uma disputa
aparecia como nada até virar reembolso.

`OrderFlow.sync_risk` grava três fatos que a linha não deduz sozinha:
`issue_status`, `frozen_status`, `fund_status`. Duas regras que os
testes fixam:

- **Query que falha não escreve string vazia.** Vazio é como se
  escreve "sem disputa"; escrever depois de uma falha fabrica
  segurança. A linha fica intacta e o veredito é `unknown`.
- **Disputa não muda o `fulfillment_state`.** O pedido FOI entregue;
  o que está em dúvida é a margem. Reportar disputa como falha de fluxo
  seria um erro de categoria que o leitor não sabe como usar.

`assess()` é deliberadamente estreito: não decide o que fazer com a
disputa (isso é operação/humano), responde só *"o número que guardamos
é o número que o vendedor fica?"*

### B4.2 Cancelamento

`trade.seller.order.acceptcancel` / `refusecancel` (REQ `order_id`, opt
`buyer_login_id`) → devolvem `result.target`. Cancelamento aceito devolve
o estoque; recusar pode gerar disputa. Decisão suportada por
`findorderbaseinfo` + a regra de margem.

### B4.3 Logística e pós-venda

`logistics.redefining.querytrackingresult` (REQ `logistics_no`,
`service_name`, `out_ref`, `to_area`, `origin="ESCROW"`) → `details[]` com
**`action_code`** (`CONSIGN`, `OM_CONSIGN`, `GTMS_ASN`, `PU_PICKUP_SUCCESS`,
`PU_PICKUP_FAIL`…) e `official_website`. `status` está **deprecado** — a doc
manda usar `action_code`.

⚠️ `to_area` usa **ISO 3166-2** (`"FJ,Fiji;FI,Finland;FR,France"`), não
ISO-2 simples: exige mapa de região da `province` do pedido.

Pós-venda: `evaluation.listorderevaluation.get` (REQ `parent_order_ids[]`,
até 50) → estrelas, texto e datas de comprador e vendedor;
`appraise.redefining.savesellerfeedback` responde review;
`ai/review/auto/reply` responde sozinho.

---

## B5. Escala multi-país

`global.product.*` (query, list, create, update, online, offline, price,
stock), `global.category.tree.list`, `global.category.attributes.list`,
`global.hscode.forecast.query`, `global.mediacenter.*` (12: upload/list
de imagem e vídeo, `video.uploadbyurl`), `global.publish.task.*`.
Escolha: `pop.choice.*` (12, semi-managed), `choice.product.*` (8,
fully-managed).

`hscode.forecast.query` + `tax_type` (`1` sem imposto, `2` com imposto) +
`aeop_national_quote_configuration` dão a base para o `MarketContext` sair
de "preço fixado" e ir a "preço por país **verificado**".

---

## O que NÃO investir

| Família | Motivo |
|---|---|
| `data.redefining.*` (6) | marcadas *"暂停维护，不推荐使用"*, `(试用)`. Vendas/exposição diárias fora de manutenção. Para dado, use `ds.text.search` (`sort=orders,desc`) e `solution.product.list.get`. |
| `ascp.*` (59), `cainiao.*` (26) |supply chain / Cainiao — programas com enrollment; valor para quem opera estoque próprio. |
| `arise.*` (33) | MIRAVIA — outro marketplace; só faz sentido se a operação entrar nele. |
| `taobao.vas.*`, `aepay.*`, `com.alibaba.aidc.*` | serviço financeiro/marketplace de serviços; fora do fluxo. |
| `ae.merchant.assortment.*` | seller center assortment/plan — sem uso no fluxo de compra. |
| `recommendFreightTemplate` sem solver gray-list | erro `ISV_GRAY_CHECK_FAILED` é pré-condição de conta, não bug. |

**Frescura como sinal:** dos 557 contratos, 263 são de 2022 (a "geração
redefining"), 96 de 2024, 82 de 2023, 63 de 2025 e **53 de 2026**. As mais
novas (`product.freight.price.*`, `product.price.*`, `product.task.*`,
`freight.redefining.recommendFreightTemplate`) são o que a plataforma
involvida agora — é por aí que vale investir.

---

## Ondas de implementação

| Onda | Escopo | Risco | Retorno |
|---|---|---|---|
| **0** | `probe-api` + `ACCESS_MATRIX.csv` | zero (read-only) | destrava a decisão de todo o resto |
| **0** ✅ | `probe-api` + `ACCESS_MATRIX.csv` — **feito** (falta rodar: token expirado) | zero | destrava a decisão |
| **1** ✅ | Preço/estoque unitário por SKU (`SkuWriteOutcome`); `sku_price` separado de `sale_price` — **feito** | baixo | para de perder preço rejeitado |
| **2** ✅ | Promoções: semântica do `discount`, gate por `cash_flow`, `max_safe_discount_percent`, `conflict_products` — **feito** (domain + gateway + `python -m mape promo`, dry-run por padrão) | baixo | margem direta |
| **3** | Gate `product.diagnosis` antes de publicar/editar | baixo | para de才是最em produto ruim |
| **4** ✅ | IA de listing: `designer/ai_copy.py` + `--ai-copy`/`--ai-languages` no `listing-factory` (opt-in, cacheado). Transporte GOP verificado ao vivo | médio (`chargeable`) | conversão |
| **5** ✅ | Frete seller-side por SKU (`product.freight.price.*` / `product.price.*`, 2026-03-06) — `market/seller_freight.py` + 9 métodos no gateway; o benchmark passa a usar a COTA quando ela existe | médio (`recommendFreightTemplate` tem gray-list) | o piso deixa de usar uma estimativa fixa |
| **6** ✅ | Risco do pedido: `findorderbaseinfo` + `acceptcancel`/`refusecancel` — `market/order_risk.py`, `OrderFlow.sync_risk`, colunas `issue_status`/`frozen_status`/`fund_status`, `mape order-risk` / `mape order-cancel` | baixo | disputa deixa de ser invisível |
| **6** | `issue_status`/`frozen_status` no pedido; `acceptcancel`; `action_code` no tracking | médio | blindar margem |

Cada onda: método no `gateway/aliexpress.py` → teste com mock no formato
exato da doc → teste de integração → suíte.