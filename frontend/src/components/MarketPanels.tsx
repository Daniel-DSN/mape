/** MarketPanels — the two market questions on a product page.

Benchmark runs by itself (local catalog math). Arbitrage costs real
AliExpress calls, so it only runs after the operator asks for it.
*/

import { useState } from 'react'
import { useArbitrage, useBenchmark } from '../hooks/useMape'
import type { ArbitrageOpportunity, BenchmarkResult } from '../api/types'
import { brl } from '../lib/format'
import { ErrorPanel, LoadingGrid } from './PageStates'

const MARKETS = [
  { value: 'BR', label: '🇧🇷 Brazil' },
  { value: 'US', label: '🇺🇸 United States' },
  { value: 'DE', label: '🇩🇪 Germany' },
]

const INPUT =
  'w-full rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-zinc-600'

const VERDICTS: Record<string, { label: string; classes: string }> = {
  can_win: { label: 'can win', classes: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400' },
  tight_floor: { label: 'tight floor', classes: 'border-amber-500/30 bg-amber-500/10 text-amber-400' },
  cannot_compete: {
    label: 'cannot compete',
    classes: 'border-red-500/30 bg-red-500/10 text-red-400',
  },
  unknown_market: {
    label: 'no market price',
    classes: 'border-zinc-600 bg-zinc-800/60 text-zinc-400',
  },
}

// ─── Benchmark: our floor vs the price in the market ─────────────

export function BenchmarkPanel({ keyword }: { keyword: string }) {
  const [price, setPrice] = useState('')
  const typed = price.trim()
  const { data, isLoading, error } = useBenchmark(keyword, typed || undefined)

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="mb-3 flex flex-wrap items-end justify-between gap-3">
        <div className="max-w-xs">
          <label className="block">
            <span className="mb-1 block text-xs text-zinc-500">
              What does it sell for in the market? (optional)
            </span>
            <input
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              inputMode="decimal"
              placeholder="e.g. 55,00"
              className={INPUT}
            />
          </label>
        </div>
        <p className="text-xs text-zinc-600">
          your floor already includes every fee
        </p>
      </div>

      {error && <ErrorPanel error={error} />}
      {isLoading && <LoadingGrid count={2} />}

      {!isLoading && !error && data && (
        <div className="space-y-1.5">
          {data.map((row) => (
            <BenchmarkRow key={`${row.sku}-${row.supplier}`} row={row} />
          ))}
        </div>
      )}
    </div>
  )
}

function BenchmarkRow({ row }: { row: BenchmarkResult }) {
  const verdict = VERDICTS[row.verdict] ?? VERDICTS.unknown_market

  return (
    <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-zinc-800 bg-zinc-900/30 px-3 py-2 text-xs">
      <div className="min-w-0">
        <p className="font-mono text-zinc-200">
          {row.sku}
          <span className="ml-2 font-sans text-zinc-500">{row.supplier}</span>
        </p>
        <p className="mt-0.5 text-zinc-500">
          cost {brl(row.cost_cents)} → floor{' '}
          <b className="text-zinc-300">{brl(row.minimum_viable_price_cents)}</b>
          {row.market_price_cents !== null && (
            <>
              {' '}
              · market <b className="text-zinc-300">{brl(row.market_price_cents)}</b>
              {row.headroom_cents !== null && (
                <>
                  {' '}
                  · headroom{' '}
                  <b
                    className={
                      row.headroom_cents >= 0 ? 'text-emerald-400' : 'text-red-400'
                    }
                  >
                    {brl(row.headroom_cents)}
                  </b>
                </>
              )}
            </>
          )}
        </p>
      </div>
      <span
        className={`shrink-0 rounded-md border px-2 py-0.5 text-[11px] font-medium ${verdict.classes}`}
      >
        {verdict.label}
      </span>
    </div>
  )
}

// ─── Arbitrage: buy here, sell there ─────────────────────────────

export function ArbitragePanel({ keyword }: { keyword: string }) {
  const [armed, setArmed] = useState(false)
  const [buy, setBuy] = useState('BR')
  const [sell, setSell] = useState('US')

  // disarmed → empty keyword → the query waits for the operator
  const { data, isLoading, error } = useArbitrage(armed ? keyword : '', buy, sell)

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="mb-3 flex flex-wrap items-end gap-3">
        <label className="block w-36">
          <span className="mb-1 block text-xs text-zinc-500">Buy in</span>
          <select value={buy} onChange={(e) => setBuy(e.target.value)} className={INPUT}>
            {MARKETS.map((m) => (
              <option key={m.value} value={m.value}>
                {m.label}
              </option>
            ))}
          </select>
        </label>
        <label className="block w-36">
          <span className="mb-1 block text-xs text-zinc-500">Sell in</span>
          <select value={sell} onChange={(e) => setSell(e.target.value)} className={INPUT}>
            {MARKETS.map((m) => (
              <option key={m.value} value={m.value}>
                {m.label}
              </option>
            ))}
          </select>
        </label>
        <button
          onClick={() => setArmed(true)}
          disabled={isLoading}
          className="rounded-lg bg-zinc-700/60 px-4 py-2 text-sm font-medium text-zinc-200 transition-colors hover:bg-zinc-600/60 disabled:opacity-40"
        >
          {isLoading ? 'Asking AliExpress…' : 'Check spread'}
        </button>
        <span className="ml-auto text-xs text-zinc-600">
          this calls the AliExpress price API for both countries
        </span>
      </div>

      {armed && error && <ErrorPanel error={error} />}
      {armed && isLoading && <LoadingGrid count={2} />}

      {armed && !isLoading && !error && data && (
        <div className="space-y-1.5">
          {data.length === 0 && (
            <p className="rounded-lg border border-dashed border-zinc-800 px-3 py-6 text-center text-sm text-zinc-500">
              No candidate product for this keyword.
            </p>
          )}
          {data.map((op) => (
            <ArbitrageRow key={op.product_id} op={op} />
          ))}
        </div>
      )}
    </div>
  )
}

function ArbitrageRow({ op }: { op: ArbitrageOpportunity }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-zinc-800 bg-zinc-900/30 px-3 py-2 text-xs">
      <div className="min-w-0">
        <p className="truncate text-zinc-200">{op.title}</p>
        <p className="mt-0.5 text-zinc-500">
          buy {op.buy_market.country}{' '}
          <b className="text-zinc-300">
            {op.buy_market.currency} {op.buy_market.price}
          </b>{' '}
          {op.buy_market.shipping_days !== undefined && `(${op.buy_market.shipping_days}d)`} ·
          sell {op.sell_market.country}{' '}
          <b className="text-zinc-300">
            {op.sell_market.currency} {op.sell_market.price}
          </b>
          {op.sell_market.shipping_days !== undefined && ` (${op.sell_market.shipping_days}d)`}
        </p>
      </div>
      <div className="flex shrink-0 items-center gap-2">
        <span className="font-mono text-amber-400">{op.spread_percent}%</span>
        <span
          className={`font-mono ${
            op.viable ? 'text-emerald-400' : 'text-red-400'
          }`}
        >
          {brl(op.net_margin_cents)}
        </span>
        <span
          className={`rounded-md border px-2 py-0.5 text-[11px] font-medium ${
            op.viable
              ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
              : 'border-red-500/30 bg-red-500/10 text-red-400'
          }`}
        >
          {op.viable ? 'viable' : 'not viable'}
        </span>
      </div>
    </div>
  )
}
