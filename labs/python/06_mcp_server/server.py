"""Lab 06 · Servidor MCP mínimo por stdio (D8).

Expone las tres primitivas de servidor:
- tool      `consultar_stock`  (la invoca el MODELO)
- resource  `inventario://almacenes` y la plantilla `inventario://almacen/{codigo}`  (las elige la APLICACIÓN/usuario)
- prompt    `informe_roturas`  (lo invoca el USUARIO, p. ej. como /mcp__inventario__informe_roturas en Claude Code)

SDK `mcp` 2.x: `FastMCP` pasó a llamarse `MCPServer` (from mcp.server.mcpserver import MCPServer).
Con mcp 1.x el import equivalente sería `from mcp.server.fastmcp import FastMCP`.

Regla de oro con stdio: stdout es el canal JSON-RPC. Nunca uses print() para logs; usa stderr (logging).
No necesita API key: el servidor no llama a Claude.
"""
import json
import logging
import re
import sys

from mcp.server.mcpserver import MCPServer

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="[inventario] %(message)s")
log = logging.getLogger(__name__)

mcp = MCPServer(
    "inventario",
    instructions="Servidor de inventario de ejemplo: stock por SKU, almacenes y un prompt de informe.",
)

ALMACENES = {"MAD": "Madrid · Coslada", "VLC": "Valencia · Riba-roja", "SEV": "Sevilla · Dos Hermanas"}
STOCK = {("ABC-123", "MAD"): 42, ("ABC-123", "VLC"): 0, ("XYZ-999", "SEV"): 7}


@mcp.tool()
def consultar_stock(sku: str, almacen: str | None = None) -> dict:
    """Devuelve las unidades disponibles de un SKU.

    sku: código de producto con formato ABC-123 (3 letras, guion, 3 dígitos).
    almacen: código de almacén (MAD, VLC, SEV). Si se omite, devuelve todos.
    Respuesta mínima: solo unidades por almacén. Si el SKU no tiene formato válido, devuelve un error explicativo.
    """
    log.info("consultar_stock sku=%s almacen=%s", sku, almacen)
    if not re.fullmatch(r"[A-Z]{3}-\d{3}", sku):
        # En MCP, una excepción en la tool se devuelve al cliente como resultado con isError
        raise ValueError(f"SKU inválido '{sku}'. Formato esperado: ABC-123.")
    if almacen and almacen not in ALMACENES:
        raise ValueError(f"Almacén desconocido '{almacen}'. Válidos: {', '.join(ALMACENES)}.")
    datos = {a: STOCK.get((sku, a), 0) for a in ([almacen] if almacen else ALMACENES)}
    return {"sku": sku, "unidades": datos}


@mcp.resource("inventario://almacenes", mime_type="application/json")
def listar_almacenes() -> str:
    """Lista de almacenes disponibles."""
    return json.dumps(ALMACENES, ensure_ascii=False)


@mcp.resource("inventario://almacen/{codigo}")
def detalle_almacen(codigo: str) -> str:
    """Ficha de un almacén concreto (resource template)."""
    return ALMACENES.get(codigo, f"Almacén {codigo} no encontrado")


@mcp.prompt()
def informe_roturas(almacen: str) -> str:
    """Plantilla para pedir un informe de roturas de stock de un almacén."""
    return (
        f"Revisa el stock del almacén {almacen} con la tool consultar_stock para los SKU ABC-123 y XYZ-999. "
        "Lista los que estén a 0 unidades y propone una acción para cada uno. Formato: tabla breve."
    )


if __name__ == "__main__":
    log.info("arrancando por stdio")
    mcp.run()  # transporte stdio por defecto; mcp.run(transport="streamable-http") para HTTP
