"""Commercialization plan — Mape as a product.

This module documents the FUTURE commercial structure. For now, Mape
is a single-user tool. When it's ready to sell, the architecture
already supports it:

1. LICENSING (the licensing module designed in the previous project)
   - Google-only login (no passwords)
   - Online license server (Supabase)
   - Chaves temporárias: mensal / trimestral / anual
   - Sessões de 12h (renováveis)
   - Vinculo a conta Google + fingerprint do dispositivo
   - Quarentena para produtos, LICENSE_LOCK para pagamento atrasado

2. PRICING MODEL (suggested)
   - Free: 1 produto, CSV supplier only, no automation
   - Starter (R$ 49/mês): 10 produtos, ML + CSV, manual dropship
   - Pro (R$ 99/mês): unlimited produtos, ML + AliExpress, auto-dropship
   - Enterprise (R$ 199/mês): multi-marketplace, webhook, API access

3. ARCHITECTURE FOR SAAS (already built, just needs activation)
   - tenant_id in all tables (already present in the schema)
   - Postgres/Supabase migration path (persistence is already DSN-driven)
   - Security vault per tenant (credential injection pattern)
   - Multi-supplier routing (Port pattern makes it trivial)

4. WHAT BLOCKS COMMERCIALIZATION (TODO list)
   - User authentication (Google OAuth, single tenant for now)
   - Web interface (the front-end plan exists from the Stitch prototype)
   - Production ML/Aliexpress credentials (sandbox-only for development)
   - Fiscal module (NF-e requires CNPJ)
   - Multi-marketplace adapters (Amazon, Shopee — profiles defined)

None of these are TECHNICAL blockers — they are product decisions
that require the core to prove itself in sandbox first.
"""
