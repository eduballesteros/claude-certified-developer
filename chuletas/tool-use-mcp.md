# Chuleta · Tool use y MCP

> Verificado 2026-12-11. Fuentes: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview ·
> https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools · https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls ·
> https://modelcontextprotocol.io/specification/latest · https://code.claude.com/docs/en/mcp

## Definición de una tool

```json
{
  "name": "get_order_status",
  "description": "Devuelve el estado de un pedido. Úsala cuando el cliente pregunte por un pedido concreto. order_id es el identificador alfanumérico del pedido (formato ORD-123456), NO el nombre del cliente. Si no lo tienes, pídeselo al cliente antes de llamar.",
  "input_schema": {
    "type": "object",
    "properties": { "order_id": { "type": "string", "description": "Ej.: ORD-482913" } },
    "required": ["order_id"],
    "additionalProperties": false
  },
  "strict": true
}
```
Opcionales: `input_examples`, `cache_control`, `defer_loading` (tool search), `eager_input_streaming` (streaming de inputs grandes).

## tool_choice

| Valor | Efecto | Notas |
|---|---|---|
| `{"type":"auto"}` | El modelo decide (defecto) | `disable_parallel_tool_use: true` → como máximo 1 llamada |
| `{"type":"none"}` | No usa tools | |
| `{"type":"any"}` | Debe usar alguna | **400 en Opus 5.5, Sonnet 5.5, Fable 5.2/5.1** |
| `{"type":"tool","name":"x"}` | Debe usar `x` | **400 en esos mismos modelos** → `auto` + instrucción + `strict`, o `output_config.format` |
Cambiar `tool_choice` invalida la caché de system y messages (no la de tools).

## Ciclo completo (cliente)

```
1. user: pregunta                          → POST /v1/messages (tools=[…])
2. assistant: [text?, tool_use(id=A), tool_use(id=B)]   stop_reason = "tool_use"
3. tú ejecutas A y B (en paralelo si quieres)
4. user: [tool_result(tool_use_id=A, content=…), tool_result(tool_use_id=B, content=…, is_error=true)]
   ← TODOS los resultados en UN mensaje user, primero, sin texto detrás
5. repetir hasta stop_reason == "end_turn"   (añade límite de iteraciones)
```
- Reenvía el mensaje `assistant` **completo** (incluidos bloques `thinking` sin modificar) y la misma lista `tools`.
- Parsea `input` como JSON (no hagas match de cadenas sobre el JSON serializado).
- `pause_turn` (server tools): reenvía `response.content` como assistant, sin user nuevo.
- Tool Runner del SDK (beta) automatiza el bucle: Python `@beta_tool` + `client.beta.messages.tool_runner(...)`; Java `BetaToolRunner` con clases anotadas.

## Server tools (Anthropic las ejecuta)

`web_search_20260318` (10 $/1 000) · `web_fetch_20260318` (solo URLs presentes en la conversación) · `code_execution_20260521` · `tool_search_tool_regex_20251119` / `_bm25_` · MCP connector · advisor.
Anthropic-schema client tools (las ejecutas tú): `bash_20250124`, `text_editor_20250728`, `memory_20250818`, `computer_toolset_20260801`.

## MCP en 30 segundos (revisión 2026-07-28)

| Elemento | Qué es | Quién lo controla |
|---|---|---|
| Host | App LLM (Claude Code, Claude Desktop, tu app) | — |
| Cliente | Conector dentro del host (uno por servidor) | — |
| Servidor | Expone capacidades | — |
| **Tools** | Funciones invocables | **Modelo** |
| **Resources** | Datos por URI (`file://`, `docs://{id}`) | **Aplicación / usuario** |
| **Prompts** | Plantillas de mensajes / flujos | **Usuario** |
| Elicitation (cliente) | El servidor pide datos al usuario | Usuario |
| Sampling, roots, logging | **Deprecados** en 2026-07-28 | — |
- JSON-RPC 2.0. Protocolo **sin estado**: cada petición lleva `_meta.io.modelcontextprotocol/protocolVersion` y `clientCapabilities`; sin handshake `initialize` (los clientes hacen fallback con servidores antiguos que sí lo usan).
- Transportes: **stdio** (subproceso local; stdout solo JSON-RPC, logs a stderr; credenciales del entorno) y **Streamable HTTP** (un endpoint, POST por mensaje, respuesta JSON o SSE por petición; autorización OAuth 2.1). HTTP+SSE antiguo: obsoleto.

## Servidor mínimo (Python, `mcp` 2.x)

```python
from mcp.server.mcpserver import MCPServer      # en mcp 1.x era: from mcp.server.fastmcp import FastMCP

mcp = MCPServer("inventario")

@mcp.tool()
def stock(sku: str) -> dict:
    """Devuelve unidades disponibles para un SKU (formato ABC-123)."""
    ...

@mcp.resource("inventario://almacenes")
def almacenes() -> str: ...

@mcp.prompt()
def informe_rotura(almacen: str) -> str: ...

if __name__ == "__main__":
    mcp.run()                     # stdio por defecto; mcp.run(transport="streamable-http") para HTTP
```

## MCP en Claude Code

```bash
claude mcp add --transport http github https://api.githubcopilot.com/mcp/ --header "Authorization: Bearer $TOKEN"
claude mcp add --transport stdio inventario --env DB_URL=$DB_URL -- python server.py
claude mcp add --scope project ...    # escribe .mcp.json (se commitea; cada usuario lo aprueba)
claude mcp list | get <n> | remove <n>    ·   /mcp en sesión (OAuth, estado)
```
Scopes: `local` (defecto, `~/.claude.json`, privado) > `project` (`.mcp.json`) > `user`. Tools como `mcp__<servidor>__<tool>`. `${VAR}` y `${VAR:-defecto}` en `.mcp.json`.

## MCP desde la Messages API (MCP connector, beta)

```python
client.beta.messages.create(model="claude-opus-5-5", max_tokens=4096, betas=["mcp-client-2025-11-20"],
    mcp_servers=[{"type": "url", "url": "https://mcp.ejemplo.com/mcp", "name": "crm", "authorization_token": token}],
    tools=[{"type": "mcp_toolset", "mcp_server_name": "crm"}], messages=[...])
```
Hacen falta **las dos mitades** (`mcp_servers` + `mcp_toolset`).

## Elegir mecanismo

Tool integrada (ya existe) · Tool propia (lógica de una app) · **MCP** (sistema externo reutilizado por varios hosts, despliegue y auth propios) · **Skill** (procedimiento/conocimiento cargado bajo demanda, con scripts y referencias).
