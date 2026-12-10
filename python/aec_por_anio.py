"""
AEC (Arancel Externo Común) de la versión de la NCM vigente cada año, desde las versiones de SAREM
(release `nomenclaturas` de nomenclaturas-y-correlaciones-del-mercosur, NCM_AAAA_M.xlsx).

Regla: para cada año y código, el AEC de la última versión publicada hasta fin de ese año que contiene
el código. Agrega a config/aec_por_anio.csv.gz los años que falten (no toca los que ya están).

Uso: python python/aec_por_anio.py <carpeta con NCM_AAAA_M.xlsx> 2002 2010
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "config" / "aec_por_anio.csv.gz"


def leer(ruta):
    crudo = pd.read_excel(ruta, header=None, dtype=str)
    fila = next(i for i in range(10) if "NCM" in crudo.iloc[i].astype(str).str.strip().tolist())
    x = crudo.iloc[fila + 1:].copy()
    x.columns = crudo.iloc[fila].astype(str).str.strip()
    col_aec = next(c for c in x.columns if c.upper().startswith("AEC") or c.upper() == "TEC")
    x = x[["NCM", col_aec]].rename(columns={col_aec: "AEC"})
    x["NCM"] = x["NCM"].str.replace(".", "", regex=False).str.strip()
    x = x[x["NCM"].str.fullmatch(r"\d{8}", na=False)].copy()
    x["AEC"] = pd.to_numeric(x["AEC"].str.replace(",", ".", regex=False), errors="coerce")
    return x.dropna(subset=["AEC"])


def tabla(carpeta, anios):
    vers = sorted(((int(p.stem.split("_")[1]), int(p.stem.split("_")[2]), p) for p in Path(carpeta).glob("NCM_*_*.xlsx")
                   if p.stem.split("_")[2].isdigit()), key=lambda t: (t[0], t[1]))
    datos = {p.stem: leer(p) for a, m, p in vers if a <= max(anios)}
    filas = []
    for a in anios:
        previas = [p.stem for va, vm, p in vers if va <= a]
        acum = {}
        for v in previas:                       # la más nueva pisa a las anteriores
            for n, aec in zip(datos[v]["NCM"], datos[v]["AEC"]):
                acum[n] = (aec, v)
        filas += [(a, n, aec, v) for n, (aec, v) in acum.items()]
    return pd.DataFrame(filas, columns=["ANIO", "NCM", "AEC", "VERSION"])


if __name__ == "__main__":
    carpeta, desde, hasta = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    viejo = pd.read_csv(SALIDA, dtype={"NCM": str})
    faltan = [a for a in range(desde, hasta + 1) if a not in set(viejo["ANIO"])]
    nuevo = tabla(carpeta, faltan)
    pd.concat([nuevo, viejo]).sort_values(["ANIO", "NCM"]).to_csv(SALIDA, index=False)
    print("Agregados:", nuevo.groupby("ANIO").size().to_dict())
