/** Orders page — the sales ledger + CDC return processing. */

import { useState } from 'react'
import type { ReactNode } from 'react'
import { useOrders, useProcessReturn } from '../hooks/useMape'
import type { Order } from '../api/types'
import { brl } from '../lib/format'
import { EmptyPanel, ErrorPanel, PageHeader } from '../components/PageStates'

export function OrdersPage() {
  const { data: orders, isLoading, error } = useOrders()
  const processReturn = useProcessReturn()
  const [returning, setReturning] = useState<string | null>(null)

  if (error) return <PageWrap><ErrorPanel error={error} /></PageWrap>
  if (isLoading && !orders)
    return (
      <PageWrap>
        <div className="space-y-2">
          {[0, 1, 2].map((i) => (
            <div key={i} className="h-12 animate-pulse rounded-xl bg-zinc-800/40" />
          ))}
        </div>
      </PageWrap>
    )

  const list = orders ?? []
  const revenue = list.reduce((s, o) => s + o.quantity * o.unit_price_cents, 0)
  const units = list.reduce((s, o) => s + o.quantity, 0)
  const verdicts = [...new Set(list.map((o) => o.verdict))]

  return (
    <PageWrap>
      <PageHeader
        title="Orders"
        subtitle="Every sale is a fact — returns record the damage."
      />

      <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Orders" value={String(list.length)} />
        <Stat label="Units" value={String(units)} />
        <Stat label="Revenue" value={brl(revenue)} />
        <Stat label="Verdicts" value={String(verdicts.length)} />
      </div>

      {list.length === 0 ? (
        <EmptyPanel
          title="No orders yet."
          hint="Sales land here after checkout (PDV) or the marketplace webhook."
        />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-zinc-800">
          <table className="w-full text-left text-sm">
            <thead className="bg-zinc-900/60 text-xs uppercase text-zinc-500">
              <tr>
                <th className="px-4 py-3">Order</th>
                <th className="px-4 py-3">Channel</th>
                <th className="px-4 py-3">SKU</th>
                <th className="px-4 py-3 text-right">Qty</th>
                <th className="px-4 py-3 text-right">Unit price</th>
                <th className="px-4 py-3">Verdict</th>
                <th className="px-4 py-3">Created</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/70">
              {list.map((order) => (
                <OrderRow
                  key={order.external_order_id}
                  order={order}
                  busy={returning === order.external_order_id}
                  onReturn={async () => {
                    const confirmed = window.confirm(
                      `Process return of ${order.external_order_id}? The damage is written off.`,
                    )
                    if (!confirmed) return
                    setReturning(order.external_order_id)
                    try {
                      await processReturn.mutateAsync({
                        orderId: order.external_order_id,
                      })
                    } finally {
                      setReturning(null)
                    }
                  }}
                />
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PageWrap>
  )
}

function OrderRow({
  order,
  busy,
  onReturn,
}: {
  order: Order
  busy: boolean
  onReturn: () => void
}) {
  return (
    <tr className="bg-zinc-900/30 hover:bg-zinc-800/30">
      <td className="px-4 py-3 font-mono text-xs text-zinc-300">
        {order.external_order_id}
      </td>
      <td className="px-4 py-3 text-zinc-400">{order.channel}</td>
      <td className="px-4 py-3 font-medium text-zinc-200">{order.sku}</td>
      <td className="px-4 py-3 text-right text-zinc-400">{order.quantity}</td>
      <td className="px-4 py-3 text-right text-zinc-200">
        {brl(order.unit_price_cents)}
      </td>
      <td className="px-4 py-3">
        <span className="rounded-md bg-zinc-800/70 px-2 py-0.5 text-xs text-zinc-300">
          {order.verdict}
        </span>
      </td>
      <td className="px-4 py-3 text-xs text-zinc-500">{order.created_at}</td>
      <td className="px-4 py-3 text-right">
        <button
          onClick={onReturn}
          disabled={busy}
          className="rounded-md bg-zinc-800/60 px-2.5 py-1 text-xs text-zinc-300 transition-colors hover:bg-red-500/20 hover:text-red-400 disabled:opacity-50"
        >
          {busy ? '…' : 'Return'}
        </button>
      </td>
    </tr>
  )
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-3">
      <p className="text-xs text-zinc-500">{label}</p>
      <p className="mt-1 text-lg font-bold text-zinc-100">{value}</p>
    </div>
  )
}

function PageWrap({ children }: { children: ReactNode }) {
  return <div className="mx-auto max-w-7xl px-4 py-8">{children}</div>
}
