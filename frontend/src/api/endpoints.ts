/** API endpoints — one function per backend endpoint, fully typed. */

import { http } from './client'
import type {
  CatalogBadge,
  CatalogDetail,
  CatalogPage,
  CatalogSupplier,
  FxRate,
  AliexpressCompareResult,
  AliexpressCountry,
  AliexpressApiStatus,
  AliexpressCategoriesResult,
  AliexpressCheckResult,
  AliexpressSearchResult,
  AliexpressSupplier,
  AliexpressTestResult,
  ArbitrageOpportunity,
  AuditTrail,
  BenchmarkResult,
  CashFlowResult,
  ControlPanel,
  DRE,
  HealthStatus,
  Order,
  PdvCartPreview,
  PdvSaleResult,
  PdvSessionCloseResult,
  PdvSessionInfo,
  Product,
  ProductCluster,
  Opportunity,
  SchedulerResult,
  StockView,
  TrialBalance,
  Trend,
  UserSession,
  WebhookResult,
} from './types'

export const api = {
  // ─── System ───────────────────────────────────────────────────

  health: () => http.get<HealthStatus>('/v1/health'),

  // ─── Auth ─────────────────────────────────────────────────────

  login: (credential: string) =>
    http.post<UserSession>('/v1/auth/google', { credential }),

  logout: () => http.post<{ logged_out: boolean }>('/v1/auth/logout'),
  logoutAll: () => http.post<{ logged_out: boolean }>('/v1/auth/logout-all'),

  me: () => http.get<UserSession>('/v1/auth/me'),

  renew: () => http.post<UserSession>('/v1/auth/renew'),

  // ─── Users (admin) ───────────────────────────────────────────

  listUsers: () =>
    http.get<Array<{
      id: number
      email: string
      display_name: string
      role: string
      active: boolean
    }>>('/v1/users'),

  inviteUser: (data: {
    google_sub: string
    email: string
    display_name?: string
    role?: string
  }) =>
    http.post<{
      id: number
      email: string
      role: string
    }>('/v1/users', data),

  setUserRole: (userId: number, role: string) =>
    http.patch<{ role: string }>(`/v1/users/${userId}`, { role }),

  deactivateUser: (userId: number) =>
    http.delete<{ deactivated: boolean }>(`/v1/users/${userId}`),

  // ─── Products ─────────────────────────────────────────────────

  listProducts: () => http.get<Product[]>('/v1/products'),

  getProduct: (sku: string) =>
    http.get<Product>(`/v1/products/${encodeURIComponent(sku)}`),

  sourceProduct: (keyword: string) =>
    http.post<Product>('/v1/products/source', { keyword }),

  releaseQuarantine: (sku: string) =>
    http.post<{
      released: boolean
      stage?: string
      verdict?: string
      violations?: string[]
    }>(`/v1/quarantine/${encodeURIComponent(sku)}/release`),

  // ─── Trends & Opportunities ───────────────────────────────────

  listTrends: () => http.get<Trend[]>('/v1/trends'),

  listOpportunities: () =>
    http.get<Opportunity[]>('/v1/opportunities'),

  // ─── Cheapest Source ──────────────────────────────────────────

  cheapestSuppliers: (keyword: string) =>
    http.post<ProductCluster[]>('/v1/catalog/search', { keyword }),

  // ─── Arbitrage ────────────────────────────────────────────────

  arbitrage: (keyword: string, buy?: string, sell?: string) =>
    http.post<ArbitrageOpportunity[]>('/v1/arbitrage/search', {
      keyword,
      ...(buy && { buy }),
      ...(sell && { sell }),
    }),

  // ─── Benchmark ────────────────────────────────────────────────

  benchmark: (keyword: string, marketPrice?: string) =>
    http.post<BenchmarkResult[]>('/v1/benchmark', {
      keyword,
      ...(marketPrice && { market_price: marketPrice }),
    }),

  // ─── PDV ──────────────────────────────────────────────────────

  pdvAddItem: (sku: string, quantity?: number, unitPriceCents?: number) =>
    http.post<CartItemResponse>('/v1/pdv/cart/items', {
      sku,
      ...(quantity !== undefined && { quantity }),
      ...(unitPriceCents !== undefined && { unit_price_cents: unitPriceCents }),
    }),

  pdvRemoveItem: (sku: string, quantity?: number) =>
    http.request<Record<string, never>>(
      `/v1/pdv/cart/items/${encodeURIComponent(sku)}`,
      { method: 'DELETE', body: quantity !== undefined ? JSON.stringify({ quantity }) : undefined }
    ),

  pdvPreview: () => http.get<PdvCartPreview>('/v1/pdv/cart'),

  pdvPay: (method: string, installments?: number, receivedCents?: number) =>
    http.post<PdvSaleResult>('/v1/pdv/pay', {
      method,
      ...(installments !== undefined && { installments }),
      ...(receivedCents !== undefined && { received_cents: receivedCents }),
    }),

  pdvGetReceipt: (saleId: string) =>
    http.get<{ sale_id: string; receipt_text: string }>(
      `/v1/pdv/receipts/${encodeURIComponent(saleId)}`
    ),

  // ─── PDV Cash Session ─────────────────────────────────────────

  pdvOpenSession: (openingCents: number) =>
    http.post<{
      session_id: number
      opened_at: string
      opening_cents: number
      operator: string
    }>('/v1/pdv/session/open', { opening_cents: openingCents }),

  pdvCurrentSession: () =>
    http.get<PdvSessionInfo>('/v1/pdv/session'),

  pdvSangria: (cents: number, note?: string) =>
    http.post<{ recorded: boolean }>('/v1/pdv/session/sangria', {
      cents,
      ...(note && { note }),
    }),

  pdvReforco: (cents: number, note?: string) =>
    http.post<{ recorded: boolean }>('/v1/pdv/session/reforco', {
      cents,
      ...(note && { note }),
    }),

  pdvCloseSession: (countedCents: number) =>
    http.post<PdvSessionCloseResult>('/v1/pdv/session/close', {
      counted_cents: countedCents,
    }),

  // ─── Stock ─────────────────────────────────────────────────────

  stockView: () => http.get<StockView>('/v1/pdv/stock'),

  setStock: (sku: string, units: number) =>
    http.post<{ sku: string; units: number }>(
      `/v1/pdv/stock/${encodeURIComponent(sku)}`,
      { units },
    ),

  // ─── Orders ────────────────────────────────────────────────────

  listOrders: () =>
    http.get<Order[]>('/v1/orders'),

  processReturn: (orderId: string, data: {
    return_shipping_cents?: number
    damaged?: boolean
    no_commission_refund?: boolean
  }) =>
    http.post<{
      returned: boolean
      sku: string
      margin_lost_cents: number
      net_cost_cents: number
      total_damage_cents: number
    }>(`/v1/orders/${encodeURIComponent(orderId)}/return`, data),

  // ─── Reports ──────────────────────────────────────────────────

  getDRE: () => http.get<DRE>('/v1/reports/dre'),
  getTrialBalance: () => http.get<TrialBalance>('/v1/reports/trial-balance'),
  getControlPanel: () => http.get<ControlPanel>('/v1/reports/control'),

  // ─── Scheduler ────────────────────────────────────────────────

  runSchedulerOnce: () =>
    http.post<SchedulerResult>('/v1/scheduler/run-once'),

  // ─── Audit ────────────────────────────────────────────────────

  getAuditTrail: () =>
    http.get<AuditTrail>('/v1/audit'),

  // ─── Webhook ──────────────────────────────────────────────────

  postWebhook: (payload: Record<string, unknown>) =>
    http.post<WebhookResult>('/v1/webhook/aliexpress', payload),

  // ─── Cash Flow ────────────────────────────────────────────────

  cashFlow: (salePriceCents: number, supplierCostCents: number, channel?: string) =>
    http.post<CashFlowResult>('/v1/market/cash-flow', {
      sale_price_cents: salePriceCents,
      supplier_cost_cents: supplierCostCents,
      ...(channel && { channel }),
    }),

  // ─── API Hub (per-user supplier APIs) ──────────────────────────

  aliexpressApiStatus: () =>
    http.get<AliexpressApiStatus>('/v1/apis/aliexpress/status'),

  aliexpressApiCheck: () =>
    http.post<AliexpressCheckResult>('/v1/apis/aliexpress/check'),

  saveAliexpressKeys: (data: { app_key: string; app_secret: string }) =>
    http.put<AliexpressCheckResult>('/v1/apis/aliexpress/keys', data),

  testAliexpressKeys: (data: { app_key: string; app_secret: string }) =>
    http.post<AliexpressTestResult>('/v1/apis/aliexpress/test', data),

  aliexpressAuthorizeUrl: () =>
    http.get<{ url: string; redirect_uri: string }>(
      '/v1/apis/aliexpress/authorize-url',
    ),

  disconnectAliexpress: () =>
    http.delete<{ disconnected: boolean }>('/v1/apis/aliexpress'),

  // ─── AliExpress live search (through the user's own API) ─────

  aliexpressCountries: () =>
    http.get<AliexpressCountry[]>('/v1/aliexpress/countries'),

  aliexpressSearch: (filters: {
    keyword: string
    country?: string
    sort?: string
    min_price_cents?: number
    max_price_cents?: number
    min_orders?: number
    min_rating?: number
    max_ship_days?: number
    page_size?: number
  }) => {
    const q = new URLSearchParams({ keyword: filters.keyword })
    if (filters.country) q.set('country', filters.country)
    if (filters.sort) q.set('sort', filters.sort)
    if (filters.min_price_cents) q.set('min_price_cents', String(filters.min_price_cents))
    if (filters.max_price_cents) q.set('max_price_cents', String(filters.max_price_cents))
    if (filters.min_orders) q.set('min_orders', String(filters.min_orders))
    if (filters.min_rating) q.set('min_rating', String(filters.min_rating))
    if (filters.max_ship_days) q.set('max_ship_days', String(filters.max_ship_days))
    if (filters.page_size) q.set('page_size', String(filters.page_size))
    return http.get<AliexpressSearchResult>(`/v1/aliexpress/search?${q}`)
  },

  aliexpressCompare: (keyword: string, countries: string[], pageSize = 10) =>
    http.get<AliexpressCompareResult>(
      `/v1/aliexpress/compare?${new URLSearchParams({
        keyword,
        countries: countries.join(','),
        page_size: String(pageSize),
      })}`,
    ),

  aliexpressSuppliers: (keyword: string, pageSize = 40, country = 'BR') =>
    http.get<AliexpressSupplier[]>(
      `/v1/aliexpress/suppliers?${new URLSearchParams({
        keyword,
        page_size: String(pageSize),
        country,
      })}`,
    ),

  aliexpressCategories: (parentId = 0) =>
    http.get<AliexpressCategoriesResult>(
      `/v1/aliexpress/categories?parent_id=${parentId}`,
    ),

  // ─── Catalog: the consultation browse (per market, cache-only) ──

  catalogBrowse: (filters: {
    keyword?: string
    country?: string
    category_id?: number
    sort?: string
    page?: number
    page_size?: number
  }) => {
    const q = new URLSearchParams()
    if (filters.keyword) q.set('keyword', filters.keyword)
    if (filters.country) q.set('country', filters.country)
    if (filters.category_id) q.set('category_id', String(filters.category_id))
    if (filters.sort) q.set('sort', filters.sort)
    if (filters.page) q.set('page', String(filters.page))
    if (filters.page_size) q.set('page_size', String(filters.page_size))
    return http.get<CatalogPage>(`/v1/aliexpress/catalog?${q}`)
  },

  catalogBadges: (country: string, productIds: string[]) =>
    http.post<{ country: string; badges: CatalogBadge[] }>(
      '/v1/aliexpress/catalog/badges',
      { country, product_ids: productIds },
    ),

  catalogSuppliers: (productId: string, country: string, skuId = '') =>
    http.get<{ product_id: string; country: string; sku_id: string; suppliers: CatalogSupplier[] }>(
      `/v1/aliexpress/catalog/suppliers?${new URLSearchParams({
        product_id: productId,
        country,
        ...(skuId && { sku_id: skuId }),
      })}`,
    ),

  catalogProduct: (productId: string, country: string, skuId = '') =>
    http.get<CatalogDetail>(
      `/v1/aliexpress/catalog/product/${encodeURIComponent(productId)}?${new URLSearchParams({
        country,
        ...(skuId && { sku_id: skuId }),
      })}`,
    ),

  fxRate: (base: string, to: string) =>
    http.get<FxRate>(`/v1/fx/rate?${new URLSearchParams({ base, to })}`),
}

interface CartItemResponse {
  sku: string
  quantity: number
  unit_price_cents: number
  unit_cost_cents: number
}
