# Lab 03 · Salida estructurada y parseo defensivo

**Dominio:** D6 (Structured Output and Defensive Parsing) · también D2.

## Qué hace
- Define el esquema con Pydantic y llama a `client.messages.parse(..., output_format=Factura)`; el SDK lo traduce a
  `output_config.format` y devuelve `parsed_output` ya validado.
- Comprueba `stop_reason` (`max_tokens`, `refusal`) antes de usar el resultado.
- Usa un campo `encontrado` como salida legítima de "no hay datos" (grounding).
- Aplica **validación de negocio** (el total cuadra con las líneas), que el esquema no garantiza: el tercer documento la falla a propósito.

## Ejecutar
```bash
python main.py
```

## Retos
- Añade un campo recursivo (p. ej. sublíneas anidadas de forma recursiva) y observa el error: los esquemas recursivos no están soportados.
- Prueba a pedir también `citations` en la misma petición: es incompatible con la salida estructurada.
- Haz la versión con `messages.create(output_config={"format": {"type": "json_schema", "schema": ...}})` y `json.loads`.

Docs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
