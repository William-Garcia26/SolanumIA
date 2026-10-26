
import { Navigate, Outlet, Route, Routes } from "react-router-dom";

// Nuestro frontend anterior (respaldo temporal)
import { Layout } from "../components/layout/LovableLayout";
import { HomePage } from "../pages/HomePage";
import { AnalysisPage } from "../pages/AnalysisPage";
import { PendingPage } from "../pages/PendingPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import ResultsPage from "../pages/ResultPage";

// Diseño de Hilary con nuestras funcionalidades
import DashboardLayout from "../figma-ui/layouts/DashboardLayout";
import MainDashboard from "../figma-ui/screens/MainDashboard";
import AnalyzeLeaf from "../figma-ui/screens/CropManagement";
import FigmaResults from "../figma-ui/screens/RiskDetection";
import Recommendations from "../figma-ui/screens/AIPrediction";
import Reports from "../figma-ui/screens/Reports";
import UserProfile from "../figma-ui/screens/UserProfile";
import Settings from "../figma-ui/screens/Settings";

export function App() {
  return (
    <Routes>
      {/* Página inicial: diseño de Hilary */}
      <Route
        path="/"
        element={<Navigate to="/dashboard" replace />}
      />

      {/* Aplicación anterior, conservada como respaldo */}
      <Route
        element={
          <Layout>
            <Outlet />
          </Layout>
        }
      >
        <Route path="/prototipo" element={<HomePage />} />

        <Route
          path="/analizar"
          element={<AnalysisPage />}
        />

        <Route
          path="/resultados"
          element={<ResultsPage />}
        />

        <Route
          path="/historial"
          element={<PendingPage title="Historial" />}
        />

        <Route
          path="/acceso"
          element={<PendingPage title="Acceso" />}
        />
      </Route>

      {/* Dashboard principal de SolanumIA */}
      <Route
        path="/dashboard"
        element={<DashboardLayout />}
      >
        <Route index element={<MainDashboard />} />

        <Route
          path="crops"
          element={<AnalyzeLeaf />}
        />

        <Route
          path="risks"
          element={<FigmaResults />}
        />

        <Route
          path="ai-predictions"
          element={<Recommendations />}
        />

        <Route
          path="reports"
          element={<Reports />}
        />

        <Route
          path="profile"
          element={<UserProfile />}
        />

        <Route
          path="settings"
          element={<Settings />}
        />

        <Route
          path="alerts"
          element={<PendingPage title="Alertas" />}
        />
      </Route>

      {/* Página no encontrada */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
