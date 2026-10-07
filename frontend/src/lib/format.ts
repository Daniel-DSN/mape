/** Money helper — format cents as BRL (or any market's currency). */

export function brl(cents: number): string {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency: 'BRL',
  }).format(cents / 100)
}

const CURRENCY_LOCALES: Record<string, string> = {
  BRL: 'pt-BR', USD: 'en-US', EUR: 'de-DE', GBP: 'en-GB',
  CAD: 'en-CA', MXN: 'es-MX', ARS: 'es-AR', CLP: 'es-CL', COP: 'es-CO',
  PEN: 'es-PE', AUD: 'en-AU', JPY: 'ja-JP', CHF: 'de-CH', SEK: 'sv-SE',
}

/** cents in the MARKET's currency — the catalog's honest per-country
 * price (2590 + USD → "$ 25.90"; the BRL badge converts separately). */
export function money(cents: number, currency: string): string {
  if (!currency) return brl(cents)
  try {
    return new Intl.NumberFormat(CURRENCY_LOCALES[currency] ?? 'en-US', {
      style: 'currency',
      currency,
      maximumFractionDigits: currency === 'CLP' || currency === 'JPY' ? 0 : 2,
    }).format(cents / 100)
  } catch {
    return `${currency} ${(cents / 100).toFixed(2)}`
  }
}

export function marginPercent(margin: number, price: number): string {
  if (price === 0) return '0%'
  return `${((margin / price) * 100).toFixed(1)}%`
}

/** cents → the text a money input shows: 123456 → "1234,56". */
export function centsInput(cents: number): string {
  return (cents / 100).toFixed(2).replace('.', ',')
}

/** "R$ 1.234,56" | "1234.56" | "1234,56" → 123456. Null = unusable. */
export function parseCents(raw: string): number | null {
  const cleaned = raw.replace(/[R$\s]/g, '')
  if (!cleaned) return null
  const normalized = cleaned.includes(',')
    ? cleaned.replace(/\./g, '').replace(',', '.')
    : cleaned
  const value = Number(normalized)
  if (!Number.isFinite(value) || value < 0) return null
  return Math.round(value * 100)
}

