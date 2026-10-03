import { QueryClientProvider } from '@tanstack/react-query'
import { ErrorBoundary } from './components/ErrorBoundary'
import { AuthGuard } from './components/AuthGuard'
import { CatalogPage } from './pages/CatalogPage'
import { createQueryClient } from './lib/queryConfig'

const queryClient = createQueryClient()

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ErrorBoundary>
        <main className="min-h-screen">
          <AuthGuard>
            <CatalogPage />
          </AuthGuard>
        </main>
      </ErrorBoundary>
    </QueryClientProvider>
  )
}
