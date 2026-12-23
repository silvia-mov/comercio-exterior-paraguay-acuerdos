"""Agrega al Excel completo de importaciones de 2022 (repositorio dnit-datos-anuales) el arancel estimado de noviembre.

La DNIT publicó en 0 la columna DERECHO de noviembre de 2022 (ver python/arancel_nov_2022.py). Este programa NO cambia
DERECHO ni OTROS: agrega al lado la columna ARANCEL_NOV_2022_ESTIMADO_GS y corrige MOTIVO_ARANCEL ("Pagó arancel") en las
filas sin acuerdo que figuraban sin pago y tienen arancel estimado. Correrlo después de dnit_raw_por_anio.py 2022.

Uso (desde la raíz del repositorio):
    python python/excel_arancel_nov_2022.py <carpeta con 2022_NOVIEMBRE_Nivel_Item.csv> <DNIT_2022_importacion.xlsx>
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arancel_nov_2022 import estimar, leer  # noqa: E402

COL = "ARANCEL_NOV_2022_ESTIMADO_GS"
CLAVES = ["AÑO", "OPERACION", "DESTINACION", "ADUANA", "MEDIO TRANSPORTE", "PAIS ORIGEN", "PAIS PROCEDENCIA/DESTINO", "USO",
          "UNIDAD MEDIDA ESTADISTICA", "POSICION", "ACUERDO"]
NOTA = ("Noviembre de 2022: la DNIT publicó DERECHO (arancel) en 0 en todas las importaciones de ese mes y el monto quedó sumado en "
        "OTROS. DERECHO y OTROS están aquí tal como los publicó la DNIT. " + COL + " es una estimación propia de este proyecto, no un "
        "dato de la DNIT: lo que OTROS tiene por encima del anticipo de 0,4 %, llevado a la tasa más cercana. Arancel del año = DERECHO + "
        + COL + "; el mismo monto está también dentro de OTROS, no sumarlo dos veces. Probado con octubre de 2022: el total difiere 0,2 %; "
        "en una fila suelta puede fallar. En las filas sin acuerdo con arancel estimado y DERECHO en 0, MOTIVO_ARANCEL dice 'Pagó arancel'.")


def texto(d):
    return pd.MultiIndex.from_frame(d[CLAVES].fillna("").astype(str).apply(lambda s: s.str.strip()))


def main():
    crudo, ruta = Path(sys.argv[1]) / "2022_NOVIEMBRE_Nivel_Item.csv", Path(sys.argv[2])
    hojas = pd.read_excel(ruta, sheet_name=None, engine="calamine")
    d = hojas["Datos"]
    if COL in d:
        raise SystemExit("El Excel ya tiene la columna " + COL)
    n = leer(crudo)
    assert (n["DERECHO"] == 0).all()
    e = estimar(n, n["OTROS"]).groupby(texto(n)).sum()
    e.index = pd.MultiIndex.from_tuples(e.index)
    e = e[e > 0]
    k = texto(d)
    assert k.is_unique and e.index.isin(k).all(), "Las filas de noviembre no coinciden con las del Excel"
    x = pd.Series(e.reindex(k).fillna(0).to_numpy(), index=d.index).round(0)
    assert abs(x.sum() - e.sum()) < 1
    d.insert(list(d.columns).index("DERECHO") + 1, COL, x)
    cambia = (d["DERECHO"] == 0) & (x > 0) & ~d["MOTIVO_ARANCEL"].str.startswith("Con acuerdo")
    d.loc[cambia, "MOTIVO_ARANCEL"] = "Pagó arancel"
    notas = hojas["Notas"]
    notas.loc[len(notas)] = NOTA
    with pd.ExcelWriter(ruta, engine="xlsxwriter") as w:
        b = w.book
        b.formats[0].set_font_name("Calibri")
        b.formats[0].set_font_size(10)
        for hoja, df in hojas.items():
            df.to_excel(w, sheet_name=hoja, index=False)
            if hoja != "Notas":
                w.sheets[hoja].freeze_panes(1, 0)
                w.sheets[hoja].autofilter(0, 0, len(df), len(df.columns) - 1)
    print(f"{ruta.name}: {(x > 0).sum()} filas con arancel estimado, {x.sum() / 1e6:,.0f} millones de Gs.; "
          f"motivo corregido en {cambia.sum()} filas")


if __name__ == "__main__":
    main()
