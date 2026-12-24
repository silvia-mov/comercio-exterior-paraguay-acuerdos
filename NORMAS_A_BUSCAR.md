# Normas a buscar y subir

Actualizado el 24/12/2026. Lo que se consiga va en PDF a la carpeta `normas/` de este repositorio.

Lugares con normas ya guardadas: carpeta [`normas/`](normas) y release
[`normas_aduanas`](https://github.com/silvia-mov/comercio-exterior-paraguay-acuerdos/releases/tag/normas_aduanas).
La planilla completa, con las normas de los acuerdos y las históricas, es `normas/NORMATIVAS_ADUANAS_falta_actualizado.xlsx`.

Dónde buscar: Biblioteca y Archivo Central del Congreso (www.bacn.gov.py), Gaceta Oficial
(www.gacetaoficial.gov.py), portal de decretos de Presidencia (decretos.presidencia.gov.py), MIC, SILpy y el
[buscador de la DNIT](https://www.dnit.gov.py/web/portal-institucional/search), que también encuentra resoluciones de la ex DNA
anteriores a 2023. El histórico de la ex DNA (digesto.aduana.gov.py) no respondió el 18/11/2026 ni el 23/12/2026.

## Faltan

| Prioridad | Norma | Para qué | Destinaciones | Dónde se buscó |
|---|---|---|---|---|
| 1 | Qué conceptos suma la DNIT en OTROS y en RENTA | Confirmar lo que muestran los datos: OTROS coincide con el anticipo de 0,4% desde octubre de 2018 (Decreto 332/2018) y RENTA con los anticipos de Turismo de Compras: 0,6% hasta septiembre de 2018 (Decreto 6406/2005) y 1% desde septiembre de 2024 (Decreto 2063/2024). No sabemos qué cobro es OTROS antes de octubre de 2018 ni RENTA antes de noviembre de 2005 | IC04, IC09, IM04, IM05, IC20 y demás importaciones | Consulta a la DNIT (pedido de información pública) |
| 1 | Si DERECHO incluye las garantías por valores referenciales que después se devuelven | Saber si el arancel publicado es el definitivo | Importaciones de ropa | Consulta a la DNIT (pedido de información pública) |
| 2 | Listas anteriores de valores referenciales: anexo de la Resolución SET 578/2005 y Resoluciones DNA 521/2009 (la deja sin efecto la 722/2009), 526/2009 (la cita la OMC), 89/2010, 96/2015 y 151/2015 (las deja sin efecto la 323/2016) | Comparar los valores de 2004 a 2016 (`regimenes_tributos/LEEME.md`) | Importaciones de los capítulos 61 a 64 y NCM 9506.6 | El digesto de la ex DNA no respondió el 24/12/2026 y no se encontraron en el buscador de la DNIT; pedido de información pública |
| 3 | Resolución MH 1119/1998 (monto del canon informático) | Antecedente. La escala actual es la de la Res. DNA 549/2014, que la cita | Importaciones y exportaciones | No se encontró en la DNIT ni en la web abierta; pedido de información pública o Gaceta Oficial |
| 3 | Ley 608/1995 (matriculación de vehículos) | Guardar el PDF. El archivo F31 de la release normas_aduanas trae otra ley (2257/2003) | IC03 | Texto en Justia; BACN (no respondió el 24/12/2026); no se encontró en la Gaceta Oficial |
| 3 | Instructivo 04/2022 (reexportación desde depósito) | Procedimiento | EC09 | No se encontró en la DNIT |
| 3 | Norma de suministros y provisiones aéreos | Qué se paga | SPA1 | Digesto de la DNIT o DINAC |

## Ya conseguidas

| Norma | Para qué | Dónde está |
|---|---|---|
| Ley 2422/2004, Código Aduanero | Base de todos los regímenes | `normas/` y release |
| Decreto 4672/2005 (reglamento) y sus cambios: Decretos 1394/2014, 859/2023, 1952/2024 y 3465/2025 | Detalle de cada régimen | Release (F02 a F06) |
| Turismo de Compras: Decretos 2063/2024, 2167/2024 y 3237/2025, y RG DNIT 26/2025 | Identificarlo en los datos | Release (F47) |
| Régimen de Turismo anterior: Decretos 6406/2005, 6649/2016, 6827/2017 y 1931/2019, y cambios temporales del IVA: Decretos 3781/2020, 6441/2021, 6885/2022, 8048/2022, 8635/2022 y 8895/2023 | Columna RENTA hasta 2018 y tasas del IVA reducido | `normas/` |
| Decreto 332/2018 (Gaceta Oficial N° 189): anticipo de renta de 0,4% en la importación | Columna OTROS desde octubre de 2018 | `normas/` (4 páginas de la [Gaceta](https://www.gacetaoficial.gov.py/index/getDocumento/56916)) |
| Valores referenciales de prendas: Resoluciones DNA 722/2009, 323/2016, 460/2016 y 1474/2019, con sus anexos, y SET 578/2005 sin el anexo | Aranceles de más de 35% del valor declarado | `normas/` |
| Ley 1685/2001, que modifica la Ley 608/1995 (Gaceta Oficial N° 63 bis, 30/03/2001) | IC03. El art. 21 obliga a regularizar la situación fiscal del vehículo y no detalla los tributos | `normas/` |
| RG DNIT 14/2024 (aprovisionamiento a bordo) | AB01, AFC1, DAAB, ICAB | `normas/` (copia de un archivo web de la página de Aduanas; no se pudo cotejar con el original) |
| Vehículos eléctricos: Leyes 4601/2012, 5183/2014 y 6925/2022, y Decreto 11.288/2013 | Arancel 0 en autos y motos eléctricos | Release (F26) |
| Servicio de valoración (0,5%): Ley 2422/2004, arts. 263 y 393 inc. a) | Columna SERVICIO | `normas/` |
| Ley 4033/2010 (Arancel Consular) y Ley 7196/2023, que deroga una parte | Columna OTROS | Release (F08 y F09) |
| Ley 1095/1984 | Tope del arancel | `normas/`. El archivo F07 de la release trae otra ley (1095/1997, forestal) |
| Decretos del Arancel Nacional de 2022 a 2026 | Arancel por NCM | Release (F10 a F19) |
| Ley 60/1990 y Decreto 22.031/2003; Ley 7548/2025 y Decreto 5432/2026 | Inversiones | `normas/` y release (F27) |
| Ley 77/1992 (insulina y medicamentos oncológicos) y Ley 2018/2002 (vehículos y maquinaria usados) | Exoneraciones e importación de usados | Release |
| Ley 523/1995 y Decretos 15.554/1996, 19.461/2002 y 21.309/2003 | Zonas francas | `normas/` |
| Ley 1295/1998 | Leasing: IML1, IML2, ICL1, ECL1 | `normas/` y release (F30) |
| Ley 808/1996, art. 14 inc. c), y Resolución CIEFA 3/2021 | Cobro de 0,25% sobre la carne exportada | `normas/` |
| Maquila: Leyes 1064/1997 y 7547/2025, y Decretos 9585/2000 y 5714/2026 | Regímenes de maquila | `normas/` y release (F36 y F46) |
| Resolución DNA 448/2014: remesa expresa, **importación** | IRE1 a IRE3. Antecedente (la DNIT aún la lista en su página). Documentos y envíos de hasta USD 100: libres de tributos (arts. 14 y 15); de USD 100 a 1.000: pagan (art. 16) | `normas/` (copia más liviana; [original](https://www.dnit.gov.py/documents/20123/1096541/Resolucion-448-2014.pdf/313015fe-1009-8120-b758-a6eb38630651)) |
| Resolución DNA 515/2015: remesa expresa, **importación** | IRE2. Desde el 14/09/2015 los envíos de hasta USD 100 quedan libres solo del arancel; pagan IVA (arts. 3 y 6) | `normas/` |
| Resolución DNA 1057/2019: remesa expresa, **importación** | IRE1 a IRE4 (arts. 24 a 31). Es la más reciente que lista la DNIT en su [página de remesa expresa](https://www.dnit.gov.py/web/portal-institucional/remesa-expresa) y deja sin efecto la [121/2018](https://www.dnit.gov.py/documents/20123/1096541/Resolucion-121-2018.pdf/08b17f15-4535-1895-28b7-f404c8eb9722) | `normas/` |
| Resolución DNA 136/2018: remesa expresa, **exportación** | ERE1 a ERE3 | `normas/` |
| Resolución DNA 1252/2020 (OEA y OEC), partes I y II | IC19, IC20, TDA5 | `normas/` (parte II en copia más liviana; [original](https://www.dnit.gov.py/documents/20123/1083406/Resolucion-1252-2020-Parte2.pdf/cc020872-9411-0712-8f35-23d1366c30f6)) |
| Resolución DNA 550/2022 (habilitación de recintos y depósitos; no trata tributos) | IDA2, IDA3, IC09. Art. 9 derogado por la RG DNIT 30/2025 | `normas/` |
| Resolución DNA 218/2020 (despacho fraccionado) | IFC1 | `normas/` |
| Resolución DNA 242/2021 (despacho de exportación) | Exportaciones | `normas/` |
| Resolución DNA 549/2014 | Canon informático: escala general por despacho, desde el 01/01/2015 | `normas/` |
| Resoluciones DNA 198/2017 y 908/2022 | Canon informático: remesa expresa y Exportafácil | `normas/` |
| Resolución DNA 525/2006 | Canon informático en importaciones menores (USD 5): antecedente | `normas/` |
| Resolución DNA 285/2017 | Exportación menor simplificada: DSEM | `normas/` |
| Resolución DNA 131/2017 | Mantenimiento de aeronaves: IDMA, ICMA, ERMA, ECMA, IMAR. Arts. 5 a 7 derogados por la RG DNIT 30/2025 | `normas/` |
| Leyes 90/1969 y 91/1969 (Convenciones de Viena, diplomática y consular) | ID04, ID09 | `normas/` (copias de Justia, no el original firmado) |
| RG DNIT 30/2025, arts. 23 y 24 | Deroga partes de las Res. DNA 131/2017, 286/2017, 550/2022, 232/2016 y 233/2016, y abroga la 80/2020 por etapas | `normas/` |
| Códigos AFC1, DAAR y TZF1: aprovisionamiento fraccionado complementario (Instructivo GGA 06/2024), aprovisionamiento de repuestos y rancho, y traspaso dentro de zona franca | Columna SE_CUENTA | Resuelto |

Las normas que faltan, con sus destinaciones, también están en `regimenes_tributos/normas_faltantes.csv` y `.xlsx`.
