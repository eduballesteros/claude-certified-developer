# Dominio 1 · Agents and Workflows (17 %) — 18 preguntas
DOMINIO = "d1"
TITULO = "Agents and Workflows"

PREGUNTAS = [
(
"Una aseguradora procesa partes de siniestro: extraer datos del PDF, validar contra la póliza y guardar en el sistema. Los pasos son siempre los mismos y cada decisión debe ser auditable. ¿Qué arquitectura eliges?",
[
"+Un workflow de *prompt chaining* con validaciones programáticas entre pasos || Los pasos son fijos y conocidos; el código controla el flujo y es auditable.",
"-Un agente autónomo con todas las tools disponibles || Añade imprevisibilidad y coste sin necesidad.",
"-Un sistema multiagente con votación || Complejidad innecesaria para un flujo lineal.",
"-Una sola llamada con todo el PDF y la póliza pidiendo el resultado final || Pierde los puntos de validación intermedios y la auditabilidad.",
],
"https://www.anthropic.com/research/building-effective-agents",
),
(
"Un asistente interno recibe peticiones muy distintas: dudas de RR. HH., incidencias de IT y consultas legales, cada una con su prompt y herramientas. ¿Qué patrón aplica?",
[
"+Routing: clasificar la petición (p. ej. con un modelo rápido) y enviarla al flujo especializado || Separa las categorías y permite optimizar cada una.",
"-Evaluator-optimizer || Sirve para refinar una salida con criterios claros, no para clasificar entradas.",
"-Parallelization por votación || Votar no resuelve que cada categoría necesite tratamiento distinto.",
"-Un único prompt gigante con todas las políticas y tools || Diluye las instrucciones y encarece cada petición.",
],
"https://www.anthropic.com/research/building-effective-agents",
),
(
"Tienes que migrar una base de código cuyo alcance no se conoce de antemano: no sabes qué ficheros habrá que tocar hasta explorar. ¿Qué patrón encaja?",
[
"+Orchestrator-workers: un orquestador descompone dinámicamente y delega en workers || Las subtareas dependen de lo que se descubra.",
"-Prompt chaining con pasos fijos || Exige conocer los pasos de antemano.",
"-Routing a un único prompt especializado || No aborda la descomposición dinámica.",
"-Una llamada sin tools || No puede explorar el repositorio.",
],
"https://www.anthropic.com/research/building-effective-agents",
),
(
"Antes de construir un agente, el equipo quiere justificarlo. ¿Qué DOS criterios forman parte de la evaluación recomendada? (Elige 2)",
[
"+Que la tarea sea compleja y difícil de especificar de antemano || Es el criterio de complejidad.",
"+Que los errores se puedan detectar y recuperar (tests, revisión, rollback) || Es el criterio de coste del error.",
"-Que el equipo tenga experiencia previa con agentes || No es uno de los criterios.",
"-Que el modelo más caro esté disponible en la región || Es una restricción de despliegue, no de viabilidad del agente.",
"-Que la tarea tenga menos de 10 pasos || El número de pasos no es criterio.",
],
"https://www.anthropic.com/research/building-effective-agents",
),
(
"Quieres el bucle de Claude Code (leer/editar ficheros, bash, subagentes, hooks y permisos) dentro de tu servicio Python, que corre en tu propia infraestructura. ¿Qué usas?",
[
"+Claude Agent SDK (`claude-agent-sdk`) || Es el harness de Claude Code como librería, alojado por ti.",
"-Tool Runner del SDK `anthropic` || Automatiza el bucle sobre tools que defines tú; no trae tools de ficheros ni bash.",
"-Message Batches API || No es un runtime de agentes.",
"-Prompt caching || Es una optimización, no un runtime.",
],
"https://code.claude.com/docs/en/agent-sdk/overview",
),
(
"Un equipo quiere un agente de larga duración con contenedor por sesión, sin operar ni el bucle ni el sandbox, y con configuraciones de agente versionadas. Aceptan beta y que el historial de sesiones se retenga. ¿Qué opción encaja?",
[
"+Claude Managed Agents || Anthropic aloja el bucle y un sandbox por sesión; los agentes son objetos versionados.",
"-Messages API con bucle manual en un servidor propio || Tendrían que operar bucle y sandbox.",
"-Claude Agent SDK en su propio clúster || Es harness solamente; el despliegue sigue siendo suyo.",
"-Message Batches API || No mantiene sesiones ni ejecuta tools en sandbox.",
],
"https://platform.claude.com/docs/en/managed-agents/overview",
),
(
"Un cliente sanitario exige cobertura HIPAA BAA y retención cero de datos para su agente. ¿Qué opción de runtime es la adecuada según la documentación actual?",
[
"+Messages API con un bucle propio (manual o Tool Runner) || Managed Agents no es elegible actualmente para ZDR ni HIPAA BAA.",
"-Claude Managed Agents con un vault para credenciales || Los vaults no cambian la elegibilidad de retención.",
"-Managed Agents con sesiones cortas || La duración de la sesión no cambia la elegibilidad.",
"-Cualquier opción, porque todas son ZDR por defecto || No todas lo son.",
],
"https://platform.claude.com/docs/en/managed-agents/overview",
),
(
"Un agente debe ejecutar SIEMPRE el formateador tras editar un fichero. Con instrucciones en el system prompt lo hace el 90 % de las veces. Con el Agent SDK, ¿qué es lo correcto?",
[
"+Un hook `PostToolUse` con matcher `Write|Edit` que ejecute el formateador || Los hooks son deterministas; el prompt es probabilístico.",
"-Repetir la instrucción en mayúsculas en el system prompt || Sigue siendo probabilístico.",
"-Subir el effort a `max` || No convierte una instrucción en garantía.",
"-Añadir un subagente que revise el formato al final || Sigue dependiendo del modelo y llega tarde.",
],
"https://code.claude.com/docs/en/agent-sdk/hooks",
),
(
"Con el Agent SDK de Python quieres impedir que el agente escriba en ficheros `.env`. ¿Qué devuelve el callback del hook `PreToolUse` para bloquearlo?",
[
"+`hookSpecificOutput` con `hookEventName: \"PreToolUse\"`, `permissionDecision: \"deny\"` y un `permissionDecisionReason` || Es la forma documentada de denegar una llamada con motivo.",
"-`{\"continue\": true}` || Deja continuar.",
"-Lanzar una excepción genérica sin más || No es la forma documentada y, según la configuración de fallos, puede no bloquear.",
"-`{\"systemMessage\": \"no lo hagas\"}` || Solo añade un mensaje; no bloquea.",
],
"https://code.claude.com/docs/en/agent-sdk/hooks",
),
(
"Un hook de seguridad `PreToolUse` a veces expira por timeout y, cuando eso pasa, la acción se ejecuta sin control. ¿Cómo lo arreglas?",
[
"+Configurarlo para fallar en cerrado (`onFailure: \"block\"` / `on_failure=\"block\"`) || Así un fallo del hook bloquea la acción en vez de permitirla.",
"-Quitar el timeout || Puede colgar el agente indefinidamente.",
"-Moverlo a `PostToolUse` || Llega tarde: la acción ya se habría ejecutado.",
"-Duplicar la regla en CLAUDE.md || CLAUDE.md no impone nada.",
],
"https://code.claude.com/docs/en/hooks",
),
(
"En la traza de un agente ves 40 llamadas seguidas a `buscar_cliente` con el mismo argumento; la tool devuelve una excepción que tu código traga y responde con cadena vacía. ¿Qué DOS cambios atacan la causa? (Elige 2)",
[
"+Devolver un `tool_result` con `is_error: true` y un mensaje accionable sobre qué falló || El modelo necesita información para corregir su llamada.",
"+Añadir un límite de iteraciones y detección de llamadas repetidas en el bucle || Garantiza la terminación aunque el modelo insista.",
"-Subir `max_tokens` || No influye en el número de iteraciones.",
"-Quitar la tool del conjunto || Rompe la función del agente.",
"-Usar `tool_choice: {\"type\": \"none\"}` en todas las peticiones || Impide usar cualquier tool.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls",
),
(
"Un orquestador lanza un subagente de investigación que devuelve 50 000 tokens de resultados brutos; tras tres investigaciones el orquestador pierde el hilo. ¿Qué corrección aplica?",
[
"+Que el subagente trabaje en su propio contexto y devuelva solo un resumen estructurado || El aislamiento de contexto es la razón de ser de los subagentes.",
"-Pasar todo al orquestador pero con un modelo con más contexto || Más contexto con ruido sigue degradando.",
"-Eliminar los subagentes y que el orquestador lo haga todo || Empeora el problema.",
"-Bajar el effort del orquestador || No reduce el contexto acumulado.",
],
"https://www.anthropic.com/research/effective-context-engineering-for-ai-agents",
),
(
"Un agente responde tras la primera llamada a una tool sin usar su resultado. En el código, el resultado de la tool se guarda en una variable pero nunca se envía al modelo. ¿Qué diagnóstico es correcto?",
[
"+Bucle de tool use mal implementado: hay que devolver un `tool_result` con el `tool_use_id` y volver a llamar || Sin el `tool_result` el modelo nunca ve el dato.",
"-Alucinación del modelo; añadir grounding || La causa está en la integración, no en el modelo.",
"-Rate limit oculto || No hay error de límite.",
"-Falta de effort || No es un problema de razonamiento.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works",
),
(
"Claude pide dos tools en paralelo en una respuesta. Tu código envía cada `tool_result` en un mensaje `user` separado. Con el tiempo, el modelo deja de paralelizar. ¿Qué haces?",
[
"+Enviar todos los `tool_result` de esa respuesta juntos en un único mensaje `user` || Es el formato documentado; separarlos enseña al modelo a no paralelizar.",
"-Poner `disable_parallel_tool_use: true` || Elimina el paralelismo en vez de arreglar el formato.",
"-Reordenar los resultados alfabéticamente || El orden no es el problema.",
"-Repetir las tools en cada mensaje || Las tools ya van en la petición.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use",
),
(
"Un agente de programación trabaja durante horas. Hacia el final ignora convenciones establecidas al principio y el contexto está lleno de salidas antiguas de tools. ¿Qué DOS técnicas encajan? (Elige 2)",
[
"+Context editing para limpiar resultados de tools antiguos || Elimina ruido manteniendo la conversación.",
"+Compactación del historial (o un resumen y sesión nueva) || Reduce el contexto conservando lo importante.",
"-Aumentar `max_tokens` || Afecta a la salida, no al contexto acumulado.",
"-Reenviar el system prompt en cada mensaje de usuario || Duplica tokens y no quita el ruido.",
"-Cambiar a un modelo con menos contexto para forzar brevedad || Provocaría errores de ventana.",
],
"https://platform.claude.com/docs/en/build-with-claude/context-editing",
),
(
"Un agente debe recordar las preferencias del usuario entre sesiones distintas (días después). ¿Qué patrón falta si cada sesión empieza sin ese conocimiento?",
[
"+Memoria persistente (p. ej. la memory tool o ficheros de notas que el agente lee y actualiza) || La API no guarda estado entre conversaciones.",
"-Prompt caching con TTL de 1 h || Es una optimización de coste, no memoria entre días.",
"-Aumentar la ventana de contexto || No persiste nada entre sesiones.",
"-Batch API || No guarda estado de conversación.",
],
"https://www.anthropic.com/research/effective-context-engineering-for-ai-agents",
),
(
"Para un generador de textos legales, un LLM escribe el borrador y otro lo revisa contra una lista de criterios, iterando hasta cumplirlos. ¿Cómo se llama este patrón y cuándo funciona bien?",
[
"+Evaluator-optimizer; funciona cuando hay criterios de evaluación claros y la crítica mejora la salida || Es la descripción del patrón.",
"-Routing; cuando hay categorías distintas || No hay clasificación de entrada.",
"-Sectioning; cuando las subtareas son independientes || Aquí hay iteración, no división.",
"-Orchestrator-workers; cuando no se conocen las subtareas || No hay descomposición dinámica.",
],
"https://www.anthropic.com/research/building-effective-agents",
),
(
"Necesitas aprobación humana antes de cada acción de un agente que opera sobre facturación y logging propio de cada paso. ¿Qué implementación es la más directa con la Messages API?",
[
"+Un bucle manual de tool use donde tu código pide confirmación antes de ejecutar cada `tool_use` || El bucle manual se recomienda cuando necesitas aprobación humana o logging a medida.",
"-Server tools, que piden aprobación automáticamente || Las ejecuta Anthropic sin pasar por tu código.",
"-Batch API con revisión posterior || No hay interacción por paso.",
"-`tool_choice: {\"type\": \"none\"}` y que el modelo describa las acciones || Pierdes el mecanismo de tools.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner",
),
]
