"""Arancel de noviembre de 2022: la DNIT lo publicó en 0 y quedó sumado dentro de OTROS.

En el archivo 2022_NOVIEMBRE_Nivel_Item.csv de la DNIT la columna DERECHO está en 0 en todos los ítems de importación,
y OTROS trae unos 257.000 millones de guaraníes de más. Este programa estima el arancel de cada ítem a partir de OTROS.
NO modifica los datos de la DNIT: guarda la estimación aparte y la usan ahorro_arancelario.py, importaciones_ventaja.py y dnit_raw_por_anio.py.

Cálculo propio (no es un dato de la DNIT), por ítem:
    OTROS = arancel + 0,4% x (IMPONIBLE GS + arancel + ISC + SERVICIO) + un monto chico por despacho
    arancel = (OTROS - 0,4% x (IMPONIBLE GS + ISC + SERVICIO)) / 1,004, bajado a la tasa múltiplo de 0,5% más cercana;
    si da menos de 1,5% se toma como 0 (el arancel publicado casi nunca es menor a 2%)
El 0,4% es el anticipo del impuesto a la renta que se cobra en la aduana.

Prueba: con --probar se toma un mes donde el arancel SÍ está publicado, se lo suma a OTROS y se intenta recuperarlo.

Uso (desde la raíz del repositorio):
    python python/arancel_nov_2022.py <carpeta con 2022_NOVIEMBRE_Nivel_Item.csv>
    python python/arancel_nov_2022.py <carpeta> --probar OCTUBRE
Salida: config/arancel_nov_2022.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "config" / "arancel_nov_2022.csv"
CLAVES = ["DESTINACION", "PAIS ORIGEN", "POSICION", "ACUERDO"]
NUM = ["IMPONIBLE GS", "DERECHO", "ISC", "SERVICIO", "OTROS"]
COL = "ARANCEL_NOV_2022_ESTIMADO_GS"   # columna de los Excel de 2022 (dnit_raw_por_anio.py)
NOTA = ("Noviembre de 2022: la DNIT publicó DERECHO (arancel) en 0 en todas las importaciones de ese mes y el monto quedó sumado en "
        "OTROS. DERECHO y OTROS están aquí tal como los publicó la DNIT. " + COL + " es una estimación propia de este proyecto, no un "
        "dato de la DNIT: lo que OTROS tiene por encima del anticipo de 0,4%, llevado a la tasa más cercana. Arancel del año = DERECHO + "
        + COL + "; el mismo monto está también dentro de OTROS, no sumarlo dos veces. Probado con octubre de 2022: el total difiere 0,2%; "
        "en una fila suelta puede fallar. En las filas sin acuerdo con arancel estimado y DERECHO en 0, MOTIVO_ARANCEL dice 'Pagó arancel'.")


def leer(ruta):
    d = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d.columns = [c.strip() for c in d.columns]
    d = d[d["OPERACION"].str.upper().str.startswith("IMPORT")].copy()
    for c in NUM:
        d[c] = pd.to_numeric(d[c].str.replace(",", ".", regex=False)).fillna(0)
    return d


def estimar(d, otros):
    base = d["IMPONIBLE GS"]
    e = (otros - 0.004 * (base + d["ISC"] + d["SERVICIO"])) / 1.004
    tasa = np.floor((e / base.where(base > 0)).fillna(0) * 200 + 0.02).clip(lower=0) / 200
    tasa = tasa.where(tasa >= 0.015, 0)      # por debajo es el monto chico por despacho, no arancel
    return (tasa * base).round(0)


def sumar_a(d):
    """Agrega a DERECHO (Excel anual de 2022) el arancel estimado de noviembre, repartido entre las filas del mismo
    régimen, origen, producto y acuerdo según su base imponible."""
    e = pd.read_csv(SALIDA, dtype={c: str for c in CLAVES}, keep_default_na=False)
    e = e.set_index(CLAVES)["ARANCEL_ESTIMADO_GS"]
    k = pd.MultiIndex.from_frame(d[CLAVES].astype(str))
    falta = e.index.difference(k)
    assert not len(falta), f"{len(falta)} claves de noviembre no están en el Excel anual"
    base = d["IMPONIBLE GS"]
    peso = base / base.groupby([d[c].astype(str) for c in CLAVES]).transform("sum")
    extra = pd.Series(e.reindex(k).fillna(0).to_numpy(), index=d.index) * peso.fillna(0)
    assert abs(extra.sum() - e.sum()) < 1e6
    return d["DERECHO"] + extra


def main():
    carpeta = Path(sys.argv[1])
    if "--probar" in sys.argv:
        mes = sys.argv[sys.argv.index("--probar") + 1]
        d = leer(carpeta / f"2022_{mes}_Nivel_Item.csv")
        e = estimar(d, d["OTROS"] + d["DERECHO"])
        print(f"{mes}: arancel publicado {d['DERECHO'].sum() / 1e6:,.0f}; recuperado {e.sum() / 1e6:,.0f} millones de Gs. "
              f"({(e.sum() / d['DERECHO'].sum() - 1) * 100:+.2f}%)")
        return
    d = leer(carpeta / "2022_NOVIEMBRE_Nivel_Item.csv")
    assert (d["DERECHO"] == 0).all(), "La DNIT ya publicó el arancel de noviembre de 2022: esta corrección no hace falta"
    d["ARANCEL_ESTIMADO_GS"] = estimar(d, d["OTROS"])
    g = d[d["ARANCEL_ESTIMADO_GS"] > 0].groupby(CLAVES)["ARANCEL_ESTIMADO_GS"].sum().reset_index()
    g["ARANCEL_ESTIMADO_GS"] = g["ARANCEL_ESTIMADO_GS"].astype("int64")
    g.to_csv(SALIDA, index=False, encoding="utf-8")
    print(f"{len(g)} filas; arancel estimado {g['ARANCEL_ESTIMADO_GS'].sum() / 1e6:,.0f} millones de Gs.")


if __name__ == "__main__":
    main()
