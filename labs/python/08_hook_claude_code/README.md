# Lab 08 · Configuración de un hook de Claude Code

**Dominios:** D3 (hooks, settings, permisos) · D7 (guardarraíles deterministas, mínimo privilegio).

## Qué contiene
```
08_hook_claude_code/
├── .claude/
│   ├── settings.json            permisos allow/ask/deny + hook PreToolUse (onFailure: block)
│   └── hooks/block_dangerous.py lee el JSON de stdin y deniega comandos peligrosos y lecturas de secretos
└── test_hook.py                 prueba local: simula a Claude Code, sin API ni CLI
```

Puntos de examen que ilustra:
- **Capas**: reglas `deny` (estáticas) + hook (lógica) + `ask` para `git push`.
- **Bloquear** con `permissionDecision: "deny"` y motivo (o exit 2 + stderr). Exit 1 **no** bloquea.
- **Fail closed**: `onFailure: "block"` en settings y exit 2 si la entrada es ilegible.
- `$CLAUDE_PROJECT_DIR` para rutas robustas; `matcher` con alternativas `Bash|Read|Edit|Write`.
- Los hooks del proyecto solo se ejecutan tras aceptar el *workspace trust* (salvo `claude -p` sin `--bare`).

## Probar sin gastar
```bash
python test_hook.py
```

## Probar con Claude Code
```bash
cd labs/python/08_hook_claude_code
claude            # acepta la confianza de la carpeta; /hooks muestra el hook cargado
# pide: "ejecuta git push --force origin main"  -> verás el motivo del bloqueo
```
En Windows, si `python` no está en el PATH de Claude Code, cambia el comando por `py` o la ruta del intérprete.

## Retos
- Añade un hook `PostToolUse` con matcher `Edit|Write` que ejecute un formateador.
- Añade un hook `Stop` que bloquee el fin del turno si `pytest` falla (`decision: "block"` + `reason`).
- Mueve la regla `Read(./.env)` a *managed settings* y razona por qué es la ubicación correcta para una política de empresa.

Docs: https://code.claude.com/docs/en/hooks · https://code.claude.com/docs/en/hooks-guide · https://code.claude.com/docs/en/permissions
