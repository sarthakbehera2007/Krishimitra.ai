import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Layout       from './components/Layout'
import LandingPage  from './pages/LandingPage'
import LoginPage    from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import ChatPage     from './pages/ChatPage'
import DiseasePage  from './pages/DiseasePage'
import CropsPage    from './pages/CropsPage'
import WeatherPage  from './pages/WeatherPage'
import MarketPage   from './pages/MarketPage'
import SchemesPage  from './pages/SchemesPage'
import SoilPage     from './pages/SoilPage'
import ProfilePage  from './pages/ProfilePage'

function AppShell({ children }) {
  return <Layout>{children}</Layout>
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route path="/dashboard" element={<AppShell><DashboardPage /></AppShell>} />
      <Route path="/chat" element={<AppShell><ChatPage /></AppShell>} />
      <Route path="/disease" element={<AppShell><DiseasePage /></AppShell>} />
      <Route path="/crops" element={<AppShell><CropsPage /></AppShell>} />
      <Route path="/weather" element={<AppShell><WeatherPage /></AppShell>} />
      <Route path="/market" element={<AppShell><MarketPage /></AppShell>} />
      <Route path="/schemes" element={<AppShell><SchemesPage /></AppShell>} />
      <Route path="/soil" element={<AppShell><SoilPage /></AppShell>} />
      <Route path="/profile" element={<AppShell><ProfilePage /></AppShell>} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
