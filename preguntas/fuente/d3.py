# Dominio 3 · Claude Code (8 %, sube desde 3,1 %) — 16 preguntas
DOMINIO = "d3"
TITULO = "Claude Code"

PREGUNTAS = [
(
"El CLAUDE.md raíz dice \"usa tabs\" y `api/CLAUDE.md` dice \"usa 2 espacios\". Un desarrollador cree que el de `api/` reemplaza al raíz al trabajar allí. ¿Qué ocurre realmente?",
[
"+Ambos se cargan y concatenan (el más cercano se lee al final); si se contradicen el comportamiento es impredecible, así que hay que resolver la contradicción || Los ficheros no se sobrescriben entre sí.",
"-Solo se carga `api/CLAUDE.md` || No reemplaza al raíz.",
"-Solo se carga el raíz || Los de subdirectorio se cargan bajo demanda.",
"-Se produce un error de configuración || No hay error; se concatenan.",
],
"https://code.claude.com/docs/en/memory",
),
(
"Una regla de estilo solo aplica al código de `src/api/**` y no quieres que ocupe contexto en otras partes del repo. ¿Qué mecanismo usas?",
[
"+Un fichero en `.claude/rules/` con frontmatter `paths: [\"src/api/**\"]` || Se carga solo al trabajar con esos ficheros.",
"-Añadirla al CLAUDE.md raíz || Se cargaría siempre.",
"-Un hook `SessionStart` || Inyectaría la regla siempre al inicio.",
"-Un subagente || Aísla tareas; no es para reglas de estilo por ruta.",
],
"https://code.claude.com/docs/en/memory",
),
(
"La empresa exige que nadie pueda leer ficheros `.env` con Claude Code, independientemente de lo que configuren los desarrolladores. ¿Dónde pones la regla?",
[
"+`permissions.deny: [\"Read(./.env)\", \"Read(./.env.*)\"]` en managed settings || Managed tiene la máxima precedencia y deny gana siempre.",
"-Una línea en el CLAUDE.md del proyecto || CLAUDE.md guía, no impone.",
"-`permissions.allow` en el settings de usuario || Es lo contrario de lo pedido.",
"-`.claude/settings.local.json` de cada desarrollador || Cada uno podría cambiarlo.",
],
"https://code.claude.com/docs/en/settings",
),
(
"`.claude/settings.json` del proyecto tiene `permissions.allow: [\"Bash(npm test *)\"]` y el settings de usuario tiene `permissions.allow: [\"Bash(git status)\"]`. ¿Qué se aplica?",
[
"+Ambas reglas: las listas de permisos se fusionan entre ámbitos || Los arrays se combinan, no se reemplazan.",
"-Solo la del proyecto, que tiene más precedencia || La precedencia aplica a valores escalares; las listas se fusionan.",
"-Solo la de usuario || Incorrecto.",
"-Ninguna, por conflicto || No hay conflicto.",
],
"https://code.claude.com/docs/en/settings",
),
(
"Ejecutas Claude Code en un job de CI sin interacción humana. Solo debe usar herramientas preaprobadas y nunca quedarse esperando un permiso. ¿Qué modo de permisos usas?",
[
"+`dontAsk`, junto con `--allowedTools` para lo preaprobado || Deniega automáticamente lo que pediría permiso.",
"-`default` || Se quedaría esperando aprobaciones.",
"-`plan` || No ejecuta cambios.",
"-`bypassPermissions` en el runner compartido || Demasiado permisivo fuera de un entorno aislado.",
],
"https://code.claude.com/docs/en/permission-modes",
),
(
"Quieres discutir y diseñar un refactor grande con Claude Code sin que modifique ningún fichero hasta que apruebes el plan. ¿Qué haces?",
[
"+Usar el modo `plan` || Explora y propone sin editar hasta aprobar.",
"-Usar `acceptEdits` || Aprobaría ediciones automáticamente.",
"-Usar `auto` || Ejecuta acciones sin preguntar si el clasificador las considera seguras.",
"-Quitar el permiso de lectura || No podría analizar el código.",
],
"https://code.claude.com/docs/en/permission-modes",
),
(
"Tu hook `PreToolUse` de tipo command detecta `rm -rf /` y termina con `exit 1`. El comando se ejecuta igualmente. ¿Por qué?",
[
"+Para bloquear hay que salir con código 2 (con el motivo en stderr) o devolver `permissionDecision: \"deny\"`; el código 1 es un error no bloqueante || Semántica documentada de los exit codes.",
"-`PreToolUse` no puede bloquear || Sí puede.",
"-El matcher debe ser `*` || El matcher no es el problema.",
"-Hay que usar `PostToolUse` || Llegaría tarde.",
],
"https://code.claude.com/docs/en/hooks",
),
(
"Tu equipo repite a menudo \"prepara la release: changelog, versión y tag\" con un script de apoyo, y quieren lanzarlo solo cuando lo pidan explícitamente con un comando. ¿Qué creas?",
[
"+Una Skill en `.claude/skills/release/SKILL.md` con `disable-model-invocation: true` y el script como fichero de apoyo || Invocable con `/release`, sin que Claude la active por su cuenta.",
"-Un hook `Stop` || Se ejecutaría al final de cada turno.",
"-Un subagente sin descripción || La descripción es obligatoria, y no es un procedimiento invocable.",
"-Una entrada en CLAUDE.md || Siempre cargada; no es un comando.",
],
"https://code.claude.com/docs/en/skills",
),
(
"Las revisiones de seguridad con Claude Code llenan la conversación principal de lecturas de ficheros. Quieres que la revisión se haga aparte y solo vuelva el resultado. ¿Qué mecanismo usas?",
[
"+Un subagente revisor en `.claude/agents/` con tools de solo lectura || Trabaja en su propio contexto y devuelve un resumen.",
"-Una regla en `.claude/rules/` || Solo añade instrucciones al contexto.",
"-Un hook `PostToolUse` || No aísla contexto.",
"-Ampliar la ventana de contexto || No resuelve el ruido.",
],
"https://code.claude.com/docs/en/sub-agents",
),
(
"Quieres distribuir a 12 repositorios un conjunto versionado de skills, un subagente revisor, hooks y un servidor MCP, con instalación sencilla. ¿Qué mecanismo encaja?",
[
"+Un plugin publicado en un marketplace interno y habilitado con `enabledPlugins` en los settings de cada repo || Empaqueta y versiona todos los componentes.",
"-Copiar los ficheros a mano en cada repo || Sin versionado ni actualización centralizada.",
"-Un CLAUDE.md compartido por `@import` || No empaqueta hooks ni MCP.",
"-Una Skill con todo dentro || Una Skill no distribuye hooks ni servidores MCP.",
],
"https://code.claude.com/docs/en/plugins/overview",
),
(
"En un pipeline de GitHub Actions quieres que Claude Code revise un diff y devuelva un JSON validado con una lista de riesgos. ¿Qué invocación es la más adecuada?",
[
"+`claude -p \"...\" --bare --output-format json --json-schema '<schema>' --allowedTools \"Read,Grep,Bash(git diff *)\" --permission-mode dontAsk` y leer `structured_output` || Headless, sin auto-descubrimiento, con salida validada y permisos acotados.",
"-`claude` interactivo con `--continue` || Requiere interacción.",
"-`claude -p` con `--output-format text` y parsear el texto con regex || Frágil.",
"-`claude -p --permission-mode bypassPermissions` en el runner compartido || Permisos excesivos.",
],
"https://code.claude.com/docs/en/headless",
),
(
"Un script de CI ejecuta `claude -p` (sin `--bare`) sobre ramas de contribuidores externos. ¿Qué riesgo existe?",
[
"+En modo `-p` sin `--bare` se cargan y ejecutan hooks y servidores MCP del proyecto aunque la carpeta no sea de confianza; una rama maliciosa podría ejecutar código || `--bare` evita el auto-descubrimiento.",
"-Ninguno, `-p` desactiva todos los hooks || No es así.",
"-Que no se puedan usar tools || Sí se pueden usar.",
"-Que se ignore el modelo configurado || No es el riesgo relevante.",
],
"https://code.claude.com/docs/en/headless",
),
(
"Un desarrollador pone `\"defaultMode\": \"bypassPermissions\"` en el `.claude/settings.json` commiteado para evitar preguntas. ¿Qué ocurre?",
[
"+No tiene efecto: `auto` y `bypassPermissions` no se aplican desde settings de proyecto o local, para que un repo no pueda auto-concederse permisos || Protección contra repos maliciosos.",
"-Todos los que clonen el repo trabajarán sin preguntas || Es justo lo que se impide.",
"-Claude Code no arranca || Se ignora la clave, no falla el arranque.",
"-Desactiva también las reglas deny || Las reglas deny aplican en todos los modos.",
],
"https://code.claude.com/docs/en/settings",
),
(
"Necesitas continuar en un segundo paso de CI exactamente la misma conversación headless que se inició en el primer paso. ¿Qué usas?",
[
"+Capturar el `session_id` de la salida JSON del primer paso y usar `--resume <session_id>` || Retoma una sesión concreta.",
"-`--continue` siempre || Retoma la más reciente del directorio, que puede no ser la deseada en entornos concurrentes.",
"-Volver a pegar el prompt original || Pierdes el contexto acumulado.",
"-`/compact` || Resume la sesión actual; no la retoma.",
],
"https://code.claude.com/docs/en/headless",
),
(
"¿Cuál es el orden correcto de precedencia de settings en Claude Code, de mayor a menor?",
[
"+Managed > línea de comandos > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json` || Orden documentado.",
"-Usuario > proyecto > local > managed || Invertido.",
"-Proyecto > managed > usuario > local || Managed siempre es el máximo.",
"-Local > managed > CLI > usuario || Managed no puede ser sobrescrito.",
],
"https://code.claude.com/docs/en/settings",
),
(
"Quieres que tras cada edición de un fichero `.ts` se ejecute Prettier automáticamente en Claude Code. ¿Qué configuración es la correcta? (Elige 2)",
[
"+Un hook `PostToolUse` con matcher `Edit|Write` que ejecute Prettier sobre el fichero editado || Se dispara tras cada edición.",
"+Ponerlo en `.claude/settings.json` del proyecto para que lo tenga todo el equipo || Settings commiteado y compartido.",
"-Un hook `PreToolUse` que formatee el fichero antes de editarlo || Formatearía el estado previo, no el resultado.",
"-Una instrucción en CLAUDE.md \"ejecuta siempre Prettier\" || Probabilístico.",
"-Un subagente formateador lanzado a mano || No es automático.",
],
"https://code.claude.com/docs/en/hooks-guide",
),
]
