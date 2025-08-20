import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  Users, 
  GraduationCap, 
  Bus, 
  Route, 
  AlertTriangle, 
  Calendar,
  TrendingUp,
  Clock,
  CheckCircle,
  XCircle
} from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import useAuthStore from '@/stores/authStore'
import { db } from '@/lib/supabase'

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8']

export default function Dashboard() {
  const { user, getUserRole } = useAuthStore()
  const userRole = getUserRole()
  const [stats, setStats] = useState({
    alunos: 0,
    rotas: 0,
    monitores: 0,
    incidentes: 0,
    eventos: 0,
    frequenciaHoje: 0
  })
  const [loading, setLoading] = useState(true)
  const [frequenciaData, setFrequenciaData] = useState([])
  const [incidentesData, setIncidentesData] = useState([])

  useEffect(() => {
    loadDashboardData()
  }, [userRole])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      
      // Load basic stats based on user role
      if (userRole === 'MONITOR') {
        await loadMonitorStats()
      } else if (userRole === 'SECRETARIO') {
        await loadSecretarioStats()
      }
      
      // Load charts data
      await loadChartsData()
      
    } catch (error) {
      console.error('Error loading dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadMonitorStats = async () => {
    // Get monitor's routes
    const { data: rotas } = await db.getRotas({ monitor_id: user.id })
    
    // Get students from monitor's routes
    let totalAlunos = 0
    for (const rota of rotas || []) {
      const { data: alunos } = await db.getAlunos({ rota_id: rota.id, status: 'ATIVO' })
      totalAlunos += alunos?.length || 0
    }
    
    // Get today's attendance
    const today = new Date().toISOString().split('T')[0]
    const { data: frequencia } = await db.getFrequencia({ 
      monitor_id: user.id, 
      data_frequencia: today 
    })
    
    // Get recent incidents
    const { data: incidentes } = await db.getIncidentes({ monitor_id: user.id })
    
    setStats({
      alunos: totalAlunos,
      rotas: rotas?.length || 0,
      monitores: 1, // Current monitor
      incidentes: incidentes?.length || 0,
      eventos: 0,
      frequenciaHoje: frequencia?.length || 0
    })
  }

  const loadSecretarioStats = async () => {
    const escolaId = user.user_metadata?.escola_id
    
    if (!escolaId) return
    
    // Get school routes
    const { data: rotas } = await db.getRotas({ escola_id: escolaId })
    
    // Get school students
    let totalAlunos = 0
    for (const rota of rotas || []) {
      const { data: alunos } = await db.getAlunos({ rota_id: rota.id, status: 'ATIVO' })
      totalAlunos += alunos?.length || 0
    }
    
    // Get school monitors
    const { data: monitores } = await db.getUsuarios({ 
      escola_id: escolaId, 
      tipo_usuario: 'MONITOR' 
    })
    
    // Get school incidents
    const { data: incidentes } = await db.getIncidentes()
    const schoolIncidentes = incidentes?.filter(inc => 
      rotas?.some(rota => rota.id === inc.rota_id)
    ) || []
    
    // Get school events
    const { data: eventos } = await db.getEventos({ escola_id: escolaId })
    
    // Get today's attendance
    const today = new Date().toISOString().split('T')[0]
    const { data: frequencia } = await db.getFrequencia({ data_frequencia: today })
    const schoolFrequencia = frequencia?.filter(freq => 
      rotas?.some(rota => rota.id === freq.rota_id)
    ) || []
    
    setStats({
      alunos: totalAlunos,
      rotas: rotas?.length || 0,
      monitores: monitores?.length || 0,
      incidentes: schoolIncidentes.length,
      eventos: eventos?.length || 0,
      frequenciaHoje: schoolFrequencia.length
    })
  }

  const loadChartsData = async () => {
    // Load frequency data for the last 7 days
    const last7Days = Array.from({ length: 7 }, (_, i) => {
      const date = new Date()
      date.setDate(date.getDate() - i)
      return date.toISOString().split('T')[0]
    }).reverse()

    const frequenciaChartData = []
    
    for (const date of last7Days) {
      const { data: frequencia } = await db.getFrequencia({ data_frequencia: date })
      
      const presentes = frequencia?.filter(f => f.status_frequencia === 'PRESENTE').length || 0
      const ausentes = frequencia?.filter(f => f.status_frequencia === 'AUSENTE').length || 0
      
      frequenciaChartData.push({
        date: new Date(date).toLocaleDateString('pt-BR', { weekday: 'short' }),
        presentes,
        ausentes
      })
    }
    
    setFrequenciaData(frequenciaChartData)

    // Load incidents data by type
    const { data: incidentes } = await db.getIncidentes()
    const incidentesPorTipo = {}
    
    incidentes?.forEach(inc => {
      incidentesPorTipo[inc.tipo_incidente] = (incidentesPorTipo[inc.tipo_incidente] || 0) + 1
    })
    
    const incidentesChartData = Object.entries(incidentesPorTipo).map(([tipo, count]) => ({
      name: tipo.replace('_', ' '),
      value: count
    }))
    
    setIncidentesData(incidentesChartData)
  }

  const StatCard = ({ title, value, icon: Icon, description, trend, color = "blue" }) => (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className={`h-4 w-4 text-${color}-600`} />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value}</div>
        {description && (
          <p className="text-xs text-muted-foreground">{description}</p>
        )}
        {trend && (
          <div className="flex items-center pt-1">
            <TrendingUp className="h-3 w-3 text-green-600 mr-1" />
            <span className="text-xs text-green-600">{trend}</span>
          </div>
        )}
      </CardContent>
    </Card>
  )

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 rounded-lg p-6 text-white">
        <h1 className="text-2xl font-bold mb-2">
          Bem-vindo, {user?.user_metadata?.nome_completo || user?.email}!
        </h1>
        <p className="text-blue-100">
          {userRole === 'MONITOR' 
            ? 'Gerencie a frequência e acompanhe suas rotas.' 
            : 'Acompanhe o desempenho do transporte escolar da sua instituição.'
          }
        </p>
        <div className="mt-4">
          <Badge variant="secondary" className="bg-blue-500 text-white">
            {userRole === 'MONITOR' ? 'Monitor' : 'Secretário'}
          </Badge>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Alunos Ativos"
          value={stats.alunos}
          icon={GraduationCap}
          description="Total de alunos cadastrados"
          color="green"
        />
        
        <StatCard
          title="Rotas"
          value={stats.rotas}
          icon={Route}
          description={userRole === 'MONITOR' ? 'Suas rotas' : 'Total de rotas'}
          color="blue"
        />
        
        {userRole === 'SECRETARIO' && (
          <StatCard
            title="Monitores"
            value={stats.monitores}
            icon={Users}
            description="Monitores ativos"
            color="purple"
          />
        )}
        
        <StatCard
          title="Frequência Hoje"
          value={stats.frequenciaHoje}
          icon={CheckCircle}
          description="Registros de hoje"
          color="green"
        />
        
        <StatCard
          title="Incidentes"
          value={stats.incidentes}
          icon={AlertTriangle}
          description="Total de incidentes"
          color="red"
        />
        
        {userRole === 'SECRETARIO' && (
          <StatCard
            title="Eventos"
            value={stats.eventos}
            icon={Calendar}
            description="Eventos agendados"
            color="orange"
          />
        )}
      </div>

      {/* Charts Section */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Frequency Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Frequência dos Últimos 7 Dias</CardTitle>
            <CardDescription>
              Comparativo de presenças e ausências
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={frequenciaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="presentes" fill="#10B981" name="Presentes" />
                <Bar dataKey="ausentes" fill="#EF4444" name="Ausentes" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Incidents Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Incidentes por Tipo</CardTitle>
            <CardDescription>
              Distribuição dos tipos de incidentes
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={incidentesData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {incidentesData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Ações Rápidas</CardTitle>
          <CardDescription>
            Acesse rapidamente as funcionalidades mais utilizadas
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3 lg:grid-cols-4">
            {userRole === 'MONITOR' && (
              <>
                <Button variant="outline" className="h-20 flex flex-col">
                  <ClipboardList className="h-6 w-6 mb-2" />
                  Registrar Frequência
                </Button>
                <Button variant="outline" className="h-20 flex flex-col">
                  <AlertTriangle className="h-6 w-6 mb-2" />
                  Reportar Incidente
                </Button>
              </>
            )}
            
            {userRole === 'SECRETARIO' && (
              <>
                <Button variant="outline" className="h-20 flex flex-col">
                  <GraduationCap className="h-6 w-6 mb-2" />
                  Cadastrar Aluno
                </Button>
                <Button variant="outline" className="h-20 flex flex-col">
                  <Route className="h-6 w-6 mb-2" />
                  Nova Rota
                </Button>
                <Button variant="outline" className="h-20 flex flex-col">
                  <Users className="h-6 w-6 mb-2" />
                  Cadastrar Monitor
                </Button>
                <Button variant="outline" className="h-20 flex flex-col">
                  <Calendar className="h-6 w-6 mb-2" />
                  Agendar Evento
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

