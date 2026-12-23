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
- Importación a consumo: se pagan arancel, IVA, ISC, 0,5 % de servicio de valoración y 0,4 % de
  anticipo de IRE (solo contribuyentes del régimen general). Ese 0,4 % aparece en la columna "Otros":
  no son dos cobros. La columna "Anticipo de renta" trae el 1 % de Turismo de Compras.
- Suspensivos (maquila, depósito, zona franca, leasing): no pagan tributos. La admisión temporaria
  (IT04, IT14) paga el servicio de valoración y, en algunos ítems, una parte del arancel.
- Exportación: no paga, salvo cerca de 0,25 % sobre la carne bovina y el 0,5 % del Impuesto de
  Zona Franca en ZF2E (ambos en "Otros").

**Normas:** todas las citas sin asterisco se leyeron en el texto. Código Aduanero (Ley 2422/04,
publicado en el digesto aduanero de la DNIT): regímenes, exenciones y tasa de valoración del 0,5 %
(arts. 263 y 393). IVA, ISC y anticipo de IRE: Ley 6380/19 y Decretos 3107, 3109 y 3182 de 2019.
Maquila: Ley 7547/25. Una norma con asterisco (*) no se leyó para armar esta
tabla. Varias ya se consiguieron (carpeta `normas/` y release `normas_aduanas`) y falta revisar la cita.
Las que siguen sin aparecer están en `normas_faltantes.csv`.

**Qué hay en "Otros" (OTROS) en la importación:** la DNIT no lo explica. Con los 12 meses de 2025, ítem por
ítem, el 98,5 % de los que tienen OTROS coincide con el 0,4 % del Decreto 3182/2019, art. 87 (89,6 % del monto).
Otro 8,1 % del monto incluye 0,75 %, igual al IVA de Turismo de Compras en compras a intermediarias (Decreto
2063/2024, art. 11), con la columna IVA en 0. Queda sin explicar el 1,7 % del monto. La coincidencia es un cálculo;
que OTROS sea eso es lectura de este proyecto. Detalle: hoja *OTROS_y_RENTA_2025* de
`Cobros_y_regimenes_especiales.xlsx`.

La columna no significó lo mismo todos los años (1997 a noviembre de 2026, hoja *OTROS_y_RENTA_por_periodo*):

| Período | OTROS en la importación |
|---|---|
| 1997 a septiembre de 2018 | Montos en general chicos y variables; desde 1999 la tasa más común es 0,01 % de la base. De 2001 a 2003 suman bastante más. No es el 0,4 %; no identificamos qué cobro es |
| Octubre de 2018 a octubre de 2023 | 0,4 % más un monto chico por despacho (mediana de 24.000 a 30.000 guaraníes) |
| Noviembre de 2022 | Igual, más el arancel del mes, que la DNIT publicó en 0 en su columna (`python/arancel_nov_2022.py`) |
| Noviembre de 2023 en adelante | 0,4 %, en el 94 % de los ítems al principio y más del 98 % desde 2024 |

El 0,4 % aparece el mismo mes en que lo creó el Decreto 332/2018 (vigente desde el 1 de octubre de 2018, leído en un sitio
privado; falta la copia oficial). El Decreto 3182/2019 lo mantuvo. El monto chico desaparece en noviembre de 2023, cuando
dejó de exigirse la legalización consular de los documentos de carga (Ley 7196/2023); podría ser ese arancel, pero no
encontramos una norma que lo diga. RENTA también cambió: 0,6 % de 2006 a septiembre de 2018, casi vacía hasta agosto de 2024
y 1 % desde septiembre de 2024 (Turismo de Compras).

## Cobros y regímenes especiales (por ley)

`Cobros_y_regimenes_especiales.xlsx`: 45 cobros, regímenes que los bajan o eximen y listas del arancel, con la norma,
la tasa y el artículo de donde sale. Verde: tasa leída en la norma. Crema: tasa observada en lo que cobró la DNIT en
2025, sin norma leída todavía. El servicio de valoración (0,5 %) sale del Código Aduanero, arts. 263 y 393 a); el
cobro sobre la carne (hasta 0,25 % por tonelada), de la Ley 808/1996, art. 14 c), y la Res. CIEFA 3/2021 lo fija en 0,25 % desde 2022 (textos en `normas/`). Hoja *Control_DNIT_2025*: la tasa
que se ve en los datos para cada cobro. Las tasas del ISC son las máximas de la ley (la de cada producto la fija el
Decreto 3109/2019); el tributo único de maquila (1 %) se paga como impuesto interno y no figura en los despachos.

```bash
python python/descargar_dnit.py --anios 2025    # baja los 12 meses a datos_dnit/2025
python regimenes_tributos/completar_cobros.py   # lee cobros_original.xlsx y los datos DNIT 2025
```
