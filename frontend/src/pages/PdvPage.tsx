/** PdvPage — the counter: cart, payment, receipt, cash drawer.

Everything here is the real /v1/pdv API: the sale only closes if the
backend's margin law survives the payment fee, and the drawer can
open/sangria/reforco/close like the physical till.
*/

import { useState } from 'react'
import {
  usePdvAddItem,
  usePdvCloseSession,
  usePdvOpenSession,
  usePdvPay,
  usePdvPreview,
  usePdvReforco,
  usePdvRemoveItem,
  usePdvSangria,
  usePdvSession,
  useProducts,
} from '../hooks/useMape'
import { ApiError } from '../api/client'
import type { PdvSaleResult, PdvSessionCloseResult } from '../api/types'
import { brl, centsInput, parseCents } from '../lib/format'
import { ErrorPanel } from '../components/PageStates'

const METHODS = [
  { value: 'dinheiro', label: 'Cash' },
  { value: 'pix', label: 'PIX' },
  { value: 'debito', label: 'Debit card' },
  { value: 'credito', label: 'Credit card · 1x' },
  { value: 'credito-parcelado', label: 'Credit card · installments' },
]

const INPUT =
  'w-full rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-zinc-600'

export function PdvPage() {
  const { data: cart, error: cartError } = usePdvPreview()
  const { data: products } = useProducts()

  const [sku, setSku] = useState('')
  const [qty, setQty] = useState(1)
  const addItem = usePdvAddItem()
  const removeItem = usePdvRemoveItem()

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <header className="mb-6">
        <h1 className="text-xl font-bold tracking-tight text-zinc-100">
          Counter
        </h1>
        <p className="mt-1 text-sm text-zinc-500">
          the sale closes only if the margin survives the payment fee
        </p>
      </header>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* ── Cart ─────────────────────────────────────────────── */}
        <section className="lg:col-span-2">
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-zinc-500">
              Cart
            </h2>

            {/* Add */}
            <form
              className="mb-4 flex flex-wrap gap-2"
              onSubmit={(e) => {
                e.preventDefault()
                if (!sku || qty < 1) return
                addItem.mutate(
                  { sku, quantity: qty },
                  { onSuccess: () => setQty(1) },
                )
              }}
            >
              <select
                value={sku}
                onChange={(e) => setSku(e.target.value)}
                className={`${INPUT} min-w-0 flex-1`}
              >
                <option value="">Choose a product…</option>
                {(products ?? []).map((p) => (
                  <option key={p.sku} value={p.sku}>
                    {p.sku} — {p.title}
                  </option>
                ))}
              </select>
              <input
                type="number"
                min={1}
                value={qty}
                onChange={(e) => setQty(Math.max(1, Number(e.target.value) || 1))}
                className={`${INPUT} w-20`}
              />
              <button
                type="submit"
                disabled={!sku || addItem.isPending}
                className="rounded-lg bg-amber-500/15 px-4 py-2 text-sm font-medium text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-40"
              >
                Add
              </button>
            </form>
            {addItem.error && <div className="mb-3"><ErrorPanel error={addItem.error} /></div>}

            {/* Items */}
            {cart && cart.items.length > 0 ? (
              <ul className="mb-4 divide-y divide-zinc-800">
                {cart.items.map((item) => (
                  <li
                    key={item.sku}
                    className="flex items-center justify-between gap-3 py-2 text-sm"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-zinc-200">{item.sku}</p>
                      <p className="text-xs text-zinc-500">
                        {item.quantity} × {brl(item.unit_price_cents)}
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-3">
                      <span className="font-mono text-zinc-100">
                        {brl(item.quantity * item.unit_price_cents)}
                      </span>
                      <button
                        onClick={() => removeItem.mutate({ sku: item.sku })}
                        title="Remove one"
                        className="rounded-md border border-zinc-700 px-2 py-0.5 text-xs text-zinc-400 transition-colors hover:border-red-500/40 hover:text-red-400"
                      >
                        −
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mb-4 rounded-lg border border-dashed border-zinc-800 px-3 py-6 text-center text-sm text-zinc-500">
                Empty cart — pick a product above.
              </p>
            )}

            {/* Totals */}
            {cart && (
              <div className="grid grid-cols-2 gap-2 text-xs sm:grid-cols-4">
                <Total label="Gross" value={cart.gross_cents} />
                {cart.discount_cents > 0 && (
                  <Total label="Discount" value={-cart.discount_cents} />
                )}
                <Total label="Net revenue" value={cart.net_revenue_cents} accent />
                <Total label="Cost" value={cart.total_cost_cents} />
                <Total label="Margin" value={cart.total_margin_cents} accent />
                <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
                  <p className="text-zinc-400">Margin %</p>
                  <p className="mt-0.5 font-mono text-base font-bold text-zinc-100">
                    {cart.margin_percent}%
                  </p>
                </div>
              </div>
            )}

            {/* Verdicts & block */}
            {cart && Object.keys(cart.verdicts).length > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {Object.entries(cart.verdicts).map(([skuKey, verdict]) => (
                  <span
                    key={skuKey}
                    className="rounded-md border border-zinc-700 bg-zinc-800/60 px-2 py-0.5 text-xs text-zinc-300"
                  >
                    {skuKey}: {verdict}
                  </span>
                ))}
              </div>
            )}
            {cart?.blocked && (
              <div className="mt-3 rounded-lg border border-red-500/30 bg-red-500/5 p-3 text-xs text-red-400">
                <p className="font-semibold">
                  Blocked — the margin does not survive the payment fee.
                </p>
                <ul className="mt-1 list-inside list-disc space-y-0.5">
                  {cart.violations.map((v) => (
                    <li key={v}>{v}</li>
                  ))}
                </ul>
              </div>
            )}
            {cartError && <ErrorPanel error={cartError} />}
          </div>
        </section>

        {/* ── Payment + drawer ─────────────────────────────────── */}
        <section className="space-y-6">
          <PaymentPanel />
          <DrawerPanel />
        </section>
      </div>
    </div>
  )
}

// ─── Payment ─────────────────────────────────────────────────────

function PaymentPanel() {
  const { data: cart } = usePdvPreview()
  const pay = usePdvPay()
  const [method, setMethod] = useState('pix')
  const [installments, setInstallments] = useState(2)
  const [received, setReceived] = useState('')
  const [sale, setSale] = useState<PdvSaleResult | null>(null)

  const blocked = conflictOf(pay.error)
  const empty = !cart || cart.items.length === 0

  function handlePay() {
    const receivedCents = method === 'dinheiro' ? parseCents(received) : null
    pay.mutate(
      {
        method,
        installments: method === 'credito-parcelado' ? installments : 1,
        ...(receivedCents !== null && { receivedCents }),
      },
      {
        onSuccess: (result) => {
          setSale(result)
          setReceived('')
        },
      },
    )
  }

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-zinc-500">
        Payment
      </h2>

      <div className="space-y-3">
        <label className="block">
          <span className="mb-1 block text-xs text-zinc-500">Method</span>
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value)}
            className={INPUT}
          >
            {METHODS.map((m) => (
              <option key={m.value} value={m.value}>
                {m.label}
              </option>
            ))}
          </select>
        </label>

        {method === 'credito-parcelado' && (
          <label className="block">
            <span className="mb-1 block text-xs text-zinc-500">Installments</span>
            <input
              type="number"
              min={2}
              max={12}
              value={installments}
              onChange={(e) =>
                setInstallments(Math.min(12, Math.max(2, Number(e.target.value) || 2)))
              }
              className={INPUT}
            />
          </label>
        )}

        {method === 'dinheiro' && (
          <label className="block">
            <span className="mb-1 block text-xs text-zinc-500">
              Customer hands over (BRL)
            </span>
            <input
              value={received}
              onChange={(e) => setReceived(e.target.value)}
              inputMode="decimal"
              placeholder={cart ? centsInput(cart.net_revenue_cents) : ''}
              className={INPUT}
            />
          </label>
        )}

        <button
          onClick={handlePay}
          disabled={empty || pay.isPending}
          className="w-full rounded-lg bg-emerald-600/20 px-4 py-2.5 text-sm font-semibold text-emerald-400 transition-colors hover:bg-emerald-600/30 disabled:opacity-40"
        >
          {empty ? 'Cart is empty' : 'Close the sale'}
        </button>
      </div>

      {/* Blocked by the law */}
      {pay.error && !blocked && <div className="mt-3"><ErrorPanel error={pay.error} /></div>}
      {blocked && (
        <div className="mt-3 rounded-lg border border-red-500/30 bg-red-500/5 p-3 text-xs text-red-400">
          <p className="font-semibold">{blocked.message}</p>
          {blocked.violations.length > 0 && (
            <ul className="mt-1 list-inside list-disc space-y-0.5">
              {blocked.violations.map((v) => (
                <li key={v}>{v}</li>
              ))}
            </ul>
          )}
          {blocked.suggestions.length > 0 && (
            <p className="mt-2 text-amber-400">
              Fix: {blocked.suggestions.join(' · ')}
            </p>
          )}
        </div>
      )}

      {/* Receipt */}
      {sale && (
        <div className="mt-4 rounded-lg border border-zinc-700 bg-zinc-950/60 p-3">
          <div className="flex items-baseline justify-between">
            <p className="text-xs text-zinc-500">Sale {sale.sale_id}</p>
            <p className="font-mono text-sm font-semibold text-emerald-400">
              +{brl(sale.total_margin_cents)}
            </p>
          </div>
          <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-zinc-400">
            <span>
              Net revenue{' '}
              <b className="text-zinc-200">{brl(sale.net_revenue_cents)}</b>
            </span>
            <span>
              Payment fee{' '}
              <b className="text-zinc-200">{brl(sale.payment_fee_cents)}</b>
            </span>
            {sale.change_cents > 0 && (
              <span>
                Change <b className="text-zinc-200">{brl(sale.change_cents)}</b>
              </span>
            )}
            {sale.persisted && <span className="text-zinc-500">saved to the books</span>}
          </div>

          {sale.stock.length > 0 && (
            <ul className="mt-2 space-y-0.5 text-xs text-zinc-400">
              {sale.stock.map((s) => (
                <li key={s.sku}>
                  {s.sku} → <b className="text-zinc-200">{s.remaining}</b> left
                  {s.recount_needed && (
                    <span className="text-amber-400"> (recount needed)</span>
                  )}
                </li>
              ))}
            </ul>
          )}

          <details className="mt-2">
            <summary className="cursor-pointer text-xs text-zinc-500">
              Receipt
            </summary>
            <pre className="mt-2 overflow-x-auto whitespace-pre-wrap text-[11px] leading-relaxed text-zinc-300">
              {sale.receipt_text}
            </pre>
          </details>
        </div>
      )}
    </div>
  )
}

// ─── Cash drawer ─────────────────────────────────────────────────

function DrawerPanel() {
  const { data: session, error } = usePdvSession()
  const open = usePdvOpenSession()
  const sangria = usePdvSangria()
  const reforco = usePdvReforco()
  const close = usePdvCloseSession()

  const [opening, setOpening] = useState('200,00')
  const [sangriaValue, setSangriaValue] = useState('')
  const [reforcoValue, setReforcoValue] = useState('')
  const [counted, setCounted] = useState('')
  const [closed, setClosed] = useState<PdvSessionCloseResult | null>(null)

  const isOpen = Boolean(session?.open)

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-zinc-500">
        Cash drawer
      </h2>

      {error && <ErrorPanel error={error} />}

      {!isOpen ? (
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault()
            const cents = parseCents(opening)
            if (cents !== null) open.mutate(cents)
          }}
        >
          <label className="block">
            <span className="mb-1 block text-xs text-zinc-500">
              Opening float (BRL)
            </span>
            <input
              value={opening}
              onChange={(e) => setOpening(e.target.value)}
              inputMode="decimal"
              className={INPUT}
            />
          </label>
          <button
            type="submit"
            disabled={open.isPending}
            className="w-full rounded-lg bg-zinc-700/60 px-4 py-2 text-sm font-medium text-zinc-200 transition-colors hover:bg-zinc-600/60 disabled:opacity-40"
          >
            Open drawer
          </button>
          {open.error && <ErrorPanel error={open.error} />}
        </form>
      ) : (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2 text-xs">
            <Cell label="Opening" value={brl(session?.opening_cents ?? 0)} />
            <Cell label="Cash sales" value={brl(session?.cash_sales_cents ?? 0)} />
            <Cell label="Sangria" value={brl(session?.sangria_cents ?? 0)} />
            <Cell label="Reforço" value={brl(session?.reforco_cents ?? 0)} />
          </div>
          <div className="rounded-lg bg-zinc-800/50 px-3 py-2 text-xs">
            <p className="text-zinc-400">Expected in the drawer</p>
            <p className="mt-0.5 font-mono text-base font-bold text-zinc-100">
              {brl(session?.expected_drawer_cents ?? 0)}
            </p>
          </div>

          {/* Movements */}
          <div className="grid grid-cols-2 gap-2">
            <Movement
              label="Sangria (take out)"
              value={sangriaValue}
              onChange={setSangriaValue}
              pending={sangria.isPending}
              onSubmit={() => {
                const cents = parseCents(sangriaValue)
                if (cents) sangria.mutate({ cents }, { onSuccess: () => setSangriaValue('') })
              }}
            />
            <Movement
              label="Reforço (add in)"
              value={reforcoValue}
              onChange={setReforcoValue}
              pending={reforco.isPending}
              onSubmit={() => {
                const cents = parseCents(reforcoValue)
                if (cents) reforco.mutate({ cents }, { onSuccess: () => setReforcoValue('') })
              }}
            />
          </div>
          {(sangria.error || reforco.error) && (
            <ErrorPanel error={sangria.error || reforco.error} />
          )}

          {/* Close */}
          <form
            className="space-y-2 border-t border-zinc-800 pt-3"
            onSubmit={(e) => {
              e.preventDefault()
              const cents = parseCents(counted)
              if (cents !== null)
                close.mutate(cents, {
                  onSuccess: (result) => {
                    setClosed(result)
                    setCounted('')
                  },
                })
            }}
          >
            <label className="block">
              <span className="mb-1 block text-xs text-zinc-500">
                Counted in the drawer (BRL)
              </span>
              <input
                value={counted}
                onChange={(e) => setCounted(e.target.value)}
                inputMode="decimal"
                className={INPUT}
              />
            </label>
            <button
              type="submit"
              disabled={close.isPending}
              className="w-full rounded-lg bg-zinc-700/60 px-4 py-2 text-sm font-medium text-zinc-200 transition-colors hover:bg-zinc-600/60 disabled:opacity-40"
            >
              Close drawer
            </button>
            {close.error && <ErrorPanel error={close.error} />}
          </form>

          {closed && (
            <div className="rounded-lg border border-zinc-700 bg-zinc-950/60 p-3 text-xs">
              <p className="text-zinc-500">Drawer closed</p>
              <div className="mt-1 grid grid-cols-2 gap-1 text-zinc-400">
                <span>
                  Expected <b className="text-zinc-200">{brl(closed.expected_cents)}</b>
                </span>
                <span>
                  Counted <b className="text-zinc-200">{brl(closed.counted_cents)}</b>
                </span>
              </div>
              <p
                className={`mt-1 font-semibold ${
                  closed.difference_cents === 0 ? 'text-emerald-400' : 'text-amber-400'
                }`}
              >
                Difference {brl(closed.difference_cents)}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

// ─── Small pieces ────────────────────────────────────────────────

function Total({
  label,
  value,
  accent,
}: {
  label: string
  value: number
  accent?: boolean
}) {
  return (
    <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
      <p className="text-zinc-400">{label}</p>
      <p
        className={`mt-0.5 font-mono text-base font-bold ${
          accent ? 'text-emerald-400' : 'text-zinc-100'
        }`}
      >
        {brl(value)}
      </p>
    </div>
  )
}

function Cell({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
      <p className="text-zinc-400">{label}</p>
      <p className="mt-0.5 font-mono text-zinc-100">{value}</p>
    </div>
  )
}

function Movement({
  label,
  value,
  onChange,
  pending,
  onSubmit,
}: {
  label: string
  value: string
  onChange: (v: string) => void
  pending: boolean
  onSubmit: () => void
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit()
      }}
      className="space-y-1"
    >
      <span className="block text-[11px] text-zinc-500">{label}</span>
      <div className="flex gap-1">
        <input
          value={value}
          onChange={(e) => onChange(e.target.value)}
          inputMode="decimal"
          placeholder="0,00"
          className={`${INPUT} min-w-0`}
        />
        <button
          type="submit"
          disabled={pending}
          className="shrink-0 rounded-lg bg-zinc-700/60 px-2 text-xs text-zinc-200 hover:bg-zinc-600/60 disabled:opacity-40"
        >
          OK
        </button>
      </div>
    </form>
  )
}

/** The backend's 409 payload: message + violations + fee-aware suggestions. */
function conflictOf(error: unknown): {
  message: string
  violations: string[]
  suggestions: string[]
} | null {
  if (!(error instanceof ApiError) || !error.isConflict) return null
  const payload = error.payload
  if (!payload || typeof payload !== 'object') return null
  const p = payload as {
    message?: string
    violations?: string[]
    suggestions?: string[]
  }
  return {
    message: p.message || error.detail,
    violations: Array.isArray(p.violations) ? p.violations : [],
    suggestions: Array.isArray(p.suggestions) ? p.suggestions : [],
  }
}
