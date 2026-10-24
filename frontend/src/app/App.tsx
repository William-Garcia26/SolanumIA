import { Outlet, Route, Routes } from "react-router-dom";

import { Layout } from "../components/layout/LovableLayout";
import { HomePage } from "../pages/HomePage";
import { AnalysisPage } from "../pages/AnalysisPage";
import { PendingPage } from "../pages/PendingPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import ResultsPage from "../pages/ResultPage";


export function App() {
  return (
    <Routes>
      <Route element={<Layout><Outlet /></Layout>}>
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

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
