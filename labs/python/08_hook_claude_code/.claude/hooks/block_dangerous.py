#!/usr/bin/env python3
"""Hook PreToolUse para Claude Code: bloquea comandos Bash destructivos y lecturas de secretos (D3, D7).

Claude Code envía por stdin un JSON con, entre otros: session_id, cwd, hook_event_name, tool_name, tool_input.
Contrato (https://code.claude.com/docs/en/hooks):
  - exit 0 + JSON en stdout  -> decisión estructurada (aquí: permissionDecision "deny" con motivo)
  - exit 2 + motivo en stderr -> bloquear (forma simple)
  - otro código               -> error no bloqueante (por eso en settings usamos onFailure: "block")
Este script usa la salida JSON para denegar, y exit 2 como red de seguridad si la entrada es ilegible (fail closed).
"""
import json
import re
import sys

PATRONES_BASH = [
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+(/|~|\*|\.)(\s|$)", "borrado recursivo de una ruta crítica"),
    (r"\bgit\s+push\b.*(--force|-f)\b.*\b(main|master)\b", "force push a la rama principal"),
    (r"\bgit\s+push\b.*\b(main|master)\b.*(--force|-f)\b", "force push a la rama principal"),
    (r"\bcurl\b[^|]*\|\s*(ba)?sh\b", "ejecutar un script descargado"),
    (r"\b(cat|less|more|type)\b.*\.env\b", "leer ficheros .env"),
    (r"\bdd\s+if=.*\bof=/dev/", "escritura directa a un dispositivo"),
]
RUTAS_SECRETAS = re.compile(r"(^|[\\/])(\.env(\..*)?|id_rsa|.*\.pem)$")


def denegar(motivo: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"Bloqueado por política del proyecto: {motivo}.",
        }
    }, ensure_ascii=False))
    sys.exit(0)


def main() -> None:
    try:
        datos = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        print("Entrada del hook ilegible: se bloquea por seguridad", file=sys.stderr)
        sys.exit(2)  # fail closed

    herramienta = datos.get("tool_name", "")
    entrada = datos.get("tool_input", {}) or {}

    if herramienta == "Bash":
        comando = entrada.get("command", "")
        for patron, motivo in PATRONES_BASH:
            if re.search(patron, comando):
                denegar(motivo)
    elif herramienta in ("Read", "Edit", "Write"):
        ruta = entrada.get("file_path", "")
        if RUTAS_SECRETAS.search(ruta):
            denegar(f"acceso a fichero de secretos ({ruta})")

    sys.exit(0)  # sin salida: decisión normal de permisos


if __name__ == "__main__":
    main()
