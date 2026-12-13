# Dominio 2 · Applications and Integration (20 %) — 22 preguntas
# Formato: (escenario, [opciones], enlace). Opción que empieza por "+" = correcta, "-" = incorrecta.
# Cada opción es "texto || justificación".

DOMINIO = "d2"
TITULO = "Applications and Integration"

PREGUNTAS = [
(
"Tu backend consume la Messages API en streaming. En respuestas largas el cliente muestra el texto cortado sin error: el código cierra el stream en cuanto recibe el primer `content_block_stop`. ¿Qué cambio lo corrige?",
[
"+Tratar `message_stop` como evento terminal y leer `stop_reason` del `message_delta` || `content_block_stop` solo cierra un bloque; puede haber más bloques y el fin real lo marca `message_stop`.",
"-Subir `max_tokens` hasta el máximo del modelo || El texto no se corta por `max_tokens` sino porque el cliente deja de leer antes de tiempo.",
"-Desactivar el streaming y esperar la respuesta completa || Oculta el síntoma y empeora la latencia percibida y el riesgo de timeouts en salidas largas.",
"-Reintentar la petición cuando falte texto || Reintentar no arregla un parser que termina en el evento equivocado; además duplica coste.",
],
"https://platform.claude.com/docs/en/build-with-claude/streaming",
),
(
"Un servicio recibe un 429 con `error_code: enforced_spend_limit_reached` y sin cabecera `retry-after`. El equipo propone aumentar los reintentos del SDK a 10. ¿Qué haces?",
[
"+No reintentar: es el tope de gasto mensual del tier; avisar y subir de tier o esperar a que se restablezca || Este 429 no se resuelve con el tiempo; los reintentos fallan igual.",
"-Aumentar los reintentos con backoff exponencial || Útil para rate limits transitorios, no para el tope de gasto.",
"-Cambiar a otro modelo de la misma organización || El tope de gasto es de la organización, no del modelo.",
"-Enviar las peticiones a la Batch API || Batch también consume gasto de la organización; el tope sigue aplicando.",
],
"https://platform.claude.com/docs/en/api/errors",
),
(
"Tras actualizar el SDK (que envía `anthropic-version: 2026-10-21`), todas las peticiones de tu clasificador devuelven 400. El código pasa `temperature=0` para tener resultados estables. ¿Cuál es la causa y la solución?",
[
"+`temperature` ya no existe en esa versión de API; quitarlo y lograr consistencia con instrucciones, ejemplos y salida estructurada || En `2026-10-21` los parámetros de muestreo devuelven 400 en todos los modelos.",
"-El modelo no admite `temperature=0`; usar 0.01 || Cualquier valor de `temperature` es rechazado.",
"-Hay que fijar la cabecera a una versión anterior para siempre || Es un parche temporal; la solución es adaptar la petición.",
"-Es un 400 transitorio; reintentar con backoff || Los 400 son errores de petición deterministas; reintentar no ayuda.",
],
"https://platform.claude.com/docs/en/api/versioning",
),
(
"Tienes que clasificar 60 000 tickets históricos para un informe que se entrega mañana. Nadie espera las respuestas en tiempo real. ¿Qué enfoque eliges?",
[
"+Message Batches API con un `custom_id` por ticket, procesando los resultados por `custom_id` || 50 % más barato, admite hasta 100 000 peticiones por lote y la mayoría termina en menos de 1 h.",
"-Lanzar 60 000 peticiones síncronas en paralelo || Coste completo y riesgo de 429 por rate limit o ramp limit.",
"-Usar streaming para cada ticket || El streaming mejora la latencia percibida, no el coste ni el rendimiento masivo.",
"-Un único prompt con los 60 000 tickets || Superaría la ventana de contexto y el formato de salida sería frágil.",
],
"https://platform.claude.com/docs/en/build-with-claude/batch-processing",
),
(
"Al procesar los resultados de un lote de Batch, el equipo asigna cada resultado al documento original por su posición en el fichero JSONL. Algunos informes salen cruzados. ¿Por qué?",
[
"+El orden de los resultados no está garantizado; hay que emparejar por `custom_id` || La documentación indica que los resultados pueden llegar en cualquier orden.",
"-Los resultados `errored` se eliminan del fichero || Aparecen con su tipo `errored`; el problema es usar la posición.",
"-El lote ha caducado a las 24 h || Las peticiones caducadas aparecen como `expired`, no cruzadas.",
"-La caché de prompts mezcla respuestas entre peticiones || La caché reutiliza prefijos de entrada, no salidas.",
],
"https://platform.claude.com/docs/en/build-with-claude/batch-processing",
),
(
"Un agente de soporte recibe 529 `overloaded_error` en horas punta. El SDK ya reintenta 2 veces. ¿Qué DOS medidas son adecuadas? (Elige 2)",
[
"+Mantener reintentos con backoff exponencial respetando las cabeceras del servidor || 529 es transitorio; el backoff es la respuesta documentada.",
"+Definir un modelo de *fallback* para cuando persista la sobrecarga || Reduce el impacto al usuario si el modelo principal sigue saturado.",
"-Tratarlo como error de la petición y corregir el cuerpo || 529 no indica un problema en tu petición.",
"-Escribir un bucle propio de 20 reintentos inmediatos encima del SDK || Agrava la congestión y duplica la lógica de reintento del SDK.",
"-Rotar la API key || La clave no tiene relación con la sobrecarga del servicio.",
],
"https://platform.claude.com/docs/en/api/errors",
),
(
"Durante un stream llega un evento `error` con `overloaded_error` a mitad de la respuesta. Tu código asume que el SDK reintentará solo. ¿Qué ocurre realmente?",
[
"+El SDK lanza una excepción y no reintenta un error que llega dentro del stream; debes capturarlo y decidir si reintentas || Los reintentos automáticos aplican a la respuesta HTTP inicial, no a errores a mitad de stream.",
"-El SDK reanuda el stream desde el último token || No existe reanudación automática de streams.",
"-El evento se ignora y el stream continúa || Es un error terminal para ese stream.",
"-La API devuelve automáticamente la respuesta completa al final || Tras el error no hay más contenido.",
],
"https://platform.claude.com/docs/en/build-with-claude/streaming",
),
(
"Un cliente sube el mismo manual PDF de 200 páginas en cada pregunta como base64. ¿Qué mejora es más adecuada para la ingesta?",
[
"+Subirlo una vez con la Files API y referenciar su `file_id` en un bloque `document` (y cachear el prefijo) || Evita reenviar el binario y permite combinarlo con prompt caching.",
"-Convertir el PDF a imágenes y mandarlas en cada petición || Más tokens y pierdes el texto extraído.",
"-Enviarlo en un mensaje `assistant` como contexto previo || Los bloques `document` en mensajes assistant devuelven 400 en la API actual.",
"-Ponerlo en el `system` prompt como base64 || El system prompt admite bloques de texto, no documentos binarios.",
],
"https://platform.claude.com/docs/en/build-with-claude/files",
),
(
"Una app móvil de consumo llama a la API directamente con la API key incluida en el binario. ¿Cuál es la arquitectura correcta?",
[
"+Un backend propio que guarda la clave, autentica a los usuarios y hace de proxy hacia la API || La clave nunca debe estar en código distribuido al cliente.",
"-Ofuscar la clave en el binario || Se puede extraer igualmente.",
"-Usar una Admin API key, que tiene más controles || La Admin key gestiona la organización y no sirve para inferencia; empeora el riesgo.",
"-Pedir a cada usuario que introduzca su propia clave de Anthropic || No es viable para una app de consumo y traslada el problema.",
],
"https://platform.claude.com/docs/en/manage-claude/api-keys",
),
(
"Tu equipo quiere que una actualización silenciosa del modelo no cambie el comportamiento en producción. ¿Qué haces con el identificador de modelo?",
[
"+Usar el ID de un modelo actual como `claude-opus-5-5`, que es un snapshot fijo, y cambiarlo solo tras pasar la regresión de evals || Desde la generación 4.6 los IDs sin fecha no se mueven.",
"-Usar un alias `-latest` para recibir mejoras automáticamente || Es justo lo que provoca cambios no controlados.",
"-Añadir una fecha inventada al ID, p. ej. `claude-opus-5-5-20260401` || Los IDs actuales no llevan fecha; uno inventado devuelve 404.",
"-Fijar la cabecera `anthropic-version` || Fija la versión de la API, no del modelo.",
],
"https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions",
),
(
"La respuesta llega con HTTP 200 y `stop_reason: \"refusal\"`. Tu código la registra como error de red y reintenta 3 veces con la misma entrada. ¿Qué deberías hacer?",
[
"+Tratarla como resultado válido: leer `stop_details` y aplicar un fallback de modelo o reformular, no reintentar igual || Es una decisión del clasificador de seguridad; repetir la misma entrada suele dar lo mismo.",
"-Aumentar `max_tokens` || La negativa no depende del límite de salida.",
"-Reintentar con backoff exponencial más largo || No es un error transitorio.",
"-Rotar la API key || La negativa no está relacionada con la autenticación.",
],
"https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons",
),
(
"Un endpoint genera informes de hasta 60 000 tokens sin streaming y a veces falla por timeout HTTP. ¿Qué cambio recomiendas?",
[
"+Usar streaming (y, si no necesitas los eventos, el helper que devuelve el mensaje final) || El streaming evita timeouts en peticiones con salidas largas.",
"-Bajar `max_tokens` a 4 096 || Cortaría los informes.",
"-Reintentar indefinidamente || Fallará igual por la duración de la petición.",
"-Pasar a la Batch API para todas las peticiones interactivas || Batch no es para respuestas que el usuario espera.",
],
"https://platform.claude.com/docs/en/build-with-claude/streaming",
),
(
"En un bucle de tool use, tu código añade tras los `tool_result` un bloque de texto \"Aquí tienes los resultados\". Claude empieza a devolver respuestas vacías con `end_turn`. ¿Qué lo corrige?",
[
"+Enviar solo los bloques `tool_result` en ese mensaje de usuario, sin texto añadido detrás || El texto tras el `tool_result` enseña al modelo que el turno ha terminado.",
"-Subir el effort a `max` || No es un problema de profundidad de razonamiento.",
"-Usar `tool_choice: {\"type\": \"any\"}` para obligarlo a seguir || Además de no arreglar la causa, devuelve 400 en Opus 5.5.",
"-Pedir en el system prompt que nunca responda vacío || Ataca el síntoma; la causa es la estructura del mensaje.",
],
"https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons",
),
(
"Ves en los logs `stop_reason: \"pause_turn\"` en peticiones que usan la server tool de búsqueda web. ¿Qué haces?",
[
"+Reenviar la conversación con la respuesta tal cual como turno assistant para que Claude continúe || `pause_turn` indica que el bucle de server tools alcanzó su límite de iteraciones, no el final.",
"-Mostrar la respuesta al usuario como final || Puede estar incompleta.",
"-Añadir un mensaje de usuario \"continúa\" y descartar la respuesta pausada || Hay que reenviar el contenido pausado; descartarlo pierde el trabajo.",
"-Tratarlo como un 429 y esperar || No es un error de rate limit.",
],
"https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons",
),
(
"Tienes un ITPM de 2 000 000 en Opus 5.5 y un 80 % de los tokens de entrada son lecturas de caché. ¿Qué afirmación es correcta?",
[
"+Las lecturas de caché no cuentan para el ITPM, así que el rendimiento efectivo de entrada puede ser varias veces mayor que 2 M/min || El rate limit de entrada es consciente de la caché en los modelos actuales.",
"-Las lecturas de caché cuentan el doble para compensar || No cuentan.",
"-El ITPM solo cuenta `output_tokens` || ITPM es de entrada; la salida es OTPM.",
"-La caché reduce el coste pero nunca afecta a los rate limits || Sí afecta: `cache_read_input_tokens` no cuenta para ITPM.",
],
"https://platform.claude.com/docs/en/api/rate-limits",
),
(
"Tu servicio tenía tráfico mínimo y de golpe recibe una campaña con 30× más peticiones. Empiezan 429 aunque estás muy por debajo de tus límites de tier. ¿Qué es lo más probable?",
[
"+Un *ramp limit* por el aumento brusco de tráfico; hay que subir gradualmente o pedir más capacidad || La API limita incrementos repentinos aunque estés dentro de tus límites nominales.",
"-La API key ha caducado || Daría 401, no 429.",
"-El prompt es demasiado largo || Daría 400 o 413, no 429.",
"-El modelo está retirado || Daría un error de modelo no encontrado, no 429.",
],
"https://platform.claude.com/docs/en/api/rate-limits",
),
(
"Un desarrollador implementa reintentos así: captura cualquier excepción del SDK y reintenta 5 veces. Para errores 400 y 401 esto consume tiempo y cuota sin éxito. ¿Qué política es correcta? (Elige 2)",
[
"+Reintentar solo errores transitorios: 408/409/429/5xx/529, conexión y timeout || Coinciden con lo que el SDK considera reintentable.",
"+No reintentar 400, 401, 403, 404 o 413: corregir la petición o la configuración || Son errores deterministas.",
"-Reintentar todos los errores porque las respuestas no son deterministas || El no-determinismo es del modelo, no de la validación de la petición.",
"-Reintentar 401 tras unos segundos porque la clave puede reactivarse sola || Una clave inválida o caducada no se reactiva sola.",
"-Desactivar los reintentos del SDK y no reintentar nunca || Perderías la recuperación ante fallos transitorios.",
],
"https://platform.claude.com/docs/en/api/errors",
),
(
"Un equipo comparte un monorepo con Claude Code. Quieren que todos usen el mismo modelo fijado y las mismas reglas de permisos, pero que cada desarrollador pueda probar otro modelo sin tocar git. ¿Dónde va cada cosa?",
[
"+Modelo y permisos comunes en `.claude/settings.json` (commiteado); las pruebas personales en `.claude/settings.local.json` || El local tiene más precedencia que el de proyecto y no se commitea.",
"-Todo en `~/.claude/settings.json` de cada desarrollador || No se comparte con el equipo ni se versiona.",
"-Modelo en CLAUDE.md || CLAUDE.md da instrucciones; no configura el modelo.",
"-Todo en managed settings || Managed impide los overrides personales que se piden.",
],
"https://code.claude.com/docs/en/settings",
),
(
"Quieres versionar y desplegar cambios de prompt con la misma seguridad que el código. ¿Qué práctica encaja mejor con un SDLC sano?",
[
"+Prompts en el repositorio, revisados en PR y validados por una suite de evals de regresión en CI antes de desplegar || Trata el prompt como código con pruebas automáticas.",
"-Editar el prompt en caliente desde una consola de producción || Sin revisión ni regresión.",
"-Guardar el prompt en la propia API key || No existe esa funcionalidad.",
"-Cambiar el prompt solo cuando cambie el modelo || Los prompts evolucionan por muchos motivos; lo importante es la regresión.",
],
"https://platform.claude.com/docs/en/test-and-evaluate/develop-tests",
),
(
"Una integración devuelve 413 `request_too_large` al enviar varios PDFs grandes en una petición a la Messages API. ¿Qué haces?",
[
"+Reducir el tamaño de la petición: subir los ficheros con la Files API y referenciarlos, o dividir el trabajo || La Messages API tiene un límite de tamaño de petición; la Files API admite ficheros mayores.",
"-Reintentar con backoff || El tamaño no cambia entre reintentos.",
"-Pedir un aumento de rate limit || 413 no es un rate limit.",
"-Usar streaming || El streaming afecta a la respuesta, no al tamaño de la petición.",
],
"https://platform.claude.com/docs/en/api/errors",
),
(
"En una petición con streaming quieres saber cuántos tokens de salida se usaron en total. ¿Dónde lo lees?",
[
"+En el `usage` del evento `message_delta` (acumulado) o en el mensaje final del helper del SDK || `message_start` solo trae el uso inicial.",
"-En `message_start`, que trae el uso final || En `message_start` la salida aún no se ha generado.",
"-Sumando los caracteres de los `text_delta` || Caracteres no son tokens.",
"-En `content_block_stop` || No incluye el uso.",
],
"https://platform.claude.com/docs/en/build-with-claude/streaming",
),
(
"Un pipeline necesita extraer campos de facturas y el código cae cuando la salida incluye prosa antes del JSON. ¿Qué es lo más robusto?",
[
"+Usar salida estructurada (`output_config.format` con JSON Schema) y comprobar `stop_reason` antes de usar el resultado || La decodificación restringida garantiza el esquema; `max_tokens` o `refusal` aún pueden impedirlo.",
"-Hacer prefill del turno assistant con `{` || El prefill devuelve 400 en los modelos actuales.",
"-Añadir \"responde SOLO JSON\" en mayúsculas || Mejora la tasa pero no garantiza el formato.",
"-Buscar la primera llave con una regex y confiar en ello || Frágil ante JSON anidado o truncado.",
],
"https://platform.claude.com/docs/en/build-with-claude/structured-outputs",
),
]
