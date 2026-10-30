# Demostracion academica reproducible en Windows

Esta guia prepara una copia local de SolanumIA para una demostracion academica
controlada. No publica datos ni artefactos, no inicia entrenamiento y no
autoriza la redistribucion de fotografias, datasets, pesos o resultados.

El alcance operativo es el prototipo experimental local: frontend React/Vite,
API FastAPI y el adaptador real del artefacto septimo. La respuesta del sistema
sigue siendo experimental y no constituye un diagnostico agronomico.

## Antes de transferir

La copia de referencia es la rama `integration/presentacion-solanumia` en el
commit base de la versión funcional `363f947` (`363f9471011d7aa9b78fdb7bd6cd79d93e1535e9`).
El commit que incorpore esta documentación será posterior y no sustituye esa
base funcional de la entrega. La persona que entrega debe resolver primero los permisos
documentados en `docs/dataset-usage-rights-review.md`:

- PlantVillage obtenido desde Kaggle tiene licencia registrada como `Unknown`
  para esa distribucion local.
- Tomato-Village no tiene una licencia de datos explicita acreditada en la
  evidencia del proyecto.
- `demo_exposicion/` contiene fotografias derivadas de esas fuentes y tambien
  requiere autorizacion antes de transferirse.
- La documentacion de ML clasifica el modelo como `EXPERIMENTAL_NO_VALIDADO`.
  Autorizar fotografias no autoriza automaticamente distribuir pesos o sus
  resultados; confirme por escrito ambos alcances.

No incluya ni publique `visualizador-neuronal/`; permanece privado e ignorado.
Tampoco transfiera `.env`, claves, manifiestos no autorizados ni informes que
el archivo `.gitignore` marca como locales/sensibles.

## Requisitos de la computadora nueva

Instale para el usuario que hara la demostracion:

- Windows 10 u 11 de 64 bits.
- Git para Windows y Git LFS. Tras instalar LFS, ejecute `git lfs install` una
  vez para ese usuario.
- Python **3.11** de 64 bits, disponible mediante `py -3.11`.
- Node.js LTS con npm, disponible mediante `node --version` y `npm --version`.

No se necesita Docker, PostgreSQL, GPU ni un servidor externo para el flujo de
demostracion. Se requiere conexion solo para clonar/obtener LFS e instalar las
dependencias; despues de preparar el entorno la inferencia puede ejecutarse
localmente.

Compruebe las herramientas antes de crear entornos:

```powershell
git --version
git lfs version
git lfs install
py -3.11 --version
node --version
npm --version
```

## Obtener la revision exacta

Desde el directorio donde se alojara el repositorio, clone el remoto autorizado
de SolanumIA y sitúese en la revision indicada. Sustituya el marcador por la URL
del remoto autorizado; no use una URL publica si los permisos siguen pendientes.

```powershell
git clone <URL-REMOTA-AUTORIZADA> SolanumIA
Set-Location .\SolanumIA
git switch integration/presentacion-solanumia
git rev-parse HEAD
git status --short --branch
git lfs pull
git lfs ls-files -l
```

`git rev-parse HEAD` debe producir `363f9471011d7aa9b78fdb7bd6cd79d93e1535e9`,
el commit base aprobado de la versión funcional. El commit de esta documentación
es posterior y debe registrarse por separado; no cambia la base funcional de la
entrega. `git status --short --branch` debe estar limpio en la computadora nueva.

Los pesos ya rastreados por LFS se descargan con `git lfs pull`. Compruebe que
el modelo no sea un archivo pointer de texto:

```powershell
Get-Item .\model_artifacts\academico_septimo_20261027T074642577284Z\model.keras |
  Select-Object FullName, Length
```

El archivo final esperado mide aproximadamente 16 MiB, no unos pocos bytes.

## Instalar el backend de inferencia

Abra una terminal PowerShell en la raiz del repositorio. El backend usa un
entorno aislado y el requisito editable local `../ml/lightweight`; por eso el
comando de instalacion se ejecuta desde `backend`.

```powershell
Set-Location .\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-inference.txt
```

No instale `requirements-dev.txt` para la demostracion salvo que vaya a ejecutar
las pruebas: añade `pytest`, `httpx` y `ruff`, que no son necesarios para la
inferencia. `requirements-inference.txt` fija exactamente:

```text
tensorflow==2.21.0
keras==3.15.1
```

Las demas dependencias del backend se declaran con rangos compatibles en
`requirements.txt`; no existe un lockfile de Python. Para una reproducibilidad
mas fuerte, guarde posteriormente el resultado de `python -m pip freeze` de la
computadora aprobada junto con el commit, sin sustituir los requisitos actuales
sin revision.

## Configurar el modelo sin rutas absolutas ni archivos de secretos

No cree ni copie un `.env` para esta demostracion. Desde la raíz del repositorio,
en la misma terminal donde se iniciará FastAPI, resuelva la ruta relativa y
exponga la variable solo al proceso actual:

```powershell
$env:EXPERIMENTAL_MODEL_PATH = (
  Resolve-Path .\model_artifacts\academico_septimo_20261027T074642577284Z\model.keras
).Path
$env:EXPERIMENTAL_MODEL_SHA256 = '6563b538f0e6515b7cbd1b1c134b26be942a275cbae28159e2d55a96b65301d0'
```

La ruta final será absoluta solo dentro de la sesión de PowerShell, pero se
deriva de una ruta relativa al repositorio; no se requiere ninguna ruta absoluta
de otra computadora ni una almacenada en `metadata.json`.

Compruebe la integridad **antes** de iniciar la API:

```powershell
$expected = '6563b538f0e6515b7cbd1b1c134b26be942a275cbae28159e2d55a96b65301d0'
$actual = (Get-FileHash $env:EXPERIMENTAL_MODEL_PATH -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected) { throw "SHA-256 inesperado: $actual" }
$actual
```

El adaptador valida tambien ese hash al cargar el modelo, exige entrada
`224 x 224 x 3` y salida de 18 probabilidades, y usa el preprocesamiento real
del artefacto.

## Iniciar API y frontend

Use dos terminales independientes.

### Terminal 1: FastAPI

En la raiz del repositorio, active el entorno creado y configure de nuevo las
variables de esta sesion. El directorio de trabajo debe ser `backend` para que
el modulo `app.main` se resuelva correctamente.

```powershell
.\backend\.venv\Scripts\Activate.ps1
$env:EXPERIMENTAL_MODEL_PATH = (
  Resolve-Path .\model_artifacts\academico_septimo_20261027T074642577284Z\model.keras
).Path
$env:EXPERIMENTAL_MODEL_SHA256 = '6563b538f0e6515b7cbd1b1c134b26be942a275cbae28159e2d55a96b65301d0'
Set-Location .\backend
uvicorn app.main:app --reload
```

La API queda en `http://localhost:8000`; el endpoint real de analisis es
`http://localhost:8000/api/v1/diagnoses`. No active Docker ni PostgreSQL.

### Terminal 2: React/Vite

Abra otra PowerShell desde la raiz. `npm ci` elimina/recrea `node_modules`
segun `frontend/package-lock.json`, por lo que es el comando requerido para
usar el conjunto registrado de dependencias.

```powershell
Set-Location .\frontend
npm ci
npm run dev
```

Vite mostrara la URL local, normalmente `http://localhost:5173`. El frontend
usa por defecto `http://localhost:8000/api/v1`; no hace falta crear
`frontend/.env.local` para esta disposicion local.

## Diagnostico real con una fotografia autorizada

Cuando `demo_exposicion/` haya sido transferida por un canal autorizado,
seleccione una fotografia JPEG o PNG de hasta 8 MiB en la interfaz web y
enviela desde la pantalla de analisis. El navegador llama a la API real, que
valida el archivo, realiza la inferencia Keras local y devuelve las 18
probabilidades. La API tambien admite WebP y permite archivos de hasta 10 MiB,
pero esos limites no estan disponibles desde el selector actual del frontend.

Para comprobar el mismo flujo HTTP sin simulaciones ni interfaz, use otra
PowerShell mientras FastAPI esta en ejecucion. Este ejemplo localiza una de las
fotografias de demostracion de forma relativa y declara su MIME correctamente:

```powershell
$photo = Get-ChildItem .\demo_exposicion -Recurse -File -Filter '*.JPG' |
  Select-Object -First 1 -ExpandProperty FullName
curl.exe --fail-with-body -X POST http://localhost:8000/api/v1/diagnoses `
  -F "image=@$photo;type=image/jpeg"
```

No interprete una respuesta como diagnostico de campo. La API marcara siempre
el resultado como `EXPERIMENTAL_NO_VALIDADO` y añadira advertencia de baja
confianza cuando la mayor probabilidad sea menor que `0.70`.

Compare los resultados solo con los CSV de referencia de la entrega:

- `demo_exposicion/resultados_prueba.csv`: 18 fotografias de prueba locales.
- `demo_exposicion/resultados_ilustrativos.csv`: 10 fotografias de
  entrenamiento/desarrollo; no son una evaluacion independiente.

No oculte los desaciertos ni convierta las coincidencias de demostracion en una
afirmacion de validacion cientifica.

## Verificacion de igualdad entre computadoras

Complete esta lista en ambas computadoras y archive los resultados de forma
interna, sin subir fotografias ni secretos:

- [ ] Mismo commit aprobado (`git rev-parse HEAD`).
- [ ] `git status --short --branch` limpio en la computadora receptora.
- [ ] Git LFS instalado y el artefacto descargado, no un pointer.
- [ ] SHA-256 del `model.keras` igual a
  `6563b538f0e6515b7cbd1b1c134b26be942a275cbae28159e2d55a96b65301d0`.
- [ ] `tensorflow==2.21.0` y `keras==3.15.1` en el entorno que inicia FastAPI:

  ```powershell
  python -c "import tensorflow as tf, keras; print(tf.__version__); print(keras.__version__)"
  ```

- [ ] `EXPERIMENTAL_MODEL_PATH` apunta al modelo septimo dentro del clon local.
- [ ] FastAPI responde en `/api/v1/diagnoses` y la respuesta indica
  `model_id=academico_septimo_20261027T074642577284Z` y
  `model_version=septimo-ajuste-fino-4500-controlado`.
- [ ] Las fotografias de demo autorizadas coinciden con sus SHA-256 en
  `manifiesto_demo_exposicion.csv`.
- [ ] Las respuestas se comparan con los CSV de referencia sin ocultar errores
  ni resultados de baja confianza.
- [ ] El frontend se instalo con `npm ci` y se conecta a la API local correcta.

## Transferencia autorizada de modelos, fotos y datasets

Esta guia no cambia Git LFS, `.gitignore` ni `.gitattributes`. Hasta tener
autorizacion documentada, mantenga los artefactos de datos fuera de GitHub y
transfieralos solo por un canal privado autorizado, con inventario y hashes.

Cuando exista autorizacion escrita que cubra expresamente copia, transferencia
entre computadoras, demostracion y, si corresponde, publicacion/redistribucion:

1. Registre la fuente, version, titular, licencia, alcance, fecha y condiciones
   de atribucion en el expediente de autorizacion.
2. Entregue el modelo final septimo, `metadata.json` y `evaluation.json` con el
   SHA-256 indicado; no incluya checkpoints u otros experimentos si no son
   necesarios para la demo.
3. Entregue `demo_exposicion/` con su manifiesto y CSV de resultados solo si la
   autorizacion cubre las 28 fotografias y sus derivados.
4. Si se requieren datasets, conserve las rutas ignoradas actuales:
   `data/raw/plantvillage/` y `data/raw/tomato_village/`. Verifique conteos,
   hashes, version y permiso de redistribucion antes de copiarlos.
5. Mantenga `visualizador-neuronal/`, `fotografias-locales/`, `.env`, claves y
   los reportes/manifiestos excluidos fuera de la transferencia.
6. Tras recibir los archivos, ejecute la lista de igualdad anterior antes de
   iniciar la demostracion.

La autorizacion para uso local no debe interpretarse como permiso para subir
datasets, fotografias o pesos a GitHub/LFS. La publicacion requiere una decision
separada sobre derechos, atribucion, cuota LFS y revision del contenido.

## Limitaciones conocidas

- Los requisitos Python base tienen rangos de versiones; no hay lockfile de
  Python. La version de TensorFlow y Keras si esta fijada.
- Los datasets y fotografias permanecen bloqueados por permisos de
  redistribucion pendientes.
- El modelo es experimental, no validado para uso agronomico ni de campo.
- El frontend restringe actualmente su selector a JPEG/PNG y 8 MiB, aunque la
  API tambien admite WebP y hasta 10 MiB. Para la demo, use JPEG o PNG de menos
  de 8 MiB para que ambos componentes acepten el archivo.
