# Lab 06 · Servidor MCP mínimo (Python, stdio)

**Dominio:** D8 (MCP Server Development and Integration).

## Qué hace
Servidor `inventario` con las tres primitivas:
| Primitiva | Nombre | Quién la controla |
|---|---|---|
| Tool | `consultar_stock(sku, almacen?)` | El modelo |
| Resource | `inventario://almacenes`, plantilla `inventario://almacen/{codigo}` | La aplicación / el usuario |
| Prompt | `informe_roturas(almacen)` | El usuario |

Usa el SDK oficial `mcp` 2.x (`MCPServer`; en 1.x se llamaba `FastMCP`). Logs a **stderr** (stdout es el canal JSON-RPC).
No llama a Claude, así que no necesita API key.

## Probarlo con Claude Code
```bash
# desde la carpeta labs/python, con el venv activado
claude mcp add --transport stdio inventario -- python 06_mcp_server/server.py
claude mcp list
claude            # en la sesión: /mcp para ver el estado; pregunta "¿cuánto stock hay de ABC-123?"
                  # el prompt aparece como /mcp__inventario__informe_roturas ; los resources con @
claude mcp remove inventario
```
Para compartirlo con el equipo: `--scope project` (escribe `.mcp.json`; cada usuario aprueba el servidor).

## Probarlo con el MCP Inspector (opcional, requiere Node)
```bash
npx @modelcontextprotocol/inspector python 06_mcp_server/server.py
```

## Retos
- Pasa a HTTP con `mcp.run(transport="streamable-http")` y conéctalo con `claude mcp add --transport http inventario http://localhost:8000/mcp`
  (comprueba en la salida del servidor la ruta y el puerto reales).
- Añade un `print()` en la tool y observa cómo rompe el protocolo stdio.
- Mejora la respuesta de la tool para paginar si hubiera miles de SKU (response shaping).

Docs: https://modelcontextprotocol.io/docs/develop/build-server · https://modelcontextprotocol.io/specification/latest · https://code.claude.com/docs/en/mcp
