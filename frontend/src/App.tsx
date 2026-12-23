import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { Layout } from "./components/Layout";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { DashboardPage } from "./pages/DashboardPage";
import { FarmsPage } from "./pages/FarmsPage";
import { DiseaseDetectionPage } from "./pages/DiseaseDetectionPage";
import { RecommendationsPage } from "./pages/RecommendationsPage";
import { WeatherPage } from "./pages/WeatherPage";
import { YieldPredictionPage } from "./pages/YieldPredictionPage";
import { ReportsPage } from "./pages/ReportsPage";
import { KnowledgeCenterPage } from "./pages/KnowledgeCenterPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { AdminUsersPage } from "./pages/AdminUsersPage";
import { AuditLogsPage } from "./pages/AuditLogsPage";
import { ProfilePage } from "./pages/ProfilePage";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

function WithLayout({ children, permission }: { children: React.ReactNode; permission?: string }) {
  return (
    <ProtectedRoute requiredPermission={permission}>
      <Layout>{children}</Layout>
    </ProtectedRoute>
  );
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/dashboard" element={<WithLayout><DashboardPage /></WithLayout>} />
              <Route path="/farms" element={<WithLayout><FarmsPage /></WithLayout>} />
              <Route path="/disease-detection" element={<WithLayout><DiseaseDetectionPage /></WithLayout>} />
              <Route path="/recommendations" element={<WithLayout permission="recommendations.view"><RecommendationsPage /></WithLayout>} />
              <Route path="/weather" element={<WithLayout permission="weather.view"><WeatherPage /></WithLayout>} />
              <Route path="/yield-prediction" element={<WithLayout><YieldPredictionPage /></WithLayout>} />
              <Route path="/reports" element={<WithLayout permission="reports.view"><ReportsPage /></WithLayout>} />
              <Route path="/knowledge" element={<WithLayout permission="knowledge.view"><KnowledgeCenterPage /></WithLayout>} />
              <Route path="/notifications" element={<WithLayout><NotificationsPage /></WithLayout>} />
              <Route path="/admin/users" element={<WithLayout permission="users.view"><AdminUsersPage /></WithLayout>} />
              <Route path="/admin/audit-logs" element={<WithLayout permission="audit.view"><AuditLogsPage /></WithLayout>} />
              <Route path="/profile" element={<WithLayout><ProfilePage /></WithLayout>} />
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </QueryClientProvider>
  );
}

export default App;
