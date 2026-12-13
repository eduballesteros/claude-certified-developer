# Dominio 2 · Applications and Integration (20 %)

> Numeración de la guía oficial v1.1 (§5). Es el dominio con más peso: unas 12 de las 60 preguntas puntuables.
> Datos volátiles verificados el 2026-12-11 en las URLs citadas.

## 1. Qué evalúa

Que sepas escribir y depurar código de integración real contra la Messages API: estructura de mensajes, tool use, streaming,
visión, thinking, caché, salida estructurada y `stop_reason`; elegir entre tiempo real y batch; decidir la configuración
correcta (CLAUDE.md, `settings.json`, versión de modelo fijada, prompts versionados, CI) y arreglar integraciones que fallan
leyendo el error y aplicando la semántica documentada de errores, eventos de streaming y Files API.

Subáreas oficiales: *Messages API Mechanics* · *Application Boundary and Surface Behavior* · *Configuration and SDLC Integration* · *Integration Resilience*.

## 2. Conceptos clave

**Estructura de la petición** ([Create a Message](https://platform.claude.com/docs/en/api/messages/create))
- `POST /v1/messages` con `model`, `max_tokens`, `messages` (alternancia `user`/`assistant`), `system` opcional (top-level, no un rol en `messages[0]`).
- Cabeceras: `x-api-key` (o `Authorization: Bearer`), `anthropic-version` (la actual es `2026-10-21`), `content-type`. Los SDK las ponen.
- **API `2026-10-21`**: `temperature`, `top_p` y `top_k` **eliminados** → 400 en todos los modelos. Un `document` dentro de un mensaje `assistant` → 400. ([versiones](https://platform.claude.com/docs/en/api/versioning))
- Contenido por bloques: `text`, `image`, `document` (PDF/texto, base64, URL o `file_id`), `tool_use`, `tool_result`, `thinking`, `search_result`.
- **Prefill del turno assistant**: devuelve 400 en los modelos actuales (familia 4.6+). Para forzar formato → salida estructurada o instrucciones.
- **System messages a mitad de conversación** (`{"role":"system"}` dentro de `messages`): canal del operador sin romper la caché, en Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable… ([doc](https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages))

**Respuesta y `stop_reason`** ([Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons))
| `stop_reason` | Qué significa | Qué haces |
|---|---|---|
| `end_turn` | Terminó solo | Usar la respuesta |
| `max_tokens` | Cortado por tu límite | Subir `max_tokens` o continuar; **no** mostrarlo como completo |
| `stop_sequence` | Saltó una `stop_sequences` | Mirar el campo `stop_sequence` |
| `tool_use` | Quiere que ejecutes una tool cliente | Ejecutar y devolver `tool_result` |
| `pause_turn` | Bucle de server tools alcanzó su límite | Reenviar la respuesta tal cual como turno assistant, sin mensaje de usuario nuevo |
| `refusal` | Clasificadores de seguridad (HTTP **200**) | Leer `stop_details`; fallback de modelo si aplica |
| `model_context_window_exceeded` | Se llenó la ventana antes de `max_tokens` | Tratar como truncado |

**Streaming** ([Streaming](https://platform.claude.com/docs/en/build-with-claude/streaming))
- Orden: `message_start` → por bloque (`content_block_start` → n × `content_block_delta` → `content_block_stop`) → `message_delta` (aquí llega `stop_reason` y el `usage` **acumulado**) → `message_stop` (**evento terminal**). Puede haber `ping` en cualquier momento.
- Deltas: `text_delta`, `input_json_delta` (JSON parcial de una tool; parsear al cerrar el bloque), `thinking_delta`, `signature_delta`, `citations_delta`.
- Errores a mitad de stream: `event: error` con p. ej. `overloaded_error` (equivale a un 529). **El SDK no reintenta errores dentro de un stream**: tienes que capturarlo tú.
- Helpers SDK: `text_stream`, `get_final_message()` (Python) / `finalMessage()` (TS).
- Streaming recomendado para salidas largas o `max_tokens` alto (evita timeouts HTTP); con 128K de salida los SDK lo exigen.

**Errores HTTP** ([Errors](https://platform.claude.com/docs/en/api/errors))
| Código | Tipo | ¿Reintentar? |
|---|---|---|
| 400 | `invalid_request_error` (también al alcanzar un *spend limit que tú configuraste*) | No: arregla la petición |
| 401 | `authentication_error` (clave mal formada, revocada o caducada) | No |
| 402 | `billing_error` | No |
| 403 | `permission_error` | No |
| 404 | `not_found_error` | No |
| 409 | `conflict_error` | Sí, tras resolver |
| 413 | `request_too_large` (Messages 128 MB, Batch 256 MB, Files 500 MB) | No: reduce o usa Files API |
| 429 | `rate_limit_error` (rate limit, ramp limit o tope de gasto del tier) | Sí, respetando `retry-after`… **salvo** el 429 del tope mensual (sin `retry-after`, `error_code: enforced_spend_limit_reached`) |
| 500 | `api_error` | Sí, salvo `x-should-retry: false` |
| 504 | `timeout_error` | Sí; para peticiones largas usa streaming |
| 529 | `overloaded_error` | Sí, con backoff |
- El SDK reintenta (por defecto 2 veces) conexiones, timeouts, 408, 409, 429 y ≥500, respetando `retry-after`/`x-should-retry`; backoff exponencial 0,5–8 s.
- Cada respuesta trae cabecera `request-id` (`req_…`); inclúyela en tickets de soporte.

**Rate limits** ([Rate limits](https://platform.claude.com/docs/en/api/rate-limits))
- RPM, ITPM y OTPM por modelo y tier (Start/Build/Scale/Custom), algoritmo *token bucket*.
- **ITPM consciente de la caché**: `cache_read_input_tokens` **no** cuenta para ITPM; sí cuentan `input_tokens` y `cache_creation_input_tokens`.
- `max_tokens` no penaliza OTPM (cuenta lo generado de verdad).
- *Ramp limits*: un pico brusco puede dar 429 aunque estés por debajo de tus límites (`error_code: ramp_limit_exceeded`). Batch no tiene ramp limits.

**Tiempo real vs batch** ([Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing))
- Batch: −50 % en entrada y salida, hasta 100 000 peticiones o 256 MB por lote, la mayoría termina en <1 h, caduca a las 24 h, resultados 29 días, orden de resultados **no garantizado** (indexa por `custom_id`). No admite streaming ni `max_tokens: 0`.
- Elige batch si nadie espera la respuesta (evals nocturnos, clasificación masiva, backfills).

**Files API** ([Files](https://platform.claude.com/docs/en/build-with-claude/files))
- Subes una vez (`client.files.upload`) y referencias por `file_id` en bloques `document`/`image`; el tipo de bloque debe casar con el MIME. Ya no es beta (antes `files-api-2025-04-14`).

**Configuración y SDLC**
- **Fijar versión de modelo**: desde la generación 4.6 los IDs sin fecha (`claude-opus-5-5`) **son snapshots fijos**; en modelos anteriores el alias apuntaba a un ID con fecha ([Model IDs](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions)).
- Versiona los prompts como código (repositorio, revisión, regresión con evals antes de desplegar).
- CLAUDE.md y `.claude/settings.json` se commitean; `settings.local.json` y `CLAUDE.local.md` no.
- Claves por entorno (workspace de dev ≠ prod), nunca en el cliente.

**Frontera de la aplicación (Application Boundary)**
- Qué cruza la frontera: lo que pongas en el prompt sale de tu sistema hacia la API; minimiza PII y secretos.
- El mismo prompt se interpreta distinto según la superficie: system prompt (operador) vs turno user vs contenido en `tool_result` (Claude lo trata como **dato no confiable**).
- La API es *stateless*: tu app guarda el historial y lo reenvía (o usa *message threads* beta / Managed Agents si quieres estado en servidor).
- Plataformas: Claude API, Claude Platform on AWS, Bedrock, Google Cloud (Anthropic/Google managed), Foundry. Las funciones y los precios cambian por plataforma ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)).

## 3. Decisiones típicas en escenarios

- **Si** las respuestas largas se cortan sin error en streaming → **trata `message_stop` como fin y lee `stop_reason` de `message_delta`**, porque `content_block_stop` solo cierra un bloque (muestra oficial 1).
- **Si** recibes 429 con `retry-after` → espera ese tiempo (o deja al SDK); **si** es 429 sin `retry-after` y `enforced_spend_limit_reached` → no reintentes, sube de tier o espera al mes siguiente.
- **Si** recibes 400 → no reintentes; revisa la petición (p. ej. `temperature` tras migrar a `2026-10-21`, prefill, `budget_tokens` en un modelo que lo rechaza).
- **Si** recibes 529/`overloaded_error` → reintento con backoff exponencial y, si persiste, *fallback* a otro modelo.
- **Si** necesitas procesar 50 000 documentos esta noche → Batch API (−50 %), `custom_id` estable, 1 h de TTL de caché para el prefijo común.
- **Si** el mismo PDF se usa en muchas peticiones → súbelo a Files API y referencia `file_id`; no reenvíes base64.
- **Si** quieres JSON garantizado → `output_config.format` (salida estructurada), no prefill ni "responde solo JSON".
- **Si** el modelo devuelve `refusal` → no lo trates como error de red: lee `stop_details.category` y aplica fallback o cambia el prompt.
- **Si** un cambio de modelo puede alterar el comportamiento → fija el ID, ejecuta la regresión de evals y despliega por entornos.
- **Si** la app es móvil/web → la clave vive en tu backend (proxy), nunca en el bundle del cliente.

## 4. Trampas frecuentes

- Confundir `content_block_stop` con el final del mensaje.
- Leer `stop_reason` en `message_start` (ahí es `null`).
- Reintentar errores deterministas (400, `max_tokens`, `refusal`) como si fueran transitorios.
- Escribir tu propio bucle de reintentos encima del SDK (duplica esperas; el SDK ya reintenta 2 veces).
- Indexar resultados de batch por posición.
- Pensar que `input_tokens` es el total de entrada: con caché es solo lo que va **después del último breakpoint**.
- Seguir mandando `temperature` (la API actual la rechaza) o usar `budget_tokens` en Opus 5.5 (400).
- Usar `tool_choice: {"type": "any"}` o `{"type": "tool"}` en Opus 5.5 / Sonnet 5.5 / Fable 5.2: devuelven 400.
- Añadir un bloque de texto justo después de los `tool_result` (provoca respuestas vacías con `end_turn`).

## 5. Enlaces

- Messages API: https://platform.claude.com/docs/en/api/messages/create
- Streaming: https://platform.claude.com/docs/en/build-with-claude/streaming
- Stop reasons: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
- Errores: https://platform.claude.com/docs/en/api/errors · Manejo: https://platform.claude.com/docs/en/api/handle-errors
- Rate limits: https://platform.claude.com/docs/en/api/rate-limits
- Batch: https://platform.claude.com/docs/en/build-with-claude/batch-processing
- Files API: https://platform.claude.com/docs/en/build-with-claude/files · Visión: https://platform.claude.com/docs/en/build-with-claude/vision · PDF: https://platform.claude.com/docs/en/build-with-claude/pdf-support
- Versiones de API: https://platform.claude.com/docs/en/api/versioning
- Curso: Building with the Claude API → https://anthropic.skilljar.com/claude-with-the-anthropic-api

## 6. Autoevaluación (respuestas al final)

1. En streaming, ¿en qué evento llega `stop_reason` y cuál es el evento terminal?
2. Un 429 llega sin cabecera `retry-after` y con `error_code: enforced_spend_limit_reached`. ¿Reintentas?
3. ¿Por qué un ID como `claude-opus-5-5` sirve para fijar versión y `claude-3-5-sonnet-latest` no servía?
4. Tienes 80 % de aciertos de caché y un ITPM de 2 M. ¿Cuántos tokens de entrada totales por minuto puedes procesar aproximadamente?
5. Nombra tres parámetros o patrones que devuelven 400 en Opus 5.5 con la API `2026-10-21`.

<details><summary>Respuestas</summary>

1. En `message_delta`; el terminal es `message_stop`.
2. No: es el tope mensual del tier; los reintentos fallan hasta que se restablezca el acceso o subas de tier.
3. Desde la 4.6 los IDs sin fecha son snapshots fijos; los alias `-latest` antiguos se movían a nuevas versiones.
4. ~10 M (2 M sin caché + 8 M leídos de caché, que no cuentan para ITPM).
5. `temperature`/`top_p`/`top_k`; `thinking.budget_tokens` o `thinking: disabled`; `tool_choice` `any`/`tool`; prefill del assistant.
</details>
