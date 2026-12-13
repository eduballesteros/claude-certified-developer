# Plan de estudio · del 12 al 30 de diciembre (≈ 45 h)

> **Teoría desde cero:** [`teoria/teoria.html`](teoria/teoria.html) (cada tarea del [roadmap](roadmap.html) enlaza sus secciones). **Labs:** los de Java (`labs/java`). **Seguimiento:** `ESTADO.md`.

Examen el **miércoles 30 de diciembre**. Hay 17 días de estudio (del sábado 12 al lunes 28) y el martes 29 queda para repasar.
Sale a unas **2,6 h al día** de media. El reparto por días de abajo deja menos carga el 25 y el 28.
Las fechas de los tramos son las mismas que calcula el [roadmap](https://claude.ai/artifact/E4NKtFjvDb8H4kRBiTHSZs) (`roadmap.html`).
Si te retrasas, el roadmap recalcula el ritmo necesario. Lo que se queda fuera de un tramo pasa al siguiente.

## Reparto de horas

Base: 36 h repartidas en proporción al peso oficial de cada dominio. Encima, **+2 h para Eval** y **+2 h para Claude Code**,
los dos dominios que más suben respecto a la guía anterior (2,6 % → 10 % y 3,1 % → 8 %) y donde el material antiguo se queda corto.
Y 5 h de simulacros y repaso.

| Dominio (numeración de la guía) | Peso | Horas proporcionales | Extra | Total |
|---|---|---|---|---|
| D2 · Applications and Integration | 20 % | 7 | — | **7** |
| D1 · Agents and Workflows | 17 % | 6 | — | **6** |
| D6 · Prompt and Context Engineering | 15 % | 5,5 | — | **5,5** |
| D5 · Model Selection and Optimization | 12 % | 4,5 | — | **4,5** |
| D4 · Eval, Testing, and Debugging | 10 % | 3,5 | +2 | **5,5** |
| D8 · Tools and MCP | 10 % | 3,5 | — | **3,5** |
| D3 · Claude Code | 8 % | 3 | +2 | **5** |
| D7 · Security and Safety | 8 % | 3 | — | **3** |
| Simulacros y repaso | — | — | — | **5** |
| **Total** | | | | **45** |

En cada dominio, la regla es: **1/3 leer** (`dominios/dX`, chuleta y 2–3 enlaces clave), **1/3 practicar** (lab), **1/3 preguntas** (banco + flashcards + autoevaluación).

Todos los días: **10 min de flashcards** en Anki antes de empezar.

Los labs están en Python (`labs/python`) y en Java (`labs/java`, los mismos 9). Hazlos en Java si te resulta más cómodo, pero lee también el de Python: el examen usa Python y TypeScript en sus ejemplos.

## Tramo 1 · Fundamentos de la API · 12–15 dic (10 h)

| Día | Tiempo | Qué hacer |
|---|---|---|
| Sáb 12 | 3 h | Leer la guía oficial (`fuentes/guia-examen-es.md`, sobre todo §5 temario y §7 muestras; el PDF original manda). Crear venv, credenciales de un workspace de **desarrollo** con límite de gasto bajo, importar flashcards en Anki. Empezar D2: `dominios/d2…` + `chuletas/api-parametros.md`. |
| Dom 13 | 2,5 h | Labs **01** (streaming, stop reasons) y **05** (batch, emparejar por `custom_id`). |
| Lun 14 | 2,5 h | Docs de D2: streaming, errors, rate-limits, batch. Preguntas Q019–Q040 y autoevaluación de D2. |
| Mar 15 | 2 h | D5 (1.ª parte): modelos, precios, effort y thinking con `chuletas/modelos-y-precios.md`. |

**Para pasar al tramo 2:** al menos 17 aciertos de 22 en Q019–Q040, y saber explicar sin mirar el orden de eventos SSE y qué errores no se reintentan.

## Tramo 2 · Agentes, tools y coste · 16–19 dic (12 h)

| Día | Tiempo | Qué hacer |
|---|---|---|
| Mié 16 | 3,5 h | D1: `dominios/d1…` y *Building effective agents* entero. Lab **02** (bucle de tool use, `is_error`, límite de iteraciones). |
| Jue 17 | 2,5 h | Lab **09** (Agent SDK + hooks; necesita la CLI de Claude Code). Preguntas Q001–Q018. |
| Vie 18 | 2,5 h | D8: `dominios/d8…` + `chuletas/tool-use-mcp.md`. Ojo a los cambios de MCP 2026-07-28 (sin estado; sampling/roots deprecados). Lab **06** (servidor MCP) conectado a Claude Code. |
| Sáb 19 | 3,5 h | Preguntas Q122–Q136. D5 (2.ª parte): `chuletas/prompt-caching-batch.md` y Lab **04** (caching en capas) con los 5 retos del README. Preguntas Q074–Q089. |

**Para pasar al tramo 3:** ante un escenario, saber elegir entre workflow, agente, Agent SDK o Managed Agents, y saber colocar breakpoints de caché en capas.

## Tramo 3 · Prompting, contexto y evaluación · 20–23 dic (11 h)

| Día | Tiempo | Qué hacer |
|---|---|---|
| Dom 20 | 3,5 h | D6: `dominios/d6…`, *prompting best practices* y *citations*. Lab **03** (salida estructurada con `messages.parse` + validación de negocio). |
| Lun 21 | 2 h | Preguntas Q090–Q106 y autoevaluación de D6. |
| Mar 22 | 3 h | D4: `dominios/d4…` (**el dominio que más sube**), *develop tests* y la sección de evals del cookbook. Preguntas Q057–Q073. |
| Mié 23 | 2,5 h | Lab **07** completo, incluido el reto de calibrar el juez con 10 etiquetas propias. |

**Para pasar al tramo 4:** saber calibrar un LLM-judge paso a paso, y leyendo una traza, saber si el fallo es de la integración o del modelo.

## Tramo 4 · Claude Code, seguridad y simulacros · 24–28 dic (12 h)

| Día | Tiempo | Qué hacer |
|---|---|---|
| Jue 24 | 2,5 h | D3: `dominios/d3…` + `chuletas/claude-code.md`. Lab **08**: primero `test_hook.py` y luego el hook dentro de una sesión real de Claude Code. |
| Vie 25 | 1,5 h | Práctica libre en Claude Code: crear una skill, un subagente, una rule con `paths`, y un `claude -p --output-format json --json-schema` en un script. Si te sobra tiempo, el curso *Claude Code in Action*. |
| Sáb 26 | 4 h | Preguntas Q041–Q056. D7: `dominios/d7…`, la página de jailbreaks y prompt injection, y repaso del lab 08 (deny + hook fail-closed). Preguntas Q107–Q121. |
| Dom 27 | 3 h | **Simulacro 1** (`preguntas/simulacro-1.md`, 100 min cronometrados). Corrígelo y apunta los fallos por dominio. Después, 1 h de repaso dirigido con las *Trampas frecuentes* de los dominios en los que más fallaste. |
| Lun 28 | 1 h+ | **Simulacro 2**: `python preguntas/simulacro.py 2` (otra semilla). |

**Para presentarte:** los dos simulacros por encima del 80 % y ningún dominio por debajo del 60 %.

## Martes 29 · Víspera

- Repasa solo flashcards y las tres preguntas de muestra de la guía (y por qué fallan los distractores).
- Comprueba requisitos de OnVUE/centro, identificación y política de reprogramación en la Partner Academy.
- Vuelve a mirar `chuletas/modelos-y-precios.md` contra la página de modelos por si algo ha cambiado.

## Cómo estudiar las preguntas

1. Lee el escenario y busca **la restricción que decide** (latencia, auditoría, "nunca", coste, volumen, quién mantiene).
2. Descarta opciones que tratan el **síntoma** (reintentar, mayúsculas en el prompt, subir límites) cuando la pregunta apunta a la **causa**.
3. Si la palabra clave es "siempre/nunca/garantizar" → respuesta **determinista** (hook, permiso, esquema), no de prompt.
4. En las "Elige 2", cada opción correcta debe ser cierta **por sí sola**.
