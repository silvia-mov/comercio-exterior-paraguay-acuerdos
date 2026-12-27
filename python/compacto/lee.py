"""Paso 1. Lee los Excel completos (repositorio dnit-datos-anuales) y cuenta las palabras de las descripciones.
Uso: python lee.py <carpeta datos de dnit-datos-anuales> [años]"""
import json,re,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd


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
W=Path(__file__).resolve().parents[2]/'salidas/compacto'
def lee(a):
    b,y=a
    R={o:leer_dnit_anual(Path(b)/f'DNIT_{y}_{o}.xlsx',sheet_name=None,engine='calamine') for o in('exportacion','importacion')}
    pd.to_pickle(R,W/f'pk/{y}.pkl')
    return {t for S in R.values() for t in S['Descripciones']['DESC POSICION'].dropna()}
if __name__=='__main__':
    for c in('pk','comp','log'): (W/c).mkdir(parents=True,exist_ok=True)
    A=[int(x) for x in sys.argv[2:]] or range(2004,2027)
    with ProcessPoolExecutor(4) as e: T=set().union(*e.map(lee,[(sys.argv[1],y) for y in A]))
    U=Counter();B=Counter()
    for t in T:
        for q in re.split(r'[^a-záéíóúñü¿ ]+',t.lower()):
            w=q.split();U.update(w);B.update(' '.join(p) for p in zip(w,w[1:]))
    json.dump((U,B),open(W/'corpus.json','w'))
