"""Importaciones con acuerdo y con ventaja arancelaria potencial, por año.

Usa los archivos anuales de la DNIT (salidas/dnit_anual/DNIT_<año>_importacion.xlsx, de dnit_raw_por_anio.py).
Lo importado con acuerdo NO tiene ventaja potencial cuando:
  1. el Arancel Externo Común del producto ese año es 0% (MOTIVO_ARANCEL "Con acuerdo, pero AEC 0%"), o
  2. el mismo producto (NCM 8 dígitos), importado SIN acuerdo ese año, casi no pagó arancel
     (derecho aduanero menor al 0,5% de la base imponible): listas nacionales, otras leyes o regímenes.
Es una aproximación: no ve exoneraciones propias de cada importador ni preferencias parciales.
2022: el arancel de noviembre es una estimación (python/arancel_nov_2022.py), porque la DNIT lo publicó en 0.

Uso (desde la raíz del repositorio):  python python/importaciones_ventaja.py
Salida: docs/datos/importaciones_acuerdo_ventaja.csv
"""
import pandas as pd, sys
sys.path.insert(0,"python")
import arancel_nov_2022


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
R=[]
for a in range(2011,2027):
    d=leer_dnit_anual(f"salidas/dnit_anual/DNIT_{a}_importacion.xlsx",sheet_name="Datos",engine="calamine",
        usecols=["SE_CUENTA","DESTINACION","PAIS ORIGEN","POSICION","ACUERDO","MOTIVO_ARANCEL","FOB DOLAR","FLETE DOLAR","SEGURO DOLAR","DERECHO","IMPONIBLE GS"])
    if a==2022: d["DERECHO"]=arancel_nov_2022.sumar_a(d)   # la DNIT publicó en 0 el arancel de noviembre de 2022
    d=d[d.SE_CUENTA=="SI"].copy()
    d["NCM"]=d.POSICION.astype(str).str.replace(".","",regex=False).str[:8]
    d["V"]=d["FOB DOLAR"]+d["FLETE DOLAR"]+d["SEGURO DOLAR"]
    ca=d.MOTIVO_ARANCEL.str.startswith("Con acuerdo")
    s=d[~ca].groupby("NCM")[["DERECHO","IMPONIBLE GS"]].sum()
    tasa=(s.DERECHO/s["IMPONIBLE GS"]).where(s["IMPONIBLE GS"]>0)
    d["TASA_SIN"]=d.NCM.map(tasa)
    aec0=d.MOTIVO_ARANCEL.str.contains("AEC 0")
    cero_sin=d.TASA_SIN.notna()&(d.TASA_SIN<0.005)   # el mismo producto, sin acuerdo, casi no pagó arancel
    sin_dato=d.TASA_SIN.isna()
    v=d.V; tot=v.sum()
    R.append(dict(AÑO=a,TOT=tot,CA=v[ca].sum(),AEC0=v[ca&aec0].sum(),CERO_SIN=v[ca&~aec0&cero_sin].sum(),SIN_COMP=v[ca&~aec0&sin_dato].sum()))
r=pd.DataFrame(R); 
for c in ["CA","AEC0","CERO_SIN","SIN_COMP"]: r[c+"%"]=r[c]/r.TOT*100
r["VENT%"]=(r.CA-r.AEC0-r.CERO_SIN)/r.TOT*100
print(r[["AÑO","CA%","AEC0%","CERO_SIN%","SIN_COMP%","VENT%"]].round(2).to_string())
def meses_del_excel(a):
    """Meses del año según la hoja Notas del Excel anual ("... importaciones 2026 (11 meses)")."""
    import re
    from openpyxl import load_workbook
    wb = load_workbook(f"salidas/dnit_anual/DNIT_{a}_importacion.xlsx", read_only=True)
    texto = " ".join(str(c) for fila in wb["Notas"].iter_rows(max_row=3, values_only=True) for c in fila if c)
    wb.close()
    m = re.search(r"\((\d+) meses\)", texto)
    return int(m.group(1)) if m else 12
meses = {a: meses_del_excel(a) for a in r["AÑO"]}
o = pd.DataFrame({"AÑO": r.AÑO, "MESES": r.AÑO.map(meses), "IMPORTACIONES_USD": r.TOT, "CON_ACUERDO_USD": r.CA,
                  "CON_ACUERDO_AEC0_USD": r.AEC0, "CON_ACUERDO_SIN_ACUERDO_PAGA_0_USD": r.CERO_SIN,
                  "CON_ACUERDO_SIN_COMPARACION_USD": r.SIN_COMP,
                  "CON_ACUERDO_CON_VENTAJA_POTENCIAL_USD": r.CA - r.AEC0 - r.CERO_SIN,
                  "PCT_CON_ACUERDO": r.CA / r.TOT * 100, "PCT_CON_VENTAJA_POTENCIAL": (r.CA - r.AEC0 - r.CERO_SIN) / r.TOT * 100})
o.to_csv("docs/datos/importaciones_acuerdo_ventaja.csv", index=False, encoding="utf-8-sig")
