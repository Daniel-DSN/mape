/** Money helper — format cents as BRL. */

export function brl(cents: number): string {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency: 'BRL',
  }).format(cents / 100)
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

