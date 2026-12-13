package dev.ccdvf;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.CacheControlEphemeral;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.TextBlockParam;
import com.anthropic.models.messages.Usage;

import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

/**
 * Lab 04 · Prompt caching en capas y medición de tokens (D5).
 * Breakpoint 1: tras el system estable. Breakpoint 2: tras el documento por cliente. La pregunta queda fuera.
 * Precios de Opus 5.5 verificados el 2026-12-11: input 4 $/MTok, escritura 5 min 1,25x, lectura 0,05x.
 */
public class Lab04PromptCaching {

    static final String MODEL = "claude-opus-5-5";
    static final double PRECIO_INPUT = 4.00 / 1_000_000;

    static final String SYSTEM_ESTABLE = "Eres el asistente de políticas de ACME. Responde solo con la política; "
            + "si no aparece, responde NO_ENCONTRADO.\n"
            + IntStream.rangeClosed(1, 80).mapToObj(i -> "Regla general " + i + ": cita la sección aplicable.")
                    .collect(Collectors.joining("\n"));

    static final String POLITICA = "POLÍTICA DE DEVOLUCIONES (TiendaX)\n"
            + IntStream.rangeClosed(1, 120)
                    .mapToObj(i -> "Sección " + i + ": categoría " + i + " se devuelve en " + (10 + i % 20) + " días.")
                    .collect(Collectors.joining("\n"));

    static Message preguntar(AnthropicClient client, String pregunta) {
        CacheControlEphemeral bp = CacheControlEphemeral.builder().build();
        MessageCreateParams params = MessageCreateParams.builder()
                .model(MODEL)
                .maxTokens(512L)
                .systemOfTextBlockParams(List.of(
                        TextBlockParam.builder().text(SYSTEM_ESTABLE).cacheControl(bp).build()))      // BP1
                .addUserMessageOfContentBlockParams(List.of(
                        ContentBlockParam.ofText(TextBlockParam.builder().text(POLITICA).cacheControl(bp).build()), // BP2
                        ContentBlockParam.ofText(TextBlockParam.builder().text(pregunta).build())))  // variable, sin BP
                .build();
        return client.messages().create(params);
    }

    public static void main(String[] args) {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();
        List<String> preguntas = List.of(
                "¿En cuántos días devuelvo un artículo de la categoría 7?",
                "¿Y de la categoría 33?",
                "¿Hacéis envíos a Marte?");

        System.out.printf("%-3s%10s%10s%11s%12s%n", "#", "escrito", "leído", "sin caché", "$ entrada");
        int n = 1;
        for (String q : preguntas) {
            Usage u = preguntar(client, q).usage();
            long escrito = u.cacheCreationInputTokens().orElse(0L);
            long leido = u.cacheReadInputTokens().orElse(0L);
            double coste = PRECIO_INPUT * (u.inputTokens() + escrito * 1.25 + leido * 0.05);
            System.out.printf("%-3d%10d%10d%11d%12.5f%n", n++, escrito, leido, u.inputTokens(), coste);
        }
        System.out.println("La 1.ª petición escribe; las siguientes (<5 min) leen. Si 'leído' es 0, busca un invalidador.");
    }
}
