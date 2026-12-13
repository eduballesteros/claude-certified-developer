# Chuleta · Messages API

> Verificado 2026-12-11. Fuentes: https://platform.claude.com/docs/en/api/messages/create ·
> https://platform.claude.com/docs/en/build-with-claude/streaming · https://platform.claude.com/docs/en/api/errors ·
> https://platform.claude.com/docs/en/api/rate-limits · https://platform.claude.com/docs/en/api/versioning

## Petición

```http
POST https://api.anthropic.com/v1/messages
x-api-key: $ANTHROPIC_API_KEY          # o Authorization: Bearer <clave/token> (uno solo)
anthropic-version: 2026-10-21
content-type: application/json
```

| Parámetro | Notas |
|---|---|
| `model` | ID fijo, p. ej. `claude-opus-5-5` |
| `max_tokens` | Tope duro de salida (el modelo no lo ve). ~16K sin streaming; con 64K–128K usa streaming |
| `messages` | Lista `user`/`assistant`; contenido string o bloques. Último `assistant` (prefill) → 400 en modelos 4.6+ |
| `system` | String o bloques de texto (permite `cache_control`) |
| `tools`, `tool_choice` | Ver chuleta de tools. `any`/`tool` → 400 en Opus 5.5, Sonnet 5.5, Fable 5.2/5.1 |
| `thinking` | `{"type":"adaptive"}` (o omitir). `budget_tokens`/`disabled` → 400 en Opus 5.5 y Fable 5.2. `display: "summarized"` para ver resumen |
| `output_config` | `effort` (`low`…`max`), `format` (salida estructurada JSON Schema), `task_budget` (beta) |
| `stop_sequences` | Lista de cadenas; si salta → `stop_reason: stop_sequence` |
| `stream` | `true` → SSE |
| `metadata.user_id` | ID opaco del usuario final (abuso/trazabilidad), nunca PII |
| `cache_control` (top-level) | Caché automática |
| `inference_geo` | `"global"` (defecto) o `"us"` (×1,1) |
| `speed` | `"fast"` (fast mode en modelos soportados) |
| ~~`temperature`, `top_p`, `top_k`~~ | **Eliminados** en `2026-10-21` → 400 |

## Respuesta

```json
{ "id": "msg_…", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
  "content": [ {"type":"thinking",…}, {"type":"text","text":"…"}, {"type":"tool_use","id":"toolu_…","name":"…","input":{…}} ],
  "stop_reason": "end_turn", "stop_sequence": null, "stop_details": null,
  "usage": { "input_tokens": 50, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 9800, "output_tokens": 300 } }
```
- `input_tokens` = solo lo que va después del último breakpoint. Total entrada = `cache_read` + `cache_creation` + `input_tokens`.
- `stop_details` solo se rellena con `stop_reason: "refusal"` (`category`, `explanation`).
- Cabecera `request-id` en todas las respuestas (SDK Python: `message._request_id`).

## stop_reason

`end_turn` · `max_tokens` · `stop_sequence` · `tool_use` · `pause_turn` (server tools: reenviar tal cual) · `refusal` (HTTP 200) · `model_context_window_exceeded`.
Respuesta vacía con `end_turn` tras tools → has añadido texto después del `tool_result`.

## Streaming (SSE)

```
message_start            (Message con content vacío; stop_reason = null)
content_block_start      (index 0)
content_block_delta      text_delta | input_json_delta | thinking_delta | signature_delta | citations_delta
content_block_stop       (index 0)   ← cierra UN bloque, no el mensaje
… más bloques …
message_delta            (delta.stop_reason, usage acumulado)
message_stop             ← FIN
ping                     (en cualquier momento)
error                    (p. ej. overloaded_error a mitad de stream; el SDK lo convierte en excepción y NO reintenta)
```
Python: `with client.messages.stream(...) as s: for t in s.text_stream: ...; final = s.get_final_message()`.
Java: `client.messages().createStreaming(params)` → `StreamResponse<RawMessageStreamEvent>`.

## Errores

| HTTP | `error.type` | Acción |
|---|---|---|
| 400 | `invalid_request_error` (incl. spend limit que configuraste tú) | Corregir; no reintentar |
| 401 | `authentication_error` | Clave inválida/caducada |
| 402 | `billing_error` | Pago |
| 403 | `permission_error` | Permisos/rol/workspace |
| 404 | `not_found_error` | Ruta/ID/modelo |
| 409 | `conflict_error` | Resolver y reintentar |
| 413 | `request_too_large` | Messages 128 MB · Batch 256 MB · Files 500 MB |
| 429 | `rate_limit_error` | `retry-after`; `ramp_limit_exceeded` → subir tráfico gradualmente; `enforced_spend_limit_reached` (sin `retry-after`) → no reintentar |
| 500 | `api_error` | Reintentar salvo `x-should-retry: false` |
| 504 | `timeout_error` | Reintentar; usar streaming para peticiones largas |
| 529 | `overloaded_error` | Backoff; fallback de modelo |
Forma: `{"type":"error","error":{"type":"…","message":"…"},"request_id":"req_…"}`.
SDK: reintenta 2 veces por defecto (conexión, timeout, 408, 409, 429, ≥500), backoff 0,5–8 s, respeta `retry-after`. Timeout por defecto 10 min.
Python: `anthropic.RateLimitError`, `APIStatusError`, `APIConnectionError`, `APITimeoutError`… (captura de lo más específico a lo general).
Java: `RateLimitException`, `NotFoundException`, `AnthropicServiceException` (`.type()` → `ErrorType`).

## Límites de uso

- RPM / ITPM / OTPM por modelo y tier, token bucket. **Cache reads no cuentan en ITPM**. `max_tokens` no cuenta en OTPM.
- Cabeceras: `retry-after`, `anthropic-ratelimit-{requests,tokens,input-tokens,output-tokens}-{limit,remaining,reset}`.
- Spend caps por tier (Start 500 $, Build 1 000 $, Scale 200 000 $/mes) y spend limits propios por organización/workspace.
- Workspaces: límites de gasto y de rate por workspace; los de organización siempre aplican.

## Otros endpoints

| Endpoint | Para qué |
|---|---|
| `POST /v1/messages/count_tokens` | Contar tokens antes de enviar (gratis, con su propio límite) |
| `POST /v1/messages/batches` | Batch (ver chuleta de caché/batch) |
| `POST /v1/files` | Files API (subir una vez, usar `file_id`) |
| `GET /v1/models` | Capacidades: `max_input_tokens`, `max_tokens`, `capabilities` |
