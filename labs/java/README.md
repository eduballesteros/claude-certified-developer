# Labs en Java (SDK oficial `com.anthropic:anthropic-java`)

> La guía oficial define al candidato como desarrollador **Python y/o TypeScript**: el examen no pregunta por Java.
> Estos labs existen para que practiques los mismos conceptos en tu lenguaje habitual (Java 21 / Maven), pero repasa
> también los labs de Python, que son el estilo que verás en los ejemplos de código del examen.

Versión del SDK: **3.21.0**, verificada el 2026-12-11 en https://central.sonatype.com/artifact/com.anthropic/anthropic-java.
SDK MCP para Java (Lab06): **`io.modelcontextprotocol.sdk:mcp` 2.2.1**, verificada el 2026-12-12 en [Maven Central](https://repo1.maven.org/maven2/io/modelcontextprotocol/sdk/mcp/maven-metadata.xml). Documentación: https://java.sdk.modelcontextprotocol.io/latest/server/
Repositorio: https://github.com/anthropics/anthropic-sdk-java

## Requisitos
- JDK 21 y Maven 3.9+.
- `ANTHROPIC_API_KEY` en el entorno: `AnthropicOkHttpClient.fromEnv()` la lee de ahí. **Nunca** la pongas en el código ni en el `pom.xml`.
- Labs 06 y 08: no llaman a la API, son gratis.
- Lab 09: necesita la CLI de Claude Code (`claude`) con la sesión iniciada.

## Compilar (sin gastar)
```bash
cd labs/java
mvn -q compile
```

## Ejecutar un lab (hace llamadas reales)
```bash
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab01BasicoStreaming
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab02ToolUse -Dexec.args="Soy Juan, ¿dónde está mi pedido?"
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab03SalidaEstructurada
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab04PromptCaching
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab05Batch
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab07Eval -Dexec.args=1
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab09AgenteCli
```

## Labs sin coste
```bash
# Lab 06: empaqueta el servidor MCP y conéctalo a Claude Code (ruta ABSOLUTA al jar)
mvn -q package
claude mcp add inventario -- java -cp "$(pwd)/target/ccdvf-labs.jar" dev.ccdvf.Lab06McpServer
#   Dentro de claude: /mcp para verlo, "¿cuánto stock hay de ABC-123?", @inventario:inventario://almacenes,
#   y el prompt /mcp__inventario__informe_roturas VLC

# Lab 08: prueba el hook con eventos simulados; luego ábrelo en Claude Code (ver lab08-hook/README.md)
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab08TestHook
```

## Índice (cada lab explica en su cabecera qué hace y cómo ejecutarlo; 08 y 09 tienen además su README)

| Clase | Equivale a | Qué practica | Dominios |
|---|---|---|---|
| `Lab01BasicoStreaming` | Python 01 | `create`, `stopReason`, `usage`, effort; streaming con `createStreaming` y eventos `contentBlockDelta` / `messageDelta` / `messageStop` | D2, D5 |
| `Lab02ToolUse` | Python 02 | Bucle completo: `addMessage(resp)`, `ContentBlockParam.ofToolResult(...)` con `isError`, todos los resultados en un `addUserMessageOfContentBlockParams`, límite de iteraciones | D1, D8 |
| `Lab03SalidaEstructurada` | Python 03 | `.outputConfig(Factura.class)` → `StructuredMessage<Factura>`; comprobación de `stopReason`; validación de negocio | D6 |
| `Lab04PromptCaching` | Python 04 | `systemOfTextBlockParams` + `cacheControl(CacheControlEphemeral)`, breakpoints en capas, `cacheCreationInputTokens` / `cacheReadInputTokens` | D5 |
| `Lab05Batch` | Python 05 | `batches().create`, sondeo de `ProcessingStatus.ENDED`, `resultsStreaming` emparejando por `customId` | D2, D5 |
| `Lab06McpServer` | Python 06 | Servidor MCP por stdio con el SDK de Java: tool (`SyncToolSpecification`, errores con `isError`), resource, resource template y prompt; logs a stderr | D8 |
| `Lab07Eval` | Python 07 | Golden set, exact match + matriz de confusión, juez LLM (otro modelo) con rúbrica y razonamiento antes del veredicto, varias muestras, umbral de regresión (exit 1) | D4 |
| `Lab08TestHook` + `lab08-hook/` | Python 08 | Hook `PreToolUse` en Java (`java BlockDangerous.java`), `permissionDecision: deny`, exit 2 fail-closed, `onFailure: block` | D3, D7 |
| `Lab09AgenteCli` + `lab09-agente-cli/` | Python 09 | Agente con `claude -p --output-format json` como subproceso, hooks por `--settings`, auditoría PostToolUse, `--max-turns` | D1, D7 |

**Sobre el Lab 09:** el Claude Agent SDK solo existe para Python y TypeScript. Desde Java, la documentación recomienda lanzar la CLI como subproceso, que es lo que hace este lab. Haz también el lab 09 de Python: en el examen los hooks del SDK aparecen como callbacks.

## Notas para un dev Spring Boot
- `AnthropicClient` es thread-safe y caro de crear: en Spring, decláralo como `@Bean` singleton.
- Las clases de parámetros son inmutables con builders; para una conversación, reutiliza el `MessageCreateParams.Builder` y llama a `build()` en cada vuelta (como en `Lab02ToolUse`).
- Errores: `RateLimitException` (429), `AnthropicServiceException` (otros HTTP) — el cliente ya reintenta 2 veces por defecto (`maxRetries`).
