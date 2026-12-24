"""IVA reducido (Turismo de Compras) y columna RENTA de la DNIT, mes por mes, desde 1997.

Uso (desde la raíz del repositorio), con los archivos mensuales en datos_dnit/<año> (python/descargar_dnit.py):
    python regimenes_tributos/iva_reducido_por_mes.py 1997-2026
    python python/csv_a_excel.py regimenes_tributos/iva_reducido_por_mes.csv

Cada año que se corre reemplaza sus filas. Solo importaciones definitivas, un ítem por fila. Base de las tasas:
IMPONIBLE GS + DERECHO + ISC + SERVICIO, sin IVA. IVA reducido = IVA de más de 0% y hasta 2,2% de la base.
La DNIT no indica qué compras son de Turismo de Compras: la tasa es un cálculo; las normas de cada período están en LEEME.md.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from completar_cobros import CARPETA, RAIZ, leer_mes  # noqa: E402
from otros_por_periodo import MESES, tasa_comun  # noqa: E402

SALIDA = CARPETA / "iva_reducido_por_mes.csv"


def resumen(d, anio, mes):
    d = d.drop_duplicates(["DESPACHO CIFRADO", "ITEM"])
    d = d[d["IMPONIBLE GS"] > 0]
    base = d["IMPONIBLE GS"] + d["DERECHO"] + d["ISC"] + d["SERVICIO"]
    tasa = d["IVA"] / base
    t, r = (tasa > 0) & (tasa <= 0.022), d["RENTA"] > 0
    ti, pi = tasa_comun(d.loc[t, "IVA"], base[t])
    tr, pr = tasa_comun(d.loc[r, "RENTA"], base[r])
    return {"AÑO": anio, "MES": mes, "ITEMS": len(d), "ITEMS_IVA_REDUCIDO": int(t.sum()), "IVA_TASA_MAS_COMUN_PCT": ti,
            "PCT_ITEMS_CON_ESA_TASA_IVA": pi, "ITEMS_CON_RENTA": int(r.sum()), "RENTA_TASA_MAS_COMUN_PCT": tr,
            "PCT_ITEMS_CON_ESA_TASA_RENTA": pr, "ITEMS_CON_RENTA_E_IVA_REDUCIDO": int((r & t).sum())}


def guardar(filas):
    n = pd.DataFrame(filas)
    if SALIDA.exists():
        v = pd.read_csv(SALIDA, encoding="utf-8-sig")
        n = pd.concat([v[~v["AÑO"].isin(n["AÑO"])], n])
    n.sort_values(["AÑO", "MES"]).to_csv(SALIDA, index=False, encoding="utf-8-sig")


def de_archivo(ruta):
    return resumen(leer_mes(ruta), int(ruta.stem.split("_")[0]), MESES.index(ruta.stem.upper().split("_")[1]) + 1)


def main():
    a, _, b = sys.argv[1].partition("-")
    rutas = []
    for anio in range(int(a), int(b or a) + 1):
        del_anio = sorted((RAIZ / "datos_dnit" / str(anio)).rglob("*Nivel_Item.csv"))
        if not del_anio:
            raise SystemExit(f"Faltan los archivos de {anio} en datos_dnit/{anio}")
        rutas += del_anio
    with ProcessPoolExecutor(3) as ej:
        guardar(list(ej.map(de_archivo, rutas)))


if __name__ == "__main__":
    main()
