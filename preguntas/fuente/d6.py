# Dominio 6 · Prompt and Context Engineering (15 %) — 17 preguntas
DOMINIO = "d6"
TITULO = "Prompt and Context Engineering"

PREGUNTAS = [
(
"Un bot de RAG sobre el manual del empleado inventa políticas que no aparecen en los documentos recuperados. ¿Qué DOS cambios del prompt/petición son los más eficaces? (Elige 2)",
[
"+Instruir que responda solo con los documentos y devuelva exactamente \"NO_ENCONTRADO\" si no está la respuesta || Da al modelo una salida legítima cuando falta información.",
"+Activar citations en los documentos para que cada afirmación apunte a su fuente || Facilita verificar y reduce afirmaciones sin soporte.",
"-Pedir respuestas más largas y detalladas || Aumenta la superficie para inventar.",
"-Mover los documentos al final del system prompt sin etiquetas || No añade grounding y mezcla canales.",
"-Aumentar el effort a `max` siempre || Puede ayudar a razonar, pero no sustituye al grounding.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations",
),
(
"Una eval de regresión detecta que tras un cambio de prompt el modelo añade una frase de cortesía antes del JSON en el 7 % de los casos. ¿Qué solución es la más robusta?",
[
"+Usar salida estructurada con JSON Schema (`output_config.format`) || Garantiza la forma de la salida.",
"-Añadir \"NO escribas nada antes del JSON\" en mayúsculas || Reduce, no garantiza.",
"-Prefill del assistant con `{` || Devuelve 400 en los modelos actuales.",
"-Bajar `max_tokens` para que no le dé tiempo a escribir la frase || Truncaría el JSON.",
],
"https://platform.claude.com/docs/en/build-with-claude/structured-outputs",
),
(
"Arreglas en el prompt un caso fallido del golden set y el caso pasa. ¿Qué paso falta para que la brecha \"siga cerrada\" sin romper otras cosas?",
[
"+Ejecutar la suite completa contra la línea base y añadir el caso al golden set permanente || Así detectas regresiones y evitas que la brecha vuelva.",
"-Desplegar inmediatamente porque el caso pasa || Puede haber regresiones en otros casos.",
"-Quitar el caso del golden set ya que está resuelto || Perderías la protección frente a regresiones futuras.",
"-Probar el caso 3 veces más a mano || Insuficiente y no cubre el resto.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Tu esquema de `output_config.format` usa `oneOf` y un tipo recursivo para un árbol de categorías, y la petición devuelve error. ¿Qué es correcto?",
[
"+Las salidas estructuradas no admiten esquemas recursivos ni `oneOf`; usa `anyOf` y aplana la estructura (p. ej. lista con `parent_id`) || Son limitaciones documentadas del JSON Schema soportado.",
"-Hay que añadir `strict: true` al esquema || `strict` aplica a tools, no resuelve las limitaciones.",
"-Basta con quitar `additionalProperties: false` || Es obligatorio, no la causa.",
"-Solo funciona con Haiku || No depende del modelo.",
],
"https://platform.claude.com/docs/en/build-with-claude/structured-outputs",
),
(
"Usas salida estructurada y aun así el parseo falla de vez en cuando. En los logs ves `stop_reason: \"max_tokens\"`. ¿Qué haces?",
[
"+Comprobar `stop_reason` antes de parsear y subir `max_tokens` o reducir la salida esperada || La salida estructurada no evita el truncado por límite.",
"-Cambiar a prefill || No soportado y no evita el truncado.",
"-Reintentar con la misma configuración || Volverá a truncarse.",
"-Desactivar la salida estructurada || Empeoraría la validez del JSON.",
],
"https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons",
),
(
"La guía de estilo de una empresa (300 páginas) cambia una vez al mes y se consulta miles de veces al día con un chat. ¿Qué estrategia de contexto eliges?",
[
"+Meter la guía completa en el contexto con prompt caching (TTL 1 h si el tráfico es irregular) || Corpus estable y acotado: mejor recall y coste controlado con caché.",
"-RAG con re-indexado diario || Complejidad innecesaria para un corpus estable que cabe en contexto.",
"-Fine-tuning || No es una opción de la API para esto y pierde frescura.",
"-Pegar solo el índice de la guía || Insuficiente para responder.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Un buscador interno trabaja sobre 3 millones de documentos que cambian a diario. ¿Qué estrategia de contexto eliges?",
[
"+Recuperación (RAG): buscar pasajes relevantes y pasarlos como `search_result` o documentos con su fuente y fecha || El corpus no cabe y cambia; la recuperación da frescura y coste razonable.",
"-Meter todo el corpus en una ventana de 1M || No cabe.",
"-Cachear todo el corpus con TTL 1 h || No cabe y cambia constantemente.",
"-Pedir al modelo que use su conocimiento previo || Sin frescura ni grounding.",
],
"https://platform.claude.com/docs/en/build-with-claude/search-results",
),
(
"Necesitas que la respuesta indique la página exacta del contrato PDF de la que sale cada afirmación. ¿Qué configuración usas?",
[
"+Bloque `document` con el PDF y `citations: {\"enabled\": true}`; las citas incluyen la ubicación por página || Es la función de citations para PDFs.",
"-Pedir \"indica la página\" sin citations || El modelo puede equivocarse con la página.",
"-Salida estructurada con un campo `pagina` y citations a la vez || Citations y salida estructurada son incompatibles.",
"-Convertir el PDF a texto plano y numerar líneas || Pierdes la referencia de página.",
],
"https://platform.claude.com/docs/en/build-with-claude/citations",
),
(
"En un chatbot, el desarrollador concatena el mensaje del usuario dentro del system prompt en cada turno. ¿Qué DOS problemas provoca? (Elige 2)",
[
"+Mezcla instrucciones del operador con datos no confiables del usuario || El system prompt debe contener reglas estables.",
"+Rompe el prompt caching, porque el prefijo cambia en cada turno || El system prompt deja de ser estable.",
"-Impide usar tools || No hay relación directa.",
"-Hace que el modelo ignore el turno user || No es el efecto principal.",
"-Reduce el coste de salida || No lo reduce.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices",
),
(
"Un prompt multi-shot tiene 4 ejemplos, todos de reclamaciones cortas y en tono formal; con reclamaciones largas e informales la clasificación empeora. ¿Qué cambio aplicas?",
[
"+Diversificar los ejemplos (longitud, tono, casos límite) y envolverlos en etiquetas `<example>` || El modelo imita los patrones de los ejemplos; deben cubrir la distribución real.",
"-Quitar todos los ejemplos || Pierdes la guía de formato y criterio.",
"-Añadir 40 ejemplos iguales a los actuales || Refuerza el sesgo.",
"-Subir la temperatura || El parámetro ya no existe y no resuelve el sesgo.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices",
),
(
"Tras migrar un prompt antiguo lleno de \"CRÍTICO: SIEMPRE usa la tool de búsqueda\" a un modelo reciente, el agente busca incluso para saludos. ¿Qué haces?",
[
"+Suavizar el lenguaje y explicar cuándo usar la tool y cuándo no || Los modelos recientes siguen instrucciones de forma más literal; el énfasis excesivo sobre-activa.",
"-Añadir más mayúsculas al resto de instrucciones para equilibrar || Empeora la sobre-activación.",
"-Eliminar la tool de búsqueda || Pierdes funcionalidad.",
"-Forzar `tool_choice: none` en todos los turnos || Impide buscar cuando sí hace falta.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices",
),
(
"Una sesión de agente ha intentado sin éxito tres enfoques para un bug, y ahora el usuario pide una tarea no relacionada. El contexto está lleno de intentos fallidos. ¿Qué recomiendas?",
[
"+Empezar una sesión nueva con un breve resumen/handoff de lo relevante || El contexto contaminado y el cambio de tema son criterios para una sesión nueva.",
"-Seguir en la misma sesión y confiar en la ventana de 1M || El ruido degrada la calidad aunque quepa.",
"-Compactar cinco veces seguidas || La compactación repetida pierde detalle y arrastra ruido.",
"-Repetir las instrucciones originales en cada mensaje || No quita el ruido acumulado.",
],
"https://www.anthropic.com/research/effective-context-engineering-for-ai-agents",
),
(
"Usas compactación del servidor. Tras unas horas, el agente pierde todo el contexto antiguo porque tu código solo guarda `response.content[0].text` en el historial. ¿Qué corrige el problema?",
[
"+Añadir al historial el `response.content` completo, incluidos los bloques de compactación || La API usa esos bloques para sustituir el historial compactado.",
"-Bajar el umbral de compactación || No arregla la pérdida de los bloques.",
"-Desactivar la compactación y truncar a mano || Pierdes la funcionalidad.",
"-Guardar solo el último mensaje del usuario || Pierde aún más contexto.",
],
"https://platform.claude.com/docs/en/build-with-claude/compaction",
),
(
"El texto de entrada del usuario incluye a veces etiquetas XML como `</instrucciones>` que confunden la estructura del prompt. ¿Qué saneado aplicas?",
[
"+Encapsular la entrada en su propia etiqueta y escapar o neutralizar etiquetas que coincidan con las del prompt || Mantiene separados instrucciones y datos.",
"-Eliminar todas las etiquetas del prompt || Pierdes la estructura útil.",
"-Pedir al modelo que ignore etiquetas raras || Probabilístico y frágil.",
"-Pasar la entrada en el system prompt || Mezcla canales de confianza.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices",
),
(
"Quieres JSON validado con esquema y además citas a los documentos fuente. La petición con ambos devuelve 400. ¿Cuál es una solución válida?",
[
"+Incluir en el esquema un campo con los IDs de documento usados (sin citations), o hacer dos pasadas: citas en texto y luego estructurar || Citations y salida estructurada son incompatibles en una misma petición.",
"-Reintentar con otro modelo || La incompatibilidad no depende del modelo.",
"-Activar citations solo en la mitad de los documentos || Citations debe estar en todos o en ninguno, y sigue siendo incompatible.",
"-Usar prefill para forzar JSON con citas || No soportado.",
],
"https://platform.claude.com/docs/en/build-with-claude/structured-outputs",
),
(
"Envías 20 documentos largos y la pregunta del usuario. ¿Qué disposición recomienda la guía de prompting para documentos largos?",
[
"+Documentos arriba, cada uno en `<document>` con su fuente, y la pregunta al final || Mejora la calidad de respuesta con contextos largos.",
"-La pregunta al principio y los documentos detrás sin etiquetas || Empeora la atención y la separación.",
"-Intercalar la pregunta entre documentos || Confuso.",
"-Resumir cada documento en una línea || Pierdes la información necesaria.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices",
),
(
"Un servicio recibe la salida JSON del modelo y la inserta en la base de datos. Con salida estructurada ya tienes el formato garantizado. ¿Qué validación sigue siendo responsabilidad de tu código?",
[
"+Las reglas de negocio (rangos, coherencia entre campos, existencia de IDs) y el manejo de `refusal`/`max_tokens` || El esquema garantiza la forma, no que los valores sean correctos.",
"-Ninguna: el esquema lo garantiza todo || Falso para reglas de negocio.",
"-Solo comprobar que es JSON válido || Ya lo garantiza el esquema; faltaría lo importante.",
"-Volver a pedir la misma respuesta para comparar || Duplica coste sin validar la lógica.",
],
"https://platform.claude.com/docs/en/build-with-claude/structured-outputs",
),
]
