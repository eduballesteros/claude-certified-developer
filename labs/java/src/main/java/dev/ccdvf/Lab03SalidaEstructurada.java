package dev.ccdvf;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.models.messages.StopReason;
import com.anthropic.models.messages.StructuredMessage;
import com.anthropic.models.messages.StructuredMessageCreateParams;

import java.util.List;

/**
 * Lab 03 · Salida estructurada (D6).
 * outputConfig(Clase.class) deriva el JSON Schema de la clase y devuelve el objeto ya deserializado.
 * El esquema garantiza la forma; la coherencia (el total cuadra) la valida tu código.
 */
public class Lab03SalidaEstructurada {

    static final String MODEL = "claude-opus-5-5";

    public static class Linea {
        public String concepto;
        public int cantidad;
        public double precioUnitario;
    }

    public static class Factura {
        public String numero;
        public String fechaIso;
        public String moneda;
        public List<Linea> lineas;
        public double total;
        public boolean encontrado;
    }

    static List<String> validarNegocio(Factura f) {
        double suma = f.lineas.stream().mapToDouble(l -> l.cantidad * l.precioUnitario).sum();
        return Math.abs(suma - f.total) > 0.01
                ? List.of("total " + f.total + " ≠ suma de líneas " + suma)
                : List.of();
    }

    public static void main(String[] args) {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();
        String texto = args.length > 0 ? String.join(" ", args)
                : "Invoice INV-77 · 2026-12-01 · 3 x Widget @ $10.00 · TOTAL $35.00";

        StructuredMessageCreateParams<Factura> params = com.anthropic.models.messages.MessageCreateParams.builder()
                .model(MODEL)
                .maxTokens(2048L)
                .system("Extrae los datos de la factura. Si no es una factura, encontrado=false.")
                .addUserMessage("<documento>" + texto + "</documento>")
                .outputConfig(Factura.class)
                .build();

        StructuredMessage<Factura> resp = client.messages().create(params);
        StopReason stop = resp.stopReason().orElse(null);
        if (!StopReason.END_TURN.equals(stop)) {           // max_tokens o refusal: no hay JSON fiable
            System.out.println("Sin salida utilizable: stop_reason=" + stop);
            return;
        }
        resp.content().stream()
                .flatMap(b -> b.text().stream())
                .forEach(t -> {
                    Factura f = t.text();
                    if (!f.encontrado) {
                        System.out.println("NO_ENCONTRADO");
                        return;
                    }
                    System.out.printf("Factura %s · %s · %d líneas · total %.2f %s%n",
                            f.numero, f.fechaIso, f.lineas.size(), f.total, f.moneda);
                    List<String> problemas = validarNegocio(f);
                    System.out.println("Validación de negocio: " + (problemas.isEmpty() ? "OK" : problemas));
                });
    }
}
