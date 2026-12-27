"""Importaciones que pagaron el IVA reducido de Turismo de Compras, por año, y el ejemplo del doble conteo de los celulares.

Uso (desde la raíz del repositorio), con los archivos mensuales en datos_dnit/<año> (python/descargar_dnit.py):
    python python/turismo_compras_serie.py 2011-2026
    python python/turismo_compras_serie.py celulares     # lee salidas/dnit_anual/DNIT_<año>_importacion.xlsx

Se cuenta ítem por ítem (no por filas agrupadas, que juntan compras con y sin IVA reducido) y en FOB, como el BCP.
Solo despachos definitivos. La DNIT no tiene un campo que diga "Turismo de Compras": se deduce del IVA.
TURISMO_COMPRAS: IVA de hasta 2,2% de la base imponible, en productos de la lista del Decreto 2063/2024.
IVA_REDUCIDO_OTRO: lo mismo, en productos que no están en la lista con los códigos de hoy (antes de 2022 la NCM usaba otros).
No incluye las compras a intermediarias (art. 11 del decreto): figuran con IVA en 0 y la DNIT no las identifica.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "regimenes_tributos"))
from completar_cobros import leer_mes  # noqa: E402


# Desde el 26/12/2026 los Excel anuales de la DNIT tienen columnas limpias (PAIS_PROC_DESTINO, FOB_USD...).
# Esta función los lee con los nombres de antes, para que este programa siga igual. El país vuelve como «CO - COLOMBIA».
_DNIT_NUEVO = {"AÑO": "ANIO", "MEDIO TRANSPORTE": "MEDIO_TRANSPORTE", "UNIDAD MEDIDA ESTADISTICA": "UNIDAD_ESTADISTICA",
               "CANTIDAD ESTADISTICA": "CANTIDAD_ESTADISTICA", "KILO NETO": "KILO_NETO", "FOB DOLAR": "FOB_USD",
               "FLETE DOLAR": "FLETE_USD", "SEGURO DOLAR": "SEGURO_USD", "IMPONIBLE DOLAR": "IMPONIBLE_USD",
               "IMPONIBLE GS": "IMPONIBLE_GS", "DERECHO": "DERECHO_GS", "ISC": "ISC_GS", "SERVICIO": "SERVICIO_GS",
               "RENTA": "RENTA_GS", "IVA": "IVA_GS", "OTROS": "OTROS_GS", "PAIS ORIGEN": "PAIS_ORIGEN",
               "PAIS PROCEDENCIA/DESTINO": "PAIS_PROC_DESTINO", "DESC CAPITULO": "DESC_CAPITULO",
               "DESC PARTIDA": "DESC_PARTIDA", "DESC POSICION": "DESC_POSICION"}
_DNIT_VIEJO = {v: k for k, v in _DNIT_NUEVO.items()}


def leer_dnit_anual(ruta, sheet_name="Datos", usecols=None, **kw):
    import pandas as pd
    kw.setdefault("engine", "calamine")
    if sheet_name is None:
        return {k: v.rename(columns=_DNIT_VIEJO) for k, v in pd.read_excel(ruta, sheet_name=None, **kw).items()}
    cab = pd.read_excel(ruta, sheet_name=sheet_name, nrows=0, engine=kw["engine"]).columns
    if "PAIS_PROC_DESTINO" not in cab:          # archivo con el formato anterior
        return pd.read_excel(ruta, sheet_name=sheet_name, usecols=usecols, **kw)
    uc = None
    if usecols is not None:
        uc = []
        for c in usecols:
            n = _DNIT_NUEVO.get(c, c)
            uc += [n] + (["COD_" + n] if n in ("PAIS_ORIGEN", "PAIS_PROC_DESTINO") else [])
    kw.pop("keep_default_na", None); kw.pop("na_values", None)
    d = pd.read_excel(ruta, sheet_name=sheet_name, usecols=uc, keep_default_na=False, na_values=[""], **kw)
    for n in ("PAIS_ORIGEN", "PAIS_PROC_DESTINO"):
        if n in d and "COD_" + n in d:
            cod = d.pop("COD_" + n).fillna("").astype(str)
            d[n] = (cod + " - " + d[n].fillna("").astype(str)).where(cod != "", d[n])
    return d.rename(columns=_DNIT_VIEJO)

ANUAL = RAIZ / "salidas" / "dnit_anual"
DATOS = RAIZ / "docs" / "datos"
SALIDA = DATOS / "turismo_compras_por_anio.csv"
CELULARES = ("851712", "851713")   # hasta 2022 y desde 2022


def resumen(d, anio, meses):
    d = d.drop_duplicates(["DESPACHO CIFRADO", "ITEM"])
    lista = set(pd.read_csv(RAIZ / "config" / "lista_rtc.csv", dtype=str)["NCM"])
    ncm = d["POSICION"].str.replace(".", "", regex=False).str.strip().str[:8]
    tasa = d["IVA"] / d["IMPONIBLE GS"].where(d["IMPONIBLE GS"] > 0)
    red = (tasa > 0) & (tasa <= 0.022)
    cel = ncm.str.startswith(CELULARES)
    fob = d["FOB DOLAR"]
    tot = fob.sum()
    f = {"AÑO": anio, "MESES": meses, "IMPORTACIONES_FOB_USD": tot}
    for n, m in (("TURISMO_COMPRAS", red & ncm.isin(lista)), ("IVA_REDUCIDO_OTRO", red & ~ncm.isin(lista)), ("TOTAL_IVA_REDUCIDO", red)):
        f[f"{n}_FOB_USD"] = round(fob[m].sum(), 2)
        f[f"PCT_{n}"] = 100 * fob[m].sum() / tot
    f["IMPORTACIONES_FOB_USD"] = round(tot, 2)
    f["CELULARES_FOB_USD"] = round(fob[cel].sum(), 2)
    f["PCT_CELULARES_IVA_REDUCIDO"] = 100 * fob[cel & red].sum() / fob[cel].sum() if cel.any() else None
    return f


def guardar(filas):
    pd.DataFrame(filas).sort_values("AÑO").round(2).to_csv(SALIDA, index=False, encoding="utf-8-sig")


def celulares():
    filas = []
    for f in sorted(ANUAL.glob("DNIT_*_importacion.xlsx")):
        d = leer_dnit_anual(f, sheet_name="Datos", engine="calamine", usecols=["SE_CUENTA", "POSICION", "IMPONIBLE DOLAR"])
        c = d["POSICION"].astype(str).str.replace(".", "", regex=False).str.startswith(CELULARES)
        filas.append({"AÑO": int(f.stem.split("_")[1]), "TODOS_LOS_REGIMENES_USD": d.loc[c, "IMPONIBLE DOLAR"].sum(),
                      "SE_CUENTA_SI_USD": d.loc[c & (d["SE_CUENTA"] == "SI"), "IMPONIBLE DOLAR"].sum()})
    if not filas:
        raise SystemExit(f"No hay archivos en {ANUAL}")
    pd.DataFrame(filas).to_csv(DATOS / "celulares_doble_conteo.csv", index=False, encoding="utf-8-sig")


def main():
    if sys.argv[1] == "celulares":
        return celulares()
    a, _, b = sys.argv[1].partition("-")
    filas = []
    for anio in range(int(a), int(b or a) + 1):
        rutas = sorted((RAIZ / "datos_dnit" / str(anio)).rglob("*Nivel_Item.csv"))
        if not rutas:
            raise SystemExit(f"Faltan los archivos de {anio} en datos_dnit/{anio}")
        with ProcessPoolExecutor(3) as ej:
            filas.append(resumen(pd.concat(ej.map(leer_mes, rutas), ignore_index=True), anio, len(rutas)))
    guardar(filas)


if __name__ == "__main__":
    main()
