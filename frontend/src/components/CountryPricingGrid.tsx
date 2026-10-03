/** CountryPricingGrid — price and margin per country. */

import { brl, marginPercent } from '../lib/format'

interface CountryPrice {
  country: string
  priceCents: number
  marginCents: number
  viable: boolean
}

const FLAGS: Record<string, string> = {
  BR: '🇧🇷', US: '🇺🇸', DE: '🇩🇪', FR: '🇫🇷', IT: '🇮🇹', ES: '🇪🇸',
  GB: '🇬🇧', JP: '🇯🇵', KR: '🇰🇷', VN: '🇻🇳', TH: '🇹🇭', MY: '🇲🇾',
  MX: '🇲🇽', CA: '🇨🇦', AU: '🇦🇺', IN: '🇮🇳', CN: '🇨🇳', NL: '🇳🇱',
}

export function CountryPricingGrid({ prices }: { prices: CountryPrice[] }) {
  if (!prices.length) return null

  return (
    <div className="space-y-1.5">
      <p className="text-xs font-medium text-zinc-400">Margins by country</p>
      <div className="grid grid-cols-2 gap-x-4 gap-y-1">
        {prices.map((cp) => (
          <div
            key={cp.country}
            className={`flex items-center justify-between text-xs ${
              cp.viable ? 'text-zinc-200' : 'text-zinc-500'
            }`}
          >
            <span className="flex items-center gap-1.5">
              <span className="text-sm">{FLAGS[cp.country] || '🌍'}</span>
              <span>{cp.country}</span>
            </span>
            <span>
              {brl(cp.priceCents)}
              <span className={`ml-1 ${cp.marginCents > 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                {cp.marginCents > 0 ? `+${marginPercent(cp.marginCents, cp.priceCents)}` : '—'}
              </span>
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
