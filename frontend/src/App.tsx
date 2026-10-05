import { QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ErrorBoundary } from './components/ErrorBoundary'
import { AuthGuard } from './components/AuthGuard'
import { AppShell } from './components/AppShell'
import { CatalogPage } from './pages/CatalogPage'
import { SearchPage } from './pages/SearchPage'
import { APIsPage } from './pages/APIsPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { OrdersPage } from './pages/OrdersPage'
import { ProductDetailPage } from './pages/ProductDetailPage'
import { PdvPage } from './pages/PdvPage'
import { ReportsPage } from './pages/ReportsPage'
import { StockPage } from './pages/StockPage'
import { SystemPage } from './pages/SystemPage'
import { TrendsPage } from './pages/TrendsPage'
import { createQueryClient } from './lib/queryConfig'

const queryClient = createQueryClient()

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ErrorBoundary>
        <BrowserRouter>
          <AuthGuard>
            <Routes>
                <Route element={<AppShell />}>
                <Route path="/" element={<Navigate to="/catalog" replace />} />
                <Route path="/catalog" element={<CatalogPage />} />
                <Route path="/search" element={<SearchPage />} />
                <Route path="/apis" element={<APIsPage />} />
                <Route path="/trends" element={<TrendsPage />} />
                <Route path="/orders" element={<OrdersPage />} />
                <Route path="/products/:sku" element={<ProductDetailPage />} />
                <Route path="/pdv" element={<PdvPage />} />
                <Route path="/stock" element={<StockPage />} />
                <Route path="/reports" element={<ReportsPage />} />
                <Route path="/system" element={<SystemPage />} />
                <Route path="*" element={<NotFoundPage />} />
              </Route>
            </Routes>
          </AuthGuard>
        </BrowserRouter>
      </ErrorBoundary>
    </QueryClientProvider>
  )
}
