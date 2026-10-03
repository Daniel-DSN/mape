# AliExpress Open Platform — Global APIs Overview (POP & Direct)

> **Fonte:** docs oficiais openservice.aliexpress.com (capturadas 2026-10)
> Escopo: dois modelos de integração — POP (marketplace vendedor próprio) e Direct (local service).
> Filosofia doc: "These APIs cover all standard ERP software features. Living document, updated regularly."

## AUTHORIZATION
| Path | Função |
|---|---|
| `/auth/token/create` | Access Token via OAuth 2.0 (callback URL deve ser HTTPS) |
| `/auth/token/refresh` | Refresh silencioso do Access Token (o Refresh Token tem vida própria) |

## SELLER (商家)
| Path | Função |
|---|---|
| `global.seller.channel.info.get` | Lista de channel_seller_id do seller (multi-loja); single-store: same = seller_id |
| `aliexpress.merchant.profile.get` | Perfil do merchant (produtos, moeda de liquidação) |
| `aliexpress.merchant.manufacture.detail` | Detalhe do fabricante |
| `aliexpress.merchant.Address.list` | Endereços de devolução/envio do seller (só seu armazém, o do platform não vem aqui) |
| `aliexpress.merchant.msr.detail` / `.list` | Responsáveis no exterior (EU/GDPR) |

## CATEGORY (类目)
| Path | Função |
|---|---|
| `aliexpress.category.tree.list` | árvore de categorias (category_id=0 => root), `only_with_permission=true` filtra por seller |
| `aliexpress.category.redefining.getchildattributesresultbypostcateidandpath` | atributos de categoria para form de publicação |
| `aliexpress.category.itemQualification.list` | requisitos da qualificação do produto |

## IMAGE BANK (图片银行) — upload obrigatório antes de publicar!
| Path | Função |
|---|---|
| `aliexpress.photobank.redefining.uploadimageforsdk` | upload de imagem externa → URL AE (SEM isso o post recusa!) |
| `aliexpress.photobank.redefining.listimagepagination` | lista as imagens |
| `aliexpress.photobank.redefining.delunusephoto` | deleta imagem sem uso (não quebra produtos que a usam) |

## FREIGHT TEMPLATE (运费模版)
| Path | Função |
|---|---|
| `aliexpress.freight.redefining.listfreighttemplate` | templates de frete para publicação |

## POP-PRODUCT MANAGEMENT (本地POP商品)
| Path | Função |
|---|---|
| `aliexpress.solution.product.post` | PUBLICA produto (title/category/price/stock/images/freight_template obrigatórios) |
| `aliexpress.solution.product.edit` | EDIT integral (campos não enviados são APAGADOS — cuidado) |
| `aliexpress.solution.product.list.get` | lista paginada (id, título, status) |
| `aliexpress.solution.product.info.get` | detalhe completo do produto |
| `aliexpress.postproduct.redefining.createproductgroup` / `.setgroups` | grupos de produtos |
| `aliexpress.product.productgroups.get` | lista grupos |
| `aliexpress.postproduct.redefining.offlineaeproduct` | despublica |
| `aliexpress.postproduct.redefining.onlineaeproduct` | publica |
| `aliexpress.solution.batch.product.delete` | delete irrecuperável |
| `aliexpress.solution.batch.product.inventory.update` | bulk stock (1 depósito) — NUNCA concorrente por produto |
| `aliexpress.solution.batch.product.price.update` | bulk price |
| `aliexpress.solution.product.multi.stock.update` | bulk stock múltiplos depósitos |
| `aliexpress.solution.product.inventory.query` | consulta inventário POP |
| `aliexpress.product.bind.brandmanufacturer` | liga produto a fabricante/responsável EU |
| `aliexpress.product.eancode.info.query` | detalhe de EAN |
| `aliexpress.solution.merchant.profile.get` | nome/url da loja |
| `aliexpress.solution.hscode.query` | HS Code por categoria (logística/fiscal) |
| `aliexpress.sale.prop.sequence.list` | ordem de atributos de venda |

## DIRECT-PRODUCT MANAGEMENT (本地托管)
| Path | Função |
|---|---|
| `aliexpress.local.service.product.post` / `.edit` / `query` / `status.update` / `stocks.update` / `stocks.query` / `prices.edit` | CRUD completo (as mesmas regras de full-edit do POP) |
| `aliexpress.local.service.seller.self.hscode.query` | HS Code próprio |
| `aliexpress.local.service.plat.hscode.query` | HS Code recomendado pela plataforma |
| `aliexpress.local.service.product.inventory.invitation.*` | convites de estoque (aceitar/rejeitar com motivos categóricos) |

## ORDERS & TRANSACTION (订单&交易)
| Path | Função |
|---|---|
| `aliexpress.trade.seller.orderlist.get` | lista de pedidos (por canal/tempo/estado, paginado) |
| `aliexpress.trade.new.redefining.findorderbyid` | pedido completo por ID |
| `aliexpress.solution.order.receiptinfo.get` | informação do destinatário |
| `aliexpress.trade.seller.order.decrypt` | DESMISTIFICA endereço mascarado (privacidade GDPR!) |
| `aliexpress.trade.redefining.verifycode` | resgate virtual code |
| `aliexpress.trade.redefining.sendcode` | envia virtual codes (recomendado criptografar) |

## RETURN & REFUND (逆向 — disputas)
| Path | Função |
|---|---|
| `aliexpress.issue.issuelist.get` | lista de disputas do seller |
| `aliexpress.issue.detail.get` | detalhe da disputa |
| `aliexpress.issue.image.upload` | upload de evidência (<2MB, bytes) |
| `aliexpress.issue.solution.agree` | aceitar proposta do comprador (com return_address_id na devolução) |
| `aliexpress.issue.solution.save` | rejeitar + contra-proponer |

## POP-LOGISTICS (本地POP物流) — ASF = logistic fulfillment
| Path | Função |
|---|---|
| `aliexpress.asf.package.shipping.service.get` | rotas disponíveis pro pacote (OBRIGATÓRIO embalar) |
| `aliexpress.asf.order.shipping.service.get` | info logística do pedido (DBS vs platform) |
| `aliexpress.asf.seller.address.get` | endereços do seller (addressId) |
| `aliexpress.asf.local2local.split.quantity.rts.pack` | pack por sub-order (só plataforma) |
| `aliexpress.asf.platform.logistics.rts` | RTS = Ready To Ship (desperta coleta Cainiao 4PL) |
| `aliexpress.asf.platform.logistics.document.query` | busca etiqueta do pacote p/ imprimir |
| `aliexpress.asf.platform.logistics.repack` | cancela pack online |
| `aliexpress.asf.dbs.declareship` | self-ship DBS (precisa do shipmentProviderCode) |
| `aliexpress.asf.local2local.sub.declareship` | self-ship com sub-parcel splitting |
| `aliexpress.asf.dbs.declare.ship.modify` | modificar tracking/provider (≤2xt/10 días) |
| `aliexpress.asf.fulfillment.package.query` | pacotes certificados (90 días, ≤50/consulta) |
| `aliexpress.asf.local.unreachable.preference.*` | política inalcançável: DESTROY ou RETURN com limite |

## DIRECT-LOGISTICS (本地托管物流)
| Path | Função |
|---|---|
| `aliexpress.local.service.supply.shipping.service.get` | rotas de um pedido (DBS/ONLINE) |
| `aliexpress.local.service.supply.batch.declareship` | declaração offline (shippingServiceCode do anterior) |
| `aliexpress.local.service.supply.declareship.modify` | modifica declaração (máx 2x/10 días) |
| `aliexpress.local.service.supply.sub.declareship` | declara com splitting |
| `aliexpress.local.service.supply.split.quantity.rts.pack` | pack split RTS |
| `aliexpress.local.service.supply.platform.logistics.rts` | RTS online |
| `aliexpress.local.service.supply.platform.logistics.document.query` | etiqueta balanceada |
| `aliexpress.local.service.supply.platform.logistics.repack` | cancela pacote plataforma |
| `aliexpress.local.service.supply.seller.address.get` | addressId do seller |

> DBS = seller entrega; ONLINE = plataforma (Cainiao) entrega.

## DROPSHIPPER (DS) — já em nosso gateway
| Path | Função |
|---|---|
| `aliexpress.ds.text.search` | busca de produto (sortBy=orders,desc = campeões) |
| `aliexpress.ds.product.get` | detalhe completo (SKUs, package dims, frete) |
| `aliexpress.ds.order.create` | CRIA pedido DS com autopay + `order_memo` (custom branding!) |
| `aliexpress.ds.freight.query` | cotação de frete DS |
| `/auth/token/create` + `/auth/token/refresh` | OAuth GOP HMAC-SHA256 ✓ implementado |

## REGRAS FIXOHAS que a doc ensinou (o negócio muda):
1. **Full-edit APIs** apagam o que não mandar (product.edit) — nunca omitem campos.
2. **Sem chamadas concorrentes por mesmo produto** (stock/price updates) — o sistema bloqueia.
3. **Imagens só da Photobank** — imagens externas bloqueiam a publicação.
4. **Destinatário mascarado** por GDPR — decrypt só via API oficial.
5. **Brand no pedido DS**: only `order_memo` exists (supplier sees it, customer doesn't directly).
