# Dominio 6 · Prompt and Context Engineering (15 %)

> Unas 9 preguntas puntuables. Subáreas oficiales: *Context Management for Long-Running Sessions* · *Prompt Revision* ·
> *Structured Output and Defensive Parsing* · *Grounding and Source Citation*.

## 1. Qué evalúa

Arreglar la deriva y el "inflado" de contexto en sesiones o agentes largos; revisar un prompt para cerrar una brecha que han
destapado las evals de regresión (y que no vuelva a abrirse); proteger el código que consume la salida con salida estructurada,
validación y parseo defensivo; y construir peticiones que respondan **solo** con los documentos aportados, citen la fuente y digan
"no encontrado" cuando no esté la respuesta, eligiendo entre meter todo el corpus en contexto o recuperar pasajes (RAG).

## 2. Conceptos clave

**Revisión de prompts** ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices))
- Claridad y especificidad: di qué quieres, para quién, con qué formato y qué hacer en los casos límite. Explica el *porqué* de una regla.
- **System vs user**: el system prompt fija rol, reglas estables y políticas del operador; el turno user lleva la tarea y los datos variables. Lo estable arriba también ayuda a la caché.
- Ejemplos: *zero-shot* (solo instrucciones), *one/single-shot*, *multi-shot* (3–5 ejemplos variados, en etiquetas `<example>`); los ejemplos pesan mucho: si todos se parecen, el modelo copiará su forma.
- Etiquetas XML para separar instrucciones, documentos y datos (`<documents>`, `<user_input>`).
- Restricciones de salida: longitud, formato, campos obligatorios; mejor en positivo ("responde en 3 viñetas") que solo prohibiciones.
- Saneado de la entrada: escapar/encapsular datos del usuario, normalizar, quitar instrucciones incrustadas, limitar longitud.
- **Ciclo**: eval de regresión falla → hipótesis → cambio mínimo en el prompt → re-ejecutar toda la suite (no solo el caso) → añadir el caso al *golden set* para que la brecha "siga cerrada".
- Modelos recientes siguen instrucciones de forma más literal: prompts antiguos muy enfáticos ("CRÍTICO", "SIEMPRE") pueden sobre-activar comportamientos; ajusta el tono.

**Gestión de contexto en sesiones largas** ([Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), [Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction), [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing))
- Ventana de 1M tokens en los modelos actuales, pero **más contexto ≠ mejor**: el ruido degrada la atención (*context rot*) y encarece.
- **Compactación** (beta `compact-2026-01-12`): el servidor resume el historial antiguo al acercarse a un umbral (por defecto 150K). Hay que reenviar `response.content` completo (incluidos los bloques de compactación).
- **Context editing** (beta `context-management-2025-06-27`): `clear_tool_uses_20250919` borra resultados de tools antiguos; `clear_thinking_20251015` borra bloques de thinking. Limpia, no resume.
- **Poda de salida de tools** en tu propio código: devuelve solo lo necesario (ver D8, *response shaping*).
- **Aislamiento con subagentes**: el trabajo de lectura masiva va a un subagente; al orquestador solo vuelve un resumen.
- **Sesión nueva**: cuando la tarea cambia de tema, el contexto está contaminado por intentos fallidos o tras compactar varias veces → empieza de cero con un resumen/handoff escrito.
- En Claude Code: `/compact`, `/clear`, subagentes, CLAUDE.md conciso (<200 líneas).

**Salida estructurada y parseo defensivo** ([Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs))
- `output_config: {"format": {"type": "json_schema", "schema": {...}}}` → la respuesta cumple el esquema (decodificación restringida). `output_format` está obsoleto.
- `strict: true` en una tool → los `input` de `tool_use` validan contra su esquema.
- Requisitos: `additionalProperties: false` en todos los objetos y todas las propiedades en `required`. No soporta esquemas recursivos, `oneOf` (usa `anyOf`), `not`. Los SDK trasladan restricciones no soportadas (`minimum`, `maxLength`) a la descripción y **validan contra el esquema original**.
- La primera petición con un esquema nuevo compila una gramática (más latencia); se cachea 24 h desde el último uso. Cambiar el esquema invalida la caché de prompt de esa conversación.
- Incompatible con *citations* (400). Prefill ya no existe en modelos actuales.
- Aun con esquema: **comprueba `stop_reason`** (`max_tokens` → JSON truncado; `refusal` → no hay JSON) y valida reglas de negocio (rangos, coherencia) en tu código. Para respuestas en texto libre: extrae entre etiquetas, `json.loads` en `try`, valida con Pydantic, reintenta con el error si falla.
- Python: `client.messages.parse(..., output_format=ModeloPydantic)` → `parsed_output`. Java: `.outputConfig(MiRecord.class)`.

**Grounding y citas** ([Citations](https://platform.claude.com/docs/en/build-with-claude/citations), [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations), [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results))
- Pasa los documentos como bloques `document` con `citations: {"enabled": true}` (en todos o en ninguno). La respuesta se divide en bloques `text` con `citations` (`char_location`, `page_location`, `content_block_location`) y `cited_text`.
- Para resultados de tu RAG: bloques `search_result` (fuente + título + contenido) con citas.
- Instrucciones de grounding: "responde solo con los documentos; si no está, responde exactamente `NO_ENCONTRADO`"; permite explícitamente decir "no lo sé"; pide extraer citas literales antes de responder.
- **Contexto completo vs recuperación**: corpus pequeño y estable → todo en contexto + caché (simple, mejor recall). Corpus grande, que cambia a menudo o caro de enviar → RAG (recuperar pasajes relevantes), con fecha/frescura en metadatos.
- Documentos largos arriba, pregunta al final; envuelve cada documento con `<document>` + `<source>`.

## 3. Decisiones típicas en escenarios

- **Si** el agente "olvida" instrucciones tras horas de trabajo y el contexto está lleno de logs de tools → context editing/poda de resultados + compactación; o subagentes para el trabajo ruidoso.
- **Si** el agente se ha contaminado con varios intentos fallidos sobre otro tema → sesión nueva con resumen, no seguir compactando.
- **Si** la eval de regresión muestra que el modelo añade texto antes del JSON → salida estructurada (`output_config.format`), no "por favor solo JSON".
- **Si** el formato deriva en el 5 % de casos → 3–5 ejemplos variados + restricción explícita + caso añadido al golden set.
- **Si** el código cae con `KeyError` cuando la respuesta viene cortada → comprobar `stop_reason == "max_tokens"` antes de parsear y validar con esquema.
- **Si** la respuesta debe citar la página del PDF → `document` PDF con citations activadas (`page_location`).
- **Si** el bot inventa políticas que no están en el manual → instrucción de grounding + "NO_ENCONTRADO" + citas obligatorias + eval de *faithfulness*.
- **Si** el corpus son 300 páginas que cambian una vez al mes y hay mucho tráfico → en contexto con caché de 1 h; **si** son 2 millones de documentos que cambian a diario → RAG.
- **Si** necesitas citas **y** JSON → no puedes usar ambas a la vez: pide citas en texto y estructura en una segunda pasada, o pide los IDs de fuente como campo del esquema.

## 4. Trampas frecuentes

- Arreglar un caso concreto en el prompt y no re-ejecutar toda la suite (regresiones en otros casos).
- Meter los datos del usuario dentro del system prompt (mezcla canales de confianza y rompe la caché).
- Creer que la salida estructurada valida la lógica de negocio.
- Activar citations en solo algunos documentos (deben ir todos o ninguno).
- Pensar que una ventana de 1M hace innecesaria la gestión de contexto.
- Extraer solo el texto de `response.content` y reenviarlo en compactación (pierdes los bloques de compactación).
- Usar `oneOf` o esquemas recursivos en `output_config.format`.

## 5. Enlaces

- Prompt engineering (visión general): https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- Best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs · Strict tools: https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use
- Citations: https://platform.claude.com/docs/en/build-with-claude/citations · Search results: https://platform.claude.com/docs/en/build-with-claude/search-results
- Reduce hallucinations: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations · Consistency: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency
- Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction · Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Context engineering: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

## 6. Autoevaluación

1. Diferencia entre compactación y context editing.
2. Dos requisitos de esquema para `output_config.format`.
3. ¿Por qué hay que mirar `stop_reason` aunque uses salida estructurada?
4. Corpus de 40 páginas, estable, consultado miles de veces al día: ¿contexto completo o RAG?
5. ¿Qué tres elementos pide la guía oficial para el grounding?

<details><summary>Respuestas</summary>

1. La compactación resume el historial antiguo; context editing elimina resultados de tools o bloques de thinking antiguos sin resumir.
2. `additionalProperties: false` en cada objeto y todas las propiedades en `required` (además: sin recursión, sin `oneOf`).
3. Con `max_tokens` el JSON puede quedar truncado y con `refusal` no hay salida válida.
4. Contexto completo con prompt caching.
5. Responder basándose en los documentos, citar la fuente y devolver "no encontrado" cuando no esté.
</details>
