import { useState } from "react";
import { useNavigate } from "react-router";
import { Mail, Lock, Leaf, Chrome } from "lucide-react";

export default function LoginScreen() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [rememberMe, setRememberMe] = useState(false);

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    navigate("/dashboard");
  };

  return (
    <div className="size-full flex">
      {/* Left Side - Illustration */}
      <div
        className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-[#2E7D32] to-[#1976D2] items-center justify-center p-12 relative overflow-hidden"
        style={{
          backgroundImage: `linear-gradient(rgba(46, 125, 50, 0.9), rgba(25, 118, 210, 0.85)), url('https://images.unsplash.com/photo-1560493676-04071c5f467b?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxtb2Rlcm4lMjBhZ3JpY3VsdHVyZSUyMElvVCUyMHNlbnNvcnMlMjBmYXJtfGVufDF8fHx8MTc3OTY3MDE4NXww&ixlib=rb-4.1.0&q=80&w=1080')`,
          backgroundSize: "cover",
          backgroundPosition: "center",
        }}
      >
        <div className="text-center z-10">
          <Leaf className="w-32 h-32 text-white/20 mx-auto mb-6" />
          <h2 className="text-4xl font-bold text-white mb-4">
            Bienvenido a Solenum AI
          </h2>
          <p className="text-white/90 text-lg max-w-md">
            Sistema web para la detección preliminar de
            enfermedades y deficiencias nutricionales en hojas
            de tomate.
          </p>
        </div>
      </div>

      {/* Right Side - Login Form */}
      <div className="w-full lg:w-1/2 flex items-center justify-center p-8 bg-white">
        <div className="w-full max-w-md">
          <div className="mb-8">
            <div className="flex items-center gap-2 mb-6">
              <Leaf className="w-8 h-8 text-[#2E7D32]" />
              <h1 className="text-2xl font-bold text-gray-800">
                Solenum AI
              </h1>
            </div>
            <h2 className="text-3xl font-bold text-gray-800 mb-2">
              Iniciar Sesión
            </h2>
            <p className="text-gray-600">
              Acceda a su panel de control
            </p>
          </div>

          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label
                htmlFor="email"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Dirección de correo electrónico
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-11 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none transition-all"
                  placeholder="User@example.com"
                  required
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="password"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Contraseña
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-11 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#2E7D32] focus:border-transparent outline-none transition-all"
                  placeholder="••••••••"
                  required
                />
              </div>
            </div>

            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) =>
                    setRememberMe(e.target.checked)
                  }
                  className="w-4 h-4 text-[#2E7D32] border-gray-300 rounded focus:ring-[#2E7D32]"
                />
                <span className="text-sm text-gray-600">
                  Acuérdate de mí
                </span>
              </label>
              <button
                type="button"
                className="text-sm text-[#2E7D32] hover:underline"
              >
                ¿Has olvidado tu contraseña?
              </button>
            </div>

            <button
              type="submit"
              className="w-full bg-[#2E7D32] text-white py-3 rounded-lg hover:bg-[#1B5E20] transition-colors font-medium"
            >
              Entrar
            </button>

            <div className="relative my-6">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-gray-300"></div>
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-4 bg-white text-gray-500">
                  O continuar con
                </span>
              </div>
            </div>

            <button
              type="button"
              className="w-full flex items-center justify-center gap-3 py-3 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <Chrome className="w-5 h-5" />
              <span>Iniciar sesión con Google</span>
            </button>

            <p className="text-center text-sm text-gray-600 mt-6">
              ¿No tienes una cuenta?{" "}
              <button
                type="button"
                onClick={() => navigate("/register")}
                className="text-[#2E7D32] hover:underline font-medium"
              >
                Regístrate aquí
              </button>
            </p>
          </form>
        </div>
      </div>
    </div>
  );
}