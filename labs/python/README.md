# Labs en Python

Un ejercicio por cada práctica que pide la guía. Versiones comprobadas el 2026-12-11 en PyPI:
`anthropic` 2.20.0 · `mcp` 2.3.0 · `claude-agent-sdk` 0.2.192 (https://pypi.org/project/anthropic/).

## Preparación (una vez)

```bash
cd labs/python
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

**Credenciales.** Los labs nunca llevan la clave en el código: el cliente `anthropic.Anthropic()` la lee de la variable de
entorno `ANTHROPIC_API_KEY` (o de un perfil creado con `ant auth login`, que el SDK también detecta).

```bash
# PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
# bash
export ANTHROPIC_API_KEY="sk-ant-..."
```
Usa una clave de un workspace de **desarrollo** con límite de gasto bajo (ver dominio 7). Los labs 01–05 y 07 hacen llamadas
reales y cuestan céntimos; el 06 y el 08 se pueden probar sin clave; el 09 necesita la CLI de Claude Code instalada.

## Índice

| Lab | Qué practica | Dominios | ¿Llama a la API? |
|---|---|---|---|
| [01_basico_streaming](01_basico_streaming/) | Llamada básica, `stop_reason`, `usage`, streaming y eventos SSE | D2, D5 | Sí |
| [02_tool_use_bucle](02_tool_use_bucle/) | Bucle completo de tool use, `is_error`, límite de iteraciones | D1, D8 | Sí |
| [03_salida_estructurada](03_salida_estructurada/) | `messages.parse` con Pydantic + validación de negocio | D6 | Sí |
| [04_prompt_caching](04_prompt_caching/) | Breakpoints en capas y medición de tokens de caché | D5 | Sí |
| [05_batch](05_batch/) | Message Batches: crear, sondear, leer por `custom_id` | D2, D5 | Sí |
| [06_mcp_server](06_mcp_server/) | Servidor MCP mínimo (tool, resource, prompt) por stdio | D8 | No |
| [07_eval_simple](07_eval_simple/) | Eval con casos: calificación por código + LLM-judge | D4 | Sí |
| [08_hook_claude_code](08_hook_claude_code/) | Hook `PreToolUse` que bloquea comandos peligrosos | D3, D7 | No (test local) |
| [09_agent_sdk_hook](09_agent_sdk_hook/) | Agent SDK con hook determinista | D1 | Sí (vía Claude Code) |

## Comprobación sin gastar

```bash
python -m py_compile 01_basico_streaming/main.py 02_tool_use_bucle/main.py 03_salida_estructurada/main.py \
  04_prompt_caching/main.py 05_batch/main.py 06_mcp_server/server.py 07_eval_simple/main.py \
  08_hook_claude_code/.claude/hooks/block_dangerous.py 08_hook_claude_code/test_hook.py 09_agent_sdk_hook/main.py
python 08_hook_claude_code/test_hook.py      # prueba el hook sin Claude Code ni API
```

## Convenciones

- Modelo por defecto `claude-opus-5-5` (recomendado por la doc); Haiku 5.5 donde un segundo modelo barato tiene sentido (juez, clasificación masiva).
- Sin `temperature`/`top_p`/`top_k` (la API `2026-10-21` los rechaza) ni prefill ni `tool_choice` forzado (400 en Opus 5.5).
- Siempre se comprueba `stop_reason` antes de usar la respuesta.
