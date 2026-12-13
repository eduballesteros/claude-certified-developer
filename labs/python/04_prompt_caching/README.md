# Lab 04 · Prompt caching y medición de tokens

**Dominio:** D5 (Cost Diagnosis and Optimization) · relacionado con la pregunta de muestra 2 de la guía.

## Qué hace
- Construye un prefijo estable (tools + system) y un documento de política por cliente.
- Coloca breakpoints **en capas**: tras las tools, tras el system y tras el documento. La pregunta variable queda **fuera** de la caché.
- Lanza 3 preguntas y muestra por petición `cache_creation_input_tokens`, `cache_read_input_tokens`, `input_tokens`
  y el coste de entrada estimado frente a no cachear (precios de Opus 5.5 del 2026-12-11).

Total de entrada = `cache_read_input_tokens + cache_creation_input_tokens + input_tokens`.

## Ejecutar
```bash
python main.py
```

## Retos (cada uno enseña una trampa del examen)
1. Mueve el `cache_control` del documento a la pregunta variable → las lecturas caen a 0 en la capa 2.
2. Añade `datetime.now()` al principio de `SYSTEM_ESTABLE` → no vuelve a haber lecturas.
3. Cambia la descripción de la tool entre peticiones → se invalida todo (tools están al principio del prefijo).
4. Reduce `SYSTEM_ESTABLE` a 2 líneas y quita las tools → por debajo de 512 tokens no se cachea (sin error).
5. Cambia a `"ttl": "1h"` y recalcula con multiplicador de escritura 2×.

Docs: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
