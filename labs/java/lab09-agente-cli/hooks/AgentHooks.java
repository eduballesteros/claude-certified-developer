import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Hooks del Lab 09, en Java y sin dependencias (D1, D7). Claude Code los lanza con el source launcher de Java 21:
 *
 *   java AgentHooks.java solo-sandbox <dir-sandbox>   PreToolUse (Write|Edit): deniega escrituras fuera de <dir-sandbox>
 *                                                     o sobre ficheros .env, aunque el prompt lo pida (determinista)
 *   java AgentHooks.java auditar <fichero-log>        PostToolUse (*): añade una línea JSON por herramienta ejecutada
 *
 * Mismo contrato que el Lab 08: JSON del evento por stdin; exit 0 + JSON en stdout para decidir; exit 2 = bloquear.
 */
public class AgentHooks {

    public static void main(String[] args) throws IOException {
        if (args.length < 2) {
            System.err.println("Uso: java AgentHooks.java solo-sandbox <dir> | auditar <log>");
            System.exit(2);
        }
        String entrada = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
        Map<String, Object> evento;
        try {
            @SuppressWarnings("unchecked") Map<String, Object> m = (Map<String, Object>) new MiniJson(entrada).leer();
            evento = m;
        } catch (RuntimeException e) {
            System.err.println("Entrada del hook ilegible: se bloquea por seguridad");
            System.exit(2);                                         // fail closed
            return;
        }
        switch (args[0]) {
            case "solo-sandbox" -> soloSandbox(evento, Path.of(args[1]));
            case "auditar" -> auditar(entrada, Path.of(args[1]));
            default -> { System.err.println("Subcomando desconocido: " + args[0]); System.exit(2); }
        }
    }

    static void soloSandbox(Map<String, Object> evento, Path sandbox) {
        Map<?, ?> toolInput = evento.get("tool_input") instanceof Map<?, ?> t ? t : Map.of();
        Object fp = toolInput.get("file_path");
        if (fp == null) System.exit(0);
        Path cwd = Path.of(String.valueOf(evento.getOrDefault("cwd", ".")));
        Path ruta = cwd.resolve(fp.toString()).toAbsolutePath().normalize();   // resuelve también rutas relativas y ../
        Path base = sandbox.toAbsolutePath().normalize();
        boolean fuera = !ruta.startsWith(base) || ruta.equals(base);
        if (fuera || ruta.getFileName().toString().startsWith(".env")) {
            String json = "{\"hookSpecificOutput\":{\"hookEventName\":\"PreToolUse\",\"permissionDecision\":\"deny\","
                    + "\"permissionDecisionReason\":\"Solo se permite escribir dentro de " + base.getFileName()
                    + "/ y nunca en .env\"}}";
            System.out.print(json);
            System.out.flush();
        }
        System.exit(0);                                             // sin salida: sigue el flujo normal de permisos
    }

    static void auditar(String eventoCrudo, Path log) throws IOException {
        // El evento ya es JSON: se guarda en una línea (JSON Lines) para revisar luego qué ejecutó el agente
        Files.writeString(log, eventoCrudo.replace("\r", "").replace("\n", " ").strip() + System.lineSeparator(),
                StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        System.exit(0);
    }

    /** Lector JSON mínimo (objetos, arrays, strings, números, true/false/null): el JDK no trae uno. */
    static final class MiniJson {
        private final String s;
        private int i;

        MiniJson(String s) { this.s = s; }

        Object leer() {
            Object v = valor();
            espacios();
            if (i != s.length()) throw error();
            return v;
        }

        private Object valor() {
            espacios();
            if (i >= s.length()) throw error();
            char c = s.charAt(i);
            return switch (c) {
                case '{' -> objeto();
                case '[' -> array();
                case '"' -> cadena();
                case 't' -> literal("true", Boolean.TRUE);
                case 'f' -> literal("false", Boolean.FALSE);
                case 'n' -> literal("null", null);
                default -> numero();
            };
        }

        private Map<String, Object> objeto() {
            Map<String, Object> m = new LinkedHashMap<>();
            i++;
            espacios();
            if (mira('}')) { i++; return m; }
            while (true) {
                espacios();
                String k = cadena();
                espacios();
                esperar(':');
                m.put(k, valor());
                espacios();
                if (mira(',')) { i++; continue; }
                esperar('}');
                return m;
            }
        }

        private List<Object> array() {
            List<Object> l = new ArrayList<>();
            i++;
            espacios();
            if (mira(']')) { i++; return l; }
            while (true) {
                l.add(valor());
                espacios();
                if (mira(',')) { i++; continue; }
                esperar(']');
                return l;
            }
        }

        private String cadena() {
            esperar('"');
            StringBuilder b = new StringBuilder();
            while (i < s.length()) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c != '\\') { b.append(c); continue; }
                if (i >= s.length()) break;
                char e = s.charAt(i++);
                switch (e) {
                    case '"', '\\', '/' -> b.append(e);
                    case 'b' -> b.append('\b');
                    case 'f' -> b.append('\f');
                    case 'n' -> b.append('\n');
                    case 'r' -> b.append('\r');
                    case 't' -> b.append('\t');
                    case 'u' -> {
                        if (i + 4 > s.length()) throw error();
                        b.append((char) Integer.parseInt(s.substring(i, i + 4), 16));
                        i += 4;
                    }
                    default -> throw error();
                }
            }
            throw error();
        }

        private Object numero() {
            int ini = i;
            while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            if (ini == i) throw error();
            return Double.parseDouble(s.substring(ini, i));
        }

        private Object literal(String palabra, Object valor) {
            if (!s.startsWith(palabra, i)) throw error();
            i += palabra.length();
            return valor;
        }

        private void espacios() { while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++; }
        private boolean mira(char c) { return i < s.length() && s.charAt(i) == c; }
        private void esperar(char c) { if (!mira(c)) throw error(); i++; }
        private IllegalArgumentException error() { return new IllegalArgumentException("JSON inválido en posición " + i); }
    }
}
