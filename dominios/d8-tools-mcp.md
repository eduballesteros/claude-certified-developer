# Dominio 8 · Tools and MCP (10 %)

> Unas 6 preguntas puntuables. Subáreas oficiales: *Tool Design and Response Shaping* · *MCP Server Development and Integration* ·
> *Capability Mechanism Selection*.

## 1. Qué evalúa

Diseñar una tool para una necesidad de integración (esquema, descripción que provoque la invocación correcta, respuesta mínima y
accionable, manejo de errores, dónde se ejecuta, patrón de aprobación) y montar un conjunto de tools que rinda bien; construir,
desplegar e integrar un servidor MCP (resources, tools, prompts, transporte stdio o HTTP, autenticación); y elegir entre tools
integradas, tools propias, Skills y MCP según dónde debe vivir la capacidad, quién la mantiene y cómo la descubre e invoca Claude.

## 2. Conceptos clave

**Definir una tool** ([Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools), [Writing tools for agents](https://www.anthropic.com/research/writing-tools-for-agents))
- Campos: `name` (`^[a-zA-Z0-9_-]{1,64}$`), `description`, `input_schema` (JSON Schema), opcionales `strict`, `input_examples`, `cache_control`, `defer_loading`, `eager_input_streaming`.
- **La descripción es el prompt de la tool**: qué hace, cuándo usarla y cuándo no, significado y formato de cada parámetro (con ejemplo), qué devuelve, qué hacer si falta un dato ("pide el ID al usuario"). Es más eficaz que una instrucción genérica en el system prompt (muestra oficial 3).
- Nombres claros y no solapados; agrupa por espacios de nombres si hay muchas (`crm_buscar_cliente`, `crm_crear_nota`).
- `strict: true` + `additionalProperties: false` → argumentos que siempre validan.
- `tool_choice`: `auto` (por defecto), `none`, `any`, `{type: tool, name}`. **En Opus 5.5, Sonnet 5.5 y Fable 5.2/5.1, `any` y `tool` devuelven 400**: usa `auto` + instrucción + `strict`, o salida estructurada. `disable_parallel_tool_use: true` limita a una llamada por turno.
- Coste: las definiciones de tools son tokens de entrada + un system prompt de tool use (286 tokens en Opus 5.5) ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). Muchas tools → *tool search* (`defer_loading`) para cargar solo las relevantes.

**Respuesta de la tool (response shaping)** ([Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls))
- Devuelve lo **mínimo y accionable**: campos relevantes, IDs legibles, paginación/truncado con indicación ("mostrando 20 de 3 120; usa `page`"), no volcados de 50 KB.
- Errores: `tool_result` con `is_error: true` y un mensaje que permita recuperarse ("order_id debe tener el formato ORD-123456; recibí 'Juan Pérez'"). No omitas el `tool_result` de una llamada fallida.
- Formato: los `tool_result` van **primero** en el mensaje `user` y todos juntos; nada de texto después.
- Contenido no confiable (emails, webpages) → dentro de `tool_result`, idealmente JSON-encoded y etiquetado con su origen.

**Dónde se ejecuta**
- *Client tools* (tú ejecutas): tus funciones, y las de esquema Anthropic (`bash`, `text_editor`, `memory`, `computer`).
- *Server tools* (ejecuta Anthropic): `web_search`, `web_fetch`, `code_execution`, `tool_search`, MCP connector, advisor. Resultados en la misma respuesta; `pause_turn` si se alcanza el límite de iteraciones.
- **Patrón de aprobación**: para acciones irreversibles (pagos, borrados, envíos) la tool no ejecuta directamente: devuelve una propuesta, tu app pide confirmación humana (o un hook/política decide) y solo entonces se ejecuta. En Claude Code: reglas `ask`/`deny` y hooks `PreToolUse`.

**MCP (Model Context Protocol)** ([especificación 2026-07-28](https://modelcontextprotocol.io/specification/latest))
- Arquitectura: **host** (la app LLM) → **cliente** MCP (conector dentro del host) → **servidor** MCP. Mensajes JSON-RPC 2.0.
- Primitivas del servidor:
  - **Tools**: funciones que el **modelo** decide invocar.
  - **Resources**: datos/contexto identificados por URI (p. ej. `docs://manual/{seccion}`); los selecciona la **aplicación/usuario** (en Claude Code, @-menciones).
  - **Prompts**: plantillas que el **usuario** invoca (en Claude Code aparecen como comandos `/mcp__servidor__prompt`).
- Primitiva del cliente: **elicitation** (el servidor pide información al usuario). En la revisión 2026-07-28, *sampling*, *roots* y *logging* están **deprecados** ([deprecated](https://modelcontextprotocol.io/specification/2026-07-28/deprecated)).
- **Cambio importante en 2026-07-28**: el protocolo pasa a ser **sin estado**; cada petición lleva versión y capacidades en `_meta` (`io.modelcontextprotocol/protocolVersion`, `.../clientCapabilities`) y ya no hay sesión ligada a la conexión con el handshake `initialize`; los clientes detectan servidores de versiones anteriores y hacen *fallback*. Material antiguo describe `initialize`/`initialized`: tenlo en cuenta.
- **Transportes**: **stdio** (subproceso local lanzado por el cliente; JSON-RPC por stdin/stdout; *nunca* escribas logs en stdout) y **Streamable HTTP** (un único endpoint; cada mensaje es un POST; la respuesta es JSON o un stream SSE por petición). El antiguo HTTP+SSE está obsoleto.
- **Autorización**: para transportes HTTP, el marco de autorización basado en OAuth 2.1; con stdio, las credenciales salen del entorno.
- Seguridad: consentimiento del usuario antes de invocar tools, descripciones/anotaciones de servidores no confiables se tratan como no confiables, mínimo privilegio en los tokens.
- SDK Python: paquete `mcp` (2.3.0 a fecha de hoy). **En mcp 2.x `FastMCP` se ha renombrado a `MCPServer`** (`from mcp.server.mcpserver import MCPServer`); los tutoriales de 1.x usan `from mcp.server.fastmcp import FastMCP`.

**Integrar MCP**
- Claude Code: `claude mcp add --transport http <nombre> <url>` o `--transport stdio <nombre> -- <comando>`; scopes `local` (por defecto), `project` (`.mcp.json` commiteado, requiere aprobación) y `user`. Precedencia: local > project > user. Tools visibles como `mcp__<servidor>__<tool>` ([CC MCP](https://code.claude.com/docs/en/mcp)).
- Messages API: **MCP connector** (servidores remotos sin cliente propio): `mcp_servers=[{type:"url", url, name}]` **y** `tools=[{type:"mcp_toolset", mcp_server_name}]` con beta `mcp-client-2025-11-20` ([MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector)).
- Agent SDK: `mcp_servers` en `ClaudeAgentOptions` (externos o *in-process* con `create_sdk_mcp_server`).

**Elegir mecanismo** ([Features overview de Claude Code](https://code.claude.com/docs/en/features-overview), [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview))
| Mecanismo | Úsalo cuando | Quién lo mantiene / dónde vive |
|---|---|---|
| Tool integrada (server tool o de esquema Anthropic) | La capacidad ya existe: búsqueda web, ejecutar código, bash, editar ficheros | Anthropic (o tu entorno ejecuta el esquema estándar) |
| Tool propia (function calling) | Lógica específica de **una** aplicación, llamada desde tu código | Tu equipo, dentro de la app |
| **MCP server** | Acceso a un sistema externo (BD, SaaS, API interna) que **varios clientes/hosts** deben reutilizar, con su propio ciclo de despliegue y auth | El dueño del sistema; desplegado aparte (stdio local o HTTP remoto) |
| **Skill** | Conocimiento procedimental, instrucciones y scripts que Claude carga **bajo demanda** (divulgación progresiva: solo nombre+descripción hasta usarla) | Carpeta con `SKILL.md`; versionada en repo, plugin o API de Skills |

## 3. Decisiones típicas en escenarios

- **Si** el modelo llama a la tool con un nombre en vez del ID → reescribe la descripción (formato, ejemplo, "pide el ID si falta") y devuelve un error estructurado; no fuerces `tool_choice` ni añadas una tool "por nombre" (muestra oficial 3).
- **Si** una tool devuelve 20 000 líneas de log → paginar/filtrar/resumir en la tool; devuelve lo necesario.
- **Si** 3 equipos con hosts distintos (Claude Code, una app web y un agente SDK) necesitan consultar el CRM → un servidor MCP HTTP con OAuth.
- **Si** es una función que solo usa tu backend en una llamada concreta → tool propia, no MCP.
- **Si** el equipo quiere que Claude siga el "procedimiento de release" con scripts de apoyo y solo cuando toque → Skill.
- **Si** necesitas búsqueda web actualizada con citas → server tool `web_search`, no una tool propia que haga scraping.
- **Si** hay 300 tools y la precisión de selección cae → tool search con `defer_loading` y namespaces; o dividir en subagentes especializados.
- **Si** la tool borra datos → patrón de aprobación (confirmación humana / regla `ask` / hook), y `is_error` claro si se deniega.
- **Si** el servidor MCP stdio se cuelga al arrancar → probablemente imprime logs por stdout: llévalos a stderr.

## 4. Trampas frecuentes

- Meter en el system prompt lo que debería estar en la descripción de la tool.
- Devolver errores como excepción sin `tool_result` (rompe el bucle) o mensajes opacos ("error 500").
- Confundir quién controla cada primitiva MCP (tools → modelo; resources → aplicación; prompts → usuario).
- Usar stdio para un servidor que deben compartir muchos usuarios remotos (eso es HTTP).
- Credenciales del servidor MCP hard-codeadas en `.mcp.json` commiteado (usa `${VAR}`).
- Creer que una Skill ejecuta código "en el servidor de Anthropic" por sí misma: es instrucciones + recursos que el agente carga y usa con sus herramientas.
- Usar `tool_choice` forzado en los modelos que lo rechazan.

## 5. Enlaces

- Tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview · Definir: https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools · Manejar: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
- Paralelo: https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use · Strict: https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use · Tool search: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
- Writing tools for agents: https://www.anthropic.com/research/writing-tools-for-agents
- MCP spec: https://modelcontextprotocol.io/specification/latest · Tools: https://modelcontextprotocol.io/specification/2026-07-28/server/tools · Resources: https://modelcontextprotocol.io/specification/2026-07-28/server/resources · Prompts: https://modelcontextprotocol.io/specification/2026-07-28/server/prompts · Auth: https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization
- Construir un servidor: https://modelcontextprotocol.io/docs/develop/build-server · SDK Python: https://github.com/modelcontextprotocol/python-sdk
- MCP en Claude Code: https://code.claude.com/docs/en/mcp · MCP connector: https://platform.claude.com/docs/en/agents-and-tools/mcp-connector
- Agent Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Curso: Introduction to MCP → https://anthropic.skilljar.com/introduction-to-model-context-protocol

## 6. Autoevaluación

1. ¿Quién controla tools, resources y prompts en MCP?
2. Dos transportes estándar de MCP y cuándo usar cada uno.
3. ¿Qué cambió en el ciclo de vida de MCP en la revisión 2026-07-28?
4. ¿Qué debe contener un buen `tool_result` de error?
5. ¿Skill o MCP para "acceso de lectura a la base de datos de inventario desde varios clientes"?

<details><summary>Respuestas</summary>

1. Tools: el modelo; resources: la aplicación/usuario; prompts: el usuario.
2. stdio (servidor local lanzado por el cliente) y Streamable HTTP (servidor remoto/compartido, con OAuth).
3. Pasa a ser sin estado: versión y capacidades viajan en `_meta` de cada petición, sin sesión ligada a `initialize`; sampling/roots/logging deprecados.
4. `is_error: true`, qué falló, qué se esperaba (formato/ejemplo) y cómo corregirlo.
5. MCP (sistema externo compartido por varios hosts).
</details>
