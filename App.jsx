import { useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from '@/components/ui/toaster'
import Layout from '@/components/Layout/Layout'
import LoginForm from '@/components/Auth/LoginForm'
import Dashboard from '@/pages/Dashboard'
import useAuthStore from '@/stores/authStore'
import './App.css'

// Protected Route Component
function ProtectedRoute({ children }) {
  const { user, loading } = useAuthStore()
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }
  
  if (!user) {
    return <Navigate to="/login" replace />
  }
  
  return children
}

// Public Route Component (redirect if authenticated)
function PublicRoute({ children }) {
  const { user, loading } = useAuthStore()
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }
  
  if (user) {
    return <Navigate to="/dashboard" replace />
  }
  
  return children
}

function App() {
  const { initialize } = useAuthStore()

  useEffect(() => {
    initialize()
  }, [initialize])

  return (
    <Router>
      <div className="App">
        <Routes>
          {/* Public Routes */}
          <Route 
            path="/login" 
            element={
              <PublicRoute>
                <LoginForm />
              </PublicRoute>
            } 
          />
          
          {/* Protected Routes */}
          <Route 
            path="/" 
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            
            {/* Placeholder routes - to be implemented */}
            <Route path="alunos" element={<div className="p-6">Gestão de Alunos - Em desenvolvimento</div>} />
            <Route path="frequencia" element={<div className="p-6">Registro de Frequência - Em desenvolvimento</div>} />
            <Route path="rotas" element={<div className="p-6">Gestão de Rotas - Em desenvolvimento</div>} />
            <Route path="veiculos" element={<div className="p-6">Gestão de Veículos - Em desenvolvimento</div>} />
            <Route path="monitores" element={<div className="p-6">Gestão de Monitores - Em desenvolvimento</div>} />
            <Route path="incidentes" element={<div className="p-6">Gestão de Incidentes - Em desenvolvimento</div>} />
            <Route path="eventos" element={<div className="p-6">Gestão de Eventos - Em desenvolvimento</div>} />
            <Route path="relatorios" element={<div className="p-6">Relatórios - Em desenvolvimento</div>} />
            <Route path="configuracoes" element={<div className="p-6">Configurações - Em desenvolvimento</div>} />
          </Route>
          
          {/* Catch all route */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
        
        <Toaster />
      </div>
    </Router>
  )
}

export default App

