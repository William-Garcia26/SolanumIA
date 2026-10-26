import { useState } from "react";
import { useNavigate } from "react-router";
import {
  User,

  MapPin,

  Leaf,
  Lock,
  Eye,
  EyeOff,
} from "lucide-react";

export default function RegisterScreen() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    fullName: "",
    idCard: "",
    email: "",
    phone: "",
    province: "",
    municipality: "",
    community: "",
    password: "",
    confirmPassword: "",
    isTomatoProducer: "",
    farmName: "",
    farmSize: "",
    cultivationSystem: "",
    tomatoExperience: "",
    tomatoVariety: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] =
    useState(false);
  const [error, setError] = useState("");

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
  ) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setError("");
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (formData.password.length < 8) {
      setError(
        "La contraseña debe tener al menos 8 caracteres.",
      );
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError("Las contraseñas no coinciden.");
      return;
    }

    if (!formData.isTomatoProducer) {
      setError("Indica si eres productor de tomate.");
      return;
    }

    // Pendiente: conectar con el servicio de registro.
    setError("");
    navigate("/dashboard");
  };

  return (
    <div className="size-full overflow-auto bg-background">
      <div className="min-h-full flex items-center justify-center p-8">
        <div className="w-full max-w-4xl bg-white rounded-2xl shadow-lg p-8">
          {/* Encabezado original */}
          <div className="mb-8 text-center">
            <div className="flex items-center justify-center gap-2 mb-4">
              <Leaf className="w-10 h-10 text-[#2E7D32]" />
              <h1 className="text-3xl font-bold text-gray-800">
                Solenum AI
              </h1>
            </div>

            <h2 className="text-2xl font-bold text-gray-800 mb-2">
              Crear una cuenta
            </h2>

            <p className="text-gray-600">
              Regístrate para utilizar nuestra plataforma de
              diagnóstico agrícola.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-8">
            {/* Información personal: diseño original */}
            <div>
              <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
                <User className="w-5 h-5 text-[#2E7D32]" />
                Información personal
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Nombre completo
                  </label>
                  <input
                    type="text"
                    name="fullName"
                    value={formData.fullName}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Juan Pérez"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Cédula de identidad
                  </label>
                  <input
                    type="text"
                    name="idCard"
                    value={formData.idCard}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="001-123456-0000A"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Correo electrónico
                  </label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="juan@ejemplo.com"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Número de celular
                  </label>
                  <input
                    type="tel"
                    name="phone"
                    value={formData.phone}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="8888-8888"
                    required
                  />
                </div>

                {/* Contraseña en el lugar de los datos personales */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Contraseña
                  </label>
                  <div className="relative">
                    <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                    <input
                      type={showPassword ? "text" : "password"}
                      name="password"
                      value={formData.password}
                      onChange={handleChange}
                      minLength={8}
                      className="w-full pl-11 pr-12 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                      placeholder="Mínimo 8 caracteres"
                      autoComplete="new-password"
                      required
                    />
                    <button
                      type="button"
                      onClick={() =>
                        setShowPassword(!showPassword)
                      }
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
                      aria-label={
                        showPassword
                          ? "Ocultar contraseña"
                          : "Mostrar contraseña"
                      }
                    >
                      {showPassword ? (
                        <EyeOff className="w-5 h-5" />
                      ) : (
                        <Eye className="w-5 h-5" />
                      )}
                    </button>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Confirmar contraseña
                  </label>
                  <div className="relative">
                    <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                    <input
                      type={
                        showConfirmPassword
                          ? "text"
                          : "password"
                      }
                      name="confirmPassword"
                      value={formData.confirmPassword}
                      onChange={handleChange}
                      minLength={8}
                      className="w-full pl-11 pr-12 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                      placeholder="Repite tu contraseña"
                      autoComplete="new-password"
                      required
                    />
                    <button
                      type="button"
                      onClick={() =>
                        setShowConfirmPassword(
                          !showConfirmPassword,
                        )
                      }
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
                      aria-label={
                        showConfirmPassword
                          ? "Ocultar contraseña"
                          : "Mostrar contraseña"
                      }
                    >
                      {showConfirmPassword ? (
                        <EyeOff className="w-5 h-5" />
                      ) : (
                        <Eye className="w-5 h-5" />
                      )}
                    </button>
                  </div>
                  {formData.confirmPassword &&
                    formData.password !==
                      formData.confirmPassword && (
                      <p className="text-sm text-red-600 mt-1">
                        Las contraseñas no coinciden.
                      </p>
                    )}
                </div>
              </div>
            </div>

            {/* Información de ubicación: diseño original */}
            <div>
              <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
                <MapPin className="w-5 h-5 text-[#1976D2]" />
                Información de ubicación
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Departamento
                  </label>
                  <select
                    name="province"
                    value={formData.province}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    required
                  >
                    <option value="">
                      Seleccionar departamento
                    </option>
                    <option value="Boaco">Boaco</option>
                    <option value="Carazo">Carazo</option>
                    <option value="Chinandega">
                      Chinandega
                    </option>
                    <option value="Chontales">Chontales</option>
                    <option value="Estelí">Estelí</option>
                    <option value="Granada">Granada</option>
                    <option value="Jinotega">Jinotega</option>
                    <option value="León">León</option>
                    <option value="Madriz">Madriz</option>
                    <option value="Managua">Managua</option>
                    <option value="Masaya">Masaya</option>
                    <option value="Matagalpa">Matagalpa</option>
                    <option value="Nueva Segovia">
                      Nueva Segovia
                    </option>
                    <option value="Río San Juan">
                      Río San Juan
                    </option>
                    <option value="Rivas">Rivas</option>
                    <option value="Costa Caribe Norte">
                      Costa Caribe Norte
                    </option>
                    <option value="Costa Caribe Sur">
                      Costa Caribe Sur
                    </option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Municipio
                  </label>
                  <input
                    type="text"
                    name="municipality"
                    value={formData.municipality}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Ingresa tu municipio"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Comunidad
                  </label>
                  <input
                    type="text"
                    name="community"
                    value={formData.community}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Ingresa tu comunidad"
                    required
                  />
                </div>
              </div>
            </div>

            {/* Información del cultivo: nuevos campos */}
            <div>
              <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
                <Leaf className="w-5 h-5 text-[#FF9800]" />
                Información del cultivo
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="md:col-span-3">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    ¿Eres productor de tomate?
                  </label>
                  <select
                    name="isTomatoProducer"
                    value={formData.isTomatoProducer}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    required
                  >
                    <option value="">
                      Selecciona una opción
                    </option>
                    <option value="si">Sí</option>
                    <option value="no">
                      No, pero deseo consultar sobre cultivos de
                      tomate
                    </option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Nombre de la finca o parcela{" "}
                    <span className="text-gray-400">
                      (opcional)
                    </span>
                  </label>
                  <input
                    type="text"
                    name="farmName"
                    value={formData.farmName}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Nombre de la finca"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Área aproximada (hectáreas){" "}
                    <span className="text-gray-400">
                      (opcional)
                    </span>
                  </label>
                  <input
                    type="number"
                    name="farmSize"
                    min="0"
                    step="any"
                    value={formData.farmSize}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Ej. 2.5"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Sistema de cultivo{" "}
                    <span className="text-gray-400">
                      (opcional)
                    </span>
                  </label>
                  <select
                    name="cultivationSystem"
                    value={formData.cultivationSystem}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                  >
                    <option value="">
                      Seleccionar sistema
                    </option>
                    <option value="campo_abierto">
                      Campo abierto
                    </option>
                    <option value="invernadero">
                      Invernadero
                    </option>
                    <option value="casa_malla">
                      Casa de malla
                    </option>
                    <option value="otro">Otro</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Experiencia cultivando tomate{" "}
                    <span className="text-gray-400">
                      (opcional)
                    </span>
                  </label>
                  <select
                    name="tomatoExperience"
                    value={formData.tomatoExperience}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                  >
                    <option value="">
                      Seleccionar experiencia
                    </option>
                    <option value="principiante">
                      Menos de 1 año
                    </option>
                    <option value="intermedio">
                      De 1 a 5 años
                    </option>
                    <option value="experimentado">
                      Más de 5 años
                    </option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Variedad de tomate{" "}
                    <span className="text-gray-400">
                      (opcional)
                    </span>
                  </label>
                  <input
                    type="text"
                    name="tomatoVariety"
                    value={formData.tomatoVariety}
                    onChange={handleChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none"
                    placeholder="Ej. Shanty, Pony..."
                  />
                </div>
              </div>

              <p className="text-sm text-gray-500 mt-3">
                Los datos de la finca son opcionales y puedes
                completarlos más adelante.
              </p>
            </div>

            {/* Mensaje de validación */}
            {error && (
              <p
                role="alert"
                className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800"
              >
                {error}
              </p>
            )}

            {/* Botones originales */}
            <div className="flex gap-4">
              <button
                type="submit"
                className="w-full rounded-lg bg-[#2E7D32] px-4 py-2.5 font-semibold text-white transition-colors hover:bg-[#1B5E20] sm:flex-1"
              >
                Crear cuenta
              </button>

              <button
                type="button"
                onClick={() => navigate("/login")}
                className="flex-1 bg-gray-200 text-gray-700 py-3 rounded-lg hover:bg-gray-300 transition-colors font-medium"
              >
                Volver al inicio de sesión
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}