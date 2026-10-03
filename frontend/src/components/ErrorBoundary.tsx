/** ErrorBoundary — catches render errors and API errors gracefully. */

import { Component } from 'react'
import type { ErrorInfo, ReactNode } from 'react'
import { ApiError } from '../api/client'

interface Props {
  children: ReactNode
  fallback?: (error: Error, retry: () => void) => ReactNode
}

interface State {
  error: Error | null
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null }

  static getDerivedStateFromError(error: Error): State {
    return { error }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    // In production: send to monitoring (Sentry, etc.)
    console.error('[Mape ErrorBoundary]', error, info.componentStack)
  }

  private retry = () => {
    this.setState({ error: null })
  }

  render() {
    if (this.state.error) {
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.retry)
      }

      const apiError = this.state.error instanceof ApiError ? this.state.error : null

      return (
        <div className="flex min-h-[30vh] items-center justify-center p-8">
          <div className="max-w-md rounded-xl border border-red-500/30 bg-red-500/5 p-6 text-center">
            <p className="text-sm font-semibold text-red-400">
              {apiError?.isAuth ? 'Session expired' :
               apiError?.isForbidden ? 'Permission denied' :
                   'Something went wrong'}
            </p>
            <p className="mt-2 text-xs text-red-500/70">
              {this.state.error.message}
            </p>
            {apiError?.isAuth && (
              <p className="mt-2 text-xs text-zinc-500">
                <button
                  className="underline"
                  onClick={() => window.location.reload()}
                >
                  Click to sign in again
                </button>
              </p>
            )}
            {!apiError?.isAuth && (
              <button
                onClick={this.retry}
                className="mt-4 rounded-md bg-red-500/20 px-4 py-2 text-xs font-medium text-red-300 hover:bg-red-500/30"
              >
                Retry
              </button>
            )}
          </div>
        </div>
      )
    }

    return this.props.children
  }
}
