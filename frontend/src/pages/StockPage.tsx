/** Stock page — levels in hand + rupture alerts, settable per SKU. */

import { useState } from 'react'
import type { ReactNode } from 'react'
import { useSetStock, useStock } from '../hooks/useMape'
import type { StockAlert } from '../api/types'
import { EmptyPanel, ErrorPanel, PageHeader } from '../components/PageStates'

const SEVERITY: Record<StockAlert['severity'], string> = {
  info: 'bg-zinc-800/70 text-zinc-300',
  warning: 'bg-amber-500/15 text-amber-400',
  critical: 'bg-red-500/15 text-red-400',
  out_of_stock: 'bg-red-600/25 text-red-300',
}

export function StockPage() {
  const { data: stock, isLoading, error } = useStock()
  const setStock = useSetStock()

  if (error) return <PageWrap><ErrorPanel error={error} /></PageWrap>

  const levels = stock?.levels ?? {}
  const alerts = stock?.alerts ?? []
  const skus = Object.keys(levels).sort()

  return (
    <PageWrap>
      <PageHeader
        title="Stock"
        subtitle="Units in hand — the rupture alerts come from the ledger."
      />

      {isLoading && !stock ? (
        <div className="space-y-2">
          {[0, 1, 2].map((i) => (
            <div key={i} className="h-12 animate-pulse rounded-xl bg-zinc-800/40" />
          ))}
        </div>
      ) : (
        <>
          {alerts.length > 0 && (
            <div className="mb-6 rounded-xl border border-amber-500/30 bg-amber-500/5 p-4">
              <p className="mb-2 text-xs font-semibold uppercase text-amber-400">
                Rupture alerts
              </p>
              <div className="space-y-1.5">
                {alerts.map((alert) => (
                  <div
                    key={alert.sku}
                    className="flex flex-wrap items-center gap-2 text-sm"
                  >
                    <span
                      className={`rounded-md px-2 py-0.5 text-xs font-medium ${SEVERITY[alert.severity]}`}
                    >
                      {alert.severity.replace('_', ' ')}
                    </span>
                    <span className="font-medium text-zinc-200">{alert.sku}</span>
                    <span className="text-zinc-500">
                      {alert.available} / min {alert.minimum} · reorder{' '}
                      {alert.reorder_quantity}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {skus.length === 0 ? (
            <EmptyPanel
              title="No stock recorded yet."
              hint="Sales and sourcing write the first entries into the ledger."
            />
          ) : (
            <div className="overflow-x-auto rounded-xl border border-zinc-800">
              <table className="w-full text-left text-sm">
                <thead className="bg-zinc-900/60 text-xs uppercase text-zinc-500">
                  <tr>
                    <th className="px-4 py-3">SKU</th>
                    <th className="px-4 py-3 text-right">Units</th>
                    <th className="px-4 py-3 text-right">Set</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-800/70">
                  {skus.map((sku) => (
                    <SetStockRow
                      key={sku}
                      sku={sku}
                      units={levels[sku]}
                      busy={setStock.isPending && setStock.variables?.sku === sku}
                      onSet={(units) => setStock.mutate({ sku, units })}
                    />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </PageWrap>
  )
}

function SetStockRow({
  sku,
  units,
  busy,
  onSet,
}: {
  sku: string
  units: number
  busy: boolean
  onSet: (units: number) => void
}) {
  const [value, setValue] = useState(String(units))

  return (
    <tr className="bg-zinc-900/30">
      <td className="px-4 py-2.5 font-medium text-zinc-200">{sku}</td>
      <td className="px-4 py-2.5 text-right text-zinc-300">
        {units}
        {units === 0 && (
          <span className="ml-2 rounded bg-red-500/15 px-1.5 py-0.5 text-xs text-red-400">
            out
          </span>
        )}
      </td>
      <td className="px-4 py-2.5">
        <div className="flex items-center justify-end gap-2">
          <input
            type="number"
            min={0}
            value={value}
            onChange={(e) => setValue(e.target.value)}
            className="w-24 rounded-md border border-zinc-700 bg-zinc-900 px-2 py-1 text-right text-sm text-zinc-200 outline-none focus:border-zinc-500"
          />
          <button
            onClick={() => {
              const parsed = Number(value)
              if (Number.isFinite(parsed) && parsed >= 0) onSet(parsed)
            }}
            disabled={busy || value === String(units)}
            className="rounded-md bg-zinc-800/60 px-2.5 py-1 text-xs text-zinc-300 transition-colors hover:bg-zinc-700/60 disabled:opacity-40"
          >
            {busy ? '…' : 'Save'}
          </button>
        </div>
      </td>
    </tr>
  )
}

function PageWrap({ children }: { children: ReactNode }) {
  return <div className="mx-auto max-w-7xl px-4 py-8">{children}</div>
}
