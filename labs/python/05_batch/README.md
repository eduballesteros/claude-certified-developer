# Lab 05 · Message Batches API

**Dominios:** D2 (tiempo real vs batch) · D5 (coste).

## Qué hace
- Crea un lote con una petición por reseña (`custom_id` estable) usando Haiku 5.5 y salida estructurada.
- Sondea `processing_status` hasta `ended` y muestra `request_counts`.
- Lee los resultados (JSONL) **emparejando por `custom_id`**, y trata `succeeded` / `errored` / `canceled` / `expired`.

Datos del 2026-12-11: −50 % de precio, ≤100 000 peticiones o 256 MB por lote, la mayoría termina en <1 h, caduca a las 24 h,
resultados disponibles 29 días (https://platform.claude.com/docs/en/build-with-claude/batch-processing).

## Ejecutar
```bash
python main.py                    # crea y espera (puede tardar minutos)
python main.py msgbatch_0123...   # retoma un lote existente
```

## Retos
- Mete a propósito un parámetro inválido en una petición: el lote se crea igual y esa petición sale `errored` al final (validación asíncrona).
- Añade un prefijo común largo con `cache_control` y `"ttl": "1h"` (recomendado en batch).
- Cancela un lote en curso con `client.messages.batches.cancel(id)` y observa los `canceled`.
