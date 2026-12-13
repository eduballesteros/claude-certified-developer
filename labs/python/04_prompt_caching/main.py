"""Lab 04 · Prompt caching en capas y medición de tokens (D5).

Reproduce la pregunta de muestra 2 de la guía: breakpoint tras tools+system y otro tras el documento de política.
Hace 3 peticiones y muestra cache_creation_input_tokens / cache_read_input_tokens / input_tokens, más el coste estimado.

Ejecuta:  python main.py
Precios de Opus 5.5 verificados el 2026-12-11 en https://platform.claude.com/docs/en/about-claude/pricing
"""
import anthropic

MODEL = "claude-opus-5-5"
PRECIO_INPUT = 4.00 / 1_000_000          # $/token
MULT_ESCRITURA_5M = 1.25
MULT_LECTURA = 0.05                      # Opus 5.5 y Sonnet 5.5 (0,1 en el resto de modelos)
client = anthropic.Anthropic()

# Prefijo estable (> 512 tokens, mínimo cacheable en Opus 5.5)
SYSTEM_ESTABLE = (
    "Eres el asistente de políticas de ACME. Responde solo con la política proporcionada; "
    "si no aparece, responde exactamente NO_ENCONTRADO.\n\n"
    + "\n".join(f"Regla general {i}: trata al cliente con cortesía y cita la sección aplicable." for i in range(1, 80))
)

TOOLS = [{
    "name": "abrir_ticket",
    "description": "Abre un ticket de soporte cuando la consulta requiere intervención humana.",
    "input_schema": {"type": "object", "properties": {"motivo": {"type": "string"}},
                     "required": ["motivo"], "additionalProperties": False},
    "cache_control": {"type": "ephemeral"},   # BP1 (capa 1): tools; el system va justo después
}]

POLITICA_CLIENTE = "POLÍTICA DE DEVOLUCIONES (cliente: TiendaX)\n" + "\n".join(
    f"Sección {i}: los artículos de la categoría {i} se pueden devolver en {10 + i % 20} días con ticket." for i in range(1, 120)
)

PREGUNTAS = [
    "¿En cuántos días puedo devolver un artículo de la categoría 7?",
    "¿Y uno de la categoría 33?",
    "¿Hacéis envíos a Marte?",
]


def preguntar(pregunta: str) -> anthropic.types.Message:
    return client.messages.create(
        model=MODEL,
        max_tokens=512,
        tools=TOOLS,
        system=[
            # BP2 (capa 1 completa): tools + system, cambian solo con un despliegue
            {"type": "text", "text": SYSTEM_ESTABLE, "cache_control": {"type": "ephemeral"}},
        ],
        messages=[{
            "role": "user",
            "content": [
                # BP3 (capa 2): documento por cliente, cambia pocas veces al día
                {"type": "text", "text": POLITICA_CLIENTE, "cache_control": {"type": "ephemeral"}},
                # Parte variable: SIN breakpoint (si lo pusieras aquí, el prefijo nunca se repetiría)
                {"type": "text", "text": pregunta},
            ],
        }],
        output_config={"effort": "low"},
    )


def coste_entrada(u) -> float:
    return PRECIO_INPUT * (
        u.input_tokens
        + u.cache_creation_input_tokens * MULT_ESCRITURA_5M
        + u.cache_read_input_tokens * MULT_LECTURA
    )


if __name__ == "__main__":
    print(f"{'#':<3}{'escrito':>10}{'leído':>10}{'sin caché':>11}{'total':>9}{'$ entrada':>12}{'$ sin caché':>13}")
    for i, q in enumerate(PREGUNTAS, 1):
        r = preguntar(q)
        u = r.usage
        total = u.input_tokens + u.cache_creation_input_tokens + u.cache_read_input_tokens
        print(f"{i:<3}{u.cache_creation_input_tokens:>10}{u.cache_read_input_tokens:>10}{u.input_tokens:>11}"
              f"{total:>9}{coste_entrada(u):>12.5f}{total * PRECIO_INPUT:>13.5f}")
        texto = "".join(b.text for b in r.content if b.type == "text").strip().replace("\n", " ")
        print(f"   -> {texto[:110]}")
    print("\nEsperado: la 1.ª petición escribe caché; las siguientes (dentro de 5 min) la leen.")
    print("Si 'leído' es 0 siempre: hay un invalidador (timestamp, tools que cambian) o el prefijo es < 512 tokens.")
