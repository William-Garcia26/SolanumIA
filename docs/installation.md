# Instalacion local

## Requisitos

- Python 3.11.
- Node.js LTS y npm.
- Docker Compose solo si se va a revisar la configuracion declarativa.

## Configuracion

Copie `.env.example` a `.env`. No rellene `DATABASE_URL` ni `POSTGRES_PASSWORD` si no va a activar persistencia local. Nunca reutilice secretos de produccion en desarrollo.

## Backend

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest
```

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

## Datos y modelos

No descargue datasets ni pesos como parte de esta base. Consulte `data/README.md` antes de incorporar una fuente y registre manifiesto, licencia, checksum y particion antes de entrenar.
