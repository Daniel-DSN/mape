/** API types — mirror the Python DTOs from the FastAPI backend. */

// ─── System ─────────────────────────────────────────────────────

export interface HealthStatus {
  status: string
  google_auth_configured: boolean
  supplier_catalog: boolean
}

// ─── Auth ───────────────────────────────────────────────────────

export interface UserSession {
  id: number
  tenant_id: string
  email: string
  display_name: string
  role: 'admin' | 'operador' | 'contador'
  session_hours_left: number
}

export interface GoogleLoginRequest {
  credential: string
}

// ─── Products ───────────────────────────────────────────────────

export interface Product {
  sku: string
  title: string
  stage: string
  unit_cost_cents: number
  suggested_price_cents: number
  channel: string
  keywords: string[]
}

// ─── Opportunities ──────────────────────────────────────────────

export interface Opportunity {
  trend: string
  sku: string
  supplier: string
  cost_cents: number
  suggested_price_cents: number
  expected_margin_cents: number
  margin_health: string
  score: string
  stock: number | null
  /** not sent by GET /v1/opportunities — cards must not assume it */
  orders_count?: number | null
  popularity_factor?: string
}

// ─── Trends ─────────────────────────────────────────────────────

export interface Trend {
  keyword: string
  score: string
  sources: string[]
  best_position: number
}

// ─── Supplier Health ────────────────────────────────────────────

export type SupplierStatus = 'alive' | 'warning' | 'dead'

export interface SupplierHealth {
  status: SupplierStatus
  health_score: number
  shipping_speed: number
  communication: number
  as_described: number
  orders_count: number
  store_name?: string
  store_country?: string
}

// ─── Cheapest Source (Panorama) ─────────────────────────────────

export interface SupplierOffer {
  product_id: string
  title: string
  price_cents: number
  rating: number
  orders_count: number
  health: SupplierHealth | null
  store_name: string
  shipping_days?: number
}

export interface ProductCluster {
  offers: SupplierOffer[]
  cheapest: SupplierOffer
  best_offer: SupplierOffer
  savings_cents: number
  savings_percent: number
}

// ─── Arbitrage ──────────────────────────────────────────────────

export interface MarketPrice {
  country: string
  currency: string
  price: string
  shipping_days?: number
}

export interface ArbitrageOpportunity {
  product_id: string
  title: string
  buy_market: MarketPrice
  sell_market: MarketPrice
  spread_percent: string
  net_margin_cents: number
  viable: boolean
}

// ─── Cash Flow ──────────────────────────────────────────────────

export interface CashFlowResult {
  sale_price_cents: number
  channel: string
  marketplace_commission_cents: number
  payment_processing_cents: number
  supplier_cost_cents: number
  supplier_payment_fee_cents: number
  gross_margin_cents: number
  net_margin_cents: number
  net_margin_percent: string
  pay_supplier_day: number
  receive_payment_day_min: number
  receive_payment_day_max: number
  capital_gap_days: number
  working_capital_cents: number
  return_provision_cents: number
  withdrawal_fee_cents: number
  final_pocket_cents: number
}

// ─── PDV ────────────────────────────────────────────────────────

export interface PdvCartItem {
  sku: string
  quantity: number
  unit_price_cents: number
  unit_cost_cents: number
}

export interface PdvCartPreview {
  items: PdvCartItem[]
  gross_cents: number
  discount_cents: number
  net_revenue_cents: number
  total_cost_cents: number
  total_margin_cents: number
  margin_percent: string
  verdicts: Record<string, string>
  blocked: boolean
  violations: string[]
}

export interface PdvSaleResult {
  sale_id: string
  net_revenue_cents: number
  payment_fee_cents: number
  total_margin_cents: number
  change_cents: number
  receipt_text: string
  receipt_path: string | null
  persisted: boolean
  stock: Array<{
    sku: string
    remaining: number
    recount_needed: boolean
  }>
}

export interface PdvSessionInfo {
  open: boolean
  session_id?: number
  opened_at?: string
  opening_cents?: number
  operator?: string
  cash_sales_cents?: number
  sangria_cents?: number
  reforco_cents?: number
  expected_drawer_cents?: number
}

export interface PdvSessionCloseResult {
  session_id: number
  opening_cents: number
  cash_sales_cents: number
  card_sales_cents: number
  pix_sales_cents: number
  sangria_cents: number
  reforco_cents: number
  expected_cents: number
  counted_cents: number
  difference_cents: number
}

// ─── Reports ─────────────────────────────────────────────────────

export interface DRE {
  revenue_cents: number
  cost_of_goods_cents: number
  commission_cents: number
  shipping_cents: number
  payment_fee_cents: number
  return_loss_cents: number
  gross_profit_cents: number
  net_profit_cents: number
  net_margin_percent: string
}

export interface TrialBalanceEntry {
  account: string
  debit_total_cents: number
  credit_total_cents: number
  balance_cents: number
}

export interface TrialBalance {
  accounts: TrialBalanceEntry[]
  zero_sum_invariant_ok: boolean
}

export interface ControlPanel {
  pipeline: Record<string, number>
  orders_by_verdict: Record<string, number>
  quarantine: Array<{
    sku: string
    cost_cents: number
    price_cents: number
  }>
  financials: {
    revenue_cents: number
    net_profit_cents: number
    books_balanced: boolean
  }
}

// ─── Stock ───────────────────────────────────────────────────────

export interface StockAlert {
  sku: string
  available: number
  minimum: number
  severity: 'info' | 'warning' | 'critical' | 'out_of_stock'
  reorder_quantity: number
}

export interface StockView {
  levels: Record<string, number>
  alerts: StockAlert[]
}

// ─── Audit ──────────────────────────────────────────────────────

export interface AuditEvent {
  operation: string
  user: string
  tenant: string
  detail: Record<string, unknown>
  timestamp: string
}

export interface AuditTrail {
  events: AuditEvent[]
}

// ─── Scheduler ──────────────────────────────────────────────────

export interface SchedulerResult {
  checked: number
  proceed: number
  recheck: number
  quarantine: number
}

// ─── Benchmark ─────────────────────────────────────────────────

export interface BenchmarkResult {
  sku: string
  supplier: string
  cost_cents: number
  minimum_viable_price_cents: number
  market_price_cents: number | null
  verdict: 'can_win' | 'tight_floor' | 'cannot_compete' | 'unknown_market'
  margin_at_market_cents: number | null
  headroom_cents: number | null
}

// ─── Orders ─────────────────────────────────────────────────────

export interface Order {
  external_order_id: string
  channel: string
  sku: string
  quantity: number
  unit_price_cents: number
  verdict: string
  created_at: string
}

// ─── Webhook ────────────────────────────────────────────────────

export interface WebhookResult {
  received: boolean
  action: string
}

// ─── Cache stats (server) ──────────────────────────────────────

export interface CacheStats {
  hits: number
  misses: number
  evictions: number
  size: number
  hit_rate: number
}

// ─── API Hub (per-user supplier APIs) ───────────────────────────

export interface AliexpressApiStatus {
  provider: string
  configured: boolean
  source: string
  authorized: boolean
  status: string
  app_key: string
  app_secret_hint: string
  account_id: string
  seller_id: string
  access_expires_in_seconds: number
  refresh_expires_in_seconds: number
  last_error: string
  last_check_at: string
  push_url?: string
}

export interface AliexpressCheckResult extends AliexpressApiStatus {
  live: boolean
  verdict: string
  keys_valid?: boolean
}

export interface AliexpressTestResult {
  keys_valid: boolean
  verdict: string
  code: string
  reachable: boolean
}

// ─── AliExpress live search ─────────────────────────────────────

export interface AliexpressProductHit {
  product_id: string
  sku: string
  title: string
  cost_cents: number
  currency: string
  images: string[]
  orders_count: number | null
  rating: number | null
  shipping_days_min: number
  shipping_days_max: number
  moq: number
  stock: number | null
}

export interface AliexpressSearchResult {
  keyword: string
  total: number
  filtered: number
  products: AliexpressProductHit[]
}

export interface AliexpressSupplier {
  supplier_id: string
  name: string
  products_count: number
  total_orders: number
  best_rating: number | null
  cheapest_cents: number | null
  sample_product_ids: string[]
}

export interface AliexpressCategoriesResult {
  parent_id: number
  children: Array<Record<string, unknown>>
}

// ─── Country selection & global compare ────────────────────────

export interface AliexpressCountry {
  code: string
  name: string
  home: boolean
}

export interface AliexpressCompareOffer {
  cost_cents: number
  shipping_days_max: number
  available: boolean
}

export interface AliexpressCompareRow {
  product_id: string
  title: string
  image: string
  offers: Record<string, AliexpressCompareOffer>
  countries_found: number
  cheapest_country: string
  cheapest_cents: number
  priciest_cents: number
  spread_percent: number
}

export interface AliexpressCompareResult {
  keyword: string
  countries: string[]
  rows: AliexpressCompareRow[]
}

// ─── Catalog (consultation browse, per market) ───────────────────

export interface CatalogProduct {
  product_id: string
  title: string
  cost_cents: number
  currency: string
  images: string[]
  orders_count: number | null
  rating: number | null
  stock: number | null
  moq: number
  shipping_days_max: number
}

export interface CatalogPage {
  country: string
  currency: string
  sort: string
  page: number
  page_size: number
  has_more: boolean
  products: CatalogProduct[]
}

export interface CatalogBadge {
  product_id: string
  quotable: boolean
  has_local: boolean
  local_freight_cents: number | null
  local_min_days: number | null
  intl_freight_cents: number | null
  stock: number | null
  currency: string
}

export interface CatalogSupplier {
  code: string
  company: string
  ship_from_country: string
  is_local: boolean
  freight_cents: number
  currency: string
  min_days: number
  max_days: number
  tracking: boolean
  available_stock: number | null
}

export interface CatalogVariant {
  sku_id: string
  sku_attr: string
  price_cents: number
  stock: number | null
  currency: string
}

export interface CatalogDetail {
  product_id: string
  country: string
  title: string
  cost_cents: number
  currency: string
  images: string[]
  variants: CatalogVariant[]
  sku_id: string
  sku_attr: string
  sku_stock: number | null
  min_sku_stock: number | null
  store_name: string
  store_rating: number | null
  shipping_days_min: number
  shipping_days_max: number
  dimensions: string
  orders_count: number | null
  rating: number | null
}

export interface FxRate {
  base: string
  quote: string
  rate: string
  source: string
  age_seconds: number
}
