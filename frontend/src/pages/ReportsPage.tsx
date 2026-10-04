/** Reports page — DRE, trial balance and control panel in one tabbed view. */

import { useState } from 'react'
import type { ReactNode } from 'react'
import type { ControlPanel, DRE, TrialBalance } from '../api/types'
import {
  useControlPanel,
  useDRE,
  useReleaseQuarantine,
  useTrialBalance,
} from '../hooks/useMape'
import { brl } from '../lib/format'
import { ErrorPanel, PageHeader } from '../components/PageStates'

type Tab = 'dre' | 'trial' | 'control'

const TABS: Array<{ id: Tab; label: string }> = [
  { id: 'dre', label: 'DRE' },
  { id: 'trial', label: 'Trial balance' },
  { id: 'control', label: 'Control panel' },
]

export function ReportsPage() {
  const [tab, setTab] = useState<Tab>('dre')
  const dre = useDRE()
  const trial = useTrialBalance()
  const control = useControlPanel()

  const active = tab === 'dre' ? dre : tab === 'trial' ? trial : control

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <PageHeader
        title="Reports"
        subtitle="The books — one formula, nothing off the record."
      />

      <div className="mb-6 flex gap-1 rounded-xl border border-zinc-800 bg-zinc-900/40 p-1">
        {TABS.map((item) => (
          <button
            key={item.id}
            onClick={() => setTab(item.id)}
            className={`rounded-lg px-4 py-2 text-sm transition-colors ${
              tab === item.id
                ? 'bg-amber-500/10 font-medium text-amber-400'
                : 'text-zinc-400 hover:text-zinc-200'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {active.error && <ErrorPanel error={active.error} />}
      {!active.error && active.isLoading && !active.data && (
        <div className="h-64 animate-pulse rounded-xl bg-zinc-800/40" />
      )}

      {tab === 'dre' && dre.data && <DREDetail dre={dre.data} />}
      {tab === 'trial' && trial.data && <TrialDetail trial={trial.data} />}
      {tab === 'control' && control.data && <ControlDetail control={control.data} />}
    </div>
  )
}

function DREDetail({ dre }: { dre: DRE }) {
  const lines: Array<{ label: string; value: string; strong?: boolean }> = [
    { label: 'Revenue', value: brl(dre.revenue_cents), strong: true },
    { label: 'Cost of goods', value: brl(dre.cost_of_goods_cents) },
    { label: 'Commission', value: brl(dre.commission_cents) },
    { label: 'Shipping', value: brl(dre.shipping_cents) },
    { label: 'Payment fee', value: brl(dre.payment_fee_cents) },
    { label: 'Return loss', value: brl(dre.return_loss_cents) },
    { label: 'Gross profit', value: brl(dre.gross_profit_cents), strong: true },
    { label: 'Net profit', value: brl(dre.net_profit_cents), strong: true },
    { label: 'Net margin', value: `${dre.net_margin_percent}%`, strong: true },
  ]

  return (
    <div className="max-w-2xl rounded-xl border border-zinc-800 bg-zinc-900/30 p-5">
      <p className="mb-4 text-xs font-semibold uppercase text-zinc-500">
        Income statement
      </p>
      <dl className="divide-y divide-zinc-800/70">
        {lines.map((line) => (
          <div key={line.label} className="flex items-center justify-between py-2.5">
            <dt className={line.strong ? 'text-sm font-medium text-zinc-200' : 'text-sm text-zinc-400'}>
              {line.label}
            </dt>
            <dd
              className={
                line.strong
                  ? 'font-mono text-sm font-bold text-zinc-100'
                  : 'font-mono text-sm text-zinc-300'
              }
            >
              {line.value}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  )
}

function TrialDetail({
  trial,
}: {
  trial: TrialBalance
}) {
  return (
    <div className="rounded-xl border border-zinc-800">
      <div className="flex items-center justify-between border-b border-zinc-800 bg-zinc-900/60 px-4 py-3">
        <p className="text-xs font-semibold uppercase text-zinc-500">Accounts</p>
        <span
          className={`rounded-md px-2 py-0.5 text-xs ${
            trial.zero_sum_invariant_ok
              ? 'bg-emerald-500/15 text-emerald-400'
              : 'bg-red-500/15 text-red-400'
          }`}
        >
          {trial.zero_sum_invariant_ok ? 'balanced ✓' : 'out of balance ✗'}
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-zinc-500">
            <tr>
              <th className="px-4 py-3">Account</th>
              <th className="px-4 py-3 text-right">Debit</th>
              <th className="px-4 py-3 text-right">Credit</th>
              <th className="px-4 py-3 text-right">Balance</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-800/70">
            {trial.accounts.map((account) => (
              <tr key={account.account} className="bg-zinc-900/30">
                <td className="px-4 py-2.5 text-zinc-200">{account.account}</td>
                <td className="px-4 py-2.5 text-right font-mono text-zinc-400">
                  {brl(account.debit_total_cents)}
                </td>
                <td className="px-4 py-2.5 text-right font-mono text-zinc-400">
                  {brl(account.credit_total_cents)}
                </td>
                <td className="px-4 py-2.5 text-right font-mono text-zinc-200">
                  {brl(account.balance_cents)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function ControlDetail({
  control,
}: {
  control: ControlPanel
}) {
  const release = useReleaseQuarantine()
  const pipeline = Object.entries(control.pipeline)
  const verdicts = Object.entries(control.orders_by_verdict)

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Card label="Revenue" value={brl(control.financials.revenue_cents)} />
        <Card label="Net profit" value={brl(control.financials.net_profit_cents)} />
        <Card
          label="Books"
          value={control.financials.books_balanced ? 'balanced ✓' : 'broken ✗'}
        />
        <Card label="Quarantine" value={String(control.quarantine.length)} />
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Panel title="Pipeline">
          <KeyValue rows={pipeline} />
        </Panel>
        <Panel title="Orders by verdict">
          <KeyValue rows={verdicts} />
        </Panel>
      </div>

      <Panel title="Quarantine">
        {control.quarantine.length === 0 ? (
          <p className="text-sm text-zinc-500">Nothing held back.</p>
        ) : (
          <div className="space-y-2">
            {control.quarantine.map((item) => (
              <div
                key={item.sku}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-zinc-800/40 px-3 py-2 text-sm"
              >
                <span className="font-medium text-zinc-200">{item.sku}</span>
                <span className="text-zinc-500">
                  cost {brl(item.cost_cents)} · price {brl(item.price_cents)}
                </span>
                <button
                  onClick={() => release.mutate(item.sku)}
                  disabled={release.isPending}
                  className="rounded-md bg-amber-500/15 px-2.5 py-1 text-xs text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-50"
                >
                  Release
                </button>
              </div>
            ))}
          </div>
        )}
      </Panel>
    </div>
  )
}

function KeyValue({ rows }: { rows: Array<[string, number]> }) {
  if (rows.length === 0)
    return <p className="text-sm text-zinc-500">Nothing recorded yet.</p>
  return (
    <dl className="divide-y divide-zinc-800/70">
      {rows.map(([key, value]) => (
        <div key={key} className="flex items-center justify-between py-2">
          <dt className="text-sm capitalize text-zinc-400">{key}</dt>
          <dd className="font-mono text-sm text-zinc-200">{value}</dd>
        </div>
      ))}
    </dl>
  )
}

function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-4">
      <p className="mb-3 text-xs font-semibold uppercase text-zinc-500">{title}</p>
      {children}
    </div>
  )
}

function Card({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-3">
      <p className="text-xs text-zinc-500">{label}</p>
      <p className="mt-1 text-lg font-bold text-zinc-100">{value}</p>
    </div>
  )
}
