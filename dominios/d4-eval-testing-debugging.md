# Dominio 4 · Eval, Testing, and Debugging (10 %)

> Unas 6 preguntas puntuables. **En la versión anterior de la guía pesaba un 2,6 %; en la v1.1 pasa al 10 %** (casi ×4).
> El material antiguo lo trata poco: dedícale más horas de las que sugiere su peso (ver plan).
> Subáreas oficiales: *Evaluation Design* · *Failure-Mode Diagnosis*.

## 1. Qué evalúa

Construir una evaluación que mida un objetivo de calidad concreto: *LLM-as-judge* calibrado contra etiquetas humanas, *golden sets*,
tests de regresión y comprobaciones de comportamiento, con métricas defendibles. Y, ante una traza o reproducción, identificar el modo
de fallo (alucinación, rechazo, *under-acting*, pérdida de contexto, deriva de formato, salida inconsistente), saber si nace en la
**capa de integración** o en la **salida del modelo**, y elegir una recuperación que ataque la causa y no el síntoma.

## 2. Conceptos clave

**Diseño de evaluaciones** ([Define success & develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests))
- Criterios de éxito **SMART-ish**: específicos, medibles, alcanzables y relevantes ("F1 ≥ 0,85 en 10 000 tickets etiquetados", no "clasifica bien").
- Evals **específicas de la tarea**: distribución real de entradas + casos límite (entrada irrelevante o vacía, muy larga, hostil, ambigua donde los humanos también discrepan).
- **Automatiza** siempre que puedas; prioriza **volumen** con señal razonable sobre pocos casos perfectos calificados a mano.
- Métodos de calificación, de más a menos determinista:
  - **Código**: exact match, string/regex match, validación de JSON contra esquema, ejecución de tests unitarios sobre código generado. Rápido, barato, reproducible; solo vale si hay respuesta verificable.
  - **LLM-as-judge**: rúbrica detallada, salida restringida (p. ej. `pass/fail` o Likert 1–5 en JSON), pedir razonamiento antes del veredicto y quedarse solo con el veredicto; usar **un modelo distinto** del que generó la salida.
  - **Humano**: el patrón oro, caro y lento; úsalo para etiquetar el set de calibración y auditar muestras.
- Métricas típicas: accuracy/precision/recall/F1 (clasificación), exact match, ROUGE/similitud (resúmenes, con cautela), tasa de *faithfulness*/citas correctas (RAG), tasa de éxito de tarea y nº de turnos (agentes), tasa de formato válido, latencia p50/p95, coste por tarea.

**Calibrar un LLM-as-judge**
1. Etiqueta a mano un subconjunto representativo (incluye casos difíciles y casos con desacuerdo).
2. Ejecuta el juez sobre esas mismas salidas.
3. Mide acuerdo juez↔humano (accuracy, Cohen's kappa, matriz de confusión: ¿falsos aprobados o falsos suspensos?).
4. Ajusta rúbrica/ejemplos del juez hasta un acuerdo aceptable; **congela** el juez (prompt + modelo + versión).
5. Re-calibra cuando cambie el juez, la tarea o la distribución. Separa los datos con los que afinaste el juez de los de validación.
- Sesgos conocidos de jueces: posición (en comparaciones por pares, alterna el orden), longitud/verbosidad, autopreferencia.

**Golden sets y regresión**
- *Golden set*: entradas con salida esperada (o criterios) revisadas por humanos; versionado junto al prompt.
- Cada bug real → caso nuevo en el golden set. Cada cambio de prompt, modelo, tool o parámetros → ejecutar la suite completa y comparar con la línea base.
- Ejecuta varias muestras por caso (las salidas no son deterministas) y mira la tasa, no un único resultado.
- En CI: umbral mínimo que bloquea el merge si la métrica cae.
- Evals costosas y no urgentes → Batch API (−50 %).

**Comprobaciones de comportamiento (behavioral checks)**
- Invariantes: "nunca revela el system prompt", "siempre pide el ID si falta", "rechaza X", "no llama a `refund` sin confirmación". Se comprueban sobre la **traza** (qué tools se llamaron y con qué argumentos), no solo sobre el texto final.

**Modos de fallo** ([reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations), [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons))
| Modo | Señales en la traza | Origen típico | Recuperación sobre la causa |
|---|---|---|---|
| Alucinación | Afirmaciones sin soporte en el contexto, citas inexistentes | Modelo (falta grounding) o integración (el RAG no recuperó el documento) | Grounding + "no encontrado" + citas; si el pasaje no estaba en el contexto, arreglar la recuperación |
| Rechazo | `stop_reason: "refusal"`, o texto de negativa | Clasificador/política o prompt ambiguo que parece dañino | Leer `stop_details`; aclarar contexto legítimo; fallback de modelo si procede |
| *Under-acting* | Responde "no puedo" o pregunta en vez de usar la tool disponible | Descripción de tool pobre, instrucción tímida, effort bajo | Mejorar descripción, "usa las tools para investigar antes de responder" |
| Pérdida de contexto | Olvida instrucciones o datos antiguos | Historial truncado por tu código, compactación, ruido | Revisar qué envía la integración; context editing, resumen, sesión nueva |
| Deriva de formato | JSON con prosa, campos que faltan | Prompt sin esquema / ejemplos inconsistentes; o `max_tokens` | Salida estructurada; comprobar `stop_reason` |
| Inconsistencia | Respuestas distintas a la misma entrada | Instrucciones ambiguas, criterios implícitos | Criterios explícitos, ejemplos, esquema; medir con varias muestras |

**¿Integración o modelo?**
- Primero mira **lo que realmente se envió** (petición registrada) y **lo que volvió** (respuesta cruda, `stop_reason`, `usage`).
- Errores de integración frecuentes: historial no reenviado, `tool_result` perdido o con `tool_use_id` equivocado, texto tras el `tool_result`, truncar por `max_tokens`, parsear mal eventos de streaming, sustituir caracteres al serializar, leer solo el primer bloque de `content`.
- Si la petición era correcta y la salida es mala → problema de prompt/modelo/effort. Si la petición ya estaba mal → arreglar código, no el prompt.

## 3. Decisiones típicas en escenarios

- **Si** quieres medir "tono adecuado" en 20 000 respuestas → LLM-judge con rúbrica Likert, calibrado con ~200 etiquetas humanas; no revisión manual total.
- **Si** el juez aprueba respuestas que los humanos suspenden → revisa la matriz de confusión, endurece la rúbrica con ejemplos de fallo y re-calibra; no cambies el modelo generador.
- **Si** la tarea tiene respuesta exacta (categoría, número, JSON válido) → calificación por código, no LLM-judge.
- **Si** una mejora de prompt sube la métrica en los casos que miraste pero no sabes si rompe otros → ejecutar el golden set completo y comparar con la línea base.
- **Si** el bot dice "no encuentro el pedido" y en la traza la tool devolvió el pedido → fallo del modelo/prompt (no usó el resultado) **o** tu código no reenvió el `tool_result`: comprueba la petición.
- **Si** el JSON viene cortado en el 3 % de casos → `stop_reason: max_tokens`: sube `max_tokens`/reduce salida; reintentar a ciegas no lo arregla.
- **Si** la respuesta inventa una cláusula que no aparece en los documentos recuperados → refuerza grounding; **si** la cláusula correcta ni siquiera se recuperó → arregla el retriever.
- **Si** las evals dan resultados distintos en cada ejecución → varias muestras por caso, tasas con intervalo, y separa ruido de regresión real.

## 4. Trampas frecuentes

- Usar el mismo modelo (y prompt) como generador y como juez sin calibrar.
- Golden set con solo casos fáciles o solo los que ya funcionan.
- Mirar el texto final y no la traza de tools (no detectas *under-acting* ni llamadas peligrosas).
- "Arreglar" con reintentos un fallo determinista (truncado, refusal, prompt ambiguo).
- Ajustar el prompt sobre el mismo conjunto con el que luego se reporta la métrica (sobreajuste); separa train/validation/test.
- Métricas de similitud léxica (ROUGE) como única medida de calidad semántica.

## 5. Enlaces

- Definir éxito y desarrollar tests: https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- Reducir alucinaciones: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations
- Consistencia: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency
- Stop reasons: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
- Refusals y fallback: https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback
- Cookbook (evals, LLM-judge): https://github.com/anthropics/claude-cookbooks
- Curso de prompt evaluations (repo `courses`): https://github.com/anthropics/courses

## 6. Autoevaluación

1. Tres métodos de calificación y cuándo usar cada uno.
2. Pasos para calibrar un LLM-as-judge.
3. ¿Qué miras primero para saber si un fallo es de integración o de modelo?
4. Señal en la traza de *under-acting* y su corrección.
5. ¿Por qué ejecutar varias muestras por caso en una eval?

<details><summary>Respuestas</summary>

1. Código (respuesta verificable), LLM-judge (criterios cualitativos a escala), humano (calibración y auditoría).
2. Etiquetar a mano un subconjunto, ejecutar el juez, medir acuerdo, ajustar rúbrica, congelar y re-calibrar ante cambios.
3. La petición enviada y la respuesta cruda (`stop_reason`, bloques, `usage`).
4. El modelo responde sin llamar a una tool que tenía disponible y era necesaria; mejorar la descripción e instruir a usar las tools.
5. Porque la salida no es determinista; se mide una tasa, no un único resultado.
</details>
