/** MarginIndicator — visual margin bar. */

import { brl, marginPercent } from '../lib/format'

interface MarginIndicatorProps {
  marginCents: number
  priceCents: number
  floor?: number
}

export function MarginIndicator({ marginCents, priceCents }: MarginIndicatorProps) {
  const pct = priceCents > 0 ? (marginCents / priceCents) * 100 : 0
  const barColor = pct >= 30 ? 'bg-emerald-500' : pct >= 15 ? 'bg-lime-400' : 'bg-amber-400'
  const barWidth = Math.min(100, Math.max(0, pct))

  return (
    <div className="space-y-1">
      <div className="flex items-baseline justify-between text-xs">
        <span className="text-zinc-400">Margin</span>
        <span className="font-semibold text-zinc-100">
          {brl(marginCents)} ({marginPercent(marginCents, priceCents)})
        </span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
        <div
          className={`h-full rounded-full transition-all ${barColor}`}
          style={{ width: `${barWidth}%` }}
        />
      </div>
    </div>
  )
}
