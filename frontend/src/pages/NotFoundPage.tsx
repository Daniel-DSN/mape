/** 404 — unknown route sends the user back to the catalog. */

import { Link } from 'react-router-dom'

export function NotFoundPage() {
  return (
    <div className="mx-auto flex min-h-screen max-w-lg flex-col items-center justify-center px-4 text-center">
      <p className="text-6xl font-bold text-amber-400">404</p>
      <p className="mt-4 text-sm text-zinc-400">This page does not exist.</p>
      <Link
        to="/catalog"
        className="mt-6 rounded-lg bg-amber-500/15 px-4 py-2 text-sm text-amber-400 transition-colors hover:bg-amber-500/25"
      >
        Back to catalog
      </Link>
    </div>
  )
}
