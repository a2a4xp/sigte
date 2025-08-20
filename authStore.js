import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { auth } from '../lib/supabase'
import { supabase } from '../lib/supabase'

const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      session: null,
      loading: true,
      error: null,

      // Initialize auth state
      initialize: async () => {
        try {
          set({ loading: true, error: null })
          
          const { user, error } = await auth.getCurrentUser()
          
          if (error) {
            console.error('Auth initialization error:', error)
            set({ user: null, session: null, loading: false, error: error.message })
            return
          }

          if (user) {
            // Get user session
            const { data: { session } } = await supabase.auth.getSession()
            set({ user, session, loading: false, error: null })
          } else {
            set({ user: null, session: null, loading: false, error: null })
          }
        } catch (error) {
          console.error('Auth initialization error:', error)
          set({ user: null, session: null, loading: false, error: error.message })
        }
      },

      // Sign in
      signIn: async (email, password) => {
        try {
          set({ loading: true, error: null })
          
          const { data, error } = await auth.signIn(email, password)
          
          if (error) {
            set({ loading: false, error: error.message })
            return { success: false, error: error.message }
          }

          set({ 
            user: data.user, 
            session: data.session, 
            loading: false, 
            error: null 
          })
          
          return { success: true, data }
        } catch (error) {
          console.error('Sign in error:', error)
          set({ loading: false, error: error.message })
          return { success: false, error: error.message }
        }
      },

      // Sign up
      signUp: async (email, password, userData = {}) => {
        try {
          set({ loading: true, error: null })
          
          const { data, error } = await auth.signUp(email, password, userData)
          
          if (error) {
            set({ loading: false, error: error.message })
            return { success: false, error: error.message }
          }

          // Note: User might need to confirm email before being fully authenticated
          set({ loading: false, error: null })
          
          return { success: true, data }
        } catch (error) {
          console.error('Sign up error:', error)
          set({ loading: false, error: error.message })
          return { success: false, error: error.message }
        }
      },

      // Sign out
      signOut: async () => {
        try {
          set({ loading: true, error: null })
          
          const { error } = await auth.signOut()
          
          if (error) {
            set({ loading: false, error: error.message })
            return { success: false, error: error.message }
          }

          set({ user: null, session: null, loading: false, error: null })
          
          return { success: true }
        } catch (error) {
          console.error('Sign out error:', error)
          set({ loading: false, error: error.message })
          return { success: false, error: error.message }
        }
      },

      // Clear error
      clearError: () => set({ error: null }),

      // Update user
      updateUser: (userData) => {
        const currentUser = get().user
        if (currentUser) {
          set({ user: { ...currentUser, ...userData } })
        }
      },

      // Check if user is authenticated
      isAuthenticated: () => {
        const { user, session } = get()
        return !!(user && session)
      },

      // Get user role
      getUserRole: () => {
        const { user } = get()
        return user?.user_metadata?.tipo_usuario || null
      },

      // Get user school
      getUserSchool: () => {
        const { user } = get()
        return user?.user_metadata?.escola_id || null
      }
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        session: state.session
      })
    }
  )
)

// Set up auth state change listener
auth.onAuthStateChange((event, session) => {
  const { set } = useAuthStore.getState()
  
  if (event === 'SIGNED_IN') {
    set({ user: session?.user || null, session, loading: false, error: null })
  } else if (event === 'SIGNED_OUT') {
    set({ user: null, session: null, loading: false, error: null })
  } else if (event === 'TOKEN_REFRESHED') {
    set({ session, loading: false, error: null })
  }
})

export default useAuthStore

