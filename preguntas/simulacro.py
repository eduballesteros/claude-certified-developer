"""Genera un simulacro de 60 preguntas con el reparto de dominios del examen (guía v1.1).

Uso:  python preguntas/simulacro.py [semilla]
Crea preguntas/simulacro-<semilla>.md (enunciados) y preguntas/simulacro-<semilla>-respuestas.md.
Cronométrate: el examen real son 70 preguntas en 120 min (~1 min 40 s por pregunta).
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar import AQUI, LETRAS, ORDEN, cargar, parsear_opcion  # noqa: E402

# 60 puntuables repartidas según los pesos oficiales (17/20/8/10/12/15/8/10)
CUPO = {"d1": 10, "d2": 12, "d3": 5, "d4": 6, "d5": 7, "d6": 9, "d7": 5, "d8": 6}


def main() -> None:
    semilla = sys.argv[1] if len(sys.argv) > 1 else str(random.randint(1, 9999))
    rng = random.Random(semilla)
    elegidas = []
    for d in ORDEN:
        mod = cargar(d)
        for esc, opciones, enlace in rng.sample(mod.PREGUNTAS, CUPO[d]):
            ops = [parsear_opcion(o) for o in opciones]
            rng.shuffle(ops)
            elegidas.append((d, esc, ops, enlace))
    rng.shuffle(elegidas)

    enun = [f"# Simulacro CCDV-F · semilla {semilla}", "",
            "60 preguntas con el reparto oficial de dominios. Tiempo orientativo: 100 minutos.", ""]
    resp = [f"# Respuestas · simulacro {semilla}", "", "| # | Dominio | Correcta(s) | Enlace |", "|---|---|---|---|"]
    for i, (d, esc, ops, enlace) in enumerate(elegidas, 1):
        n_ok = sum(o[0] for o in ops)
        enun += [f"### {i}. (Elige {n_ok}.)", "", esc.replace("(Elige 2)", "").strip(), ""]
        enun += [f"- **{l})** {t}" for l, (_, t, _) in zip(LETRAS, ops)] + [""]
        ok = ", ".join(l for l, o in zip(LETRAS, ops) if o[0])
        resp.append(f"| {i} | {d.upper()} | {ok} | {enlace} |")
    resp += ["", "Puntuación orientativa: aciertos / 60. La nota real es escalada (corte 720 sobre 1000) y no equivale a un % fijo."]
    (AQUI / f"simulacro-{semilla}.md").write_text("\n".join(enun) + "\n", encoding="utf-8")
    (AQUI / f"simulacro-{semilla}-respuestas.md").write_text("\n".join(resp) + "\n", encoding="utf-8")
    print(f"Simulacro generado: preguntas/simulacro-{semilla}.md")


if __name__ == "__main__":
    main()
