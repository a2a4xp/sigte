import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { 
  Home, 
  Users, 
  GraduationCap, 
  Bus, 
  Route, 
  ClipboardList, 
  AlertTriangle, 
  Calendar, 
  BarChart3, 
  Settings, 
  LogOut,
  Menu,
  X,
  School
} from 'lucide-react'
import useAuthStore from '@/stores/authStore'

const navigation = [
  {
    name: 'Dashboard',
    href: '/dashboard',
    icon: Home,
    roles: ['MONITOR', 'SECRETARIO']
  },
  {
    name: 'Alunos',
    href: '/alunos',
    icon: GraduationCap,
    roles: ['MONITOR', 'SECRETARIO']
  },
  {
    name: 'Frequência',
    href: '/frequencia',
    icon: ClipboardList,
    roles: ['MONITOR', 'SECRETARIO']
  },
  {
    name: 'Rotas',
    href: '/rotas',
    icon: Route,
    roles: ['MONITOR', 'SECRETARIO']
  },
  {
    name: 'Veículos',
    href: '/veiculos',
    icon: Bus,
    roles: ['SECRETARIO']
  },
  {
    name: 'Monitores',
    href: '/monitores',
    icon: Users,
    roles: ['SECRETARIO']
  },
  {
    name: 'Incidentes',
    href: '/incidentes',
    icon: AlertTriangle,
    roles: ['MONITOR', 'SECRETARIO']
  },
  {
    name: 'Eventos',
    href: '/eventos',
    icon: Calendar,
    roles: ['SECRETARIO']
  },
  {
    name: 'Relatórios',
    href: '/relatorios',
    icon: BarChart3,
    roles: ['SECRETARIO']
  },
  {
    name: 'Configurações',
    href: '/configuracoes',
    icon: Settings,
    roles: ['SECRETARIO']
  }
]

export default function Sidebar({ className }) {
  const [isCollapsed, setIsCollapsed] = useState(false)
  const location = useLocation()
  const { user, signOut, getUserRole } = useAuthStore()
  const userRole = getUserRole()

  const filteredNavigation = navigation.filter(item => 
    item.roles.includes(userRole)
  )

  const handleSignOut = async () => {
    await signOut()
  }

  return (
    <div className={cn(
      "flex flex-col h-full bg-white border-r border-gray-200 transition-all duration-300",
      isCollapsed ? "w-16" : "w-64",
      className
    )}>
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        {!isCollapsed && (
          <div className="flex items-center space-x-2">
            <School className="h-8 w-8 text-blue-600" />
            <div>
              <h1 className="text-lg font-bold text-gray-900">SIG-TE</h1>
              <p className="text-xs text-gray-500">Transporte Escolar</p>
            </div>
          </div>
        )}
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="h-8 w-8 p-0"
        >
          {isCollapsed ? <Menu className="h-4 w-4" /> : <X className="h-4 w-4" />}
        </Button>
      </div>

      {/* User Info */}
      {!isCollapsed && user && (
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center">
              <span className="text-sm font-medium text-blue-600">
                {user.user_metadata?.nome_completo?.charAt(0) || user.email?.charAt(0)}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">
                {user.user_metadata?.nome_completo || user.email}
              </p>
              <p className="text-xs text-gray-500 capitalize">
                {userRole?.toLowerCase()}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <ScrollArea className="flex-1 px-2 py-4">
        <nav className="space-y-1">
          {filteredNavigation.map((item) => {
            const isActive = location.pathname === item.href
            return (
              <Link
                key={item.name}
                to={item.href}
                className={cn(
                  "flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors",
                  isActive
                    ? "bg-blue-100 text-blue-700"
                    : "text-gray-600 hover:bg-gray-100 hover:text-gray-900",
                  isCollapsed && "justify-center"
                )}
                title={isCollapsed ? item.name : undefined}
              >
                <item.icon className={cn("h-5 w-5", !isCollapsed && "mr-3")} />
                {!isCollapsed && item.name}
              </Link>
            )
          })}
        </nav>
      </ScrollArea>

      {/* Footer */}
      <div className="p-2 border-t border-gray-200">
        <Button
          variant="ghost"
          onClick={handleSignOut}
          className={cn(
            "w-full justify-start text-gray-600 hover:text-gray-900 hover:bg-gray-100",
            isCollapsed && "justify-center px-0"
          )}
          title={isCollapsed ? "Sair" : undefined}
        >
          <LogOut className={cn("h-5 w-5", !isCollapsed && "mr-3")} />
          {!isCollapsed && "Sair"}
        </Button>
      </div>
    </div>
  )
}

