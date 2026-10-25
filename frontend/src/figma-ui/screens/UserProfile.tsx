
import {
  User,
  Mail,
  Phone,
  MapPin,
  Calendar,
  Edit,
  Sprout,
  LogOut,
  Image,
  ScanSearch,
  CheckCircle,
  FlaskConical,
} from "lucide-react";
import { useNavigate } from "react-router";

const userData = {
  name: "Usuario de Solenum",
  email: "usuario@example.com",
  phone: "No registrado",
  province: "Nicaragua",
  municipality: "No especificado",
  community: "No especificada",
  joinDate: "2026-01-15",
  avatar: "US",
};

const activityStats = [
  { label: "Imágenes analizadas", value: "128" },
  { label: "Enfermedades detectadas", value: "34" },
  { label: "Hojas saludables", value: "62" },
  { label: "Posibles deficiencias", value: "18" },
];

export default function UserProfile() {
  const navigate = useNavigate();

  const handleLogout = () => {
    navigate("/login");
  };

  return (
    <div className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Mi perfil</h1>
        <p className="text-gray-600 mt-1">
          Administra tu información y consulta tu actividad en Solenum AI.
        </p>
      </div>

      {/* Tarjeta de perfil */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="h-32 bg-gradient-to-r from-[#2E7D32] to-[#1976D2]"></div>

        <div className="px-8 pb-8">
          <div className="flex items-end justify-between -mt-16 mb-6">
            <div className="flex items-end gap-6">
              <div className="w-32 h-32 bg-white rounded-xl border-4 border-white shadow-lg flex items-center justify-center">
                <span className="text-5xl font-bold text-[#2E7D32]">
                  {userData.avatar}
                </span>
              </div>

              <div className="pb-2">
                <h2 className="text-2xl font-bold text-gray-800">
                  {userData.name}
                </h2>
                <p className="text-gray-600">Usuario de Solenum AI</p>
              </div>
            </div>

            <button
              type="button"
              className="flex items-center gap-2 px-6 py-2 bg-[#2E7D32] text-white rounded-lg hover:bg-[#1B5E20] transition-colors mb-2"
            >
              <Edit className="w-5 h-5" />
              Editar perfil
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <Mail className="w-5 h-5 text-gray-500" />
                <div>
                  <p className="text-sm text-gray-600">Correo electrónico</p>
                  <p className="font-medium text-gray-800">
                    {userData.email}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Phone className="w-5 h-5 text-gray-500" />
                <div>
                  <p className="text-sm text-gray-600">Teléfono</p>
                  <p className="font-medium text-gray-800">
                    {userData.phone}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <User className="w-5 h-5 text-gray-500" />
                <div>
                  <p className="text-sm text-gray-600">Tipo de cuenta</p>
                  <p className="font-medium text-gray-800">
                    Usuario registrado
                  </p>
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <MapPin className="w-5 h-5 text-gray-500" />
                <div>
                  <p className="text-sm text-gray-600">Ubicación</p>
                  <p className="font-medium text-gray-800">
                    {userData.community}, {userData.municipality},{" "}
                    {userData.province}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Calendar className="w-5 h-5 text-gray-500" />
                <div>
                  <p className="text-sm text-gray-600">Fecha de registro</p>
                  <p className="font-medium text-gray-800">
                    {userData.joinDate}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Estadísticas de actividad */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {activityStats.map((stat, index) => {
          const icons = [Image, ScanSearch, CheckCircle, FlaskConical];
          const Icon = icons[index];

          return (
            <div
              key={index}
              className="bg-white rounded-xl p-6 border border-gray-200"
            >
              <div className="w-10 h-10 bg-[#2E7D32]/10 rounded-lg flex items-center justify-center mb-3">
                <Icon className="w-5 h-5 text-[#2E7D32]" />
              </div>
              <p className="text-sm text-gray-600 mb-1">{stat.label}</p>
              <p className="text-3xl font-bold text-gray-800">{stat.value}</p>
            </div>
          );
        })}
      </div>

      {/* Información del sistema */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-800">
            Acerca de mi actividad
          </h3>
          <p className="text-sm text-gray-600 mt-1">
            Consulta las funciones disponibles en tu cuenta.
          </p>
        </div>

        <div className="divide-y divide-gray-200">
          <div className="p-6 flex items-center gap-4">
            <div className="w-12 h-12 bg-[#1976D2]/10 rounded-lg flex items-center justify-center">
              <Image className="w-6 h-6 text-[#1976D2]" />
            </div>
            <div>
              <h4 className="font-semibold text-gray-800">
                Análisis de imágenes
              </h4>
              <p className="text-sm text-gray-600">
                Sube fotografías de hojas de tomate para analizar sus posibles
                enfermedades o deficiencias nutricionales.
              </p>
            </div>
          </div>

          <div className="p-6 flex items-center gap-4">
            <div className="w-12 h-12 bg-[#2E7D32]/10 rounded-lg flex items-center justify-center">
              <Sprout className="w-6 h-6 text-[#2E7D32]" />
            </div>
            <div>
              <h4 className="font-semibold text-gray-800">
                Resultados y recomendaciones
              </h4>
              <p className="text-sm text-gray-600">
                Consulta los resultados de las evaluaciones y las
                recomendaciones asociadas.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Acciones de la cuenta */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <button
          type="button"
          onClick={() => navigate("/configuracion")}
          className="flex items-center justify-center gap-2 px-6 py-3 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
        >
          <Edit className="w-5 h-5" />
          Configuración de la cuenta
        </button>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center justify-center gap-2 px-6 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
        >
          <LogOut className="w-5 h-5" />
          Cerrar sesión
        </button>
      </div>
    </div>
  );
}
