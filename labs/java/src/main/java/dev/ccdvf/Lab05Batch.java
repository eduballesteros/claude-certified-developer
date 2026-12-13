package dev.ccdvf;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.http.StreamResponse;
import com.anthropic.models.messages.batches.BatchCreateParams;
import com.anthropic.models.messages.batches.MessageBatch;
import com.anthropic.models.messages.batches.MessageBatchIndividualResponse;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Lab 05 · Message Batches API (D2, D5).
 * -50 % de coste; resultados en cualquier orden -> se emparejan por custom_id.
 * Uso: mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab05Batch [-Dexec.args=msgbatch_...]
 */
public class Lab05Batch {

    static final String MODEL = "claude-haiku-5-5";

    static final Map<String, String> RESENAS = new LinkedHashMap<>(Map.of(
            "r-001", "Llegó rapidísimo y funciona perfecto.",
            "r-002", "La caja venía rota y el soporte no contesta.",
            "r-003", "Está bien, sin más."));

    public static void main(String[] args) throws InterruptedException {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();
        String batchId = args.length > 0 ? args[0] : crear(client);

        MessageBatch lote;
        do {
            lote = client.messages().batches().retrieve(batchId);
            System.out.println("estado=" + lote.processingStatus() + " " + lote.requestCounts());
            if (!lote.processingStatus().equals(MessageBatch.ProcessingStatus.ENDED)) {
                Thread.sleep(30_000);
            }
        } while (!lote.processingStatus().equals(MessageBatch.ProcessingStatus.ENDED));

        try (StreamResponse<MessageBatchIndividualResponse> resultados =
                     client.messages().batches().resultsStreaming(batchId)) {
            resultados.stream().forEach(r -> {
                String original = RESENAS.getOrDefault(r.customId(), "?");
                if (r.result().isSucceeded()) {
                    String texto = r.result().asSucceeded().message().content().stream()
                            .flatMap(b -> b.text().stream()).map(t -> t.text()).reduce("", String::concat);
                    System.out.println(r.customId() + ": " + texto.trim() + "  ← " + original);
                } else {
                    System.out.println(r.customId() + ": " + r.result());   // errored / canceled / expired
                }
            });
        }
    }

    static String crear(AnthropicClient client) {
        BatchCreateParams.Builder b = BatchCreateParams.builder();
        RESENAS.forEach((id, texto) -> b.addRequest(BatchCreateParams.Request.builder()
                .customId(id)
                .params(BatchCreateParams.Request.Params.builder()
                        .model(MODEL)
                        .maxTokens(32L)
                        .system("Clasifica el sentimiento como positivo, negativo o neutro. Responde solo la palabra.")
                        .addUserMessage(texto)
                        .build())
                .build()));
        MessageBatch lote = client.messages().batches().create(b.build());
        System.out.println("Lote creado: " + lote.id());
        return lote.id();
    }
}
