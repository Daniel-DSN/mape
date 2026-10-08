/** APIsPage — the user's own supplier API connections (hub).

Every user manages THEIR keys: save (the backend probes before
accepting), authorize (OAuth to the platform), live check, and
disconnect. Secrets never come back — only a fingerprint.
 */

import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  useAliexpressApi,
  useAliexpressAuthorizeUrl,
  useCheckAliexpressApi,
  useDisconnectAliexpress,
  useSaveAliexpressKeys,
  useTestAliexpressKeys,
} from '../hooks/useMape'
import { ErrorPanel, PageHeader } from '../components/PageStates'

export function APIsPage() {
  const [params, setParams] = useSearchParams()
  const flash = params.get('aliexpress')

  useEffect(() => {
    if (!flash) return
    const t = setTimeout(() => {
      params.delete('aliexpress')
      params.delete('reason')
      params.delete('seller')
      setParams(params, { replace: true })
    }, 8000)
    return () => clearTimeout(t)
  }, [flash, params, setParams])

  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-8">
      <PageHeader
        title="APIs & Conexões"
        subtitle="suas chaves, seus tokens — cada usuário com a própria API"
      />

      {flash === 'connected' && (
        <div className="rounded-xl border border-emerald-700/50 bg-emerald-900/20 px-4 py-3 text-sm text-emerald-300">
          AliExpress conectado — tokens salvos e lacrados na sua conta.
        </div>
      )}
      {flash === 'failed' && (
        <div className="rounded-xl border border-red-700/50 bg-red-900/20 px-4 py-3 text-sm text-red-300">
          A autorização falhou ({params.get('reason') || 'erro'})
          — gere um novo código e tente de novo.
        </div>
      )}

      <AliexpressCard />
    </div>
  )
}

function AliexpressCard() {
  const status = useAliexpressApi()
  const save = useSaveAliexpressKeys()
  const test = useTestAliexpressKeys()
  const check = useCheckAliexpressApi()
  const disconnect = useDisconnectAliexpress()
  const authorize = useAliexpressAuthorizeUrl()

  const [appKey, setAppKey] = useState('')
  const [appSecret, setAppSecret] = useState('')
  const [verdict, setVerdict] = useState('')

  const s = status.data
  const connected = s?.authorized ?? false

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">
            AliExpress
          </h2>
          <p className="mt-1 text-xs text-zinc-600">
            dropship supplier — busca, catálogo, pedidos
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span
            className={
              'rounded-full px-3 py-1 ' +
              (connected
                ? 'bg-emerald-500/15 text-emerald-400'
                : s?.configured
                  ? 'bg-amber-500/15 text-amber-400'
                  : 'bg-zinc-700/40 text-zinc-400')
            }
          >
            {connected ? 'conectado' : s?.configured ? 'chaves salvas' : 'desconectado'}
          </span>
          {s?.source === 'system-fallback' && (
            <span className="rounded-full bg-sky-500/15 px-3 py-1 text-sky-400">
              chaves do sistema (admin)
            </span>
          )}
        </div>
      </div>

      {status.error && (
        <div className="mt-3">
          <ErrorPanel error={status.error} />
        </div>
      )}

      {s?.configured && (
        <div className="mt-4 grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
          <Field label="app key" value={s.app_key} />
          <Field label="secret" value={s.app_secret_hint} />
          <Field
            label="vendedor"
            value={s.seller_id ? `seller ${s.seller_id}` : '—'}
          />
          <Field
            label="sessão expira em"
            value={
              s.access_expires_in_seconds > 0
                ? `${Math.round(s.access_expires_in_seconds / 3600)}h`
                : '—'
            }
          />
        </div>
      )}

      {s?.last_error && (
        <p className="mt-3 rounded-lg bg-red-900/20 px-3 py-2 text-xs text-red-300">
          último erro: {s.last_error}
        </p>
      )}

      {s?.push_url && (
        <div className="mt-4 rounded-lg border border-zinc-800 bg-zinc-900/60 p-3">
          <p className="text-xs font-medium text-zinc-300">
            Message Push (webhook) — cole esta URL no AppConsole da
            AliExpress
          </p>
          <div className="mt-2 flex items-center gap-2">
            <code className="flex-1 overflow-x-auto rounded bg-zinc-950 px-2 py-1 text-xs text-amber-300">
              {s.push_url}
            </code>
            <button
              onClick={() => navigator.clipboard.writeText(s.push_url ?? '')}
              className="rounded bg-zinc-700/60 px-2 py-1 text-xs text-zinc-200 hover:bg-zinc-700"
            >
              copiar
            </button>
          </div>
          <p className="mt-2 text-xs text-zinc-500">
            AppConsole → Message Push → cole a URL, marque os
            message_types de pedido (1, 5, 6, 8, 10, 12, 18, 41) e
            clique em Testing Callback. O endpoint responde em menos de
            500ms e ignora duplicatas.
          </p>
        </div>
      )}

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <input
          value={appKey}
          onChange={(e) => setAppKey(e.target.value)}
          placeholder="app key (ex.: 549672)"
          className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm outline-none focus:border-amber-500/60"
        />
        <input
          value={appSecret}
          onChange={(e) => setAppSecret(e.target.value)}
          placeholder="app secret"
          type="password"
          className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm outline-none focus:border-amber-500/60"
        />
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <button
          onClick={() =>
            test.mutate(
              { app_key: appKey, app_secret: appSecret },
              { onSuccess: (r) => setVerdict(r.verdict) },
            )
          }
          disabled={test.isPending || !appKey || !appSecret}
          className="rounded-lg bg-zinc-700/60 px-4 py-2 text-sm text-zinc-200 transition-colors hover:bg-zinc-700 disabled:opacity-40"
        >
          {test.isPending ? 'Testando…' : 'Testar chaves'}
        </button>
        <button
          onClick={() =>
            save.mutate(
              { app_key: appKey, app_secret: appSecret },
              { onSuccess: () => setAppSecret('') },
            )
          }
          disabled={save.isPending || !appKey || !appSecret}
          className="rounded-lg bg-amber-500/15 px-4 py-2 text-sm text-amber-400 transition-colors hover:bg-amber-500/25 disabled:opacity-40"
        >
          {save.isPending ? 'Salvando…' : 'Salvar'}
        </button>
        {s?.configured && (
          <>
            <button
              onClick={() =>
                authorize.mutate(undefined, {
                  onSuccess: (r) => {
                    window.location.href = r.url
                  },
                })
              }
              disabled={authorize.isPending || connected}
              className="rounded-lg bg-sky-500/15 px-4 py-2 text-sm text-sky-400 transition-colors hover:bg-sky-500/25 disabled:opacity-40"
            >
              {connected ? 'Autorizado ✓' : 'Autorizar'}
            </button>
            <button
              onClick={() => check.mutate(undefined, {
                onSuccess: (r) => setVerdict(r.verdict),
              })}
              disabled={check.isPending}
              className="rounded-lg bg-zinc-700/60 px-4 py-2 text-sm text-zinc-200 transition-colors hover:bg-zinc-700 disabled:opacity-40"
            >
              {check.isPending ? 'Verificando…' : 'Verificar agora'}
            </button>
            <button
              onClick={() => disconnect.mutate()}
              disabled={disconnect.isPending}
              className="rounded-lg bg-red-500/10 px-4 py-2 text-sm text-red-400 transition-colors hover:bg-red-500/20 disabled:opacity-40"
            >
              Desconectar
            </button>
          </>
        )}
      </div>

      {(save.error || test.error || check.error) && (
        <div className="mt-3">
          <ErrorPanel error={save.error || test.error || check.error} />
        </div>
      )}

      {(verdict || save.data?.verdict) && (
        <p className="mt-3 rounded-lg bg-zinc-800/60 px-3 py-2 text-xs text-zinc-300">
          {verdict || save.data?.verdict}
        </p>
      )}
    </div>
  )
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-zinc-800/40 px-3 py-2">
      <p className="text-[10px] uppercase tracking-wide text-zinc-500">{label}</p>
      <p className="mt-0.5 truncate font-mono text-zinc-300">{value}</p>
    </div>
  )
}
