/** Client-side sanitization — mirrors the server's InputSanitizer.

The server already sanitizes (security/sanitize.py), but defense-in-depth:
the client ALSO rejects obvious attacks before sending, saving a round
trip. The server remains the final authority.
*/

const SQL_PATTERNS = [
  /' OR '1'='1/i,
  /'; DROP TABLE/i,
  /'; DELETE FROM/i,
  /' UNION SELECT/i,
  /SELECT \* FROM/i,
  /INSERT INTO/i,
]

const COMMAND_PATTERNS = [
  /; rm /i,
  /; del /i,
  /\|\|/i,
  /&&/i,
  /\$\(/i,
]

const PATH_PATTERNS = [
  /\/\.\./,
  /^\//,
]

export function sanitizeInput(value: string): { clean: boolean; reason?: string } {
  for (const pattern of SQL_PATTERNS) {
    if (pattern.test(value)) {
      return { clean: false, reason: 'SQL injection detected' }
    }
  }
  for (const pattern of COMMAND_PATTERNS) {
    if (pattern.test(value)) {
      return { clean: false, reason: 'Command injection detected' }
    }
  }
  for (const pattern of PATH_PATTERNS) {
    if (pattern.test(value) && value.length > 1) {
      return { clean: false, reason: 'Path traversal detected' }
    }
  }
  return { clean: true }
}

/** Sanitize an object's string values recursively. */
export function sanitizePayload<T>(data: T): T {
  if (typeof data === 'string') {
    const result = sanitizeInput(data)
    if (!result.clean) {
      throw new Error(result.reason)
    }
    return data as T
  }
  if (typeof data === 'object' && data !== null && !Array.isArray(data)) {
    const sanitized: Record<string, unknown> = {}
    for (const [key, value] of Object.entries(data)) {
      sanitized[key] = sanitizePayload(value)
    }
    return sanitized as T
  }
  if (Array.isArray(data)) {
    return data.map((item) => sanitizePayload(item)) as T
  }
  return data
}
