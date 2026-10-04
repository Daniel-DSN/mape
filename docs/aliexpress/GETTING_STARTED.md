# AliExpress Open Platform — Getting Started / App Registration

> **Fonte:** doc oficial openservice.aliexpress.com (capturada 2026-10) — o fluxo de onboarding que JÁ completamos:
> ri
## 1. Become a developer
- Create AEOP Account em openservice.aliexpress.com → email + código de verificação (cuidado com spam) → senha + Developer Agreement ✓ FEITO (conta AEOP do desenvolvedor — e-mail nunca versionado)
- Complete Your Profile (User ID → Profile): tipo de dev + documentos → **revisão da equipe AliExpress** (obrigatória para produção online) ✓ Nosso submit está "Under Review" (2-5 dias úteis)

## 2. Register an application — categorias
| Categoria | A quem serve | Dropshipping? |
|---|---|---|
| Commercial Developer | ISV comercial, serviços para sellers | **NÃO** |
| Seller-inhouse Developer | Seller assando a própria app | próprio uso |
| **Dropshipping Developer (Individual/Corporation)** | **Nosso caso** — Individual aceita sem CNPJ | ✓ |
| Affiliates Developer (Individual/Corporation) | marketing de afiliados | não |

**Regras da doc:**
- Uma app por categoria ("only 1 application for a category")
- Aplicação de categoria: Reason field + anexo (plano de negócio/fluxo) → status Pending → revisão admin
- Após aprovação da categoria → Create App (nome, callback URL, logo opcional)
- App Overview = lista com App Key + categoria + status

## 3. App Key & App Secret
- App Key = identidade pública da app (obrigatória em TODAS as chamadas)
- App Secret = assinatura criptográfica (NUNCA compartilhar)
- Visível na página Overview após Manage; **Reset** do secret com campo "Old Secret Expires In" (horas)
- Após reset: atualizar a aplicação imediatamente

> **Nosso estado:** App Key 549672 / Secret no vault (.env) — mesma conta Google/AliExpress.

## 4. Request API Permission (API Permission Groups)
- Apps só chamam APIs de grupos AUTORIZADOS (o gateway nega sem permissão)
- Uma categoria contém vários grupos; alguns ativos ao criar, outros precisam de Apply
- Status: Active (padrão ou aprovado) vs Inactive (precisa de pedido)
- Pedido: nome do grupo → quais APIs → Apply → Reason → OK
- **Trade-off nosso:** Dropshipping vem ativo (DS group). Se um dia precisarmos de Product Listing (POP Seller), pedimos o grupo aliexpress.solution.product.*

## O que aprendemos pro roadmap:
1. Secret reset com grace period = nossa credencial de emergência já pode rodar
2. Permission groups = o próximo degrau quando quisermos publicar produtos no AliExpress de sellers
3. Documentação viva em docs/aliexpress/ (offline, consultável sem internet)
