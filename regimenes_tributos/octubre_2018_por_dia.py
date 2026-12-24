"""Octubre de 2018, día por día: cuándo aparece el 0,4% en OTROS y cuándo desaparece el 0,6% de RENTA (Decreto 332/2018).

Uso (desde la raíz del repositorio), con el archivo del mes en datos_dnit/2018 (python/descargar_dnit.py):
    python regimenes_tributos/octubre_2018_por_dia.py

Importaciones definitivas, por fecha de OFICIALIZACION. IVA normal: 10% de la base (margen de 0,05 puntos). IVA reducido: hasta
2,2%. Base: IMPONIBLE GS + DERECHO + ISC + SERVICIO. OTROS: 0,4% de la base con margen de 0,05 puntos (en 2018 trae además un monto
chico por despacho). RENTA: 0,6% con margen de 0,02 puntos.
"""
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parent
MONTOS = ["IMPONIBLE GS", "DERECHO", "ISC", "SERVICIO", "RENTA", "IVA", "OTROS"]


def main():
    ruta = next((RAIZ / "datos_dnit" / "2018").rglob("2018_OCTUBRE_Nivel_Item.csv"))
    d = pd.read_csv(ruta, dtype=str, encoding="utf-8")
    d.columns = [c.strip() for c in d.columns]
    reg = pd.read_csv(RAIZ / "config" / "regimenes.csv", dtype=str)
    d = d[d["OPERACION"].str.startswith("IMPORT") & d["DESTINACION"].isin(reg.loc[reg["incluir"] == "SI", "codigo"])
          & d["OFICIALIZACION"].str.endswith("/10/2018", na=False)].drop_duplicates(["DESPACHO CIFRADO", "ITEM"]).copy()
    for c in MONTOS:
        d[c] = pd.to_numeric(d[c].fillna("0").str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    b = d["IMPONIBLE GS"] + d["DERECHO"] + d["ISC"] + d["SERVICIO"]
    iva = d["IVA"] / b

    normal, reducido = (iva - 0.1).abs() <= 0.0005, (iva > 0) & (iva <= 0.022)
    t = pd.DataFrame({"FECHA_OFICIALIZACION": pd.to_datetime(d["OFICIALIZACION"], format="%d/%m/%Y").dt.date,
                      "ITEMS_IVA_NORMAL": normal, "CON_OTROS_0_4": normal & ((d["OTROS"] / b - 0.004).abs() <= 0.0005),
                      "ITEMS_IVA_REDUCIDO": reducido, "CON_RENTA_0_6": reducido & ((d["RENTA"] / b - 0.006).abs() <= 0.0002)})
    t = t.groupby("FECHA_OFICIALIZACION").sum().reset_index()
    t.to_csv(CARPETA / "octubre_2018_por_dia.csv", index=False, encoding="utf-8-sig")
    print(t.to_string())


if __name__ == "__main__":
    main()
