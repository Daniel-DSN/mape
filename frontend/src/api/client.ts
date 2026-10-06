/** API Client — the single connector to the FastAPI backend.

Features:
- Automatic credentials (cookie-based auth)
- Typed responses matching Python DTOs
- Retry with exponential backoff (matches server's 429 handling)
- Error normalization (never throws raw Response)
- Request deduplication signal (for SingleFlight parity)
- Health-aware (auto-detects backend down)
*/

const BASE_URL = import.meta.env.VITE_API_URL || ''
const MAX_RETRIES = 3
const RETRY_DELAY = 1000 // ms, doubles each retry
const COOKIE_NAME = 'mape_session'

// ─── Error types ─────────────────────────────────────────────────

export class ApiError extends Error {
  readonly status: number
  readonly detail: string
  readonly field?: string
  /** Raw `detail` when the backend sends a structured object
   *  (e.g. PDV 409: message + violations + suggestions). */
  readonly payload?: unknown

  constructor(status: number, detail: string, field?: string, payload?: unknown) {
    super(detail)
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
    this.field = field
    this.payload = payload
  }

  get isAuth() { return this.status === 401 }
  get isForbidden() { return this.status === 403 }
  get isRateLimit() { return this.status === 429 }
  get isValidation() { return this.status === 422 }
  get isConflict() { return this.status === 409 }
  get isServer() { return this.status >= 500 }
}

// ─── Core fetch with retry + error normalization ─────────────────

async function request<T>(
  path: string,
  options: RequestInit = {},
  retryCount = 0,
): Promise<T> {
  const url = `${BASE_URL}${path}`

  try {
    const response = await fetch(url, {
      ...options,
      credentials: 'include', // always send cookies
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'mape-frontend',
        ...options?.headers,
      },
    })

    // Handle no-content responses
    if (response.status === 204) {
      return undefined as T
    }

    // Parse JSON body
    let body: unknown = null
    try {
      body = await response.json()
    } catch {
      body = null
    }

    // Error handling
    if (!response.ok) {
      const rawDetail =
        typeof body === 'object' && body !== null && 'detail' in body
          ? (body as Record<string, unknown>).detail
          : undefined
      const detail =
        typeof rawDetail === 'string'
          ? rawDetail
          : rawDetail && typeof rawDetail === 'object'
            ? String(
                (rawDetail as { message?: unknown }).message ??
                  JSON.stringify(rawDetail),
              )
            : response.statusText

      // Auto-logout on 401 — clear cookie and redirect to login
      if (response.status === 401) {
        document.cookie = `${COOKIE_NAME}=; Max-Age=0; path=/; SameSite=Lax${window.location.protocol === 'https:' ? '; Secure' : ''}`
        // Only redirect if not already on login page
        if (!window.location.pathname.includes('/login')) {
          window.location.href = '/'
        }
      }

      // Extract field from 422 validation errors
      let field: string | undefined
      if (
        response.status === 422 &&
        Array.isArray(body) &&
        body.length > 0 &&
        'path' in body[0]
      ) {
        field = String((body[0] as Record<string, unknown>).path)
      }

      throw new ApiError(response.status, detail, field, rawDetail)
    }

    return body as T
  } catch (error) {
    if (error instanceof ApiError) {
      // Rate limit: retry with backoff
      if (error.isRateLimit && retryCount < MAX_RETRIES) {
        const delay = RETRY_DELAY * Math.pow(2, retryCount)
        await new Promise((r) => setTimeout(r, delay))
        return request<T>(path, options, retryCount + 1)
      }
      throw error
    }

    // Network error (backend down)
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new ApiError(0, 'Cannot reach the server. Is `python -m mape panel` running?')
    }

    throw error
  }
}

// ─── HTTP method helpers ─────────────────────────────────────────

export const http = {
  request: <T>(path: string, options: RequestInit = {}) => request<T>(path, options),
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'POST', body: body !== undefined ? JSON.stringify(body) : undefined }),
  put: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PUT', body: body !== undefined ? JSON.stringify(body) : undefined }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PATCH', body: body !== undefined ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
}
