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
