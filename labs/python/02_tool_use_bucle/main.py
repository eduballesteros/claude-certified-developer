"""Lab 02 · Bucle completo de tool use (D1, D8).

Un mini agente de soporte con dos tools locales. Demuestra:
- descripciones de tool que guían la invocación (formato del ID, qué hacer si falta),
- ejecución de TODAS las tool_use y devolución de TODOS los tool_result en un único mensaje user,
- errores con is_error=True y mensaje accionable,
- límite de iteraciones como salvaguarda de terminación.

Ejecuta:  python main.py "¿Dónde está mi pedido ORD-482913? ¿Y cuánto tardaría un envío a Valencia?"
"""
import json
import re
import sys

import anthropic

MODEL = "claude-opus-5-5"
MAX_ITERACIONES = 8
client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "get_order_status",
        "description": (
            "Devuelve el estado de un pedido. Úsala cuando el cliente pregunte por un pedido concreto. "
            "order_id es el identificador del pedido con formato ORD-123456 (ORD- y 6 dígitos), NO el nombre del cliente. "
            "Si el cliente no ha dado el ID, pídeselo antes de llamar a esta tool."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "Ej.: ORD-482913"}},
            "required": ["order_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "estimate_shipping_days",
        "description": "Estima los días laborables de envío a una ciudad española. Devuelve un número de días.",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "Ciudad de destino, p. ej. 'Valencia'"}},
            "required": ["city"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

PEDIDOS = {"ORD-482913": {"estado": "en reparto", "eta": "mañana"}}
DIAS = {"madrid": 1, "valencia": 2, "sevilla": 3}


def ejecutar_tool(nombre: str, args: dict) -> tuple[str, bool]:
    """Devuelve (contenido, es_error). Los errores son mensajes que el modelo puede usar para corregirse."""
    if nombre == "get_order_status":
        oid = args.get("order_id", "")
        if not re.fullmatch(r"ORD-\d{6}", oid):
            return (f"order_id inválido: '{oid}'. Formato esperado ORD-123456. Pide el ID al cliente.", True)
        pedido = PEDIDOS.get(oid)
        if not pedido:
            return (f"No existe el pedido {oid}. Confirma el ID con el cliente.", True)
        return (json.dumps({"order_id": oid, **pedido}, ensure_ascii=False), False)
    if nombre == "estimate_shipping_days":
        dias = DIAS.get(args.get("city", "").strip().lower())
        if dias is None:
            return ("Ciudad sin cobertura en la tabla. Ciudades disponibles: Madrid, Valencia, Sevilla.", True)
        return (json.dumps({"dias_laborables": dias}), False)
    return (f"Tool desconocida: {nombre}", True)


def agente(pregunta: str) -> str:
    messages = [{"role": "user", "content": pregunta}]
    for i in range(1, MAX_ITERACIONES + 1):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system="Eres un agente de soporte de una tienda online. Usa las tools para obtener datos; no los inventes.",
            tools=TOOLS,  # tool_choice por defecto = auto (any/tool darían 400 en Opus 5.5)
            messages=messages,
        )
        print(f"[iteración {i}] stop_reason={resp.stop_reason}")

        if resp.stop_reason != "tool_use":
            if resp.stop_reason in ("max_tokens", "model_context_window_exceeded"):
                print("[aviso] respuesta truncada")
            if resp.stop_reason == "refusal":
                return f"(rechazado: {resp.stop_details})"
            return "".join(b.text for b in resp.content if b.type == "text")

        # 1) Reenviar el turno assistant COMPLETO (incluye thinking/tool_use sin modificar)
        messages.append({"role": "assistant", "content": resp.content})
        # 2) Ejecutar todas las tool_use y devolver todos los resultados en UN mensaje user, sin texto detrás
        resultados = []
        for bloque in resp.content:
            if bloque.type == "tool_use":
                contenido, es_error = ejecutar_tool(bloque.name, bloque.input)
                print(f"   -> {bloque.name}({bloque.input}) = {contenido} {'[ERROR]' if es_error else ''}")
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": bloque.id,
                    "content": contenido,
                    "is_error": es_error,
                })
        messages.append({"role": "user", "content": resultados})

    return "(se alcanzó el límite de iteraciones: revisa la traza)"


if __name__ == "__main__":
    pregunta = " ".join(sys.argv[1:]) or "¿Dónde está mi pedido ORD-482913? ¿Y cuánto tarda un envío a Valencia?"
    print("\nRespuesta final:\n", agente(pregunta))
