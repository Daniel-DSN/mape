/** API endpoints — one function per backend endpoint, fully typed. */

import { http } from './client'
import type {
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
}

interface CartItemResponse {
  sku: string
  quantity: number
  unit_price_cents: number
  unit_cost_cents: number
}
