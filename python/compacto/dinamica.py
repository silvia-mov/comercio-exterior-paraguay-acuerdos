"""Paso 4. Agrega las cuatro tablas dinámicas con LibreOffice (python del sistema, módulo uno).
Uso: python3 dinamica.py 2025"""
import sys,uno,time,json
from pathlib import Path as _P
RA=str(_P(__file__).resolve().parents[2])+'/'
W=RA+'salidas/compacto/'  # archivos de trabajo (no se suben)
sys.path.insert(0,RA+'python')
import tabla_dinamica as TD;from tabla_dinamica import prop
Y=sys.argv[1];PU=2100+int(Y)-2000
# un perfil de LibreOffice por año, para poder hacer varios a la vez
TD.Path=lambda *a:_P(W+'lo_'+Y)
conectar=lambda:TD.conectar(PU)
from com.sun.star.table import CellAddress
from com.sun.star.sheet import DataPilotFieldSortInfo
E=lambda t,v:uno.Enum('com.sun.star.sheet.'+t,v)
f=W+'comp/DNIT_'+Y+'_compacto.xlsx'
paises=['PAIS_ORIGEN','PAIS_PROCEDENCIA_DESTINO']
V=('VALOR_USD','Valor (USD)')
T=[('Por acuerdo','Comercio '+Y+' por acuerdo, en dólares',['ACUERDO'],['OPERACION'],paises+['NCM_4','SITUACION_ARANCEL'],1),
('Por país','Comercio '+Y+' por país de procedencia o destino, con y sin acuerdo, en dólares',['PAIS_PROCEDENCIA_DESTINO'],['OPERACION','CON_ACUERDO'],['PAIS_ORIGEN','ACUERDO','NCM_4'],1),
('A 6 dígitos','Comercio '+Y+' por producto a 6 dígitos, con y sin acuerdo, en dólares',['NCM_6','DESCRIPCION_6'],['OPERACION','CON_ACUERDO'],paises+['ACUERDO','SITUACION_ARANCEL'],0),
('A 8 dígitos','Comercio '+Y+' por producto a 8 dígitos, con y sin acuerdo, en dólares',['NCM_8','DESCRIPCION_8'],['OPERACION','CON_ACUERDO'],paises+['ACUERDO','SITUACION_ARANCEL'],0)]
p,desk=conectar()
try:
    u=uno.systemPathToFileUrl(f);d=desk.loadComponentFromURL(u,'_blank',0,(prop('Hidden',True),))
    s=d.StyleFamilies.getByName('CellStyles');
    for i in range(s.Count):
        x=s.getByIndex(i);x.CharFontName='Calibri'
        if x.Name in('Default',) or 'Pivot' in x.Name: x.CharHeight=10
    D=d.Sheets.getByName('Datos');c=D.createCursor();c.gotoEndOfUsedArea(False);r=c.RangeAddress
    H=[D.getCellByPosition(i,0).String for i in range(r.EndColumn+1)];R=D.getCellRangeByPosition(0,0,r.EndColumn,r.EndRow).RangeAddress
    for k,(n,tit,fi,co,pg,orden) in enumerate(T):
        d.Sheets.insertNewByName(n,k);h=d.Sheets.getByName(n);P=h.DataPilotTables;q=P.createDataPilotDescriptor()
        R=d.Sheets.getByName('Datos').getCellRangeByPosition(0,0,r.EndColumn,r.EndRow).RangeAddress
        q.SourceRange=R;C=q.DataPilotFields
        for o,l in(('ROW',fi),('COLUMN',co),('PAGE',pg)):
            for x in l: C.getByIndex(H.index(x)).Orientation=E('DataPilotFieldOrientation',o)
        for x in [fi[0]]+(co if len(co)>1 else []) if len(fi)>1 else []: 
            if x in fi: C.getByIndex(H.index(x)).Subtotals=(E('GeneralFunction','NONE'),)
        y=C.getByIndex(H.index('VALOR_USD'));y.Orientation=E('DataPilotFieldOrientation','DATA');y.Function=E('GeneralFunction','SUM')
        q.ShowFilterButton=False
        a=CellAddress();a.Sheet=k;a.Column=0;a.Row=3;P.insertNewByName('Dinamica_'+str(k+1),a,q)
        t=P.getByName('Dinamica_'+str(k+1))
        try:t.DataFields.getByIndex(0).Name='Valor (USD)'
        except Exception as e:print('nombre',e)
        if orden:
            z=DataPilotFieldSortInfo();z.Field=t.DataFields.getByIndex(0).Name if t.DataFields.Count else 'VALOR_USD';z.IsAscending=False;z.Mode=1
            try:
                w=t.RowFields.getByIndex(0);w.SortInfo=z;print(w.Name,z.Field,w.HasSortInfo)
            except Exception as e:print('orden',e)
        x=h.getCellByPosition(0,0);x.String=tit;x.CharWeight=150;x.CharColor=0x3C6E71
        h.getCellByPosition(0,1).String='Fuente: DNIT. Elaboración propia. Hacé clic dentro de la tabla para cambiar filas, columnas y filtros. Ver la hoja Notas.'
        o=t.OutputRange;print(n,o.StartRow,o.EndRow,o.EndColumn,flush=True)
        h.Columns.getByIndex(0).Width=5500 if len(fi)>1 else 9000
        h.Columns.getByIndex(1).Width=14000 if len(fi)>1 else 3800
        for j in range(2,9):h.Columns.getByIndex(j).Width=3800
        h.getCellRangeByPosition(len(fi),6,o.EndColumn,o.EndRow).NumberFormat=3
        m=h.getCellRangeByPosition(0,3,o.EndColumn,o.EndRow);m.CharFontName='Calibri';m.CharHeight=10
    d.storeToURL(u,(prop('FilterName','Calc MS Excel 2007 XML'),));d.close(True)
finally:
    try:desk.terminate()
    except Exception:pass
    p.wait(timeout=30)

import zipfile,shutil,re
g=f+'.tmp'
with zipfile.ZipFile(f) as a,zipfile.ZipFile(g,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as b:
    for i in a.namelist():
        x=a.read(i)
        if i=='xl/sharedStrings.xml':
            for p_,q_ in((b'>- all -<','>(Todas)<'.encode()),(b'>Total Result<',b'>Total general<')): print(p_,x.count(p_));x=x.replace(p_,q_)
        if i.startswith('xl/pivotTables/pivotTable'):
            x=x.replace(b'outline="1" outlineData="1" compact="1" compactData="1"',b'outline="0" outlineData="0" compact="0" compactData="0"')
            assert b'compactData="0"' in x and b'outline="0" compact="0" showAll' not in x
            x=x.replace(b'<pivotField ',b'<pivotField outline="0" ').replace(b'dataCaption="Values"',b'dataCaption="Valores"')
        b.writestr(i,x)
shutil.move(g,f)
