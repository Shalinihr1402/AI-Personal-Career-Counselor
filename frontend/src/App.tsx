import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { ProfileProvider } from './context/ProfileContext'
import ProtectedRoute from './components/ProtectedRoute'
import Home from './pages/Home'
import Login from './pages/Login'
import Signup from './pages/Signup'
import Onboarding from './pages/Onboarding'
import Dashboard from './pages/Dashboard'
import Assessment from './pages/Assessment'
import Roadmap from './pages/Roadmap'
import Today from './pages/Today'
import CareerDetail from './pages/CareerDetail'
import Careers from './pages/Careers'
import CareerRecommendations from './pages/CareerRecommendations'
import InterestDiscovery from './pages/InterestDiscovery'
import After10thGuidance from './pages/After10thGuidance'

function App() {
  return (
    <AuthProvider>
      <ProfileProvider>
        <Router>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />
            <Route path="/onboarding" element={<Onboarding />} />
            <Route path="/career-guidance" element={<After10thGuidance />} />
            <Route path="/after10th" element={<After10thGuidance />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/assessment"
              element={
                <ProtectedRoute>
                  <Assessment />
                </ProtectedRoute>
              }
            />
            <Route
              path="/ai-counselor"
              element={
                <ProtectedRoute>
                  <Assessment />
                </ProtectedRoute>
              }
            />
            <Route
              path="/recommendations"
              element={
                <ProtectedRoute>
                  <CareerRecommendations />
                </ProtectedRoute>
              }
            />
            <Route
              path="/career-matches"
              element={
                <ProtectedRoute>
                  <CareerRecommendations />
                </ProtectedRoute>
              }
            />
            <Route
              path="/discover-interests"
              element={
                <ProtectedRoute>
                  <InterestDiscovery />
                </ProtectedRoute>
              }
            />
            <Route
              path="/interests"
              element={
                <ProtectedRoute>
                  <InterestDiscovery />
                </ProtectedRoute>
              }
            />
            <Route
              path="/careers"
              element={
                <ProtectedRoute>
                  <Careers />
                </ProtectedRoute>
              }
            />
            <Route
              path="/careers/:slug"
              element={
                <ProtectedRoute>
                  <CareerDetail />
                </ProtectedRoute>
              }
            />
            <Route
              path="/roadmap"
              element={
                <ProtectedRoute>
                  <Roadmap />
                </ProtectedRoute>
              }
            />
            <Route
              path="/today"
              element={
                <ProtectedRoute>
                  <Today />
                </ProtectedRoute>
              }
            />
          </Routes>
        </Router>
      </ProfileProvider>
    </AuthProvider>
  )
}

export default App
