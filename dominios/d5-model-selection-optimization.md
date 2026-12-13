# Dominio 5 · Model Selection and Optimization (12 %)

> Unas 7 preguntas puntuables. Subáreas oficiales: *Generation Mechanics and Model Options* · *Model Tier Selection and Release Planning* ·
> *Cost Diagnosis and Optimization*. Precios y límites: ver `chuletas/modelos-y-precios.md` (verificados 2026-12-11).

## 1. Qué evalúa

Entender tokens, ventana de contexto, muestreo y no-determinismo, *adaptive thinking* y niveles de *effort* para predecir y controlar
un comportamiento; elegir el nivel de modelo (calidad, latencia, coste) justificándolo frente a restricciones, y planificar cambios
de versión con evals de regresión; leer datos de uso/coste, encontrar el factor dominante y aplicar la optimización correcta
(caché con uno o varios breakpoints, batch, presupuestos de tokens) cuantificando el ahorro.

## 2. Conceptos clave

**Mecánica de generación**
- Tokens: el tokenizador de Claude 4.7+ produce ~30 % más tokens para el mismo texto que el anterior ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)); re-mide con `count_tokens` al migrar.
- Ventana de contexto = entrada + salida del turno. Actuales: 1M de entrada y hasta 128K de salida (síncrono) ([models](https://platform.claude.com/docs/en/models/overview)).
- `max_tokens` es un tope duro que el modelo **no ve**; si se alcanza → `stop_reason: max_tokens`.
- **No-determinismo**: aun con la misma entrada, las salidas pueden variar. Con la API `2026-10-21` ya **no existen** `temperature`/`top_p`/`top_k` (400). Para consistencia: instrucciones y ejemplos claros, salida estructurada, effort adecuado, y evals con varias muestras por caso ([consistency](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency)).
- **Adaptive thinking** (`thinking: {"type": "adaptive"}`): el modelo decide cuánto pensar. En Opus 5.5 y Fable 5.2 el thinking está **siempre activo**; `budget_tokens` y `disabled` devuelven 400. `display: "summarized"` para ver un resumen; por defecto `omitted` (texto vacío, pero se factura igual) ([thinking](https://platform.claude.com/docs/en/build-with-claude/thinking)).
- **Effort** (`output_config.effort`: `low`·`medium`·`high`·`xhigh`·`max`): controla profundidad de razonamiento y gasto total de tokens. Por defecto `high`, **excepto Opus 5.5 y Haiku 5.5 → `medium`** ([effort](https://platform.claude.com/docs/en/build-with-claude/effort)).
  - `low`: chat, clasificación, subagentes simples. `high`/`xhigh`: código y tareas agénticas largas. `max`: solo si las evals muestran margen.
  - Cambiar `effort` o la config de thinking a mitad de conversación invalida la caché de los mensajes.

**Elección de modelo** ([choosing a model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model))
| Modelo | Para qué | Latencia | $/MTok in/out |
|---|---|---|---|
| Fable 5.2 | Razonamiento exigente, tareas agénticas muy largas | Moderada | 8 / 40 |
| Opus 5.5 | Punto de partida recomendado; agentes de código y trabajo de conocimiento | Moderada | 4 / 20 |
| Sonnet 5.5 | Mejor equilibrio velocidad/inteligencia | Rápida | 2 / 10 |
| Haiku 5.5 | Alto volumen y baja latencia: clasificación, extracción, routing | La más rápida | 0,10 / 0,50 (≤100K tokens de prompt) |
- La documentación recomienda **empezar por Opus 5.5** y luego probar effort más bajo, Sonnet 5.5 o Haiku 5.5 comparando **coste por tarea completada** (no por petición).
- Antes de montar una cascada multimodelo, mide el modelo capaz con effort bajo: suele igualar a modelos anteriores con effort alto, y un solo modelo comparte caché.
- Restricciones vinculantes: latencia máxima (p95), coste por petición, residencia de datos (`inference_geo: "us"` ×1,1), plataforma (Bedrock/Vertex/Foundry), ZDR.

**Planificación de releases** ([migration guide](https://platform.claude.com/docs/en/about-claude/models/migration-guide), [deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations))
- IDs fijos: cambiar de modelo es un despliegue, no algo que pasa solo.
- Antes de cambiar: ejecutar la suite de regresión (golden set + LLM-judge calibrado) en el modelo nuevo, comparar métricas, coste y latencia; revisar cambios de API (p. ej. Opus 5.5 rechaza `tool_choice` forzado y `budget_tokens`; prompts escritos para modelos viejos pueden ser demasiado prescriptivos).
- Despliegue gradual (canary/A-B), con el modelo anterior como *rollback*. Vigila fechas de retirada.

**Coste y optimización** ([optimizing for cost](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence), [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching))
- Orden recomendado: primero las "victorias gratis" (caché, higiene de tokens de entrada, bucles eficientes, batch) y después los compromisos (effort, modelo).
- **Prompt caching**: coincidencia exacta de prefijo en orden `tools → system → messages`. Hasta **4 breakpoints** explícitos o caché automática (top-level `cache_control`).
  - Escritura 5 min = 1,25× · escritura 1 h = 2× · lectura = 0,1× (0,05× en Opus/Sonnet 5.5; 0,025× en Fable 5.2/5.1).
  - Rentable tras 1 lectura (5 min) o 2 lecturas (1 h). Mínimo cacheable: 512 tokens en Opus/Sonnet/Haiku 5.5 (4 096 en Opus 4.6, Haiku 4.5…); por debajo, no cachea **y no da error**.
  - *Lookback* de 20 posiciones por breakpoint; la escritura solo ocurre **en** breakpoints.
  - **Single**: un breakpoint al final del prefijo estable. **Layered**: un breakpoint por "cadencia de cambio" (tools+system estáticos | documento por cliente | historial). **Rolling**: en chats/agentes, mover el breakpoint al último mensaje en cada turno (o caché automática).
  - Invalidadores silenciosos: timestamp en el system prompt, JSON con claves desordenadas, lista de tools que cambia, cambiar `tool_choice`, imágenes, thinking/effort.
  - Verifica con `usage.cache_read_input_tokens` / `cache_creation_input_tokens`.
- **Batch**: −50 % entrada y salida; se apila con la caché (usa TTL 1 h en batch).
- **Presupuestos**: `max_tokens` (tope duro por respuesta), *task budgets* (beta, `output_config.task_budget`, el modelo ve una cuenta atrás y se autorregula, mínimo 20 000), límites de gasto por workspace.
- Diagnóstico: si domina la **entrada** repetida → caché; si domina la **salida** → effort más bajo, respuestas más cortas, modelo más barato; si el trabajo **no es urgente** → batch; si el agente hace demasiados turnos → mejores tools/prompt, menos iteraciones.

## 3. Decisiones típicas en escenarios

- **Si** el system prompt + tools (8K tokens) se repiten en cada petición y luego hay un documento por cliente → breakpoint tras tools+system y otro tras el documento (muestra oficial 2).
- **Si** `cache_read_input_tokens` es siempre 0 → busca un invalidador (timestamp, orden de tools) o el prefijo está por debajo del mínimo.
- **Si** un clasificador de tickets procesa 2M/día y la latencia importa → Haiku 5.5 con effort bajo y salida estructurada; valida con evals.
- **Si** un agente de código no llega a la calidad con Sonnet 5.5 → Opus 5.5 con `high`/`xhigh`, o Fable 5.2 si las evals siguen cortas.
- **Si** el coste lo dominan los tokens de salida de razonamiento en tareas sencillas → bajar `effort` antes de cambiar de modelo.
- **Si** hay que reprocesar el histórico mensual → Batch API.
- **Si** sale un modelo nuevo → regresión con el golden set y canary antes de cambiar el ID fijado.
- **Si** el mismo prompt da salidas distintas y antes lo "arreglabas" con `temperature=0` → ya no es posible: ejemplos, formato estructurado, criterios explícitos y evals con varias muestras.

## 4. Trampas frecuentes

- Poner el breakpoint después de la pregunta del usuario (el prefijo es único en cada petición; nunca hay lecturas).
- Pensar que alargar el TTL arregla un prefijo que nunca coincide.
- Comparar coste por petición en vez de por tarea completada.
- Creer que `display: "omitted"` ahorra tokens de thinking (solo oculta el texto).
- Asumir que `max_tokens` alto penaliza el rate limit de salida (OTPM cuenta solo lo generado).
- Usar el precio de Haiku 5.5 sin mirar que sube por encima de 100K tokens de prompt.
- Cambiar de modelo para ahorrar y perder la caché (las cachés son por modelo).

## 5. Enlaces

- Modelos: https://platform.claude.com/docs/en/models/overview · Elegir modelo: https://platform.claude.com/docs/en/about-claude/models/choosing-a-model
- Precios: https://platform.claude.com/docs/en/about-claude/pricing
- Coste e inteligencia: https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Thinking: https://platform.claude.com/docs/en/build-with-claude/thinking · Effort: https://platform.claude.com/docs/en/build-with-claude/effort
- Token counting: https://platform.claude.com/docs/en/build-with-claude/token-counting · Latencia: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-latency
- Migraciones: https://platform.claude.com/docs/en/about-claude/models/migration-guide · Retiradas: https://platform.claude.com/docs/en/about-claude/model-deprecations

## 6. Autoevaluación

1. ¿Cuál es el effort por defecto en Opus 5.5 y en Sonnet 5.5?
2. Multiplicadores de escritura 5 min, escritura 1 h y lectura estándar de caché.
3. ¿Cuántos breakpoints explícitos admite una petición?
4. Un prefijo de 300 tokens en Opus 5.5 con `cache_control`: ¿qué pasa?
5. Coste de 1M tokens de entrada leídos de caché en Opus 5.5.

<details><summary>Respuestas</summary>

1. Opus 5.5: `medium`; Sonnet 5.5: `high`.
2. 1,25×, 2× y 0,1× (con excepciones: 0,05× Opus/Sonnet 5.5; 0,025× Fable 5.2/5.1).
3. Cuatro.
4. No se cachea (mínimo 512 tokens) y no da error; ambos contadores de caché salen a 0.
5. 0,20 USD (4 $ × 0,05).
</details>
