import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { getDemoAuthPayload } from '../utils/authFallback.mjs'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      token: null,
      refreshToken: null,
      farmer: null,

      setAuth: (token, refreshToken, farmer) =>
        set({ token, refreshToken, farmer }),

      seedDemoAuth: () => {
        const demo = getDemoAuthPayload()
        set({ token: demo.access_token, refreshToken: demo.refresh_token, farmer: demo.farmer })
        return demo
      },

      updateFarmer: (farmer) => set({ farmer }),

      logout: () => set({ token: null, refreshToken: null, farmer: null }),

      isAuthenticated: () => !!get().token,
    }),
    { name: 'krishimitra-auth' }
  )
)
