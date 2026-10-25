
import {
  Bell,
  ShieldCheck,
  Image,
  BrainCircuit,
  Save,
  RotateCcw,
} from "lucide-react";
import { useState } from "react";

export default function Settings() {
  const [settings, setSettings] = useState({
    emailNotifications: true,
    analysisNotifications: true,
    resultNotifications: true,
    saveHistory: true,
    showRecommendations: true,
    confirmBeforeAnalysis: false,
  });

  const handleChange = (key: keyof typeof settings) => {
    setSettings((previous) => ({
      ...previous,
      [key]: !previous[key],
    }));
  };

  const handleSave = () => {
    // Aquí puedes conectar el guardado con tu backend.
    // Por ahora, los cambios solo permanecen en el estado del componente.
    alert("Las preferencias se han actualizado en esta sesión.");
  };

  const handleReset = () => {
    setSettings({
      emailNotifications: true,
      analysisNotifications: true,
      resultNotifications: true,
      saveHistory: true,
      showRecommendations: true,
      confirmBeforeAnalysis: false,
    });
  };

  const renderOption = (
    key: keyof typeof settings,
    title: string,
    description: string
  ) => (
    <div
      className="flex items-center justify-between gap-4 py-4 border-b border-gray-100 last:border-b-0"
      key={key}
    >
      <div>
        <p className="font-medium text-gray-800">{title}</p>
        <p className="text-sm text-gray-600 mt-1">{description}</p>
      </div>

      <button
        type="button"
        role="switch"
        aria-checked={settings[key]}
        aria-label={title}
        onClick={() => handleChange(key)}
        className={`relative w-11 h-6 rounded-full transition-colors flex-shrink-0 ${
          settings[key] ? "bg-[#2E7D32]" : "bg-gray-300"
        }`}
      >
        <span
          className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-transform ${
            settings[key] ? "translate-x-6" : "translate-x-1"
          }`}
        />
      </button>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Encabezado */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Configuración</h1>
        <p className="text-gray-600 mt-1">
          Personaliza tus preferencias de Solenum AI.
        </p>
      </div>

      {/* Preferencias de notificaciones */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 border-b border-gray-200 flex items-center gap-3">
          <div className="w-10 h-10 bg-[#1976D2]/10 rounded-lg flex items-center justify-center">
            <Bell className="w-5 h-5 text-[#1976D2]" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-800">
              Notificaciones
            </h3>
            <p className="text-sm text-gray-600">
              Elige qué avisos deseas recibir.
            </p>
          </div>
        </div>

        <div className="px-6">
          {renderOption(
            "emailNotifications",
            "Notificaciones por correo",
            "Recibir avisos en el correo asociado a tu cuenta."
          )}
          {renderOption(
            "analysisNotifications",
            "Avisos de análisis",
            "Mostrar una notificación cuando termine un análisis."
          )}
          {renderOption(
            "resultNotifications",
            "Resultados importantes",
            "Avisar cuando se detecten posibles enfermedades o deficiencias."
          )}
        </div>
      </div>

      {/* Preferencias de análisis */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 border-b border-gray-200 flex items-center gap-3">
          <div className="w-10 h-10 bg-[#2E7D32]/10 rounded-lg flex items-center justify-center">
            <Image className="w-5 h-5 text-[#2E7D32]" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-800">
              Análisis de hojas
            </h3>
            <p className="text-sm text-gray-600">
              Ajusta cómo se presentan los análisis y sus resultados.
            </p>
          </div>
        </div>

        <div className="px-6">
          {renderOption(
            "saveHistory",
            "Conservar historial",
            "Guardar el historial de análisis para consultarlo posteriormente."
          )}
          {renderOption(
            "showRecommendations",
            "Mostrar recomendaciones",
            "Presentar recomendaciones relacionadas con el resultado detectado."
          )}
          {renderOption(
            "confirmBeforeAnalysis",
            "Confirmar antes de analizar",
            "Solicitar confirmación antes de iniciar el análisis de una imagen."
          )}
        </div>
      </div>

      {/* Privacidad e información */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 flex items-start gap-4">
          <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <ShieldCheck className="w-5 h-5 text-purple-700" />
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-800">
              Privacidad y datos
            </h3>
            <p className="text-sm text-gray-600 mt-1">
              Las fotografías pueden contener información relevante para tus
              análisis. Consulta las políticas de privacidad del sistema para
              conocer cómo se almacenan y utilizan tus imágenes.
            </p>
          </div>
        </div>
      </div>

      {/* Información del modelo */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-6 flex items-start gap-4">
          <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center flex-shrink-0">
            <BrainCircuit className="w-5 h-5 text-orange-600" />
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-800">
              Modelo de inteligencia artificial
            </h3>
            <p className="text-sm text-gray-600 mt-1">
              Solenum AI analiza imágenes de hojas de tomate para identificar
              posibles enfermedades y deficiencias nutricionales. Los resultados
              son orientativos y deben interpretarse según el estado real de la
              planta.
            </p>
          </div>
        </div>
      </div>

      {/* Acciones */}
      <div className="flex flex-wrap justify-end gap-3">
        <button
          type="button"
          onClick={handleReset}
          className="flex items-center gap-2 px-5 py-3 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
        >
          <RotateCcw className="w-5 h-5" />
          Restaurar valores
        </button>

        <button
          type="button"
          onClick={handleSave}
          className="flex items-center gap-2 px-6 py-3 bg-[#2E7D32] text-white rounded-lg hover:bg-[#1B5E20] transition-colors"
        >
          <Save className="w-5 h-5" />
          Guardar preferencias
        </button>
      </div>
    </div>
  );
}
