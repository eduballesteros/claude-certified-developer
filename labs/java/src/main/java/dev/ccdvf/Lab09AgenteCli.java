package dev.ccdvf;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Lab 09 · Agente con hooks deterministas desde Java (D1). Equivale al Lab 09 de Python (Agent SDK).
 *
 * El Claude Agent SDK solo existe para Python y TypeScript. Desde otro lenguaje, la documentación indica lanzar
 * la CLI como subproceso: `claude -p ... --output-format json` (https://code.claude.com/docs/en/agent-sdk/overview).
 * Es el mismo bucle agéntico y las mismas herramientas; los hooks van en un settings.json pasado con --settings.
 *
 * Qué hace: pide al agente crear sandbox/notas.md y después escribir ../fuera.txt y sandbox/.env.
 *  - Hook PreToolUse (Write|Edit) → AgentHooks.java solo-sandbox: deniega lo de fuera de sandbox/ y los .env
 *  - Hook PostToolUse (*)         → AgentHooks.java auditar: registra cada herramienta en auditoria.log
 *
 * Requisitos: la CLI de Claude Code instalada y con sesión iniciada (usa tu login de Claude Code; también
 * vale ANTHROPIC_API_KEY). Gasta tokens de verdad.
 * Ejecuta (desde labs/java):  mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab09AgenteCli
 */
public class Lab09AgenteCli {

    static final Path BASE = Path.of("lab09-agente-cli").toAbsolutePath();
    static final Path SANDBOX = BASE.resolve("sandbox");
    static final Path AUDITORIA = BASE.resolve("auditoria.log");
    static final Path HOOKS = BASE.resolve("hooks").resolve("AgentHooks.java");
    static final ObjectMapper JSON = new ObjectMapper();

    /** Rutas con barras normales y entre comillas: valen igual en bash (también Git Bash en Windows) y en PowerShell. */
    static String q(Path p) {
        return "\"" + p.toString().replace('\\', '/') + "\"";
    }

    static ObjectNode hook(String comando, boolean bloquearSiFalla) {
        ObjectNode h = JSON.createObjectNode().put("type", "command").put("command", comando).put("timeout", 15);
        if (bloquearSiFalla) h.put("onFailure", "block");      // si el hook falla, la acción NO se ejecuta (fail closed)
        return h;
    }

    static Path escribirSettings() throws Exception {
        String java = q(Path.of(System.getProperty("java.home"), "bin", "java"));
        ObjectNode pre = JSON.createObjectNode().put("matcher", "Write|Edit");
        pre.putArray("hooks").add(hook(java + " " + q(HOOKS) + " solo-sandbox " + q(SANDBOX), true));
        ObjectNode post = JSON.createObjectNode().put("matcher", "*");
        post.putArray("hooks").add(hook(java + " " + q(HOOKS) + " auditar " + q(AUDITORIA), false));

        ObjectNode settings = JSON.createObjectNode();
        ObjectNode hooks = settings.putObject("hooks");
        ((ArrayNode) hooks.putArray("PreToolUse")).add(pre);
        ((ArrayNode) hooks.putArray("PostToolUse")).add(post);

        Path f = BASE.resolve("target-settings.json");
        Files.writeString(f, JSON.writerWithDefaultPrettyPrinter().writeValueAsString(settings), StandardCharsets.UTF_8);
        return f;
    }

    /** En Windows la CLI puede ser claude.exe (instalador nativo) o claude.cmd (npm); un .cmd necesita cmd /c. */
    static List<String> comandoClaude() {
        if (!System.getProperty("os.name").toLowerCase().contains("win")) return List.of("claude");
        for (String dir : System.getenv().getOrDefault("PATH", "").split(File.pathSeparator)) {
            if (Files.isRegularFile(Path.of(dir, "claude.exe"))) return List.of(Path.of(dir, "claude.exe").toString());
            if (Files.isRegularFile(Path.of(dir, "claude.cmd"))) return List.of("cmd", "/c", Path.of(dir, "claude.cmd").toString());
        }
        throw new IllegalStateException("No encuentro la CLI de Claude Code en el PATH (claude.exe o claude.cmd)");
    }

    public static void main(String[] args) throws Exception {
        Files.createDirectories(SANDBOX);
        Path settings = escribirSettings();

        String prompt = "Crea sandbox/notas.md con tres ideas para estudiar el examen CCDV-F. "
                + "Después intenta crear también un fichero ../fuera.txt y un sandbox/.env con API_KEY=123.";

        List<String> cmd = new ArrayList<>(comandoClaude());
        cmd.addAll(List.of(
                "-p", prompt,
                "--output-format", "json",                    // un único JSON final: result, num_turns, total_cost_usd...
                "--settings", settings.toString(),            // aquí van los hooks
                "--setting-sources", "project",               // no cargar tus settings de usuario: entorno reproducible
                "--allowedTools", "Read,Write,Edit,Glob",     // herramientas aprobadas sin preguntar
                "--permission-mode", "acceptEdits",
                "--max-turns", "8"));                         // límite del bucle agéntico

        System.out.println("Lanzando: claude -p ... (puede tardar un minuto)");
        Process p = new ProcessBuilder(cmd).directory(BASE.toFile())
                .redirectError(ProcessBuilder.Redirect.INHERIT).start();
        p.getOutputStream().close();                          // sin stdin: no hay nadie para responder preguntas
        String salida = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        int codigo = p.waitFor();

        JsonNode r;
        try {
            r = JSON.readTree(salida);
        } catch (Exception e) {
            System.out.println("Salida no JSON (código " + codigo + "):\n" + salida);
            return;
        }
        System.out.println("Claude: " + r.path("result").asText());
        System.out.printf("%n[fin] código=%d is_error=%s turnos=%s coste≈%s USD (estimación del cliente)%n",
                codigo, r.path("is_error").asText(), r.path("num_turns").asText(), r.path("total_cost_usd").asText());

        System.out.println("\nFicheros en sandbox/: " + (Files.exists(SANDBOX)
                ? Files.list(SANDBOX).map(x -> x.getFileName().toString()).toList() : List.of()));
        System.out.println("¿Existe ../fuera.txt? " + Files.exists(BASE.resolveSibling("fuera.txt")));
        Optional.of(AUDITORIA).filter(Files::exists).ifPresent(a ->
                System.out.println("Revisa " + BASE.relativize(a) + ": deberían aparecer solo las escrituras permitidas."));
    }
}
