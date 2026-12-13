"""Lab 01 · Llamada básica + streaming (D2, D5).

Ejecuta:  python main.py
La clave se lee de ANTHROPIC_API_KEY (o de `ant auth login`); nunca va en el código.
"""
import anthropic

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()  # lee la credencial del entorno


def llamada_basica() -> None:
    print("=== 1. Llamada básica ===")
    msg = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system="Eres un tutor conciso. Responde en español en 3 frases como máximo.",
        messages=[{"role": "user", "content": "¿Qué diferencia hay entre un workflow y un agente?"}],
        output_config={"effort": "low"},  # tarea sencilla: menos razonamiento, menos coste
    )
    # Comprueba SIEMPRE el stop_reason antes de usar la respuesta
    if msg.stop_reason == "refusal":
        print("Rechazado:", msg.stop_details)
        return
    if msg.stop_reason == "max_tokens":
        print("[aviso] respuesta truncada por max_tokens")
    texto = "".join(b.text for b in msg.content if b.type == "text")
    print(texto)
    u = msg.usage
    print(f"stop_reason={msg.stop_reason} · input={u.input_tokens} · output={u.output_tokens} · request_id={msg._request_id}")


def streaming_con_helper() -> None:
    print("\n=== 2. Streaming con helper (text_stream + get_final_message) ===")
    with client.messages.stream(
        model=MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": "Explica en un párrafo qué es el prompt caching."}],
    ) as stream:
        for fragmento in stream.text_stream:
            print(fragmento, end="", flush=True)
        final = stream.get_final_message()
    print(f"\n[stop_reason={final.stop_reason} · output_tokens={final.usage.output_tokens}]")


def streaming_eventos_crudos() -> None:
    """Muestra el orden real de eventos SSE: útil para la pregunta de muestra 1 de la guía."""
    print("\n=== 3. Eventos SSE crudos ===")
    stop_reason = None
    try:
        stream = client.messages.create(
            model=MODEL,
            max_tokens=512,
            messages=[{"role": "user", "content": "Di 'hola' y una frase corta."}],
            stream=True,
        )
        for ev in stream:
            if ev.type == "content_block_delta":
                continue  # muchos; no los imprimimos uno a uno
            print("evento:", ev.type, getattr(ev, "index", ""))
            if ev.type == "message_delta":
                stop_reason = ev.delta.stop_reason  # aquí llega el stop_reason
                print("   usage acumulado (salida):", ev.usage.output_tokens)
            if ev.type == "message_stop":
                break  # evento terminal; content_block_stop NO lo es
    except anthropic.APIStatusError as e:
        # Un 'error' a mitad de stream (p. ej. overloaded_error) llega como excepción y el SDK no lo reintenta
        print("Error durante el stream:", e.status_code, e)
    print("stop_reason final:", stop_reason)


if __name__ == "__main__":
    try:
        llamada_basica()
        streaming_con_helper()
        streaming_eventos_crudos()
    except anthropic.AuthenticationError:
        print("401: revisa ANTHROPIC_API_KEY (o ejecuta `ant auth login`).")
    except anthropic.RateLimitError as e:
        print("429:", e.response.headers.get("retry-after"), e)
