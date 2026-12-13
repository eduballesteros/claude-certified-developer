# Guía del examen CCDV-F en español

> Versión en español, redactada con mis palabras, de la **Exam Guide v1.1** (vigente desde el 7-dic-2026, código CCDVF).
> No es una traducción oficial. Si algo no coincide, manda el original: [Exam Guide v1.1 (PDF oficial)](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf).
> Los nombres de API, eventos y productos se dejan en inglés, que es como aparecen en el examen.

---

## 1. Qué certifica

La credencial **Claude Certified Developer – Foundations** acredita que sabes construir y poner en producción aplicaciones, agentes y workflows con Claude. Está pensada para desarrolladores que trabajan con las manos:

- integran Claude en aplicaciones con la **Messages API** y los SDK;
- montan agentes y workflows con el **Claude Agent SDK**;
- usan **Claude Code** para modernizar y ampliar bases de código.

Se evalúa que sepas diseñar prompts y contexto para controlar el comportamiento del modelo, construir tools propias y servidores MCP, elegir modelo y gestionar tokens por coste y latencia, evaluar y depurar fallos, y aplicar seguridad desde el diseño.

La guía es la referencia oficial para preparar el examen. Anthropic pide leerla entera antes de programar la cita.

## 2. Para qué sirve

Es una evaluación independiente de que sabes llevar una funcionalidad, un agente o un workflow con Claude desde el requisito hasta el software desplegado. Al aprobar, demuestras que sabes aplicar lo siguiente:

- Elegir entre una arquitectura de **workflow** o una **agéntica**, y construir agentes, harnesses y hooks con el Agent SDK que obliguen a ejecutar las acciones requeridas.
- Integrar Claude con la Messages API y los SDK: tool use, streaming, salida estructurada, prompt caching, batch y manejo robusto de errores.
- Operar y ampliar **Claude Code**: precedencia de configuración, modos de permisos, Skills, plugins, hooks y subagentes.
- Construir **evaluaciones**: jueces LLM calibrados, golden sets y diagnóstico de fallos a partir de trazas.
- Elegir **nivel de modelo** y opciones de thinking, y optimizar coste y latencia con caching, batch y presupuestos de tokens.
- Diseñar **prompts y contexto** para controlar el comportamiento, evitar la deriva, blindar el parseo de la salida y anclar las respuestas en los documentos aportados.
- Defenderse de la **prompt injection** con guardarraíles deterministas por capas, mínimo privilegio y buen manejo de credenciales.
- Construir **tools propias y servidores MCP**, y elegir bien entre tools integradas, tools propias, Skills y MCP.

## 3. A quién va dirigida

A perfiles técnicos que construyen e integran productos con Claude: ingenieros de software, ingenieros de IA/ML, desarrolladores full-stack y backend, e ingenieros de soluciones. De cualquier sector, por ejemplo salud, retail, fintech o SaaS empresarial.

El candidato típico:

- tiene **de 1 a 5 años** de experiencia en ingeniería de software y **al menos 6 meses** trabajando con Claude;
- domina Python y/o TypeScript, REST, JSON y la línea de comandos;
- entiende los fundamentos de los LLM, los agentes, la gestión de contexto y MCP;
- usa con frecuencia la Claude Developer Platform (Messages API, Agent SDK, **Claude Managed Agents**), Claude Code en todas sus superficies (CLI, escritorio, IDE, web y móvil) y MCP;
- se mueve con soltura en código de producción, CI/CD (Git, GitHub Actions) y entornos corporativos con políticas de IT restrictivas.

Se espera que entienda dos tipos de compromisos: al elegir modelo (coste, latencia, capacidad) y al elegir mecanismo para dar capacidades a Claude (tools integradas, tools propias, Skills, MCP).

## 4. Datos del examen

| Concepto | Valor |
|---|---|
| Código | CCDVF |
| Preguntas | **70**, de las que **60 puntúan**. Las 10 que no puntúan no se distinguen de las demás |
| Formato | Opción múltiple basada en escenarios. Cada pregunta indica cuántas respuestas hay que marcar |
| Tiempo | **120 minutos** |
| Modalidad | Con supervisión: online (OnVUE) y/o en centro Pearson |
| Requisitos previos | Ninguno |
| Nota de corte | **720** en una escala de 100 a 1.000 |
| Precio | **125 USD** |
| Validez | 12 meses desde que se concede |
| Resultado | Apto/no apto con la puntuación escalada, más el % de aciertos por dominio |

## 5. Temario (blueprint)

Los pesos indican qué proporción aproximada de las preguntas puntuables sale de cada dominio. Salen de un análisis de tareas del puesto y de encuestas de validación.

| # | Dominio | Peso | ≈ preguntas de 60 |
|---|---|---|---|
| 1 | Agents and Workflows | 17 % | 10 |
| 2 | Applications and Integration | 20 % | 12 |
| 3 | Claude Code | 8 % | 5 |
| 4 | Eval, Testing, and Debugging | 10 % | 6 |
| 5 | Model Selection and Optimization | 12 % | 7 |
| 6 | Prompt and Context Engineering | 15 % | 9 |
| 7 | Security and Safety | 8 % | 5 |
| 8 | Tools and MCP | 10 % | 6 |

*(La columna de preguntas es una estimación mía a partir de los pesos; la guía no la da.)*

### Dominio 1 · Agents and Workflows (17 %)

- **Elegir arquitectura y entorno de ejecución.** Decidir si unos requisitos de negocio, una tolerancia a errores y unas restricciones de auditoría piden un workflow o un agente. Elegir el orquestador y cómo repartir el trabajo en subagentes. Decidir dónde se ejecuta: en un harness propio o en un runtime gestionado y aislado (*sandbox*).
- **Construir con el Agent SDK y usar hooks.** Escribir y corregir definiciones de agentes, bucles y harnesses propios, y configuraciones de hooks, de modo que las acciones obligatorias se ejecuten **siempre**, no cuando el modelo lo decida.
- **Diagnosticar patrones de agente.** Ante una traza o la descripción de un agente que se porta mal, encontrar qué patrón falta o está mal aplicado (fin del bucle de tool use, aislamiento de subagentes, memoria, gestión de la ventana de contexto…) y elegir el que lo corrige.

### Dominio 2 · Applications and Integration (20 %)

- **Mecánica de la Messages API.** Usar correctamente la estructura de mensajes, tool use, streaming, visión, thinking, prompt caching, salida estructurada y stop reasons. Elegir entre procesamiento en tiempo real y batch.
- **Frontera de la aplicación y comportamiento por superficie.** Evaluar un diseño en tres aspectos: cómo interpreta Claude las instrucciones en cada superficie, qué contenido cruza la frontera de la aplicación, y si las decisiones de esquema y de sesión cumplen los requisitos.
- **Configuración e integración en el ciclo de desarrollo.** Deducir la configuración correcta de un sistema a partir de sus artefactos: ficheros CLAUDE.md, settings.json, versión fijada del modelo, versionado de prompts, dependencias de plugins e integración en CI. Saber cómo afecta un cambio de configuración a cada entorno.
- **Integración robusta.** Encontrar el defecto en código de integración que falla o funciona mal a partir de su salida de error, y elegir una corrección que respete la semántica de errores documentada. Defectos típicos:
  - eventos de streaming mal gestionados, sobre todo el evento final;
  - reintentos y fallbacks que no distinguen las clases de error de Anthropic: rate limit, overloaded, petición inválida y timeout;
  - ingesta defectuosa de varios formatos con la **Files API**.

### Dominio 3 · Claude Code (8 %)

- **Operar Claude Code.** Usarlo bien en CLI, escritorio, IDE, web y móvil: gestión de sesiones, jerarquía y precedencia de CLAUDE.md, settings.json, modos de permisos, modos headless y streaming, y comandos integrados.
- **Personalizar y ampliar.** Analizar un flujo de trabajo repetitivo de un equipo y elegir el mecanismo de extensión que encaja: Skill, plugin, fichero de Rules, hook, subagente o slash command. Después, escribirlo y empaquetarlo para distribuirlo.

### Dominio 4 · Eval, Testing, and Debugging (10 %)

- **Diseñar evaluaciones.** Construir una evaluación que mida un objetivo de calidad concreto: jueces LLM calibrados con datos etiquetados por personas, golden sets, tests de regresión y comprobaciones de comportamiento. Elegir métricas defendibles.
- **Diagnosticar fallos.** A partir de un fragmento de traza o una reproducción:
  - identificar el tipo de fallo: alucinación, rechazo, quedarse corto actuando (*under-acting*), pérdida de contexto, deriva de formato o salida inconsistente;
  - aislar si el problema está en la capa de integración o en la salida del modelo;
  - elegir una solución que ataque la **causa**, no el síntoma.

### Dominio 5 · Model Selection and Optimization (12 %)

- **Mecánica de generación y opciones del modelo.** Entender tokens, ventana de contexto, muestreo y no determinismo, y opciones como el thinking adaptativo y los niveles de effort. Con eso, predecir, explicar y controlar un comportamiento observado.
- **Elegir nivel de modelo y planificar versiones nuevas.** Comparar niveles de modelo en calidad, latencia y coste frente a los requisitos y las restricciones que mandan, y justificar la elección. Prever cambios de comportamiento entre versiones del modelo con evaluaciones de regresión.
- **Diagnosticar y optimizar coste.** Analizar datos de uso o de coste, encontrar qué lo dispara, elegir la optimización adecuada y cuantificar su efecto. Las optimizaciones a conocer:
  - prompt caching, con breakpoints simples, por capas y deslizantes, y dónde colocarlos;
  - batch;
  - presupuestos de tokens.

### Dominio 6 · Prompt and Context Engineering (15 %)

- **Gestionar el contexto en sesiones largas.** Ante un contexto inflado o una deriva en una sesión o un agente de larga duración, elegir la técnica que recupera el comportamiento esperado: compactación, poda de la salida de tools, aislamiento en subagentes o criterios para empezar una sesión nueva.
- **Revisar prompts.** Cerrar, y mantener cerrada, la diferencia entre la salida esperada y la real que han destapado las evaluaciones de regresión. Herramientas:
  - claridad de las instrucciones;
  - qué va en el system y qué en el user;
  - ejemplos zero-, one- o few-shot;
  - restricciones de salida;
  - saneamiento de la entrada.
- **Salida estructurada y parseo defensivo.** Usar salida estructurada con validación estricta de esquema, validar la respuesta y parsear de forma defensiva el texto libre de respaldo, para que el código posterior no reciba salidas mal formadas o inesperadas.
- **Anclaje y citas.** Montar peticiones que respondan a partir de los documentos aportados, citen la fuente y digan «no encontrado» si la respuesta no está en ellos. Decidir, según el tamaño del corpus, el coste y lo actual que tenga que estar, si se mete todo en el contexto o se recuperan solo los fragmentos relevantes.

### Dominio 7 · Security and Safety (8 %)

- **Defensa frente a prompt injection y jailbreaks.** Analizar cuánto se expone un agente que procesa contenido no fiable y elegir mitigaciones por capas que eviten fugas de datos y acciones no deseadas sin romper su función.
- **Guardarraíles deterministas y mínimo privilegio.** Combinar guardarraíles por capas, mínimo privilegio y hooks como mecanismo determinista para que una acción destructiva **no pueda** ejecutarse ni siquiera con instrucciones maliciosas.
- **Claves y credenciales.** Gestionar bien las claves de la API de Anthropic en desarrollo y producción, sin que ninguna salga de su ámbito:
  - usar un proxy en el servidor en vez de meter la clave en el cliente;
  - distinguir claves de workspace y claves de admin;
  - separar entornos;
  - rotar las claves y vigilar los accesos.

### Dominio 8 · Tools and MCP (10 %)

- **Diseñar tools y dar forma a su respuesta.** Implementar una tool para una necesidad de integración:
  - el esquema de la función;
  - una descripción que provoque llamadas correctas;
  - una respuesta mínima y accionable para el modelo;
  - el manejo de errores;
  - dónde se ejecuta, y un patrón de aprobación.

  Montar también el conjunto de tools pensando en el rendimiento.
- **Desarrollar e integrar servidores MCP.** Construir, desplegar e integrar un servidor MCP con sus resources, tools y prompts. Elegir transporte (stdio o HTTP) y autenticación.
- **Elegir el mecanismo de capacidad.** Comparar tools integradas, tools propias, Skills y servidores MCP para un caso de uso y justificar la elección. Criterios: dónde tiene que vivir la capacidad, quién la mantiene y cómo la descubre e invoca Claude.

## 6. Cómo prepararse (según la guía)

No hay un curso obligatorio y ningún recurso garantiza aprobar. La guía recomienda combinar experiencia práctica con esto:

1. Estudiar el temario de la sección 5 y autoevaluarse objetivo por objetivo.
2. Repasar la documentación oficial:
   - la Developer Platform: Messages API, Agent SDK y Managed Agents;
   - Claude Code: Skills, plugins, Rules, hooks y subagentes;
   - MCP;
   - las diferencias entre usar la API de Anthropic directamente y a través de plataformas cloud.
3. Construir y desplegar **al menos un agente o workflow con tools** (con el Agent SDK o con un harness propio) que tenga todo esto: tools propias o un servidor MCP, salida estructurada, prompt caching, una evaluación contra un golden set y guardarraíles deterministas.
4. Practicar las competencias clave:
   - decidir entre workflow y agente;
   - leer y escribir interacciones correctas con la Messages API;
   - diagnosticar fallos a partir de trazas y errores;
   - calibrar un juez LLM con etiquetas humanas;
   - colocar breakpoints de caché;
   - revisar un prompt que falla;
   - anclar las respuestas en documentos;
   - elegir entre tools, Skills y MCP.
5. Hacer las preguntas de muestra de la sección 7.

> En este kit, el punto 3 lo cubren los labs 02, 03, 04, 06, 07 y 08 juntos.

## 7. Preguntas de muestra (adaptadas)

Solo sirven para ver el estilo y el nivel de las preguntas; no salen del banco real. Las he resumido en español.

**Muestra 1 · D2.** Una web de soporte usa streaming. Las respuestas largas a veces se cortan a mitad de frase sin ningún error. El código pinta el texto de cada `content_block_delta`, da la respuesta por terminada en el **primer** `content_block_stop` y nunca lee el stop reason. ¿Qué cambio arregla el defecto de forma más directa?

- A. Subir el máximo de tokens de salida.
- B. Tomar `message_stop` como evento final y leer el stop reason de `message_delta`, para marcar las respuestas cortadas por el límite en lugar de mostrarlas como completas.
- C. Pasar a una petición sin streaming.
- D. Reintentar con backoff exponencial cuando la respuesta sea más corta de lo esperado.

**Muestra 2 · D5.** Un servicio de revisión de documentos manda siempre el mismo system prompt y las mismas tools (varios miles de tokens). Detrás va una política del cliente que cambia unas pocas veces al día y, al final, la pregunta del usuario. Hay **un único** breakpoint de caché, colocado después de la pregunta. Casi no hay lecturas de caché y el coste lo siguen dominando los tokens de entrada. ¿Qué cambio ahorra más sin alterar el comportamiento?

- A. Alargar la vida de la caché en ese breakpoint.
- B. Poner un breakpoint tras el system prompt y las tools, y otro tras la política, para que cada prefijo se reutilice a su ritmo.
- C. Pasar a un modelo más pequeño.
- D. Acortar el system prompt y las descripciones de las tools.

**Muestra 3 · D8.** Un agente de pedidos tiene la tool `get_order_status`, con un único parámetro obligatorio, `order_id` (string). La descripción dice solo «Looks up an order». El modelo la llama a menudo con el **nombre** del cliente, recibe un error y responde que el pedido no existe. ¿Qué revisión lo corrige de forma más fiable?

- A. Una instrucción en el system prompt: usar siempre identificadores y disculparse cuando falle la búsqueda.
- B. Reescribir la descripción: `order_id` es el identificador alfanumérico del pedido, no un nombre, con un ejemplo, y hay que pedirlo si falta. Además, devolver un error estructurado que indique el formato esperado.
- C. Forzar la llamada a la tool con `tool_choice` en cada turno.
- D. Añadir otra tool, `get_order_status_by_name`.

### Soluciones y por qué

- **Muestra 1 → B.**
  - Por qué B: `content_block_stop` cierra un bloque de contenido, no el mensaje. Si la respuesta tiene varios bloques, se corta tras el primero. Como nunca se lee el stop reason de `message_delta`, una respuesta parada por `max_tokens` se muestra como completa. El evento final es `message_stop`.
  - A reduce los cortes, pero no los detecta.
  - C esconde el fallo y se pierde el streaming.
  - D trata como fallo transitorio algo que es determinista.
- **Muestra 2 → B.**
  - Por qué B: la caché busca coincidencias exactas del prefijo hasta el breakpoint. Si el breakpoint va detrás de la pregunta, cada prefijo es distinto y nunca se reutiliza nada. Con breakpoints por capas, ordenados según lo que cambia cada parte, el bloque fijo se reutiliza entre todos los clientes y el de la política entre las preguntas de cada cliente. El modelo sigue viendo exactamente lo mismo.
  - A no sirve, porque las entradas nunca coinciden.
  - C cambia el comportamiento y la calidad.
  - D ahorra poco y también puede cambiar el comportamiento.
- **Muestra 3 → B.**
  - Por qué B: el modelo decide cómo llamar a una tool leyendo su descripción y su esquema, así que el arreglo va ahí. Nombrar el identificador, su formato y dar un ejemplo deshace la ambigüedad. Pedir el dato cuando falta cierra el camino que causaba el error. Un error estructurado permite al modelo recuperarse en lugar de rendirse.
  - A es más débil que una guía pegada a la propia tool.
  - C no cambia el argumento que pasa el modelo.
  - D amplía la superficie de la tool, puede devolver el pedido de otra persona si el nombre es ambiguo y tapa el caso de que falte el identificador.

> Patrón común a las tres: la respuesta correcta ataca la **causa** con un cambio determinista o estructural. Las incorrectas tratan el síntoma (subir límites, reintentar, cambiar de modelo, añadir texto al prompt).

## 8. Cómo se puntúa

- **Por criterio, no por comparación.** Se te mide frente a un estándar fijo, no frente a otros candidatos.
- **Nota de corte.** La fija un grupo de expertos con un estudio formal: estiman qué rendimiento cabe esperar de alguien mínimamente cualificado. Se expresa en la escala 100–1.000 y el corte es **720**.
- **Preguntas que no puntúan.** Se están probando para futuras versiones del examen, van mezcladas con las demás y no se distinguen. Dedica tiempo a todas.
- **Informe de resultados.** Dice apto o no apto, la puntuación escalada y el % de aciertos por dominio. Ese desglose solo es orientativo: el resultado depende únicamente de la puntuación total.

## 9. Inscripción y citas

1. Entra en la página de la certificación en la **Anthropic Partner Academy** y revisa los detalles.
2. Descarga la guía y lee los *Certification Terms and Conditions* y la *Certification Exam Policy*.
3. Pulsa *Register*, confirma examen y perfil, y luego *Continue to Pearson*.
4. En Pearson, elige online o centro, fecha y hora, y paga. El precio ya incluye el descuento de partner si lo tienes.
5. Si ya estabas inscrito, usa *Go to my Pearson account* para programar el examen, hacerlo o ver resultados y recibos.

**Cambios y cancelaciones:**

- **Plazos:** un examen OnVUE se puede cancelar o cambiar hasta **1 hora** antes de la cita; uno en centro, hasta **48 horas** antes. Fuera de plazo se pierde la tasa.
- **Reprogramar** mantiene el precio y el descuento.
- **Cancelar** devuelve lo pagado en Pearson, en 7 a 10 días hábiles.
- **Si pagaste en la Partner Academy antes del 12-nov-2026 a las 8:00 PT**, la devolución la hace Anthropic y puede tardar unos días más.
- **Si la devolución no llega** en 10 días hábiles, escribe a certifications-support@anthropic.com.

## 10. Normas del examen

- **Identificación:**
  - Necesitas un documento oficial con foto, vigente, con el nombre **exactamente igual** que en la inscripción.
  - El nombre se corrige en el perfil de examen de la Partner Academy antes de programar la cita.
  - Para OnVUE, el cambio se aplica casi al momento. Para un centro, se sincroniza una vez al día, así que hazlo con al menos 24 h de margen.
  - Solo puedes cambiarlo tú una vez, porque se bloquea al confirmar el perfil. Para cambios posteriores, escribe a soporte.
- **Adaptaciones:** si tienes una discapacidad o necesidad documentada, puedes pedir adaptaciones razonables a Pearson. Tienen que estar **aprobadas antes** de programar el examen.
- **Repetir el examen:**
  - Esperas 14 días tras el primer suspenso, 30 tras el segundo y 90 tras el tercero.
  - El máximo es 4 intentos en 12 meses móviles por examen.
  - Cada intento se paga.
- **No presentarse o llegar tarde:** pierdes la tasa y tienes que volver a inscribirte.

## 11. El día del examen

Tanto online como en centro:

- si es online, estar siempre a la vista del supervisor y de la webcam;
- mesa despejada: nada de apuntes, libros, móvil ni segundo monitor;
- no comunicarse con nadie;
- no capturar, copiar, fotografiar ni reproducir el contenido del examen.

Está prohibido llevar móvil, smartwatch, gafas inteligentes, auriculares, material de estudio o cualquier dispositivo de grabación. Lo que esté permitido, como papel de borrador, lo indica Pearson.

Si haces trampa, intentas acceder a recursos prohibidos o difundes contenido del examen, te pueden anular el resultado, retirar la credencial y/o vetarte en futuros exámenes.

## 12. Confidencialidad

Antes de empezar tienes que aceptar un acuerdo de confidencialidad: todo el contenido del examen (preguntas, opciones y escenarios) es propiedad de Anthropic y no se puede divulgar ni reproducir. Si no lo aceptas, la sesión termina y no se devuelve el dinero.

## 13. Validez y renovación

- La credencial dura **12 meses**, porque la tecnología cambia deprisa.
- **Renovación a tiempo:** repasas las novedades y haces una evaluación **gratuita y sin supervisión** en la Partner Academy.
- **Si caduca:** hay que repetir el examen completo y pagarlo entero.
- **Si el contenido cambia mucho:** Anthropic puede exigir el examen completo en lugar de la renovación.
- Las normas de conducta se siguen aplicando después de certificarte.

## 14. Soporte, reclamaciones y privacidad

- **Soporte de Anthropic** (certifications-support@anthropic.com): problemas para iniciar sesión o llegar a Pearson, un examen que no aparece en tu cuenta de Pearson, un descuento de partner que falta o datos del perfil que no puedes cambiar.
- **Soporte de Pearson** (pearsonvue.com/us/en/anthropic.html): incidencias el día del examen, otros problemas de pago, citas, cambios, cancelaciones, adaptaciones y resultados.
- **Reclamaciones:**
  - El plazo es de 14 días desde que te notifican la decisión. Si es por el resultado, 14 días desde la fecha del examen.
  - Se presentan a Pearson.
  - No se puede reclamar la nota de corte ni el contenido de preguntas concretas.
- **Privacidad:** los datos personales se tratan según las políticas de privacidad de Anthropic y de Pearson y la ley de protección de datos que aplique.

## 15. Versiones

| Versión | Cambio | Fecha |
|---|---|---|
| 1.0 | Primera publicación | Julio 2026 |
| 1.1 | Objetivos, descripciones y preguntas de muestra revisados | Diciembre 2026 |
