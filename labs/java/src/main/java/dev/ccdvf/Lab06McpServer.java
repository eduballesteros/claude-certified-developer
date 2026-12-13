package dev.ccdvf;

import io.modelcontextprotocol.json.McpJsonDefaults;
import io.modelcontextprotocol.server.McpServer;
import io.modelcontextprotocol.server.McpServerFeatures;
import io.modelcontextprotocol.server.McpSyncServer;
import io.modelcontextprotocol.server.transport.StdioServerTransportProvider;
import io.modelcontextprotocol.spec.McpSchema;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import io.modelcontextprotocol.spec.McpSchema.GetPromptResult;
import io.modelcontextprotocol.spec.McpSchema.Prompt;
import io.modelcontextprotocol.spec.McpSchema.PromptArgument;
import io.modelcontextprotocol.spec.McpSchema.PromptMessage;
import io.modelcontextprotocol.spec.McpSchema.ReadResourceResult;
import io.modelcontextprotocol.spec.McpSchema.Resource;
import io.modelcontextprotocol.spec.McpSchema.ResourceTemplate;
import io.modelcontextprotocol.spec.McpSchema.Role;
import io.modelcontextprotocol.spec.McpSchema.ServerCapabilities;
import io.modelcontextprotocol.spec.McpSchema.TextContent;
import io.modelcontextprotocol.spec.McpSchema.TextResourceContents;
import io.modelcontextprotocol.spec.McpSchema.Tool;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/**
 * Lab 06 · Servidor MCP mínimo por stdio con el SDK oficial de Java (D8). Equivale al Lab 06 de Python.
 *
 * Expone las tres primitivas de servidor:
 * - tool      consultar_stock                    → la invoca el MODELO
 * - resource  inventario://almacenes y la plantilla inventario://almacen/{codigo} → las elige la APLICACIÓN o el usuario
 * - prompt    informe_roturas                    → lo invoca el USUARIO (en Claude Code: /mcp__inventario__informe_roturas)
 *
 * Regla de oro con stdio: stdout es el canal JSON-RPC. Nunca System.out.println; los logs, a System.err.
 * No necesita API key: el servidor no llama a Claude.
 *
 * Compila y empaqueta:  mvn -q package        (genera target/ccdvf-labs.jar)
 * Conéctalo:            claude mcp add inventario -- java -cp /ruta/absoluta/target/ccdvf-labs.jar dev.ccdvf.Lab06McpServer
 */
public class Lab06McpServer {

    static final Map<String, String> ALMACENES = new LinkedHashMap<>();
    static final Map<String, Integer> STOCK = Map.of("ABC-123|MAD", 42, "ABC-123|VLC", 0, "XYZ-999|SEV", 7);
    static final Pattern SKU = Pattern.compile("[A-Z]{3}-\\d{3}");

    static {
        ALMACENES.put("MAD", "Madrid · Coslada");
        ALMACENES.put("VLC", "Valencia · Riba-roja");
        ALMACENES.put("SEV", "Sevilla · Dos Hermanas");
    }

    static void log(String msg) {
        System.err.println("[inventario] " + msg);          // stderr: stdout es del protocolo
    }

    // JSON Schema de la entrada. La descripción es lo que el modelo lee para decidir cómo llamar a la tool (D8).
    static final Map<String, Object> ESQUEMA_STOCK = Map.of(
            "type", "object",
            "properties", Map.of(
                    "sku", Map.of("type", "string",
                            "description", "Código de producto con formato ABC-123 (3 letras, guion, 3 dígitos). No es un nombre."),
                    "almacen", Map.of("type", "string",
                            "description", "Código de almacén: MAD, VLC o SEV. Si se omite, devuelve todos.")),
            "required", List.of("sku"));

    static CallToolResult error(String texto) {
        // Error de negocio: se devuelve como resultado con isError=true para que el modelo pueda corregirse
        return CallToolResult.builder().content(List.of(new TextContent(texto))).isError(true).build();
    }

    static CallToolResult consultarStock(Map<String, Object> args) {
        String sku = String.valueOf(args.getOrDefault("sku", ""));
        Object almacenArg = args.get("almacen");
        String almacen = almacenArg == null ? null : almacenArg.toString();
        log("consultar_stock sku=" + sku + " almacen=" + almacen);

        if (!SKU.matcher(sku).matches()) {
            return error("SKU inválido '" + sku + "'. Formato esperado: ABC-123.");
        }
        if (almacen != null && !ALMACENES.containsKey(almacen)) {
            return error("Almacén desconocido '" + almacen + "'. Válidos: " + String.join(", ", ALMACENES.keySet()) + ".");
        }
        // Respuesta mínima y accionable: solo unidades por almacén
        StringBuilder json = new StringBuilder("{\"sku\":\"" + sku + "\",\"unidades\":{");
        List<String> codigos = almacen != null ? List.of(almacen) : List.copyOf(ALMACENES.keySet());
        for (int i = 0; i < codigos.size(); i++) {
            String a = codigos.get(i);
            json.append(i > 0 ? "," : "").append('"').append(a).append("\":").append(STOCK.getOrDefault(sku + "|" + a, 0));
        }
        json.append("}}");
        return CallToolResult.builder().content(List.of(new TextContent(json.toString()))).build();
    }

    public static void main(String[] args) {
        var transport = new StdioServerTransportProvider(McpJsonDefaults.getMapper());

        var tool = McpServerFeatures.SyncToolSpecification.builder()
                .tool(Tool.builder("consultar_stock", ESQUEMA_STOCK)
                        .description("Devuelve las unidades disponibles de un SKU, por almacén. "
                                + "Si el SKU no tiene formato válido, devuelve un error que explica el formato esperado.")
                        .build())
                .callHandler((exchange, request) -> consultarStock(request.arguments()))
                .build();

        var almacenes = new McpServerFeatures.SyncResourceSpecification(
                Resource.builder("inventario://almacenes", "almacenes")
                        .description("Lista de almacenes disponibles")
                        .mimeType("application/json")
                        .build(),
                (exchange, request) -> {
                    StringBuilder json = new StringBuilder("{");
                    ALMACENES.forEach((k, v) -> json.append(json.length() > 1 ? "," : "")
                            .append('"').append(k).append("\":\"").append(v).append('"'));
                    json.append('}');
                    return ReadResourceResult.builder(List.of(
                            TextResourceContents.builder(request.uri(), json.toString())
                                    .mimeType("application/json").build())).build();
                });

        var detalleAlmacen = new McpServerFeatures.SyncResourceTemplateSpecification(
                ResourceTemplate.builder("inventario://almacen/{codigo}", "detalle_almacen")
                        .description("Ficha de un almacén concreto (resource template)")
                        .mimeType("text/plain")
                        .build(),
                (exchange, request) -> {
                    String codigo = request.uri().substring(request.uri().lastIndexOf('/') + 1);
                    String texto = ALMACENES.getOrDefault(codigo, "Almacén " + codigo + " no encontrado");
                    return ReadResourceResult.builder(List.of(
                            TextResourceContents.builder(request.uri(), texto).mimeType("text/plain").build())).build();
                });

        var informe = new McpServerFeatures.SyncPromptSpecification(
                Prompt.builder("informe_roturas")
                        .description("Plantilla para pedir un informe de roturas de stock de un almacén")
                        .arguments(List.of(PromptArgument.builder("almacen")
                                .description("Código de almacén (MAD, VLC, SEV)").required(true).build()))
                        .build(),
                (exchange, request) -> {
                    Object almacen = request.arguments().get("almacen");
                    String texto = "Revisa el stock del almacén " + almacen + " con la tool consultar_stock para los SKU "
                            + "ABC-123 y XYZ-999. Lista los que estén a 0 unidades y propone una acción para cada uno. "
                            + "Formato: tabla breve.";
                    return GetPromptResult.builder(List.of(
                            PromptMessage.builder(Role.USER, TextContent.builder(texto).build()).build())).build();
                });

        McpSyncServer server = McpServer.sync(transport)
                .serverInfo("inventario", "1.0.0")
                .instructions("Servidor de inventario de ejemplo: stock por SKU, almacenes y un prompt de informe.")
                .capabilities(ServerCapabilities.builder().tools(false).resources(false, false).prompts(false).build())
                .build();
        server.addTool(tool);
        server.addResource(almacenes);
        server.addResourceTemplate(detalleAlmacen);
        server.addPrompt(informe);
        log("arrancando por stdio");
        // El transporte stdio mantiene vivo el proceso mientras el cliente tenga abierto stdin
    }
}
