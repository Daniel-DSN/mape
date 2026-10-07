/** React Query hooks — every backend capability, cached.

The cache strategy mirrors the server:
- Products: 5 min (server has HotProductCache with 5 min TTL)
- Opportunities: 5 min
- Trends: 10 min
- Cheapest suppliers: 1 min (prices change fast)
- Health: 30s (heartbeat)
- Auth (me): 1 min

Mutations invalidate related queries automatically.
*/

import {
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'
import { api } from '../api/endpoints'
import type {
  ArbitrageOpportunity,
  BenchmarkResult,
  CashFlowResult,
  ControlPanel,
  DRE,
  HealthStatus,
  Order,
  Opportunity,
  PdvCartPreview,
  PdvSessionInfo,
  Product,
  ProductCluster,
  SchedulerResult,
  StockView,
  TrialBalance,
  Trend,
  UserSession,
} from '../api/types'

// ═══════════════════════════════════════════════════════════════
// SYSTEM
// ═══════════════════════════════════════════════════════════════

export function useHealth() {
  return useQuery<HealthStatus>({
    queryKey: ['health'],
    queryFn: () => api.health(),
    refetchInterval: 30_000,
    staleTime: 25_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// AUTH
// ═══════════════════════════════════════════════════════════════

export function useAuth() {
  return useQuery<UserSession>({
    queryKey: ['auth', 'me'],
    queryFn: () => api.me(),
    staleTime: 60_000,
    retry: 0,
  })
}

export function useLogin() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (credential: string) => api.login(credential),
    onSuccess: (user) => {
      qc.setQueryData(['auth', 'me'], user)
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['opportunities'] })
    },
  })
}

export function useLogout() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api.logout(),
    onSuccess: () => {
      qc.setQueryData(['auth', 'me'], null)
      qc.removeQueries({ queryKey: ['products'] })
      qc.removeQueries({ queryKey: ['opportunities'] })
      qc.removeQueries({ queryKey: ['orders'] })
      qc.removeQueries({ queryKey: ['reports'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// PRODUCTS
// ═══════════════════════════════════════════════════════════════

export function useProducts() {
  return useQuery<Product[]>({
    queryKey: ['products'],
    queryFn: () => api.listProducts(),
    staleTime: 5 * 60_000,
  })
}

export function useProduct(sku: string) {
  return useQuery<Product>({
    queryKey: ['product', sku],
    queryFn: () => api.getProduct(sku),
    enabled: !!sku,
    staleTime: 5 * 60_000,
  })
}

export function useSourceProduct() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (keyword: string) => api.sourceProduct(keyword),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['opportunities'] })
    },
  })
}

export function useReleaseQuarantine() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (sku: string) => api.releaseQuarantine(sku),
    onSuccess: (_, sku) => {
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['product', sku] })
      qc.invalidateQueries({ queryKey: ['reports', 'control'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// TRENDS & OPPORTUNITIES
// ═══════════════════════════════════════════════════════════════

export function useTrends() {
  return useQuery<Trend[]>({
    queryKey: ['trends'],
    queryFn: () => api.listTrends(),
    staleTime: 10 * 60_000,
  })
}

export function useOpportunities() {
  return useQuery<Opportunity[]>({
    queryKey: ['opportunities'],
    queryFn: () => api.listOpportunities(),
    staleTime: 5 * 60_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// CHEAPEST SOURCE
// ═══════════════════════════════════════════════════════════════

export function useCheapestSuppliers(keyword: string) {
  // the backend caps the keyword at 128 chars (product titles can be longer)
  const term = keyword.slice(0, 128)
  return useQuery<ProductCluster[]>({
    queryKey: ['cheapest', term],
    queryFn: () => api.cheapestSuppliers(term),
    enabled: term.length >= 2,
    staleTime: 60_000, // prices change fast
  })
}

// ═══════════════════════════════════════════════════════════════
// ARBITRAGE
// ═══════════════════════════════════════════════════════════════

export function useArbitrage(keyword: string, buy?: string, sell?: string) {
  const term = keyword.slice(0, 128)
  return useQuery<ArbitrageOpportunity[]>({
    queryKey: ['arbitrage', term, buy, sell],
    queryFn: () => api.arbitrage(term, buy, sell),
    enabled: term.length >= 2,
    staleTime: 5 * 60_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// BENCHMARK
// ═══════════════════════════════════════════════════════════════

export function useBenchmark(keyword: string, marketPrice?: string) {
  const term = keyword.slice(0, 128)
  return useQuery<BenchmarkResult[]>({
    queryKey: ['benchmark', term, marketPrice],
    queryFn: () => api.benchmark(term, marketPrice),
    enabled: term.length >= 1,
    staleTime: 5 * 60_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// PDV (Point of Sale)
// ═══════════════════════════════════════════════════════════════

export function usePdvPreview() {
  return useQuery<PdvCartPreview>({
    queryKey: ['pdv', 'cart'],
    queryFn: () => api.pdvPreview(),
    staleTime: 5_000, // cart changes on every add/remove
  })
}

export function usePdvAddItem() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ sku, quantity, unitPriceCents }: {
      sku: string
      quantity?: number
      unitPriceCents?: number
    }) => api.pdvAddItem(sku, quantity, unitPriceCents),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'cart'] })
    },
  })
}

export function usePdvRemoveItem() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ sku, quantity }: { sku: string; quantity?: number }) =>
      api.pdvRemoveItem(sku, quantity),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'cart'] })
    },
  })
}

export function usePdvPay() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ method, installments, receivedCents }: {
      method: string
      installments?: number
      receivedCents?: number
    }) => api.pdvPay(method, installments, receivedCents),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'cart'] })
      qc.invalidateQueries({ queryKey: ['pdv', 'session'] })
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['orders'] })
      qc.invalidateQueries({ queryKey: ['reports'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// PDV CASH SESSION
// ═══════════════════════════════════════════════════════════════

export function usePdvSession() {
  return useQuery<PdvSessionInfo>({
    queryKey: ['pdv', 'session'],
    queryFn: () => api.pdvCurrentSession(),
    staleTime: 30_000,
  })
}

export function usePdvOpenSession() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (openingCents: number) => api.pdvOpenSession(openingCents),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'session'] })
    },
  })
}

export function usePdvSangria() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ cents, note }: { cents: number; note?: string }) =>
      api.pdvSangria(cents, note),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'session'] })
    },
  })
}

export function usePdvReforco() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ cents, note }: { cents: number; note?: string }) =>
      api.pdvReforco(cents, note),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'session'] })
    },
  })
}

export function usePdvCloseSession() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (countedCents: number) => api.pdvCloseSession(countedCents),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pdv', 'session'] })
      qc.invalidateQueries({ queryKey: ['reports'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// STOCK
// ═══════════════════════════════════════════════════════════════

export function useStock() {
  return useQuery<StockView>({
    queryKey: ['stock'],
    queryFn: () => api.stockView(),
    staleTime: 60_000,
  })
}

export function useSetStock() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ sku, units }: { sku: string; units: number }) =>
      api.setStock(sku, units),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['stock'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// ORDERS
// ═══════════════════════════════════════════════════════════════

export function useOrders() {
  return useQuery<Order[]>({
    queryKey: ['orders'],
    queryFn: () => api.listOrders(),
    staleTime: 30_000,
  })
}

export function useProcessReturn() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ orderId, ...data }: {
      orderId: string
      return_shipping_cents?: number
      damaged?: boolean
    }) => api.processReturn(orderId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['orders'] })
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['reports'] })
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// REPORTS
// ═══════════════════════════════════════════════════════════════

export function useDRE() {
  return useQuery<DRE>({
    queryKey: ['reports', 'dre'],
    queryFn: () => api.getDRE(),
    staleTime: 60_000,
  })
}

export function useTrialBalance() {
  return useQuery<TrialBalance>({
    queryKey: ['reports', 'trial-balance'],
    queryFn: () => api.getTrialBalance(),
    staleTime: 60_000,
  })
}

export function useControlPanel() {
  return useQuery<ControlPanel>({
    queryKey: ['reports', 'control'],
    queryFn: () => api.getControlPanel(),
    staleTime: 60_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// CASH FLOW
// ═══════════════════════════════════════════════════════════════

export function useCashFlow() {
  return useMutation({
    mutationFn: ({
      salePriceCents,
      supplierCostCents,
      channel,
    }: {
      salePriceCents: number
      supplierCostCents: number
      channel?: string
    }) => api.cashFlow(salePriceCents, supplierCostCents, channel),
  })
}

/** Live cash flow: local math on the backend, so every keystroke is fine. */
export function useCashFlowResult(
  salePriceCents: number,
  supplierCostCents: number,
  channel: string,
) {
  return useQuery<CashFlowResult>({
    queryKey: ['cashflow', salePriceCents, supplierCostCents, channel],
    queryFn: () => api.cashFlow(salePriceCents, supplierCostCents, channel),
    enabled: salePriceCents > 0 && supplierCostCents >= 0,
    staleTime: 30_000,
    retry: 0,
  })
}

// ═══════════════════════════════════════════════════════════════
// SCHEDULER
// ═══════════════════════════════════════════════════════════════

export function useRunScheduler() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api.runSchedulerOnce(),
    onSuccess: (result: SchedulerResult) => {
      qc.invalidateQueries({ queryKey: ['products'] })
      qc.invalidateQueries({ queryKey: ['reports'] })
      if (result.quarantine > 0) {
        qc.invalidateQueries({ queryKey: ['opportunities'] })
      }
    },
  })
}

// ═══════════════════════════════════════════════════════════════
// AUDIT
// ═══════════════════════════════════════════════════════════════

export function useAuditTrail() {
  return useQuery({
    queryKey: ['audit'],
    queryFn: () => api.getAuditTrail(),
    staleTime: 30_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// CACHE STATS
// ═══════════════════════════════════════════════════════════════

export function useCacheStats() {
  const qc = useQueryClient()
  return {
    get: () => {
      const cache = qc.getQueryCache()
      const all = cache.getAll()
      return {
        totalQueries: all.length,
        fresh: all.filter((q) => q.state.data && !q.isStale).length,
        stale: all.filter((q) => q.isStale).length,
        errors: all.filter((q) => q.state.status === 'error').length,
      }
    },
    invalidateAll: () => qc.invalidateQueries(),
  }
}

// ═══════════════════════════════════════════════════════════════
// API HUB — the user's own supplier API connection (AliExpress first)
// ═══════════════════════════════════════════════════════════════

export function useAliexpressApi() {
  return useQuery({
    queryKey: ['ae-api'],
    queryFn: () => api.aliexpressApiStatus(),
    staleTime: 15_000,
  })
}

export function useSaveAliexpressKeys() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: { app_key: string; app_secret: string }) =>
      api.saveAliexpressKeys(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['ae-api'] }),
  })
}

export function useTestAliexpressKeys() {
  return useMutation({
    mutationFn: (data: { app_key: string; app_secret: string }) =>
      api.testAliexpressKeys(data),
  })
}

export function useCheckAliexpressApi() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api.aliexpressApiCheck(),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['ae-api'] }),
  })
}

export function useDisconnectAliexpress() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api.disconnectAliexpress(),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['ae-api'] }),
  })
}

export function useAliexpressAuthorizeUrl() {
  return useMutation({
    mutationFn: () => api.aliexpressAuthorizeUrl(),
  })
}

// ═══════════════════════════════════════════════════════════════
// ALIEXPRESS LIVE SEARCH — products, suppliers, categories
// ═══════════════════════════════════════════════════════════════

export function useAliexpressSearch(filters: {
  keyword: string
  country?: string
  sort?: string
  min_price_cents?: number
  max_price_cents?: number
  min_orders?: number
  min_rating?: number
  max_ship_days?: number
  page_size?: number
}) {
  return useQuery({
    queryKey: ['ae-search', filters],
    queryFn: () => api.aliexpressSearch(filters),
    enabled: filters.keyword.trim().length >= 2,
    staleTime: 60_000,
  })
}

export function useAliexpressSuppliers(keyword: string, country = 'BR') {
  return useQuery({
    queryKey: ['ae-suppliers', keyword, country],
    queryFn: () => api.aliexpressSuppliers(keyword, 40, country),
    enabled: keyword.trim().length >= 2,
    staleTime: 60_000,
  })
}

export function useAliexpressCategories(parentId = 0) {
  return useQuery({
    queryKey: ['ae-categories', parentId],
    queryFn: () => api.aliexpressCategories(parentId),
  })
}

// ═══════════════════════════════════════════════════════════════
// COUNTRY SELECTION + GLOBAL COMPARE
// ═══════════════════════════════════════════════════════════════

export function useAliexpressCountries() {
  return useQuery({
    queryKey: ['ae-countries'],
    queryFn: () => api.aliexpressCountries(),
    staleTime: 24 * 60 * 60_000, // the menu of markets changes rarely
  })
}

export function useAliexpressCompare(keyword: string, countries: string[]) {
  return useQuery({
    queryKey: ['ae-compare', keyword, [...countries].sort().join(',')],
    queryFn: () => api.aliexpressCompare(keyword, countries),
    enabled:
      keyword.trim().length >= 2 && countries.length >= 2,
    staleTime: 5 * 60_000,
  })
}

// ═══════════════════════════════════════════════════════════════
// CATALOG — the consultation browse (per market, cache-only)
// ═══════════════════════════════════════════════════════════════

export function useCatalogBrowse(filters: {
  keyword: string
  country: string
  sort: string
  enabled: boolean
}) {
  return useInfiniteQuery({
    queryKey: ['catalog-browse', filters.country, filters.keyword, filters.sort],
    queryFn: ({ pageParam }: { pageParam: number }) =>
      api.catalogBrowse({
        keyword: filters.keyword || undefined,
        country: filters.country,
        sort: filters.sort,
        page: pageParam,
      }),
    initialPageParam: 1,
    getNextPageParam: (
      last: import('./../api/types').CatalogPage,
    ): number | undefined =>
      last.has_more ? last.page + 1 : undefined,
    enabled: filters.enabled,
    staleTime: 5 * 60_000,
    retry: 0,
  })
}

export function useCatalogBadges(
  country: string, productIds: string[],
) {
  return useQuery({
    queryKey: ['catalog-badges', country, [...productIds].sort().join(',')],
    queryFn: () => api.catalogBadges(country, productIds),
    enabled: productIds.length > 0,
    staleTime: 10 * 60_000,
  })
}

export function useCatalogSuppliers(
  productId: string, country: string, skuId = '',
) {
  return useQuery({
    queryKey: ['catalog-suppliers', productId, country, skuId],
    queryFn: () => api.catalogSuppliers(productId, country, skuId),
    enabled: productId.length > 0,
    staleTime: 10 * 60_000,
  })
}

export function useCatalogProduct(
  productId: string, country: string, skuId = '',
) {
  return useQuery({
    queryKey: ['catalog-product', productId, country, skuId],
    queryFn: () => api.catalogProduct(productId, country, skuId),
    enabled: productId.length > 0,
    staleTime: 5 * 60_000,
  })
}

export function useFxRate(base: string, to: string) {
  return useQuery({
    queryKey: ['fx-rate', base, to],
    queryFn: () => api.fxRate(base, to),
    enabled: base.length === 3 && to.length === 3 && base !== to,
    staleTime: 60 * 60_000,
    retry: 0,
  })
}
