import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 'your_supabase_url'
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 'your_supabase_anon_key'

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// Auth helpers
export const auth = {
  signIn: async (email, password) => {
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password,
    })
    return { data, error }
  },

  signUp: async (email, password, userData = {}) => {
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: userData
      }
    })
    return { data, error }
  },

  signOut: async () => {
    const { error } = await supabase.auth.signOut()
    return { error }
  },

  getCurrentUser: async () => {
    const { data: { user }, error } = await supabase.auth.getUser()
    return { user, error }
  },

  onAuthStateChange: (callback) => {
    return supabase.auth.onAuthStateChange(callback)
  }
}

// Database helpers
export const db = {
  // Escolas
  getEscolas: async () => {
    const { data, error } = await supabase
      .from('escolas')
      .select('*')
      .eq('status', 'ATIVO')
      .order('nome_escola')
    return { data, error }
  },

  // Usuarios
  getUsuarios: async (filters = {}) => {
    let query = supabase
      .from('usuarios')
      .select(`
        *,
        escolas (
          id,
          nome_escola
        )
      `)
    
    if (filters.escola_id) {
      query = query.eq('escola_id', filters.escola_id)
    }
    
    if (filters.tipo_usuario) {
      query = query.eq('tipo_usuario', filters.tipo_usuario)
    }
    
    const { data, error } = await query.order('nome_completo')
    return { data, error }
  },

  // Alunos
  getAlunos: async (filters = {}) => {
    let query = supabase
      .from('alunos')
      .select(`
        *,
        rotas (
          id,
          codigo_rota,
          nome_rota,
          turno,
          escolas (
            nome_escola
          ),
          veiculos (
            placa,
            modelo
          ),
          usuarios (
            nome_completo,
            celular
          )
        )
      `)
    
    if (filters.rota_id) {
      query = query.eq('rota_id', filters.rota_id)
    }
    
    if (filters.status) {
      query = query.eq('status', filters.status)
    }
    
    const { data, error } = await query.order('nome_completo')
    return { data, error }
  },

  // Rotas
  getRotas: async (filters = {}) => {
    let query = supabase
      .from('rotas')
      .select(`
        *,
        escolas (
          id,
          nome_escola
        ),
        veiculos (
          id,
          placa,
          modelo,
          capacidade_total
        ),
        usuarios (
          id,
          nome_completo,
          celular
        )
      `)
    
    if (filters.escola_id) {
      query = query.eq('escola_id', filters.escola_id)
    }
    
    if (filters.monitor_id) {
      query = query.eq('monitor_id', filters.monitor_id)
    }
    
    const { data, error } = await query.order('codigo_rota')
    return { data, error }
  },

  // Frequencia
  getFrequencia: async (filters = {}) => {
    let query = supabase
      .from('frequencia')
      .select(`
        *,
        alunos (
          id,
          nome_completo,
          ra_aluno
        ),
        rotas (
          id,
          codigo_rota,
          nome_rota
        ),
        usuarios (
          id,
          nome_completo
        )
      `)
    
    if (filters.aluno_id) {
      query = query.eq('aluno_id', filters.aluno_id)
    }
    
    if (filters.rota_id) {
      query = query.eq('rota_id', filters.rota_id)
    }
    
    if (filters.monitor_id) {
      query = query.eq('monitor_id', filters.monitor_id)
    }
    
    if (filters.data_frequencia) {
      query = query.eq('data_frequencia', filters.data_frequencia)
    }
    
    if (filters.start_date && filters.end_date) {
      query = query.gte('data_frequencia', filters.start_date)
                   .lte('data_frequencia', filters.end_date)
    }
    
    const { data, error } = await query.order('data_frequencia', { ascending: false })
    return { data, error }
  },

  // Incidentes
  getIncidentes: async (filters = {}) => {
    let query = supabase
      .from('incidentes')
      .select(`
        *,
        rotas (
          id,
          codigo_rota,
          nome_rota,
          escolas (
            nome_escola
          )
        ),
        veiculos (
          id,
          placa,
          modelo
        ),
        usuarios (
          id,
          nome_completo
        )
      `)
    
    if (filters.rota_id) {
      query = query.eq('rota_id', filters.rota_id)
    }
    
    if (filters.monitor_id) {
      query = query.eq('monitor_id', filters.monitor_id)
    }
    
    if (filters.gravidade) {
      query = query.eq('gravidade', filters.gravidade)
    }
    
    const { data, error } = await query.order('data_incidente', { ascending: false })
    return { data, error }
  },

  // Eventos
  getEventos: async (filters = {}) => {
    let query = supabase
      .from('eventos')
      .select(`
        *,
        escolas (
          id,
          nome_escola
        ),
        usuarios (
          id,
          nome_completo
        )
      `)
    
    if (filters.escola_id) {
      query = query.eq('escola_id', filters.escola_id)
    }
    
    if (filters.tipo_evento) {
      query = query.eq('tipo_evento', filters.tipo_evento)
    }
    
    const { data, error } = await query.order('data_evento', { ascending: false })
    return { data, error }
  },

  // Generic CRUD operations
  create: async (table, data) => {
    const { data: result, error } = await supabase
      .from(table)
      .insert(data)
      .select()
      .single()
    return { data: result, error }
  },

  update: async (table, id, data) => {
    const { data: result, error } = await supabase
      .from(table)
      .update(data)
      .eq('id', id)
      .select()
      .single()
    return { data: result, error }
  },

  delete: async (table, id) => {
    const { error } = await supabase
      .from(table)
      .delete()
      .eq('id', id)
    return { error }
  },

  // Real-time subscriptions
  subscribe: (table, callback, filters = {}) => {
    let channel = supabase
      .channel(`${table}_changes`)
      .on('postgres_changes', 
        { 
          event: '*', 
          schema: 'public', 
          table: table,
          ...filters
        }, 
        callback
      )
      .subscribe()
    
    return channel
  },

  unsubscribe: (channel) => {
    supabase.removeChannel(channel)
  }
}

export default supabase

