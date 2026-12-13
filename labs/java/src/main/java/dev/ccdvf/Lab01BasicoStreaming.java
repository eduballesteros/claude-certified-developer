package dev.ccdvf;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.http.StreamResponse;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.OutputConfig;
import com.anthropic.models.messages.RawMessageStreamEvent;
import com.anthropic.models.messages.StopReason;

/**
 * Lab 01 · Llamada básica + streaming (D2, D5).
 * La clave se lee de ANTHROPIC_API_KEY mediante fromEnv(); nunca va en el código.
 */
public class Lab01BasicoStreaming {

    static final String MODEL = "claude-opus-5-5";

    public static void main(String[] args) {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();

        // 1. Llamada básica
        MessageCreateParams params = MessageCreateParams.builder()
                .model(MODEL)
                .maxTokens(1024L)
                .system("Eres un tutor conciso. Responde en español en 3 frases como máximo.")
                .addUserMessage("¿Qué diferencia hay entre un workflow y un agente?")
                .outputConfig(OutputConfig.builder().effort(OutputConfig.Effort.LOW).build())
                .build();

        Message msg = client.messages().create(params);
        StopReason stop = msg.stopReason().orElse(null);
        if (StopReason.REFUSAL.equals(stop)) {
            System.out.println("Rechazado: " + msg.stopDetails());
        } else {
            if (StopReason.MAX_TOKENS.equals(stop)) {
                System.out.println("[aviso] respuesta truncada por max_tokens");
            }
            msg.content().stream()
                    .flatMap(b -> b.text().stream())
                    .forEach(t -> System.out.println(t.text()));
        }
        System.out.printf("stop_reason=%s · input=%d · output=%d%n",
                stop, msg.usage().inputTokens(), msg.usage().outputTokens());

        // 2. Streaming: el texto llega en content_block_delta; stop_reason en message_delta; fin en message_stop
        MessageCreateParams streamParams = MessageCreateParams.builder()
                .model(MODEL)
                .maxTokens(2048L)
                .addUserMessage("Explica en un párrafo qué es el prompt caching.")
                .build();

        System.out.println("\n=== Streaming ===");
        try (StreamResponse<RawMessageStreamEvent> stream = client.messages().createStreaming(streamParams)) {
            stream.stream().forEach(event -> {
                event.contentBlockDelta()
                        .flatMap(d -> d.delta().text())
                        .ifPresent(t -> System.out.print(t.text()));
                event.messageDelta()
                        .ifPresent(md -> System.out.printf("%n[message_delta] stop_reason=%s output_tokens=%d%n",
                                md.delta().stopReason().orElse(null), md.usage().outputTokens()));
                if (event.isMessageStop()) {
                    System.out.println("[message_stop] fin del mensaje");
                }
            });
        }
    }
}
