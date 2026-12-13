"""Lab 03 · Salida estructurada + parseo defensivo (D6).

Extrae datos de facturas con `client.messages.parse(output_format=ModeloPydantic)`.
El esquema garantiza la FORMA; las reglas de negocio las valida tu código.

Ejecuta:  python main.py
"""
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()


class Linea(BaseModel):
    concepto: str
    cantidad: int
    precio_unitario: float


class Factura(BaseModel):
    numero: str
    fecha_iso: str = Field(description="Fecha en formato YYYY-MM-DD")
    moneda: Literal["EUR", "USD", "GBP"]
    lineas: list[Linea]
    total: float
    encontrado: bool = Field(description="false si el texto no es una factura o faltan datos clave")


FACTURAS = [
    "FACTURA N.º F-2026-0193 · 03/11/2026\n2 x Licencia anual (120,00 €)\n1 x Soporte premium (60,00 €)\nTOTAL: 300,00 €",
    "Hola, te escribo para quedar el jueves a comer. ¡Un abrazo!",
    "Invoice INV-77 · 2026-12-01 · 3 x Widget @ $10.00 · TOTAL $35.00",  # el total no cuadra
]


def validar_negocio(f: Factura) -> list[str]:
    """Lo que el esquema NO garantiza: coherencia de valores."""
    problemas = []
    suma = round(sum(l.cantidad * l.precio_unitario for l in f.lineas), 2)
    if abs(suma - f.total) > 0.01:
        problemas.append(f"total {f.total} ≠ suma de líneas {suma}")
    if any(l.cantidad <= 0 for l in f.lineas):
        problemas.append("cantidad no positiva")
    return problemas


def extraer(texto: str) -> None:
    resp = client.messages.parse(
        model=MODEL,
        max_tokens=2048,
        system="Extrae los datos de la factura. Si el texto no es una factura, devuelve encontrado=false y campos vacíos.",
        messages=[{"role": "user", "content": f"<documento>\n{texto}\n</documento>"}],
        output_format=Factura,
        output_config={"effort": "low"},
    )
    # Parseo defensivo: el esquema no protege frente a truncado ni rechazo
    if resp.stop_reason == "max_tokens":
        print("  [error] salida truncada: sube max_tokens")
        return
    if resp.stop_reason == "refusal":
        print("  [rechazo]", resp.stop_details)
        return
    factura = resp.parsed_output
    if factura is None or not factura.encontrado:
        print("  NO_ENCONTRADO")
        return
    print(" ", factura.model_dump_json())
    problemas = validar_negocio(factura)
    print("  validación de negocio:", "OK" if not problemas else problemas)


if __name__ == "__main__":
    for i, t in enumerate(FACTURAS, 1):
        print(f"Documento {i}:")
        extraer(t)
