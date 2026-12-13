package dev.ccdvf;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.models.messages.ContentBlock;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.StopReason;
import com.anthropic.models.messages.Tool;
import com.anthropic.models.messages.ToolResultBlockParam;
import com.anthropic.models.messages.ToolUseBlock;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Lab 02 · Bucle completo de tool use (D1, D8).
 * Ejecuta todas las tool_use, devuelve todos los tool_result en UN mensaje user, usa isError y limita iteraciones.
 */
public class Lab02ToolUse {

    static final String MODEL = "claude-opus-5-5";
    static final int MAX_ITERACIONES = 8;
    static final Map<String, String> PEDIDOS = Map.of("ORD-482913", "{\"estado\":\"en reparto\",\"eta\":\"mañana\"}");

    record Resultado(String contenido, boolean error) {}

    static Tool toolPedido() {
        return Tool.builder()
                .name("get_order_status")
                .description("Devuelve el estado de un pedido. order_id tiene formato ORD-123456 (ORD- y 6 dígitos), "
                        + "NO es el nombre del cliente. Si el cliente no ha dado el ID, pídeselo antes de llamar.")
                .inputSchema(Tool.InputSchema.builder()
                        .properties(Tool.InputSchema.Properties.builder()
                                .putAdditionalProperty("order_id", JsonValue.from(Map.of(
                                        "type", "string", "description", "Ej.: ORD-482913")))
                                .build())
                        .required(List.of("order_id"))
                        .build())
                .build();
    }

    static Resultado ejecutar(ToolUseBlock tu) {
        @SuppressWarnings("unchecked")
        Map<String, Object> input = tu._input().convert(Map.class);
        if (!"get_order_status".equals(tu.name())) {
            return new Resultado("Tool desconocida: " + tu.name(), true);
        }
        String id = String.valueOf(input.getOrDefault("order_id", ""));
        if (!id.matches("ORD-\\d{6}")) {
            return new Resultado("order_id inválido '" + id + "'. Formato ORD-123456. Pide el ID al cliente.", true);
        }
        String pedido = PEDIDOS.get(id);
        return pedido == null
                ? new Resultado("No existe el pedido " + id + ". Confirma el ID con el cliente.", true)
                : new Resultado(pedido, false);
    }

    public static void main(String[] args) {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();
        String pregunta = args.length > 0 ? String.join(" ", args) : "¿Dónde está mi pedido ORD-482913?";

        MessageCreateParams.Builder conversacion = MessageCreateParams.builder()
                .model(MODEL)
                .maxTokens(4096L)
                .system("Eres un agente de soporte. Usa las tools para obtener datos; no los inventes.")
                .addTool(toolPedido())                // tool_choice por defecto: auto
                .addUserMessage(pregunta);

        for (int i = 1; i <= MAX_ITERACIONES; i++) {
            Message resp = client.messages().create(conversacion.build());
            StopReason stop = resp.stopReason().orElse(null);
            System.out.println("[iteración " + i + "] stop_reason=" + stop);

            if (!StopReason.TOOL_USE.equals(stop)) {
                resp.content().stream().flatMap(b -> b.text().stream())
                        .forEach(t -> System.out.println("\nRespuesta: " + t.text()));
                return;
            }

            conversacion.addMessage(resp);         // turno assistant completo
            List<ContentBlockParam> resultados = new ArrayList<>();
            for (ContentBlock bloque : resp.content()) {
                bloque.toolUse().ifPresent(tu -> {
                    Resultado r = ejecutar(tu);
                    System.out.println("   -> " + tu.name() + " = " + r.contenido() + (r.error() ? " [ERROR]" : ""));
                    resultados.add(ContentBlockParam.ofToolResult(ToolResultBlockParam.builder()
                            .toolUseId(tu.id())
                            .content(r.contenido())
                            .isError(r.error())
                            .build()));
                });
            }
            conversacion.addUserMessageOfContentBlockParams(resultados);   // todos juntos, sin texto detrás
        }
        System.out.println("Límite de iteraciones alcanzado: revisa la traza.");
    }
}
