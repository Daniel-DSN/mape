/** HealthBadge — supplier status indicator. */

import type { SupplierHealth } from '../api/types'

export function HealthBadge({ health }: { health: SupplierHealth | null }) {
  if (!health) {
    return <span className="text-xs text-zinc-500">unknown</span>
  }
  const config = {
    alive: {
      icon: '✓',
      classes: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
      label: 'Alive',
    },
    warning: {
      icon: '⚠',
      classes: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
      label: 'Warning',
    },
    dead: {
      icon: '✗',
      classes: 'bg-red-500/15 text-red-400 border-red-500/30',
      label: 'Dead',
    },
  }
  const c = config[health.status] || config.alive

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-xs font-medium ${c.classes}`}
    >
      <span>{c.icon}</span>
      {c.label}
      {health.shipping_speed > 0 && (
        <span className="opacity-60">
          · {health.shipping_speed}★ · {health.orders_count.toLocaleString()}+
        </span>
      )}
    </span>
  )
}
