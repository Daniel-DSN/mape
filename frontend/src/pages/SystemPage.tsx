/** SystemPage — scheduler, audit trail, cache: what the machine did. */

import { useState } from 'react'
import { useAuditTrail, useCacheStats, useRunScheduler } from '../hooks/useMape'
import type { AuditEvent, SchedulerResult } from '../api/types'
import {
  EmptyPanel,
  ErrorPanel,
  LoadingGrid,
  PageHeader,
} from '../components/PageStates'

export function SystemPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      <PageHeader
        title="System"
        subtitle="one recheck cycle, the audit trail, and the panel's own cache"
      />
      <SchedulerCard />
      <AuditCard />
      <CacheCard />
    </div>
  )
}

function SchedulerCard() {
  const run = useRunScheduler()
  const [last, setLast] = useState<SchedulerResult | null>(null)

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
            Recheck cycle
          </h2>
          <p className="mt-1 text-xs text-zinc-600">
            fresh costs in, honest verdicts out — quarantine included
          </p>
        </div>
        <button
          onClick={() => run.mutate(undefined, { onSuccess: setLast })}
          disabled={run.isPending}
          className="rounded-lg bg-amber-500/15 px-4 py-2 text-sm font-medium text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-40"
        >
          {run.isPending ? 'Running…' : 'Run once'}
        </button>
      </div>

      {run.error && <div className="mt-3"><ErrorPanel error={run.error} /></div>}

      {last && (
        <div className="mt-3 grid grid-cols-2 gap-2 text-xs sm:grid-cols-4">
          <Count label="Checked" value={last.checked} />
          <Count label="Proceed" value={last.proceed} accent="emerald" />
          <Count label="Recheck" value={last.recheck} accent="amber" />
          <Count label="Quarantine" value={last.quarantine} accent="red" />
        </div>
      )}
    </div>
  )
}

function AuditCard() {
  const { data, isLoading, error } = useAuditTrail()
  const events = [...(data?.events ?? [])].reverse()

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="mb-3 flex items-baseline justify-between gap-2">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
          Audit trail
        </h2>
        <span className="text-xs text-zinc-600">last 100 events</span>
      </div>

      {error && <ErrorPanel error={error} />}
      {isLoading && <LoadingGrid count={3} />}

      {!isLoading && !error && events.length === 0 && (
        <EmptyPanel title="Nothing recorded yet." />
      )}

      {!isLoading && !error && events.length > 0 && (
        <div className="max-h-[28rem] overflow-y-auto">
          <ul className="divide-y divide-zinc-800/70 text-xs">
            {events.map((event, index) => (
              <AuditRow key={`${event.timestamp}-${index}`} event={event} />
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

function AuditRow({ event }: { event: AuditEvent }) {
  const when = event.timestamp ? String(event.timestamp).replace('T', ' ').slice(0, 19) : '—'
  const detail = JSON.stringify(event.detail)

  return (
    <li className="flex flex-wrap items-start gap-x-3 gap-y-1 py-2">
      <span className="w-40 shrink-0 font-mono text-zinc-600">{when}</span>
      <span className="shrink-0 rounded-md border border-zinc-700 bg-zinc-800/60 px-2 py-0.5 font-medium text-amber-400">
        {event.operation}
      </span>
      <span className="min-w-0 flex-1 break-all text-zinc-400">
        {event.user || 'system'}
        <span className="ml-2 font-mono text-zinc-600">{detail}</span>
      </span>
    </li>
  )
}

function CacheCard() {
  const cache = useCacheStats()
  const [stats, setStats] = useState(() => cache.get())

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
            Panel cache
          </h2>
          <p className="mt-1 text-xs text-zinc-600">
            React Query — what the panel is holding right now
          </p>
        </div>
        <button
          onClick={() => setStats(cache.get())}
          className="rounded-lg bg-zinc-700/60 px-3 py-1.5 text-xs font-medium text-zinc-300 transition-colors hover:bg-zinc-600/60"
        >
          Refresh
        </button>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-xs sm:grid-cols-4">
        <Count label="Queries" value={stats.totalQueries} />
        <Count label="Fresh" value={stats.fresh} accent="emerald" />
        <Count label="Stale" value={stats.stale} accent="amber" />
        <Count label="Errors" value={stats.errors} accent="red" />
      </div>
    </div>
  )
}

function Count({
  label,
  value,
  accent,
}: {
  label: string
  value: number
  accent?: 'emerald' | 'amber' | 'red'
}) {
  const color =
    accent === 'emerald'
      ? 'text-emerald-400'
      : accent === 'amber'
        ? 'text-amber-400'
        : accent === 'red'
          ? 'text-red-400'
          : 'text-zinc-100'

  return (
    <div className="rounded-lg bg-zinc-800/50 px-3 py-2">
      <p className="text-zinc-400">{label}</p>
      <p className={`mt-0.5 font-mono text-lg font-bold ${color}`}>{value}</p>
    </div>
  )
}
