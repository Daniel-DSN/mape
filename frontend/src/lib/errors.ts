/** Error message extraction — one place for ApiError and plain Error. */

import { ApiError } from '../api/client'

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.detail || `HTTP ${error.status}`
  if (error instanceof Error) return error.message
  return 'Unexpected error'
}
