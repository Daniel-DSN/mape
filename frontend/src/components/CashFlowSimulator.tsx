/** CashFlowSimulator — every cent of a hypothetical sale (POST /v1/market/cash-flow).

The backend does the math; this only types the numbers and shows the
breakdown. Nothing here invents a fee.
*/

import { useState } from 'react'
import type { ReactNode } from 'react'
import { useCashFlowResult } from '../hooks/useMape'
import { brl, centsInput, parseCents } from '../lib/format'
import { ErrorPanel } from './PageStates'

const CHANNELS = [
  { value: 'mercado_livre', label: 'Mercado Livre' },
  { value: 'aliexpress_pop', label: 'AliExpress POP' },
  { value: 'own_store', label: 'Own store' },
]

interface CashFlowSimulatorProps {
  defaultSaleCents: number
  defaultCostCents: number
}

export function CashFlowSimulator({
  defaultSaleCents,
  defaultCostCents,
}: CashFlowSimulatorProps) {
  const [sale, setSale] = useState(centsInput(defaultSaleCents))
  const [cost, setCost] = useState(centsInput(defaultCostCents))
  const [channel, setChannel] = useState('mercado_livre')

  const saleCents = parseCents(sale)
  const costCents = parseCents(cost)
  const ready = saleCents !== null && costCents !== null
  const { data, isLoading, error } = useCashFlowResult(
    saleCents ?? 0,
    costCents ?? 0,
    channel,
  )

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      {/* Inputs */}
      <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
        <Field label="Sale price (BRL)">
          <input
            value={sale}
            onChange={(e) => setSale(e.target.value)}
            inputMode="decimal"
            className="w-full rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-zinc-600"
          />
        </Field>
        <Field label="Supplier cost (BRL)">
          <input
            value={cost}
            onChange={(e) => setCost(e.target.value)}
            inputMode="decimal"
            className="w-full rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-zinc-600"
          />
        </Field>
        <Field label="Channel">
          <select
            value={channel}
            onChange={(e) => setChannel(e.target.value)}
            className="w-full rounded-lg border border-zinc-800 bg-zinc-950/60 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-zinc-600"
          >
            {CHANNELS.map((c) => (
              <option key={c.value} value={c.value}>
                {c.label}
              </option>
            ))}
          </select>
        </Field>
      </div>

      {!ready && (
        <p className="text-xs text-zinc-500">
          Type both numbers (decimals like 55,00 or 55.00).
        </p>
      )}
      {ready && error && <ErrorPanel error={error} />}
      {ready && !error && isLoading && (
        <div className="h-24 animate-pulse rounded-lg bg-zinc-800/40" />
      )}

      {ready && !error && data && (
        <>
          {/* Headline */}
          <div className="mb-4 flex flex-wrap items-end justify-between gap-3 rounded-lg border border-zinc-800 bg-zinc-950/40 p-3">
            <div>
              <p className="text-xs text-zinc-500">Final in your pocket</p>
              <p
                className={`text-2xl font-bold ${
                  data.final_pocket_cents >= 0 ? 'text-emerald-400' : 'text-red-400'
                }`}
              >
                {brl(data.final_pocket_cents)}
              </p>
            </div>
            <div className="text-right text-xs text-zinc-400">
              <p>
                Net margin{' '}
                <span
                  className={`font-semibold ${
                    data.net_margin_cents > 0 ? 'text-emerald-400' : 'text-red-400'
                  }`}
                >
                  {brl(data.net_margin_cents)} ({data.net_margin_percent}%)
                </span>
              </p>
              <p className="mt-1 text-zinc-500">{data.channel}</p>
            </div>
          </div>

          {/* Breakdown */}
          <div className="grid grid-cols-1 gap-x-6 gap-y-1 text-sm sm:grid-cols-2">
            <Row label="Marketplace commission" value={data.marketplace_commission_cents} />
            <Row label="Payment processing" value={data.payment_processing_cents} />
            <Row label="Supplier payment fee" value={data.supplier_payment_fee_cents} />
            <Row label="Withdrawal fee" value={data.withdrawal_fee_cents} />
            <Row label="Return provision (CDC)" value={data.return_provision_cents} />
            <Row label="Gross margin" value={data.gross_margin_cents} strong />
            <Row label="Working capital tied" value={data.working_capital_cents} />
          </div>

          {/* Timing */}
          <div className="mt-3 flex flex-wrap gap-x-6 gap-y-1 border-t border-zinc-800 pt-3 text-xs text-zinc-400">
            <span>
              Pay supplier: <b className="text-zinc-200">day {data.pay_supplier_day}</b>
            </span>
            <span>
              You get paid:{' '}
              <b className="text-zinc-200">
                day {data.receive_payment_day_min}–{data.receive_payment_day_max}
              </b>
            </span>
            <span>
              Capital gap:{' '}
              <b className="text-zinc-200">{data.capital_gap_days} days</b>
            </span>
          </div>
        </>
      )}
    </div>
  )
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs text-zinc-500">{label}</span>
      {children}
    </label>
  )
}

function Row({
  label,
  value,
  strong,
}: {
  label: string
  value: number
  strong?: boolean
}) {
  return (
    <div className="flex items-center justify-between rounded-md px-1 py-1">
      <span className="text-zinc-400">{label}</span>
      <span className={`font-mono ${strong ? 'font-semibold text-zinc-100' : 'text-zinc-200'}`}>
        {brl(value)}
      </span>
    </div>
  )
}
