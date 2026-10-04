/** Catalog page — search box + grid of product cards. */

import { useState } from 'react'
import { useOpportunities, useProducts } from '../hooks/useMape'
import { ProductCard } from '../components/ProductCard'
import { brl } from '../lib/format'
import { EmptyPanel, ErrorPanel, LoadingGrid } from '../components/PageStates'

export function CatalogPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const {
    data: opportunities,
    isLoading: loadingOpps,
    error: oppsError,
  } = useOpportunities()
  const { data: products } = useProducts()

  const query = searchQuery.trim().toLowerCase()
  const visible = (opportunities ?? []).filter((o) =>
    !query ||
    o.sku.toLowerCase().includes(query) ||
    o.trend.toLowerCase().includes(query) ||
    o.supplier.toLowerCase().includes(query),
  )

  const loading = loadingOpps
  const error = oppsError?.message

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      {/* Search bar */}
      <div className="mb-6">
        <div className="relative">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Filter by SKU, trend or supplier"
            className="w-full rounded-xl border border-zinc-800 bg-zinc-900/70 px-4 py-3 pl-10 text-sm text-zinc-100 placeholder-zinc-600 outline-none transition-colors focus:border-zinc-600"
          />
          <span className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-600">
            🔍
          </span>
        </div>
      </div>

      {/* Stats bar */}
      {opportunities && opportunities.length > 0 && (
        <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-4">
          <StatCard label="Opportunities" value={String(opportunities.length)} />
          <StatCard
            label="Best margin"
            value={brl(Math.max(...opportunities.map((o) => o.expected_margin_cents)))}
          />
          <StatCard
            label="Avg margin"
            value={brl(
              opportunities.reduce((s, o) => s + o.expected_margin_cents, 0) /
                (opportunities.length || 1),
            )}
          />
          <StatCard label="Listed" value={String(products?.length || 0)} />
        </div>
      )}

      {/* Error state */}
      {error && <ErrorPanel error={oppsError} />}

      {/* Loading state */}
      {loading && <LoadingGrid />}

      {/* Product cards grid */}
      {!loading && visible.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {visible.map((o) => (
            <ProductCard key={o.sku} opportunity={o} />
          ))}
        </div>
      )}

      {/* Empty state */}
      {!loading && opportunities && opportunities.length === 0 && (
        <EmptyPanel
          title="No opportunities yet."
          hint="Run python -m mape opportunities to generate them."
        />
      )}

      {/* Filter with no hits */}
      {!loading && opportunities && opportunities.length > 0 && visible.length === 0 && (
        <EmptyPanel title={`Nothing matches "${searchQuery}".`} />
      )}
    </div>
  )
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-3">
      <p className="text-xs text-zinc-500">{label}</p>
      <p className="mt-1 text-lg font-bold text-zinc-100">{value}</p>
    </div>
  )
}
