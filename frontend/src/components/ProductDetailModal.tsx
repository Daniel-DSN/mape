/** ProductDetailModal — the AliExpress-style detail the card opens.

Gallery, price, the variant census (each SKU's price/stock), the
store, and the supplier list with ORIGIN flags: local (ship_from ==
the market) highlighted — the domestic option is the whole point.
 */

import { useEffect, useState } from 'react'
import {
  useCatalogProduct, useCatalogSuppliers, useFxRate,
} from '../hooks/useMape'
import { brl, money } from '../lib/format'
import { ErrorPanel, LoadingGrid } from './PageStates'
import type { CatalogDetail } from '../api/types'

const FLAG: Record<string, string> = {
  BR: '🇧🇷', US: '🇺🇸', DE: '🇩🇪', PT: '🇵🇹', ES: '🇪🇸', FR: '🇫🇷',
  IT: '🇮🇹', GB: '🇬🇧', CA: '🇨🇦', MX: '🇲🇽', AR: '🇦🇷', CL: '🇨🇱',
  CO: '🇨🇴', PE: '🇵🇪', AU: '🇦🇺', JP: '🇯🇵', NL: '🇳🇱', BE: '🇧🇪',
  CH: '🇨🇭', SE: '🇸🇪', CN: '🇨🇳', PL: '🇵🇱', TR: '🇹🇷', VN: '🇻🇳',
  IN: '🇮🇳', RU: '🇷🇺', TH: '🇹🇭', ID: '🇮🇩', KR: '🇰🇷',
}
const flag = (code: string) => FLAG[code?.toUpperCase()] ?? `🌏 ${code || '??'}`

export function ProductDetailModal({
  productId, country, onClose,
}: {
  productId: string
  country: string
  onClose: () => void
}) {
  const [skuId, setSkuId] = useState('')
  const [imageIndex, setImageIndex] = useState(0)

  const detail = useCatalogProduct(productId, country, skuId)
  const suppliers = useCatalogSuppliers(productId, country, skuId)
  const fx = useFxRate(detail.data?.currency ?? '', 'BRL')

  useEffect(() => {
    setSkuId('')
    setImageIndex(0)
  }, [productId, country])

  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [onClose])

  const data: CatalogDetail | undefined = detail.data
  const activeSku =
    data?.variants.find((v) => v.sku_id === (skuId || data.sku_id)) ??
    data?.variants[0]
  const priceCents = activeSku?.price_cents ?? data?.cost_cents ?? 0
  const brlBadge =
    fx.data && data && data.currency !== 'BRL'
      ? brl(Math.round(priceCents * Number(fx.data.rate)))
      : null

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      onClick={onClose}
    >
      <div
        className="max-h-[90vh] w-full max-w-5xl overflow-y-auto rounded-2xl border border-zinc-800 bg-zinc-950 p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-zinc-100">
            Detalhe do produto
          </h2>
          <button
            onClick={onClose}
            className="rounded-lg bg-zinc-800/60 px-3 py-1.5 text-sm text-zinc-400 hover:bg-zinc-800"
          >
            Fechar ✕
          </button>
        </div>

        {detail.error && <ErrorPanel error={detail.error} />}
        {detail.isLoading && <LoadingGrid count={2} />}

        {data && (
          <div className="grid gap-6 md:grid-cols-2">
            {/* ── Gallery ──────────────────────────────────────── */}
            <div>
              {data.images[imageIndex] ? (
                <img
                  src={data.images[imageIndex]}
                  alt={data.title}
                  className="mb-3 aspect-square w-full rounded-xl border border-zinc-800 object-cover"
                />
              ) : (
                <div className="mb-3 flex aspect-square w-full items-center justify-center rounded-xl border border-zinc-800 bg-zinc-900 text-6xl">
                  📦
                </div>
              )}
              <div className="flex gap-2 overflow-x-auto pb-1">
                {data.images.map((img, i) => (
                  <button
                    key={i}
                    onClick={() => setImageIndex(i)}
                    className={
                      'h-16 w-16 shrink-0 overflow-hidden rounded-lg border ' +
                      (i === imageIndex
                        ? 'border-amber-500'
                        : 'border-zinc-800 opacity-60 hover:opacity-100')
                    }
                  >
                    <img src={img} alt="" className="h-full w-full object-cover" />
                  </button>
                ))}
              </div>
            </div>

            {/* ── The census ───────────────────────────────────── */}
            <div>
              <h3 className="mb-2 text-base text-zinc-100">{data.title}</h3>

              <div className="mb-4 flex items-baseline gap-3">
                <span className="text-2xl font-bold text-amber-400">
                  {money(priceCents, data.currency)}
                </span>
                {brlBadge && (
                  <span className="text-sm text-zinc-500">
                    ≈ {brlBadge}
                  </span>
                )}
              </div>

              {data.variants.length > 1 && (
                <div className="mb-4">
                  <p className="mb-2 text-xs uppercase tracking-wide text-zinc-500">
                    Variantes ({data.variants.length})
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {data.variants.map((v) => (
                      <button
                        key={v.sku_id}
                        onClick={() => setSkuId(v.sku_id)}
                        className={
                          'rounded-lg border px-3 py-1.5 text-xs transition-colors ' +
                          (v.sku_id === (skuId || data.sku_id)
                            ? 'border-amber-500/60 bg-amber-500/10 text-amber-300'
                            : 'border-zinc-700 bg-zinc-900 text-zinc-400 hover:border-zinc-600')
                        }
                      >
                        {v.sku_attr || v.sku_id}
                        {v.stock !== null && (
                          <span
                            className={
                              'ml-1.5 ' + (v.stock > 0 ? 'text-emerald-500' : 'text-red-500')
                            }
                          >
                            {v.stock > 0 ? `${v.stock}` : 'esgotado'}
                          </span>
                        )}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="mb-4 grid grid-cols-2 gap-2 text-xs text-zinc-400">
                <div className="rounded-lg bg-zinc-900 px-3 py-2">
                  <p className="text-[10px] uppercase text-zinc-500">Loja</p>
                  <p className="text-zinc-200">
                    {data.store_name || '—'}
                    {data.store_rating != null && (
                      <span className="ml-1 text-amber-400">
                        ★ {data.store_rating}
                      </span>
                    )}
                  </p>
                </div>
                <div className="rounded-lg bg-zinc-900 px-3 py-2">
                  <p className="text-[10px] uppercase text-zinc-500">Entrega</p>
                  <p className="text-zinc-200">
                    {data.shipping_days_min > 0
                      ? `${data.shipping_days_min}–${data.shipping_days_max} dias`
                      : 'ver fornecedores'}
                  </p>
                </div>
                {data.rating != null && (
                  <div className="rounded-lg bg-zinc-900 px-3 py-2">
                    <p className="text-[10px] uppercase text-zinc-500">Nota</p>
                    <p className="text-zinc-200">★ {data.rating}</p>
                  </div>
                )}
                {data.orders_count != null && (
                  <div className="rounded-lg bg-zinc-900 px-3 py-2">
                    <p className="text-[10px] uppercase text-zinc-500">Vendas</p>
                    <p className="text-zinc-200">{data.orders_count}+</p>
                  </div>
                )}
              </div>
            </div>

            {/* ── The suppliers (origin flags) ─────────────────── */}
            <div className="md:col-span-2">
              <h4 className="mb-2 text-sm font-semibold text-zinc-300">
                Fornecedores para este mercado
                <span className="ml-2 text-xs font-normal text-zinc-500">
                  🏠 = frete doméstico (sem internacional)
                </span>
              </h4>
              {suppliers.isLoading && (
                <p className="text-xs text-zinc-500">cotando frete…</p>
              )}
              {suppliers.error && <ErrorPanel error={suppliers.error} />}
              <div className="space-y-2">
                {(suppliers.data?.suppliers ?? []).map((s) => (
                  <div
                    key={s.code + s.ship_from_country}
                    className={
                      'flex flex-wrap items-center justify-between gap-2 rounded-xl border px-4 py-2.5 ' +
                      (s.is_local
                        ? 'border-emerald-600/40 bg-emerald-500/5'
                        : 'border-zinc-800 bg-zinc-900/50')
                    }
                  >
                    <div className="flex items-center gap-2 text-sm">
                      <span className="text-lg">{flag(s.ship_from_country)}</span>
                      <span className="text-zinc-200">{s.company}</span>
                      <span className="text-xs text-zinc-500">
                        de {s.ship_from_country || '?'}
                      </span>
                      {s.is_local && (
                        <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-400">
                          LOCAL
                        </span>
                      )}
                      {s.tracking && (
                        <span className="text-[10px] text-zinc-500">📍 rastreável</span>
                      )}
                    </div>
                    <div className="text-right text-xs">
                      <p className="font-semibold text-zinc-200">
                        {money(s.freight_cents, s.currency || data.currency)}
                      </p>
                      <p className="text-zinc-500">
                        {s.min_days}–{s.max_days} dias
                        {s.available_stock != null && ` · ${s.available_stock} un.`}
                      </p>
                    </div>
                  </div>
                ))}
                {suppliers.data?.suppliers.length === 0 && (
                  <p className="text-xs text-zinc-500">
                    nenhuma opção de entrega para este mercado
                  </p>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
