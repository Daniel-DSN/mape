/** useDebounced — hold a value until the user stops typing.

Keystrokes fire one POST to /v1/catalog/search (a real AliExpress
call), so the search box waits 700ms before asking.
*/

import { useEffect, useState } from 'react'

export function useDebounced<T>(value: T, delay = 700): T {
  const [held, setHeld] = useState(value)

  useEffect(() => {
    const timer = setTimeout(() => setHeld(value), delay)
    return () => clearTimeout(timer)
  }, [value, delay])

  return held
}
