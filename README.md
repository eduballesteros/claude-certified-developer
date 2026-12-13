<h1 align="center">Claude Certified Developer</h1>

<p align="center">
  <strong>De la primera llamada a la API a agentes en producción, un dominio a la vez.</strong><br />
  CCDVF · Guía v1.1 · 8 dominios · ~45 horas · Material en español
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=0b0f19" alt="Python" />
  <img src="https://img.shields.io/badge/Java_21-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white&labelColor=0b0f19" alt="Java 21" />
  <img src="https://img.shields.io/badge/Claude-Developer_Foundations-D97757?style=for-the-badge&logo=anthropic&logoColor=white&labelColor=0b0f19" alt="Claude Certified Developer – Foundations" />
  <img src="https://img.shields.io/badge/Plan-45_horas-22d3ee?style=for-the-badge&labelColor=0b0f19" alt="Plan de 45 horas" />
  <img src="https://img.shields.io/badge/Idioma-Español-818cf8?style=for-the-badge&labelColor=0b0f19" alt="Material en español" />
</p>

![Ruta de aprendizaje Claude: estudiar, construir, comprobar](docs/assets/cover.svg)

Mi kit de preparación para **Claude Certified Developer – Foundations**, organizado para saber qué hacer en cada sesión: **qué leer, qué lab construir y cómo comprobar lo aprendido**. Cada dominio de la guía oficial tiene su ficha de conceptos y trampas, una chuleta, un lab en Python y en Java, y preguntas de escenario con la explicación de cada opción.

El punto de partida es **desarrollo en Python o Java** y un plan intensivo de **~45 horas en 17 días**, con las horas repartidas según el peso oficial de cada dominio y refuerzo extra en **Eval** y **Claude Code**, los dos que más suben en la v1.1.

<p align="center">
  <a href="#-empieza-aquí">Empieza aquí</a> ·
  <a href="#-ruta-de-estudio">Roadmap</a> ·
  <a href="#-labs">Labs</a> ·
  <a href="#-practica-con-preguntas">Preguntas</a> ·
  <a href="#-el-examen">Examen</a> ·
  <a href="#-estructura">Estructura</a>
</p>

> [!NOTE]
> Preparación orientada a la **guía oficial v1.1** (vigente desde el **07/12/2026**), con enlaces comprobados el **11/12/2026**. Donde este kit y la guía no coinciden, **manda la guía**. Revisa la [guía en español](fuentes/guia-examen-es.md) y las [notas de vigencia](00-README.md). El material es original y no está afiliado a Anthropic.

---

## 🚀 Empieza aquí

**Tu siguiente paso es abrir el [plan de estudio](01-plan-estudio.md) y realizar la sesión del día.** Si partes de cero con la API, lee antes la [teoría](teoria/teoria.html) del dominio: cada tarea del roadmap enlaza sus secciones. Cada tramo indica qué leer, qué lab hacer y qué rango de preguntas resolver. Marca el avance en el [roadmap interactivo](roadmap.html): recalcula el ritmo si te retrasas.

| Paso | Qué hacer | Material |
|---|---|---|
| **1. Preparar** | Leer la guía, crear un workspace de desarrollo con límite de gasto e importar las flashcards | [Guía en español](fuentes/guia-examen-es.md) · [Notas del kit](00-README.md) |
| **2. Comprender** | Leer la teoría del dominio desde cero y, para repasar, su ficha y su chuleta | [Teoría](teoria/teoria.html) · [Dominios](dominios/) · [Chuletas](chuletas/) |
| **3. Construir** | Hacer el lab asociado en Python o Java | [Labs Python](labs/python/README.md) · [Labs Java](labs/java/README.md) |
| **4. Comprobar** | Resolver las preguntas del dominio y corregir con las soluciones | [Banco](preguntas/banco-preguntas.md) · [Soluciones](preguntas/soluciones.md) |
| **5. Repasar** | 10 minutos de flashcards al día y simulacros cronometrados al final | [Flashcards](flashcards/flashcards.csv) · [Simulacro](preguntas/simulacro-1.md) |

Para los labs necesitas **Python 3** (o **JDK 21 y Maven**) y una API key en la variable `ANTHROPIC_API_KEY`. Para estudiar y resolver preguntas no hace falta clave.

```powershell
git clone https://github.com/eduballesteros/claude-certified-developer.git
cd claude-certified-developer

# Labs Python
cd labs/python
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Labs Java: compila sin llamar a la API
cd ../java
mvn -q package
```

> [!TIP]
> **La API key va solo en la variable de entorno** `ANTHROPIC_API_KEY` (o `ant auth login`), nunca en el código. Usa un workspace de desarrollo con un límite de gasto bajo.

## 🛤️ Ruta de estudio

| Tramo | Fechas | Qué trabajarás | Horas |
|---|---|---|---:|
| **1 · Fundamentos de la API** | 12–15 dic | Messages API, streaming, stop reasons, batch, modelos y precios | 10 h |
| **2 · Agentes, tools y coste** | 16–19 dic | Workflows y agentes, tool use, MCP, caching y optimización | 12 h |
| **3 · Prompting, contexto y evaluación** | 20–23 dic | Ingeniería de prompts y contexto, salida estructurada, evals | 11 h |
| **4 · Claude Code, seguridad y simulacros** | 24–28 dic | Claude Code, hooks, Agent SDK, seguridad y dos simulacros | 12 h |
| **Víspera** | 29 dic | Flashcards, preguntas de muestra y requisitos de OnVUE | — |

→ [Plan día a día con tareas, horas y rangos de preguntas](01-plan-estudio.md)

### Horas según el peso de cada dominio

| Dominio | Peso | Horas | Ficha |
|---|---:|---:|---|
| D2 · Applications and Integration | 20 % | 7 | [d2](dominios/d2-applications-integration.md) |
| D1 · Agents and Workflows | 17 % | 6 | [d1](dominios/d1-agents-workflows.md) |
| D6 · Prompt and Context Engineering | 15 % | 5,5 | [d6](dominios/d6-prompt-context-engineering.md) |
| D5 · Model Selection and Optimization | 12 % | 4,5 | [d5](dominios/d5-model-selection-optimization.md) |
| D4 · Eval, Testing, and Debugging | 10 % | 5,5 | [d4](dominios/d4-eval-testing-debugging.md) |
| D8 · Tools and MCP | 10 % | 3,5 | [d8](dominios/d8-tools-mcp.md) |
| D3 · Claude Code | 8 % | 5 | [d3](dominios/d3-claude-code.md) |
| D7 · Security and Safety | 8 % | 3 | [d7](dominios/d7-security-safety.md) |

En cada dominio: **1/3 leer** (ficha, chuleta y 2–3 enlaces), **1/3 practicar** (lab) y **1/3 preguntas** (banco, flashcards y autoevaluación). Las 5 horas restantes son simulacros y repaso.

## 🧪 Labs

**Nueve prácticas que recorren la API de principio a fin**, en Python como referencia y en Java como equivalente: desde una llamada con streaming hasta hooks que bloquean acciones peligrosas en Claude Code.

```mermaid
flowchart LR
    U["Aplicación"] --> M["Messages API<br/>streaming · caching"]
    M --> T["Tool use<br/>bucle completo"]
    T --> S["Servidor MCP<br/>tools · resources · prompts"]
    M --> E["Eval<br/>juez con salida estructurada"]
    A["Agent SDK · Claude Code"] --> H["Hooks<br/>permisos deterministas"]
```

| # | Lab | Dominios |
|---|---|---|
| 01 | [Llamada básica y streaming](labs/python/01_basico_streaming/README.md) | D2 · D5 |
| 02 | [Tool use con bucle completo](labs/python/02_tool_use_bucle/README.md) | D2 · D8 |
| 03 | [Salida estructurada](labs/python/03_salida_estructurada/README.md) | D2 · D6 |
| 04 | [Prompt caching con medición](labs/python/04_prompt_caching/README.md) | D5 |
| 05 | [Batch y emparejado por `custom_id`](labs/python/05_batch/README.md) | D2 · D5 |
| 06 | [Servidor MCP](labs/python/06_mcp_server/README.md) | D8 |
| 07 | [Eval con juez](labs/python/07_eval_simple/README.md) | D4 |
| 08 | [Hook de Claude Code](labs/python/08_hook_claude_code/README.md) | D3 · D7 |
| 09 | [Hooks del Agent SDK](labs/python/09_agent_sdk_hook/README.md) | D1 · D7 |

**Stack:** Python · `anthropic` · `mcp` · `claude-agent-sdk` · Java 21 · Maven · `anthropic-java` · SDK MCP de Java · Claude Code.

Los labs compilan e importan con los SDK actuales y las pruebas locales pasan (hooks 9/9, servidor MCP por stdio). **No se han ejecutado contra la API real**; consulta la [verificación realizada](00-README.md#verificación-realizada-2026-12-11).

→ [Labs Python](labs/python/README.md) · [Labs Java](labs/java/README.md)

## 🧠 Practica con preguntas

El banco contiene **136 preguntas originales de escenario** (15 de tipo «elige 2»), cada una con la respuesta correcta, por qué fallan las demás y el enlace a la documentación. Puedes generar simulacros con el reparto oficial de dominios:

```powershell
# Simulacro de 60 preguntas; la semilla lo hace reproducible
python preguntas/simulacro.py 7

# Regenerar banco y soluciones tras editar preguntas/fuente/d1…d8.py
python preguntas/generar.py
```

| Material | Para qué sirve |
|---|---|
| [Banco de preguntas](preguntas/banco-preguntas.md) | Practicar por dominio con escenarios tipo examen |
| [Soluciones](preguntas/soluciones.md) | Entender la respuesta y descartar cada distractor |
| [Simulacro 1](preguntas/simulacro-1.md) · [respuestas](preguntas/simulacro-1-respuestas.md) | Practicar ritmo: ~1 min 40 s por pregunta |
| [Flashcards](flashcards/flashcards.csv) | 153 tarjetas para Anki, etiquetadas por dominio |
| [Enlaces](enlaces.md) | 112 URLs comprobadas, con 📖 en las de lectura obligada |

Las preguntas imitan el estilo de las muestras oficiales, pero **no son oficiales**. No se incluyen preguntas filtradas ni copias de bancos comerciales.

<details>
<summary><strong>🔎 Cómo leer una pregunta de escenario</strong></summary>

1. Busca **la restricción que decide**: latencia, auditoría, «nunca», coste, volumen o quién mantiene.
2. Descarta las opciones que tratan el **síntoma** (reintentar, mayúsculas en el prompt, subir límites) cuando la pregunta apunta a la **causa**.
3. Si la clave es «siempre», «nunca» o «garantizar», la respuesta es **determinista** (hook, permiso, esquema), no de prompt.
4. En las «elige 2», cada opción correcta debe ser cierta **por sí sola**.

</details>

## 🎯 El examen

| Dato | Valor |
|---|---|
| Código | CCDVF |
| Preguntas | 70 (60 puntuables + 10 sin puntuar) |
| Formato | Escenarios de opción múltiple |
| Duración | 120 min |
| Modalidad | Online supervisado (Pearson OnVUE) o centro de examen |
| Aprobado | 720 en escala 100–1000 |
| Validez | 12 meses, con renovación gratuita no supervisada |

> [!WARNING]
> Material reciente que puede contradecir apuntes antiguos: con la API `2026-10-21`, `temperature`, `top_p` y `top_k` devuelven 400 y el prefill del assistant ya no funciona en modelos 4.6+; en MCP 2026-07-28 el protocolo pasa a ser sin estado. Revisa [modelos y precios](chuletas/modelos-y-precios.md) contra la documentación la semana del examen.

→ [Guía en español](fuentes/guia-examen-es.md) · [Guía oficial (PDF)](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) · [Partner Academy](https://anthropic-partners.skilljar.com/)

## 📂 Estructura

```text
claude-certified-developer/
├── 00-README.md       # Notas del kit: discrepancias, verificación y huecos
├── 01-plan-estudio.md # Plan día a día del 12 al 30 de diciembre
├── roadmap.html       # Roadmap interactivo con progreso y ritmo
├── enlaces.md         # Documentación por dominio, comprobada
├── teoria/           # Teoría desde cero de los 8 dominios (teoria.html) y sus fuentes
├── dominios/          # d1…d8: conceptos, decisiones, trampas y autoevaluación
├── chuletas/          # Modelos y precios, API, tool use y MCP, caching, Claude Code
├── fuentes/           # Guía del examen en español
├── preguntas/         # Banco, soluciones, simulacros y generadores
├── flashcards/        # Tarjetas para Anki y su generador
├── labs/
│   ├── python/        # 9 labs de referencia
│   └── java/          # Los mismos 9 labs en Maven
└── docs/assets/       # Portada del repositorio
```

<details>
<summary><strong>📚 Qué ha quedado flojo y cómo compensarlo</strong></summary>

- **Managed Agents**: solo teoría. Si tienes acceso, haz el quickstart de la documentación.
- **Superficies de Claude Code** (escritorio, web, móvil, IDE): cubiertas por encima; pruébalas si puedes.
- **Visión, PDFs, Files API, citations y thinking**: en teoría y preguntas, sin lab dedicado.
- **TypeScript**: sin labs; los fragmentos de código del examen serán de Python o TypeScript.

</details>

→ [Notas completas del kit](00-README.md) · [Plan de estudio](01-plan-estudio.md)

---

<p align="center">
  <strong>Eduardo Ballesteros</strong><br />
  <a href="https://www.eduballesteros.es">Portfolio</a> ·
  <a href="https://github.com/eduballesteros">GitHub</a>
</p>
