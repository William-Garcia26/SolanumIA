
import { createBrowserRouter, Navigate } from "react-router";
import LoginScreen from "./screens/LoginScreen";
import RegisterScreen from "./screens/RegisterScreen";
import DashboardLayout from "./layouts/DashboardLayout";
import MainDashboard from "./screens/MainDashboard";
import CropManagement from "./screens/CropManagement";

import AIPrediction from "./screens/AIPrediction";
import RiskDetection from "./screens/RiskDetection";
import IntelligentAlerts from "./screens/IntelligentAlerts";
import Reports from "./screens/Reports";
import UserProfile from "./screens/UserProfile";
import Settings from "./screens/Settings";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <Navigate to="/dashboard" replace />,
  },
  {
    path: "/login",
    element: <LoginScreen />,
  },
  {
    path: "/register",
    element: <RegisterScreen />,
  },
  {
    path: "/dashboard",
    element: <DashboardLayout />,
    children: [
      { index: true, element: <MainDashboard /> },
      { path: "crops", element: <CropManagement /> },
      { path: "ai-predictions", element: <AIPrediction /> },
      { path: "risks", element: <RiskDetection /> },
      { path: "alerts", element: <IntelligentAlerts /> },
      { path: "reports", element: <Reports /> },
      { path: "profile", element: <UserProfile /> },
      { path: "settings", element: <Settings /> },
    ],
  },
]);
