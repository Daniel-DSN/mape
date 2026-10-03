/** AuthGuard — ALWAYS shows login when there's no session.
 *
 * Handles all three states: loading, no session (error or null), logged in.
 * The fallback ALWAYS renders — no edge case hides it.
 */

import type { ReactNode } from 'react'
import { useAuth } from '../hooks/useMape'
import { LoginComponent } from './LoginComponent'

interface AuthGuardProps {
  children: ReactNode
  roles?: Array<'admin' | 'operador' | 'contador'>
}

export function AuthGuard({ children, roles }: AuthGuardProps) {
  const { data: user, isLoading, isError } = useAuth()

  // Still checking (first render)
  if (isLoading && !isError) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-zinc-950">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-zinc-700 border-t-amber-400" />
      </div>
    )
  }

  // No session (401) or any error → show login
  if (!user) {
    return <LoginComponent />
  }

  // Logged in but wrong role
  if (roles && !roles.includes(user.role)) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-zinc-950">
        <div className="rounded-xl border border-red-500/30 bg-red-500/5 p-8 text-center">
          <p className="text-sm font-medium text-red-400">Access denied</p>
          <p className="mt-1 text-xs text-red-500/70">
            Requires: {roles.join(' or ')}. Your role: {user.role}.
          </p>
        </div>
      </div>
    )
  }

  // Logged in with correct role
  return <>{children}</>
}
