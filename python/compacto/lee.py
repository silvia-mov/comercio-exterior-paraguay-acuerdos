"""Paso 1. Lee los Excel completos (repositorio dnit-datos-anuales) y cuenta las palabras de las descripciones.
Uso: python lee.py <carpeta datos de dnit-datos-anuales> [años]"""
import json,re,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
W=Path(__file__).resolve().parents[2]/'salidas/compacto'
def lee(a):
    b,y=a
    R={o:pd.read_excel(Path(b)/f'DNIT_{y}_{o}.xlsx',sheet_name=None,engine='calamine') for o in('exportacion','importacion')}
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
