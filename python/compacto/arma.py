"""Paso 2. Junta exportaciones e importaciones de un año y las suma por producto, países, acuerdo y situación del arancel.
Uso: python arma.py 2025"""
import pandas as pd,re,sys
from descripciones import *
from pathlib import Path as _P
RA=str(_P(__file__).resolve().parents[2])+'/'
W=RA+'salidas/compacto/'  # archivos de trabajo (no se suben)
Y=int(sys.argv[1]);R=pd.read_pickle(W+f'pk/{Y}.pkl')
P=pd.read_csv(RA+'config/paises_dnit.csv',dtype=str,keep_default_na=False).drop_duplicates('codigo_dnit').set_index('codigo_dnit')['pais_dnit']
d=pd.concat([S['Datos'] for S in R.values()],ignore_index=True)
bruto=len(d)
d=d[d.SE_CUENTA=='SI']
FIX={'ESPA\\A':'ESPAÑA','ESPA¿A':'ESPAÑA','ESPA A':'ESPAÑA','- GAZA Y JERICO':'GAZA Y JERICO','ENTREA':'ERITREA','FIDJI':'FIJI' if 'FIJI' in set(P) else 'FIDJI','R.DOMINICANA':'REPUBLICA DOMINICANA','BOSNIA-HERZEGOVINA':'BOSNIA HERZEGOVINA','ZA FRCA GLOBAL':'ZONA FRANCA GLOBAL','ZA FRCA TRANSTRADE':'ZONA FRANCA TRANSTRADE','CAMBOYA(KAMPUCHEA)':'CAMBOYA','SURINAN':'SURINAM'}
S=pd.concat([d['PAIS ORIGEN'],d['PAIS PROCEDENCIA/DESTINO']]).dropna().unique()
sinp={x.strip() for x in S if not re.match('[A-Z0-9]{2} - ',x)}
def pais(x):
    if pd.isna(x): return 'SIN DATO'
    m=re.match('([A-Z0-9]{2}) - (.+)',x); c=m[1] if m else None; n=(m[2] if m else x).strip();n=re.sub(r'\s+',' ',n)
    n=FIX.get(n,n)
    return n
mp={x:pais(x) for x in S}
d['PAIS_ORIGEN']=d['PAIS ORIGEN'].map(mp).fillna('SIN DATO');d['PAIS_PROCEDENCIA_DESTINO']=d['PAIS PROCEDENCIA/DESTINO'].map(mp).fillna('SIN DATO')
exp=d.OPERACION=='EXPORTACION'
no=exp&(d.PAIS_ORIGEN!='PARAGUAY'); REX=d[no]['FOB DOLAR'].sum();print('reexport excluida',d[no]['FOB DOLAR'].sum(),no.sum()); d=d[~no].copy();exp=d.OPERACION=='EXPORTACION'
A=pd.read_csv(RA+'config/acuerdos.csv',keep_default_na=False).set_index('acuerdo_dnit')
EX={'ALADI COLOMBIA':('ALADI Colombia','CO'),'ALADIECUADOR':('ALADI Ecuador','EC'),'ALADIMEJICO':('ALADI México','MX'),'ALADIPERU':('ALADI Perú','PE'),'ALADIVENEZUELA':('ALADI Venezuela','VE')}
for k,(n_,c_) in EX.items(): A.loc[k]=[n_,'PREFERENCIAL']
A.loc['SIN CUERDO']=['Sin acuerdo','SIN_ACUERDO']
a=d.ACUERDO.fillna('VACIO').str.strip().str.upper()
assert a.isin(A.index).all(),a[~a.isin(A.index)].unique()
d['ACUERDO_']=a.map(A.acuerdo_consolidado)
d['CON_ACUERDO']=a.map(A.tipo).map(lambda t:'Sin acuerdo' if t=='SIN_ACUERDO' else 'Con acuerdo').where(a!='VACIO','Sin dato')
sys.path.insert(0,RA+'python');import procesar_despachos as PD
cod={v:k for k,v in P.items()};cod.update({pais(x):x[:2] for x in S if re.match('[A-Z0-9]{2} - ',x)})
t=pd.DataFrame({'TIPO_ACUERDO':a.map(A.tipo),'ACUERDO_CONSOLIDADO':d.ACUERDO_,'OPERACION':d.OPERACION,'CODIGO_PAIS':d.PAIS_PROCEDENCIA_DESTINO.map(cod).fillna('??'),'AÑO_INT':d['AÑO']})
BI={n_:c_ for n_,c_ in EX.values()};bi=t.ACUERDO_CONSOLIDADO.isin(BI);t0=t[bi].copy();t=PD.marcar_acuerdo_no_corresponde(t.copy());ok=t0.ACUERDO_CONSOLIDADO.map(BI)==t0.CODIGO_PAIS;t.loc[t0.index[ok],'ACUERDO_CONSOLIDADO']=t0.ACUERDO_CONSOLIDADO[ok];nc=t.ACUERDO_CONSOLIDADO!=d.ACUERDO_;0 and print('no corresponde',d[nc].groupby(['ACUERDO_','PAIS_PROCEDENCIA_DESTINO'])['FOB DOLAR'].sum().to_string())
d['ACUERDO_']=t.ACUERDO_CONSOLIDADO;d.loc[nc,'CON_ACUERDO']='Sin acuerdo'
d['MOTIVO_ARANCEL']=d.MOTIVO_ARANCEL.str.replace('0 %','0%',regex=False)
M=d.MOTIVO_ARANCEL.where(~exp,'No aplica (exportación)')
mal=(~exp)&(d.CON_ACUERDO!='Con acuerdo')&M.str.startswith('Con acuerdo')
print('motivo corregido',mal.sum(),d[mal]['FOB DOLAR'].sum())
NOV='ARANCEL_NOV_2022_ESTIMADO_GS'  # solo 2022, ver python/arancel_nov_2022.py
pago=d.DERECHO+(d[NOV].fillna(0) if NOV in d else 0)
M=M.mask(mal&(pago>0),'Pagó arancel').mask(mal&(pago<=0),'No pagó arancel (motivo sin identificar)')
d['SITUACION_ARANCEL']=M
p=d.POSICION.str.replace('.','',regex=False)
d['NCM_8']=p.str[:4]+'.'+p.str[4:6]+'.'+p.str[6:8];d['NCM_6']=d.NCM_8.str[:7];d['NCM_4']=d.NCM_8.str[:4]
d['FOB_USD']=d['FOB DOLAR'];d['CIF_USD']=d[['FOB DOLAR','FLETE DOLAR','SEGURO DOLAR']].sum(axis=1)
d['VALOR_USD']=d.FOB_USD.where(exp,d.CIF_USD)
K=['AÑO','OPERACION','NCM_8','NCM_6','NCM_4','PAIS_ORIGEN','PAIS_PROCEDENCIA_DESTINO','CON_ACUERDO','ACUERDO_','SITUACION_ARANCEL']
g=d.groupby(K,as_index=False).agg(VALOR_USD=('VALOR_USD','sum'),FOB_USD=('FOB_USD','sum'),KILO_NETO=('KILO NETO','sum'),ARANCEL_PAGADO_GS=('DERECHO','sum'),**({NOV:(NOV,'sum')} if NOV in d else {}),ITEMS=('ITEMS','sum')).rename(columns={'ACUERDO_':'ACUERDO'})
g[['VALOR_USD','FOB_USD','KILO_NETO']]=g[['VALOR_USD','FOB_USD','KILO_NETO']].round(2)
# descripciones
D=pd.concat([S['Descripciones'] for S in R.values()]).drop_duplicates('POSICION').fillna('')
D['N']=D.POSICION.str[:10];D['P']=[partes(r) for r in D[['DESC CAPITULO','DESC PARTIDA','DESC POSICION']].values]
cp=lambda L:[x for x,*_ in (z for z in zip(*L)) ] if len(L)==1 else [z[0] for z in __import__('itertools').takewhile(lambda z:len(set(z))==1,zip(*L))]
corta=lambda t,n:t if len(t)<=n else t[:n].rsplit(' ',1)[0]+'…'
def une(L,n0=110,n=230):
    if not L:return ''
    return mayus(corta(corta(L[0],n0)+''.join(' > '+corta(x,110) for x in L[1:]),n))
D8=D.groupby('N').P.agg(lambda s:cp(list(s)) or list(s)[0][:1])
D6=D.groupby(D.N.str[:7]).P.agg(lambda s:cp(list(s)) or list(s)[0][:1]);D4=D.groupby(D.N.str[:4]).P.agg(lambda s:list(s)[0][:1])
g['DESCRIPCION_8']=g.NCM_8.map(D8).map(une);g['DESCRIPCION_6']=g.NCM_6.map(D6).map(une);g['DESCRIPCION_4']=g.NCM_4.map(D4).map(une)
g=g[['AÑO','OPERACION','NCM_8','DESCRIPCION_8','NCM_6','DESCRIPCION_6','NCM_4','DESCRIPCION_4']+K[5:8]+['ACUERDO','SITUACION_ARANCEL','VALOR_USD','FOB_USD','KILO_NETO','ARANCEL_PAGADO_GS']+([NOV] if NOV in g else [])+['ITEMS']]
print(bruto,len(g),g.OPERACION.value_counts().to_dict(),g.isna().sum().sum(),(g=='').sum().sum())
print(g.groupby('OPERACION')[['VALOR_USD','FOB_USD','KILO_NETO','ITEMS']].sum().to_string())
print(g.groupby(['OPERACION','CON_ACUERDO']).VALOR_USD.sum()/1e6);print(g.SITUACION_ARANCEL.value_counts())
print('origen sin dato',g[g.PAIS_ORIGEN=='SIN DATO'].VALOR_USD.sum(),'proc',g[g.PAIS_PROCEDENCIA_DESTINO=='SIN DATO'].VALOR_USD.sum())

import os
q=RA+f'docs/descargas/dnit/DNIT_{Y}.xlsx';meses=R['importacion']['Notas'].iloc[0,0]
meses=int(re.search(r'\((\d+) mes',meses)[1])
info=dict(Y=Y,filas0=bruto,filas=len(g),exp=g[g.OPERACION=='EXPORTACION'].VALOR_USD.sum(),imp=g[g.OPERACION=='IMPORTACION'].VALOR_USD.sum(),rex=REX,meses=meses,nulos=int(g.isna().sum().sum()),vacias=int((g=='').sum().sum()),sit=set(g.SITUACION_ARANCEL),acu=set(g.ACUERDO),paises=set(g.PAIS_ORIGEN)|set(g.PAIS_PROCEDENCIA_DESTINO),nc=d[nc]['FOB DOLAR'].sum(),malmot=int(mal.sum()))
for o,k in(('EXPORTACION','ce'),('IMPORTACION','ci')): info[k]=g[(g.OPERACION==o)&(g.CON_ACUERDO=='Con acuerdo')].VALOR_USD.sum()
if os.path.exists(q):
    q=pd.read_excel(q,engine='calamine');info['pe'],info['pi']=(q[q.OPERACION==o].VALOR_USD.sum() for o in('EXPORTACION','IMPORTACION'))
    info['pce'],info['pci']=(q[(q.OPERACION==o)&q.TIPO_ACUERDO.isin(['MERCOSUR_INTRAZONA','PREFERENCIAL'])].VALOR_USD.sum() for o in('EXPORTACION','IMPORTACION'))
pd.to_pickle(info,W+f'pk/i{Y}');g.to_pickle(W+f'pk/g{Y}')
