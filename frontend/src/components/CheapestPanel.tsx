/** CheapestPanel — the same product from every supplier (POST /v1/catalog/search). */

import { useCheapestSuppliers } from '../hooks/useMape'
import type { ProductCluster, SupplierOffer } from '../api/types'
import { brl } from '../lib/format'
import { HealthBadge } from './HealthBadge'
import { EmptyPanel, ErrorPanel, LoadingGrid } from './PageStates'

interface CheapestPanelProps {
  keyword: string
}

export function CheapestPanel({ keyword }: CheapestPanelProps) {
  const { data, isLoading, error } = useCheapestSuppliers(keyword)

  return (
    <section className="mb-8">
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
          Cheapest suppliers
        </h2>
        <span className="text-xs text-zinc-600">
          AliExpress · “{keyword}” · same product, every store
        </span>
      </div>

      {error && <ErrorPanel error={error} />}
      {isLoading && <LoadingGrid count={2} />}

      {!error && !isLoading && data && data.length === 0 && (
        <EmptyPanel
          title={`No grouped product for "${keyword}".`}
          hint="Two or more stores need to describe the same product before it groups — try a shorter keyword."
        />
      )}

      {!error && !isLoading && data && data.length > 0 && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {data.map((cluster) => (
            <ClusterCard
              key={cluster.cheapest.product_id}
              cluster={cluster}
            />
          ))}
        </div>
      )}
    </section>
  )
}

function ClusterCard({ cluster }: { cluster: ProductCluster }) {
  const offers = [...cluster.offers].sort((a, b) => a.price_cents - b.price_cents)

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      {/* Header */}
      <div className="mb-3 flex items-start justify-between gap-2">
        <p className="line-clamp-2 text-sm font-semibold text-zinc-100">
          {cluster.cheapest.title}
        </p>
        <HealthBadge health={cluster.cheapest.health} />
      </div>

      {/* Numbers */}
      <div className="mb-3 grid grid-cols-3 gap-2 text-xs">
        <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
          <p className="text-zinc-400">Cheapest</p>
          <p className="mt-0.5 text-lg font-bold text-emerald-400">
            {brl(cluster.cheapest.price_cents)}
          </p>
        </div>
        <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
          <p className="text-zinc-400">You save</p>
          <p className="mt-0.5 text-lg font-bold text-amber-400">
            {brl(cluster.savings_cents)}
          </p>
          <p className="text-[10px] text-zinc-500">{cluster.savings_percent}%</p>
        </div>
        <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
          <p className="text-zinc-400">Stores</p>
          <p className="mt-0.5 text-lg font-bold text-zinc-100">
            {offers.length}
          </p>
        </div>
      </div>

      {/* Offers */}
      <ul className="space-y-1.5">
        {offers.map((offer) => (
          <li key={offer.product_id}>
            <OfferRow
              offer={offer}
              cheapest={offer.product_id === cluster.cheapest.product_id}
              best={offer.product_id === cluster.best_offer.product_id}
            />
          </li>
        ))}
      </ul>
    </div>
  )
}

function OfferRow({
  offer,
  cheapest,
  best,
}: {
  offer: SupplierOffer
  cheapest: boolean
  best: boolean
}) {
  return (
    <div
      className={`flex items-center justify-between gap-2 rounded-lg border px-3 py-2 text-xs ${
        cheapest
          ? 'border-amber-500/30 bg-amber-500/5'
          : 'border-zinc-800 bg-zinc-900/30'
      }`}
    >
      <div className="min-w-0">
        <p className="truncate text-zinc-200">
          {offer.store_name || 'AliExpress store'}
          {cheapest && (
            <span className="ml-1.5 rounded bg-amber-500/20 px-1 py-px text-[10px] font-medium text-amber-400">
              cheapest
            </span>
          )}
          {best && !cheapest && (
            <span className="ml-1.5 rounded bg-emerald-500/20 px-1 py-px text-[10px] font-medium text-emerald-400">
              best rated
            </span>
          )}
        </p>
        <p className="text-zinc-500">
          ★ {offer.rating} · {offer.orders_count.toLocaleString()} sold
          {offer.shipping_days !== undefined && ` · ${offer.shipping_days}d`}
        </p>
      </div>
      <span
        className={`shrink-0 font-mono font-semibold ${
          cheapest ? 'text-amber-400' : 'text-zinc-100'
        }`}
      >
        {brl(offer.price_cents)}
      </span>
    </div>
  )
}
