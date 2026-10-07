/** CatalogPage — the consultation browse, per country.

The AliExpress-like experience: pick the market, search (or browse),
scroll forever (the platform's own pageIndex), every product a card
with availability marks; click → the AliExpress-style detail.

ALWAYS per country (a US price never poses as BR's truth). The
supplier dimension: 🏠 = a LOCAL ship_from exists (domestic freight
— avoid international when the country can supply itself); the
chips filter Todos / Local / Internacional.
 */

import { useEffect, useMemo, useRef, useState } from 'react'
import {
  useCatalogBadges, useCatalogBrowse, useAliexpressCountries,
} from '../hooks/useMape'
import { ProductDetailModal } from '../components/ProductDetailModal'
import { useDebounced } from '../hooks/useDebounced'
import { money } from '../lib/format'
import { EmptyPanel, ErrorPanel } from '../components/PageStates'
import type { CatalogBadge } from '../api/types'

type Origin = 'all' | 'local' | 'intl'

const FLAG: Record<string, string> = {
  BR: '🇧🇷', US: '🇺🇸', DE: '🇩🇪', PT: '🇵🇹', ES: '🇪🇸', FR: '🇫🇷',
  IT: '🇮🇹', GB: '🇬🇧', CA: '🇨🇦', MX: '🇲🇽', AR: '🇦🇷', CL: '🇨🇱',
  CO: '🇨🇴', PE: '🇵🇪', AU: '🇦🇺', JP: '🇯🇵', NL: '🇳🇱', BE: '🇧🇪',
  CH: '🇨🇭', SE: '🇸🇪',
}

export function CatalogPage() {
  const [keyword, setKeyword] = useState('caneca')
  const [country, setCountry] = useState('BR')
  const [sort, setSort] = useState('orders')
  const [origin, setOrigin] = useState<Origin>('all')
  const [detail, setDetail] = useState<string | null>(null)

  const liveKeyword = useDebounced(keyword.trim(), 700)
  const browseReady = liveKeyword.length >= 2

  const countries = useAliexpressCountries()

  const browse = useCatalogBrowse({
    keyword: liveKeyword,
    country, sort,
    enabled: browseReady,
  })

  // Flatten the infinite pages into the card list
  const items = useMemo(
    () => browse.data?.pages.flatMap((p) => p.products) ?? [],
    [browse.data],
  )
  const marketCurrency =
    browse.data?.pages[0]?.currency ?? 'BRL'

  // Badges: one batch per VISIBLE page set (the freight cache makes
  // the second view instant; the first view pays ~1 quote per card)
  const badgeIds = useMemo(
    () => items.map((p) => p.product_id),
    [items],
  )
  const badgesQuery = useCatalogBadges(country, badgeIds)
  const badges = useMemo(() => {
    const map = new Map<string, CatalogBadge>()
    for (const b of badgesQuery.data?.badges ?? []) map.set(b.product_id, b)
    return map
  }, [badgesQuery.data])

  // Origin filter reads the badges (client-side, the marks drive it)
  const visible = useMemo(() => {
    if (origin === 'all') return items
    return items.filter((p) => {
      const badge = badges.get(p.product_id)
      if (!badge || !badge.quotable) return false
      return origin === 'local' ? badge.has_local : !badge.has_local
    })
  }, [items, badges, origin])

  // Infinite scroll sentinel
  const sentinel = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const node = sentinel.current
    if (!node || !browse.hasNextPage) return
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && !browse.isFetchingNextPage) {
          browse.fetchNextPage()
        }
      },
      { rootMargin: '600px' },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [browse.hasNextPage, browse.isFetchingNextPage, browse.fetchNextPage])

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      {/* ─── The controls ─────────────────────────────────────────── */}
      <div className="mb-6 space-y-3">
        <div className="flex flex-wrap gap-3">
          <input
            type="text"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            placeholder="Buscar no AliExpress (≥2 letras)"
            className="min-w-56 flex-1 rounded-xl border border-zinc-800 bg-zinc-900/70 px-4 py-2.5 text-sm text-zinc-100 placeholder-zinc-600 outline-none focus:border-zinc-600"
          />
          <select
            value={country}
            onChange={(e) => setCountry(e.target.value)}
            className="rounded-xl border border-zinc-800 bg-zinc-900/70 px-3 py-2.5 text-sm outline-none focus:border-zinc-600"
          >
            {countries.data?.map((c) => (
              <option key={c.code} value={c.code}>
                {FLAG[c.code] ?? '🌐'} {c.name} ({c.code}){c.home ? ' · base' : ''}
              </option>
            ))}
          </select>
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="rounded-xl border border-zinc-800 bg-zinc-900/70 px-3 py-2.5 text-sm outline-none focus:border-zinc-600"
          >
            <option value="orders">mais vendidos</option>
            <option value="price_asc">menor preço</option>
            <option value="price_desc">maior preço</option>
            <option value="rating">mais comentários</option>
          </select>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="text-zinc-500">fornecedores:</span>
          <OriginChip
            active={origin === 'all'}
            onClick={() => setOrigin('all')}
            label="🌐 Todos"
          />
          <OriginChip
            active={origin === 'local'}
            onClick={() => setOrigin('local')}
            label="🏠 Local no país"
          />
          <OriginChip
            active={origin === 'intl'}
            onClick={() => setOrigin('intl')}
            label="✈️ Internacional"
          />
        </div>
      </div>

      {/* ─── The states ─────────────────────────────────────────── */}
      {!browseReady && (
        <EmptyPanel
          title="digite ao menos 2 letras pra navegar"
          hint="cada país mostra o custo NA moeda daquele país"
        />
      )}
      {browseReady && browse.error && <ErrorPanel error={browse.error} />}
      {browseReady && browse.isLoading && (
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <div
              key={i}
              className="h-64 animate-pulse rounded-xl border border-zinc-800 bg-zinc-900/50"
            />
          ))}
        </div>
      )}

      {/* ─── The cards ──────────────────────────────────────────── */}
      {browseReady && !browse.isLoading && visible.length > 0 && (
        <>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-4">
            {visible.map((p) => (
              <CatalogCard
                key={p.product_id}
                product={p}
                currency={marketCurrency}
                badge={badges.get(p.product_id)}
                badgesLoading={badgesQuery.isLoading}
                onClick={() => setDetail(p.product_id)}
              />
            ))}
          </div>

          <div ref={sentinel} className="h-16" />

          {browse.isFetchingNextPage && (
            <p className="py-4 text-center text-sm text-zinc-500">
              carregando mais produtos…
            </p>
          )}
          {!browse.hasNextPage && (
            <p className="py-6 text-center text-xs text-zinc-600">
              fim do catálogo deste país
            </p>
          )}
        </>
      )}

      {browseReady && !browse.isLoading && visible.length === 0 && !browse.error && (
        <EmptyPanel
          title={
            origin === 'all'
              ? 'nada encontrado neste país'
              : 'nenhum produto com fornecedores desse filtro'
          }
          hint={
            origin === 'local'
              ? 'produtos com entrega LOCAL aparecem com o badge 🏠'
              : 'ajuste o filtro ou a busca'
          }
        />
      )}

      {detail && (
        <ProductDetailModal
          productId={detail}
          country={country}
          onClose={() => setDetail(null)}
        />
      )}
    </div>
  )
}

function CatalogCard({
  product, currency, badge, badgesLoading, onClick,
}: {
  product: import('../api/types').CatalogProduct
  currency: string
  badge?: CatalogBadge
  badgesLoading: boolean
  onClick: () => void
}) {
  return (
    <button
      onClick={onClick}
      className="group flex flex-col overflow-hidden rounded-xl border border-zinc-800 bg-zinc-900/50 text-left transition-all hover:-translate-y-0.5 hover:border-zinc-600 hover:shadow-lg hover:shadow-black/40"
    >
      <div className="relative aspect-square overflow-hidden bg-zinc-900">
        {product.images[0] ? (
          <img
            src={product.images[0]}
            alt={product.title}
            loading="lazy"
            className="h-full w-full object-cover transition-transform group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-4xl">
            📦
          </div>
        )}

        {/* The availability marks */}
        <div className="absolute left-2 top-2 flex flex-col gap-1">
          {badgesLoading && !badge && (
            <span className="rounded-full bg-black/60 px-2 py-0.5 text-[10px] text-zinc-400">
              ⏳ cotando…
            </span>
          )}
          {badge?.quotable && badge.has_local && (
            <span className="rounded-full bg-emerald-500/90 px-2 py-0.5 text-[10px] font-semibold text-emerald-950">
              🏠 LOCAL
            </span>
          )}
          {badge?.quotable && !badge.has_local && (
            <span className="rounded-full bg-black/60 px-2 py-0.5 text-[10px] text-zinc-300">
              ✈️ internacional
            </span>
          )}
          {badge && !badge.quotable && (
            <span className="rounded-full bg-black/60 px-2 py-0.5 text-[10px] text-zinc-500">
              sem cotação
            </span>
          )}
        </div>

        {product.stock != null && (
          <span
            className={
              'absolute right-2 top-2 rounded-full px-2 py-0.5 text-[10px] font-semibold ' +
              (product.stock > 0
                ? 'bg-black/70 text-emerald-400'
                : 'bg-red-950/90 text-red-400')
            }
          >
            {product.stock > 0 ? `${product.stock} un.` : 'esgotado'}
          </span>
        )}
      </div>

      <div className="flex flex-1 flex-col p-3">
        <p className="line-clamp-2 min-h-10 text-xs text-zinc-300">
          {product.title}
        </p>
        <div className="mt-2 flex items-baseline gap-2">
          <span className="text-base font-bold text-amber-400">
            {money(product.cost_cents, product.currency || currency)}
          </span>
          {badge?.local_freight_cents != null && (
            <span className="text-[10px] text-zinc-500">
              + {money(badge.local_freight_cents, badge.currency || currency)} 🏠
            </span>
          )}
        </div>
        <div className="mt-1.5 flex flex-wrap gap-2 text-[10px] text-zinc-500">
          {product.orders_count != null && <span>{product.orders_count}+ vendas</span>}
          {product.rating != null && <span>★ {product.rating}</span>}
          {product.shipping_days_max > 0 && <span>≤{product.shipping_days_max}d</span>}
        </div>
      </div>
    </button>
  )
}

function OriginChip({
  active, onClick, label,
}: {
  active: boolean
  onClick: () => void
  label: string
}) {
  return (
    <button
      onClick={onClick}
      className={
        'rounded-full px-3 py-1.5 transition-colors ' +
        (active
          ? 'bg-amber-500/15 text-amber-400'
          : 'bg-zinc-800/50 text-zinc-500 hover:bg-zinc-800')
      }
    >
      {label}
    </button>
  )
}
