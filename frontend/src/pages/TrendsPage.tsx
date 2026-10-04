/** TrendsPage — the radar: what the market searches, sourced into the catalog. */

import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useSourceProduct, useTrends } from '../hooks/useMape'
import type { Trend } from '../api/types'
import {
  EmptyPanel,
  ErrorPanel,
  LoadingGrid,
  PageHeader,
} from '../components/PageStates'

export function TrendsPage() {
  const { data: trends, isLoading, error } = useTrends()

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <PageHeader
        title="Trends"
        subtitle="what the market is searching — pick one and source it into your catalog"
      />

      {error && <ErrorPanel error={error} />}
      {isLoading && <LoadingGrid count={3} />}

      {!isLoading && trends && trends.length === 0 && (
        <EmptyPanel
          title="No trends yet."
          hint="The radar fills up as sources report in."
        />
      )}

      {!isLoading && trends && trends.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {trends.map((trend) => (
            <TrendCard key={trend.keyword} trend={trend} />
          ))}
        </div>
      )}
    </div>
  )
}

function TrendCard({ trend }: { trend: Trend }) {
  const source = useSourceProduct()
  const [sourced, setSourced] = useState<string | null>(null)

  return (
    <div className="flex flex-col rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="mb-3 flex items-start justify-between gap-2">
        <p className="text-base font-semibold text-zinc-100">“{trend.keyword}”</p>
        <span className="rounded-md border border-amber-500/30 bg-amber-500/10 px-2 py-0.5 font-mono text-xs text-amber-400">
          {trend.score}
        </span>
      </div>

      <div className="mb-4 space-y-1 text-xs text-zinc-500">
        <p>
          Best position:{' '}
          <b className="text-zinc-300">#{trend.best_position}</b>
        </p>
        <p>
          Sources:{' '}
          <span className="text-zinc-300">{trend.sources.join(', ')}</span>
        </p>
      </div>

      <div className="mt-auto space-y-2">
        <button
          onClick={() =>
            source.mutate(trend.keyword, {
              onSuccess: (product) => setSourced(product.sku),
            })
          }
          disabled={source.isPending}
          className="w-full rounded-lg bg-amber-500/15 px-3 py-2 text-sm font-medium text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-40"
        >
          {source.isPending ? 'Sourcing…' : 'Source it'}
        </button>

        {sourced && (
          <Link
            to={`/products/${encodeURIComponent(sourced)}`}
            className="block text-center text-xs text-emerald-400 hover:underline"
          >
            → {sourced} added to your catalog — open it
          </Link>
        )}
        {source.error && <ErrorPanel error={source.error} />}
      </div>
    </div>
  )
}
