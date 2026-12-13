"""Genera banco-preguntas.md y soluciones.md a partir de preguntas/fuente/d*.py.

Uso:  python preguntas/generar.py
Comprueba que cada pregunta tiene al menos una opción correcta, enlace y justificación por opción,
y baraja las opciones de forma determinista (misma salida en cada ejecución) para repartir las letras correctas.
"""
from __future__ import annotations

import importlib.util
import random
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FUENTE = AQUI / "fuente"
LETRAS = "ABCDE"
ORDEN = ["d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8"]
PESOS = {"d1": 17, "d2": 20, "d3": 8, "d4": 10, "d5": 12, "d6": 15, "d7": 8, "d8": 10}


def cargar(nombre: str):
    ruta = FUENTE / f"{nombre}.py"
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def parsear_opcion(raw: str) -> tuple[bool, str, str]:
    signo, resto = raw[0], raw[1:]
    if signo not in "+-":
        raise ValueError(f"Opción sin +/-: {raw[:60]}")
    if "||" not in resto:
        raise ValueError(f"Opción sin justificación '||': {raw[:60]}")
    texto, por_que = (p.strip() for p in resto.split("||", 1))
    return signo == "+", texto, por_que


def main() -> int:
    preguntas = []
    errores = []
    n = 0
    for d in ORDEN:
        mod = cargar(d)
        for i, (escenario, opciones, enlace) in enumerate(mod.PREGUNTAS, 1):
            n += 1
            qid = f"Q{n:03d}"
            try:
                ops = [parsear_opcion(o) for o in opciones]
            except ValueError as e:
                errores.append(f"{qid}: {e}")
                continue
            correctas = sum(1 for o in ops if o[0])
            if correctas == 0:
                errores.append(f"{qid}: sin opción correcta")
            if not enlace.startswith("https://"):
                errores.append(f"{qid}: enlace inválido")
            rng = random.Random(f"ccdvf-{qid}")
            rng.shuffle(ops)
            preguntas.append(dict(id=qid, d=d, titulo=mod.TITULO, esc=escenario, ops=ops,
                                  n_ok=correctas, enlace=enlace))
    if errores:
        print("\n".join(errores))
        return 1

    # --- banco ---
    b = ["# Banco de preguntas · CCDV-F v1.1", "",
         f"{len(preguntas)} preguntas de escenario, agrupadas por dominio (numeración de la guía oficial).",
         "Cada pregunta indica cuántas opciones elegir, igual que en el examen real. Soluciones en `soluciones.md`.",
         "Generado con `python preguntas/generar.py` desde `preguntas/fuente/` (no edites este fichero a mano).", "",
         "| Dominio | Peso | Preguntas |", "|---|---|---|"]
    por_dom = Counter(p["d"] for p in preguntas)
    titulos = {p["d"]: p["titulo"] for p in preguntas}
    for d in ORDEN:
        b.append(f"| {d.upper()} · {titulos[d]} | {PESOS[d]} % | {por_dom[d]} |")
    b.append("")
    actual = None
    for p in preguntas:
        if p["d"] != actual:
            actual = p["d"]
            b += ["", f"## {actual.upper()} · {p['titulo']}", ""]
        eleccion = "Elige 1." if p["n_ok"] == 1 else f"Elige {p['n_ok']}."
        esc = p["esc"].replace("(Elige 2)", "").strip()
        b.append(f"### {p['id']} ({eleccion})")
        b.append("")
        b.append(esc)
        b.append("")
        for letra, (_, texto, _) in zip(LETRAS, p["ops"]):
            b.append(f"- **{letra})** {texto}")
        b.append("")
    (AQUI / "banco-preguntas.md").write_text("\n".join(b) + "\n", encoding="utf-8")

    # --- soluciones ---
    s = ["# Soluciones · banco CCDV-F v1.1", "",
         "Para cada pregunta: respuesta correcta, por qué lo es, por qué fallan las demás y el enlace a la documentación.",
         "Generado con `python preguntas/generar.py`.", ""]
    actual = None
    pos = Counter()
    for p in preguntas:
        if p["d"] != actual:
            actual = p["d"]
            s += ["", f"## {actual.upper()} · {p['titulo']}", ""]
        ok = [LETRAS[i] for i, o in enumerate(p["ops"]) if o[0]]
        pos.update(ok)
        s.append(f"### {p['id']} → **{', '.join(ok)}**")
        s.append("")
        for letra, (es_ok, texto, por_que) in zip(LETRAS, p["ops"]):
            marca = "✅" if es_ok else "❌"
            s.append(f"- {marca} **{letra})** {texto} — {por_que}")
        s.append(f"- 📖 {p['enlace']}")
        s.append("")
    (AQUI / "soluciones.md").write_text("\n".join(s) + "\n", encoding="utf-8")

    multi = sum(1 for p in preguntas if p["n_ok"] > 1)
    print(f"OK: {len(preguntas)} preguntas ({multi} de elección múltiple). Por dominio: {dict(por_dom)}")
    print(f"Reparto de letras correctas: {dict(sorted(pos.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
