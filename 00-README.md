# Kit de estudio · Claude Certified Developer – Foundations (CCDV-F v1.1)

Preparado el **2026-12-11** a partir de la **guía oficial v1.1** (vigente desde el 7-dic-2026), copiada en
`fuentes/exam-guide-v1.1-2026-12-07.pdf` (y su texto extraído en `.txt`). Donde este kit y la guía no coinciden, **manda la guía**.

## El examen en una tabla (según la guía)

| Dato | Valor |
|---|---|
| Código | CCDVF |
| Preguntas | 70 (60 puntuables + 10 sin puntuar, no identificadas) |
| Formato | Escenarios de opción múltiple; cada pregunta dice cuántas opciones elegir |
| Duración | 120 min |
| Modalidad | Online supervisado (Pearson OnVUE) o centro de examen |
| Aprobado | 720 en escala 100–1000 (puntuación escalada) |
| Precio | 125 USD |
| Validez | 12 meses; renovación con evaluación gratuita no supervisada en la Partner Academy |
| Repetición | 14 / 30 / 90 días de espera; máx. 4 intentos en 12 meses |
| Informe | % de aciertos por dominio |
| Candidato | Dev en Python y/o TypeScript: Messages API, Claude Agent SDK, Managed Agents, Claude Code (CLI, escritorio, IDE, web, móvil), MCP, CI/CD |

## Cómo usar el kit

```
ccdv-f-prep/
├── 00-README.md            ← estás aquí
├── 01-plan-estudio.md      plan del 12 al 30-dic (~45 h, día a día), horas proporcionales al peso + extra para Eval y Claude Code
├── enlaces.md              todos los enlaces por dominio, verificados ([OK] 2026-12-11)
├── fuentes/                guía oficial (PDF + texto) y su versión en español (guia-examen-es.md)
├── dominios/d1…d8          un fichero por dominio: qué evalúa · conceptos · decisiones · trampas · enlaces · autoevaluación
├── chuletas/               modelos y precios · Messages API · tool use y MCP · caching y batch · Claude Code
├── preguntas/
│   ├── banco-preguntas.md  136 preguntas de escenario (15 de "elige 2")
│   ├── soluciones.md       correcta + por qué fallan las demás + enlace, para cada pregunta
│   ├── fuente/d1…d8.py     datos de las preguntas (edítalos aquí, no en los .md)
│   ├── generar.py          regenera banco y soluciones (y valida que todas tengan solución)
│   └── simulacro.py        simulacro de 60 preguntas con el reparto oficial (ya hay uno: simulacro-1.md)
├── flashcards/flashcards.csv   153 tarjetas para Anki (anverso;reverso;etiqueta de dominio)
└── labs/
    ├── python/             9 labs (API básica, streaming, tool use, salida estructurada, caching, batch, MCP, eval, hook, Agent SDK)
    └── java/               proyecto Maven con los 9 labs equivalentes (anthropic-java + SDK MCP de Java; el 09 usa claude -p)
```

1. Sigue `01-plan-estudio.md` día a día (del 12 al 28-dic; el 29 es de repaso) y marca el avance en el roadmap (`roadmap.html`).
2. Por dominio: lee `dominios/dX…`, la chuleta asociada y los enlaces marcados con 📖 en `enlaces.md`; haz el lab; responde las preguntas del dominio y corrige con `soluciones.md`.
3. Flashcards a diario: en Anki, *Archivo → Importar* `flashcards/flashcards.csv` (separador y columna de etiquetas se detectan por las cabeceras `#`). Etiquetas por dominio para estudiar uno concreto.
4. Tramo 4 (27 y 28-dic): simulacros cronometrados (`python preguntas/simulacro.py <semilla>`).
5. Labs: la API key va **solo** en la variable `ANTHROPIC_API_KEY` (o `ant auth login`); nunca en el código. Usa un workspace de desarrollo con límite de gasto.

## Discrepancias entre el encargo y la guía oficial

| # | Encargo / material previo | Guía oficial v1.1 | Qué he hecho |
|---|---|---|---|
| 1 | Dominios numerados por peso (1 = Applications 20 %, 2 = Agents 17 %…) | Numeración alfabética: 1 Agents · 2 Applications · 3 Claude Code · 4 Eval · 5 Model Selection · 6 Prompt/Context · 7 Security · 8 Tools/MCP | Ficheros con la numeración **de la guía** (`d1-agents-workflows` … `d8-tools-mcp`). Los **pesos** del encargo sí coinciden con la guía. |
| 2 | Código "CCDV-F" | La guía usa "CCDVF" | Mismo examen; uso ambas grafías. |
| 3 | "Eval/Testing y Claude Code han subido de peso en la v1.1" | Confirmado: en la versión anterior de la guía (PDF anterior, 53 preguntas todas puntuables) pesaban 2,6 % y 3,1 %; ahora 10 % y 8 %. Applications baja de 33,1 % a 20 % | Más horas a D4 y D3 en el plan y más preguntas de las que tocarían por peso (17 y 16). |
| 4 | — | Curiosidad: el PDF anterior ya se titulaba "Version 1.1 · Effective November 2026", mientras que el control de documento de la nueva guía dice 1.0 = julio 2026 y 1.1 = diciembre 2026 | Me baso solo en el PDF del 7-dic-2026. Si en la Partner Academy ves otra versión, compárala. |
| 5 | Fuentes: docs.claude.com, docs de Claude Code | La documentación se ha movido a `platform.claude.com/docs` y `code.claude.com/docs` (las antiguas redirigen) | Todos los enlaces apuntan a la URL definitiva. |
| 6 | El encargo no menciona Claude Agent SDK ni Managed Agents | La guía los incluye en el perfil del candidato y en D1 (harness propio vs runtime gestionado; hooks del Agent SDK) | Cubiertos en D1, preguntas y lab 09 (Agent SDK). Managed Agents solo en teoría. |
| 7 | Labs en Java además de Python | El candidato objetivo es Python y/o TypeScript | Labs Java como extra para ti; los de Python son los de referencia. TypeScript no está cubierto. |
| 8 | "Anthropic Cookbook" | El repo se llama ahora `anthropics/claude-cookbooks` | Enlace actualizado. |
| 9 | Curso "Building with the Claude API" | Existe con la URL `anthropic.skilljar.com/claude-with-the-anthropic-api` | Enlazado (sin scraping). |

**Cambios técnicos recientes que pueden contradecir material de estudio antiguo** (no son de la guía, pero conviene saberlos):
- API `2026-10-21`: `temperature`, `top_p` y `top_k` devuelven 400; el prefill del assistant ya no funciona en modelos 4.6+.
- Opus 5.5 / Sonnet 5.5 / Fable 5.2: `tool_choice` `any`/`tool` → 400; thinking adaptativo (Opus 5.5 y Fable 5.2 no permiten desactivarlo); effort por defecto `medium` en Opus 5.5 y Haiku 5.5.
- MCP 2026-07-28: protocolo sin estado (sin handshake `initialize`), *sampling/roots/logging* deprecados; el SDK Python `mcp` 2.x renombra `FastMCP` a `MCPServer`.

## Verificación realizada (2026-12-11)

| Comprobación | Resultado |
|---|---|
| Enlaces | 112 URLs del kit comprobadas automáticamente (HTTP 200 siguiendo redirecciones); 2 URLs que redirigían se cambiaron por la definitiva. Las únicas que no dan 200 son endpoints o dominios de ejemplo dentro de código y tests (`api.anthropic.com/v1/messages`, `api.githubcopilot.com/mcp/`, un servidor MCP ficticio, `example.invalid`), que no son enlaces de lectura. Un subconjunto (📖 en `enlaces.md`) se leyó entero para redactar el contenido; el resto se comprobó solo por estado HTTP. |
| Preguntas | 136 preguntas (≥15 por dominio; 22 en D2), todas con solución, justificación por opción y enlace. `generar.py` falla si alguna pregunta no tiene opción correcta o enlace. |
| Flashcards | 153 filas, 3 columnas, sin campos vacíos; parseado correcto con `csv` y separador `;`. |
| Labs Python | `python -m py_compile` OK en los 10 ficheros; además se importaron con `anthropic` 2.20.0, `mcp` 2.3.0 y `claude-agent-sdk` 0.2.192; el servidor MCP registra 1 tool, 1 resource, 1 template y 1 prompt; `test_hook.py` pasa sus 9 casos. **No** se ejecutaron llamadas reales a la API (no había clave y cuestan dinero). |
| Labs Java | `mvn -q compile` y `mvn -q package` OK (Java 21, `anthropic-java` 3.21.0, `mcp` 2.2.1). Lab06 probado por stdio (lista tool, resource, plantilla y prompt; error con `isError`). Lab08: 9/9 casos OK. Esquemas de salida estructurada del Lab07 validados en local. Lab09: hooks probados a mano; sin ejecutar `claude -p`. Sin llamadas reales a la API. |

## Qué queda cubierto

- Los 8 dominios con todas las subáreas de la guía (§5), con decisiones tipo "si pasa X → Y porque Z" y trampas.
- Las 3 preguntas de muestra de la guía están reflejadas (streaming terminal, caché en capas, descripción de tool) con variantes en el banco.
- Datos volátiles (modelos, precios, límites, versiones de SDK) con la URL de la que salen y fecha.
- Prácticas: llamada básica, streaming, tool use con bucle completo, salida estructurada, caching con medición, batch, servidor MCP, eval con juez, hook de Claude Code y hooks del Agent SDK.

## Qué ha quedado flojo (y cómo compensarlo)

- **Las preguntas son mías, no oficiales.** Imitan el estilo de las muestras, pero el examen real puede ser más sutil. Prioriza entender *por qué* falla cada distractor.
- **Managed Agents**: solo teoría (qué es, cuándo elegirlo, precio, limitaciones). Si tienes acceso, haz el quickstart de la doc.
- **Superficies de Claude Code** (escritorio, web, móvil, IDE): cubiertas por encima. Pruébalas si puedes, sobre todo las diferencias de settings en sesiones en la nube.
- **Visión, PDFs, Files API, citations, thinking**: en teoría y preguntas, sin lab dedicado.
- **TypeScript**: no hay labs; si el examen trae fragmentos de código, serán Python o TS.
- **Labs sin ejecutar contra la API**: compilan e importan con los SDK actuales, pero no los he lanzado con una clave real. Si algo falla al ejecutar, el mensaje de error del SDK suele indicar el campo; los READMEs enlazan la doc.
- **Cifras que cambian rápido** (precios, límites de tier, versiones): revisa `chuletas/modelos-y-precios.md` contra la doc la semana del examen.

## Qué tienes que mirar tú en la Partner Academy

La Partner Academy (https://anthropic-partners.skilljar.com/) requiere cuenta de partner, así que no he podido revisarla:

1. **Elegibilidad y registro**: si tu cuenta (dominio de correo de partner) da acceso al examen y cómo se agenda con Pearson.
2. **Versión de la guía publicada allí**: confirma que es la del 7-dic-2026 (v1.1) y si hay notas o erratas posteriores.
3. **Examen de práctica o preguntas de ejemplo oficiales**, si existen: son la mejor calibración del nivel real.
4. **Rutas de aprendizaje y cursos propios de partners** recomendados para la certificación.
5. **Precio en tu región, vouchers o descuentos** de partner.
6. **Políticas** (página de políticas y FAQ de certificaciones): identificación, requisitos de OnVUE (test del sistema), reprogramación y cancelación, adaptaciones.
7. **Renovación**: cómo y cuándo se abre la evaluación gratuita al cabo de 12 meses.
8. Soporte: certifications-support@anthropic.com (según la guía).
