# Impuestos por destinación (régimen) de la DNIT

Para cada destinación de `config/regimenes.csv`: qué impuestos se pagan (arancel, IVA, ISC,
servicio de valoración, anticipo de renta, otros), sobre qué base y con qué norma, y un control con
lo que efectivamente cobró la DNIT en 2025.

| Archivo | Qué es |
|---|---|
| `Tributos_por_regimen.xlsx` | El resultado (Calibri 10). Hojas: *Por destinación*, *Control 2025 (detalle)*, *Normas faltantes* y *Notas* |
| `normas_por_regimen.csv` | Lo que dice la norma para cada destinación. Se edita a mano |
| `normas_faltantes.csv` | Normas que no están en la biblioteca y conviene buscar |
| `otros_por_periodo.csv` / `.xlsx` | OTROS y RENTA de las importaciones por período, 1997 a 2026 (`otros_por_periodo.py`) |
| `control_2025.csv` | Suma por destinación de la base imponible y de cada impuesto (datos DNIT 2025, todos los regímenes) |
| `tributos_por_regimen.py` | El programa |

```bash
python python/descargar_dnit.py --anios 2025                                # baja los 12 meses a datos_dnit/2025
python regimenes_tributos/tributos_por_regimen.py --control --anio 2025     # rehace control_2025.csv
python regimenes_tributos/tributos_por_regimen.py --excel --anio 2025       # rehace el Excel
```

**Resultado 2025:** de las 66 destinaciones con datos, en las 66 lo cobrado coincide con la norma.
Las 27 restantes no tuvieron despachos en 2025.
- Importación a consumo: se pagan arancel, IVA, ISC, 0,5% de servicio de valoración y 0,4% de
  anticipo de IRE (solo contribuyentes del régimen general). Ese 0,4% aparece en la columna "Otros":
  no son dos cobros. La columna "Anticipo de renta" trae el 1% de Turismo de Compras.
- Suspensivos (maquila, depósito, zona franca, leasing): no pagan tributos. La admisión temporaria
  (IT04, IT14) paga el servicio de valoración y, en algunos ítems, una parte del arancel.
- Exportación: no paga, salvo cerca de 0,25% sobre la carne bovina y el 0,5% del Impuesto de
  Zona Franca en ZF2E (ambos en "Otros").

**Normas:** todas las citas sin asterisco se leyeron en el texto. Código Aduanero (Ley 2422/04,
publicado en el digesto aduanero de la DNIT): regímenes, exenciones y tasa de valoración del 0,5%
(arts. 263 y 393). IVA, ISC y anticipo de IRE: Ley 6380/19 y Decretos 3107, 3109 y 3182 de 2019.
Maquila: Ley 7547/25. Una norma con asterisco (*) no se leyó para armar esta
tabla. Varias ya se consiguieron (carpeta `normas/` y release `normas_aduanas`) y falta revisar la cita.
Las que siguen sin aparecer están en `normas_faltantes.csv`.

**Qué hay en "Otros" (OTROS) en la importación:** la DNIT no lo explica. Con los 12 meses de 2025, ítem por
ítem, el 98,5% de los que tienen OTROS coincide con el 0,4% del Decreto 3182/2019, art. 87 (89,6% del monto).
Otro 8,1% del monto incluye 0,75%, igual al IVA de Turismo de Compras en compras a intermediarias (Decreto
2063/2024, art. 11), con la columna IVA en 0. Queda sin explicar el 1,7% del monto. La coincidencia es un cálculo;
que OTROS sea eso es lectura de este proyecto. Detalle: hoja *OTROS_y_RENTA_2025* de
`Cobros_y_regimenes_especiales.xlsx`.

La columna no significó lo mismo todos los años (1997 a noviembre de 2026, hoja *OTROS_y_RENTA_por_periodo*):

| Período | OTROS en la importación |
|---|---|
| 1997 a septiembre de 2018 | Montos en general chicos y variables; desde 1999 la tasa más común es 0,01% de la base. De 2001 a 2003 suman bastante más. No es el 0,4%; no identificamos qué cobro es |
| Octubre de 2018 a octubre de 2023 | 0,4% más un monto chico por despacho (mediana de 24.000 a 30.000 guaraníes) |
| Noviembre de 2022 | Igual, más el arancel del mes, que la DNIT publicó en 0 en su columna (`python/arancel_nov_2022.py`) |
| Noviembre de 2023 en adelante | 0,4%, en el 94% de los ítems al principio y más del 98% desde 2024 |

El 0,4% aparece el mismo mes en que lo creó el Decreto 332/2018 (vigente desde el 1 de octubre de 2018, Gaceta Oficial
N° 189, copia en `normas/`). En los datos empieza una semana después: de los ítems con IVA de 10% oficializados del 1 al 7 de octubre
lo tienen 7 de 12.588, y desde el 8 de octubre 44.667 de 44.943. El 0,6% de RENTA termina en la misma fecha (`octubre_2018_por_dia.csv` y `.xlsx`).
No encontramos una explicación oficial de esa semana. El Decreto 3182/2019 mantuvo el 0,4%. El monto chico desaparece en noviembre de 2023, cuando
dejó de exigirse la legalización consular de los documentos de carga (Ley 7196/2023); podría ser ese arancel, pero no
encontramos una norma que lo diga.

## Columna RENTA e IVA reducido: qué decía la norma y qué muestran los datos

La tasa de los datos es la más común del período, sobre la base sin IVA (`iva_reducido_por_mes.csv` y `.xlsx`, mes por mes desde 1997,
programa `iva_reducido_por_mes.py`). La DNIT no define la columna RENTA ni marca las compras de este régimen: la relación entre
norma y dato es lectura de este proyecto.

**RENTA**

| Período | Norma | Datos |
|---|---|---|
| Mayo de 1999 a noviembre de 2005 | No encontramos la norma | 3,05% hasta mayo de 2005 y 2,03% de junio a noviembre de 2005 |
| Diciembre de 2005 a septiembre de 2018 | Anticipo del Impuesto a la Renta de 0,6% en el Régimen de Turismo (Decreto 6406/2005, art. 3, vigente desde noviembre de 2005; lo mantuvo el Decreto 6649/2016) | 0,6%. De 2006 a septiembre de 2018, el 98,5% de los ítems con RENTA tiene también IVA reducido |
| Octubre de 2018 a agosto de 2024 | El Decreto 332/2018, art. 9, derogó ese 0,6% desde el 1 de octubre de 2018 | Casi vacía desde noviembre de 2018. En octubre, el 0,6% está solo en los despachos oficializados hasta el día 5 |
| Septiembre de 2024 en adelante | Anticipo de 1% (Decreto 2063/2024) | 1% |

**IVA reducido.** El IVA es de 10% sobre una parte de la base; esa parte cambió varias veces:

| Período | Norma | Tasa según la norma | Datos |
|---|---|---|---|
| Noviembre de 2005 a junio de 2019 | Decreto 6406/2005, art. 3: base de 15% | 1,5% | 1,5% |
| Junio de 2019 a octubre de 2021 | Decreto 1931/2019, art. 15: base de 10%, prorrogada por el Decreto 3781/2020, que cita al 3107/2019, y luego hasta el 31/10/2021 (Decreto 5225/2021, citado en el 6441/2021) | 1% | 1% |
| Noviembre de 2021 | Sin prórroga vigente: vuelve la base de 15% | 1,5% | 1,5% |
| 9 de diciembre de 2021 a junio de 2022 | Decretos 6441/2021 y 6885/2022: base de 10% | 1% | 1% |
| Julio a octubre de 2022 | Decreto 6885/2022, art. 4: base de 15% | 1,5% | 1,5% |
| Noviembre de 2022 | Decreto 8048/2022: base de 10% | 1% | 1,06%, porque ese mes el arancel figura en 0 y la base queda más baja |
| Diciembre de 2022 a abril de 2023 | Decretos 8048/2022, 8635/2022 y 8895/2023: base de 5% | 0,5% | 0,5% |
| Mayo de 2023 a agosto de 2024 | Decreto 8895/2023, art. 2: base de 15% | 1,5% | 1,5% |
| Septiembre de 2024 en adelante | Decreto 2063/2024, art. 7: base de 12,5% | 1,25% | 1,25% |

Antes de noviembre de 2005 los datos ya muestran 1,5% (desde 1999); no leímos la norma de esos años. Los decretos están en `normas/`,
salvo el 5225/2021 y el 4643/2020 (otra prórroga), que solo vimos citados.

## Aranceles que superan el 35% del valor declarado

El arancel más alto es 35%, pero desde 2003 hay ítems donde DERECHO dividido por IMPONIBLE GS da más, a veces más de 100%.
Se revisaron todos los meses publicados de 1997 a noviembre de 2026 (`arancel_alto_por_anio.csv` y `.xlsx`, programa `arancel_alto.py`).
De 1997 a 2002 no hay ninguno. En 2025 son 7.667 ítems de más de 35% (1.669 de más de 100%), con el 1,8% del arancel del año.

**Comprobado en los datos**

- Desde 2008, entre el 95 y el 100% es ropa, textiles de hogar, calzado y pelotas (capítulos 61 a 64 y NCM 9506.6).
- En los octubres de 2010 a 2026 y en todo 2025, casi todo es de origen asiático y sin acuerdo.
- El arancel es casi el mismo por unidad en cada producto, aunque cambie el valor declarado. Ejemplo: vestidos NCM 6204.43.00, unos
  USD 0,92 por unidad en 2022 y en 2025, que con la tasa de 25% equivale a un valor de USD 3,69.
- El IVA publicado sale de ese mismo valor y no del declarado en el 89 a 99% de los casos desde 2007 (2% de tolerancia).
- En los 70 productos con más casos de 2025, los ítems declarados por encima de ese valor pagan la tasa normal en el 98,7% de los casos;
  los declarados por debajo pagan más en el 88,4%. No sabemos por qué el resto (11,6%) paga la tasa normal.

**Razón más probable (lectura de este proyecto): valores referenciales de la aduana**

La [Resolución SET 578/2005](https://www.dnit.gov.py/documents/20123/267367/Resoluci%C3%B3n+N%C2%B0+0578_05.pdf/a46f0898-6c13-03d1-1d95-6da326407bab?t=1684192195477)
fijó valores referenciales mínimos para prendas de vestir, calzados y balones deportivos de origen o procedencia asiática, y reemplazó a otras
dos de 2004. Quien declara por debajo debe dar una garantía por la diferencia de tributos. La OMC describe el mismo mecanismo
([informe de 2017, párrs. 3.21 y 3.22](https://www.wto.org/spanish/tratop_s/tpr_s/s360_s.pdf); [informe siguiente, párr. 3.17](https://www.wto.org/spanish/tratop_s/tpr_s/s463_s.pdf)):
si el importador justifica el precio en 30 días, la garantía se devuelve. Las fechas también encajan: en ropa los casos aparecen desde septiembre
de 2004 y aumentan desde noviembre de 2009. En 2016, año de la Resolución DNA 323/2016, sube el valor de 10 de 18 productos comparables.

La tasa no sería mayor: sería la misma, aplicada sobre un valor más alto que el que figura en IMPONIBLE GS.

**Otras razones, en pocos casos**

- Valor declarado de centavos por toda la carga (posible error de carga): en 2025, camisas por USD 0,04 dan más de 800.000%.
  Los ítems de más de 1.000% son 40 en 2025.
- De 2004 a 2006, cerca de la mitad no se explica así y abarca electrónica, máquinas y otros productos. No identificamos el motivo.

**Comparación con la lista oficial (2025)**

La lista vigente en los datos es la del anexo de la Resolución DNA 323/2016 (desde el 1 de julio de 2016), con los cambios de la 1474/2019.
Se tomaron los productos que tienen un solo valor en la lista (`valores_referenciales_lista.csv`) y los 7.039 ítems de 2025 que pagaron más que la
tasa normal en esos productos. En el 91,7% el arancel da el valor de la lista más el flete, el seguro y los ajustes del ítem, con hasta 2% de
diferencia. Ejemplo: vestidos NCM 6204.43.00, USD 3,60 en la lista y 3,60 según el arancel. Resultado por producto en
`valores_referenciales_2025.csv` y `.xlsx`, programa `valores_referenciales.py`.

No coinciden los demás artículos confeccionados (NCM 6307.90.90, 208 ítems) ni los suéteres de otras materias textiles (NCM 6110.90.00, 50 ítems);
no sabemos por qué. No se compararon los productos con varios valores (por ejemplo, adultos y niños) ni los abrigos de las partidas 62.01 y 62.02,
que cambiaron de código.

La Resolución DNA 722/2009, del 12 de noviembre de 2009, fijó otra lista para prendas de cualquier origen por 90 días, el mismo mes en que
aumentan los casos en los datos. Las resoluciones están en `normas/`.

**Por verificar**

- Si DERECHO incluye garantías que después se devuelven. Los datos no lo dicen. Según la Resolución 323/2016 (arts. 3 y 4), quien no está de acuerdo
  con el valor deja una garantía en efectivo por la diferencia y tiene 30 días para justificar el precio.
- Las listas anteriores: el anexo de la SET 578/2005 y las Resoluciones DNA 521/2009, 526/2009, 89/2010, 96/2015 y 151/2015.

## Cobros y regímenes especiales (por ley)

`Cobros_y_regimenes_especiales.xlsx`: 45 cobros, regímenes que los bajan o eximen y listas del arancel, con la norma,
la tasa y el artículo de donde sale. Verde: tasa leída en la norma. Crema: tasa observada en lo que cobró la DNIT en
2025, sin norma leída todavía. El servicio de valoración (0,5%) sale del Código Aduanero, arts. 263 y 393 a); el
cobro sobre la carne (hasta 0,25% por tonelada), de la Ley 808/1996, art. 14 c), y la Res. CIEFA 3/2021 lo fija en 0,25% desde 2022 (textos en `normas/`). Hoja *Control_DNIT_2025*: la tasa
que se ve en los datos para cada cobro. Las tasas del ISC son las máximas de la ley (la de cada producto la fija el
Decreto 3109/2019); el tributo único de maquila (1%) se paga como impuesto interno y no figura en los despachos.

```bash
python python/descargar_dnit.py --anios 2025    # baja los 12 meses a datos_dnit/2025
python regimenes_tributos/completar_cobros.py   # lee cobros_original.xlsx y los datos DNIT 2025
```
