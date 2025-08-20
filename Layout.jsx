import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import Header from './Header'
import { useLocation } from 'react-router-dom'

const pageTitle = {
  '/dashboard': 'Dashboard',
  '/alunos': 'Gestão de Alunos',
  '/frequencia': 'Registro de Frequência',
  '/rotas': 'Gestão de Rotas',
  '/veiculos': 'Gestão de Veículos',
  '/monitores': 'Gestão de Monitores',
  '/incidentes': 'Gestão de Incidentes',
  '/eventos': 'Gestão de Eventos',
  '/relatorios': 'Relatórios',
  '/configuracoes': 'Configurações'
}

export default function Layout() {
  const location = useLocation()
  const title = pageTitle[location.pathname] || 'SIG-TE'

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar />
      
      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <Header title={title} />
        
        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

