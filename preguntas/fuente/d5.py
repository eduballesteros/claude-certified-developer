# Dominio 5 · Model Selection and Optimization (12 %) — 16 preguntas
DOMINIO = "d5"
TITULO = "Model Selection and Optimization"

PREGUNTAS = [
(
"Cada petición de un asistente de políticas envía tools + system prompt (8 000 tokens, estables), luego un documento de política distinto por cliente (20 000 tokens, cambia unas veces al día) y la pregunta. Hoy hay un solo breakpoint tras la pregunta y `cache_read_input_tokens` es siempre 0. ¿Qué colocación es correcta?",
[
"+Un breakpoint tras tools+system y otro tras el documento de política || Capas por cadencia de cambio; la pregunta varía siempre y no debe ser el único punto de caché.",
"-Mantener el breakpoint tras la pregunta y subir el TTL a 1 h || El prefijo incluye la pregunta, que nunca se repite.",
"-Un breakpoint solo tras la pregunta pero ordenando las claves del JSON || Sigue incluyendo la parte variable.",
"-Desactivar caché y usar Batch || Pierdes el ahorro de reutilizar los prefijos.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Tras activar prompt caching, `cache_read_input_tokens` sigue siendo 0 en todas las peticiones. El system prompt empieza con \"Fecha y hora actual: {now}\". ¿Qué ocurre?",
[
"+El timestamp cambia el prefijo en cada petición e invalida la caché; muévelo después del último breakpoint || Cualquier byte distinto antes del breakpoint impide el acierto.",
"-El TTL de 5 min es demasiado corto || Aunque fuese de 1 h, el prefijo nunca coincide.",
"-La caché solo funciona con Batch || Funciona en peticiones normales.",
"-Hace falta cabecera beta || Prompt caching no requiere beta.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Marcas con `cache_control` un system prompt de 300 tokens en Opus 5.5. No hay error, pero tampoco aciertos. ¿Por qué?",
[
"+Por debajo del mínimo cacheable del modelo (512 tokens en Opus 5.5) no se cachea, sin error || Los prefijos cortos se procesan sin caché silenciosamente.",
"-El system prompt no se puede cachear || Sí se puede.",
"-Hace falta usar la caché automática || El mínimo aplica igual.",
"-La caché solo se activa tras 10 peticiones || No existe ese requisito.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Un clasificador de intención procesa 3 millones de mensajes al día, necesita latencia muy baja y las evals muestran que la calidad se mantiene con el modelo más pequeño. ¿Qué eliges?",
[
"+Haiku 5.5 con effort bajo y salida estructurada || Alto volumen y baja latencia validados por evals.",
"-Fable 5.2 con effort `max` || Coste y latencia desproporcionados.",
"-Opus 5.5 porque es el modelo recomendado por defecto || Es el punto de partida, pero las evals justifican bajar.",
"-Cualquier modelo en Batch || Batch no cumple la latencia baja.",
],
"https://platform.claude.com/docs/en/about-claude/models/choosing-a-model",
),
(
"Un agente de código con Sonnet 5.5 no alcanza el umbral de calidad de tus evals. ¿Qué secuencia es más razonable?",
[
"+Probar Opus 5.5 con effort `high`/`xhigh` y, si aún no llega, Fable 5.2, comparando coste por tarea completada || Subes capacidad de forma medida.",
"-Subir `max_tokens` en Sonnet 5.5 || No cambia la capacidad del modelo.",
"-Activar `temperature=0` || El parámetro ya no existe.",
"-Pasar a Haiku 5.5 para iterar más rápido || Baja capacidad.",
],
"https://platform.claude.com/docs/en/about-claude/models/choosing-a-model",
),
(
"Migras un servicio a Opus 5.5 y el coste de salida sube porque piensa demasiado en tareas sencillas de clasificación. Las evals indican que la calidad es igual con menos razonamiento. ¿Qué palanca usas primero?",
[
"+Bajar `output_config.effort` (p. ej. a `low`) para esas rutas || Effort controla la profundidad de razonamiento y el gasto de tokens.",
"-Enviar `thinking: {\"type\": \"disabled\"}` || Devuelve 400 en Opus 5.5.",
"-Usar `budget_tokens: 1024` || Rechazado en Opus 5.5.",
"-Poner `display: \"omitted\"` || Solo oculta el thinking; se factura igual.",
],
"https://platform.claude.com/docs/en/build-with-claude/effort",
),
(
"Un equipo asume que el effort por defecto es `high` en todos los modelos y no lo configura al migrar a Opus 5.5. Nota una caída de calidad en tareas agénticas complejas. ¿Qué explica el cambio?",
[
"+En Opus 5.5 el effort por defecto es `medium`; hay que fijarlo explícitamente (`high`/`xhigh`) || El valor por defecto difiere entre modelos.",
"-Opus 5.5 desactiva el thinking por defecto || En Opus 5.5 el thinking está siempre activo.",
"-Opus 5.5 tiene menos contexto || Tiene 1M.",
"-La API ignora `effort` || No lo ignora.",
],
"https://platform.claude.com/docs/en/build-with-claude/effort",
),
(
"Ha salido un nuevo modelo y quieres cambiar tu producción, que tiene el ID fijado. ¿Qué DOS pasos forman parte de una planificación de release correcta? (Elige 2)",
[
"+Ejecutar la suite de regresión (golden set + jueces calibrados) con el nuevo modelo y comparar calidad, coste y latencia con la línea base || Detecta regresiones antes de producción.",
"+Desplegar gradualmente (canary) manteniendo el modelo anterior como rollback || Limita el impacto si algo falla.",
"-Cambiar todos los entornos a la vez para evitar inconsistencias || Elimina la red de seguridad.",
"-Mantener los prompts sin revisar porque el modelo nuevo es mejor || Cambios de comportamiento y de API pueden requerir ajustes.",
"-Usar un alias que se mueva solo en adelante || Reintroduce cambios no controlados.",
],
"https://platform.claude.com/docs/en/about-claude/models/migration-guide",
),
(
"El mismo prompt devuelve formulaciones distintas en cada ejecución y antes se \"arreglaba\" con `temperature=0`. Con la API actual, ¿qué opciones aumentan la consistencia? (Elige 2)",
[
"+Instrucciones y criterios explícitos con ejemplos representativos || Reducen la ambigüedad que produce variación.",
"+Salida estructurada con esquema || Fija la forma de la respuesta.",
"-`top_k=1` || También eliminado en la versión actual de la API.",
"-Usar siempre `max_tokens` muy bajo || Trunca sin aportar consistencia.",
"-Llamar dos veces y quedarse con la primera || No aumenta la consistencia.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency",
),
(
"Lees el informe de uso: el 85 % del coste son tokens de entrada; el 90 % de esa entrada es el mismo bloque de instrucciones y catálogo, repetido en cada petición. ¿Qué optimización tiene más impacto?",
[
"+Prompt caching del bloque estable || Atacas el factor dominante: entrada repetida, que pasaría a pagarse a una fracción.",
"-Bajar el effort || Afecta sobre todo a la salida, que es el 15 %.",
"-Reducir `max_tokens` || No afecta a la entrada.",
"-Cambiar a fast mode || Cuesta más.",
],
"https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence",
),
(
"En Opus 5.5, un prefijo de 100 000 tokens se reutiliza 1 000 veces dentro del TTL de 5 minutos. Aproximadamente, ¿cuánto cuesta la entrada cacheada frente a sin caché? (precio base 4 $/MTok; escritura 1,25×; lectura 0,05×)",
[
"+≈ 20,5 $ con caché (0,5 $ de escritura + ≈ 20 $ de lecturas) frente a ≈ 400 $ sin caché || 100 000 × 1 000 × 4 $/M = 400 $; lecturas a 0,20 $/MTok.",
"-≈ 200 $ con caché, porque la lectura cuesta la mitad || La lectura en Opus 5.5 es 0,05×, no 0,5×.",
"-≈ 500 $ con caché, porque la escritura cuesta más || Solo se escribe una vez.",
"-Igual, porque la caché solo reduce latencia || También reduce coste.",
],
"https://platform.claude.com/docs/en/about-claude/pricing",
),
(
"Un trabajo nocturno de resúmenes reutiliza un prefijo común y se lanza con Batch API. Los aciertos de caché son bajos. ¿Qué ajuste recomienda la documentación?",
[
"+Usar caché con TTL de 1 hora, porque los lotes pueden tardar más de 5 minutos en procesarse || Mejora la probabilidad de aciertos entre peticiones del lote.",
"-Desactivar la caché en batch || Perderías el ahorro apilable.",
"-Usar `max_tokens: 0` para pre-calentar dentro del lote || No está soportado en batch.",
"-Lanzar el lote con streaming || Batch no admite streaming.",
],
"https://platform.claude.com/docs/en/build-with-claude/batch-processing",
),
(
"En un agente de chat largo quieres que cada turno reutilice todo el historial previo de la caché sin gestionar breakpoints a mano. ¿Qué opción es la más sencilla?",
[
"+Caché automática con `cache_control` en el nivel superior de la petición || El breakpoint avanza solo con la conversación (patrón rolling).",
"-Cuatro breakpoints fijos en los cuatro primeros mensajes || No cubren los mensajes nuevos.",
"-Reenviar solo el último mensaje || La API es sin estado; perderías el contexto.",
"-TTL de 1 h sin breakpoints || Sin breakpoint no hay caché.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Un agente cambia la lista de tools disponible en cada turno según el estado. Ves que nunca hay aciertos de caché. ¿Por qué?",
[
"+Las tools son lo primero en el prefijo; cambiarlas invalida tools, system y messages || Cambiar definiciones de tools invalida toda la caché.",
"-Las tools no se pueden cachear || Sí se pueden.",
"-El problema es `max_tokens` || No forma parte del prefijo.",
"-La caché necesita una cabecera beta con tools || No la necesita.",
],
"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
),
(
"Migras de Sonnet 4.6 a Opus 5.5 y tus estimaciones de coste basadas en el número de tokens antiguo se quedan cortas. ¿Qué explica la diferencia y cómo actúas?",
[
"+Los modelos 4.7+ usan un tokenizador nuevo que genera más tokens para el mismo texto; re-mide con `count_tokens` usando el modelo destino || El conteo depende del tokenizador del modelo.",
"-Opus 5.5 cobra por caracteres || Cobra por tokens.",
"-Es un error de facturación || Es el comportamiento documentado.",
"-Basta con usar `tiktoken` para estimar || No es el tokenizador de Claude.",
],
"https://platform.claude.com/docs/en/build-with-claude/token-counting",
),
(
"Para un flujo de soporte con presupuesto de latencia p95 de 2 s y coste mínimo por conversación, el equipo propone una cascada: Haiku 5.5 → Sonnet 5.5 → Opus 5.5 según dificultad. ¿Qué recomienda la documentación antes de montarla?",
[
"+Medir primero el modelo capaz con effort bajo en las mismas tareas: suele igualar y comparte una sola caché || Una cascada pierde reutilización de caché entre modelos y añade complejidad.",
"-Montar la cascada directamente porque siempre es más barata || No siempre: más turnos y cachés separadas pueden encarecer.",
"-Usar Fable 5.2 para todo || Viola el presupuesto de coste.",
"-Desactivar el thinking en todos los modelos || No es posible en Opus 5.5 y no responde a la pregunta.",
],
"https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence",
),
]
