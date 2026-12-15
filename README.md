# Loopi – Hábitos web y móvil

Adaptación del ejemplo del curso `simple-crud-django` (películas) a Loopi (hábitos), proyecto del ramo **APTC106** (Grupo 10).
En la semana 11 el mockup de Figma Make (carpeta `Mockup/`) se transformó en una **app híbrida Android/iOS con Capacitor** conectada a la API, y el proyecto se **desplegó en la nube (Render)**.

| Carpeta / archivo | Contenido |
|---|---|
| `loopi/` | Configuración del proyecto (settings, urls). |
| `apps/habitos/` | Modelos, vistas CRUD, formularios, templates, `api.py` (API JSON) y pruebas. |
| `Mockup/` | Las 6 pantallas de Figma Make y los prompts usados (semana 9). |
| `mobile/` | App móvil hecha a partir del mockup (HTML, CSS y JavaScript). Se usa como PWA en el navegador y Capacitor la empaqueta para Android/iOS. |
| `android/`, `ios/` | Proyectos nativos generados por Capacitor. |
| `capacitor.config.json`, `package.json` | Configuración de Capacitor (id `cl.unab.loopi`, carpeta web `mobile/`). |
| `render.yaml`, `build.sh` | Despliegue en Render: servicio web + base de datos PostgreSQL. |
| `.github/workflows/app-android.yml` | GitHub Actions: corre las pruebas, compila la APK y la adjunta a cada release. |

## Enlaces

- Web desplegada: **https://loopi-grupo10.onrender.com/** (usuario `demo`, clave `demo1234`)
- App en el navegador: **https://loopi-grupo10.onrender.com/app/**
- APK para Android: pestaña **Releases** del repositorio.
- Repositorio original del grupo: https://github.com/JSanchezunab/loopi

> En el plan gratuito de Render el servicio se "duerme" tras 15 minutos sin uso; la primera visita puede tardar cerca de un minuto.

## Despliegue local

Requiere Python 3.10 a 3.12 y Git.

1. Crear entorno virtual: `python -m venv venv`
2. Activarlo: `venv\Scripts\activate` (Windows) o `source venv/bin/activate` (Mac/Linux)
3. Instalar dependencias: `pip install -r requirements.txt`
4. Crear la base de datos: `python manage.py migrate`
5. Usuario de prueba con hábitos de ejemplo: `python manage.py crear_demo` (demo / demo1234)
6. Correr el servidor: `python manage.py runserver`
7. Web: http://127.0.0.1:8000/ · App móvil: http://127.0.0.1:8000/app/ · Admin: http://127.0.0.1:8000/admin

Sin variables de entorno el proyecto usa SQLite y `DEBUG=True`, igual que antes.

## App móvil

Las 6 pantallas del mockup están implementadas y conectadas a la API:

| Pantalla del mockup | Qué hace en la app |
|---|---|
| 01 Iniciar sesión / 02 Error de acceso | Pide el token a la API; si falla muestra el aviso rojo. |
| 03 Crear cuenta / 04 Usuario duplicado | Crea la cuenta; si el nombre existe lo marca en rojo y sugiere otro. |
| 05 Mis hábitos | Progreso de hoy, días de la semana, completar (círculo), editar (lápiz) y borrar (basurero). |
| 06 Nuevo hábito | Nombre, descripción y repetición (cada N día/semana). También se usa para editar. |

Para la app nativa (requiere Node.js 22; para compilar, Android Studio o GitHub Actions):

```bash
npm install
npx cap sync          # copia mobile/ a android/ e ios/
npx cap open android  # abre Android Studio
```

- **Android**: GitHub Actions compila la APK en cada push y la adjunta al publicar un release.
- **iOS**: el proyecto `ios/` está generado, pero compilarlo requiere un Mac con Xcode. En iPhone se usa la app web (Safari → Compartir → "Agregar a inicio").

## Despliegue en Render

1. En [render.com](https://render.com) → **New → Blueprint** → URL de este repositorio.
2. Render lee `render.yaml` y crea la base **loopi-db** (PostgreSQL) y el servicio **loopi-grupo10**.
3. Para publicar cambios: `git push` y luego **Manual Deploy → Deploy latest commit**.
   Render ejecuta `build.sh`: `pip install` → `collectstatic` → `migrate` → `crear_demo` y luego inicia `gunicorn`.

Variables: `SECRET_KEY` (la genera Render), `DEBUG=False`, `DATABASE_URL` (de la base) y `RENDER_EXTERNAL_HOSTNAME` (la pone Render).

## API (`/api/v1/`)

La app envía `Authorization: Token <clave>`. Los GET también aceptan la sesión de la web (como en la semana 9); los POST, PUT y DELETE solo el token.

| Ruta | Método | Uso |
|---|---|---|
| `token/` | POST | Iniciar sesión (`usuario`, `clave`) |
| `registrarse/` | POST | Crear cuenta (`usuario`, `correo`, `clave`); si el usuario existe sugiere otro |
| `salir/` | POST | Cerrar sesión (borra el token) |
| `resumen/` | GET | Progreso de hoy y días de la semana |
| `habitos/` | GET / POST | Hábitos activos / crear (`nombre`, `descripcion`, `cada`, `repeticion`) |
| `habitos/<id>/` | GET / PUT / DELETE | Ver / editar / borrar |
| `habitos/<id>/registrar/` | POST | Completar o desmarcar el día de hoy |

## Pruebas

```bash
python manage.py test     # 20 pruebas (web + API de la app)
```
