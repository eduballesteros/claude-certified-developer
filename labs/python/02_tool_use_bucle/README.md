# Lab 02 · Bucle completo de tool use

**Dominios:** D1 (bucle de agente, terminación) · D8 (diseño de tools, errores, response shaping).

## Qué hace
Mini agente de soporte con dos tools locales (`get_order_status`, `estimate_shipping_days`):
- descripciones que indican formato del ID y qué hacer si falta (lo que corrige la muestra oficial 3);
- `strict: true` + `additionalProperties: false`;
- todas las `tool_use` se ejecutan y **todos** los `tool_result` vuelven en **un** mensaje `user`, sin texto detrás;
- errores con `is_error: true` y mensaje accionable;
- `MAX_ITERACIONES` para garantizar la terminación.

## Ejecutar
```bash
python main.py "¿Dónde está mi pedido ORD-482913? ¿Y un envío a Valencia?"
python main.py "Soy Juan Pérez, ¿dónde está mi pedido?"      # debería pedirte el ID en vez de inventarlo
python main.py "Estado del pedido ORD-12"                     # verás el is_error y cómo se recupera
```

## Retos
- Empeora la descripción a "Obtiene un pedido" y compara el comportamiento con el nombre del cliente.
- Cambia el código para enviar cada `tool_result` en un mensaje separado y razona por qué es incorrecto.
- Reescribe el bucle con el Tool Runner del SDK (`client.beta.messages.tool_runner` + `@beta_tool`) y compáralo.

Docs: https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works · https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
