# Lab 01 · Llamada básica y streaming

**Dominios:** D2 (Messages API, streaming, stop reasons) · D5 (effort, tokens).

## Qué hace
1. Una llamada con `system`, `output_config.effort = "low"`, comprobación de `stop_reason` y lectura de `usage` y `request-id`.
2. Streaming con los helpers del SDK (`text_stream`, `get_final_message()`).
3. Streaming "crudo" imprimiendo el orden de eventos: verás `message_start`, `content_block_start/stop`, `message_delta` (con `stop_reason`) y `message_stop`.

## Ejecutar
```bash
python main.py      # requiere ANTHROPIC_API_KEY o `ant auth login`
```

## Retos
- Pon `max_tokens=20` en la llamada básica y observa `stop_reason="max_tokens"`.
- Añade `thinking={"type": "adaptive", "display": "summarized"}` y muestra los bloques `thinking`.
- Provoca un 400 enviando `temperature=0` mediante `extra_body` y lee el mensaje de error (la API `2026-10-21` lo rechaza).

Docs: https://platform.claude.com/docs/en/build-with-claude/streaming · https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
