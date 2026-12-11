# Mape

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/frontend-React%20%2B%20TypeScript-61dafb)](frontend/)
[![Tests](https://img.shields.io/badge/tests-959%20passed-brightgreen)](#testes)

**Real margin for every sale — marketplace or counter — with a verdict on whether the product lifecycle advances.**

Mape is a margin and arbitrage system for Mercado Livre + AliExpress: it computes the true margin of each sale (fees, shipping, taxes, supplier cost) and decides by verdict whether the next lifecycle step advances: `PROCEED` / `RECHECK` / `QUARANTINE` / `DISCARD`. Backend in Python / FastAPI / SQLite with 959 tests; dashboard in React + TypeScript + Vite; it also handles dropshipping fulfillment and point-of-sale (PDV).

> Uma fórmula, margens honestas, ciclo de vida do produto com checkpoint.

O Mape calcula a margem real de cada venda (marketplace ou balcão) e decide,
por veredito, se o passo do ciclo de vida avança: `PROCEED` / `RECHECK` /
`QUARANTINE` / `DISCARD`.

## Arquitetura

```
src/mape/
├── core/          núcleo PURO — fórmula, leis, checkpoint, pipeline, contratos
│                  (sem I/O, sem banco, sem rede; só verdade)
├── gateway/       HTTP, OAuth, adaptadores dos marketplaces
├── supplier/      fornecedores (CSV, AliExpress), roteador, estoque local
├── translator/    implementa as Ports do core para cada canal
├── persistence/   engine SQLite, repositórios, unit of work
├── runtime/       orquestrador, PDV, dropship, webhook, scheduler, CLI
├── api/           FastAPI (painel): routers, rate limit, attack shield
├── designer/      montagem de anúncios, SEO, tradução LLM
├── market/        arbitragem, benchmark, cash flow, roteamento de pedidos
├── trends/        agregação de tendências e oportunidades
├── security/      auth, RBAC, vault, auditoria, redação, licenciamento
├── reporting/     relatórios diários/mensais (JSON, append-only)
├── cache/ debug/
```

Regra de ouro: **`core/` não faz I/O**. Conectores alimentam variáveis; o core
nunca pergunta. As Ports estão em `core/contracts.py` e são implementadas por
`gateway/`, `translator/`, `supplier/`, `persistence/` e `trends/`.

Documentos de design e jornada:
- [`DESIGN.md`](DESIGN.md) — fórmula, leis, vereditos, o ciclo do produto
- [`docs/PRODUCT_PATH.md`](docs/PRODUCT_PATH.md) — a jornada ponta a ponta
- [`docs/aliexpress/`](docs/aliexpress/) — referência das APIs do fornecedor
- [`docs/aliexpress/HUB_SETUP.md`](docs/aliexpress/HUB_SETUP.md) — onboarding do usuário AliExpress, passo a passo

## Requisitos

- Python 3.10+
- Node 18+ (apenas para o painel web)

## Backend

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env        # preencha as credenciais
```

Comandos principais (`python -m mape <comando>`):

| Comando | O que faz |
|---|---|
| `auth` | autoriza o Mercado Livre |
| `status` | estado das conexões |
| `run` | ponta a ponta: tendência → source → preço → pedido |
| `source-alibaba` | busca produtos na AliExpress |
| `pdv` | venda de balcão (interativa ou one-shot) |
| `probe-api` | sonda quais APIs o app key pode chamar (corpo vazio, read-only) → `ACCESS_MATRIX.csv` |
| `quality` | fila de qualidade da plataforma: o que ela aponta nos seus listings |
| `promo` | precifica uma promoção (portão de margem, dry-run) e com `--apply` cria na plataforma |
| `dropship` | fulfillment: pedido ML → pedido AliExpress |
| `dropship-status` | status/tracking de um pedido na AliExpress (com `--external-id`, persiste o tracking) |
| `dropship-pay` | paga um pedido AE já criado (`ds.order.afterpay`; nunca paga duas vezes) |
| `listing-factory` | anúncio global POP (`--publish`/`--online` no AE; trava nas qualificações da categoria, `--skip-qualifications` p/ ignorar) |
| `listing-categories` | PASSO 1 do guia POP: categorias em que você pode anunciar |
| `listing-attributes` | PASSO 2: atributos obrigatórios da categoria |
| `listing-update` | PASSOS 7/8: empurra preço/estoque do anúncio |
| `listing-edit` | PASSO 10: edita campos do anúncio (JSON parcial) |
| `listing-delete` | PASSO 10: apaga o anúncio (irreversível, `--yes`) |
| `listing-status` | lê a verdade do anúncio (info.get / list.get) |
| `listing-groups` | lista grupos do produto / vincula (`--set`) |
| `listing-qualifications` | exigências da categoria (docId 1017; `--item` → 1747) |
| `schedule` | recheck periódico dos produtos ativos |
| `report` | imprime os livros: DRE e balancete |
| `control` | painel do negócio de uma olhada |
| `panel` | sobe a API do painel (FastAPI + uvicorn, porta 8000) |

### Testes

```bash
pytest            # 959 testes
```

### API do painel (o que o front consome)

Sobe com `python -m mape panel` (porta 8000, `/docs` tem a lista completa).
Endpoints de mercado adicionados para a camada de dados do painel:

| Rota | O que faz | Papel |
|---|---|---|
| `POST /v1/catalog/search` | mesmo produto, todos os fornecedores (clusters) | admin |
| `POST /v1/arbitrage/search` | mesmo produto em dois países | admin |
| `POST /v1/benchmark` | nosso piso vs preço medido do mercado | admin |
| `POST /v1/market/cash-flow` | cada centavo de uma venda | admin, contador |

As três primeiras exigem o app/token da AliExpress (`deps.aliexpress_client`
responde 503 com instrução quando falta); o cash-flow é matemática pura.

## Frontend

Painel React + TypeScript + Vite (`frontend/`), proxy `/v1` → `localhost:8000`.

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
npm run build      # typecheck + build de produção
npm run lint       # oxlint
```

Rotas do SPA (shell com menu lateral, `react-router`):

| Rota | Página |
|---|---|
| `/` | catálogo: busca na AliExpress (o mesmo produto em cada loja) + suas oportunidades |
| `/products/:sku` | detalhe: fornecedores, benchmark, arbitragem, cash flow e como anunciar |
| `/trends` | radar de tendências + fontear para o catálogo |
| `/orders` | pedidos + processamento de devolução |
| `/pdv` | caixa: carrinho, pagamento, cupom e gaveta (sangria/reforço) |
| `/stock` | níveis de estoque + alertas de ruptura |
| `/reports` | DRE, balancete e painel de controle |
| `/system` | ciclo de recheck, trilha de auditoria e cache do painel |

## Dados

Tudo que é runtime fica em `data/` (ignorado pelo git): `mape.db` (SQLite),
`data/reports/YYYY/MM/` (relatórios JSON), `data/vault/` (credenciais),
`data/listings/` (o `attribute_list` do anúncio vem de `data/listing_attributes.json`). Nenhum teste escreve fora de `tmp_path`.
