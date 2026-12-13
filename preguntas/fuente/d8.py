# Dominio 8 · Tools and MCP (10 %) — 15 preguntas
DOMINIO = "d8"
TITULO = "Tools and MCP"

PREGUNTAS = [
(
"Un agente de soporte llama a `get_order_status` con el nombre del cliente en `order_id` cuando el usuario no da el número de pedido. La descripción actual es \"Obtiene el estado de un pedido\". ¿Qué cambio es el más eficaz?",
[
"+Reescribir la descripción: formato de `order_id` con ejemplo, que pida el ID si falta, y devolver un error estructurado si llega un valor inválido || La descripción de la tool es lo que guía la invocación correcta.",
"-Añadir una regla genérica en el system prompt || Menos eficaz que la descripción de la propia tool.",
"-Forzar `tool_choice` a esa tool || Fuerza la llamada (incluso sin ID) y además devuelve 400 en Opus 5.5.",
"-Crear otra tool que busque pedidos por nombre || Cambia el diseño sin arreglar la ambigüedad.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools",
),
(
"Una tool `leer_logs` devuelve 20 000 líneas por llamada y el agente se vuelve lento y caro. ¿Qué diseño de respuesta es mejor?",
[
"+Filtrar/paginar en la tool y devolver solo lo relevante con indicación de truncado (p. ej. \"20 de 3 120; usa `page`\") || Respuestas mínimas y accionables.",
"-Devolver todo y confiar en la ventana de 1M || Coste y ruido.",
"-Comprimir las líneas en base64 || El modelo no puede usarlo mejor y sigue ocupando tokens.",
"-Devolver solo \"OK\" || Pierde la información necesaria.",
],
"https://www.anthropic.com/research/writing-tools-for-agents",
),
(
"Una tool externa falla por timeout. ¿Cómo debe devolverse al modelo?",
[
"+Un `tool_result` con el mismo `tool_use_id`, `is_error: true` y un mensaje claro de qué falló y qué puede intentar || El modelo puede recuperarse o informar al usuario.",
"-No devolver nada para esa llamada || Rompe el bucle: cada `tool_use` necesita su `tool_result`.",
"-Lanzar una excepción y cortar la conversación || Pierdes la posibilidad de recuperación.",
"-Devolver un resultado vacío como si fuese correcto || El modelo asumirá que no hay datos.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls",
),
(
"En MCP, ¿quién controla cada primitiva de servidor?",
[
"+Tools: el modelo; resources: la aplicación/usuario; prompts: el usuario || Es el modelo de control de la especificación.",
"-Tools: el usuario; resources: el modelo; prompts: la aplicación || Invertido.",
"-Todas las controla el modelo || Resources y prompts no son controlados por el modelo.",
"-Todas las controla el servidor || El servidor las expone; no decide su uso.",
],
"https://modelcontextprotocol.io/specification/latest",
),
(
"Tres equipos con hosts distintos (Claude Code, una app web y un agente con Agent SDK) necesitan consultar el CRM corporativo con autenticación por usuario. ¿Qué eliges?",
[
"+Un servidor MCP remoto con transporte Streamable HTTP y autorización OAuth || Reutilizable por varios hosts, con despliegue y auth propios.",
"-Copiar una tool propia en cada aplicación || Duplicación y mantenimiento triple.",
"-Un servidor MCP stdio en el portátil de cada usuario con la contraseña del CRM en el fichero || Inseguro y no escala.",
"-Una Skill con las credenciales dentro || Las Skills no son un mecanismo de acceso autenticado a sistemas externos.",
],
"https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization",
),
(
"Tu servidor MCP stdio funciona al ejecutarlo a mano, pero Claude Code no consigue conectarse y el cliente recibe mensajes corruptos. El servidor imprime logs con `print()`. ¿Qué pasa?",
[
"+En stdio, stdout es el canal JSON-RPC; los logs deben ir a stderr || Cualquier texto extra en stdout rompe el protocolo.",
"-Falta OAuth || Stdio usa credenciales del entorno, no OAuth.",
"-Stdio no funciona en Windows || Sí funciona.",
"-Claude Code solo admite HTTP || Admite stdio y HTTP.",
],
"https://modelcontextprotocol.io/specification/2026-07-28/basic/transports",
),
(
"Lees un tutorial que dice que todo cliente MCP debe empezar con `initialize`/`initialized` y negociar capacidades una vez por conexión. Según la revisión 2026-07-28, ¿qué es correcto?",
[
"+El protocolo pasa a ser sin estado: versión y capacidades viajan en `_meta` de cada petición; el handshake antiguo se mantiene solo por compatibilidad con versiones anteriores || Cambio clave de la revisión actual.",
"-Sigue siendo obligatorio el handshake en todas las versiones || Ya no lo es en la revisión actual.",
"-MCP dejó de usar JSON-RPC || Sigue usando JSON-RPC 2.0.",
"-Las capacidades se configuran en el host y nunca se envían || Se envían en `_meta`.",
],
"https://modelcontextprotocol.io/specification/latest",
),
(
"El equipo quiere que Claude siga el \"procedimiento de alta de cliente\" (pasos, plantillas y un script de validación) solo cuando se trate de un alta, sin cargar todo eso en cada conversación. ¿Qué mecanismo encaja?",
[
"+Una Skill con `SKILL.md`, plantillas y el script como ficheros de apoyo || Divulgación progresiva: solo nombre y descripción hasta que se usa.",
"-Un servidor MCP con un prompt || Útil para plantillas invocadas por el usuario, pero no empaqueta conocimiento procedimental con scripts bajo demanda.",
"-Todo en el system prompt || Se cargaría siempre.",
"-Una tool propia por cada paso || Fragmenta un procedimiento en llamadas sin contexto.",
],
"https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview",
),
(
"Necesitas que Claude busque información actualizada en la web y cite fuentes dentro de una petición a la Messages API. ¿Qué opción es la adecuada?",
[
"+La server tool de búsqueda web, que ejecuta Anthropic y devuelve resultados con citas || Ya existe; no hace falta construirla.",
"-Una tool propia que haga scraping de un buscador || Más código, mantenimiento y riesgos.",
"-Pedir al modelo que use su conocimiento de entrenamiento || No está actualizado.",
"-Un servidor MCP local stdio para cada usuario || Innecesario para una capacidad integrada.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview",
),
(
"Un agente tiene 250 tools de varios sistemas y la precisión al elegir la tool correcta cae, además del coste de tokens. ¿Qué DOS medidas ayudan? (Elige 2)",
[
"+Tool search con `defer_loading` para cargar solo las definiciones relevantes || Reduce tokens y confusión.",
"+Nombres con espacio de nombres y descripciones que delimiten cuándo usar cada una || Mejora la selección.",
"-Juntar todas en una tool genérica con un parámetro `accion` libre || Pierde esquema y claridad.",
"-Forzar con `tool_choice` la tool correcta en cada turno || No sabes de antemano cuál es; además 400 en varios modelos actuales.",
"-Quitar las descripciones para ahorrar tokens || Empeora la selección.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool",
),
(
"Una tool `borrar_cliente` es irreversible. ¿Qué patrón de diseño recomiendas?",
[
"+Patrón de aprobación: la tool propone la acción y solo se ejecuta tras confirmación humana o una política determinista; si se deniega, `tool_result` con error claro || Protege acciones irreversibles.",
"-Ejecutar directamente porque el modelo es fiable || Riesgo inaceptable ante errores o inyecciones.",
"-Esconder la tool en la descripción de otra || Ofuscación, no control.",
"-Pedir en el system prompt que no la use nunca || Probabilístico; si nunca debe usarse, no la expongas.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls",
),
(
"Quieres que los argumentos de una tool cumplan siempre su esquema (tipos y campos obligatorios). ¿Qué configuras?",
[
"+`strict: true` en la definición de la tool, con `additionalProperties: false` en el esquema || Garantiza que el input valide contra el esquema.",
"-`tool_choice: {\"type\": \"any\"}` || Fuerza el uso, no la validez; y 400 en Opus 5.5.",
"-Validación con una regex en el system prompt || Probabilístico.",
"-`disable_parallel_tool_use: true` || Limita llamadas paralelas, no valida.",
],
"https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use",
),
(
"Quieres compartir con tu equipo un servidor MCP en Claude Code, versionado en el repo, sin incluir el token de acceso en git. ¿Qué haces?",
[
"+Añadirlo con scope `project` (`.mcp.json`) usando expansión `${VAR}` para el token, que cada uno define en su entorno || Compartido y sin secretos en el repo.",
"-Scope `local` con el token escrito || No se comparte.",
"-Escribir el token directamente en `.mcp.json` || Filtra el secreto en git.",
"-Pedir a cada uno que lo configure en CLAUDE.md || CLAUDE.md no configura MCP.",
],
"https://code.claude.com/docs/en/mcp",
),
(
"Desde la Messages API quieres que Claude use las tools de un servidor MCP remoto sin implementar un cliente MCP propio. ¿Qué necesitas?",
[
"+El MCP connector: `mcp_servers` con la URL del servidor y un `mcp_toolset` en `tools` que lo referencie, con la cabecera beta correspondiente || Hacen falta ambas partes.",
"-Solo listar la URL en el system prompt || El modelo no se conecta por sí mismo.",
"-Un servidor stdio local || El connector trabaja con servidores remotos por URL.",
"-Usar la server tool de web fetch apuntando al servidor MCP || No habla el protocolo MCP.",
],
"https://platform.claude.com/docs/en/agents-and-tools/mcp-connector",
),
(
"Tu backend tiene una función de cálculo de tarifas que solo usa tu aplicación de reservas en una llamada concreta. ¿Qué mecanismo es más apropiado?",
[
"+Una tool propia (function calling) definida en esa aplicación || Lógica específica de una app; MCP añadiría despliegue y mantenimiento innecesarios.",
"-Un servidor MCP HTTP con OAuth || Sobredimensionado para un único consumidor.",
"-Una Skill || Es conocimiento procedimental, no una función de tu backend.",
"-Una server tool de Anthropic || No existe para tu lógica propia.",
],
"https://code.claude.com/docs/en/features-overview",
),
]
