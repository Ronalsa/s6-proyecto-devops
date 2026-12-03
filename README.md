# Catálogo de documentos de consulta · DevOps

[![CI Pipeline](https://github.com/Ronalsa/s6-proyecto-devops/actions/workflows/ci-pipeline.yml/badge.svg)](https://github.com/Ronalsa/s6-proyecto-devops/actions/workflows/ci-pipeline.yml)

Solución web local para una unidad administrativa que mantiene documentos de consulta en carpetas compartidas y correos, con versiones distintas y sin una forma uniforme de comprobar que el servicio funciona después de cada cambio.

El proyecto publica un **catálogo simulado de documentos** con su categoría y el **estado del servicio**. Se ejecuta de forma reproducible con Docker Compose, se versiona en GitHub y cuenta con un pipeline de GitHub Actions que automatiza la validación, las pruebas, el build y un despliegue simulado.

> Proyecto académico (DevOps, IACC). Todos los datos son ficticios: no incluye información real ni datos personales.

## Arquitectura

```mermaid
flowchart LR
    U[Navegador] -->|http://localhost:8080| F["frontend<br/>Nginx · puerto 80"]
    F -->|"/api/ → http://api:5000"| A["api<br/>Python Flask · puerto 5000"]
    subgraph red_catalogo [Red de Docker Compose: red_catalogo]
        F
        A
    end
```

| Servicio | Tecnología | Responsabilidad | Puerto |
|---|---|---|---|
| `frontend` | Nginx (alpine) | Presenta el catálogo, las categorías y el estado del servicio. Reenvía `/api/` al servicio `api` | `8080:80` (único puerto publicado) |
| `api` | Python Flask + Gunicorn | Entrega los datos simulados en `/api/documentos` y el estado en `/health` | `5000` interno, **no expuesto** al equipo anfitrión |

**Flujo de comunicación:** navegador → `frontend` (Nginx) → `api` (Flask). Nginx usa el **nombre del servicio** `api` dentro de la red de Docker Compose; no se usa `localhost` para comunicar contenedores.

| Ruta en el navegador | Destino interno | Descripción |
|---|---|---|
| `/` | Nginx | Interfaz del catálogo |
| `/api/health` | `http://api:5000/health` | Estado del servicio |
| `/api/documentos` | `http://api:5000/api/documentos` | Catálogo completo |
| `/api/documentos?categoria=Normativa` | `http://api:5000/api/documentos?categoria=Normativa` | Documentos de una categoría |

## Estructura del repositorio

## Requisitos

- Docker Desktop con Docker Compose (iniciado y con el motor en ejecución).
- Git.
- Navegador web.
- Python 3 (solo para generar la clave secreta y ejecutar las pruebas en el equipo local).

Comprobación rápida:

```powershell
docker --version
docker compose version
git --version
```

## Instalación

```powershell
git clone https://github.com/Ronalsa/s6-proyecto-devops.git
cd s6-proyecto-devops
```

## Configuración

**1. Crear el archivo `.env` a partir de `.env.example`**

```powershell
Copy-Item .env.example .env
```

**2. Reemplazar el valor ficticio de `SECRET_KEY` por uno aleatorio**

```powershell
$clave = python -c "import secrets; print(secrets.token_hex(32))"
(Get-Content .env) -replace '^SECRET_KEY=.*', "SECRET_KEY=$clave" | Set-Content .env -Encoding ascii
Remove-Variable clave
```

En Linux o macOS: `cp .env.example .env` y luego reemplazar el valor con el resultado de `python3 -c "import secrets; print(secrets.token_hex(32))"`.

| Variable | Uso | Valor |
|---|---|---|
| `APP_ENV` | Entorno informado por la API | `local` |
| `SECRET_KEY` | Clave secreta de Flask (valor sensible) | Obligatoria: sin ella Compose no inicia |
| `FRONTEND_PORT` | Puerto del equipo anfitrión para el frontend | `8080` |

> El archivo `.env` nunca se sube al repositorio: está excluido en `.gitignore`.

## Ejecución

```powershell
docker compose config --quiet      # Valida la configuración (sin salida = válida)
docker compose up -d --build       # Construye las imágenes e inicia los servicios
docker compose ps                  # Ambos servicios deben quedar "healthy"
```

Luego abrir **http://localhost:8080** en el navegador.

> Para generar evidencias use `docker compose config --quiet`. Sin `--quiet`, el comando muestra la configuración completa con las variables reemplazadas, incluida `SECRET_KEY`.

## Pruebas

**Pruebas unitarias de la API** en el equipo local:

```powershell
python -m pip install -r api/requirements-dev.txt
python -m pytest api/tests -v
```

Las seis pruebas comprueban `/health`, el catálogo de `/api/documentos`, el filtro por categoría, una categoría sin resultados, la respuesta 404 y que la API no inicie sin `SECRET_KEY`.

**Pruebas automáticas en GitHub Actions.** El archivo `.github/workflows/ci-pipeline.yml` se ejecuta con cada `push` y `pull_request` hacia `main`:

| Job | Qué hace |
|---|---|
| `validar` | Crea `.env` desde `.env.example` y GitHub Secrets, y valida `compose.yaml` con `docker compose config --quiet` |
| `test` | Ejecuta las pruebas unitarias de la API con pytest |
| `build` | Construye las imágenes, levanta los servicios esperando sus healthchecks, prueba `/health` y `/api/documentos`, comprueba que la API no esté expuesta, muestra los logs y detiene el entorno |
| `deploy` | Despliegue simulado: muestra el procedimiento que se usaría en un servidor. Solo corre en `push` a `main` y no publica en servidores externos |

**Configuración necesaria:** crear el secreto del repositorio `SECRET_KEY` en **Settings → Secrets and variables → Actions → New repository secret**, con un valor aleatorio distinto del local. Sin ese secreto, el job `validar` falla de forma controlada.

## Verificación

Con el entorno en ejecución:

```powershell
# Estado del servicio a través del frontend
curl.exe -s http://localhost:8080/api/health

# Catálogo completo y consulta por categoría
curl.exe -s http://localhost:8080/api/documentos
curl.exe -s "http://localhost:8080/api/documentos?categoria=Normativa"

# Comunicación interna por nombre de servicio (frontend -> api)
docker compose exec frontend wget -qO- http://api:5000/health

# La API no está expuesta al equipo anfitrión (la conexión debe fallar)
curl.exe -sS --max-time 3 http://localhost:5000/health

# Solicitudes registradas por Nginx y por Gunicorn
docker compose logs | Select-String "/api/documentos" | Select-Object -Last 6
```

| Verificación | Resultado esperado |
|---|---|
| `/api/health` | `{"estado":"ok","servicio":"api","entorno":"local","documentos":10,...}` |
| Comunicación por nombre | El mismo JSON, obtenido desde el contenedor `frontend` |
| Puerto 5000 | `curl: (7) Failed to connect to localhost port 5000 ...` |
| Interfaz web | Estado *Operativo* y 10 documentos; con el filtro *Normativa*, 2 documentos |
| Registros | Cada solicitud aparece en `frontend-1` y en `api-1`; la API la recibe desde la IP del frontend |

## Seguridad

- **Credenciales fuera del repositorio:** `SECRET_KEY` se define en `.env`, que está excluido en `.gitignore`. El repositorio solo incluye `.env.example` con valores ficticios.
- **Falla segura:** si falta `SECRET_KEY`, Compose se detiene con un mensaje y la API no inicia.
- **Secretos en el pipeline:** GitHub Actions obtiene `SECRET_KEY` desde GitHub Secrets, que la oculta en los logs.
- **Exposición mínima:** solo se publica el puerto del frontend. La API es accesible únicamente dentro de la red de Compose.
- **Mínimo privilegio:** la API se ejecuta con un usuario sin privilegios, sin capacidades del kernel (`cap_drop: ALL`) y con `no-new-privileges`. El workflow solo tiene permiso de lectura (`contents: read`).
- **Imágenes oficiales** de Python y Nginx, y `.dockerignore` para no copiar pruebas ni cachés a la imagen de la API.
- **Límites de recursos y rotación de logs** para evitar que un contenedor consuma todo el equipo.
- **Cabeceras de seguridad** en Nginx y versión del servidor oculta.
- **Datos ficticios** y commits firmados con el correo *noreply* de GitHub, sin datos personales.

## Detener el entorno

```powershell
docker compose down
```

Detiene y elimina los contenedores y la red del proyecto. Las imágenes se conservan, por lo que `docker compose up -d` vuelve a levantar el mismo entorno sin reconstruirlo.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `required variable SECRET_KEY is missing a value` | No existe `.env` o `SECRET_KEY` está vacía | Crear `.env` como se indica en Configuración |
| `failed to connect to the docker API` | Docker Desktop está cerrado | Abrir Docker Desktop y esperar *Engine running* |
| `port is already allocated` en 8080 | Otro servicio usa el puerto | Cambiar `FRONTEND_PORT` en `.env` (por ejemplo, 8081) |
| La interfaz muestra "Sin respuesta" | La API no está saludable | Revisar `docker compose ps` y `docker compose logs api` |

## Mejoras propuestas

- Escaneo de vulnerabilidades de las imágenes en el pipeline (Trivy), deteniéndolo ante hallazgos críticos.
- Versión fija para la imagen de Nginx y referencias por commit para las acciones de GitHub.
- Dependabot para actualizar dependencias de pip, Docker y GitHub Actions.
- Protección de la rama `main`: cambios solo por pull request con el pipeline aprobado.
- Publicación de imágenes versionadas en GitHub Container Registry y despliegue Blue-Green.
- Sistema de archivos de solo lectura para la API.

## Autor

Ronalsa · Proyecto académico de la asignatura DevOps (IACC, 2026).
