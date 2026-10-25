//Analizar Hoja
import { useRef, useState } from "react";
import {
  ImagePlus,
  Upload,
  X,
  ScanSearch,
  Leaf,
  FlaskConical,
  CircleCheck,
  AlertTriangle,
  RotateCcw,
  FileImage,
} from "lucide-react";

export default function AnalyzeLeaf() {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState("");

  const handleImage = (file?: File) => {
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      setError("Selecciona un archivo de imagen válido.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("La imagen no debe superar los 10 MB.");
      return;
    }

    if (preview) URL.revokeObjectURL(preview);

    setSelectedImage(file);
    setPreview(URL.createObjectURL(file));
    setError("");
  };

  const clearImage = () => {
    if (preview) URL.revokeObjectURL(preview);

    setSelectedImage(null);
    setPreview(null);
    setError("");
    setIsAnalyzing(false);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleAnalyze = () => {
    if (!selectedImage) {
      setError("Primero selecciona una fotografía de la hoja.");
      return;
    }

    setError(
      "La imagen está lista. Conecta aquí el modelo de IA para obtener el diagnóstico."
    );
  };

  return (
    <div className="space-y-6">
      {/* Encabezado */}
    

   

      {/* Contenido principal */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Carga de imagen */}
        <div className="lg:col-span-3 bg-white rounded-xl p-6 border border-gray-200">
          <div className="flex items-center gap-3 mb-5">
            <div className="w-10 h-10 rounded-lg bg-green-100 flex items-center justify-center">
              <ImagePlus className="w-5 h-5 text-[#2E7D32]" />
            </div>

            <div>
              <h2 className="text-lg font-semibold text-gray-800">
                Fotografía de la hoja
              </h2>
              <p className="text-sm text-gray-500">
                Selecciona una imagen para comenzar
              </p>
            </div>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={(event) =>
              handleImage(event.target.files?.[0])
            }
          />

          {!preview ? (
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => {
                event.preventDefault();
                handleImage(event.dataTransfer.files?.[0]);
              }}
              className="w-full min-h-[300px] border-2 border-dashed border-gray-300 rounded-xl flex flex-col items-center justify-center text-center p-8 hover:border-[#2E7D32] hover:bg-green-50/50 transition-colors"
            >
              <div className="w-16 h-16 bg-green-50 rounded-2xl flex items-center justify-center mb-4">
                <Upload className="w-8 h-8 text-[#2E7D32]" />
              </div>

              <h3 className="font-semibold text-gray-800">
                Arrastra tu imagen aquí
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                o haz clic para buscarla en tu dispositivo
              </p>

              <span className="mt-4 px-4 py-2 bg-[#2E7D32] text-white rounded-lg text-sm font-medium">
                Seleccionar fotografía
              </span>

              <p className="text-xs text-gray-400 mt-4">
                Archivos de imagen · Máximo 10 MB
              </p>
            </button>
          ) : (
            <div className="space-y-4">
              <div className="relative bg-gray-50 rounded-xl border border-gray-200 overflow-hidden">
                <img
                  src={preview}
                  alt="Fotografía de la hoja de tomate seleccionada"
                  className="w-full h-[320px] object-contain"
                />

                <button
                  type="button"
                  onClick={clearImage}
                  aria-label="Eliminar imagen"
                  className="absolute top-3 right-3 w-9 h-9 bg-white border border-gray-200 rounded-lg flex items-center justify-center text-gray-600 hover:text-red-600"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              <div className="flex items-center gap-3 p-3 rounded-lg bg-gray-50 border border-gray-100">
                <FileImage className="w-5 h-5 text-[#2E7D32] shrink-0" />

              

                <CircleCheck className="w-5 h-5 text-green-600 shrink-0" />
              </div>

              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="w-full border border-gray-200 text-gray-700 font-medium py-2.5 px-4 rounded-lg hover:bg-gray-50 transition-colors flex items-center justify-center gap-2"
              >
                <RotateCcw className="w-4 h-4" />
                Cambiar fotografía
              </button>
            </div>
          )}

          {error && (
            <p className="mt-3 text-sm text-gray-600" role="status">
              {error}
            </p>
          )}

          <div className="mt-5 pt-5 border-t border-gray-100">
            <button
              type="button"
              onClick={handleAnalyze}
              disabled={!selectedImage || isAnalyzing}
              className="w-full bg-[#2E7D32] hover:bg-[#256628] disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              <ScanSearch className="w-5 h-5" />
              Analizar imagen
            </button>

            <p className="text-xs text-gray-400 text-center mt-3">
              El diagnóstico depende de las clases que reconoce el modelo.
            </p>
          </div>
        </div>

        {/* Panel lateral */}
        <div className="lg:col-span-2 space-y-6">
          {/* Qué puede identificar */}
          <div className="bg-white rounded-xl p-6 border border-gray-200">
            <h2 className="text-lg font-semibold text-gray-800 mb-1">
              ¿Qué puede identificar?
            </h2>

            <p className="text-sm text-gray-500 mb-5">
              El sistema analiza los patrones visuales de la hoja.
            </p>

            <div className="space-y-4">
              <div className="flex items-start gap-3">
                <div className="w-10 h-10 bg-red-50 rounded-lg flex items-center justify-center shrink-0">
                  <ScanSearch className="w-5 h-5 text-red-600" />
                </div>

                <div>
                  <h3 className="font-medium text-gray-800 text-sm">
                    Enfermedades foliares
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    Reconocimiento de patrones asociados con las
                    enfermedades incluidas en el entrenamiento.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="w-10 h-10 bg-orange-50 rounded-lg flex items-center justify-center shrink-0">
                  <FlaskConical className="w-5 h-5 text-orange-600" />
                </div>

                <div>
                  <h3 className="font-medium text-gray-800 text-sm">
                    Posibles deficiencias nutricionales
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    Identificación de síntomas visuales de las deficiencias
                    que el modelo haya aprendido a clasificar.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center shrink-0">
                  <Leaf className="w-5 h-5 text-[#2E7D32]" />
                </div>

                <div>
                  <h3 className="font-medium text-gray-800 text-sm">
                    Hojas saludables
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    Clasificación como saludable cuando corresponda
                    a una categoría disponible en el modelo.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Recomendaciones para la foto */}
          <div className="bg-white rounded-xl p-6 border border-gray-200">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">
              Consejos para la fotografía
            </h2>

            <div className="space-y-3">
              {[
                "Asegúrate de que la hoja esté enfocada.",
                "Utiliza luz natural y evita las sombras fuertes.",
                "Incluye la hoja completa en la imagen.",
                "Evita fondos que oculten los detalles.",
              ].map((tip, index) => (
                <div key={index} className="flex items-start gap-2">
                  <CircleCheck className="w-4 h-4 text-[#2E7D32] mt-0.5 shrink-0" />
                  <p className="text-sm text-gray-600">{tip}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Aviso */}
          <div className="bg-amber-50 border border-amber-100 rounded-xl p-4 flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
            <p className="text-xs text-gray-600">
              El resultado de una fotografía es una orientación automatizada,
              no una confirmación definitiva. Los síntomas visuales pueden
              tener distintas causas.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
