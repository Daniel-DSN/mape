/** Shared page states — loading, error and empty, one look everywhere. */

import { errorMessage } from '../lib/errors'

export function ErrorPanel({ error }: { error: unknown }) {
  const isDev =
    typeof window !== 'undefined' &&
    ['localhost', '127.0.0.1'].includes(window.location.hostname)
  return (
    <div className="rounded-xl border border-red-500/30 bg-red-500/5 p-4 text-sm text-red-400">
      {errorMessage(error)}
      {isDev && (
        <p className="mt-1 text-xs text-red-500/70">
          Make sure the backend is running: <code>python -m mape panel</code>
        </p>
      )}
    </div>
  )
}

export function LoadingGrid({ count = 6 }: { count?: number }) {
  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="h-48 animate-pulse rounded-xl bg-zinc-800/40" />
      ))}
    </div>
  )
}

export function EmptyPanel({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-8 text-center">
      <p className="text-sm text-zinc-400">{title}</p>
      {hint && <p className="mt-2 text-xs text-zinc-600">{hint}</p>}
    </div>
  )
}

export function PageHeader({
  title,
  subtitle,
}: {
  title: string
  subtitle?: string
}) {
  return (
    <header className="mb-6">
      <h1 className="text-xl font-bold tracking-tight text-zinc-100">{title}</h1>
      {subtitle && <p className="mt-1 text-sm text-zinc-500">{subtitle}</p>}
    </header>
  )
}
