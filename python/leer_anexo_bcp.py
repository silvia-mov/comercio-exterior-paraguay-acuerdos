"""Importaciones bajo el Régimen de Turismo según el Anexo Estadístico del BCP (Cuadro 52a), por año.

Uso (desde la raíz del repositorio):
    python python/leer_anexo_bcp.py "Anexo_Estadístico_del_Informe_Económico_13_11_2026_.xlsx"

El cuadro trae, por mes, tres columnas: importación registrada, importación bajo el Régimen de Turismo e
importación para consumo (miles de USD FOB). Escribe docs/datos/turismo_bcp_por_anio.csv.

Si el Excel de importaciones de la «Serie detallada» del BCP (https://www.bcp.gov.py/serie-detallada1) tiene más meses
que el Anexo, se puede actualizar solo ese año con sus hojas «Total» y «Régimen de turismo» (mismos datos, en USD):
    python python/leer_anexo_bcp.py --serie-detallada "Imp_Partida_Pais_-Ene-Nov_2026.xlsb"
"""
import datetime
import re
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent


def main(ruta):
    wb = openpyxl.load_workbook(ruta, read_only=True)
    filas = list(wb["Cuadro 52a"].iter_rows(values_only=True))
    fechas = next(r for r in filas if sum(isinstance(c, datetime.datetime) for c in r) > 5)
    total = next(r for r in filas if r[0] and str(r[0]).strip() == "Total")
    acc = defaultdict(lambda: [0.0, 0.0, 0])
    for j, f in enumerate(fechas):
        if isinstance(f, datetime.datetime) and isinstance(total[j], (int, float)):
            acc[f.year][0] += total[j]
            acc[f.year][1] += total[j + 1] or 0
            acc[f.year][2] += 1
    d = pd.DataFrame([{"AÑO": a, "MESES": v[2], "IMPORTACION_REGISTRADA_USD": v[0] * 1e3, "REGIMEN_TURISMO_USD": v[1] * 1e3,
                       "PCT_REGIMEN_TURISMO": 100 * v[1] / v[0]} for a, v in sorted(acc.items())])
    d.to_csv(RAIZ / "docs" / "datos" / "turismo_bcp_por_anio.csv", index=False, encoding="utf-8-sig")
    print(d.tail(4).to_string(index=False))


def serie_detallada(ruta):
    from pyxlsb import open_workbook
    salida = RAIZ / "docs" / "datos" / "turismo_bcp_por_anio.csv"
    totales = {}
    for hoja in ("Total", "Régimen de turismo"):
        with open_workbook(ruta).get_sheet(hoja) as s:
            suma, titulo = [0.0] * 12, ""
            for fila in s.rows(sparse=True):
                v = {c.c: c.v for c in fila if c.v is not None}
                a = str(v.get(0, "")).strip()
                titulo += " " + " ".join(str(x) for x in v.values()) if fila and fila[0].r < 5 else ""
                # Columnas D en adelante, 4 por mes: kilo neto, FOB, flete y seguro. La fila «Total» es del BCP.
                if re.match(r"\d{4}\.", a):
                    suma = [x + float(v.get(4 + 4 * m) or 0) for m, x in enumerate(suma)]
                elif a.lower() == "total":
                    total = [float(v.get(4 + 4 * m) or 0) for m in range(12)]
                    break
        assert all(abs(x - y) < 1 for x, y in zip(suma, total)), f"{hoja}: las filas no suman el total del BCP"
        totales[hoja] = total      # los meses y, en la primera columna que sigue al último mes, el total del año
    anio = int(re.search(r"\b(20\d\d)\b", titulo).group(1))
    imp, tur = totales["Total"], totales["Régimen de turismo"]
    n = next(i for i in range(1, 12) if abs(sum(imp[:i]) - imp[i]) < 1)
    fila = {"AÑO": anio, "MESES": n, "IMPORTACION_REGISTRADA_USD": sum(imp[:n]), "REGIMEN_TURISMO_USD": sum(tur[:n]),
            "PCT_REGIMEN_TURISMO": 100 * sum(tur[:n]) / sum(imp[:n])}
    d = pd.read_csv(salida, encoding="utf-8-sig", float_precision="round_trip")
    vieja = d[d["AÑO"] == anio]
    if len(vieja) and vieja["MESES"].iloc[0] < n:      # control: los meses que ya estaban suman lo mismo
        m = int(vieja["MESES"].iloc[0])
        print(f"{anio}, enero a mes {m}: antes USD {vieja['IMPORTACION_REGISTRADA_USD'].iloc[0]:,.0f} y turismo "
              f"{vieja['REGIMEN_TURISMO_USD'].iloc[0]:,.0f}; ahora {sum(imp[:m]):,.0f} y {sum(tur[:m]):,.0f}")
    d = pd.concat([d[d["AÑO"] != anio], pd.DataFrame([fila])]).sort_values("AÑO")
    d.to_csv(salida, index=False, encoding="utf-8-sig")
    print(d.tail(3).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1] == "--serie-detallada":
        serie_detallada(sys.argv[2])
    else:
        main(sys.argv[1])
