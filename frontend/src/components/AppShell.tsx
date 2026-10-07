/** AppShell — the frame every page sits in: sidebar nav + user footer. */

import { NavLink, Outlet } from 'react-router-dom'
import { useAuth, useHealth, useLogout } from '../hooks/useMape'

/** Nav mirrors src/mape/security/rbac.py — a page whose data the role
 *  cannot read is not offered (the server still has the last word). */
type Role = 'admin' | 'operador' | 'contador'

const NAV: Array<{ to: string; label: string; end?: boolean; roles: Role[] }> = [
  { to: '/catalog', label: 'Catalog', end: true, roles: ['admin', 'operador', 'contador'] },
  { to: '/search', label: 'Buscar', roles: ['admin', 'operador', 'contador'] },
  { to: '/apis', label: 'APIs', roles: ['admin', 'operador', 'contador'] },
  { to: '/trends', label: 'Trends', roles: ['admin'] },
  { to: '/orders', label: 'Orders', roles: ['admin', 'contador'] },
  { to: '/pdv', label: 'Counter', roles: ['admin', 'operador'] },
  { to: '/stock', label: 'Stock', roles: ['admin', 'operador'] },
  { to: '/reports', label: 'Reports', roles: ['admin', 'contador'] },
  { to: '/system', label: 'System', roles: ['admin'] },
]

export function AppShell() {
  const { data: user } = useAuth()
  const { data: health } = useHealth()
  const logout = useLogout()

  return (
    <div className="flex min-h-screen bg-zinc-950 text-zinc-100">
      <aside className="flex w-56 shrink-0 flex-col border-r border-zinc-800 bg-zinc-900/40">
        <div className="border-b border-zinc-800 px-4 py-4">
          <p className="text-lg font-bold leading-tight">
            <span className="text-amber-400">D'déias</span>{' '}
            <span className="text-zinc-400">Store</span>
          </p>
          <p className="mt-0.5 text-[11px] text-zinc-500">
            One formula, honest margins
          </p>
        </div>

        <nav className="flex-1 space-y-0.5 p-2">
          {NAV.filter((item) => !user || item.roles.includes(user.role)).map(
            (item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `block rounded-md px-3 py-2 text-sm transition-colors ${
                  isActive
                    ? 'bg-amber-500/10 font-medium text-amber-400'
                    : 'text-zinc-400 hover:bg-zinc-800/60 hover:text-zinc-200'
                }`
              }
            >
              {item.label}
            </NavLink>
            ),
          )}
        </nav>

        <div className="space-y-2 border-t border-zinc-800 p-3">
          <span
            className={`inline-flex items-center gap-1.5 rounded-md px-2 py-1 text-xs ${
              health?.status === 'ok'
                ? 'bg-emerald-500/10 text-emerald-400'
                : 'bg-red-500/10 text-red-400'
            }`}
          >
            <span className="h-1.5 w-1.5 rounded-full bg-current" />
            {health?.status || 'connecting...'}
          </span>
          {user && (
            <div className="text-xs">
              <p className="truncate text-zinc-300">{user.display_name}</p>
              <p className="text-zinc-500">
                {user.role} · {user.session_hours_left}h left
              </p>
            </div>
          )}
          <button
            onClick={() => logout.mutate()}
            className="w-full rounded-md bg-zinc-800/60 px-3 py-1.5 text-xs text-zinc-300 transition-colors hover:bg-zinc-700/60"
          >
            Sign out
          </button>
        </div>
      </aside>

      <main className="min-w-0 flex-1">
        <Outlet />
      </main>
    </div>
  )
}
