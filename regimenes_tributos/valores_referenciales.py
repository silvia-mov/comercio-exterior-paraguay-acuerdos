"""Compara el arancel cobrado con la lista de valores referenciales de la aduana (Resoluciones DNA 323/2016 y 1474/2019).

Uso (desde la raíz del repositorio), con los archivos mensuales en datos_dnit/<año> (python/descargar_dnit.py):
    python regimenes_tributos/valores_referenciales.py 2025

Lista: valores_referenciales_lista.csv, transcripta a mano de los PDF de normas/. Solo los productos con un único valor; no
entran los que tienen varios (adultos y niños, juego de sábanas y fundas...) ni los abrigos 62.01 y 62.02, que cambiaron de código.
Ítems: importaciones definitivas que pagaron más que la tasa normal del producto (la más repetida del año, 5% de margen).
Valor que surge del arancel = DERECHO / tasa normal, en dólares y por unidad, menos el flete, el seguro y los ajustes del ítem
(IMPONIBLE DOLAR - FOB DOLAR). Coincide = diferencia de hasta 2% con la lista.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parent
LISTA = pd.read_csv(CARPETA / "valores_referenciales_lista.csv", encoding="utf-8-sig", dtype={"NCM": str})
COLUMNAS = ["DESPACHO CIFRADO", "ITEM", "OPERACION", "DESTINACION", "POSICION", "CANTIDAD ESTADISTICA", "FOB DOLAR",
            "IMPONIBLE DOLAR", "IMPONIBLE GS", "DERECHO"]


def leer(ruta):
    try:
        d = pd.read_csv(ruta, dtype=str, usecols=lambda c: c.strip() in COLUMNAS, encoding="utf-8")
    except UnicodeDecodeError:
        d = pd.read_csv(ruta, dtype=str, usecols=lambda c: c.strip() in COLUMNAS, encoding="latin-1")
    d.columns = [c.strip() for c in d.columns]
    reg = pd.read_csv(RAIZ / "config" / "regimenes.csv", dtype=str)
    d["NCM"] = d["POSICION"].str[:10]
    d = d[d["OPERACION"].str.upper().str.startswith("IMPORT") & d["DESTINACION"].isin(reg.loc[reg["incluir"] == "SI", "codigo"])
          & d["NCM"].isin(LISTA["NCM"])]
    for c in COLUMNAS[5:]:
        d[c] = pd.to_numeric(d[c].fillna("0").str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return d


def comparar(d):
    d = d.drop_duplicates(["DESPACHO CIFRADO", "ITEM"])
    d = d[(d["IMPONIBLE GS"] > 0) & (d["DERECHO"] > 0) & (d["CANTIDAD ESTADISTICA"] > 0)].copy()
    d["t"] = d["DERECHO"] / d["IMPONIBLE GS"] * 100
    r = (d["t"] * 2).round() / 2
    normal = r[(d["t"] <= 35.5) & ((d["t"] - r).abs() < 0.02)].groupby(d["NCM"]).agg(lambda z: z.mode().max())
    d["tasa"] = d["NCM"].map(normal)
    x = d[d["t"] > d["tasa"] * 1.05].merge(LISTA, on="NCM")
    cant = x["CANTIDAD ESTADISTICA"]
    x["valor"] = x["t"] / x["tasa"] * x["IMPONIBLE DOLAR"] / cant - (x["IMPONIBLE DOLAR"] - x["FOB DOLAR"]) / cant
    x["ok"] = (x["valor"] / x["VALOR_REFERENCIAL_USD"] - 1).abs() <= 0.02
    return x


def main():
    anio = int(sys.argv[1])
    rutas = sorted((RAIZ / "datos_dnit" / str(anio)).rglob("*Nivel_Item.csv"))
    if not rutas:
        raise SystemExit(f"Faltan los archivos de {anio} en datos_dnit/{anio}")
    with ProcessPoolExecutor(4) as ej:
        x = comparar(pd.concat(ej.map(leer, rutas), ignore_index=True))
    g = x.groupby(["NCM", "RESOLUCION_DNA", "VALOR_REFERENCIAL_USD"]).agg(
        TASA_NORMAL_PCT=("tasa", "first"), ITEMS_QUE_PAGARON_MAS=("ok", "size"), VALOR_MEDIANO_SEGUN_ARANCEL_USD=("valor", "median"),
        ITEMS_QUE_COINCIDEN=("ok", "sum")).reset_index().sort_values("ITEMS_QUE_PAGARON_MAS", ascending=False, kind="stable")
    g["VALOR_MEDIANO_SEGUN_ARANCEL_USD"] = g["VALOR_MEDIANO_SEGUN_ARANCEL_USD"].round(2)
    g["PCT_COINCIDE"] = (100 * g["ITEMS_QUE_COINCIDEN"] / g["ITEMS_QUE_PAGARON_MAS"]).round(1)
    g.insert(0, "AÑO", anio)
    g.to_csv(CARPETA / f"valores_referenciales_{anio}.csv", index=False, encoding="utf-8-sig")
    print(f"{len(rutas)} meses, {len(x)} ítems, {len(g)} productos, coincide {100 * x['ok'].mean():.1f}%")


if __name__ == "__main__":
    main()
