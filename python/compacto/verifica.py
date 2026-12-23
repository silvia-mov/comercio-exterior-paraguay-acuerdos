"""Paso 5. Comprueba hojas y que Datos y las cuatro tablas dinámicas sumen lo mismo; compara con docs/descargas/dnit/."""
import pandas as pd,glob,re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as _P
RA=str(_P(__file__).resolve().parents[2])+'/'
W=RA+'salidas/compacto/'  # archivos de trabajo (no se suben)
def v(y):
    I=pd.read_pickle(W+f'pk/i{y}');f=W+f'comp/DNIT_{y}_compacto.xlsx';ok=open(W+f'log/{y}').read().strip().endswith('OK')
    S=pd.read_excel(f,sheet_name=None,header=None,engine='calamine');D=S['Datos'];h=list(D.iloc[0]);t=D.iloc[1:,h.index('VALOR_USD')].astype(float).sum()
    piv=[float(S[k].iloc[-1,-1]) for k in list(S)[:4]]
    I['okk']=ok and list(S)==['Por acuerdo','Por país','A 6 dígitos','A 8 dígitos','Datos','Notas'] and abs(t-I['exp']-I['imp'])<1 and all(abs(p-t)<1 for p in piv);I['nota']=' | '.join(S['Notas'].iloc[[0,1],0]);return I
if __name__=='__main__':
    import sys;A=[int(a) for a in sys.argv[1:]] or range(2004,2027)
    with ProcessPoolExecutor(4) as e:L=list(e.map(v,A))
    pa=set();si=set();ac=set()
    for I in L:
        r=lambda a,b:f'{(I[a]-I[b])/1e6:.1f}' if b in I else '-'
        print(I['Y'],I['okk'],I['meses'],I['filas0'],I['filas'],'exp %.1f imp %.1f'%(I['exp']/1e6,I['imp']/1e6),'difpag',r('exp','pe'),r('imp','pi'),'acu',r('ce','pce'),r('ci','pci'),'rex %.0f nc %.1f'%(I['rex']/1e6,I['nc']/1e6),'pct %.1f %.1f'%(100*I['ce']/I['exp'],100*I['ci']/I['imp']),I['nulos'],I['vacias'],I['malmot']);pa|=I['paises'];si|=I['sit'];ac|=I['acu']
    print(si);print(ac);print(L[-1]['nota']);print([p for p in sorted(pa) if re.search(r'[^A-ZÑ .()-]|^[A-Z]{2} ',p)])
