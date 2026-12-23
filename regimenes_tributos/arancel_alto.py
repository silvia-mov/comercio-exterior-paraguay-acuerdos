"""Importaciones cuyo arancel supera el tope del 35 % del valor declarado, por año, y prueba de los valores referenciales.

Uso (desde la raíz del repositorio), con los archivos mensuales en datos_dnit/<año> (python/descargar_dnit.py):
    python regimenes_tributos/arancel_alto.py 2003-2026

Prueba: si la aduana liquidó sobre un valor de referencia (V) y no sobre el declarado, V = DERECHO / tasa normal del producto,
y el IVA publicado tiene que dar 10 % de (V + DERECHO + ISC + SERVICIO), con hasta 2 % de diferencia. En Turismo de Compras el
IVA es más bajo (entre 1,3 % y 1,55 % de esa base). Tasa normal: la más repetida del producto (8 dígitos) en el año, hasta 35 %.
Solo importaciones definitivas con arancel, un ítem por fila. Noviembre de 2022 no entra: la DNIT publicó DERECHO en 0.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from completar_cobros import CARPETA, RAIZ, leer_mes  # noqa: E402

SALIDA = CARPETA / "arancel_alto_por_anio.csv"
TOPE = 35.5  # 35 % más el redondeo


def pct(x):
    return round(100 * x.mean(), 1) if len(x) else ""


def resumen(d, anio):
    d = d[(d["IMPONIBLE GS"] > 0) & (d["DERECHO"] > 0)].reset_index(drop=True)
    t = d["DERECHO"] / d["IMPONIBLE GS"] * 100
    s = pd.DataFrame({"p": d["POSICION"], "t": t, "r": (t * 2).round() / 2})[t <= TOPE]
    normal = s[(s["t"] - s["r"]).abs() < 0.02].groupby("p")["r"].agg(lambda z: z.mode().max())
    x = d[t > TOPE].assign(t=t[t > TOPE], tasa=lambda z: z["POSICION"].map(normal))
    base = x["DERECHO"] / (x["tasa"] / 100) + x["DERECHO"] + x["ISC"] + x["SERVICIO"]
    q = x["IVA"] / base * 100
    sirve = (x["IVA"] > 0) & x["tasa"].notna()
    coincide = q.between(9.8, 10.2) | q.between(1.3, 1.55)
    ropa = x["POSICION"].str[:2].isin(["61", "62", "63", "64"]) | x["POSICION"].str.startswith("9506.6")
    cien = x["t"] > 100
    return {"AÑO": anio, "ITEMS_CON_ARANCEL": len(d), "ITEMS_MAS_DE_35_PCT": len(x), "ITEMS_MAS_DE_100_PCT": int(cien.sum()),
            "ITEMS_MAS_DE_1000_PCT": int((x["t"] > 1000).sum()),
            "PCT_DEL_ARANCEL_DEL_AÑO": round(100 * x["DERECHO"].sum() / d["DERECHO"].sum(), 2),
            "PCT_ROPA_CALZADO_Y_PELOTAS": pct(ropa), "ITEMS_PROBADOS_CON_IVA": int(sirve.sum()),
            "PCT_IVA_COINCIDE_CON_VALOR_DE_REFERENCIA": pct(coincide[sirve]),
            "PCT_COINCIDE_EN_MAS_DE_100_PCT": pct(coincide[sirve & cien])}


def guardar(filas):
    n = pd.DataFrame(filas)
    if SALIDA.exists():
        v = pd.read_csv(SALIDA, encoding="utf-8-sig")
        n = pd.concat([v[~v["AÑO"].isin(n["AÑO"])], n])
    n.sort_values("AÑO").to_csv(SALIDA, index=False, encoding="utf-8-sig")


def main():
    a, _, b = sys.argv[1].partition("-")
    filas = []
    for anio in range(int(a), int(b or a) + 1):
        rutas = sorted((RAIZ / "datos_dnit" / str(anio)).rglob("*Nivel_Item.csv"))
        if not rutas:
            raise SystemExit(f"Faltan los archivos de {anio} en datos_dnit/{anio}")
        with ProcessPoolExecutor(3) as ej:
            filas.append(resumen(pd.concat(ej.map(leer_mes, rutas), ignore_index=True), anio))
    guardar(filas)


if __name__ == "__main__":
    main()
