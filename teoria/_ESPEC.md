# Especificación de los fragmentos de teoría

Cada fragmento es **una `<section>` HTML por dominio**, sin `<html>`, `<head>`, `<style>` ni `<script>`. Se inserta dentro de `teoria/_plantilla.html`, que ya tiene todo el CSS. Lee la plantilla para ver qué clases existen.

## Lector y objetivo

- El lector programa bien en **Java**, pero **nunca ha usado una API de modelos de lenguaje** («no tengo ni idea»). Prepara el examen Claude Certified Developer – Foundations (CCDVF), guía v1.1, el 30-dic-2026.
- Es **teoría para aprender desde cero**, no una chuleta. Primero el concepto y por qué existe, con una analogía si ayuda; luego cómo se usa, con ejemplos; después lo que pregunta el examen y las trampas.
- Tiene que cubrir **todo** lo que la guía oficial exige del dominio (`fuentes/guia-examen-es.md` §5) y **todo** lo que contiene la ficha `dominios/dX…md`: conceptos, decisiones típicas, trampas y autoevaluación. Que no falte nada.
- Escribe en español de España y tutea. Frases claras, sin relleno ni frases de marketing. Deja en inglés los nombres de API, parámetros, eventos y productos (`stop_reason`, *prompt caching*, *tool use*), y explícalos la primera vez que aparezcan.

## Exactitud (obligatorio)

- **La única fuente es el kit**: `dominios/`, `chuletas/`, `fuentes/guia-examen-es.md`, `enlaces.md`, `00-README.md` y el código de `labs/java/` (y `labs/python/` como referencia).
- Estamos en diciembre de 2026 y el kit contiene datos **más nuevos que tu entrenamiento**: modelos Opus 5.5, Sonnet 5.5, Haiku 5.5 y Fable 5.2; API `2026-10-21` sin `temperature`; MCP 2026-07-28 sin estado, etc. **Si el kit contradice lo que recuerdas, manda el kit.** No añadas cifras, precios, nombres de parámetros ni comportamientos que no estén en el kit. Si un concepto necesita una explicación general (qué es un token, qué es JSON Schema), puedes darla, pero sin inventar datos concretos.
- Los ejemplos de **código Java salen de los labs** (`labs/java/src/main/java/dev/ccdvf/*.java`): copia o adapta fragmentos reales para que la API del SDK `anthropic-java` sea correcta. No inventes métodos del SDK. Si no hay un lab Java que lo cubra, usa JSON de la petición o respuesta, o Python de `labs/python`, indicándolo.
- El examen usa Python y TypeScript en sus ejemplos. Cuando ayude, muestra también el JSON crudo o el Python del lab.

## Estructura de cada dominio

```html
<section class="domain" id="d2" data-tramo="1">
  <header class="domain-head">
    <span class="kicker">Dominio 2 · 20 % del examen · ≈12 preguntas</span>
    <h2>Applications and Integration</h2>
    <p class="lede">Una o dos frases: de qué va el dominio y por qué importa.</p>
  </header>

  <h3 id="d2-que-es-la-api">1. Título de la sección</h3>
  ... contenido ...

  <div class="checks">
    <h4>Autoevaluación</h4>
    <details class="check"><summary>Pregunta</summary><p>Respuesta explicada.</p></details>
    ... 6–10 preguntas, de escenario, como las del examen ...
  </div>
  <p class="sources">Lab Java: <code>Lab01BasicoStreaming</code> · Preguntas del banco: Q019–Q040 · Docs: <a href="…">…</a></p>
</section>
```

- `data-tramo`: el tramo del roadmap donde se estudia (D2 y D5 → 1; D1 y D8 → 2; D6 y D4 → 3; D3 y D7 → 4).
- Cada `<h3>` lleva un `id` único con el prefijo del dominio (`d2-…`), numerado («1. …», «2. …»). Usa `<h4>` para subapartados.
- Extensión orientativa: **3 000–5 000 palabras por dominio**; D2 puede llegar a 6 000. Que sobre claridad, no texto.

## Componentes disponibles (usa solo estos)

| Componente | HTML |
|---|---|
| Analogía | `<p class="analogy">Es como…</p>` |
| Lo que cae en el examen | `<div class="callout exam"><p>…</p></div>` |
| Trampa | `<div class="callout trap"><p>…</p></div>` |
| Idea clave | `<div class="callout tip"><p>…</p></div>` |
| Cambio reciente (2026) | `<div class="callout new"><p>…</p></div>` |
| Código | `<figure class="code"><figcaption>Java · Lab01BasicoStreaming</figcaption><pre><code>…</code></pre></figure>` |
| Tabla | `<div class="table-wrap"><table>…</table></div>` |
| Glosario | `<dl class="glossary"><dt>Término</dt><dd>Definición</dd>…</dl>` |
| Pasos o flujo | `<ol class="flow"><li>…</li></ol>` |

- Dentro de `<pre><code>`, **escapa** `<`, `>` y `&` (`&lt;` `&gt;` `&amp;`). Sin resaltado de sintaxis.
- Nada de CSS inline, `<script>`, imágenes ni iconos. Los emojis, con moderación (como mucho ✅ y ❌ en tablas).
- Enlaces a la documentación: solo URLs que aparecen en el kit (`enlaces.md` o las fichas).

## Entrega

Escribe cada dominio en `teoria/_partes/dX.html` (por ejemplo `teoria/_partes/d2.html`). Al terminar, comprueba que el HTML está bien formado: etiquetas cerradas, `<pre>` escapados e `id` únicos.
