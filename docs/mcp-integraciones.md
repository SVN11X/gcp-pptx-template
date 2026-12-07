# Integraciones MCP recomendadas (`docs/mcp-integraciones.md`)

El **Model Context Protocol (MCP)** permite conectar asistentes de IA (**Claude Desktop / Claude Code**, **VS Code / GitHub Copilot**, **Gemini CLI**, **Cursor**, **Antigravity**) con las reglas de este repositorio, la documentación oficial de Google Cloud y herramientas de edición `.pptx`.

---

## 1. Mapa de servidores MCP recomendados

| Servidor MCP | Tipo | Fuente / Endpoint | Cuándo usarlo |
| :--- | :--- | :--- | :--- |
| **`gcp-pptx-brand-kit`** *(incluido)* | Local (Python stdio, sin dependencias) | [`mcp/server.py`](../mcp/server.py) | Consultar al instante iconos GCP 2026, los 3 complementarios de SVG Repo (`community_icons`), los 216 heredados con su descripción y uso (`legacy_archive`), Material Symbols, los 12 tokens de color, *Note steering*, prompt de 4 fases, imágenes (`list_repository_images`, `search_open_images`) y fuentes oficiales GCP (`get_official_gcp_resources`). |
| **Google Developer Knowledge MCP** | Remoto oficial (HTTP + API Key) | `https://developerknowledge.googleapis.com/mcp` | Verificar precios, arquitectura y documentación oficial actualizada de Google Cloud sin alucinar APIs ni nombres. |
| **Google Cloud MCP (Cloud Run, GKE, SecOps)** | Remoto oficial Google Cloud | Documentación oficial de Google Cloud MCP | Inspeccionar recursos reales si presentas una arquitectura existente (requiere IAM `roles/mcp.toolUser`). |
| **`Office-PowerPoint-MCP-Server`** | Local abierto (`python-pptx`) | [`GongRzhe/Office-PowerPoint-MCP-Server`](https://github.com/GongRzhe/Office-PowerPoint-MCP-Server) | Editar o generar archivos `.pptx` por lotes sin necesidad de tener Microsoft PowerPoint abierto. |
| **PowerPoint Desktop COM MCP** *(Windows)* | Local Windows COM | [`trsdn/mcp-server-ppt`](https://github.com/trsdn/mcp-server-ppt) | Controlar PowerPoint abierto en Windows para renderizar diapositivas, ajustar animaciones o inspeccionar el resultado visual. |
| **Filesystem / GitHub MCP** | Local / Remoto | `@modelcontextprotocol/server-filesystem` | Leer `templates/`, `brand-kit/` y `CREDITS.md` en clientes que no abren carpetas locales directamente. |

---

## 2. Configuración paso a paso por cliente de IA

Usa [`mcp/mcp-config.example.json`](../mcp/mcp-config.example.json) como base ajustando la ruta local donde clonaste o descomprimiste `gcp-mcp-server-v1.0.0.zip`:

### A. Claude Desktop (`claude_desktop_config.json`) y Claude Code (`.mcp.json`)
```json
{
  "mcpServers": {
    "gcp-pptx-brand-kit": {
      "command": "python",
      "args": ["C:/my_drive/Portafolio/gcp-pptx-template/mcp/server.py"]
    }
  }
}
```
- En **Claude Code**, también puedes añadirlo vía CLI en la raíz del proyecto con `claude mcp add gcp-pptx-brand-kit -- python mcp/server.py`.

### B. VS Code / GitHub Copilot (`.vscode/mcp.json`)
Copia el bloque `servers` equivalente apuntando a `mcp/server.py` (y opcionalmente `powerpoint-python` si quieres que Copilot edite `.pptx` desde el chat de agente).

### C. Gemini CLI / Antigravity / Cursor
- Registra el mismo comando stdio (`python <ruta>/mcp/server.py`) en el archivo de configuración MCP de tu entorno (`~/.gemini/settings.json` o `.cursor/mcp.json`).
- Para consultar documentación oficial de Google Cloud en tiempo real, añade `google-developer-knowledge` pasando tu API Key mediante variable de entorno (`${GOOGLE_DEVELOPER_KNOWLEDGE_API_KEY}`), nunca escrita en texto plano dentro del repositorio.

---

## 3. Reglas de seguridad

- **Nunca** guardes API keys ni tokens de Google Cloud o GitHub dentro de `.mcp.json` ni los subas a Git.
- Si conectas servidores remotos de Google Cloud MCP en entornos productivos, asigna el rol mínimo necesario (`roles/mcp.toolUser` + permisos de solo lectura sobre el proyecto).
- Puedes descargar el servidor MCP empaquetado de forma aislada desde la sección **Releases** (`gcp-mcp-server-v1.0.0.zip`).
