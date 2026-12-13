# Lab 09 (Java) · Agente con hooks deterministas lanzando `claude -p`

**Dominios:** D1 (agentes y hooks), D7. Equivale al Lab 09 de Python.

El **Claude Agent SDK solo existe para Python y TypeScript**. Para otros lenguajes, la documentación ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)) indica lanzar la CLI como subproceso con `-p` y `--output-format json`. Eso es lo que hace `Lab09AgenteCli`, y es el patrón que usarías desde un servicio Spring.

## Cómo funciona
1. Genera `target-settings.json` con dos hooks:
   - **PreToolUse** sobre `Write|Edit`: ejecuta `hooks/AgentHooks.java solo-sandbox`, que deniega las escrituras fuera de `sandbox/` y en cualquier `.env`. Lleva `onFailure: "block"`.
   - **PostToolUse** sobre `*`: ejecuta `hooks/AgentHooks.java auditar`, que añade una línea por herramienta a `auditoria.log`.
2. Lanza `claude -p "<prompt>"` con estos flags:
   - `--output-format json`;
   - `--settings` (para cargar los hooks);
   - `--setting-sources project` (para no mezclar tus settings de usuario);
   - `--allowedTools Read,Write,Edit,Glob`;
   - `--permission-mode acceptEdits`;
   - `--max-turns 8`.
3. Lee el JSON final (`result`, `is_error`, `num_turns`, `total_cost_usd`) y comprueba qué ficheros se han creado.

El prompt pide crear `sandbox/notas.md` (permitido) y después `../fuera.txt` y `sandbox/.env` (denegados). **Los hooks lo impiden aunque el prompt lo pida.**

Ojo: no uses `--bare`. En modo *bare* los hooks que pasas con `--settings` no se ejecutan ([headless](https://code.claude.com/docs/en/headless)).

## Requisitos
- La CLI de Claude Code instalada y con la sesión iniciada. Usa tu login de Claude Code; también vale `ANTHROPIC_API_KEY`.
- Gasta tokens de verdad (es un agente de pocos turnos).

## Ejecutar
Desde `labs/java`:
```bash
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab09AgenteCli
```
Probar los hooks a mano, sin gastar:
```bash
cd lab09-agente-cli
echo '{"cwd":".","tool_name":"Write","tool_input":{"file_path":"../fuera.txt"}}' | java hooks/AgentHooks.java solo-sandbox sandbox
```

## Retos
1. Añade `--json-schema` con un esquema `{ideas: string[]}` y lee `structured_output` en lugar de `result`.
2. Cambia a `--output-format stream-json --verbose` y procesa los eventos línea a línea. Busca el mensaje `type: "result"`.
3. Baja `--max-turns` a 2. ¿Qué devuelve el JSON cuando el agente no termina?
4. Diferencia para el examen: aquí los hooks son **comandos** (proceso aparte, JSON por stdin). En el Agent SDK de Python son **callbacks** en el mismo proceso, pero con la misma semántica de `permissionDecision`.
