# Chuleta · Modelos y precios

> Verificado el **2026-12-11** en https://platform.claude.com/docs/en/models/overview y
> https://platform.claude.com/docs/en/about-claude/pricing. Estos datos cambian: revísalos antes del examen.
> El examen evalúa criterios de elección más que cifras exactas, pero los órdenes de magnitud ayudan en preguntas de coste.

## Modelos actuales (Claude API)

| Modelo | ID (snapshot fijo) | Contexto | Salida máx. | Input $/MTok | Output $/MTok | Thinking | Effort por defecto | Latencia |
|---|---|---|---|---|---|---|---|---|
| Claude Fable 5.2 | `claude-fable-5-2` | 1M | 128K | 8 | 40 | Adaptive, siempre activo | `high` | Moderada |
| Claude Opus 5.5 | `claude-opus-5-5` | 1M | 128K | 4 | 20 | Adaptive, siempre activo | `medium` | Moderada |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 1M | 128K | 2 | 10 | Adaptive | `high` | Rápida |
| Claude Haiku 5.5 | `claude-haiku-5-5` | 1M | 128K | 0,10 (≤100K) · 0,50 (>100K) | 0,50 · 2,50 | Adaptive | `medium` | La más rápida |

Corte de conocimiento fiable de los cuatro: junio 2026. Retirada no antes de sept.–nov. 2027.
Otros todavía disponibles: Fable 5.1/5 (10/50), Opus 5 y 4.8/4.7/4.6/4.5 (5/25), Sonnet 5 (2/10), Sonnet 4.6 (3/15), Haiku 4.5 (1/5, 200K de contexto, mínimo de caché 4 096).
Mythos 5.x: mismas capacidades que Fable, solo organizaciones verificadas.

**Cuándo usar cada uno** (según la doc):
- **Opus 5.5** → punto de partida recomendado para la mayoría de cargas: agentes de código, trabajo de conocimiento.
- **Fable 5.2** → razonamiento muy exigente, tareas agénticas de horizonte largo, o cuando Opus 5.5 con effort alto no llega en tus evals.
- **Sonnet 5.5** → mejor equilibrio velocidad/inteligencia; trabajo diario de código, agentes y empresa.
- **Haiku 5.5** → alto volumen y baja latencia: clasificación, extracción, routing, *harmlessness screens*, subagentes lectores.

## Multiplicadores y descuentos

| Concepto | Valor |
|---|---|
| Escritura caché 5 min | 1,25 × input |
| Escritura caché 1 h | 2 × input |
| Lectura de caché | 0,1 × (estándar) · **0,05 ×** Opus 5.5 y Sonnet 5.5 · **0,025 ×** Fable 5.2/5.1 |
| Batch API | −50 % en entrada y salida (se apila con caché) |
| `inference_geo: "us"` (4.6+) | ×1,1 en todo |
| Fast mode | Opus 5.5: 8/40 · Fable 5.2: 16/80 (no en Batch) |
| Long context | Sin recargo en 4.6+ (salvo Haiku 5.5 >100K) |
| System prompt de tool use | 286 tokens (Opus/Sonnet/Haiku 5.5, `auto`/`none`) |
| Web search | 10 $ / 1 000 búsquedas + tokens · Web fetch: solo tokens |
| Code execution | gratis con web search/fetch; si no, 1 550 h/mes gratis y luego 0,05 $/h por contenedor |
| Managed Agents | tokens + 0,08 $ por hora de sesión `running` |

Precios por caché (Opus 5.5): escritura 5 min 5 $, escritura 1 h 8 $, lectura 0,20 $ por MTok.
Batch (Opus 5.5): 2 $ / 10 $. Sonnet 5.5: 1 $ / 5 $. Haiku 5.5: 0,05 $ / 0,25 $.

## Tokenizador

Claude 4.7+ usa un tokenizador nuevo: ~30 % más tokens para el mismo texto que Sonnet 4.6 y anteriores. 1M tokens ≈ 555 000 palabras.
Mide siempre con `POST /v1/messages/count_tokens` y el ID del modelo destino.

## Rate limits (Start tier, por modelo) — https://platform.claude.com/docs/en/api/rate-limits

| Modelo | RPM | ITPM | OTPM |
|---|---|---|---|
| Opus 5.5 / Sonnet 5.5 / Haiku 5.5 | 4 000 | 2 000 000 | 400 000 |
| Fable 5.2 | 4 000 | 500 000 | 100 000 |
Tiers: Start (tope 500 $/mes), Build (1 000 $), Scale (200 000 $), Custom. Batch: 100 000 peticiones por lote; cola 200 000 (Start).

## Ejemplo de cálculo (para preguntas de "cuantifica el ahorro")

Prompt de 10 000 tokens fijos + 500 variables, 1 000 peticiones/hora, Opus 5.5, salida 300 tokens:
- Sin caché: 10 500 × 1 000 × 4 $/M = 42 $/h de entrada + 300 × 1 000 × 20 $/M = 6 $ de salida → **48 $/h**.
- Con caché 5 min bien colocada (≈1 escritura cada pocos minutos): lectura 10 000 × 1 000 × 0,20 $/M = 2 $ + variable 500 × 1 000 × 4 $/M = 2 $ + escrituras despreciables + salida 6 $ → **≈10 $/h** (−79 %).
- Si además fuese diferible → Batch: la mitad de lo anterior.
