# Chuleta · Prompt caching, Batch y conteo de tokens

> Verificado 2026-12-11. Fuentes: https://platform.claude.com/docs/en/build-with-claude/prompt-caching ·
> https://platform.claude.com/docs/en/build-with-claude/batch-processing · https://platform.claude.com/docs/en/build-with-claude/token-counting ·
> https://platform.claude.com/docs/en/about-claude/pricing

## Reglas del caché

- **Coincidencia exacta de prefijo** hasta el breakpoint, en orden **`tools` → `system` → `messages`**. Un byte distinto antes del breakpoint = fallo.
- Dos formas: **automática** (`cache_control` top-level; el breakpoint avanza solo con la conversación) o **explícita** (`cache_control` en bloques, **máx. 4 breakpoints**). Solo tipo `ephemeral`.
- **TTL**: 5 min por defecto; `"ttl": "1h"` opcional. Cuenta desde el **inicio** de la petición que escribe/lee. Cada acierto renueva el TTL sin coste. Si mezclas, las entradas de 1 h van **antes** que las de 5 min.
- **Precio**: escritura 5 min 1,25× · escritura 1 h 2× · lectura 0,1× (0,05× Opus/Sonnet 5.5, 0,025× Fable 5.2/5.1). Los breakpoints no cuestan. Rentable tras 1 lectura (5 min) o 2 (1 h).
- **Mínimo cacheable**: 512 tokens (Fable 5.x, Opus 5.5/5, Sonnet 5.5, Haiku 5.5) · 1 024 (Opus 4.8, Sonnet 5, Sonnet 4.6) · 2 048 (Opus 4.7) · 4 096 (Opus 4.6/4.5, Haiku 4.5). Por debajo: sin caché y **sin error**.
- **Lookback**: cada breakpoint busca hasta **20 posiciones** atrás entradas escritas antes. Las escrituras solo ocurren **en** breakpoints.
- Se puede cachear: tools, bloques de system, texto/imágenes/documentos en turnos user, `tool_use`/`tool_result`. Los bloques `thinking` no llevan `cache_control` pero se cachean como parte del prefijo.
- Aislamiento: por organización y (en Claude API, Platform on AWS, Foundry) por workspace. Las cachés son **por modelo**.
- **Concurrencia**: la entrada solo existe cuando la primera respuesta empieza; para paralelizar con aciertos, espera a que empiece la primera.
- **Pre-calentar**: `max_tokens: 0` (no en streaming, batch, thinking explícito, structured outputs, ni `tool_choice` forzado).

## Qué invalida qué

| Cambio | tools | system | messages |
|---|---|---|---|
| Definiciones de tools | ✘ | ✘ | ✘ |
| Activar web search / citations, cambiar `speed` | ✓ | ✘ | ✘ |
| `tool_choice`, añadir/quitar imágenes | ✓ | ✓ | ✘ |
| Parámetros de thinking, `effort` | depende del modelo | depende | ✘ |
Invalidadores silenciosos: `datetime.now()` en el system, IDs de petición, JSON con claves sin ordenar, lista de tools variable, cambiar de modelo.

## Colocación de breakpoints

```
[tools (estáticas)][system (estático)] ◄ BP1  ── cambia: nunca / por despliegue
[documento del cliente / política]    ◄ BP2  ── cambia: unas veces al día
[historial de la conversación]        ◄ BP3  ── rolling: muévelo al último turno cada vez
[pregunta actual del usuario]               ── NUNCA pongas aquí el único breakpoint
```
- **Single**: 1 BP al final del prefijo estable.
- **Layered**: 1 BP por cadencia de cambio (muestra oficial 2 del examen).
- **Rolling**: chat/agente → BP en el último mensaje en cada turno (o caché automática).
- Verifica: `usage.cache_creation_input_tokens` (escrito), `usage.cache_read_input_tokens` (leído), `input_tokens` (después del último BP). Si `cache_read` es 0 de forma repetida → invalidador o prefijo por debajo del mínimo.
- Rate limits: `cache_read_input_tokens` **no** cuenta en ITPM.

## Batch API

| Dato | Valor |
|---|---|
| Descuento | −50 % entrada y salida (se apila con caché) |
| Tamaño | ≤ 100 000 peticiones o 256 MB por lote |
| Duración | La mayoría < 1 h; caduca a las 24 h (`expired` no se factura) |
| Resultados | 29 días; **orden no garantizado** → indexar por `custom_id` (`^[a-zA-Z0-9_-]{1,64}$`) |
| Estados del lote | `in_progress` → `canceling` → `ended` |
| Tipos de resultado | `succeeded`, `errored`, `canceled`, `expired` |
| No admite | `stream`, `speed`/fast mode, `max_tokens: 0`, `fallbacks` |
| Validación | Asíncrona: los errores de `params` aparecen al terminar → prueba la forma con la Messages API antes |
| Caché en batch | Usa TTL **1 h** (los lotes pueden tardar más de 5 min) |
| Salida larga | Hasta 300K tokens con beta `output-300k-2026-03-24` en modelos soportados |
| Endpoints | `POST /v1/messages/batches`, `GET …/{id}`, `GET …/{id}/results` (JSONL), `POST …/{id}/cancel`, `GET …/batches` |

```python
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request
batch = client.messages.batches.create(requests=[Request(custom_id="t-1", params=MessageCreateParamsNonStreaming(model="claude-haiku-5-5", max_tokens=256, messages=[...]))])
while client.messages.batches.retrieve(batch.id).processing_status != "ended": time.sleep(30)
for r in client.messages.batches.results(batch.id):
    if r.result.type == "succeeded": print(r.custom_id, r.result.message.content[0].text)
```

## Conteo de tokens

- `POST /v1/messages/count_tokens` con el mismo cuerpo que `messages.create` (modelo, system, tools, messages, imágenes/PDF) → `{"input_tokens": N}`. Gratis, con rate limit propio. Es una **estimación** (puede diferir ligeramente).
- Úsalo para: elegir entre contexto completo y RAG, comprobar que no excedes la ventana, estimar coste antes de un batch, re-medir al migrar a modelos 4.7+ (tokenizador nuevo, ~30 % más tokens).
- Python: `client.messages.count_tokens(model=..., messages=[...]).input_tokens`. Java: `client.messages().countTokens(MessageCountTokensParams...)`.
- No uses `tiktoken` u otros tokenizadores: no son los de Claude.
