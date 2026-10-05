/** SearchPage — live AliExpress search through the USER'S OWN API.

Multi-filter by keyword, price window, minimum orders, rating and
shipping days; two lenses over the same query: products and the
suppliers behind them.
 */

import { useState } from 'react'
import {
  useAliexpressSearch,
  useAliexpressSuppliers,
} from '../hooks/useMape'
import { brl } from '../lib/format'
import {
  EmptyPanel,
  ErrorPanel,
  LoadingGrid,
  PageHeader,
} from '../components/PageStates'

type Tab = 'produtos' | 'fornecedores'

export function SearchPage() {
  const [keyword, setKeyword] = useState('')
  const [sort, setSort] = useState('orders')
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [minOrders, setMinOrders] = useState('')
  const [minRating, setMinRating] = useState('')
  const [maxShipDays, setMaxShipDays] = useState('')
  const [tab, setTab] = useState<Tab>('produtos')
  const [submitted, setSubmitted] = useState('')

  const search = useAliexpressSearch(
    submitted
      ? {
          keyword: submitted,
          sort,
          min_price_cents: parseCentsOrZero(minPrice),
          max_price_cents: parseCentsOrZero(maxPrice),
          min_orders: minOrders ? Number(minOrders) : undefined,
          min_rating: minRating ? Number(minRating) : undefined,
          max_ship_days: maxShipDays ? Number(maxShipDays) : undefined,
        }
      : { keyword: '' },
  )
  const suppliers = useAliexpressSuppliers(submitted)

  function submit() {
    if (keyword.trim().length >= 2) setSubmitted(keyword.trim())
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      <PageHeader
        title="Buscar no AliExpress"
        subtitle="produtos, fornecedores e categorias — via a SUA API conectada"
      />

      {/* ─── the filter bar ─────────────────────────────────────── */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <input
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && submit()}
            placeholder="palavra-chave (ex.: caneca personalizada)"
            className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm outline-none focus:border-amber-500/60 lg:col-span-2"
          />
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm outline-none focus:border-amber-500/60"
          >
            <option value="orders">mais vendidos</option>
            <option value="price_asc">menor preço</option>
            <option value="price_desc">maior preço</option>
            <option value="rating">mais comentários</option>
          </select>
          <button
            onClick={submit}
            disabled={keyword.trim().length < 2 || search.isFetching}
            className="rounded-lg bg-amber-500/15 px-4 py-2 text-sm font-medium text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-40"
          >
            {search.isFetching ? 'Buscando…' : 'Buscar'}
          </button>
        </div>

        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <NumField label="preço mín. (R$)" value={minPrice} onChange={setMinPrice} />
          <NumField label="preço máx. (R$)" value={maxPrice} onChange={setMaxPrice} />
          <NumField label="pedidos mín." value={minOrders} onChange={setMinOrders} />
          <NumField label="nota mín. (0-5)" value={minRating} onChange={setMinRating} />
          <NumField label="entrega máx. (dias)" value={maxShipDays} onChange={setMaxShipDays} />
        </div>
      </div>

      {/* ─── the tabs ────────────────────────────────────────────── */}
      {submitted && (
        <div className="flex gap-2">
          <TabButton
            active={tab === 'produtos'}
            onClick={() => setTab('produtos')}
            label={`Produtos${search.data ? ` (${search.data.filtered}/${search.data.total})` : ''}`}
          />
          <TabButton
            active={tab === 'fornecedores'}
            onClick={() => setTab('fornecedores')}
            label={`Fornecedores${suppliers.data ? ` (${suppliers.data.length})` : ''}`}
          />
        </div>
      )}

      {/* ─── the results ─────────────────────────────────────────── */}
      {!submitted && (
        <EmptyPanel
          title="busque um produto pra começar"
          hint="conecte sua API em APIs & Conexões se ainda não tiver chaves"
        />
      )}

      {submitted && search.error && (
        <ErrorPanel error={search.error} />
      )}

      {submitted && tab === 'produtos' && search.isFetching && <LoadingGrid />}
      {submitted && tab === 'produtos' && search.data && (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {search.data.products.map((p) => (
            <div
              key={p.product_id}
              className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4"
            >
              {p.images[0] && (
                <img
                  src={p.images[0]}
                  alt={p.title}
                  loading="lazy"
                  className="mb-3 h-32 w-full rounded-lg object-cover"
                />
              )}
              <p className="line-clamp-2 min-h-10 text-sm text-zinc-200">
                {p.title}
              </p>
              <p className="mt-2 text-lg font-semibold text-amber-400">
                {brl(p.cost_cents)}
              </p>
              <div className="mt-2 flex flex-wrap gap-2 text-[10px] text-zinc-400">
                <Chip>{p.sku}</Chip>
                {p.orders_count != null && <Chip>{p.orders_count}+ vendas</Chip>}
                {p.rating != null && <Chip>★ {p.rating}</Chip>}
                {p.shipping_days_max > 0 && (
                  <Chip>entrega ≤ {p.shipping_days_max}d</Chip>
                )}
              </div>
            </div>
          ))}
          {search.data.products.length === 0 && (
            <div className="col-span-full">
              <EmptyPanel
                title="nada passou nos filtros"
                hint="amplie a janela de preço ou o mínimo de vendas"
              />
            </div>
          )}
        </div>
      )}

      {submitted && tab === 'fornecedores' && suppliers.isFetching && (
        <LoadingGrid count={4} />
      )}
      {submitted && tab === 'fornecedores' && suppliers.data && (
        <div className="space-y-2">
          {suppliers.data.map((s) => (
            <div
              key={s.supplier_id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-zinc-800 bg-zinc-900/50 px-4 py-3"
            >
              <div>
                <p className="text-sm text-zinc-200">{s.name || s.supplier_id}</p>
                <p className="text-xs text-zinc-500">
                  {s.products_count} produto(s) nesse resultado
                </p>
              </div>
              <div className="flex flex-wrap gap-2 text-[10px] text-zinc-400">
                <Chip>{s.total_orders}+ vendas</Chip>
                {s.best_rating != null && <Chip>★ {s.best_rating}</Chip>}
                {s.cheapest_cents != null && (
                  <Chip>a partir de {brl(s.cheapest_cents)}</Chip>
                )}
              </div>
            </div>
          ))}
          {suppliers.data.length === 0 && (
            <EmptyPanel title="nenhum fornecedor nesse resultado" />
          )}
        </div>
      )}
    </div>
  )
}

function NumField({
  label,
  value,
  onChange,
}: {
  label: string
  value: string
  onChange: (v: string) => void
}) {
  return (
    <label className="block">
      <span className="text-[10px] uppercase tracking-wide text-zinc-500">
        {label}
      </span>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value.replace(/[^\d.,]/g, ''))}
        className="mt-1 w-full rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-1.5 text-sm outline-none focus:border-amber-500/60"
      />
    </label>
  )
}

function Chip({ children }: { children: React.ReactNode }) {
  return (
    <span className="rounded-full bg-zinc-800/80 px-2 py-0.5">{children}</span>
  )
}

function TabButton({
  active,
  onClick,
  label,
}: {
  active: boolean
  onClick: () => void
  label: string
}) {
  return (
    <button
      onClick={onClick}
      className={
        'rounded-lg px-4 py-2 text-sm transition-colors ' +
        (active
          ? 'bg-amber-500/15 text-amber-400'
          : 'bg-zinc-800/50 text-zinc-400 hover:bg-zinc-800')
      }
    >
      {label}
    </button>
  )
}

function parseCentsOrZero(raw: string): number {
  if (!raw) return 0
  const normalized = raw.replace(',', '.')
  const value = Number(normalized)
  if (!Number.isFinite(value) || value <= 0) return 0
  return Math.round(value * 100)
}
