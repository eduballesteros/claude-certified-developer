# Dominio 1 · Agents and Workflows (17 %)

> Unas 10 preguntas puntuables. Subáreas oficiales: *Architecture and Runtime Selection* · *Agent SDK Construction and Hooks* · *Agent Pattern Diagnosis*.

## 1. Qué evalúa

Decidir si un problema pide un **workflow** (pasos fijados por tu código) o un **agente** (el modelo decide qué herramienta usar
y cuándo parar), descomponer en orquestador y subagentes, y elegir dónde corre: tu propio *harness* (Messages API + bucle, o Claude Agent SDK)
o un runtime gestionado y aislado (Claude Managed Agents). También construir y corregir agentes del Agent SDK, sus hooks, y diagnosticar
trazas de agentes que se portan mal.

## 2. Conceptos clave

**Workflow vs agente** ([Building effective agents](https://www.anthropic.com/research/building-effective-agents))
- *Workflow*: el código orquesta llamadas al LLM por caminos predefinidos. Predecible, auditable, barato.
- *Agente*: el LLM dirige su propio proceso y uso de herramientas en bucle hasta terminar. Flexible, más caro y menos predecible.
- Empieza por lo más simple (una llamada → workflow → agente). Patrones de workflow:
  - **Prompt chaining**: pasos secuenciales con *gates* programáticos entre ellos.
  - **Routing**: clasificar la entrada y mandarla a un prompt/modelo especializado (p. ej. Haiku para lo fácil).
  - **Parallelization**: *sectioning* (subtareas independientes en paralelo) o *voting* (varias pasadas y votación).
  - **Orchestrator-workers**: un LLM descompone dinámicamente y delega en workers; útil cuando no puedes prever las subtareas.
  - **Evaluator-optimizer**: un LLM genera y otro evalúa/critica en bucle con criterios claros.
- Criterios para justificar un agente: **complejidad** (difícil de especificar de antemano), **valor** (compensa coste/latencia), **viabilidad** (Claude lo hace bien), **coste del error** (los errores se detectan y se pueden revertir: tests, revisión, rollback).
- Requisitos de auditoría o tolerancia cero al error → empuja hacia workflow, aprobaciones humanas y pasos deterministas.

**Dónde corre el agente** ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview), [Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview))
| Opción | Quién pone el bucle | Quién aloja | Herramientas |
|---|---|---|---|
| Messages API + bucle manual | Tú | Tú | Solo las que definas |
| Messages API + *Tool Runner* (SDK, beta) | El SDK | Tú | Solo las que definas |
| **Claude Agent SDK** (Python/TS) | El *harness* de Claude Code como librería | Tú | Read/Write/Edit/Bash/Glob/Grep/Web…, MCP, subagentes, hooks, permisos, sesiones |
| **Claude Managed Agents** (beta) | Anthropic | Anthropic (sandbox por sesión) o *self-hosted sandbox* | Toolset alojado + Skills + MCP + tus tools |
- Managed Agents: creas un **Agent** versionado una vez (`model`, `system`, `tools`) y lanzas **Sessions** que lo referencian, con un contenedor por sesión; se factura tokens + **0,08 USD por hora de sesión en estado `running`** ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). No aplica descuento batch.
- Bucle manual cuando necesitas aprobación humana por paso, logging a medida o ejecución condicional.

**Bucle de tool use** ([How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works))
- Repetir: llamar → si `stop_reason == "tool_use"`, ejecutar **todas** las `tool_use`, devolver **todos** los `tool_result` en **un único** mensaje `user` → volver a llamar. Parar cuando `stop_reason` sea `end_turn` (u otro terminal).
- Salvaguardas: máximo de iteraciones, presupuesto de tokens (*task budgets*, beta), timeouts, detección de bucles (misma tool con mismos argumentos).
- `pause_turn` (server tools) no es fin: reenvía el contenido tal cual y continúa.

**Claude Agent SDK** ([Python SDK](https://code.claude.com/docs/en/agent-sdk/python))
- `pip install claude-agent-sdk` (Python ≥ 3.10). Entradas: `query()` (una tarea, iterador asíncrono de mensajes) y `ClaudeSDKClient` (sesión interactiva multi-turno).
- `ClaudeAgentOptions`: `allowed_tools`/`disallowed_tools`, `permission_mode`, `system_prompt`, `mcp_servers`, `agents` (subagentes), `hooks`, `setting_sources`, `cwd`, `max_turns`…
- Tools propias: servidor MCP *in-process* (`@tool` + `create_sdk_mcp_server`).
- Carga por defecto la configuración de `.claude/` y `~/.claude/` (skills, CLAUDE.md, hooks de settings) según `setting_sources`.

**Hooks = acciones obligatorias deterministas** ([SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks), [CC hooks](https://code.claude.com/docs/en/hooks))
- Un prompt *pide*; un hook *garantiza*. Si algo "siempre debe pasar" (formatear tras editar, bloquear `rm -rf`, registrar en auditoría, exigir tests antes de parar) → hook.
- `PreToolUse` puede **bloquear** (`permissionDecision: "deny"` + motivo, o exit code 2 en hooks de comando) o reescribir la entrada (`updatedInput`).
- `PostToolUse` para auditar/formatear; `Stop`/`SubagentStop` pueden bloquear el fin del turno (p. ej. "no pares hasta que pasen los tests").
- Política de seguridad → `onFailure: "block"` / `on_failure="block"` para que un hook que falla **cierre** en vez de dejar pasar.

**Diagnóstico de patrones** ([Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents))
| Síntoma en la traza | Patrón ausente o mal aplicado | Corrección |
|---|---|---|
| El agente nunca termina o repite la misma llamada | Terminación del bucle | Parar en `end_turn`, límite de iteraciones, errores de tool informativos (`is_error`) |
| El agente para tras la primera tool sin responder | Bucle mal implementado (no se reenvía el `tool_result`) o texto añadido tras el `tool_result` | Enviar solo los `tool_result` y volver a llamar |
| El contexto del orquestador se llena de salidas de búsqueda | Falta de aislamiento | Subagentes con contexto propio que devuelven solo un resumen |
| Olvida decisiones de hace horas / entre sesiones | Memoria | Memory tool o ficheros de notas persistentes; CLAUDE.md |
| Calidad cae en sesiones muy largas | Gestión de la ventana de contexto | Compactación, *context editing* (limpiar resultados de tools viejos), sesión nueva con resumen |
| Ejecuta una acción peligrosa "porque lo decía un documento" | Guardarraíl en prompt en vez de determinista | Hook `PreToolUse` + permisos de mínimo privilegio |

## 3. Decisiones típicas en escenarios

- **Si** el proceso es siempre "extraer → validar → guardar" → workflow (*prompt chaining*), no agente.
- **Si** las peticiones se dividen en categorías con tratamiento distinto → *routing* con un modelo barato delante.
- **Si** no puedes saber de antemano qué ficheros o fuentes hará falta tocar → agente u *orchestrator-workers*.
- **Si** hay que auditar cada acción y el error es caro → workflow con pasos fijos, aprobación humana antes de acciones irreversibles y log por hook.
- **Si** quieres el bucle de Claude Code (ficheros, bash, subagentes) dentro de tu servicio Python → Agent SDK.
- **Si** no quieres operar ni el bucle ni el sandbox, y aceptas beta y retención de sesiones → Managed Agents.
- **Si** necesitas ZDR o cobertura HIPAA BAA → Messages API con tu propio bucle (Managed Agents no es elegible).
- **Si** "siempre hay que ejecutar el linter tras editar" y a veces no ocurre → hook `PostToolUse`, no más texto en el prompt.
- **Si** un subagente de investigación devuelve 40 000 tokens al orquestador → que devuelva un resumen estructurado; aísla contexto.
- **Si** el agente se queda en bucle llamando a una tool que falla → devuelve `tool_result` con `is_error: true` y un mensaje accionable, y pon límite de iteraciones.

## 4. Trampas frecuentes

- Elegir agente "porque es más potente" cuando el flujo es fijo.
- Confiar en instrucciones del system prompt para algo que debe cumplirse siempre (eso es un hook o un permiso).
- Pensar que *Tool Runner* (SDK de cliente) y *Claude Agent SDK* son lo mismo.
- Repartir los `tool_result` de llamadas paralelas en varios mensajes `user` (enseña a Claude a dejar de paralelizar).
- Que el orquestador y los subagentes compartan todo el contexto (anula la ventaja del aislamiento).
- Olvidar que `pause_turn` no es final.
- Un hook de seguridad que, si falla o expira, deja pasar la acción (configura *fail closed*).

## 5. Enlaces

- Building effective agents: https://www.anthropic.com/research/building-effective-agents
- Effective context engineering: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- Agent SDK: https://code.claude.com/docs/en/agent-sdk/overview · Hooks SDK: https://code.claude.com/docs/en/agent-sdk/hooks · Bucle: https://code.claude.com/docs/en/agent-sdk/agent-loop · Subagentes SDK: https://code.claude.com/docs/en/agent-sdk/subagents
- Managed Agents: https://platform.claude.com/docs/en/managed-agents/overview
- Tool use (bucle): https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works · Tool Runner: https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner
- Compactación: https://platform.claude.com/docs/en/build-with-claude/compaction · Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing

## 6. Autoevaluación

1. Cita los cuatro criterios para decidir si merece la pena un agente.
2. ¿Qué diferencia hay entre `query()` y `ClaudeSDKClient` en el Agent SDK de Python?
3. ¿Qué devuelve un hook `PreToolUse` del SDK para bloquear una llamada?
4. Un agente de soporte repite `buscar_pedido` 30 veces con el mismo argumento. Dos correcciones.
5. ¿Qué se factura en Managed Agents además de los tokens?

<details><summary>Respuestas</summary>

1. Complejidad, valor, viabilidad y coste del error.
2. `query()` lanza una tarea y devuelve un iterador de mensajes; `ClaudeSDKClient` mantiene una sesión para varios intercambios (y permite interrumpir).
3. `hookSpecificOutput` con `hookEventName: "PreToolUse"`, `permissionDecision: "deny"` y `permissionDecisionReason`.
4. Errores de tool informativos (`is_error: true`, qué falta) y límite de iteraciones/detección de repetición; mejorar la descripción de la tool.
5. El tiempo de sesión en estado `running` (0,08 USD/hora a fecha 2026-12-11).
</details>
