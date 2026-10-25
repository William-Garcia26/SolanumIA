
import { Outlet, Route, Routes } from "react-router-dom";
import AnalyzeLeaf from "../figma-ui/screens/CropManagement";
import { Layout } from "../components/layout/LovableLayout";
import { HomePage } from "../pages/HomePage";
import { AnalysisPage } from "../pages/AnalysisPage";
import { PendingPage } from "../pages/PendingPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import ResultsPage from "../pages/ResultPage";
import FigmaResults from "../figma-ui/screens/RiskDetection";
import Recommendations from "../figma-ui/screens/AIPrediction";
// Componentes visuales de Hilary (Figma Make)
import DashboardLayout from "../figma-ui/layouts/DashboardLayout";
import MainDashboard from "../figma-ui/screens/MainDashboard";

export function App() {
  return (
    <Routes>
      {/* Aplicación funcional que ya desarrollamos */}
      <Route
        element={
          <Layout>
            <Outlet />
          </Layout>
        }
      >
        <Route path="/" element={<HomePage />} />
        <Route path="/analizar" element={<AnalysisPage />} />
        <Route path="/resultados" element={<ResultsPage />} />

        <Route
          path="/historial"
          element={<PendingPage title="Historial" />}
        />

        <Route
          path="/acceso"
          element={<PendingPage title="Acceso" />}
        />
      </Route>

      {/* Dashboard de Hilary, utilizando el mismo React Router */}
      <Route path="/dashboard" element={<DashboardLayout />}>
        <Route
          index
          element={
            <>
              <div
                role="note"
                className="mb-5 rounded-xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900"
              >
                <strong>Vista preliminar de Figma Make.</strong>{" "}
                Las estadísticas y los datos de esta pantalla
                son ejemplos de diseño, no análisis reales.
              </div>

              <MainDashboard />
            </>
          }
        />

        <Route path="crops" element={<AnalyzeLeaf />} />
        <Route path="risks" element={<FigmaResults />} />

        <Route
          path="ai-predictions"
          element={<Recommendations />}
        />

        <Route
          path="reports"
          element={<PendingPage title="Reportes" />}
        />

        <Route
          path="profile"
          element={<PendingPage title="Perfil" />}
        />

        <Route
          path="settings"
          element={<PendingPage title="Configuración" />}
        />

        <Route
          path="alerts"
          element={<PendingPage title="Alertas" />}
        />
      </Route>

      {/* Ruta inexistente */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
