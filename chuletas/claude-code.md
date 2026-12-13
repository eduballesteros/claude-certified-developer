# Chuleta · Claude Code

> Verificado 2026-12-11 en https://code.claude.com/docs/en/ (settings, memory, permissions, permission-modes, hooks, skills,
> sub-agents, plugins, headless, mcp). Claude Code se actualiza casi a diario: comprueba los detalles finos antes del examen.

## Ficheros y dónde van

```
~/.claude/                      (USUARIO, todos los proyectos)
├── settings.json               settings de usuario
├── CLAUDE.md                   instrucciones personales
├── rules/*.md                  reglas personales
├── skills/<n>/SKILL.md         skills personales
├── agents/*.md                 subagentes personales
~/.claude.json                  estado, MCP local/user, config global (lo escribe Claude Code)

<repo>/                         (PROYECTO)
├── CLAUDE.md  o .claude/CLAUDE.md   instrucciones del equipo (git)
├── CLAUDE.local.md             personales del proyecto (gitignore)
├── .mcp.json                   MCP de scope project (git)
└── .claude/
    ├── settings.json           settings del equipo (git)
    ├── settings.local.json     overrides personales (fuera de git)
    ├── rules/*.md              reglas (frontmatter paths: para acotarlas)
    ├── skills/<n>/SKILL.md     skills del proyecto
    ├── commands/*.md           slash commands (formato antiguo, fusionado con skills)
    ├── agents/*.md             subagentes del proyecto
    └── hooks/…                 scripts que referencian los hooks
Managed: managed-settings.json / MDM / server-managed + CLAUDE.md de política (ruta de sistema)
```

## Precedencia de settings (mayor → menor)

**Managed** > **CLI** (`--settings`, flags) > **`.claude/settings.local.json`** > **`.claude/settings.json`** > **`~/.claude/settings.json`**.
Las listas (`permissions.allow`…) se **fusionan**. `/status` muestra las fuentes cargadas; `claude doctor` lista entradas rechazadas.

## CLAUDE.md

- Arriba del cwd: al arrancar. Subdirectorios: bajo demanda. Se **concatenan** (más alto → más cercano; `CLAUDE.local.md` tras `CLAUDE.md`).
- `@ruta` importa (relativa al fichero; hasta 4 saltos). `.claude/rules/*.md` con `paths: ["src/api/**"]` → solo cuando se tocan esos ficheros.
- <200 líneas. `/init` lo genera. `claudeMdExcludes` para saltar CLAUDE.md de otros equipos (no el gestionado).

## Permisos

```json
{ "permissions": {
    "allow": ["Bash(npm run test *)", "Bash(git diff *)", "Read(src/**)"],
    "ask":   ["Bash(git push *)"],
    "deny":  ["Read(./.env)", "Read(./.env.*)", "Bash(rm -rf *)", "WebFetch"],
    "defaultMode": "default" } }
```
deny > ask > allow. `deny` aplica en todos los modos.

| Modo | Qué hace |
|---|---|
| `default` | Pregunta antes de editar, ejecutar y red |
| `acceptEdits` | Aprueba ediciones y comandos de ficheros comunes (`mkdir`, `mv`, `cp`…) en el directorio |
| `plan` | Explora y propone; no edita hasta aprobar el plan |
| `auto` | Un clasificador bloquea lo arriesgado; el resto sin preguntar |
| `dontAsk` | Deniega todo lo que preguntaría (CI); solo corre lo preaprobado |
| `bypassPermissions` | Casi sin preguntas; solo contenedores/VM aislados; no como root |
`auto`/`bypassPermissions` no se pueden fijar desde settings de proyecto. `Shift+Tab` alterna; `--permission-mode` al arrancar.

## Hooks

```json
{ "hooks": {
    "PreToolUse":  [{ "matcher": "Bash", "hooks": [{ "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-dangerous.py", "timeout": 30, "onFailure": "block" }] }],
    "PostToolUse": [{ "matcher": "Edit|Write", "hooks": [{ "type": "command", "command": "npx prettier --write \"$(jq -r .tool_input.file_path)\"" }] }],
    "Stop":        [{ "hooks": [{ "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/require-tests.sh" }] }] } }
```
- Tipos: `command`, `http`, `mcp_tool`, `prompt`, `agent`. `matcher`: nombre exacto, `A|B` o regex (`mcp__github__.*`).
- Entrada por stdin (JSON): `session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`, `tool_name`, `tool_input`, `tool_use_id`.
- **Exit 0** = ok (stdout JSON opcional) · **exit 2** = bloquear (stderr = motivo) en eventos bloqueables · otro = error no bloqueante (salvo `onFailure: "block"`).
- JSON de salida: `hookSpecificOutput: {hookEventName, permissionDecision: allow|deny|ask, permissionDecisionReason, updatedInput, additionalContext}`, `continue: false` + `stopReason`, `systemMessage`, `decision: "block"` + `reason` (UserPromptSubmit, PostToolUse, Stop).
- Bloqueables: `PreToolUse`, `UserPromptSubmit`, `Stop`, `SubagentStop`, `PreCompact`, `PostToolBatch`, `TaskCreated`, `TaskCompleted`, `ConfigChange`… No bloqueables: `PostToolUse` (ya pasó), `SessionStart`, `SessionEnd`, `Notification`…
- Hooks de proyecto solo tras aceptar *workspace trust* (excepto con `claude -p` sin `--bare`, que los ejecuta).

## Skills, comandos, subagentes, plugins

```markdown
---                                   # .claude/skills/release/SKILL.md
name: release
description: Prepara una release (changelog, versión, tag). Úsala cuando pidan publicar una versión.
disable-model-invocation: true        # solo /release manual
allowed-tools: Bash(git *), Bash(npm version *)
---
Prepara la release $ARGUMENTS siguiendo scripts/release.md …
```
```markdown
---                                   # .claude/agents/security-reviewer.md
name: security-reviewer
description: Revisa diffs buscando vulnerabilidades. Úsalo tras cambios en auth o pagos.
tools: Read, Grep, Glob
model: sonnet
---
Eres un revisor de seguridad…
```
- Skills: solo nombre+descripción en contexto hasta usarse; `user-invocable: false` (solo Claude), `context: fork` (en subagente), `paths`. Precedencia: enterprise > personal > proyecto; plugins `/plugin:skill`.
- Subagentes: contexto propio, devuelven resumen; prioridad managed > `--agents` > proyecto > usuario > plugin; built-ins Explore, Plan, general-purpose; anidan hasta 3 niveles por defecto.
- Plugin: `.claude-plugin/plugin.json` + `skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`. Marketplace: `.claude-plugin/marketplace.json`. `/plugin marketplace add org/repo`, `/plugin install x@market`. Equipo: `enabledPlugins` + `extraKnownMarketplaces` en `.claude/settings.json`.

## Headless / CI

```bash
claude -p "Revisa el diff y lista riesgos" --bare \
  --output-format json --json-schema '{"type":"object","properties":{"riesgos":{"type":"array","items":{"type":"string"}}},"required":["riesgos"]}' \
  --allowedTools "Read,Grep,Bash(git diff *)" --permission-mode dontAsk --max-turns 10 | jq '.structured_output'
claude -p "sigue" --continue          # última conversación
claude -p "sigue" --resume "$SESSION" # sesión concreta (session_id del JSON)
```
- `--output-format text|json|stream-json` (+ `--verbose --include-partial-messages` para tokens en tiempo real).
- `--append-system-prompt` añade; `--system-prompt` reemplaza. `--max-budget-usd`, `--permission-prompts none`.
- `--bare`: sin hooks/skills/MCP/CLAUDE.md auto-descubiertos; requiere `ANTHROPIC_API_KEY`. Recomendado en CI.
- Exit 0 éxito; ≠0 fallo; SIGTERM 143.

## Comandos de sesión útiles

`/clear` · `/compact [foco]` · `/init` · `/memory` · `/config` · `/status` · `/model` · `/effort` · `/mcp` · `/plugin` · `/hooks` · `/agents` · `/resume` · `/rewind` · `/doctor` · `Shift+Tab` (modos) · `Esc Esc` (retroceder) · `#`/memoria según versión.
