# Versiones

## v1.2.0 (30 de diciembre de 2026)

Incluye también todo lo que sigue hasta el 10 de diciembre de 2026 (cambios posteriores a la v1.1.0).

- **Aclaración sobre los destinos del BCP** en "destino en la aduana y destino final": son preliminares durante dos años. Comparadas dos versiones de 2025
  (enero y noviembre de 2026), el total sin electricidad es el mismo y Argentina baja USD 177 millones, que pasan a otros países.
- **Página de aduana**, cifras de los textos comparadas con los datos: la diferencia con el BCP en Turismo de Compras se informa desde 2011 (de 1% a 8,5%);
  antes empezaba en 2012 (de 1% a 7,4%).
- **Cifras de los textos de la página principal, comparadas una por una con los datos.** En "destino en la aduana y destino final" (2025), lo que la
  aduana anota hacia Argentina es USD 540 millones de harina de soja, 470 de aceite y 237 de maíz (decía 504, 437 y 218): faltaban los despachos en que la DNIT escribe
  "AR - ARGENTINA" en lugar de "ARGENTINA". Los combustibles no explican esa diferencia: son de origen extranjero y no entran en las cifras de la página.
  También: toneladas con acuerdo en 2011, 48% (decía 49%); DNIT frente al BCP, de 95% a 101% (decía 94%); Perú, de 18% a 41% (decía 35%). Los gráficos y los
  archivos de datos no cambian: ya agrupaban por código de país.
- **Excel anuales de la DNIT (2004–2026) con columnas limpias**, en el repositorio dnit-datos-anuales: nombres sin espacios e iguales en todos
  los años (`FOB_USD`, `PAIS_PROC_DESTINO`, `IMPONIBLE_GS`...), país con una sola forma (código de 2 letras + nombre; la DNIT escribió algunos
  de dos maneras, como «COLOMBIA» y «CO - COLOMBIA»), columna `NCM_8` y hoja nueva «Columnas» con el nombre original de cada una. Ningún valor
  cambió. Programa nuevo: `python/limpiar_dnit_anual.py` (lo usa `python/dnit_raw_por_anio.py`). Los programas que leen esos Excel
  siguen funcionando con una lectura compatible (`leer_dnit_anual`). Las cifras de la página no cambian: ya se agrupaban por código de país.

## 24 de diciembre de 2026

- **2026 llega a noviembre** (antes, a septiembre) en los gráficos, la comparación entre fuentes, los Excel y el buscador. De enero a noviembre,
  USD 6.688 millones de los 10.790 exportados declararon un acuerdo (62,0%). El dato del BCP de 2026 sale ahora de su Serie detallada
  (https://www.bcp.gov.py/serie-detallada1), pasada al formato del SICEX con `python/bcp_serie_detallada.py`; el BCP corrigió algunos meses y
  destinos (ver `datos_bcp/LEEME.md`). El Régimen de Turismo del BCP también llega a noviembre: USD 3.751 millones, 20,2% de lo importado.
- **Corrección en 2026**: la cifra de enero a septiembre (61,6%) contaba como "con acuerdo" USD 13 millones declarados con un acuerdo que no corresponde al
  destino. Con la regla que ya se usaba en los demás años era 61,5%. La tabla por socio deja de incluir países sin acuerdo (por ejemplo, India o Belice).
- **Destinos de 2016 y 2017** en `concentracion.csv`: 142 y 144 países (decía 141 y 143), porque Sudán se contaba junto con "sin dato".
  Los demás totales de 2011 a 2025 no cambian. `python/resumen_desde_publicado.py` permite actualizar solo el año en curso.
- **Remesa expresa de hasta USD 100 (IRE2)**: la tabla de tributos por régimen decía "libre de tributos". Está libre solo del arancel; el IVA se paga
  desde el 14/09/2015 (Resoluciones DNA 515/2015 y 1057/2019, guardadas en `normas/`). No cambia ninguna cifra: los datos abiertos no traen
  estas operaciones.
- **Columnas OTROS y RENTA**: conseguida la copia oficial del Decreto 332/2018 (0,4%). El 0,6% de RENTA hasta septiembre de 2018 coincide con el
  anticipo de renta del Régimen de Turismo (Decreto 6406/2005), que ese decreto derogó. Tabla nueva, mes por mes desde 1997, con las tasas de
  RENTA y del IVA reducido (`regimenes_tributos/iva_reducido_por_mes.csv` y `.xlsx`), comparadas con cada decreto en `regimenes_tributos/LEEME.md`.
  Once decretos guardados en `normas/`. No cambia ninguna cifra publicada. En los datos el cambio ocurre el 8 de octubre de 2018, una semana
  después de la vigencia del decreto (`regimenes_tributos/octubre_2018_por_dia.csv` y `.xlsx`).
- **Valores referenciales de la aduana**: conseguidas las listas de las Resoluciones DNA 722/2009, 323/2016 y 1474/2019. En 2025, el 91,7% de los
  7.039 ítems que pagaron más que la tasa normal coincide con el valor de la lista (`regimenes_tributos/valores_referenciales_2025.csv` y `.xlsx`).
  Antes era una lectura sin la lista oficial. También se guardaron la RG DNIT 14/2024 (aprovisionamiento a bordo) y la Ley 1685/2001 (vehículos, Gaceta Oficial).

## 23 de diciembre de 2026

- **Arancel de noviembre de 2022**: el archivo de la DNIT trae la columna DERECHO en 0 en los 96.387 ítems de importación de
  ese mes, y el monto quedó en OTROS (comprobado contra el original de la DNIT). Se estima aparte con
  `python/arancel_nov_2022.py`, sin modificar los datos de la DNIT. Cambia solo 2022: arancel pagado, de USD 360 a 397 millones;
  ahorro estimado por los acuerdos, de USD 314 a 349 millones; importaciones con ventaja potencial, de 20,4% a 20,5%.
  En los Excel de 2022 (con tablas dinámicas y completo de importaciones) se agrega la columna ARANCEL_NOV_2022_ESTIMADO_GS y se
  corrige el motivo del arancel en las filas que figuraban sin pago (`python/dnit_raw_por_anio.py`). El dato de la DNIT queda igual.
- **Excel de 2004 a 2026** (con tablas dinámicas y completos de importaciones): el motivo del arancel y el tipo de IVA se clasifican ítem por ítem
  antes de sumar. Antes cada fila juntaba varios ítems y quedaba con una sola etiqueta. En 2025, "Pagó arancel" pasa de USD 7.394 a 7.090 millones
  y "Sin IVA" de 2.595 a 3.245 (valor imponible). Los totales, los países, los productos y los acuerdos no cambian en ningún año.
  En las Notas, el ejemplo de los celulares de 2023 queda en valor CIF (3.095 y 1.722): algunos Excel daban el FOB (3.034 y 1.687).
- **Turismo de Compras**: la serie 2011 a 2026 se cuenta ítem por ítem y en FOB. Antes usaba filas agrupadas, que juntaban compras con y sin IVA reducido,
  y valores CIF. En 2025 pasa de USD 3.603 a 3.167 millones (BCP: 3.154) y de 20,0% a 18,9% de lo importado. Los celulares de 2025 con IVA reducido
  pasan de 98% a 76%. Cambian los nombres de las columnas del CSV (`python/turismo_compras_serie.py`).
- **Aranceles de más de 35% del valor declarado**: revisados de 1997 a noviembre de 2026 (`regimenes_tributos/arancel_alto.py`, CSV y Excel por año).
  Casi todos son ropa, calzado y pelotas de origen asiático y coinciden con el uso de valores referenciales; la lista oficial de valores se consiguió el 24 de diciembre.
  No cambia ningún dato publicado.
- Excel nuevo por año, 2004–2026, con tablas dinámicas ya armadas (por acuerdo, por país, a 6 y a 8 dígitos):
  `docs/descargas/compacto/`, primer botón en la página de aduana. Programas en `python/compacto/`.
- Despachos de la DNIT sin país: figuraban como Sudán (o Sudán como "sin dato") porque los dos usaban el código SD.
  Ahora "sin dato de país" es S/D. Los totales no cambian. El mayor monto es de importaciones de 2011 (USD 7,4 millones).
- Buscador por país y dos Excel (exportaciones por país y utilización por socio): se rehicieron con los mismos datos
  que los CSV; no tenían la corrección de los acuerdos que no corresponden al destino.
- **Normas**: `NORMAS_A_BUSCAR.md` separa lo que falta de lo ya conseguido. Se agregan las resoluciones DNA 448/2014,
  136/2018, 550/2022, 908/2022 y la parte II de la 1252/2020. La norma de la remesa expresa de importación (IRE1 a
  IRE3) es la 448/2014; la 136/2018, que se citaba antes, es de exportación.
- **Tributos por régimen**: la columna OTROS de las importaciones coincide con el anticipo del IRE de 0,4% (prueba con los
  12 meses de 2025). Antes decía que se pagaban los dos por separado. Es lectura de este proyecto; la DNIT no define la columna.
  La hoja de control se rehízo ítem por ítem: antes usaba filas agrupadas, que mezclaban tasas (OTROS pasa de 90,6% a 77,8%
  del valor importado que lo pagó, y RENTA fuera de Turismo de Compras de 4,2% a 0,8%).
- **OTROS y RENTA desde 1997**: hoja nueva `OTROS_y_RENTA_por_periodo` y `regimenes_tributos/otros_por_periodo.csv`. El 0,4% en OTROS
  aparece recién en octubre de 2018; hasta octubre de 2023 lleva además un monto chico por despacho; antes la columna era otra cosa.
- **Canon informático**: se agrega la escala general (Res. DNA 549/2014), que también alcanza a las exportaciones. Antes decía
  que la exportación general no pagaba.
- **Normas nuevas** en `normas/`: Res. DNA 525/2006, 549/2014, 131/2017 y 285/2017, Leyes 90/1969 y 91/1969, y RG DNIT 30/2025.
  Zonas francas pasa de "suspendido" a "exento" (Ley 523/1995). Se avisa que dos archivos de la release traen otra ley (F07 y F31).
- **VUE**: certificados de origen de noviembre de 2026 (USD 801,7 millones) en `datos_vue/2026/` y en `VUE_2026.xlsx`.
  Los gráficos siguen en septiembre, el último mes del BCP.
- Otros seis Excel con el mismo atraso, rehechos desde su CSV: comercio por acuerdo, concentración, toneladas por año,
  utilización por año y productos a 4 y a 8 dígitos. Las columnas HHI y de cantidad de productos quedan como número.
- Textos: "con acuerdo" es lo que declara el despacho (antes decía "usó efectivamente la preferencia"; el
  portal de la DNIT no define esa columna; se agregó al glosario lo que Aduanas respondió en 2023). En las Notas de `DNIT_<año>.xlsx`, el país de las importaciones es el de
  procedencia (decía origen). "Sin acuerdo" ya no se explica como "se pagó el arancel general": en 2025, el 47% del
  valor importado sin acuerdo no pagó arancel (contado ítem por ítem). España ya no figura como "ESPA A". En toda la página, "usar un acuerdo"
  es declararlo en el despacho, y se aclara qué columnas calcula este proyecto y no vienen de la DNIT.
  README: exportaciones con acuerdo de 2021, USD 5.289 M (decía 5.299, sin la corrección de noviembre). Los demás números no cambian.

## 10 de diciembre de 2026

- Excel anuales completos de la DNIT (dnit-datos-anuales) desde 2004 (antes 2011). Comparados con el BCP, las
  importaciones coinciden (98–101%) y las exportaciones quedan entre 85% y 97% (nota en cada archivo); antes de
  2004 los datos abiertos están incompletos. El selector de año de la página de aduana llega a 2004 (solo «DNIT completo»).
- Recuadro nuevo «¿Cuántas empresas exportan y cuántas siguen?» con la Exporter Dynamics Database del Banco Mundial
  (`python/edd_exportadores.py`, gráfico de Datawrapper 2i68P, datos en CSV y Excel).
- Página de aduana y Excel anuales (dnit-datos-anuales): datos de la DNIT hasta noviembre de 2026. La página
  principal sigue hasta septiembre de 2026 para poder compararla con el BCP.
- `python/importaciones_ventaja.py`: los meses del año incompleto salen de la nota del Excel anual (antes se
  tomaban del CSV anterior y quedaban desactualizados).
- Colores: gráficos y tabla de uso por socio con la paleta nueva (sin violeta).

## 20 de noviembre de 2026

- Página de aduana: Turismo de Compras completo (anticipo IRE 1%, reemplaza al Decreto 1931/2019); 98% de los
  celulares en 2025 (antes decía 92%, con datos previos a la regeneración); ejemplo de celulares 2023 actualizado
  (3.100 / 1.722 / 1.729); lista de 4 pasos; fecha de corte; glosario de regímenes; gráficos de IVA reducido 2011–2026
  y del doble conteo (`python/turismo_compras_serie.py`, `docs/figuras_turismo.py`).
- Página: "participación del comercio con acuerdo" (no es la tasa de utilización de preferencias de los estudios,
  que divide por el comercio elegible); comparación contra las exportaciones registradas del BCP (sin reexportaciones).
- Importaciones con **ventaja arancelaria potencial** (`python/importaciones_ventaja.py`): sin AEC 0% ni productos que,
  importados sin acuerdo ese año, casi no pagaron arancel. Gráfico nuevo 2011–2025.
- AEC de la versión de la NCM vigente cada año (`config/aec_por_anio.csv.gz`, 63 versiones de SAREM).
- 2026 hasta septiembre en toda la página; títulos con el último año completo (2025).
- Gráfico por acuerdo con puntos (escala logarítmica); enlaces a los datos de cada gráfico; cruce de las 5 fuentes.
- Etiquetas de acuerdo mal cargadas en la DNIT (SIN ACURDO, SINACUERDO, SIN MARCA, ML, N) pasan a "sin acuerdo";
  ALADICUBA pasa a "Cuba (ALADI)". Montos menores a USD 1 millón.
- Las tablas dinámicas de los Excel se quitaron (cada usuario la arma).

## v1.1.0 (3 de diciembre de 2026)

- **Arancel Nacional Vigente frente al AEC** (`arancel_nacional/`): el ANV de Paraguay a octubre de
  2025 pasado de PDF a Excel, con la diferencia ANV − AEC, la explicación de cada lista, la historia
  de BK, BIT y LNE (2018–2026) y el Régimen de Materias Primas.

- **Excel por año para descargar** (`docs/descargas/`, `python/excel_descargas.py`): DNIT resumida por
  producto, país y acuerdo; BCP mensual; VUE con los 12 meses unidos. Calibri 10, hoja de tabla
  dinámica ya armada y hoja de notas. Los Excel de resultados también traen tabla dinámica.

- **Cruce de cuatro fuentes desde 2011** (`python/cruzar_fuentes.py`): DNIT, VUE, BCP (SICEX) y
  datos espejo de UN Comtrade; tasa de utilización anual y por país socio. Gráficos en
  `docs/figuras_cruce.py`.
- **Página web**: tasa de utilización 2011–2026, por país socio, cuatro fuentes y botones para
  descargar los resultados en Excel y CSV (`docs/datos/`, generados con `docs/datos_web.py`).
- **Productos que más usan los acuerdos** (`python/resumen_productos.py`, `python/productos_acuerdos.py`):
  por producto (4 y 8 dígitos de la NCM) y año, total, parte con acuerdo y acuerdo principal, 2011–2026;
  gráficos (`docs/figuras_productos.py`) y buscador por producto en la página.
- **Buscador "Consultá un dato"** en la página: por país y año, en lenguaje simple.
- **Gráficos por acuerdo de cada año 2011–2026** con selector de años en la página, y títulos con la conclusión.
- **Datos del BCP** (`datos_bcp/`): exportaciones mensuales 2011–2026 a 8 dígitos de la NCM, con
  lector `python/leer_bcp.py`.
- **Descarga de UN Comtrade** (`python/descargar_comtrade.py`): datos de Paraguay por mes y datos
  espejo (`--espejo`). Necesita una clave de UN Comtrade.

## v1.0.0 (noviembre de 2026)

Primera versión del código para medir el comercio exterior de Paraguay según el acuerdo
comercial usado, con los datos abiertos de la DNIT, y para compararlo con los certificados de
origen de la VUE.

### Qué incluye

| Programa | Para qué sirve | Cómo se usa |
|---|---|---|
| `python/descargar_dnit.py` | Baja los archivos mensuales "Nivel Item" de la DNIT (desde 1997) a `datos_dnit/<año>/`. Si el portal de la DNIT no responde, los baja del respaldo en las releases de este repositorio. Si un mes ya está, lo salta. | `python python/descargar_dnit.py --anios 2021` |
| `python/procesar_despachos.py` | Procesa los despachos y arma el reporte en Excel: **Totales por año** (con acuerdo, sin acuerdo, total y %), **Por acuerdo**, **Detalle** (columnas a elección) y **Control** (lo que se excluyó y por qué). | `python python/procesar_despachos.py datos_dnit --anios 2021` |
| `R/procesar_despachos.R` | Lo mismo que el anterior, en R / RStudio. Da exactamente los mismos resultados (verificado con los 12 meses de 2021). | `Rscript R/procesar_despachos.R datos_dnit --anios 2021` |
| `python/leer_vue.py` | Junta en una sola tabla los archivos mensuales de la VUE (`datos_vue/`), que vienen en cinco formatos distintos aunque todos se llamen `.xls`. | `python python/leer_vue.py` |
| `python/convertir_vue.py` | Deja al lado de cada archivo de la VUE con formato raro una copia `_convertido.xlsx` que abre en Excel sin avisos. No modifica los originales. | `python python/convertir_vue.py` |
| `python/cruzar_dnit_vue.py` | Compara, por año, país y partida, el FOB de los certificados de origen (VUE) con las exportaciones de la DNIT (total, con y sin acuerdo). | `python python/cruzar_dnit_vue.py --anios 2020-2021` |
| `docs/figuras.py` | Arma el gráfico del README a partir del reporte. | `python docs/figuras.py` |

### Configuración (se edita en Excel, sin programar)

| Archivo | Qué define |
|---|---|
| `config/regimenes.csv` | Qué regímenes aduaneros se cuentan: los **definitivos** según la tabla oficial de la DNIT (83 códigos). |
| `config/acuerdos.csv` | Cómo se agrupa cada nombre de acuerdo de la DNIT y si cuenta como *con acuerdo* o *sin acuerdo*. |
| `config/columnas.csv` | Qué columnas lleva la hoja *Detalle* (SI / NO). Por defecto, el valor en dólares (FOB en exportaciones, CIF en importaciones). |
| `config/paises_vue.csv` | Equivalencia entre los nombres de países de la VUE y el código de país de la DNIT. |

### Decisiones metodológicas principales

Todas están explicadas en el [Glosario](docs/GLOSARIO.md):

- Se cuentan solo los regímenes **definitivos** de la tabla de regímenes de la DNIT.
- Se excluyen **EFC1** (exportación complementaria) e **IFC1** (importación de fracciones
  complementarias), porque repiten el valor de un despacho principal ya contado.
- **Con acuerdo** = acuerdos preferenciales + MERCOSUR (ACE 18). **OMC**, **Sin acuerdo** y
  **Sin dato de acuerdo** se muestran por separado.
- **Valor**: FOB en exportaciones y CIF en importaciones.
- En exportaciones, solo mercadería de **origen paraguayo**.
- Los datos de la VUE se conservan **sin modificar**, como piden las condiciones de
  reutilización del Ministerio de Industria y Comercio.

### Datos

- **DNIT**: los archivos mensuales están en las releases `datos-AAAA` de este repositorio (copia de
  respaldo) y en el portal de Datos Abiertos de la DNIT.
- **VUE**: carpeta `datos_vue/` (2011 a octubre de 2026), con su `LEEME.md`.

### Requisitos

- Python 3.10 o posterior: `pip install -r python/requirements.txt`
- R 4.x (opcional): paquetes `data.table`, `jsonlite`, `writexl` y `readxl` (el script los instala si faltan).
