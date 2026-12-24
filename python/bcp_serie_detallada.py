"""
Pasa el Excel de exportaciones de la «Serie detallada» del BCP al formato del SICEX que usa este repositorio.

El BCP publica en https://www.bcp.gov.py/serie-detallada1 un Excel por año, «Exp. Partida País» (exportaciones
totales por partida arancelaria y país, por mes). Trae los mismos datos que el SICEX, con el código nacional de
11 dígitos en lugar de la NCM de 8.

Uso (desde la raíz del repositorio):
    python python/bcp_serie_detallada.py "Exp_Partida_País_-_Ene-Nov_2026.xlsx"
    -> datos_bcp/<año>/BCP_DATOS_MENSUALES_<año>_A_8D.csv y .xlsx (reemplaza los que haya de ese año)

Qué hace:
  - Suma los códigos nacionales que comparten la misma NCM de 8 dígitos y el mismo país.
  - Lee solo el cuadro principal de la hoja «Total», hasta su fila «Total», que ya incluye la electricidad. Debajo
    el BCP repite la electricidad en un segundo cuadro: sumarlo la contaría dos veces.
  - Usa las descripciones que el SICEX ya tenía para cada código; si el código es nuevo, la del Excel.
  - Controla que cada mes, en kilos y en dólares, sume lo mismo que la fila «Total» del BCP.
"""
import csv
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from csv_a_excel import convertir  # noqa: E402
from leer_bcp import MESES  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


def descripciones():
    """Texto «0101.29.00 - Caballos...» de cada código, del archivo más reciente que lo tenga."""
    d = {}
    for ruta in sorted((RAIZ / "datos_bcp").glob("*/BCP_DATOS_MENSUALES_*_A_8D.csv")):
        with open(ruta, encoding="utf-8", newline="") as f:
            for r in csv.reader(f, delimiter="\t"):
                if re.match(r"\d{4}\.\d\d\.\d\d - ", r[0]):
                    d[r[0][:10]] = r[0]
    return d


def numero(v):
    v = round(float(v or 0), 2)
    return str(int(v)) if v == int(v) else str(v)


def main(ruta):
    filas = list(openpyxl.load_workbook(ruta, read_only=True, data_only=True)["Total"].iter_rows(values_only=True))
    titulo = " ".join(str(c) for r in filas[:6] for c in r if c)
    anio = int(re.search(r"\b(20\d\d)\b", titulo).group(1))
    cab = next(i for i, r in enumerate(filas) if r[1] == "Destino")
    fin = next(i for i, r in enumerate(filas) if str(r[0]).strip() == "Total")
    cols = {str(v).strip(): i for i, v in enumerate(filas[cab]) if v and str(v).strip().lower() in MESES}
    assert [MESES[m.lower()] for m in cols] == list(range(1, len(cols) + 1)), "faltan meses o están en otro orden"
    for i in cols.values():
        assert filas[cab + 1][i:i + 2] == ("Kilo Neto", "FOB Dólar")
    pos = [c for i in cols.values() for c in (i, i + 1)]

    nombres, datos, nuevos = descripciones(), {}, {}
    for r in filas[cab + 2:fin]:
        if not any(r):
            continue
        cod, pais = str(r[0])[:10], str(r[1]).strip()
        assert re.fullmatch(r"\d{4}\.\d\d\.\d\d", cod) and r[1], f"fila no reconocida: {r[:2]}"
        if cod not in nombres:
            nombres[cod] = nuevos[cod] = f"{cod} - {str(r[0]).split(' - ', 1)[1].strip()}"
        v = datos.setdefault((cod, pais), [0.0] * len(pos))
        for k, c in enumerate(pos):
            v[k] += float(r[c] or 0)
    total = [float(filas[fin][c] or 0) for c in pos]
    for k, t in enumerate(total):
        s = sum(v[k] for v in datos.values())
        assert abs(s - t) < 1, f"columna {k}: las filas suman {s:,.2f} y el total del BCP es {t:,.2f}"

    def con_total(v):
        return [numero(x) for x in v] + [numero(sum(v[0::2])), numero(sum(v[1::2])), ""]
    salida = RAIZ / "datos_bcp" / str(anio) / f"BCP_DATOS_MENSUALES_{anio}_A_8D.csv"
    salida.parent.mkdir(parents=True, exist_ok=True)
    with open(salida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\r\n")
        w.writerow(["Nomenclatura del Mercosur", "País"]
                   + [f"{m} - {anio}  {x}" for m in cols for x in ("Kilos Netos", "Fob Dólar")]
                   + [f"{anio} TOTAL KILOS NETOS", f"{anio} TOTAL FOB DOLAR", ""])
        for (cod, pais), v in sorted(datos.items()):
            w.writerow([nombres[cod], pais] + con_total(v))
        w.writerow(["Total", ""] + con_total(total))
    convertir(salida)
    print(f"{anio}: {len(cols)} meses, {len(datos):,} filas, FOB USD {sum(total[1::2]):,.0f}")
    print("Códigos nuevos (descripción del Excel):", list(nuevos.values()))


if __name__ == "__main__":
    main(sys.argv[1])
