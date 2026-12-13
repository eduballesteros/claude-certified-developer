# Dominio 4 · Eval, Testing, and Debugging (10 %, sube desde 2,6 %) — 17 preguntas
DOMINIO = "d4"
TITULO = "Eval, Testing, and Debugging"

PREGUNTAS = [
(
"Quieres medir el \"tono empático\" de 20 000 respuestas de soporte cada semana. ¿Qué diseño de evaluación es más adecuado?",
[
"+LLM-as-judge con rúbrica explícita y salida restringida, calibrado contra unas 200 respuestas etiquetadas por humanos || Escala a volumen y la calibración da confianza en el juez.",
"-Revisión humana de las 20 000 respuestas || No escala.",
"-Exact match contra una respuesta ideal || El tono no tiene respuesta exacta.",
"-Contar palabras amables con una regex || Métrica superficial que no refleja empatía.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Tu LLM-judge aprueba el 95 % de las respuestas, pero los revisores humanos suspenden un 20 % de las que el juez aprobó. ¿Qué haces?",
[
"+Analizar la matriz de confusión juez-humano, reforzar la rúbrica con ejemplos de fallo y re-calibrar hasta un acuerdo aceptable || El juez tiene falsos aprobados; hay que alinearlo con el criterio humano.",
"-Cambiar el modelo generador || El problema está en la medición, no (todavía) en el generador.",
"-Aceptar el 95 % porque el juez es un LLM potente || Sin calibración la métrica no es fiable.",
"-Eliminar a los revisores humanos para evitar discrepancias || Pierdes la referencia de verdad.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Un clasificador asigna una de 12 categorías a cada ticket y tienes 5 000 tickets etiquetados. ¿Cómo calificas mejor las salidas?",
[
"+Calificación por código: comparación exacta con la etiqueta y métricas como accuracy/F1 por categoría || La respuesta es verificable; código es rápido, barato y reproducible.",
"-LLM-as-judge con escala de 1 a 5 || Añade coste y ruido cuando hay respuesta exacta.",
"-Revisión humana de todos los tickets || Innecesaria con etiquetas.",
"-Similitud coseno del texto || No aplica a etiquetas discretas.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"¿Qué DOS prácticas mejoran la fiabilidad de un LLM-as-judge? (Elige 2)",
[
"+Usar un modelo distinto del que genera la salida evaluada || Reduce sesgos de autopreferencia.",
"+Pedir razonamiento antes del veredicto y quedarse solo con el veredicto estructurado || Mejora la calidad del juicio y facilita el parseo.",
"-Pedir una puntuación libre sin rúbrica || Inconsistente.",
"-Usar siempre el orden fijo (respuesta A primero) en comparaciones por pares || Introduce sesgo de posición.",
"-Ajustar el juez sobre el mismo conjunto con el que reportas la métrica final || Sobreajusta la medición.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"El equipo quiere un golden set para el bot de reclamaciones. ¿Qué composición es la mejor?",
[
"+Casos representativos del tráfico real más casos límite (vacíos, muy largos, ambiguos, hostiles) y bugs reales pasados, revisados por humanos y versionados || Cubre la distribución y protege contra regresiones conocidas.",
"-Solo los 20 casos que ya funcionan bien || No detecta fallos.",
"-Casos sintéticos generados sin revisión || Pueden no reflejar la realidad ni tener respuestas correctas.",
"-Solo casos adversarios || No mide el rendimiento normal.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Un criterio de éxito dice: \"el modelo debe clasificar bien el sentimiento\". ¿Cómo lo reescribirías según las buenas prácticas?",
[
"+\"F1 ≥ 0,85 en un conjunto de 10 000 publicaciones etiquetadas, con menos del 2 % de clasificaciones opuestas (positivo↔negativo)\" || Específico y medible.",
"-\"El modelo debe ser muy preciso\" || Vago.",
"-\"Debe acertar siempre\" || No alcanzable ni medible de forma útil.",
"-\"Debe gustar a los usuarios\" || Sin métrica ni umbral.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"En la traza de un agente de soporte, el cliente pregunta por su pedido; la tool `obtener_pedido` estaba disponible, pero el modelo respondió \"no tengo acceso a esa información\" sin llamarla. ¿Qué modo de fallo es y qué lo corrige?",
[
"+*Under-acting*; mejorar la descripción de la tool (cuándo usarla) e indicar que use las tools antes de responder || El modelo no actuó pese a tener la capacidad.",
"-Alucinación; añadir citas || No inventó datos.",
"-Rechazo por seguridad; usar fallback de modelo || No hay `refusal`.",
"-Rate limit; reintentar || No hay error.",
],
"https://www.anthropic.com/research/writing-tools-for-agents",
),
(
"Un usuario reporta que el bot \"olvidó\" la dirección que dio al principio. En los logs ves que tu código solo envía los 4 últimos mensajes para ahorrar. ¿Dónde está el fallo?",
[
"+En la capa de integración: el historial truncado nunca llegó al modelo || El modelo no puede usar lo que no recibe.",
"-En el modelo, que tiene mala memoria || La API es sin estado; depende de lo que envías.",
"-En la ventana de contexto, que es demasiado pequeña || 4 mensajes caben de sobra.",
"-En el prompt caching || La caché no elimina mensajes.",
],
"https://platform.claude.com/docs/en/build-with-claude/context-windows",
),
(
"Un asistente de RAG afirma una cláusula falsa. Revisando la traza, el pasaje correcto ni siquiera estaba entre los documentos recuperados. ¿Qué arreglo ataca la causa?",
[
"+Mejorar la recuperación (consulta, indexado, chunking, top-k) y añadir \"no encontrado\" para cuando falte el dato || El modelo respondió sin el pasaje correcto; la causa está en el retriever.",
"-Cambiar a un modelo más grande || No puede leer un pasaje que no recibió.",
"-Añadir solo \"no inventes\" al prompt || Ayuda, pero no arregla la recuperación.",
"-Subir `max_tokens` || Irrelevante.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations",
),
(
"El 3 % de las salidas JSON vienen incompletas. El equipo añade reintentos automáticos y el problema persiste. ¿Qué deberían haber mirado primero?",
[
"+El `stop_reason`: si es `max_tokens`, el truncado es determinista y hay que subir el límite o acortar la salida || Reintentar no cambia un límite insuficiente.",
"-La latencia de red || No trunca contenido sin error.",
"-La versión del SDK || No es la causa típica.",
"-El rate limit || Daría 429.",
],
"https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons",
),
(
"Ejecutas la misma eval dos veces sin cambios y la tasa de aciertos pasa del 82 % al 86 %. ¿Cómo debes interpretar y diseñar las evals?",
[
"+La salida no es determinista: usa varias muestras por caso, informa tasas con su variación y no tomes decisiones por diferencias dentro del ruido || Distingue ruido de regresión real.",
"-Hay un bug en la API; repórtalo || Es variación esperable.",
"-Usa `temperature=0` para fijarlo || El parámetro ya no existe.",
"-Quédate con la mejor ejecución || Sesga el resultado.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency",
),
(
"Quieres asegurar que un agente nunca llama a `emitir_reembolso` sin confirmación previa del cliente. ¿Qué tipo de check de evaluación es más adecuado?",
[
"+Un *behavioral check* sobre la traza: verificar que antes de cada `emitir_reembolso` hay un turno de confirmación || El invariante se refiere a acciones, no solo al texto final.",
"-Comparar el texto final con una respuesta ideal || No ve las acciones.",
"-ROUGE-L contra respuestas humanas || No mide el invariante.",
"-Medir la latencia media || Irrelevante.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Integras evals en CI para un repositorio de prompts. ¿Qué DOS prácticas son adecuadas? (Elige 2)",
[
"+Bloquear el merge si una métrica clave cae por debajo de un umbral respecto a la línea base || Convierte la regresión en una puerta automática.",
"+Lanzar las suites grandes y no urgentes con Batch API para reducir coste || Batch cuesta la mitad y no necesita tiempo real.",
"-Ejecutar solo los casos que tocan las líneas cambiadas del prompt || Un prompt afecta a todos los casos.",
"-Ejecutar las evals solo una vez al trimestre || Las regresiones se detectarían tarde.",
"-Que el juez sea el mismo prompt del sistema evaluado || Sesgo y falta de independencia.",
],
"https://platform.claude.com/docs/en/build-with-claude/batch-processing",
),
(
"El bot responde a la misma pregunta con formatos distintos (a veces tabla, a veces lista). ¿Qué modo de fallo es y cuál es la recuperación adecuada?",
[
"+Inconsistencia/deriva de formato; especificar el formato con ejemplos o salida estructurada y medirlo con varias muestras || Ataca la ambigüedad que causa la variación.",
"-Alucinación; añadir citas || No es un problema de veracidad.",
"-Pérdida de contexto; compactar || No hay contexto perdido.",
"-Rechazo; reformular la petición de seguridad || No hay rechazo.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency",
),
(
"Tras un cambio de prompt, la tasa de rechazos (`stop_reason: \"refusal\"`) sube del 0,1 % al 4 % en consultas médicas legítimas. ¿Qué haces?",
[
"+Revisar `stop_details` de los casos, identificar qué parte del nuevo prompt hace parecer dañinas las peticiones, aclarar el contexto legítimo y añadir esos casos a la regresión || Corrige la causa y protege contra recaídas.",
"-Reintentar automáticamente cada rechazo hasta que pase || No ataca la causa y puede ser inútil.",
"-Ocultar los rechazos al usuario con un mensaje genérico || Esconde el problema.",
"-Subir `max_tokens` || Irrelevante.",
],
"https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback",
),
(
"Un endpoint que usa streaming muestra respuestas con palabras pegadas o duplicadas, pero la respuesta en el panel de la consola es correcta. ¿Dónde buscas el fallo?",
[
"+En la integración: la acumulación de `text_delta`/eventos en tu cliente || El modelo devolvió bien el texto; lo procesa mal tu código.",
"-En el modelo, que tokeniza mal || La consola muestra la respuesta correcta.",
"-En el prompt; pedir más claridad || No es un problema de contenido.",
"-En los rate limits || No producen texto corrupto.",
],
"https://platform.claude.com/docs/en/build-with-claude/streaming",
),
(
"Ajustas durante semanas el prompt mirando un conjunto de 300 casos y reportas un 96 % de acierto en esos mismos casos. En producción baja al 85 %. ¿Qué falló en el diseño de la evaluación?",
[
"+Sobreajuste: hay que separar un conjunto de desarrollo y otro de validación/test que no se use para ajustar || La métrica sobre los datos de ajuste es optimista.",
"-El modelo empeoró en producción || Más probable es el sobreajuste.",
"-300 casos son demasiados || El problema no es el tamaño sino la separación.",
"-Faltó subir el effort en producción || No explica la brecha de medición.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
]
