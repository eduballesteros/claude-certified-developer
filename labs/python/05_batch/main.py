"""Lab 05 · Message Batches API (D2, D5).

Clasifica reseñas en lote (-50 % de coste), sondea el estado y empareja resultados por custom_id.

Ejecuta:  python main.py            (crea el lote y espera)
          python main.py msgbatch_…  (retoma un lote existente)
"""
import json
import sys
import time

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

MODEL = "claude-haiku-5-5"   # clasificación masiva: modelo rápido y barato
client = anthropic.Anthropic()

RESENAS = {
    "r-001": "Llegó rapidísimo y funciona perfecto.",
    "r-002": "La caja venía rota y el soporte no contesta.",
    "r-003": "Está bien, sin más.",
    "r-004": "Me cobraron dos veces. Muy decepcionado.",
}

ESQUEMA = {
    "type": "object",
    "properties": {"sentimiento": {"type": "string", "enum": ["positivo", "negativo", "neutro"]}},
    "required": ["sentimiento"],
    "additionalProperties": False,
}


def crear_lote() -> str:
    peticiones = [
        Request(
            custom_id=rid,  # ^[a-zA-Z0-9_-]{1,64}$ ; es la ÚNICA forma fiable de emparejar resultados
            params=MessageCreateParamsNonStreaming(
                model=MODEL,
                max_tokens=64,
                system="Clasifica el sentimiento de la reseña.",
                messages=[{"role": "user", "content": texto}],
                output_config={"format": {"type": "json_schema", "schema": ESQUEMA}},
            ),
        )
        for rid, texto in RESENAS.items()
    ]
    lote = client.messages.batches.create(requests=peticiones)
    print("Lote creado:", lote.id, lote.processing_status)
    return lote.id


def esperar(batch_id: str, intervalo: int = 30) -> None:
    while True:
        lote = client.messages.batches.retrieve(batch_id)
        c = lote.request_counts
        print(f"estado={lote.processing_status} · ok={c.succeeded} err={c.errored} proc={c.processing} exp={c.expired}")
        if lote.processing_status == "ended":
            return
        time.sleep(intervalo)


def leer_resultados(batch_id: str) -> None:
    for r in client.messages.batches.results(batch_id):  # el orden NO está garantizado
        original = RESENAS.get(r.custom_id, "?")
        if r.result.type == "succeeded":
            texto = "".join(b.text for b in r.result.message.content if b.type == "text")
            print(f"{r.custom_id}: {json.loads(texto)['sentimiento']:<9} ← {original}")
        elif r.result.type == "errored":
            print(f"{r.custom_id}: ERROR {r.result.error}")   # p. ej. params inválidos: se validan de forma asíncrona
        else:
            print(f"{r.custom_id}: {r.result.type}")          # canceled / expired (expired no se factura)


if __name__ == "__main__":
    bid = sys.argv[1] if len(sys.argv) > 1 else crear_lote()
    esperar(bid)
    leer_resultados(bid)
