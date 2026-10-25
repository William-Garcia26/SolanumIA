# Instalacion local

## Requisitos

- Python 3.11.
- Node.js LTS y npm.
- Docker Compose solo si se va a revisar la configuracion declarativa.

## Configuración de desarrollo

Copie `.env.example` a `.env`. No rellene `DATABASE_URL` ni `POSTGRES_PASSWORD` si no va a activar persistencia local. Nunca reutilice secretos de produccion en desarrollo.

## Backend

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest
```

Los requisitos usan la ruta local editable `../ml/lightweight`, resuelta desde
`backend`; ejecute el comando anterior en ese directorio. Desde la raíz del
repositorio, entre primero en `backend` antes de instalar los requisitos. Para instalar el ML
completo, desde la raíz del repositorio instale primero el paquete local y luego
el paquete ML en el mismo entorno:

```powershell
cd ml
pip install -e ./lightweight
pip install ".[test]"
```

El paquete ligero expone `solanumia_image_validation` y no depende de TensorFlow.

Para iniciar manualmente, cuando corresponda:

```powershell
uvicorn app.main:app --reload
```

## Frontend

```powershell
cd frontend
npm install
npm run check
npm run test:run
npm run build
```

El frontend utiliza `VITE_API_BASE_URL`; si no se define usa `http://localhost:8000/api/v1` durante desarrollo.

## Diseño de demostración local (pendiente de implementación)

La demostración se preparará en la computadora de presentación con el frontend,
FastAPI y un artefacto de inferencia evaluado disponibles localmente. No debe
requerir PostgreSQL, Docker, GPU, Internet ni otros servicios externos para
procesar una fotografía después de preparar el entorno.

La configuración de demostración se mantendrá separada de `development` y de
un futuro `deployment`. Si falta el artefacto local o no puede inicializarse,
la demostración debe fallar explícitamente; no se aceptan resultados
pregrabados ni sustitutos de IA. Los comandos, variables y verificación de ese
perfil se documentarán cuando se implemente, junto con pruebas de operación sin
conexión, CPU y navegadores.

## Datos y modelos

No descargue datasets ni pesos como parte de esta base. Consulte `data/README.md` antes de incorporar una fuente y registre manifiesto, licencia, checksum y particion antes de entrenar.
