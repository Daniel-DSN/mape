/** ProductCard — the product's full visual: cost, price, margin, health, countries. */

import { Link } from 'react-router-dom'
import type { Opportunity } from '../api/types'
import { brl } from '../lib/format'
import { HealthBadge } from './HealthBadge'
import { MarginIndicator } from './MarginIndicator'

interface ProductCardProps {
  opportunity: Opportunity
}

export function ProductCard({ opportunity }: ProductCardProps) {
  const health =
    opportunity.orders_count != null && opportunity.popularity_factor != null
    ? {
        status: 'alive' as const,
        health_score: Number(opportunity.popularity_factor) || 0,
        shipping_speed: 4.5,
        communication: 4.0,
        as_described: 4.5,
        orders_count: opportunity.orders_count || 0,
      }
    : null

  return (
    <div className="group rounded-xl border border-zinc-800 bg-zinc-900/50 p-4 transition-colors hover:border-zinc-700">
      {/* Header */}
      <div className="mb-3 flex items-start justify-between gap-2">
        <div>
          <p className="text-sm font-semibold text-zinc-100">
            {opportunity.sku}
          </p>
          <p className="text-xs text-zinc-400">
            from <span className="text-amber-400">"{opportunity.trend}"</span>
          </p>
        </div>
        <HealthBadge health={health} />
      </div>

      {/* Cost and price */}
      <div className="mb-3 grid grid-cols-2 gap-2 text-xs">
        <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
          <p className="text-zinc-400">Supplier Cost</p>
          <p className="text-lg font-bold text-zinc-100">
            {brl(opportunity.cost_cents)}
          </p>
        </div>
        <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
          <p className="text-zinc-400">Your Price</p>
          <p className="text-lg font-bold text-emerald-400">
            {brl(opportunity.suggested_price_cents)}
          </p>
        </div>
      </div>

      {/* Margin */}
      <MarginIndicator
        marginCents={opportunity.expected_margin_cents}
        priceCents={opportunity.suggested_price_cents}
      />

      {/* Meta row */}
      <div className="mt-3 flex items-center justify-between text-xs text-zinc-400">
        <span>
          Supplier: <span className="text-zinc-200">{opportunity.supplier}</span>
        </span>
        <span>
          Score: <span className="text-amber-400 font-mono">{opportunity.score}</span>
        </span>
      </div>

      {/* Stock / Orders */}
      <div className="mt-1.5 flex items-center justify-between text-xs text-zinc-500">
        <span>
          Stock: {opportunity.stock === null ? '∞ (dropship)' : opportunity.stock}
        </span>
        {opportunity.orders_count && (
          <span>{opportunity.orders_count.toLocaleString()}+ sold</span>
        )}
      </div>

      {/* Actions — both land on the product page, different sections */}
      <div className="mt-3 flex gap-2 opacity-0 transition-opacity group-hover:opacity-100">
        <Link
          to={`/products/${encodeURIComponent(opportunity.sku)}?q=${encodeURIComponent(opportunity.trend)}&panel=suppliers`}
          className="flex-1 rounded-md bg-zinc-700/50 px-3 py-1.5 text-center text-xs font-medium text-zinc-200 hover:bg-zinc-600/50"
        >
          Suppliers
        </Link>
        <Link
          to={`/products/${encodeURIComponent(opportunity.sku)}?panel=howto`}
          className="flex-1 rounded-md bg-emerald-600/20 px-3 py-1.5 text-center text-xs font-medium text-emerald-400 hover:bg-emerald-600/30"
        >
          List It
        </Link>
      </div>
    </div>
  )
}
