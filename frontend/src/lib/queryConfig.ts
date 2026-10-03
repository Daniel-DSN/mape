/** Query client configuration — mirrors the server's cache strategy. */

import { QueryClient } from '@tanstack/react-query'
import { ApiError } from '../api/client'

export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Default stale time: 1 min (generous, most data is computed)
        staleTime: 60_000,
        // Retry once for network errors, never for 4xx
        retry: (failureCount, error) => {
          if (error instanceof ApiError) {
            // Never retry auth/validation/rate-limit errors
            if (error.isAuth || error.isForbidden || error.isValidation) return false
            // Retry rate limits (server handles backoff too)
            if (error.isRateLimit) return failureCount < 3
            // Retry server errors once
            if (error.isServer) return failureCount < 1
            return false
          }
          // Network errors: retry twice
          return failureCount < 2
        },
        // Refetch on window focus (keeps data fresh when user returns)
        refetchOnWindowFocus: true,
        // Don't refetch if component hasn't mounted yet
        refetchOnMount: false,
      },
      mutations: {
        // Mutations never auto-retry (idempotency concerns)
        retry: 0,
      },
    },
  })
}
