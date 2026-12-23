"""Paso 3. Escribe las hojas Datos y Notas.
Uso: python escribe.py 2025"""
import pandas as pd,sys
from pathlib import Path as _P
RA=str(_P(__file__).resolve().parents[2])+'/'
W=RA+'salidas/compacto/'  # archivos de trabajo (no se suben)
Y=int(sys.argv[1]);I=pd.read_pickle(W+f'pk/i{Y}');g=pd.read_pickle(W+f'pk/g{Y}');v=g.groupby('OPERACION').VALOR_USD.sum()/1e6;f=lambda x:f'{x:,.1f}'.replace(',','_').replace('.',',').replace('_','.')
n=[f'Comercio exterior de Paraguay {Y} por producto, país y acuerdo (DNIT), versión compacta',
'Fuente: Dirección Nacional de Ingresos Tributarios (DNIT), datos abiertos de aduana (despachos a nivel ítem), '+(f'{I["meses"]} meses' if I['meses']==12 else f'enero a noviembre ({I["meses"]} meses, año incompleto)')+'. Elaboración propia.',
f"Totales {Y}: exportaciones USD {f(v['EXPORTACION'])} millones (FOB); importaciones USD {f(v['IMPORTACION'])} millones (CIF).",
'',
'CÓMO USARLO',
'Las hojas Por acuerdo, Por país, A 6 dígitos y A 8 dígitos son tablas dinámicas: hacé clic dentro de la tabla para cambiar filas, columnas y filtros. Los filtros están arriba de cada tabla.',
'Todas salen de la hoja Datos, que tiene una fila por producto (NCM de 8 dígitos), país de origen, país de procedencia o destino, acuerdo y situación del arancel.',
'',
'QUÉ INCLUYE',
'Solo regímenes definitivos, para no contar dos veces la misma mercadería (se excluyen depósitos, tránsitos, zonas francas al ingreso y admisiones temporales).',
f"En exportaciones, solo mercadería de origen paraguayo. Las reexportaciones de otros orígenes (USD {f(I['rex']/1e6)} millones en {Y}) no están incluidas.",
'',
'COLUMNAS',
'NCM_8, NCM_6, NCM_4: código del producto a 8, 6 y 4 dígitos. Las descripciones salen de los textos de la DNIT, abreviadas y con letras dañadas reparadas de forma automática: pueden quedar errores. El código es lo que identifica al producto.',
'PAIS_ORIGEN: país donde se produjo la mercadería. PAIS_PROCEDENCIA_DESTINO: país desde donde llegó (importación) o al que fue (exportación). En importaciones pueden ser distintos; el acuerdo depende del origen.',
'CON_ACUERDO y ACUERDO: acuerdo declarado en el despacho. OMC cuenta como sin acuerdo. Sin dato: el despacho no informa acuerdo.',
'En importaciones muestra la preferencia pedida al ingresar a Paraguay. En exportaciones es el acuerdo declarado al salir; la preferencia se aplica en la aduana del país de destino.',
'Acuerdo que no corresponde al destino: exportaciones declaradas con un acuerdo que no rige con ese país. Cuentan como sin acuerdo.',
'SITUACION_ARANCEL (solo importaciones): si pagó arancel, entró con acuerdo o no pagó por otro motivo. "Con acuerdo, pero AEC 0 %": el arancel general ya era cero, así que el acuerdo no daba ventaja. Salvo el pago y el acuerdo, los motivos son una estimación propia.',
'VALOR_USD: FOB en exportaciones y CIF (FOB más flete y seguro) en importaciones. FOB_USD: valor FOB en ambos casos.',
'KILO_NETO: peso neto en kilos, como figura en la DNIT; puede haber errores de carga. ARANCEL_PAGADO_GS: derecho aduanero en guaraníes.',
'ITEMS: cantidad de ítems de despacho sumados en la fila (un despacho puede tener varios ítems).',
'',
'DATOS CON MÁS DETALLE',
'Versión completa por año: https://github.com/silvia-mov/dnit-datos-anuales',
'Despachos originales: https://datosabiertos.aduana.gov.py',
'Código y explicación: https://github.com/silvia-mov/comercio-exterior-paraguay-acuerdos']
if 'ARANCEL_NOV_2022_ESTIMADO_GS' in g:
    i=[k for k,x in enumerate(n) if x.startswith('KILO_NETO')][0]+1
    n[i:i]=['Noviembre de 2022: la DNIT publicó el arancel en 0 en todas las importaciones de ese mes, y ARANCEL_PAGADO_GS lo deja así. ARANCEL_NOV_2022_ESTIMADO_GS es una estimación propia de lo que falta, no un dato de la DNIT (sale de la columna OTROS, donde quedó sumado). Arancel del año = la suma de las dos columnas. Probado con octubre de 2022: el total difiere 0,2 %; en una fila suelta puede fallar. SITUACION_ARANCEL ya tiene en cuenta esta estimación.']
with pd.ExcelWriter(W+f'comp/DNIT_{Y}_compacto.xlsx',engine='xlsxwriter') as w:
    b=w.book;b.formats[0].set_font_name('Calibri');b.formats[0].set_font_size(10);F=lambda **k:b.add_format({'font_name':'Calibri','font_size':10,**k})
    H=F(bold=True,bg_color='#DCE6E7');N=F(num_format='#,##0');T=F();W=F(text_wrap=True,valign='top');TI=F(bold=True,font_color='#3C6E71')
    g.to_excel(w,sheet_name='Datos',index=False,header=False,startrow=1);h=w.sheets['Datos']
    for c,x in enumerate(g.columns):
        h.write(0,c,x,H);num=c>=13;h.set_column(c,c,45 if x.startswith('DESC') else 28 if x.startswith(('PAIS','ACUER','SITU')) else 17 if num else 12,N if num else T)
    h.freeze_panes(1,3);h.autofilter(0,0,len(g),len(g.columns)-1)
    o=b.add_worksheet('Notas');o.set_column(0,0,130,W);o.hide_gridlines(2)
    for i,l in enumerate(n): o.write(i,0,l,TI if i==0 or (l.isupper()) else W)
