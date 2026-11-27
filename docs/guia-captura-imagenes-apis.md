# Guía paso a paso para capturar fotografías reales 16:9 desde APIs abiertas

Esta guía detalla cómo configurar tus claves gratuitas (o usar las 3 fuentes sin clave) para capturar fotografías horizontales limpias en `assets/photos/collected/` con [`scripts/fetch_gcp_images.py`](../scripts/fetch_gcp_images.py).

---

## 1. Fuentes soportadas en el repositorio (6 proveedores)

| Proveedor | Clave API | Filtro por color (`--color`) | Licencia / Condiciones | Qué encuentras mejor |
| :--- | :---: | :---: | :--- | :--- |
| **`wikimedia`** *(Wikimedia Commons)* | **No requiere** | No | `CC0`, `Public domain`, `CC BY`, `CC BY-SA` | Google Data Centers reales, eventos Google Cloud Next e infraestructura |
| **`openverse`** *(Openverse / Creative Commons)* | **No requiere** | No | `CC0`, `PDM`, `CC BY`, `CC BY-SA` comerciales | Fotografía editorial y arquitectura bajo licencias abiertas |
| **`nasa`** *(NASA Image Library)* | **No requiere** | No | **Public Domain** | Supercomputadores, centros de datos, satélites y observación terrestre |
| **`pexels`** *(Pexels API)* | **Gratis** (`PEXELS_API_KEY`) | **Sí** (nombre o HEX `#4285F4`, `#FFFFFF`) | Pexels License (comercial gratis, atribución opcional) | Oficinas luminosas, equipos de ingeniería y fondos corporativos por color |
| **`unsplash`** *(Unsplash API)* | **Gratis** (`UNSPLASH_ACCESS_KEY`) | **Sí** (`white`, `blue`, `black`, `green`, etc.) | Unsplash License (comercial gratis, atribución recomendada) | Fotografía editorial limpia de arquitectura, escritorios minimalistas y texturas |
| **`pixabay`** *(Pixabay API)* | **Gratis** (`PIXABAY_API_KEY`) | **Sí** (`white`, `blue`, `gray`, `black`, `green`, etc.) | Pixabay Content License (comercial gratis) | Fondos abstractos claros, hardware limpio y tecnología corporativa |

---

## 2. Cómo obtener tus claves gratuitas (5 minutos)

### A. Pexels (`PEXELS_API_KEY`) — *temporalmente pausado para nuevas claves*
> **Aviso actual (`pexels.com/api/key/`):** Pexels muestra el aviso *"New API key issuance is currently paused and cannot be requested"*. Si ya tenías una clave antigua funciona normalmente con `--color "#FFFFFF"` o `--color "#4285F4"`; si no tienes clave aún, utiliza **Unsplash** y **Pixabay** descritos abajo (ambos activos y gratuitos).

1. Ingresa en [pexels.com/api](https://www.pexels.com/api/) e inicia sesión.
2. Cuando Pexels reactive la emisión de claves, haz clic en **Get Started / Your API Key** y copia la clave generada.

### B. Unsplash (`UNSPLASH_ACCESS_KEY`) — ideal por fotografía editorial
1. Ingresa en [unsplash.com/developers](https://unsplash.com/developers) con tu cuenta de Unsplash.
2. Entra en **Your Apps -> New Application**, acepta los términos de la API y nombra tu app (ejemplo: `gcp-pptx-template-local`).
3. En la sección **Keys** de la app recién creada, copia únicamente el campo **Access Key** (no necesitas el *Secret Key* para búsquedas de solo lectura).
   - *Límite en modo Demo:* 50 solicitudes por hora (suficiente para construir presentaciones).

### C. Pixabay (`PIXABAY_API_KEY`) — ideal como respaldo amplio sin marca de agua
1. Crea una cuenta gratuita en [pixabay.com](https://pixabay.com) y abre [pixabay.com/api/docs](https://pixabay.com/api/docs/).
2. Una vez autenticado, la página de documentación muestra directamente tu parámetro **`key`** en la parte superior bajo *Parameters -> key*.

---

## 3. Cómo configurar tus claves sin subirlas a Git

### Opción 1 (Recomendada): Archivo local `.env`
1. En la raíz del repositorio, copia [`.env.example`](../.env.example) a un archivo nuevo llamado `.env`.
2. Pega tus claves (el script `scripts/fetch_gcp_images.py` lee `.env` automáticamente):
   ```dotenv
   PEXELS_API_KEY=tu_clave_pexels_aqui
   UNSPLASH_ACCESS_KEY=tu_access_key_unsplash_aqui
   PIXABAY_API_KEY=tu_clave_pixabay_aqui
   ```
3. **Seguridad:** `.gitignore` ya bloquea `.env`, por lo que `git add -A` nunca subirá tus claves a GitHub.

### Opción 2: Variables temporales en PowerShell
```powershell
$env:PEXELS_API_KEY="tu_clave_pexels"
$env:UNSPLASH_ACCESS_KEY="tu_access_key_unsplash"
$env:PIXABAY_API_KEY="tu_clave_pixabay"
```

---

## 4. Comandos listos para capturar fotos 16:9 limpias

Usa siempre `--aspect-16-9` para recortar al centro en proporción panorámica exacta de PowerPoint y `--search-only` si primero quieres ver los enlaces y dimensiones sin descargar nada:

```powershell
# 1. Pexels filtrado por blanco puro (#FFFFFF) para portadas claras con texto oscuro
python scripts/fetch_gcp_images.py --provider pexels --query "minimalist white office architecture" --color "#FFFFFF" --aspect-16-9 --limit 5

# 2. Pexels filtrado por azul Google Cloud (#4285F4)
python scripts/fetch_gcp_images.py --provider pexels --query "modern server room clean blue" --color "#4285F4" --aspect-16-9 --limit 4

# 3. Unsplash por equipo técnico en oficina luminosa
python scripts/fetch_gcp_images.py --provider unsplash --query "software engineers collaborating bright office" --color white --aspect-16-9 --limit 4

# 4. Pixabay por infraestructura o fondos abstractos
python scripts/fetch_gcp_images.py --provider pixabay --query "cloud computing blue abstract" --color blue --aspect-16-9 --limit 4

# 5. Fuentes sin clave API (NASA y Wikimedia Commons)
python scripts/fetch_gcp_images.py --provider nasa --query "supercomputer data center" --aspect-16-9 --limit 3
python scripts/fetch_gcp_images.py --provider wikimedia --query "Google Data Center" --aspect-16-9 --limit 4
```

Cada imagen descargada se guarda en `assets/photos/collected/` y registra automáticamente su autor, licencia, dimensiones y URL origen en [`assets/photos/manifest.json`](../assets/photos/manifest.json) y [`docs/catalogo-imagenes.md`](catalogo-imagenes.md).
