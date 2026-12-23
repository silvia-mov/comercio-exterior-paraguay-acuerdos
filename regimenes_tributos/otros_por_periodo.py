"""Qué hay en las columnas OTROS y RENTA de las importaciones de la DNIT, por período, desde 1997.

Uso (desde la raíz del repositorio), con los archivos mensuales en datos_dnit/<año> (python/descargar_dnit.py):
    python regimenes_tributos/otros_por_periodo.py 1997-2026

Cada año que se corre reemplaza sus filas en regimenes_tributos/otros_por_periodo.csv. Los años con un cambio a mitad de
año van partidos (CORTES). Solo importaciones definitivas, un ítem por fila.
Base de las tasas: IMPONIBLE GS + DERECHO + ISC + SERVICIO, sin IVA. Coincide con 0,4 % = diferencia de hasta 1 %
(mínimo 50 guaraníes). Excedente: OTROS del despacho menos 0,4 % de su base, solo en despachos que llegan al 0,4 %.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from completar_cobros import CARPETA, RAIZ, leer_mes  # noqa: E402

SALIDA = CARPETA / "otros_por_periodo.csv"
MESES = ["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE",
         "DICIEMBRE"]
CORTES = {2018: [("enero a septiembre", range(1, 10)), ("octubre a diciembre", range(10, 13))],
          2022: [("sin noviembre", [m for m in range(1, 13) if m != 11]), ("noviembre", [11])],
          2023: [("enero a octubre", range(1, 11)), ("noviembre y diciembre", [11, 12])],
          2024: [("enero a agosto", range(1, 9)), ("septiembre a diciembre", range(9, 13))]}


def tasa_comun(x, base):
    t = (x / base * 100).round(2).value_counts(normalize=True)
    return (t.index[0], round(100 * t.iloc[0], 1)) if len(t) else ("", "")


def resumen(d, anio, periodo):
    d = d[d["IMPONIBLE GS"] > 0]
    base = d["IMPONIBLE GS"] + d["DERECHO"] + d["ISC"] + d["SERVICIO"]
    f = 0.004 * base
    o, r = d["OTROS"] > 0, d["RENTA"] > 0
    ok = (d["OTROS"] - f).abs() <= (0.01 * f).clip(lower=50)
    g = pd.DataFrame({"d": d["DESPACHO CIFRADO"], "o": d["OTROS"], "f": f})[o].groupby("d").sum()
    llega = g["o"] >= 0.99 * g["f"]
    to, po = tasa_comun(d.loc[o, "OTROS"], base[o])
    tr, pr = tasa_comun(d.loc[r, "RENTA"], base[r])
    return {"AÑO": anio, "PERIODO": periodo, "ITEMS": len(d), "PCT_ITEMS_CON_OTROS": round(100 * o.mean(), 1),
            "OTROS_MILLONES_GS": round(d["OTROS"].sum() / 1e6, 1), "OTROS_TASA_MAS_COMUN_PCT": to, "OTROS_PCT_ITEMS_CON_ESA_TASA": po,
            "OTROS_PCT_ITEMS_COINCIDE_0_4": round(100 * ok[o].mean(), 1),
            "OTROS_PCT_DESPACHOS_LLEGA_A_0_4": round(100 * llega.mean(), 1),
            "EXCEDENTE_MEDIANO_POR_DESPACHO_GS": int(round((g["o"] - g["f"])[llega].median())) if llega.mean() > 0.5 else "",
            "PCT_ITEMS_CON_RENTA": round(100 * r.mean(), 1), "RENTA_MILLONES_GS": round(d["RENTA"].sum() / 1e6, 1),
            "RENTA_TASA_MAS_COMUN_PCT": tr, "RENTA_PCT_ITEMS_CON_ESA_TASA": pr}


def del_anio(anio, meses):
    """meses: {número de mes: tabla de ítems}"""
    partes = CORTES.get(anio) or [("12 meses" if len(meses) == 12 else f"{len(meses)} meses", list(meses))]
    return [resumen(pd.concat([meses[m] for m in ms if m in meses]).drop_duplicates(["DESPACHO CIFRADO", "ITEM"]), anio, p)
            for p, ms in partes]


def guardar(filas):
    n = pd.DataFrame(filas)
    if SALIDA.exists():
        v = pd.read_csv(SALIDA, encoding="utf-8-sig")
        n = pd.concat([v[~v["AÑO"].isin(n["AÑO"])], n])
    c = "EXCEDENTE_MEDIANO_POR_DESPACHO_GS"
    n[c] = pd.to_numeric(n[c]).astype("Int64")
    n.sort_values("AÑO", kind="stable").to_csv(SALIDA, index=False, encoding="utf-8-sig")


def main():
    a, _, b = sys.argv[1].partition("-")
    filas = []
    for anio in range(int(a), int(b or a) + 1):
        rutas = sorted((RAIZ / "datos_dnit" / str(anio)).rglob("*Nivel_Item.csv"))
        if not rutas:
            raise SystemExit(f"Faltan los archivos de {anio} en datos_dnit/{anio}")
        with ProcessPoolExecutor(3) as ej:
            tablas = list(ej.map(leer_mes, rutas))
        filas += del_anio(anio, {MESES.index(r.stem.upper().split("_")[1]) + 1: t for r, t in zip(rutas, tablas)})
    guardar(filas)


if __name__ == "__main__":
    main()
