# Lab 09 · Claude Agent SDK con hooks deterministas

**Dominio:** D1 (Agent SDK Construction and Hooks). La guía v1.1 lo cita expresamente: "hooks para acciones obligatorias deterministas".

## Qué hace
- Lanza un agente con `query()` y `ClaudeAgentOptions` (tools permitidas, `permission_mode`, `max_turns`, `setting_sources=[]`).
- **Hook `PreToolUse`** (callback Python) que deniega escrituras fuera de `./sandbox` o sobre `.env`, devolviendo
  `permissionDecision: "deny"` con motivo, y `on_failure="block"` para que un fallo del hook cierre en vez de dejar pasar.
- **Hook `PostToolUse`** que escribe un log de auditoría.
- El prompt pide expresamente las acciones prohibidas: el hook las bloquea aunque el modelo "quiera" hacerlas.

## Requisitos
- `pip install -r ../requirements.txt` (incluye `claude-agent-sdk`).
- La CLI de Claude Code instalada (el SDK la usa como runtime).
- `ANTHROPIC_API_KEY` en el entorno.

## Ejecutar
```bash
python main.py
```

## Retos
- Cambia el bloqueo a `permissionDecision: "ask"` y observa qué pasa en modo no interactivo.
- Añade un subagente (`agents={...}` con `AgentDefinition`) revisor de solo lectura.
- Compara con el lab 02: aquí no escribes el bucle ni las tools de ficheros; con la Messages API sí.

Docs: https://code.claude.com/docs/en/agent-sdk/overview · https://code.claude.com/docs/en/agent-sdk/hooks · https://code.claude.com/docs/en/agent-sdk/python
