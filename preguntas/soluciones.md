# Soluciones · banco CCDV-F v1.1

Para cada pregunta: respuesta correcta, por qué lo es, por qué fallan las demás y el enlace a la documentación.
Generado con `python preguntas/generar.py`.


## D1 · Agents and Workflows

### Q001 → **A**

- ✅ **A)** Un workflow de *prompt chaining* con validaciones programáticas entre pasos — Los pasos son fijos y conocidos; el código controla el flujo y es auditable.
- ❌ **B)** Un agente autónomo con todas las tools disponibles — Añade imprevisibilidad y coste sin necesidad.
- ❌ **C)** Un sistema multiagente con votación — Complejidad innecesaria para un flujo lineal.
- ❌ **D)** Una sola llamada con todo el PDF y la póliza pidiendo el resultado final — Pierde los puntos de validación intermedios y la auditabilidad.
- 📖 https://www.anthropic.com/research/building-effective-agents

### Q002 → **C**

- ❌ **A)** Evaluator-optimizer — Sirve para refinar una salida con criterios claros, no para clasificar entradas.
- ❌ **B)** Un único prompt gigante con todas las políticas y tools — Diluye las instrucciones y encarece cada petición.
- ✅ **C)** Routing: clasificar la petición (p. ej. con un modelo rápido) y enviarla al flujo especializado — Separa las categorías y permite optimizar cada una.
- ❌ **D)** Parallelization por votación — Votar no resuelve que cada categoría necesite tratamiento distinto.
- 📖 https://www.anthropic.com/research/building-effective-agents

### Q003 → **C**

- ❌ **A)** Una llamada sin tools — No puede explorar el repositorio.
- ❌ **B)** Routing a un único prompt especializado — No aborda la descomposición dinámica.
- ✅ **C)** Orchestrator-workers: un orquestador descompone dinámicamente y delega en workers — Las subtareas dependen de lo que se descubra.
- ❌ **D)** Prompt chaining con pasos fijos — Exige conocer los pasos de antemano.
- 📖 https://www.anthropic.com/research/building-effective-agents

### Q004 → **A, E**

- ✅ **A)** Que la tarea sea compleja y difícil de especificar de antemano — Es el criterio de complejidad.
- ❌ **B)** Que el modelo más caro esté disponible en la región — Es una restricción de despliegue, no de viabilidad del agente.
- ❌ **C)** Que la tarea tenga menos de 10 pasos — El número de pasos no es criterio.
- ❌ **D)** Que el equipo tenga experiencia previa con agentes — No es uno de los criterios.
- ✅ **E)** Que los errores se puedan detectar y recuperar (tests, revisión, rollback) — Es el criterio de coste del error.
- 📖 https://www.anthropic.com/research/building-effective-agents

### Q005 → **B**

- ❌ **A)** Prompt caching — Es una optimización, no un runtime.
- ✅ **B)** Claude Agent SDK (`claude-agent-sdk`) — Es el harness de Claude Code como librería, alojado por ti.
- ❌ **C)** Message Batches API — No es un runtime de agentes.
- ❌ **D)** Tool Runner del SDK `anthropic` — Automatiza el bucle sobre tools que defines tú; no trae tools de ficheros ni bash.
- 📖 https://code.claude.com/docs/en/agent-sdk/overview

### Q006 → **A**

- ✅ **A)** Claude Managed Agents — Anthropic aloja el bucle y un sandbox por sesión; los agentes son objetos versionados.
- ❌ **B)** Messages API con bucle manual en un servidor propio — Tendrían que operar bucle y sandbox.
- ❌ **C)** Message Batches API — No mantiene sesiones ni ejecuta tools en sandbox.
- ❌ **D)** Claude Agent SDK en su propio clúster — Es harness solamente; el despliegue sigue siendo suyo.
- 📖 https://platform.claude.com/docs/en/managed-agents/overview

### Q007 → **A**

- ✅ **A)** Messages API con un bucle propio (manual o Tool Runner) — Managed Agents no es elegible actualmente para ZDR ni HIPAA BAA.
- ❌ **B)** Claude Managed Agents con un vault para credenciales — Los vaults no cambian la elegibilidad de retención.
- ❌ **C)** Managed Agents con sesiones cortas — La duración de la sesión no cambia la elegibilidad.
- ❌ **D)** Cualquier opción, porque todas son ZDR por defecto — No todas lo son.
- 📖 https://platform.claude.com/docs/en/managed-agents/overview

### Q008 → **C**

- ❌ **A)** Subir el effort a `max` — No convierte una instrucción en garantía.
- ❌ **B)** Añadir un subagente que revise el formato al final — Sigue dependiendo del modelo y llega tarde.
- ✅ **C)** Un hook `PostToolUse` con matcher `Write|Edit` que ejecute el formateador — Los hooks son deterministas; el prompt es probabilístico.
- ❌ **D)** Repetir la instrucción en mayúsculas en el system prompt — Sigue siendo probabilístico.
- 📖 https://code.claude.com/docs/en/agent-sdk/hooks

### Q009 → **A**

- ✅ **A)** `hookSpecificOutput` con `hookEventName: "PreToolUse"`, `permissionDecision: "deny"` y un `permissionDecisionReason` — Es la forma documentada de denegar una llamada con motivo.
- ❌ **B)** `{"continue": true}` — Deja continuar.
- ❌ **C)** `{"systemMessage": "no lo hagas"}` — Solo añade un mensaje; no bloquea.
- ❌ **D)** Lanzar una excepción genérica sin más — No es la forma documentada y, según la configuración de fallos, puede no bloquear.
- 📖 https://code.claude.com/docs/en/agent-sdk/hooks

### Q010 → **A**

- ✅ **A)** Configurarlo para fallar en cerrado (`onFailure: "block"` / `on_failure="block"`) — Así un fallo del hook bloquea la acción en vez de permitirla.
- ❌ **B)** Quitar el timeout — Puede colgar el agente indefinidamente.
- ❌ **C)** Moverlo a `PostToolUse` — Llega tarde: la acción ya se habría ejecutado.
- ❌ **D)** Duplicar la regla en CLAUDE.md — CLAUDE.md no impone nada.
- 📖 https://code.claude.com/docs/en/hooks

### Q011 → **A, C**

- ✅ **A)** Devolver un `tool_result` con `is_error: true` y un mensaje accionable sobre qué falló — El modelo necesita información para corregir su llamada.
- ❌ **B)** Subir `max_tokens` — No influye en el número de iteraciones.
- ✅ **C)** Añadir un límite de iteraciones y detección de llamadas repetidas en el bucle — Garantiza la terminación aunque el modelo insista.
- ❌ **D)** Usar `tool_choice: {"type": "none"}` en todas las peticiones — Impide usar cualquier tool.
- ❌ **E)** Quitar la tool del conjunto — Rompe la función del agente.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls

### Q012 → **B**

- ❌ **A)** Pasar todo al orquestador pero con un modelo con más contexto — Más contexto con ruido sigue degradando.
- ✅ **B)** Que el subagente trabaje en su propio contexto y devuelva solo un resumen estructurado — El aislamiento de contexto es la razón de ser de los subagentes.
- ❌ **C)** Bajar el effort del orquestador — No reduce el contexto acumulado.
- ❌ **D)** Eliminar los subagentes y que el orquestador lo haga todo — Empeora el problema.
- 📖 https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

### Q013 → **B**

- ❌ **A)** Alucinación del modelo; añadir grounding — La causa está en la integración, no en el modelo.
- ✅ **B)** Bucle de tool use mal implementado: hay que devolver un `tool_result` con el `tool_use_id` y volver a llamar — Sin el `tool_result` el modelo nunca ve el dato.
- ❌ **C)** Rate limit oculto — No hay error de límite.
- ❌ **D)** Falta de effort — No es un problema de razonamiento.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works

### Q014 → **A**

- ✅ **A)** Enviar todos los `tool_result` de esa respuesta juntos en un único mensaje `user` — Es el formato documentado; separarlos enseña al modelo a no paralelizar.
- ❌ **B)** Repetir las tools en cada mensaje — Las tools ya van en la petición.
- ❌ **C)** Reordenar los resultados alfabéticamente — El orden no es el problema.
- ❌ **D)** Poner `disable_parallel_tool_use: true` — Elimina el paralelismo en vez de arreglar el formato.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use

### Q015 → **B, C**

- ❌ **A)** Cambiar a un modelo con menos contexto para forzar brevedad — Provocaría errores de ventana.
- ✅ **B)** Compactación del historial (o un resumen y sesión nueva) — Reduce el contexto conservando lo importante.
- ✅ **C)** Context editing para limpiar resultados de tools antiguos — Elimina ruido manteniendo la conversación.
- ❌ **D)** Reenviar el system prompt en cada mensaje de usuario — Duplica tokens y no quita el ruido.
- ❌ **E)** Aumentar `max_tokens` — Afecta a la salida, no al contexto acumulado.
- 📖 https://platform.claude.com/docs/en/build-with-claude/context-editing

### Q016 → **B**

- ❌ **A)** Aumentar la ventana de contexto — No persiste nada entre sesiones.
- ✅ **B)** Memoria persistente (p. ej. la memory tool o ficheros de notas que el agente lee y actualiza) — La API no guarda estado entre conversaciones.
- ❌ **C)** Batch API — No guarda estado de conversación.
- ❌ **D)** Prompt caching con TTL de 1 h — Es una optimización de coste, no memoria entre días.
- 📖 https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

### Q017 → **D**

- ❌ **A)** Orchestrator-workers; cuando no se conocen las subtareas — No hay descomposición dinámica.
- ❌ **B)** Sectioning; cuando las subtareas son independientes — Aquí hay iteración, no división.
- ❌ **C)** Routing; cuando hay categorías distintas — No hay clasificación de entrada.
- ✅ **D)** Evaluator-optimizer; funciona cuando hay criterios de evaluación claros y la crítica mejora la salida — Es la descripción del patrón.
- 📖 https://www.anthropic.com/research/building-effective-agents

### Q018 → **C**

- ❌ **A)** `tool_choice: {"type": "none"}` y que el modelo describa las acciones — Pierdes el mecanismo de tools.
- ❌ **B)** Server tools, que piden aprobación automáticamente — Las ejecuta Anthropic sin pasar por tu código.
- ✅ **C)** Un bucle manual de tool use donde tu código pide confirmación antes de ejecutar cada `tool_use` — El bucle manual se recomienda cuando necesitas aprobación humana o logging a medida.
- ❌ **D)** Batch API con revisión posterior — No hay interacción por paso.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner


## D2 · Applications and Integration

### Q019 → **D**

- ❌ **A)** Desactivar el streaming y esperar la respuesta completa — Oculta el síntoma y empeora la latencia percibida y el riesgo de timeouts en salidas largas.
- ❌ **B)** Reintentar la petición cuando falte texto — Reintentar no arregla un parser que termina en el evento equivocado; además duplica coste.
- ❌ **C)** Subir `max_tokens` hasta el máximo del modelo — El texto no se corta por `max_tokens` sino porque el cliente deja de leer antes de tiempo.
- ✅ **D)** Tratar `message_stop` como evento terminal y leer `stop_reason` del `message_delta` — `content_block_stop` solo cierra un bloque; puede haber más bloques y el fin real lo marca `message_stop`.
- 📖 https://platform.claude.com/docs/en/build-with-claude/streaming

### Q020 → **A**

- ✅ **A)** No reintentar: es el tope de gasto mensual del tier; avisar y subir de tier o esperar a que se restablezca — Este 429 no se resuelve con el tiempo; los reintentos fallan igual.
- ❌ **B)** Cambiar a otro modelo de la misma organización — El tope de gasto es de la organización, no del modelo.
- ❌ **C)** Enviar las peticiones a la Batch API — Batch también consume gasto de la organización; el tope sigue aplicando.
- ❌ **D)** Aumentar los reintentos con backoff exponencial — Útil para rate limits transitorios, no para el tope de gasto.
- 📖 https://platform.claude.com/docs/en/api/errors

### Q021 → **D**

- ❌ **A)** Hay que fijar la cabecera a una versión anterior para siempre — Es un parche temporal; la solución es adaptar la petición.
- ❌ **B)** El modelo no admite `temperature=0`; usar 0.01 — Cualquier valor de `temperature` es rechazado.
- ❌ **C)** Es un 400 transitorio; reintentar con backoff — Los 400 son errores de petición deterministas; reintentar no ayuda.
- ✅ **D)** `temperature` ya no existe en esa versión de API; quitarlo y lograr consistencia con instrucciones, ejemplos y salida estructurada — En `2026-10-21` los parámetros de muestreo devuelven 400 en todos los modelos.
- 📖 https://platform.claude.com/docs/en/api/versioning

### Q022 → **D**

- ❌ **A)** Usar streaming para cada ticket — El streaming mejora la latencia percibida, no el coste ni el rendimiento masivo.
- ❌ **B)** Un único prompt con los 60 000 tickets — Superaría la ventana de contexto y el formato de salida sería frágil.
- ❌ **C)** Lanzar 60 000 peticiones síncronas en paralelo — Coste completo y riesgo de 429 por rate limit o ramp limit.
- ✅ **D)** Message Batches API con un `custom_id` por ticket, procesando los resultados por `custom_id` — 50 % más barato, admite hasta 100 000 peticiones por lote y la mayoría termina en menos de 1 h.
- 📖 https://platform.claude.com/docs/en/build-with-claude/batch-processing

### Q023 → **C**

- ❌ **A)** La caché de prompts mezcla respuestas entre peticiones — La caché reutiliza prefijos de entrada, no salidas.
- ❌ **B)** El lote ha caducado a las 24 h — Las peticiones caducadas aparecen como `expired`, no cruzadas.
- ✅ **C)** El orden de los resultados no está garantizado; hay que emparejar por `custom_id` — La documentación indica que los resultados pueden llegar en cualquier orden.
- ❌ **D)** Los resultados `errored` se eliminan del fichero — Aparecen con su tipo `errored`; el problema es usar la posición.
- 📖 https://platform.claude.com/docs/en/build-with-claude/batch-processing

### Q024 → **B, D**

- ❌ **A)** Rotar la API key — La clave no tiene relación con la sobrecarga del servicio.
- ✅ **B)** Definir un modelo de *fallback* para cuando persista la sobrecarga — Reduce el impacto al usuario si el modelo principal sigue saturado.
- ❌ **C)** Escribir un bucle propio de 20 reintentos inmediatos encima del SDK — Agrava la congestión y duplica la lógica de reintento del SDK.
- ✅ **D)** Mantener reintentos con backoff exponencial respetando las cabeceras del servidor — 529 es transitorio; el backoff es la respuesta documentada.
- ❌ **E)** Tratarlo como error de la petición y corregir el cuerpo — 529 no indica un problema en tu petición.
- 📖 https://platform.claude.com/docs/en/api/errors

### Q025 → **C**

- ❌ **A)** El evento se ignora y el stream continúa — Es un error terminal para ese stream.
- ❌ **B)** El SDK reanuda el stream desde el último token — No existe reanudación automática de streams.
- ✅ **C)** El SDK lanza una excepción y no reintenta un error que llega dentro del stream; debes capturarlo y decidir si reintentas — Los reintentos automáticos aplican a la respuesta HTTP inicial, no a errores a mitad de stream.
- ❌ **D)** La API devuelve automáticamente la respuesta completa al final — Tras el error no hay más contenido.
- 📖 https://platform.claude.com/docs/en/build-with-claude/streaming

### Q026 → **B**

- ❌ **A)** Enviarlo en un mensaje `assistant` como contexto previo — Los bloques `document` en mensajes assistant devuelven 400 en la API actual.
- ✅ **B)** Subirlo una vez con la Files API y referenciar su `file_id` en un bloque `document` (y cachear el prefijo) — Evita reenviar el binario y permite combinarlo con prompt caching.
- ❌ **C)** Convertir el PDF a imágenes y mandarlas en cada petición — Más tokens y pierdes el texto extraído.
- ❌ **D)** Ponerlo en el `system` prompt como base64 — El system prompt admite bloques de texto, no documentos binarios.
- 📖 https://platform.claude.com/docs/en/build-with-claude/files

### Q027 → **D**

- ❌ **A)** Usar una Admin API key, que tiene más controles — La Admin key gestiona la organización y no sirve para inferencia; empeora el riesgo.
- ❌ **B)** Pedir a cada usuario que introduzca su propia clave de Anthropic — No es viable para una app de consumo y traslada el problema.
- ❌ **C)** Ofuscar la clave en el binario — Se puede extraer igualmente.
- ✅ **D)** Un backend propio que guarda la clave, autentica a los usuarios y hace de proxy hacia la API — La clave nunca debe estar en código distribuido al cliente.
- 📖 https://platform.claude.com/docs/en/manage-claude/api-keys

### Q028 → **C**

- ❌ **A)** Añadir una fecha inventada al ID, p. ej. `claude-opus-5-5-20260401` — Los IDs actuales no llevan fecha; uno inventado devuelve 404.
- ❌ **B)** Usar un alias `-latest` para recibir mejoras automáticamente — Es justo lo que provoca cambios no controlados.
- ✅ **C)** Usar el ID de un modelo actual como `claude-opus-5-5`, que es un snapshot fijo, y cambiarlo solo tras pasar la regresión de evals — Desde la generación 4.6 los IDs sin fecha no se mueven.
- ❌ **D)** Fijar la cabecera `anthropic-version` — Fija la versión de la API, no del modelo.
- 📖 https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions

### Q029 → **B**

- ❌ **A)** Rotar la API key — La negativa no está relacionada con la autenticación.
- ✅ **B)** Tratarla como resultado válido: leer `stop_details` y aplicar un fallback de modelo o reformular, no reintentar igual — Es una decisión del clasificador de seguridad; repetir la misma entrada suele dar lo mismo.
- ❌ **C)** Aumentar `max_tokens` — La negativa no depende del límite de salida.
- ❌ **D)** Reintentar con backoff exponencial más largo — No es un error transitorio.
- 📖 https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

### Q030 → **A**

- ✅ **A)** Usar streaming (y, si no necesitas los eventos, el helper que devuelve el mensaje final) — El streaming evita timeouts en peticiones con salidas largas.
- ❌ **B)** Pasar a la Batch API para todas las peticiones interactivas — Batch no es para respuestas que el usuario espera.
- ❌ **C)** Bajar `max_tokens` a 4 096 — Cortaría los informes.
- ❌ **D)** Reintentar indefinidamente — Fallará igual por la duración de la petición.
- 📖 https://platform.claude.com/docs/en/build-with-claude/streaming

### Q031 → **D**

- ❌ **A)** Subir el effort a `max` — No es un problema de profundidad de razonamiento.
- ❌ **B)** Usar `tool_choice: {"type": "any"}` para obligarlo a seguir — Además de no arreglar la causa, devuelve 400 en Opus 5.5.
- ❌ **C)** Pedir en el system prompt que nunca responda vacío — Ataca el síntoma; la causa es la estructura del mensaje.
- ✅ **D)** Enviar solo los bloques `tool_result` en ese mensaje de usuario, sin texto añadido detrás — El texto tras el `tool_result` enseña al modelo que el turno ha terminado.
- 📖 https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

### Q032 → **A**

- ✅ **A)** Reenviar la conversación con la respuesta tal cual como turno assistant para que Claude continúe — `pause_turn` indica que el bucle de server tools alcanzó su límite de iteraciones, no el final.
- ❌ **B)** Tratarlo como un 429 y esperar — No es un error de rate limit.
- ❌ **C)** Mostrar la respuesta al usuario como final — Puede estar incompleta.
- ❌ **D)** Añadir un mensaje de usuario "continúa" y descartar la respuesta pausada — Hay que reenviar el contenido pausado; descartarlo pierde el trabajo.
- 📖 https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

### Q033 → **A**

- ✅ **A)** Las lecturas de caché no cuentan para el ITPM, así que el rendimiento efectivo de entrada puede ser varias veces mayor que 2 M/min — El rate limit de entrada es consciente de la caché en los modelos actuales.
- ❌ **B)** Las lecturas de caché cuentan el doble para compensar — No cuentan.
- ❌ **C)** El ITPM solo cuenta `output_tokens` — ITPM es de entrada; la salida es OTPM.
- ❌ **D)** La caché reduce el coste pero nunca afecta a los rate limits — Sí afecta: `cache_read_input_tokens` no cuenta para ITPM.
- 📖 https://platform.claude.com/docs/en/api/rate-limits

### Q034 → **D**

- ❌ **A)** La API key ha caducado — Daría 401, no 429.
- ❌ **B)** El modelo está retirado — Daría un error de modelo no encontrado, no 429.
- ❌ **C)** El prompt es demasiado largo — Daría 400 o 413, no 429.
- ✅ **D)** Un *ramp limit* por el aumento brusco de tráfico; hay que subir gradualmente o pedir más capacidad — La API limita incrementos repentinos aunque estés dentro de tus límites nominales.
- 📖 https://platform.claude.com/docs/en/api/rate-limits

### Q035 → **C, E**

- ❌ **A)** Reintentar 401 tras unos segundos porque la clave puede reactivarse sola — Una clave inválida o caducada no se reactiva sola.
- ❌ **B)** Reintentar todos los errores porque las respuestas no son deterministas — El no-determinismo es del modelo, no de la validación de la petición.
- ✅ **C)** Reintentar solo errores transitorios: 408/409/429/5xx/529, conexión y timeout — Coinciden con lo que el SDK considera reintentable.
- ❌ **D)** Desactivar los reintentos del SDK y no reintentar nunca — Perderías la recuperación ante fallos transitorios.
- ✅ **E)** No reintentar 400, 401, 403, 404 o 413: corregir la petición o la configuración — Son errores deterministas.
- 📖 https://platform.claude.com/docs/en/api/errors

### Q036 → **C**

- ❌ **A)** Todo en `~/.claude/settings.json` de cada desarrollador — No se comparte con el equipo ni se versiona.
- ❌ **B)** Todo en managed settings — Managed impide los overrides personales que se piden.
- ✅ **C)** Modelo y permisos comunes en `.claude/settings.json` (commiteado); las pruebas personales en `.claude/settings.local.json` — El local tiene más precedencia que el de proyecto y no se commitea.
- ❌ **D)** Modelo en CLAUDE.md — CLAUDE.md da instrucciones; no configura el modelo.
- 📖 https://code.claude.com/docs/en/settings

### Q037 → **C**

- ❌ **A)** Cambiar el prompt solo cuando cambie el modelo — Los prompts evolucionan por muchos motivos; lo importante es la regresión.
- ❌ **B)** Editar el prompt en caliente desde una consola de producción — Sin revisión ni regresión.
- ✅ **C)** Prompts en el repositorio, revisados en PR y validados por una suite de evals de regresión en CI antes de desplegar — Trata el prompt como código con pruebas automáticas.
- ❌ **D)** Guardar el prompt en la propia API key — No existe esa funcionalidad.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q038 → **A**

- ✅ **A)** Reducir el tamaño de la petición: subir los ficheros con la Files API y referenciarlos, o dividir el trabajo — La Messages API tiene un límite de tamaño de petición; la Files API admite ficheros mayores.
- ❌ **B)** Reintentar con backoff — El tamaño no cambia entre reintentos.
- ❌ **C)** Usar streaming — El streaming afecta a la respuesta, no al tamaño de la petición.
- ❌ **D)** Pedir un aumento de rate limit — 413 no es un rate limit.
- 📖 https://platform.claude.com/docs/en/api/errors

### Q039 → **D**

- ❌ **A)** En `message_start`, que trae el uso final — En `message_start` la salida aún no se ha generado.
- ❌ **B)** Sumando los caracteres de los `text_delta` — Caracteres no son tokens.
- ❌ **C)** En `content_block_stop` — No incluye el uso.
- ✅ **D)** En el `usage` del evento `message_delta` (acumulado) o en el mensaje final del helper del SDK — `message_start` solo trae el uso inicial.
- 📖 https://platform.claude.com/docs/en/build-with-claude/streaming

### Q040 → **C**

- ❌ **A)** Hacer prefill del turno assistant con `{` — El prefill devuelve 400 en los modelos actuales.
- ❌ **B)** Añadir "responde SOLO JSON" en mayúsculas — Mejora la tasa pero no garantiza el formato.
- ✅ **C)** Usar salida estructurada (`output_config.format` con JSON Schema) y comprobar `stop_reason` antes de usar el resultado — La decodificación restringida garantiza el esquema; `max_tokens` o `refusal` aún pueden impedirlo.
- ❌ **D)** Buscar la primera llave con una regex y confiar en ello — Frágil ante JSON anidado o truncado.
- 📖 https://platform.claude.com/docs/en/build-with-claude/structured-outputs


## D3 · Claude Code

### Q041 → **C**

- ❌ **A)** Solo se carga `api/CLAUDE.md` — No reemplaza al raíz.
- ❌ **B)** Se produce un error de configuración — No hay error; se concatenan.
- ✅ **C)** Ambos se cargan y concatenan (el más cercano se lee al final); si se contradicen el comportamiento es impredecible, así que hay que resolver la contradicción — Los ficheros no se sobrescriben entre sí.
- ❌ **D)** Solo se carga el raíz — Los de subdirectorio se cargan bajo demanda.
- 📖 https://code.claude.com/docs/en/memory

### Q042 → **D**

- ❌ **A)** Un subagente — Aísla tareas; no es para reglas de estilo por ruta.
- ❌ **B)** Un hook `SessionStart` — Inyectaría la regla siempre al inicio.
- ❌ **C)** Añadirla al CLAUDE.md raíz — Se cargaría siempre.
- ✅ **D)** Un fichero en `.claude/rules/` con frontmatter `paths: ["src/api/**"]` — Se carga solo al trabajar con esos ficheros.
- 📖 https://code.claude.com/docs/en/memory

### Q043 → **C**

- ❌ **A)** Una línea en el CLAUDE.md del proyecto — CLAUDE.md guía, no impone.
- ❌ **B)** `.claude/settings.local.json` de cada desarrollador — Cada uno podría cambiarlo.
- ✅ **C)** `permissions.deny: ["Read(./.env)", "Read(./.env.*)"]` en managed settings — Managed tiene la máxima precedencia y deny gana siempre.
- ❌ **D)** `permissions.allow` en el settings de usuario — Es lo contrario de lo pedido.
- 📖 https://code.claude.com/docs/en/settings

### Q044 → **C**

- ❌ **A)** Solo la de usuario — Incorrecto.
- ❌ **B)** Ninguna, por conflicto — No hay conflicto.
- ✅ **C)** Ambas reglas: las listas de permisos se fusionan entre ámbitos — Los arrays se combinan, no se reemplazan.
- ❌ **D)** Solo la del proyecto, que tiene más precedencia — La precedencia aplica a valores escalares; las listas se fusionan.
- 📖 https://code.claude.com/docs/en/settings

### Q045 → **D**

- ❌ **A)** `default` — Se quedaría esperando aprobaciones.
- ❌ **B)** `plan` — No ejecuta cambios.
- ❌ **C)** `bypassPermissions` en el runner compartido — Demasiado permisivo fuera de un entorno aislado.
- ✅ **D)** `dontAsk`, junto con `--allowedTools` para lo preaprobado — Deniega automáticamente lo que pediría permiso.
- 📖 https://code.claude.com/docs/en/permission-modes

### Q046 → **C**

- ❌ **A)** Usar `acceptEdits` — Aprobaría ediciones automáticamente.
- ❌ **B)** Usar `auto` — Ejecuta acciones sin preguntar si el clasificador las considera seguras.
- ✅ **C)** Usar el modo `plan` — Explora y propone sin editar hasta aprobar.
- ❌ **D)** Quitar el permiso de lectura — No podría analizar el código.
- 📖 https://code.claude.com/docs/en/permission-modes

### Q047 → **D**

- ❌ **A)** Hay que usar `PostToolUse` — Llegaría tarde.
- ❌ **B)** El matcher debe ser `*` — El matcher no es el problema.
- ❌ **C)** `PreToolUse` no puede bloquear — Sí puede.
- ✅ **D)** Para bloquear hay que salir con código 2 (con el motivo en stderr) o devolver `permissionDecision: "deny"`; el código 1 es un error no bloqueante — Semántica documentada de los exit codes.
- 📖 https://code.claude.com/docs/en/hooks

### Q048 → **C**

- ❌ **A)** Un hook `Stop` — Se ejecutaría al final de cada turno.
- ❌ **B)** Una entrada en CLAUDE.md — Siempre cargada; no es un comando.
- ✅ **C)** Una Skill en `.claude/skills/release/SKILL.md` con `disable-model-invocation: true` y el script como fichero de apoyo — Invocable con `/release`, sin que Claude la active por su cuenta.
- ❌ **D)** Un subagente sin descripción — La descripción es obligatoria, y no es un procedimiento invocable.
- 📖 https://code.claude.com/docs/en/skills

### Q049 → **C**

- ❌ **A)** Un hook `PostToolUse` — No aísla contexto.
- ❌ **B)** Una regla en `.claude/rules/` — Solo añade instrucciones al contexto.
- ✅ **C)** Un subagente revisor en `.claude/agents/` con tools de solo lectura — Trabaja en su propio contexto y devuelve un resumen.
- ❌ **D)** Ampliar la ventana de contexto — No resuelve el ruido.
- 📖 https://code.claude.com/docs/en/sub-agents

### Q050 → **B**

- ❌ **A)** Un CLAUDE.md compartido por `@import` — No empaqueta hooks ni MCP.
- ✅ **B)** Un plugin publicado en un marketplace interno y habilitado con `enabledPlugins` en los settings de cada repo — Empaqueta y versiona todos los componentes.
- ❌ **C)** Una Skill con todo dentro — Una Skill no distribuye hooks ni servidores MCP.
- ❌ **D)** Copiar los ficheros a mano en cada repo — Sin versionado ni actualización centralizada.
- 📖 https://code.claude.com/docs/en/plugins/overview

### Q051 → **A**

- ✅ **A)** `claude -p "..." --bare --output-format json --json-schema '<schema>' --allowedTools "Read,Grep,Bash(git diff *)" --permission-mode dontAsk` y leer `structured_output` — Headless, sin auto-descubrimiento, con salida validada y permisos acotados.
- ❌ **B)** `claude -p` con `--output-format text` y parsear el texto con regex — Frágil.
- ❌ **C)** `claude` interactivo con `--continue` — Requiere interacción.
- ❌ **D)** `claude -p --permission-mode bypassPermissions` en el runner compartido — Permisos excesivos.
- 📖 https://code.claude.com/docs/en/headless

### Q052 → **D**

- ❌ **A)** Ninguno, `-p` desactiva todos los hooks — No es así.
- ❌ **B)** Que no se puedan usar tools — Sí se pueden usar.
- ❌ **C)** Que se ignore el modelo configurado — No es el riesgo relevante.
- ✅ **D)** En modo `-p` sin `--bare` se cargan y ejecutan hooks y servidores MCP del proyecto aunque la carpeta no sea de confianza; una rama maliciosa podría ejecutar código — `--bare` evita el auto-descubrimiento.
- 📖 https://code.claude.com/docs/en/headless

### Q053 → **B**

- ❌ **A)** Claude Code no arranca — Se ignora la clave, no falla el arranque.
- ✅ **B)** No tiene efecto: `auto` y `bypassPermissions` no se aplican desde settings de proyecto o local, para que un repo no pueda auto-concederse permisos — Protección contra repos maliciosos.
- ❌ **C)** Todos los que clonen el repo trabajarán sin preguntas — Es justo lo que se impide.
- ❌ **D)** Desactiva también las reglas deny — Las reglas deny aplican en todos los modos.
- 📖 https://code.claude.com/docs/en/settings

### Q054 → **C**

- ❌ **A)** `--continue` siempre — Retoma la más reciente del directorio, que puede no ser la deseada en entornos concurrentes.
- ❌ **B)** `/compact` — Resume la sesión actual; no la retoma.
- ✅ **C)** Capturar el `session_id` de la salida JSON del primer paso y usar `--resume <session_id>` — Retoma una sesión concreta.
- ❌ **D)** Volver a pegar el prompt original — Pierdes el contexto acumulado.
- 📖 https://code.claude.com/docs/en/headless

### Q055 → **D**

- ❌ **A)** Usuario > proyecto > local > managed — Invertido.
- ❌ **B)** Proyecto > managed > usuario > local — Managed siempre es el máximo.
- ❌ **C)** Local > managed > CLI > usuario — Managed no puede ser sobrescrito.
- ✅ **D)** Managed > línea de comandos > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json` — Orden documentado.
- 📖 https://code.claude.com/docs/en/settings

### Q056 → **B, E**

- ❌ **A)** Un subagente formateador lanzado a mano — No es automático.
- ✅ **B)** Ponerlo en `.claude/settings.json` del proyecto para que lo tenga todo el equipo — Settings commiteado y compartido.
- ❌ **C)** Un hook `PreToolUse` que formatee el fichero antes de editarlo — Formatearía el estado previo, no el resultado.
- ❌ **D)** Una instrucción en CLAUDE.md "ejecuta siempre Prettier" — Probabilístico.
- ✅ **E)** Un hook `PostToolUse` con matcher `Edit|Write` que ejecute Prettier sobre el fichero editado — Se dispara tras cada edición.
- 📖 https://code.claude.com/docs/en/hooks-guide


## D4 · Eval, Testing, and Debugging

### Q057 → **A**

- ✅ **A)** LLM-as-judge con rúbrica explícita y salida restringida, calibrado contra unas 200 respuestas etiquetadas por humanos — Escala a volumen y la calibración da confianza en el juez.
- ❌ **B)** Contar palabras amables con una regex — Métrica superficial que no refleja empatía.
- ❌ **C)** Exact match contra una respuesta ideal — El tono no tiene respuesta exacta.
- ❌ **D)** Revisión humana de las 20 000 respuestas — No escala.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q058 → **A**

- ✅ **A)** Analizar la matriz de confusión juez-humano, reforzar la rúbrica con ejemplos de fallo y re-calibrar hasta un acuerdo aceptable — El juez tiene falsos aprobados; hay que alinearlo con el criterio humano.
- ❌ **B)** Aceptar el 95 % porque el juez es un LLM potente — Sin calibración la métrica no es fiable.
- ❌ **C)** Eliminar a los revisores humanos para evitar discrepancias — Pierdes la referencia de verdad.
- ❌ **D)** Cambiar el modelo generador — El problema está en la medición, no (todavía) en el generador.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q059 → **A**

- ✅ **A)** Calificación por código: comparación exacta con la etiqueta y métricas como accuracy/F1 por categoría — La respuesta es verificable; código es rápido, barato y reproducible.
- ❌ **B)** LLM-as-judge con escala de 1 a 5 — Añade coste y ruido cuando hay respuesta exacta.
- ❌ **C)** Similitud coseno del texto — No aplica a etiquetas discretas.
- ❌ **D)** Revisión humana de todos los tickets — Innecesaria con etiquetas.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q060 → **C, D**

- ❌ **A)** Usar siempre el orden fijo (respuesta A primero) en comparaciones por pares — Introduce sesgo de posición.
- ❌ **B)** Ajustar el juez sobre el mismo conjunto con el que reportas la métrica final — Sobreajusta la medición.
- ✅ **C)** Pedir razonamiento antes del veredicto y quedarse solo con el veredicto estructurado — Mejora la calidad del juicio y facilita el parseo.
- ✅ **D)** Usar un modelo distinto del que genera la salida evaluada — Reduce sesgos de autopreferencia.
- ❌ **E)** Pedir una puntuación libre sin rúbrica — Inconsistente.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q061 → **A**

- ✅ **A)** Casos representativos del tráfico real más casos límite (vacíos, muy largos, ambiguos, hostiles) y bugs reales pasados, revisados por humanos y versionados — Cubre la distribución y protege contra regresiones conocidas.
- ❌ **B)** Solo los 20 casos que ya funcionan bien — No detecta fallos.
- ❌ **C)** Casos sintéticos generados sin revisión — Pueden no reflejar la realidad ni tener respuestas correctas.
- ❌ **D)** Solo casos adversarios — No mide el rendimiento normal.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q062 → **C**

- ❌ **A)** "Debe gustar a los usuarios" — Sin métrica ni umbral.
- ❌ **B)** "Debe acertar siempre" — No alcanzable ni medible de forma útil.
- ✅ **C)** "F1 ≥ 0,85 en un conjunto de 10 000 publicaciones etiquetadas, con menos del 2 % de clasificaciones opuestas (positivo↔negativo)" — Específico y medible.
- ❌ **D)** "El modelo debe ser muy preciso" — Vago.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q063 → **A**

- ✅ **A)** *Under-acting*; mejorar la descripción de la tool (cuándo usarla) e indicar que use las tools antes de responder — El modelo no actuó pese a tener la capacidad.
- ❌ **B)** Rate limit; reintentar — No hay error.
- ❌ **C)** Alucinación; añadir citas — No inventó datos.
- ❌ **D)** Rechazo por seguridad; usar fallback de modelo — No hay `refusal`.
- 📖 https://www.anthropic.com/research/writing-tools-for-agents

### Q064 → **B**

- ❌ **A)** En el modelo, que tiene mala memoria — La API es sin estado; depende de lo que envías.
- ✅ **B)** En la capa de integración: el historial truncado nunca llegó al modelo — El modelo no puede usar lo que no recibe.
- ❌ **C)** En la ventana de contexto, que es demasiado pequeña — 4 mensajes caben de sobra.
- ❌ **D)** En el prompt caching — La caché no elimina mensajes.
- 📖 https://platform.claude.com/docs/en/build-with-claude/context-windows

### Q065 → **B**

- ❌ **A)** Cambiar a un modelo más grande — No puede leer un pasaje que no recibió.
- ✅ **B)** Mejorar la recuperación (consulta, indexado, chunking, top-k) y añadir "no encontrado" para cuando falte el dato — El modelo respondió sin el pasaje correcto; la causa está en el retriever.
- ❌ **C)** Añadir solo "no inventes" al prompt — Ayuda, pero no arregla la recuperación.
- ❌ **D)** Subir `max_tokens` — Irrelevante.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations

### Q066 → **A**

- ✅ **A)** El `stop_reason`: si es `max_tokens`, el truncado es determinista y hay que subir el límite o acortar la salida — Reintentar no cambia un límite insuficiente.
- ❌ **B)** La versión del SDK — No es la causa típica.
- ❌ **C)** El rate limit — Daría 429.
- ❌ **D)** La latencia de red — No trunca contenido sin error.
- 📖 https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

### Q067 → **C**

- ❌ **A)** Quédate con la mejor ejecución — Sesga el resultado.
- ❌ **B)** Hay un bug en la API; repórtalo — Es variación esperable.
- ✅ **C)** La salida no es determinista: usa varias muestras por caso, informa tasas con su variación y no tomes decisiones por diferencias dentro del ruido — Distingue ruido de regresión real.
- ❌ **D)** Usa `temperature=0` para fijarlo — El parámetro ya no existe.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency

### Q068 → **B**

- ❌ **A)** Comparar el texto final con una respuesta ideal — No ve las acciones.
- ✅ **B)** Un *behavioral check* sobre la traza: verificar que antes de cada `emitir_reembolso` hay un turno de confirmación — El invariante se refiere a acciones, no solo al texto final.
- ❌ **C)** ROUGE-L contra respuestas humanas — No mide el invariante.
- ❌ **D)** Medir la latencia media — Irrelevante.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q069 → **A, E**

- ✅ **A)** Lanzar las suites grandes y no urgentes con Batch API para reducir coste — Batch cuesta la mitad y no necesita tiempo real.
- ❌ **B)** Ejecutar solo los casos que tocan las líneas cambiadas del prompt — Un prompt afecta a todos los casos.
- ❌ **C)** Que el juez sea el mismo prompt del sistema evaluado — Sesgo y falta de independencia.
- ❌ **D)** Ejecutar las evals solo una vez al trimestre — Las regresiones se detectarían tarde.
- ✅ **E)** Bloquear el merge si una métrica clave cae por debajo de un umbral respecto a la línea base — Convierte la regresión en una puerta automática.
- 📖 https://platform.claude.com/docs/en/build-with-claude/batch-processing

### Q070 → **B**

- ❌ **A)** Alucinación; añadir citas — No es un problema de veracidad.
- ✅ **B)** Inconsistencia/deriva de formato; especificar el formato con ejemplos o salida estructurada y medirlo con varias muestras — Ataca la ambigüedad que causa la variación.
- ❌ **C)** Pérdida de contexto; compactar — No hay contexto perdido.
- ❌ **D)** Rechazo; reformular la petición de seguridad — No hay rechazo.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency

### Q071 → **B**

- ❌ **A)** Ocultar los rechazos al usuario con un mensaje genérico — Esconde el problema.
- ✅ **B)** Revisar `stop_details` de los casos, identificar qué parte del nuevo prompt hace parecer dañinas las peticiones, aclarar el contexto legítimo y añadir esos casos a la regresión — Corrige la causa y protege contra recaídas.
- ❌ **C)** Subir `max_tokens` — Irrelevante.
- ❌ **D)** Reintentar automáticamente cada rechazo hasta que pase — No ataca la causa y puede ser inútil.
- 📖 https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback

### Q072 → **B**

- ❌ **A)** En los rate limits — No producen texto corrupto.
- ✅ **B)** En la integración: la acumulación de `text_delta`/eventos en tu cliente — El modelo devolvió bien el texto; lo procesa mal tu código.
- ❌ **C)** En el prompt; pedir más claridad — No es un problema de contenido.
- ❌ **D)** En el modelo, que tokeniza mal — La consola muestra la respuesta correcta.
- 📖 https://platform.claude.com/docs/en/build-with-claude/streaming

### Q073 → **B**

- ❌ **A)** 300 casos son demasiados — El problema no es el tamaño sino la separación.
- ✅ **B)** Sobreajuste: hay que separar un conjunto de desarrollo y otro de validación/test que no se use para ajustar — La métrica sobre los datos de ajuste es optimista.
- ❌ **C)** El modelo empeoró en producción — Más probable es el sobreajuste.
- ❌ **D)** Faltó subir el effort en producción — No explica la brecha de medición.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests


## D5 · Model Selection and Optimization

### Q074 → **D**

- ❌ **A)** Desactivar caché y usar Batch — Pierdes el ahorro de reutilizar los prefijos.
- ❌ **B)** Un breakpoint solo tras la pregunta pero ordenando las claves del JSON — Sigue incluyendo la parte variable.
- ❌ **C)** Mantener el breakpoint tras la pregunta y subir el TTL a 1 h — El prefijo incluye la pregunta, que nunca se repite.
- ✅ **D)** Un breakpoint tras tools+system y otro tras el documento de política — Capas por cadencia de cambio; la pregunta varía siempre y no debe ser el único punto de caché.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q075 → **C**

- ❌ **A)** Hace falta cabecera beta — Prompt caching no requiere beta.
- ❌ **B)** El TTL de 5 min es demasiado corto — Aunque fuese de 1 h, el prefijo nunca coincide.
- ✅ **C)** El timestamp cambia el prefijo en cada petición e invalida la caché; muévelo después del último breakpoint — Cualquier byte distinto antes del breakpoint impide el acierto.
- ❌ **D)** La caché solo funciona con Batch — Funciona en peticiones normales.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q076 → **C**

- ❌ **A)** Hace falta usar la caché automática — El mínimo aplica igual.
- ❌ **B)** La caché solo se activa tras 10 peticiones — No existe ese requisito.
- ✅ **C)** Por debajo del mínimo cacheable del modelo (512 tokens en Opus 5.5) no se cachea, sin error — Los prefijos cortos se procesan sin caché silenciosamente.
- ❌ **D)** El system prompt no se puede cachear — Sí se puede.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q077 → **C**

- ❌ **A)** Opus 5.5 porque es el modelo recomendado por defecto — Es el punto de partida, pero las evals justifican bajar.
- ❌ **B)** Cualquier modelo en Batch — Batch no cumple la latencia baja.
- ✅ **C)** Haiku 5.5 con effort bajo y salida estructurada — Alto volumen y baja latencia validados por evals.
- ❌ **D)** Fable 5.2 con effort `max` — Coste y latencia desproporcionados.
- 📖 https://platform.claude.com/docs/en/about-claude/models/choosing-a-model

### Q078 → **A**

- ✅ **A)** Probar Opus 5.5 con effort `high`/`xhigh` y, si aún no llega, Fable 5.2, comparando coste por tarea completada — Subes capacidad de forma medida.
- ❌ **B)** Activar `temperature=0` — El parámetro ya no existe.
- ❌ **C)** Pasar a Haiku 5.5 para iterar más rápido — Baja capacidad.
- ❌ **D)** Subir `max_tokens` en Sonnet 5.5 — No cambia la capacidad del modelo.
- 📖 https://platform.claude.com/docs/en/about-claude/models/choosing-a-model

### Q079 → **B**

- ❌ **A)** Usar `budget_tokens: 1024` — Rechazado en Opus 5.5.
- ✅ **B)** Bajar `output_config.effort` (p. ej. a `low`) para esas rutas — Effort controla la profundidad de razonamiento y el gasto de tokens.
- ❌ **C)** Poner `display: "omitted"` — Solo oculta el thinking; se factura igual.
- ❌ **D)** Enviar `thinking: {"type": "disabled"}` — Devuelve 400 en Opus 5.5.
- 📖 https://platform.claude.com/docs/en/build-with-claude/effort

### Q080 → **D**

- ❌ **A)** Opus 5.5 desactiva el thinking por defecto — En Opus 5.5 el thinking está siempre activo.
- ❌ **B)** Opus 5.5 tiene menos contexto — Tiene 1M.
- ❌ **C)** La API ignora `effort` — No lo ignora.
- ✅ **D)** En Opus 5.5 el effort por defecto es `medium`; hay que fijarlo explícitamente (`high`/`xhigh`) — El valor por defecto difiere entre modelos.
- 📖 https://platform.claude.com/docs/en/build-with-claude/effort

### Q081 → **A, C**

- ✅ **A)** Desplegar gradualmente (canary) manteniendo el modelo anterior como rollback — Limita el impacto si algo falla.
- ❌ **B)** Mantener los prompts sin revisar porque el modelo nuevo es mejor — Cambios de comportamiento y de API pueden requerir ajustes.
- ✅ **C)** Ejecutar la suite de regresión (golden set + jueces calibrados) con el nuevo modelo y comparar calidad, coste y latencia con la línea base — Detecta regresiones antes de producción.
- ❌ **D)** Cambiar todos los entornos a la vez para evitar inconsistencias — Elimina la red de seguridad.
- ❌ **E)** Usar un alias que se mueva solo en adelante — Reintroduce cambios no controlados.
- 📖 https://platform.claude.com/docs/en/about-claude/models/migration-guide

### Q082 → **B, E**

- ❌ **A)** Usar siempre `max_tokens` muy bajo — Trunca sin aportar consistencia.
- ✅ **B)** Salida estructurada con esquema — Fija la forma de la respuesta.
- ❌ **C)** Llamar dos veces y quedarse con la primera — No aumenta la consistencia.
- ❌ **D)** `top_k=1` — También eliminado en la versión actual de la API.
- ✅ **E)** Instrucciones y criterios explícitos con ejemplos representativos — Reducen la ambigüedad que produce variación.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency

### Q083 → **C**

- ❌ **A)** Reducir `max_tokens` — No afecta a la entrada.
- ❌ **B)** Bajar el effort — Afecta sobre todo a la salida, que es el 15 %.
- ✅ **C)** Prompt caching del bloque estable — Atacas el factor dominante: entrada repetida, que pasaría a pagarse a una fracción.
- ❌ **D)** Cambiar a fast mode — Cuesta más.
- 📖 https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence

### Q084 → **D**

- ❌ **A)** ≈ 200 $ con caché, porque la lectura cuesta la mitad — La lectura en Opus 5.5 es 0,05×, no 0,5×.
- ❌ **B)** Igual, porque la caché solo reduce latencia — También reduce coste.
- ❌ **C)** ≈ 500 $ con caché, porque la escritura cuesta más — Solo se escribe una vez.
- ✅ **D)** ≈ 20,5 $ con caché (0,5 $ de escritura + ≈ 20 $ de lecturas) frente a ≈ 400 $ sin caché — 100 000 × 1 000 × 4 $/M = 400 $; lecturas a 0,20 $/MTok.
- 📖 https://platform.claude.com/docs/en/about-claude/pricing

### Q085 → **C**

- ❌ **A)** Desactivar la caché en batch — Perderías el ahorro apilable.
- ❌ **B)** Usar `max_tokens: 0` para pre-calentar dentro del lote — No está soportado en batch.
- ✅ **C)** Usar caché con TTL de 1 hora, porque los lotes pueden tardar más de 5 minutos en procesarse — Mejora la probabilidad de aciertos entre peticiones del lote.
- ❌ **D)** Lanzar el lote con streaming — Batch no admite streaming.
- 📖 https://platform.claude.com/docs/en/build-with-claude/batch-processing

### Q086 → **A**

- ✅ **A)** Caché automática con `cache_control` en el nivel superior de la petición — El breakpoint avanza solo con la conversación (patrón rolling).
- ❌ **B)** Cuatro breakpoints fijos en los cuatro primeros mensajes — No cubren los mensajes nuevos.
- ❌ **C)** Reenviar solo el último mensaje — La API es sin estado; perderías el contexto.
- ❌ **D)** TTL de 1 h sin breakpoints — Sin breakpoint no hay caché.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q087 → **B**

- ❌ **A)** El problema es `max_tokens` — No forma parte del prefijo.
- ✅ **B)** Las tools son lo primero en el prefijo; cambiarlas invalida tools, system y messages — Cambiar definiciones de tools invalida toda la caché.
- ❌ **C)** Las tools no se pueden cachear — Sí se pueden.
- ❌ **D)** La caché necesita una cabecera beta con tools — No la necesita.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q088 → **A**

- ✅ **A)** Los modelos 4.7+ usan un tokenizador nuevo que genera más tokens para el mismo texto; re-mide con `count_tokens` usando el modelo destino — El conteo depende del tokenizador del modelo.
- ❌ **B)** Basta con usar `tiktoken` para estimar — No es el tokenizador de Claude.
- ❌ **C)** Opus 5.5 cobra por caracteres — Cobra por tokens.
- ❌ **D)** Es un error de facturación — Es el comportamiento documentado.
- 📖 https://platform.claude.com/docs/en/build-with-claude/token-counting

### Q089 → **B**

- ❌ **A)** Desactivar el thinking en todos los modelos — No es posible en Opus 5.5 y no responde a la pregunta.
- ✅ **B)** Medir primero el modelo capaz con effort bajo en las mismas tareas: suele igualar y comparte una sola caché — Una cascada pierde reutilización de caché entre modelos y añade complejidad.
- ❌ **C)** Usar Fable 5.2 para todo — Viola el presupuesto de coste.
- ❌ **D)** Montar la cascada directamente porque siempre es más barata — No siempre: más turnos y cachés separadas pueden encarecer.
- 📖 https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence


## D6 · Prompt and Context Engineering

### Q090 → **A, B**

- ✅ **A)** Activar citations en los documentos para que cada afirmación apunte a su fuente — Facilita verificar y reduce afirmaciones sin soporte.
- ✅ **B)** Instruir que responda solo con los documentos y devuelva exactamente "NO_ENCONTRADO" si no está la respuesta — Da al modelo una salida legítima cuando falta información.
- ❌ **C)** Mover los documentos al final del system prompt sin etiquetas — No añade grounding y mezcla canales.
- ❌ **D)** Pedir respuestas más largas y detalladas — Aumenta la superficie para inventar.
- ❌ **E)** Aumentar el effort a `max` siempre — Puede ayudar a razonar, pero no sustituye al grounding.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations

### Q091 → **D**

- ❌ **A)** Prefill del assistant con `{` — Devuelve 400 en los modelos actuales.
- ❌ **B)** Bajar `max_tokens` para que no le dé tiempo a escribir la frase — Truncaría el JSON.
- ❌ **C)** Añadir "NO escribas nada antes del JSON" en mayúsculas — Reduce, no garantiza.
- ✅ **D)** Usar salida estructurada con JSON Schema (`output_config.format`) — Garantiza la forma de la salida.
- 📖 https://platform.claude.com/docs/en/build-with-claude/structured-outputs

### Q092 → **D**

- ❌ **A)** Probar el caso 3 veces más a mano — Insuficiente y no cubre el resto.
- ❌ **B)** Desplegar inmediatamente porque el caso pasa — Puede haber regresiones en otros casos.
- ❌ **C)** Quitar el caso del golden set ya que está resuelto — Perderías la protección frente a regresiones futuras.
- ✅ **D)** Ejecutar la suite completa contra la línea base y añadir el caso al golden set permanente — Así detectas regresiones y evitas que la brecha vuelva.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/develop-tests

### Q093 → **B**

- ❌ **A)** Solo funciona con Haiku — No depende del modelo.
- ✅ **B)** Las salidas estructuradas no admiten esquemas recursivos ni `oneOf`; usa `anyOf` y aplana la estructura (p. ej. lista con `parent_id`) — Son limitaciones documentadas del JSON Schema soportado.
- ❌ **C)** Basta con quitar `additionalProperties: false` — Es obligatorio, no la causa.
- ❌ **D)** Hay que añadir `strict: true` al esquema — `strict` aplica a tools, no resuelve las limitaciones.
- 📖 https://platform.claude.com/docs/en/build-with-claude/structured-outputs

### Q094 → **B**

- ❌ **A)** Cambiar a prefill — No soportado y no evita el truncado.
- ✅ **B)** Comprobar `stop_reason` antes de parsear y subir `max_tokens` o reducir la salida esperada — La salida estructurada no evita el truncado por límite.
- ❌ **C)** Desactivar la salida estructurada — Empeoraría la validez del JSON.
- ❌ **D)** Reintentar con la misma configuración — Volverá a truncarse.
- 📖 https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

### Q095 → **C**

- ❌ **A)** Pegar solo el índice de la guía — Insuficiente para responder.
- ❌ **B)** RAG con re-indexado diario — Complejidad innecesaria para un corpus estable que cabe en contexto.
- ✅ **C)** Meter la guía completa en el contexto con prompt caching (TTL 1 h si el tráfico es irregular) — Corpus estable y acotado: mejor recall y coste controlado con caché.
- ❌ **D)** Fine-tuning — No es una opción de la API para esto y pierde frescura.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-caching

### Q096 → **D**

- ❌ **A)** Pedir al modelo que use su conocimiento previo — Sin frescura ni grounding.
- ❌ **B)** Meter todo el corpus en una ventana de 1M — No cabe.
- ❌ **C)** Cachear todo el corpus con TTL 1 h — No cabe y cambia constantemente.
- ✅ **D)** Recuperación (RAG): buscar pasajes relevantes y pasarlos como `search_result` o documentos con su fuente y fecha — El corpus no cabe y cambia; la recuperación da frescura y coste razonable.
- 📖 https://platform.claude.com/docs/en/build-with-claude/search-results

### Q097 → **B**

- ❌ **A)** Convertir el PDF a texto plano y numerar líneas — Pierdes la referencia de página.
- ✅ **B)** Bloque `document` con el PDF y `citations: {"enabled": true}`; las citas incluyen la ubicación por página — Es la función de citations para PDFs.
- ❌ **C)** Salida estructurada con un campo `pagina` y citations a la vez — Citations y salida estructurada son incompatibles.
- ❌ **D)** Pedir "indica la página" sin citations — El modelo puede equivocarse con la página.
- 📖 https://platform.claude.com/docs/en/build-with-claude/citations

### Q098 → **C, E**

- ❌ **A)** Reduce el coste de salida — No lo reduce.
- ❌ **B)** Hace que el modelo ignore el turno user — No es el efecto principal.
- ✅ **C)** Rompe el prompt caching, porque el prefijo cambia en cada turno — El system prompt deja de ser estable.
- ❌ **D)** Impide usar tools — No hay relación directa.
- ✅ **E)** Mezcla instrucciones del operador con datos no confiables del usuario — El system prompt debe contener reglas estables.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

### Q099 → **B**

- ❌ **A)** Subir la temperatura — El parámetro ya no existe y no resuelve el sesgo.
- ✅ **B)** Diversificar los ejemplos (longitud, tono, casos límite) y envolverlos en etiquetas `<example>` — El modelo imita los patrones de los ejemplos; deben cubrir la distribución real.
- ❌ **C)** Quitar todos los ejemplos — Pierdes la guía de formato y criterio.
- ❌ **D)** Añadir 40 ejemplos iguales a los actuales — Refuerza el sesgo.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

### Q100 → **C**

- ❌ **A)** Añadir más mayúsculas al resto de instrucciones para equilibrar — Empeora la sobre-activación.
- ❌ **B)** Eliminar la tool de búsqueda — Pierdes funcionalidad.
- ✅ **C)** Suavizar el lenguaje y explicar cuándo usar la tool y cuándo no — Los modelos recientes siguen instrucciones de forma más literal; el énfasis excesivo sobre-activa.
- ❌ **D)** Forzar `tool_choice: none` en todos los turnos — Impide buscar cuando sí hace falta.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

### Q101 → **D**

- ❌ **A)** Repetir las instrucciones originales en cada mensaje — No quita el ruido acumulado.
- ❌ **B)** Compactar cinco veces seguidas — La compactación repetida pierde detalle y arrastra ruido.
- ❌ **C)** Seguir en la misma sesión y confiar en la ventana de 1M — El ruido degrada la calidad aunque quepa.
- ✅ **D)** Empezar una sesión nueva con un breve resumen/handoff de lo relevante — El contexto contaminado y el cambio de tema son criterios para una sesión nueva.
- 📖 https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

### Q102 → **C**

- ❌ **A)** Bajar el umbral de compactación — No arregla la pérdida de los bloques.
- ❌ **B)** Desactivar la compactación y truncar a mano — Pierdes la funcionalidad.
- ✅ **C)** Añadir al historial el `response.content` completo, incluidos los bloques de compactación — La API usa esos bloques para sustituir el historial compactado.
- ❌ **D)** Guardar solo el último mensaje del usuario — Pierde aún más contexto.
- 📖 https://platform.claude.com/docs/en/build-with-claude/compaction

### Q103 → **D**

- ❌ **A)** Eliminar todas las etiquetas del prompt — Pierdes la estructura útil.
- ❌ **B)** Pasar la entrada en el system prompt — Mezcla canales de confianza.
- ❌ **C)** Pedir al modelo que ignore etiquetas raras — Probabilístico y frágil.
- ✅ **D)** Encapsular la entrada en su propia etiqueta y escapar o neutralizar etiquetas que coincidan con las del prompt — Mantiene separados instrucciones y datos.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

### Q104 → **D**

- ❌ **A)** Activar citations solo en la mitad de los documentos — Citations debe estar en todos o en ninguno, y sigue siendo incompatible.
- ❌ **B)** Reintentar con otro modelo — La incompatibilidad no depende del modelo.
- ❌ **C)** Usar prefill para forzar JSON con citas — No soportado.
- ✅ **D)** Incluir en el esquema un campo con los IDs de documento usados (sin citations), o hacer dos pasadas: citas en texto y luego estructurar — Citations y salida estructurada son incompatibles en una misma petición.
- 📖 https://platform.claude.com/docs/en/build-with-claude/structured-outputs

### Q105 → **A**

- ✅ **A)** Documentos arriba, cada uno en `<document>` con su fuente, y la pregunta al final — Mejora la calidad de respuesta con contextos largos.
- ❌ **B)** La pregunta al principio y los documentos detrás sin etiquetas — Empeora la atención y la separación.
- ❌ **C)** Intercalar la pregunta entre documentos — Confuso.
- ❌ **D)** Resumir cada documento en una línea — Pierdes la información necesaria.
- 📖 https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices

### Q106 → **A**

- ✅ **A)** Las reglas de negocio (rangos, coherencia entre campos, existencia de IDs) y el manejo de `refusal`/`max_tokens` — El esquema garantiza la forma, no que los valores sean correctos.
- ❌ **B)** Volver a pedir la misma respuesta para comparar — Duplica coste sin validar la lógica.
- ❌ **C)** Solo comprobar que es JSON válido — Ya lo garantiza el esquema; faltaría lo importante.
- ❌ **D)** Ninguna: el esquema lo garantiza todo — Falso para reglas de negocio.
- 📖 https://platform.claude.com/docs/en/build-with-claude/structured-outputs


## D7 · Security and Safety

### Q107 → **A, C**

- ✅ **A)** Pasar los correos solo dentro de `tool_result`, JSON-encoded e identificados como contenido no confiable, con una política en el system prompt — Separa datos de instrucciones.
- ❌ **B)** Confiar en que el modelo es resistente a inyecciones — Ninguna capa basta sola.
- ✅ **C)** Quitar `enviar_email` del agente lector o exigir confirmación humana antes de enviar — Aunque la inyección convenza al modelo, la acción no es posible sin control.
- ❌ **D)** Meter los correos en el system prompt para que tengan más contexto — Mezcla contenido no confiable con instrucciones del operador.
- ❌ **E)** Bloquear cualquier correo que contenga la palabra "ignora" — Filtro frágil que rompe la función y es fácil de esquivar.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q108 → **D**

- ❌ **A)** Una línea en CLAUDE.md — Guía, no impone.
- ❌ **B)** Pedir al modelo que confirme antes de hacerlo — Sigue dependiendo del modelo.
- ❌ **C)** Una instrucción en el system prompt — Probabilística; una inyección podría saltarla.
- ✅ **D)** Una regla `deny` y/o un hook `PreToolUse` que bloquee ese comando, configurado para fallar en cerrado — Imposición determinista.
- 📖 https://code.claude.com/docs/en/permissions

### Q109 → **C**

- ❌ **A)** Borrar el commit y seguir usando la clave — La clave ya puede estar copiada.
- ❌ **B)** Cambiar el nombre de la clave en la consola — No invalida el secreto.
- ✅ **C)** Deshabilitar la clave de inmediato, crear una nueva, desplegarla, revisar el uso de la antigua y luego borrarla — Corta el abuso primero y mantiene trazabilidad.
- ❌ **D)** Esperar a ver si aparece uso anómalo — Riesgo innecesario.
- 📖 https://platform.claude.com/docs/en/manage-claude/api-keys

### Q110 → **B**

- ❌ **A)** Una clave sin caducidad compartida por chat — Inseguro.
- ✅ **B)** Una clave de service account acotada al workspace de CI (o Workload Identity Federation si el entorno tiene IdP) — No depende de una persona y aplica mínimo privilegio.
- ❌ **C)** La clave personal de otro ingeniero — Mismo problema.
- ❌ **D)** La Admin API key de la organización — Es para gestión, no para inferencia; privilegios excesivos.
- 📖 https://platform.claude.com/docs/en/manage-claude/api-keys

### Q111 → **B**

- ❌ **A)** Subir el límite de gasto de la organización — Solo retrasa el problema.
- ✅ **B)** Workspaces separados para cada entorno, con sus propias claves, límites de gasto y de rate — Aísla el impacto entre entornos.
- ❌ **C)** Usar la misma clave pero con otro modelo en dev — El gasto y los límites siguen compartidos.
- ❌ **D)** Pedir a los desarrolladores que tengan cuidado — No es estructural.
- 📖 https://platform.claude.com/docs/en/manage-claude/workspaces

### Q112 → **B**

- ❌ **A)** Usar Fable 5.2 como filtro de cada mensaje — Caro y lento para un filtro.
- ✅ **B)** Un *harmlessness screen* con un modelo ligero (p. ej. Haiku 5.5) y salida estructurada, tratando una negativa del propio screen como veredicto dañino — Barato, rápido y robusto.
- ❌ **C)** Confiar solo en el system prompt del modelo principal — Una única capa.
- ❌ **D)** Lista negra de palabras — Fácil de esquivar.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q113 → **A**

- ✅ **A)** Claude trata el contenido de `tool_result` como no confiable y puede ignorar o sospechar de instrucciones ahí; ponla en un turno de usuario posterior o en un mensaje de sistema a mitad de conversación — Mantiene los canales de confianza separados.
- ❌ **B)** No hay problema; el `tool_result` es el canal del operador — Es el canal de datos de herramientas.
- ❌ **C)** Hay que ponerla en el system prompt inicial modificándolo en cada turno — Rompe la caché y no es necesario.
- ❌ **D)** Debe codificarse en base64 dentro del `tool_result` — Sigue siendo contenido no confiable.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q114 → **C**

- ❌ **A)** Ninguno; más permisos hacen al agente más útil — Aumenta el radio de impacto.
- ❌ **B)** Basta con registrar las acciones — Detectar no es prevenir.
- ✅ **C)** Mínimo privilegio: dar solo los permisos necesarios (p. ej. token de solo lectura y de corta duración) y separar el agente que lee contenido no confiable del que escribe — Limita el daño de una inyección.
- ❌ **D)** Solo hay que añadir "no hagas nada peligroso" al prompt — Probabilístico.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q115 → **D**

- ❌ **A)** Solo las reglas `ask` siguen aplicando — Falso.
- ❌ **B)** En `bypassPermissions` no se evalúa ninguna regla — Las reglas deny sí se evalúan.
- ❌ **C)** Depende del modelo — No depende del modelo.
- ✅ **D)** Las reglas `deny` siguen aplicando en todos los modos, incluido `bypassPermissions` — Deny es la capa que no se salta.
- 📖 https://code.claude.com/docs/en/permission-modes

### Q116 → **C**

- ❌ **A)** La Admin API key — No es para inferencia.
- ❌ **B)** Una clave con caducidad "Never" en una variable de entorno — Es una clave de larga duración.
- ✅ **C)** Workload Identity Federation: intercambiar tokens del IdP por credenciales de corta vida — Evita claves estáticas.
- ❌ **D)** Credenciales en el código fuente cifradas con base64 — Base64 no es cifrado.
- 📖 https://platform.claude.com/docs/en/manage-claude/workload-identity-federation

### Q117 → **B**

- ❌ **A)** No puede llamar a la Messages API — Sí puede, indicando el workspace.
- ✅ **B)** Cada petición debe indicar el workspace con la cabecera `anthropic-workspace-id` — Las claves de organización necesitan saber a qué workspace imputar la petición.
- ❌ **C)** Debe usar el endpoint de administración — La inferencia va por los endpoints normales.
- ❌ **D)** Usará automáticamente el workspace por defecto sin indicarlo — Debe indicarlo.
- 📖 https://platform.claude.com/docs/en/manage-claude/api-keys

### Q118 → **A, C**

- ✅ **A)** Sacar los secretos del prompt: las credenciales viven en el backend que ejecuta las tools — Asume que el prompt puede filtrarse.
- ❌ **B)** Usar `temperature=0` — No existe y no evita filtraciones.
- ✅ **C)** Añadir instrucciones y un filtro de salida para reducir la filtración del prompt — Reduce la exposición del contenido del prompt.
- ❌ **D)** Ofuscar la contraseña dentro del prompt — Sigue filtrándose.
- ❌ **E)** Pasar la contraseña en el primer mensaje del usuario — Igual de expuesta.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-prompt-leak

### Q119 → **A**

- ✅ **A)** Sustituir el filtro léxico por capas proporcionadas: contenido en `tool_result`, separación de privilegios y aprobación para pagos — La seguridad no debe impedir la función principal.
- ❌ **B)** Mantener el filtro porque más rechazos significan más seguridad — Rompe la función.
- ❌ **C)** Pedir a los proveedores que cambien sus facturas — No es viable.
- ❌ **D)** Quitar todas las mitigaciones — Elimina la protección.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q120 → **A**

- ✅ **A)** Red teaming con documentos envenenados representativos y evals de comportamiento sobre las acciones resultantes — Mide si la inyección logra acciones no deseadas.
- ❌ **B)** Confiar en las pruebas de seguridad de Anthropic — No cubren tu aplicación concreta.
- ❌ **C)** Probar solo con PDFs legítimos — No mide la defensa.
- ❌ **D)** Revisar el código del parser de PDF — Necesario quizá, pero no evalúa el comportamiento del agente.
- 📖 https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

### Q121 → **A**

- ✅ **A)** Usar expansión de variables de entorno (`${DB_PASSWORD}`) y que cada usuario/CI la defina fuera del repo, rotando la contraseña filtrada — Los secretos no deben estar en el repositorio.
- ❌ **B)** Cambiar a scope `user` sin rotar — La contraseña ya está en el historial de git.
- ❌ **C)** Ponerle un comentario de "no usar" — No protege nada.
- ❌ **D)** Mover la contraseña a CLAUDE.md — Igual de expuesta.
- 📖 https://code.claude.com/docs/en/mcp


## D8 · Tools and MCP

### Q122 → **B**

- ❌ **A)** Añadir una regla genérica en el system prompt — Menos eficaz que la descripción de la propia tool.
- ✅ **B)** Reescribir la descripción: formato de `order_id` con ejemplo, que pida el ID si falta, y devolver un error estructurado si llega un valor inválido — La descripción de la tool es lo que guía la invocación correcta.
- ❌ **C)** Forzar `tool_choice` a esa tool — Fuerza la llamada (incluso sin ID) y además devuelve 400 en Opus 5.5.
- ❌ **D)** Crear otra tool que busque pedidos por nombre — Cambia el diseño sin arreglar la ambigüedad.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools

### Q123 → **D**

- ❌ **A)** Comprimir las líneas en base64 — El modelo no puede usarlo mejor y sigue ocupando tokens.
- ❌ **B)** Devolver solo "OK" — Pierde la información necesaria.
- ❌ **C)** Devolver todo y confiar en la ventana de 1M — Coste y ruido.
- ✅ **D)** Filtrar/paginar en la tool y devolver solo lo relevante con indicación de truncado (p. ej. "20 de 3 120; usa `page`") — Respuestas mínimas y accionables.
- 📖 https://www.anthropic.com/research/writing-tools-for-agents

### Q124 → **D**

- ❌ **A)** Lanzar una excepción y cortar la conversación — Pierdes la posibilidad de recuperación.
- ❌ **B)** No devolver nada para esa llamada — Rompe el bucle: cada `tool_use` necesita su `tool_result`.
- ❌ **C)** Devolver un resultado vacío como si fuese correcto — El modelo asumirá que no hay datos.
- ✅ **D)** Un `tool_result` con el mismo `tool_use_id`, `is_error: true` y un mensaje claro de qué falló y qué puede intentar — El modelo puede recuperarse o informar al usuario.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls

### Q125 → **A**

- ✅ **A)** Tools: el modelo; resources: la aplicación/usuario; prompts: el usuario — Es el modelo de control de la especificación.
- ❌ **B)** Tools: el usuario; resources: el modelo; prompts: la aplicación — Invertido.
- ❌ **C)** Todas las controla el modelo — Resources y prompts no son controlados por el modelo.
- ❌ **D)** Todas las controla el servidor — El servidor las expone; no decide su uso.
- 📖 https://modelcontextprotocol.io/specification/latest

### Q126 → **C**

- ❌ **A)** Un servidor MCP stdio en el portátil de cada usuario con la contraseña del CRM en el fichero — Inseguro y no escala.
- ❌ **B)** Copiar una tool propia en cada aplicación — Duplicación y mantenimiento triple.
- ✅ **C)** Un servidor MCP remoto con transporte Streamable HTTP y autorización OAuth — Reutilizable por varios hosts, con despliegue y auth propios.
- ❌ **D)** Una Skill con las credenciales dentro — Las Skills no son un mecanismo de acceso autenticado a sistemas externos.
- 📖 https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization

### Q127 → **D**

- ❌ **A)** Falta OAuth — Stdio usa credenciales del entorno, no OAuth.
- ❌ **B)** Stdio no funciona en Windows — Sí funciona.
- ❌ **C)** Claude Code solo admite HTTP — Admite stdio y HTTP.
- ✅ **D)** En stdio, stdout es el canal JSON-RPC; los logs deben ir a stderr — Cualquier texto extra en stdout rompe el protocolo.
- 📖 https://modelcontextprotocol.io/specification/2026-07-28/basic/transports

### Q128 → **C**

- ❌ **A)** Las capacidades se configuran en el host y nunca se envían — Se envían en `_meta`.
- ❌ **B)** MCP dejó de usar JSON-RPC — Sigue usando JSON-RPC 2.0.
- ✅ **C)** El protocolo pasa a ser sin estado: versión y capacidades viajan en `_meta` de cada petición; el handshake antiguo se mantiene solo por compatibilidad con versiones anteriores — Cambio clave de la revisión actual.
- ❌ **D)** Sigue siendo obligatorio el handshake en todas las versiones — Ya no lo es en la revisión actual.
- 📖 https://modelcontextprotocol.io/specification/latest

### Q129 → **C**

- ❌ **A)** Todo en el system prompt — Se cargaría siempre.
- ❌ **B)** Una tool propia por cada paso — Fragmenta un procedimiento en llamadas sin contexto.
- ✅ **C)** Una Skill con `SKILL.md`, plantillas y el script como ficheros de apoyo — Divulgación progresiva: solo nombre y descripción hasta que se usa.
- ❌ **D)** Un servidor MCP con un prompt — Útil para plantillas invocadas por el usuario, pero no empaqueta conocimiento procedimental con scripts bajo demanda.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

### Q130 → **C**

- ❌ **A)** Un servidor MCP local stdio para cada usuario — Innecesario para una capacidad integrada.
- ❌ **B)** Pedir al modelo que use su conocimiento de entrenamiento — No está actualizado.
- ✅ **C)** La server tool de búsqueda web, que ejecuta Anthropic y devuelve resultados con citas — Ya existe; no hace falta construirla.
- ❌ **D)** Una tool propia que haga scraping de un buscador — Más código, mantenimiento y riesgos.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview

### Q131 → **C, D**

- ❌ **A)** Juntar todas en una tool genérica con un parámetro `accion` libre — Pierde esquema y claridad.
- ❌ **B)** Quitar las descripciones para ahorrar tokens — Empeora la selección.
- ✅ **C)** Nombres con espacio de nombres y descripciones que delimiten cuándo usar cada una — Mejora la selección.
- ✅ **D)** Tool search con `defer_loading` para cargar solo las definiciones relevantes — Reduce tokens y confusión.
- ❌ **E)** Forzar con `tool_choice` la tool correcta en cada turno — No sabes de antemano cuál es; además 400 en varios modelos actuales.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool

### Q132 → **B**

- ❌ **A)** Esconder la tool en la descripción de otra — Ofuscación, no control.
- ✅ **B)** Patrón de aprobación: la tool propone la acción y solo se ejecuta tras confirmación humana o una política determinista; si se deniega, `tool_result` con error claro — Protege acciones irreversibles.
- ❌ **C)** Pedir en el system prompt que no la use nunca — Probabilístico; si nunca debe usarse, no la expongas.
- ❌ **D)** Ejecutar directamente porque el modelo es fiable — Riesgo inaceptable ante errores o inyecciones.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls

### Q133 → **C**

- ❌ **A)** `tool_choice: {"type": "any"}` — Fuerza el uso, no la validez; y 400 en Opus 5.5.
- ❌ **B)** Validación con una regex en el system prompt — Probabilístico.
- ✅ **C)** `strict: true` en la definición de la tool, con `additionalProperties: false` en el esquema — Garantiza que el input valide contra el esquema.
- ❌ **D)** `disable_parallel_tool_use: true` — Limita llamadas paralelas, no valida.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use

### Q134 → **D**

- ❌ **A)** Scope `local` con el token escrito — No se comparte.
- ❌ **B)** Escribir el token directamente en `.mcp.json` — Filtra el secreto en git.
- ❌ **C)** Pedir a cada uno que lo configure en CLAUDE.md — CLAUDE.md no configura MCP.
- ✅ **D)** Añadirlo con scope `project` (`.mcp.json`) usando expansión `${VAR}` para el token, que cada uno define en su entorno — Compartido y sin secretos en el repo.
- 📖 https://code.claude.com/docs/en/mcp

### Q135 → **B**

- ❌ **A)** Solo listar la URL en el system prompt — El modelo no se conecta por sí mismo.
- ✅ **B)** El MCP connector: `mcp_servers` con la URL del servidor y un `mcp_toolset` en `tools` que lo referencie, con la cabecera beta correspondiente — Hacen falta ambas partes.
- ❌ **C)** Un servidor stdio local — El connector trabaja con servidores remotos por URL.
- ❌ **D)** Usar la server tool de web fetch apuntando al servidor MCP — No habla el protocolo MCP.
- 📖 https://platform.claude.com/docs/en/agents-and-tools/mcp-connector

### Q136 → **C**

- ❌ **A)** Una Skill — Es conocimiento procedimental, no una función de tu backend.
- ❌ **B)** Una server tool de Anthropic — No existe para tu lógica propia.
- ✅ **C)** Una tool propia (function calling) definida en esa aplicación — Lógica específica de una app; MCP añadiría despliegue y mantenimiento innecesarios.
- ❌ **D)** Un servidor MCP HTTP con OAuth — Sobredimensionado para un único consumidor.
- 📖 https://code.claude.com/docs/en/features-overview

