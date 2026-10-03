/** Catalog page — search AliExpress + grid of product cards. */

import { useState } from 'react'
import { useOpportunities, useCheapestSuppliers, useProducts, useHealth } from '../hooks/useMape'
import { ProductCard } from '../components/ProductCard'
import { brl } from '../lib/format'

export function CatalogPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const { data: health } = useHealth()
  const { data: opportunities, isLoading: loadingOpps, error: oppsError } = useOpportunities()
  useCheapestSuppliers(searchQuery || 'caneca')
  const { data: products } = useProducts()

  const loading = loadingOpps
  const error = oppsError?.message

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">
              <span className="text-amber-400">D'déias</span>{' '}
              <span className="text-zinc-400">Store</span>
            </h1>
            <p className="mt-1 text-sm text-zinc-500">
              The atravessador system — one formula, honest margins
            </p>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span
              className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 ${
                health?.status === 'ok'
                  ? 'bg-emerald-500/10 text-emerald-400'
                  : 'bg-red-500/10 text-red-400'
              }`}
            >
              <span className="h-1.5 w-1.5 rounded-full bg-current" />
              {health?.status || 'connecting...'}
            </span>
          </div>
        </div>
      </header>

      {/* Search bar */}
      <div className="mb-6">
        <div className="relative">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search AliExpress products (e.g., garrafa termica, fone bluetooth)"
            className="w-full rounded-xl border border-zinc-800 bg-zinc-900/70 px-4 py-3 pl-10 text-sm text-zinc-100 placeholder-zinc-600 outline-none transition-colors focus:border-zinc-600"
          />
          <span className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-600">
            🔍
          </span>
        </div>
      </div>

      {/* Stats bar */}
      {opportunities && opportunities.length > 0 && (
        <div className="mb-6 grid grid-cols-4 gap-3">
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
      {error && (
        <div className="mb-6 rounded-xl border border-red-500/30 bg-red-500/5 p-4 text-sm text-red-400">
          {error}
          <p className="mt-1 text-xs text-red-500/70">
            Make sure the backend is running: <code>python -m mape panel</code>
          </p>
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-48 animate-pulse rounded-xl bg-zinc-800/40" />
          ))}
        </div>
      )}

      {/* Product cards grid */}
      {!loading && opportunities && opportunities.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {opportunities.map((o) => (
            <ProductCard key={o.sku} opportunity={o} />
          ))}
        </div>
      )}

      {/* Empty state */}
      {!loading && opportunities && opportunities.length === 0 && (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-8 text-center">
          <p className="text-sm text-zinc-400">No opportunities yet.</p>
          <p className="mt-2 text-xs text-zinc-600">
            Run <code className="text-amber-400">python -m mape opportunities</code> to
            generate them.
          </p>
        </div>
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
