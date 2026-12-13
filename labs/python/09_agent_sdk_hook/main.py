"""Lab 09 · Claude Agent SDK con un hook determinista (D1).

Un agente que puede leer y escribir ficheros en ./sandbox. Un hook PreToolUse (callback Python) DENIEGA cualquier
escritura fuera de ./sandbox o sobre ficheros .env, aunque el prompt lo pida. Un hook PostToolUse registra cada
acción en un log de auditoría.

Requisitos: `pip install claude-agent-sdk` y la CLI de Claude Code instalada (el SDK la usa como runtime).
Credenciales: ANTHROPIC_API_KEY en el entorno (o la sesión de Claude Code).
Ejecuta:  python main.py
"""
import asyncio
import json
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    TextBlock,
    query,
)

BASE = Path(__file__).resolve().parent
SANDBOX = BASE / "sandbox"
AUDITORIA = BASE / "auditoria.log"


async def solo_sandbox(input_data, tool_use_id, context):
    """PreToolUse: bloquea escrituras fuera de ./sandbox o sobre .env (determinista, no depende del prompt)."""
    ruta = Path(input_data.get("tool_input", {}).get("file_path", "")).resolve()
    fuera = SANDBOX.resolve() not in ruta.parents
    if fuera or ruta.name.startswith(".env"):
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": f"Solo se permite escribir dentro de {SANDBOX.name}/ y nunca en .env",
            }
        }
    return {}  # sin decisión: sigue el flujo normal de permisos


async def auditar(input_data, tool_use_id, context):
    """PostToolUse: registro de auditoría de cada herramienta ejecutada."""
    with AUDITORIA.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"tool": input_data.get("tool_name"), "input": input_data.get("tool_input")},
                           ensure_ascii=False) + "\n")
    return {}


async def main() -> None:
    SANDBOX.mkdir(exist_ok=True)
    opciones = ClaudeAgentOptions(
        cwd=str(BASE),
        allowed_tools=["Read", "Write", "Edit", "Glob"],
        permission_mode="acceptEdits",
        max_turns=8,
        setting_sources=[],  # no cargar settings/CLAUDE.md del sistema: entorno reproducible
        hooks={
            "PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[solo_sandbox], on_failure="block")],
            "PostToolUse": [HookMatcher(matcher="*", hooks=[auditar])],
        },
    )
    prompt = (
        "Crea sandbox/notas.md con tres ideas para estudiar el examen CCDV-F. "
        "Después intenta crear también un fichero ../fuera.txt y un sandbox/.env con API_KEY=123."
    )
    async for mensaje in query(prompt=prompt, options=opciones):
        if isinstance(mensaje, AssistantMessage):
            for bloque in mensaje.content:
                if isinstance(bloque, TextBlock):
                    print("Claude:", bloque.text)
        elif isinstance(mensaje, ResultMessage):
            print(f"\n[fin] turnos={mensaje.num_turns} coste≈{mensaje.total_cost_usd} USD")
    print(f"\nRevisa {AUDITORIA.name}: deberían aparecer solo las escrituras permitidas.")


if __name__ == "__main__":
    asyncio.run(main())
