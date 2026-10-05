/** ProductDetailPage — one SKU: every supplier, the cash flow, how to list it. */

import { useEffect, useRef } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { useOpportunities, useProduct } from '../hooks/useMape'
import { CheapestPanel } from '../components/CheapestPanel'
import { CashFlowSimulator } from '../components/CashFlowSimulator'
import { ArbitragePanel, BenchmarkPanel } from '../components/MarketPanels'
import { ErrorPanel, LoadingGrid } from '../components/PageStates'
import { brl, marginPercent } from '../lib/format'

export function ProductDetailPage() {
  const { sku = '' } = useParams()
  const [searchParams] = useSearchParams()
  const panel = searchParams.get('panel')

  const { data: product, isLoading, error } = useProduct(sku)
  const { data: opportunities } = useOpportunities()
  const opportunity = (opportunities ?? []).find((o) => o.sku === sku)

  // where the keyword comes from: catalog link → trend → catalog keyword → title
  const keyword =
    searchParams.get('q')?.trim() ||
    opportunity?.trend ||
    product?.keywords?.[0] ||
    product?.title ||
    ''

  const suppliersRef = useRef<HTMLDivElement>(null)
  const cashflowRef = useRef<HTMLDivElement>(null)
  const howtoRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!panel || !product) return
    const target =
      panel === 'suppliers'
        ? suppliersRef.current
        : panel === 'cashflow'
          ? cashflowRef.current
          : howtoRef.current
    target?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [panel, product])

  if (isLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8">
        <LoadingGrid count={3} />
      </div>
    )
  }

  if (error || !product) {
    return (
      <div className="mx-auto max-w-7xl space-y-4 px-4 py-8">
        <BackLink />
        <ErrorPanel error={error ?? `No product "${sku}" — it may not be sourced yet.`} />
      </div>
    )
  }

  const marginCents = product.suggested_price_cents - product.unit_cost_cents

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <BackLink />

      {/* Header */}
      <header className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-sm font-mono text-amber-400">{product.sku}</p>
          <h1 className="mt-1 text-xl font-bold tracking-tight text-zinc-100">
            {product.title}
          </h1>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span className="rounded-md border border-zinc-700 bg-zinc-800/60 px-2 py-1 text-zinc-300">
            {product.stage}
          </span>
          <span className="rounded-md border border-zinc-700 bg-zinc-800/60 px-2 py-1 text-zinc-300">
            {product.channel || 'no channel'}
          </span>
        </div>
      </header>

      {/* Pricing facts */}
      <div className="mb-8 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Fact label="Supplier cost" value={brl(product.unit_cost_cents)} />
        <Fact label="Your price" value={brl(product.suggested_price_cents)} accent />
        <Fact
          label="Margin"
          value={`${brl(marginCents)} · ${marginPercent(marginCents, product.suggested_price_cents)}`}
        />
        <Fact
          label="Stock"
          value={
            opportunity
              ? opportunity.stock === null
                ? '∞ (dropship)'
                : String(opportunity.stock)
              : '—'
          }
        />
      </div>

      {/* Suppliers */}
      <div ref={suppliersRef} className="scroll-mt-20">
        {keyword.length >= 2 && <CheapestPanel keyword={keyword} />}
      </div>

      {/* Cash flow */}
      <section ref={cashflowRef} className="mb-8 scroll-mt-20">
        <SectionHeader
          title="Cash flow simulator"
          hint="same numbers the CLI uses — every fee, every day"
        />
        <CashFlowSimulator
          defaultSaleCents={product.suggested_price_cents}
          defaultCostCents={product.unit_cost_cents}
        />
      </section>

      {/* Can I compete? + arbitrage — both need a keyword to search by */}
      {keyword.length >= 2 && (
        <>
          <section className="mb-8">
            <SectionHeader
              title="Can I compete?"
              hint="your fee-aware floor vs the price in the market"
            />
            <BenchmarkPanel keyword={keyword} />
          </section>

          <section className="mb-8">
            <SectionHeader
              title="Sell it somewhere else"
              hint="same product, another country"
            />
            <ArbitragePanel keyword={keyword} />
          </section>
        </>
      )}

      {/* How to list */}
      <section ref={howtoRef} className="scroll-mt-20">
        <SectionHeader
          title="List it"
          hint="publishing is a CLI step — it needs the AliExpress app credentials"
        />
        <div className="rounded-xl border border-zinc-800 bg-zinc-950/60 p-4">
          <pre className="overflow-x-auto text-xs text-zinc-300">
            <code>
              {`python -m mape listing-factory --sku ${product.sku}
# --publish   product.post (the ad)
# --online     put it on sale
# --skip-qualifications   only if the category demands it`}
            </code>
          </pre>
          <p className="mt-3 text-xs text-zinc-500">
            Step 1 first:{' '}
            <code className="text-zinc-400">
              python -m mape listing-categories
            </code>{' '}
            then the attributes of the leaf with{' '}
            <code className="text-zinc-400">listing-attributes --category &lt;id&gt;</code>
          </p>
        </div>
      </section>
    </div>
  )
}

function BackLink() {
  return (
    <Link
      to="/catalog"
      className="inline-block text-sm text-zinc-500 transition-colors hover:text-zinc-200"
    >
      ← Catalog
    </Link>
  )
}

function Fact({
  label,
  value,
  accent,
}: {
  label: string
  value: string
  accent?: boolean
}) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-3">
      <p className="text-xs text-zinc-500">{label}</p>
      <p
        className={`mt-1 text-lg font-bold ${
          accent ? 'text-emerald-400' : 'text-zinc-100'
        }`}
      >
        {value}
      </p>
    </div>
  )
}

function SectionHeader({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
        {title}
      </h2>
      {hint && <span className="text-xs text-zinc-600">{hint}</span>}
    </div>
  )
}
