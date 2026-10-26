import { useEffect } from "react";
import { useNavigate } from "react-router";
import { Leaf, Sprout } from "lucide-react";

export default function SplashScreen() {
  const navigate = useNavigate();

  useEffect(() => {
    const timer = setTimeout(() => {
      navigate("/login");
    }, 3000);

    return () => clearTimeout(timer);
  }, [navigate]);

  return (
    <div
      className="size-full flex items-center justify-center relative overflow-hidden"
      style={{
        backgroundImage: `linear-gradient(rgba(46, 125, 50, 0.85), rgba(25, 118, 210, 0.75)), url('https://images.unsplash.com/photo-1713952160156-bb59cac789a9?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxyaWNlJTIwZmllbGQlMjBhZ3JpY3VsdHVyZSUyMHRlY2hub2xvZ3klMjBkcm9uZXxlbnwxfHx8fDE3Nzk2NzAxODR8MA&ixlib=rb-4.1.0&q=80&w=1920')`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
      }}
    >
      <div className="text-center z-10">
        <div className="flex items-center justify-center gap-3 mb-8">
          <div className="relative">
            <Leaf className="w-20 h-20 text-white animate-pulse" />
            <Sprout className="w-10 h-10 text-[#FF9800] absolute -bottom-2 -right-2" />
          </div>
        </div>

        <h1 className="text-5xl font-bold text-white mb-4">
          Solenum AI
        </h1>

        <p className="text-xl text-white/90 mb-8 max-w-md mx-auto px-4">
          Monitoreo inteligente de la salud de los cultivos para una mejor toma de decisiones agrícolas.
        </p>

        <div className="flex items-center justify-center gap-2">
          <div className="w-2 h-2 bg-white rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
          <div className="w-2 h-2 bg-white rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
          <div className="w-2 h-2 bg-white rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
        </div>
      </div>
    </div>
  );
}
