import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/**
 * Hook PreToolUse para Claude Code, en Java (D3, D7). Equivale a block_dangerous.py del Lab 08 de Python.
 * Bloquea comandos Bash destructivos y el acceso a ficheros de secretos.
 *
 * Es un único fichero sin dependencias: Claude Code lo lanza con el "source launcher" de Java 21
 *   java "$CLAUDE_PROJECT_DIR/.claude/hooks/BlockDangerous.java"
 * que compila en memoria y ejecuta (≈1 s por llamada).
 *
 * Contrato (https://code.claude.com/docs/en/hooks):
 *  - Claude Code envía por stdin un JSON con session_id, cwd, hook_event_name, tool_name, tool_input...
 *  - exit 0 + JSON en stdout   → decisión estructurada (aquí: permissionDecision "deny" con motivo)
 *  - exit 2 + motivo en stderr → bloquear (forma simple)
 *  - otro código                → error no bloqueante (por eso en settings.json va onFailure: "block")
 * Si la entrada es ilegible, sale con 2: fail closed.
 */
public class BlockDangerous {

    record Regla(Pattern patron, String motivo) {}

    static final List<Regla> PATRONES_BASH = List.of(
            new Regla(Pattern.compile("\\brm\\s+-[a-zA-Z]*r[a-zA-Z]*f?\\s+(/|~|\\*|\\.)(\\s|$)"), "borrado recursivo de una ruta crítica"),
            new Regla(Pattern.compile("\\bgit\\s+push\\b.*(--force|-f)\\b.*\\b(main|master)\\b"), "force push a la rama principal"),
            new Regla(Pattern.compile("\\bgit\\s+push\\b.*\\b(main|master)\\b.*(--force|-f)\\b"), "force push a la rama principal"),
            new Regla(Pattern.compile("\\bcurl\\b[^|]*\\|\\s*(ba)?sh\\b"), "ejecutar un script descargado"),
            new Regla(Pattern.compile("\\b(cat|less|more|type)\\b.*\\.env\\b"), "leer ficheros .env"),
            new Regla(Pattern.compile("\\bdd\\s+if=.*\\bof=/dev/"), "escritura directa a un dispositivo"));

    static final Pattern RUTAS_SECRETAS = Pattern.compile("(^|[\\\\/])(\\.env(\\..*)?|id_rsa|.*\\.pem)$");

    public static void main(String[] args) throws IOException {
        Map<String, Object> datos;
        try {
            String entrada = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
            Object raiz = new MiniJson(entrada).leer();
            if (!(raiz instanceof Map<?, ?>)) throw new IllegalArgumentException("no es un objeto");
            @SuppressWarnings("unchecked") Map<String, Object> m = (Map<String, Object>) raiz;
            datos = m;
        } catch (RuntimeException e) {
            System.err.println("Entrada del hook ilegible: se bloquea por seguridad");
            System.exit(2);                                      // fail closed
            return;
        }

        String herramienta = String.valueOf(datos.getOrDefault("tool_name", ""));
        Map<?, ?> entrada = datos.get("tool_input") instanceof Map<?, ?> t ? t : Map.of();

        if (herramienta.equals("Bash")) {
            String comando = String.valueOf(entrada.containsKey("command") ? entrada.get("command") : "");
            for (Regla r : PATRONES_BASH) {
                if (r.patron().matcher(comando).find()) denegar(r.motivo());
            }
        } else if (List.of("Read", "Edit", "Write").contains(herramienta)) {
            String ruta = String.valueOf(entrada.containsKey("file_path") ? entrada.get("file_path") : "");
            if (RUTAS_SECRETAS.matcher(ruta).find()) denegar("acceso a fichero de secretos (" + ruta + ")");
        }
        System.exit(0);                                          // sin salida: decisión normal de permisos
    }

    static void denegar(String motivo) {
        String json = "{\"hookSpecificOutput\":{\"hookEventName\":\"PreToolUse\",\"permissionDecision\":\"deny\","
                + "\"permissionDecisionReason\":\"" + escapar("Bloqueado por política del proyecto: " + motivo + ".") + "\"}}";
        System.out.write(json.getBytes(StandardCharsets.UTF_8), 0, json.getBytes(StandardCharsets.UTF_8).length);
        System.out.flush();
        System.exit(0);
    }

    static String escapar(String s) {
        StringBuilder b = new StringBuilder();
        for (char c : s.toCharArray()) {
            switch (c) {
                case '"' -> b.append("\\\"");
                case '\\' -> b.append("\\\\");
                case '\n' -> b.append("\\n");
                case '\r' -> b.append("\\r");
                case '\t' -> b.append("\\t");
                default -> { if (c < 0x20) b.append(String.format("\\u%04x", (int) c)); else b.append(c); }
            }
        }
        return b.toString();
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
