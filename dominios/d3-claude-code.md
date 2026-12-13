# Dominio 3 · Claude Code (8 %)

> Unas 5 preguntas puntuables. **En la guía anterior era un 3,1 %; en la v1.1 sube al 8 %**, y además Claude Code aparece en
> D2 (CLAUDE.md, `settings.json`, CI) y D7 (hooks, permisos). En la práctica, cuenta con que toca bastante más del 8 %.
> Subáreas oficiales: *Claude Code Operation* · *Claude Code Customization and Extension*.

## 1. Qué evalúa

Operar Claude Code en CLI, escritorio, IDE, web y móvil: sesiones, jerarquía y precedencia de CLAUDE.md, `settings.json`, modos de
permisos, modo headless y streaming, comandos integrados. Y, ante un flujo de equipo repetible, elegir el mecanismo de extensión
correcto (Skill, plugin, fichero de Rules, hook, subagente o slash command), escribirlo y empaquetarlo para distribuirlo.

## 2. Conceptos clave

**Ficheros de instrucciones (memoria)** ([Memory](https://code.claude.com/docs/en/memory))
| Tipo | Ubicación | Alcance |
|---|---|---|
| Política gestionada | macOS `/Library/Application Support/ClaudeCode/CLAUDE.md` · Linux/WSL `/etc/claude-code/CLAUDE.md` · Windows `C:\Program Files\ClaudeCode\CLAUDE.md` | Toda la organización; no se puede excluir con `claudeMdExcludes` |
| Usuario | `~/.claude/CLAUDE.md` (+ `~/.claude/rules/`) | Tú, todos los proyectos |
| Proyecto | `./CLAUDE.md` o `./.claude/CLAUDE.md` (+ `.claude/rules/`) | El equipo, vía git |
| Local | `./CLAUDE.local.md` | Tú, este proyecto (en `.gitignore`) |
- Los CLAUDE.md de los directorios **por encima** del de trabajo se cargan al arrancar; los de **subdirectorios**, bajo demanda cuando Claude toca ficheros allí.
- **No se sobrescriben: se concatenan**, del directorio más alto al más cercano; en cada nivel `CLAUDE.local.md` va después de `CLAUDE.md`. Lo más cercano se lee al final.
- Imports con `@ruta/fichero` (relativa al fichero que importa), recursivos hasta **4 saltos**. Imports externos al proyecto piden aprobación.
- **Rules** (`.claude/rules/*.md`): instrucciones modulares por tema; con frontmatter `paths:` (globs) solo se cargan al trabajar con ficheros que coinciden.
- Objetivo: <200 líneas por CLAUDE.md; procedimientos largos → Skills; reglas de una parte del código → rules con `paths`. `/init` genera un CLAUDE.md inicial. CLAUDE.md **guía**; para **imponer**, usa settings (`permissions.deny`) o hooks.
- *Auto memory*: notas que escribe Claude (`MEMORY.md`, primeras 200 líneas/25 KB).

**Settings y precedencia** ([Settings](https://code.claude.com/docs/en/settings))
1. **Managed** (`managed-settings.json`, MDM, server-managed) — nadie lo sobrescribe.
2. **Línea de comandos** (`--settings`, flags de la sesión).
3. **Local del proyecto** `.claude/settings.local.json` (no se commitea).
4. **Proyecto compartido** `.claude/settings.json` (se commitea).
5. **Usuario** `~/.claude/settings.json`.
- Las **listas se fusionan** entre ámbitos (p. ej. `permissions.allow`), no se reemplazan.
- Algunas claves de proyecto esperan a que cada usuario confíe en la carpeta (*workspace trust*): reglas `allow`, `additionalDirectories`, la mayoría de `env`. `deny` y `ask` aplican al instante.
- `defaultMode` `auto` o `bypassPermissions` **no** tienen efecto desde settings de proyecto/local.
- Excepciones: algunas claves restrictivas (p. ej. `disableClaudeAiConnectors: true`) se respetan desde cualquier ámbito aunque managed diga lo contrario.

**Permisos** ([Permissions](https://code.claude.com/docs/en/permissions), [Permission modes](https://code.claude.com/docs/en/permission-modes))
- Reglas `allow` / `ask` / `deny` con sintaxis `Herramienta(especificador)`: `Bash(npm run test *)`, `Read(./.env)`, `Edit(src/**)`, `mcp__github__*`. Ojo al espacio antes de `*`: `Bash(git diff *)` no coincide con `git diff-index`.
- Evaluación: **deny gana**; luego ask; luego allow. Las reglas deny bloquean en todos los modos, incluso `bypassPermissions`.
- Modos: `default` (pregunta antes de editar/ejecutar), `acceptEdits` (aprueba ediciones y comandos de ficheros comunes), `plan` (solo explora y propone; no edita hasta aprobar), `auto` (un clasificador revisa y bloquea lo arriesgado), `dontAsk` (deniega todo lo que preguntaría; pensado para CI), `bypassPermissions` (casi sin preguntas; solo en contenedores/VM aislados; rechazado como root). `Shift+Tab` alterna en CLI; `--permission-mode` al arrancar.
- Rutas protegidas (`.git`, `.claude`, `.mcp.json`, `.bashrc`…) siempre con escrutinio extra.

**Headless / CI** ([Headless](https://code.claude.com/docs/en/headless), [CLI reference](https://code.claude.com/docs/en/cli-reference), [GitHub Actions](https://code.claude.com/docs/en/github-actions))
- `claude -p "prompt"` (no interactivo). `--output-format text|json|stream-json` (`json` incluye `result`, `session_id`, `total_cost_usd`; `stream-json` + `--verbose` + `--include-partial-messages` para streaming).
- `--json-schema '<schema>'` con `--output-format json` → campo `structured_output` (comprueba que existe).
- `--allowedTools "Read,Edit,Bash(npm test *)"`, `--disallowedTools`, `--permission-mode dontAsk|acceptEdits|auto`, `--permission-prompts none` (desatendido), `--max-turns`, `--max-budget-usd`.
- `--continue` (última conversación), `--resume <session_id>`.
- `--append-system-prompt` (añade) vs `--system-prompt` (reemplaza).
- `--bare`: arranque rápido sin auto-descubrir hooks, skills, subagentes, MCP, CLAUDE.md (recomendado para scripts; usa `ANTHROPIC_API_KEY`). **Sin `--bare`, `-p` ejecuta hooks y MCP del proyecto incluso en carpetas no confiadas.**
- Exit code 0 si va bien, ≠0 si falla; SIGTERM → 143.

**Sesiones y comandos integrados** ([Commands](https://code.claude.com/docs/en/commands), [Sessions](https://code.claude.com/docs/en/sessions))
- `/clear` (contexto nuevo), `/compact` (resumir), `/init`, `/memory`, `/config`, `/status` (fuentes de settings cargadas), `/model`, `/effort`, `/mcp`, `/agents`, `/plugin`, `/hooks`, `/resume`, `/rewind`, `/cost`/uso, `claude doctor`.
- Superficies: terminal, extensión VS Code / JetBrains y app de escritorio leen los mismos settings; las sesiones en la nube (claude.ai/code, móvil) no leen tus settings de usuario/local, solo los del repo clonado y los server-managed.

**Extensiones** ([Features overview](https://code.claude.com/docs/en/features-overview))
| Mecanismo | Qué es | Úsalo para |
|---|---|---|
| **CLAUDE.md / Rules** | Instrucciones siempre cargadas (o por `paths`) | Convenciones, comandos de build, "siempre X" |
| **Skill** (`.claude/skills/<n>/SKILL.md`) | Instrucciones + ficheros de apoyo cargados bajo demanda; invocables con `/nombre` | Procedimientos repetibles (release, revisión, migración) |
| **Slash command** (`.claude/commands/*.md`) | Formato antiguo, hoy fusionado con Skills (mismo frontmatter) | Atajos de prompt con `$ARGUMENTS` |
| **Subagente** (`.claude/agents/*.md`) | Asistente con contexto propio, prompt, tools y modelo | Tareas ruidosas o especializadas (revisor, investigador) que devuelven un resumen |
| **Hook** (`hooks` en settings) | Comando/HTTP/prompt que se ejecuta en un evento del ciclo de vida | Lo que **debe** ocurrir siempre: formatear, bloquear, auditar |
| **MCP server** (`.mcp.json`) | Conexión a sistemas externos | Tools y datos de GitHub, BD, Jira… |
| **Plugin** (`.claude-plugin/plugin.json`) | Paquete de skills + agentes + hooks + MCP, distribuido por *marketplace* | Compartir una configuración completa entre equipos/proyectos, versionada |
- Skills: frontmatter `name`, `description` (decide cuándo se carga), `allowed-tools`, `disable-model-invocation: true` (solo la invocas tú, p. ej. `/deploy`), `user-invocable: false` (solo Claude), `context: fork` (corre en subagente), `paths`. Precedencia en colisión: enterprise > personal > proyecto; las de plugin van con espacio de nombres `/plugin:skill`.
- Subagentes: solo `name` y `description` obligatorios; `tools`, `model` (`sonnet`, `opus`, `haiku`, `fable`, ID o `inherit`), `permissionMode`, `skills`, `hooks`, `memory`, `isolation: worktree`. Prioridad: managed > `--agents` > proyecto > usuario > plugin. Built-ins: Explore, Plan, general-purpose.
- Hooks: eventos `PreToolUse` (bloqueable), `PostToolUse`, `UserPromptSubmit` (bloqueable), `Stop` (bloqueable), `SubagentStop`, `SessionStart`, `PreCompact`, `Notification`… Exit 0 = ok (stdout JSON opcional); **exit 2 = bloquear** (stderr = motivo) en eventos bloqueables; otro código = error no bloqueante (salvo `onFailure: "block"`). JSON: `hookSpecificOutput.permissionDecision` `allow|deny|ask`, `updatedInput`, `additionalContext`; `continue: false`. Variable `CLAUDE_PROJECT_DIR` ([Hooks](https://code.claude.com/docs/en/hooks)).
- Plugins: manifiesto en `.claude-plugin/plugin.json`; marketplace = repo con `.claude-plugin/marketplace.json`; `/plugin marketplace add`, `/plugin install nombre@marketplace`; scopes user/project/local; para el equipo, `enabledPlugins` y `extraKnownMarketplaces` en `.claude/settings.json` ([Plugins](https://code.claude.com/docs/en/plugins/overview)).

## 3. Decisiones típicas en escenarios

- **Si** una regla de estilo solo aplica a `src/api/**` → rule con `paths: ["src/api/**"]`, no en el CLAUDE.md raíz.
- **Si** el formateo tras cada edición se olvida a veces → hook `PostToolUse` con matcher `Edit|Write`.
- **Si** hay que impedir siempre leer `.env` → `permissions.deny: ["Read(./.env)"]` (y, si es política de empresa, en managed settings), no una línea en CLAUDE.md.
- **Si** un dev quiere otro modelo solo para él en un repo con modelo fijado en `.claude/settings.json` → `.claude/settings.local.json`.
- **Si** el equipo repite "prepara release: changelog, versión, tag" con un script → Skill con `disable-model-invocation: true` y el script como fichero de apoyo.
- **Si** la revisión de seguridad llena el contexto principal → subagente revisor con tools de solo lectura.
- **Si** hay que repartir skills + hooks + MCP a 12 repos con versiones → plugin en un marketplace interno.
- **Si** en CI necesitas un JSON validado de la revisión → `claude -p --bare --output-format json --json-schema ... --permission-mode dontAsk --allowedTools ...`.
- **Si** la política de empresa debe prevalecer sobre lo que pongan los devs → managed settings.
- **Si** quieres explorar y discutir un cambio grande sin que toque ficheros → `plan` mode.

## 4. Trampas frecuentes

- Pensar que el CLAUDE.md del subdirectorio **reemplaza** al raíz (se concatenan).
- Poner `bypassPermissions` en `.claude/settings.json` del proyecto (se ignora) o usarlo fuera de un entorno aislado.
- Creer que `allow` gana a `deny` si está en un ámbito superior (deny siempre gana; las listas se fusionan).
- Usar exit code 1 en un hook esperando bloquear (bloquear = exit 2 o `permissionDecision: "deny"`).
- Confiar en CLAUDE.md para seguridad (es guía, no imposición).
- Ejecutar `claude -p` sin `--bare` sobre un repo no confiable (corre sus hooks y MCP).
- Confundir el plugin de Claude Code para JetBrains/VS Code (extensión del IDE) con un *plugin* de Claude Code (paquete de componentes).

## 5. Enlaces

- Overview: https://code.claude.com/docs/en/overview · Best practices: https://code.claude.com/docs/en/best-practices
- Memory/CLAUDE.md: https://code.claude.com/docs/en/memory · Settings: https://code.claude.com/docs/en/settings · Referencia: https://code.claude.com/docs/en/settings-reference
- Permisos: https://code.claude.com/docs/en/permissions · Modos: https://code.claude.com/docs/en/permission-modes · Managed: https://code.claude.com/docs/en/managed-settings
- Hooks: https://code.claude.com/docs/en/hooks · Guía: https://code.claude.com/docs/en/hooks-guide
- Skills: https://code.claude.com/docs/en/skills · Subagentes: https://code.claude.com/docs/en/sub-agents · Plugins: https://code.claude.com/docs/en/plugins/overview · Crear plugin: https://code.claude.com/docs/en/plugins/create
- Headless: https://code.claude.com/docs/en/headless · CLI: https://code.claude.com/docs/en/cli-reference · Comandos: https://code.claude.com/docs/en/commands · GitHub Actions: https://code.claude.com/docs/en/github-actions
- MCP en Claude Code: https://code.claude.com/docs/en/mcp
- Curso: Claude Code in Action → https://anthropic.skilljar.com/claude-code-in-action

## 6. Autoevaluación

1. Orden de precedencia de settings, de mayor a menor.
2. ¿Qué pasa si `CLAUDE.md` raíz y `api/CLAUDE.md` dan instrucciones distintas?
3. ¿Qué exit code bloquea un `PreToolUse` en un hook de comando?
4. ¿Qué modo de permisos está pensado para CI y qué hace?
5. Skill vs subagente: diferencia principal.

<details><summary>Respuestas</summary>

1. Managed > línea de comandos > `settings.local.json` > `settings.json` del proyecto > usuario.
2. Se cargan ambos (concatenados, el más cercano al final); si se contradicen, Claude puede elegir arbitrariamente: hay que resolver la contradicción.
3. Exit 2 (stderr como motivo).
4. `dontAsk`: deniega automáticamente todo lo que pediría permiso; solo corre lo preaprobado.
5. La Skill carga instrucciones/recursos en el contexto actual bajo demanda; el subagente trabaja en un contexto aislado y devuelve un resumen.
</details>
