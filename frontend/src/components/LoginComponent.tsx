/** Login component — Google Sign-In button + dev fallback.
 *
 * Google Identity Services (GIS):
 *   Shows the user's Google account from the browser.
 *   Requires a REAL OAuth 2.0 Client ID from Google Cloud Console.
 *
 * Dev fallback:
 *   When no Client ID is configured, shows a simple email form.
 *   Works immediately for development.
 */

import { useEffect, useState, useRef } from 'react'
import { useLogin } from '../hooks/useMape'

// Your Google OAuth 2.0 Client ID (from Google Cloud Console)
// Create at: https://console.cloud.google.com/apis/credentials
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || ''

export function LoginComponent() {
  const login = useLogin()
  const [devEmail, setDevEmail] = useState('elena@mape.local')
  const [error, setError] = useState('')
  const googleBtnRef = useRef<HTMLDivElement>(null)
  const [googleReady, setGoogleReady] = useState(false)

  // The latest mutate — the GIS effect runs ONCE ([]) and must not
  // re-initialize on every render: multiple initialize() calls make
  // GIS instances compete ("only the last initialized instance will
  // be used") and the button click can land on a DEAD one.
  const loginRef = useRef(login.mutate)
  loginRef.current = login.mutate

  // ─── Google Identity Services setup ─────────────────────────────
  useEffect(() => {
    if (!GOOGLE_CLIENT_ID) return

    const initGoogle = () => {
      if (!window.google?.accounts?.id || !googleBtnRef.current) return

      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: (response: { credential: string }) => {
          // Google returned the JWT → send to backend
          loginRef.current(response.credential, {
            onError: (e) => setError(e.message),
          })
        },
        // NO auto_select: with a Google session in the browser it
        // fires silent FedCM flows (NotAllowedError races) that can
        // swallow the button click. The click is the contract.
        use_fedcm_for_prompt: false,
      })

      // Render the official Google button
      window.google.accounts.id.renderButton(
        googleBtnRef.current,
        {
          theme: 'outline',
          size: 'large',
          shape: 'pill',
          text: 'signin_with',
          locale: 'pt-BR',
        },
      )
      setGoogleReady(true)

      // Show One Tap prompt (the dropdown with the user's account)
      window.google.accounts.id.prompt()
    }

    // GIS SDK loaded already?
    if (window.google?.accounts?.id) {
      initGoogle()
    } else {
      // Wait for SDK to load (it's async in index.html)
      const timer = setInterval(() => {
        if (window.google?.accounts?.id) {
          clearInterval(timer)
          initGoogle()
        }
      }, 200)
      return () => clearInterval(timer)
    }
    // ONE initialization — see loginRef above for why.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleDevLogin = () => {
    setError('')
    login.mutate(`dev:${devEmail}:Elena:admin`, {
      onError: (e) => setError(e.message),
    })
  }

  const hasGoogle = !!GOOGLE_CLIENT_ID && googleReady

  return (
    <div className="flex min-h-screen items-center justify-center bg-zinc-950">
      <div className="w-full max-w-sm rounded-2xl border border-zinc-800 bg-zinc-900/50 p-8">
        {/* Brand */}
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="text-amber-400">D'déias</span>{' '}
            <span className="text-zinc-400">Store</span>
          </h1>
          <p className="mt-2 text-xs text-zinc-500">
            De id'deias pra sua casa
          </p>
        </div>

        {/* Google Sign-In button */}
        {GOOGLE_CLIENT_ID && (
          <div className="mb-6 flex justify-center">
            <div ref={googleBtnRef} />
          </div>
        )}

        {error && (
          <p className="mb-4 text-xs text-red-400">{error}</p>
        )}

        {/* Divider when both are shown */}
        {hasGoogle && <div className="mb-4 flex items-center gap-3 text-xs text-zinc-600">
          <hr className="flex-1 border-zinc-800" />
          or
          <hr className="flex-1 border-zinc-800" />
        </div>}

        {/* Dev-mode login — ONLY when Google is not configured: with a
            real verifier the backend rejects dev: credentials, so the
            form would be a dead end pretending to be a door. */}
        {!GOOGLE_CLIENT_ID && (
        <div className="space-y-3">
          <input
            type="email"
            value={devEmail}
            onChange={(e) => setDevEmail(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleDevLogin()}
            placeholder="your@email.com"
            className="w-full rounded-lg border border-zinc-800 bg-zinc-800/50 px-4 py-2.5 text-sm text-zinc-100 placeholder-zinc-600 outline-none transition-colors focus:border-amber-500/50"
            autoFocus
          />
          <button
            onClick={handleDevLogin}
            disabled={login.isPending}
            className="w-full rounded-lg bg-amber-500/20 px-4 py-2.5 text-sm font-medium text-amber-400 transition-colors hover:bg-amber-500/30 disabled:opacity-50"
          >
            {login.isPending ? 'Entrando...' : 'Entrar'}
          </button>
        </div>
        )}

        {/* Footer */}
        <div className="mt-8 border-t border-zinc-800 pt-4 text-center">
          <p className="text-[10px] text-zinc-600">
            D'déias Store | From our ideas to your home
          </p>
        </div>
      </div>
    </div>
  )
}

// Global type for Google Identity Services
declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: {
            client_id: string
            callback: (response: { credential: string }) => void
            auto_select?: boolean
            use_fedcm_for_prompt?: boolean
          }) => void
          renderButton: (
            element: HTMLElement,
            options: Record<string, string>
          ) => void
          prompt: () => void
        }
      }
    }
  }
}
