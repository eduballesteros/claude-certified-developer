# Dominio 7 · Security and Safety (8 %)

> Unas 5 preguntas puntuables. Subáreas oficiales: *Prompt Injection and Jailbreak Defense* · *Deterministic Guardrails and Least Privilege* ·
> *API Key and Credential Handling*.

## 1. Qué evalúa

Analizar la exposición a *prompt injection* y *jailbreak* de un agente que procesa contenido no confiable y elegir mitigaciones por
capas que eviten fugas de datos y acciones no deseadas **sin romper la función del agente**; aplicar guardarraíles en capas, mínimo
privilegio y hooks como imposición determinista para que una acción destructiva **no pueda** ejecutarse ni bajo instrucciones
adversarias; y manejar claves y credenciales correctamente (proxy en servidor, claves acotadas a workspace frente a claves admin,
separación de entornos, rotación y monitorización).

## 2. Conceptos clave

**Dos modelos de amenaza** ([Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks))
- **Jailbreak / inyección directa**: el adversario es el **usuario**. Mitigaciones: *harmlessness screen* con un modelo ligero (Haiku 5.5) y salida estructurada (tratar `refusal` del screen como veredicto dañino), validación de entrada, system prompt con límites y forma de rechazo, respuesta a reincidentes (throttling/baneo), monitorización continua.
- **Inyección indirecta**: el usuario es legítimo, pero Claude lee **contenido de terceros** (emails, webs, PDFs, OCR, resultados de tools). Mitigaciones:
  - Contenido no confiable **solo dentro de `tool_result`**, nunca en system ni como texto user.
  - Decir qué es y de dónde viene (en la descripción de la tool o en el propio resultado).
  - Política explícita en el system prompt: el contenido de tools es dato, no órdenes.
  - **JSON-encode** el contenido de terceros (delimitadores inequívocos).
  - No meter **tus** instrucciones dentro de `tool_result` (se tratarán como sospechosas): van en un turno user posterior o en un system message a mitad de conversación.
  - **Mínimo privilegio**: sin secretos innecesarios, sandbox, permisos lo más estrechos posible.
  - Filtrar la salida de tools con un clasificador ligero antes de pasársela a Claude.
  - *Red teaming* propio con documentos envenenados antes de desplegar.
- Ninguna capa basta sola: el objetivo es que, aunque la inyección "convenza" al modelo, **la acción peligrosa no sea posible**.

**Guardarraíles deterministas y mínimo privilegio**
- Capas: (1) diseño de capacidades (no dar la tool o darla de solo lectura), (2) permisos (`deny`/`ask`, allowlists de dominios/rutas), (3) **hooks** `PreToolUse` que bloquean patrones peligrosos (exit 2 / `permissionDecision: "deny"`) con *fail closed* (`onFailure: "block"`), (4) aprobación humana para acciones irreversibles, (5) sandbox/contenedor sin red o con egress restringido, (6) monitorización y auditoría (`PostToolUse`).
- Las reglas `deny` de Claude Code aplican en **todos** los modos, incluido `bypassPermissions`; ciertos `rm` críticos no se pueden aprobar ni con allow ni con hooks ([Permission modes](https://code.claude.com/docs/en/permission-modes)).
- Separar la "regla del prompt" (probabilística) de la "regla del sistema" (determinista). Si el examen dice "no debe poder ejecutarse **nunca**", la respuesta es determinista.
- Separación de privilegios en multiagente: el agente que lee contenido no confiable no tiene tools de escritura/envío; otro agente (o tu código) ejecuta acciones con datos validados.
- Tokens de herramientas (GitHub, BD) con alcance mínimo y de corta duración; credenciales inyectadas fuera del contexto del modelo (en Managed Agents: *vaults* que sustituyen el secreto en la salida).

**Claves y credenciales** ([API keys](https://platform.claude.com/docs/en/manage-claude/api-keys), [Authentication](https://platform.claude.com/docs/en/manage-claude/authentication), [Workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces))
- **Nunca** en el cliente (web, móvil, escritorio distribuido): **proxy en tu servidor** que añade la clave, autentica al usuario final, aplica rate limit y logging.
- Tipos de Developer API key: **personal** (actúa como tú), **service account** (para cargas compartidas/desatendidas; no muere cuando alguien se va), **workspace key (legacy)**. Alcance: un workspace u organización (en ese caso cada petición lleva `anthropic-workspace-id`).
- **Admin API key** (`sk-ant-admin…`) gestiona la organización (miembros, claves, workspaces); **no** sirve para llamar al modelo ni debe estar en una app.
- **Separación de entornos**: workspaces distintos para dev/staging/prod, con claves, límites de gasto y rate limits por workspace.
- Caducidad al crear (3 h, 1 día, 7 días, 30 días, fecha o "Never" si rotas tú desde un secrets manager); al caducar → 401. Rotación: crear nueva → desplegar → deshabilitar la vieja → verificar → borrar. *Disable* es reversible; *delete* no.
- Monitorización: uso por clave/workspace en Console y Admin API (`expires_at`, estado), IP allowlisting (beta), alertas de gasto.
- Sin clave larga: **Workload Identity Federation** (tokens de tu IdP intercambiados por credenciales de corta vida) para cargas en la nube; `ant auth login` en máquinas de desarrollo.
- Claves fuera de código, prompts y repos (`ANTHROPIC_API_KEY` en entorno o secrets manager). En `.mcp.json` usa `${VAR}`.

## 3. Decisiones típicas en escenarios

- **Si** un agente de email resume correos externos y tiene una tool `enviar_email` → contenido en `tool_result` JSON-encoded + política en system + **sin tool de envío en el agente lector** (o envío con confirmación humana) + screen de inyección.
- **Si** el requisito es "el agente nunca debe borrar ramas protegidas aunque se lo pidan" → hook `PreToolUse`/regla `deny`, no una frase en el prompt.
- **Si** una app móvil llama directamente a la API con la clave embebida → mover la llamada a un backend proxy y rotar la clave (asumir que está comprometida).
- **Si** un servicio de CI usa la clave personal de alguien que se ha ido → service account key (o WIF), acotada al workspace de CI.
- **Si** dev y prod comparten clave y un script de pruebas agota el límite de gasto de prod → workspaces separados con límites propios.
- **Si** sospechas fuga de una clave → deshabilitar inmediatamente, crear otra, desplegar, revisar uso; después borrar.
- **Si** las mitigaciones rompen la función (p. ej. bloquear todo email con la palabra "ignora") → usar capas proporcionadas (separación de privilegios y aprobación) en vez de filtros que impiden el trabajo.
- **Si** el bot de soporte revela su system prompt → no pongas secretos en el prompt; añade instrucción y screen de salida; asume que el prompt puede filtrarse.

## 4. Trampas frecuentes

- Tratar la inyección indirecta solo con "di al modelo que no obedezca" (necesita capas deterministas).
- Poner documentos de terceros en el system prompt.
- Usar la Admin key en una aplicación, o una clave de organización sin `anthropic-workspace-id`.
- Ofuscar la clave en el frontend en vez de usar un proxy.
- Un hook de seguridad que, al fallar, deja pasar la acción.
- Dar a un agente tokens de GitHub con permisos de admin "por si acaso".
- Pensar que `bypassPermissions` desactiva las reglas `deny` (no lo hace).

## 5. Enlaces

- Jailbreaks y prompt injection: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks
- Prompt leak: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-prompt-leak
- API keys: https://platform.claude.com/docs/en/manage-claude/api-keys · Autenticación: https://platform.claude.com/docs/en/manage-claude/authentication · WIF: https://platform.claude.com/docs/en/manage-claude/workload-identity-federation · Workspaces: https://platform.claude.com/docs/en/manage-claude/workspaces
- Permisos Claude Code: https://code.claude.com/docs/en/permissions · Modos: https://code.claude.com/docs/en/permission-modes · Hooks: https://code.claude.com/docs/en/hooks · Sandboxing: https://code.claude.com/docs/en/sandboxing
- MCP (principios de seguridad): https://modelcontextprotocol.io/specification/latest

## 6. Autoevaluación

1. Diferencia entre jailbreak e inyección indirecta.
2. ¿Dónde debe ir el contenido de terceros y en qué formato?
3. ¿Qué tipo de clave usarías para un job de CI compartido?
4. ¿Por qué una Admin API key no debe estar en tu backend de chat?
5. Cita cuatro capas deterministas contra acciones destructivas.

<details><summary>Respuestas</summary>

1. En el jailbreak el adversario es el usuario; en la inyección indirecta, el contenido de terceros que procesa Claude.
2. En `tool_result`, idealmente JSON-encoded e identificando su origen.
3. Service account key acotada al workspace (o Workload Identity Federation).
4. Gestiona la organización (claves, miembros), no es para inferencia; mínimo privilegio.
5. No exponer la tool (o solo lectura), reglas `deny`, hook `PreToolUse` fail-closed, aprobación humana, sandbox sin red.
</details>
