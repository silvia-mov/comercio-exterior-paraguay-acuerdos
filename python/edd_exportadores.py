"""Empresas exportadoras de Paraguay y países vecinos: Exporter Dynamics Database (EDD) del Banco Mundial.

Uso (desde la raíz del repositorio):
    python python/edd_exportadores.py

Baja de la API del Banco Mundial (fuente 30, nivel país-año) los indicadores de la EDD y escribe:
    docs/datos/edd_exportadores_paraguay.csv   Paraguay, 2007-2012, indicadores principales
    docs/datos/edd_comparacion_paises.csv      promedio 2008-2012 de Paraguay y 7 países sudamericanos
La EDD se arma con los registros de aduana empresa por empresa y no incluye el capítulo 27 (combustibles y electricidad).
Cita: Fernandes, Freund y Pierola (2016), Journal of Development Economics 119, 121-137.
"""
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "docs" / "datos"
API = "https://api.worldbank.org/v2"
PAISES = {"PRY": "Paraguay", "URY": "Uruguay", "BOL": "Bolivia", "BRA": "Brasil", "CHL": "Chile", "PER": "Perú",
          "COL": "Colombia", "ECU": "Ecuador"}
INDICADORES = {
    "A1": "Empresas exportadoras",
    "A2": "Empresas que empiezan a exportar",
    "A3": "Empresas que dejan de exportar",
    "C1": "Tasa de entrada (%)",
    "C2": "Tasa de salida (%)",
    "C3": "Nuevas que siguen al año siguiente (%)",
    "C5": "Nuevas que siguen al segundo año (%)",
    "C6": "Nuevas que siguen al tercer año (%)",
    "B2i": "Parte del valor del 1% más grande (%)",
    "B2ii": "Parte del valor del 5% más grande (%)",
    "B2iii": "Parte del valor del 25% más grande (%)",
    "A6i": "Exportación por empresa, promedio (USD)",
    "A6ii": "Exportación por empresa, mediana (USD)",
    "B3ii": "Productos por empresa, mediana",
    "B4ii": "Destinos por empresa, mediana",
}
PORCENTAJES = [c for c, n in INDICADORES.items() if n.endswith("(%)")]


def bajar():
    filas = []
    for cod in INDICADORES:
        r = requests.get(f"{API}/country/{';'.join(PAISES)}/indicator/{cod}",
                         params={"source": 30, "format": "json", "per_page": 2000}, timeout=120)
        r.raise_for_status()
        for x in r.json()[1] or []:
            if x["value"] is not None:
                filas.append((x["countryiso3code"], int(x["date"]), cod, float(x["value"])))
    g = pd.DataFrame(filas, columns=["ISO3", "Año", "Código", "Valor"])
    g.loc[g["Código"].isin(PORCENTAJES), "Valor"] *= 100
    return g


def main():
    g = bajar()
    fuente = "Banco Mundial, Exporter Dynamics Database (API, fuente 30), versión 2016; sin capítulo 27"
    p = g[g["ISO3"] == "PRY"].pivot_table(index="Año", columns="Código", values="Valor")
    p = p[[c for c in INDICADORES if c in p]].rename(columns=INDICADORES).round(1).reset_index()
    p["Fuente"] = fuente
    p.to_csv(DATOS / "edd_exportadores_paraguay.csv", index=False, encoding="utf-8-sig")
    c = g[g["Año"].between(2008, 2012) & g["Código"].isin(["A1", "C3", "C6", "B2i", "B2ii"])]
    anios = c[c["Código"] == "C3"].groupby("ISO3")["Año"].agg(lambda s: f"{s.min()}-{s.max()}")
    c = c.groupby(["ISO3", "Código"])["Valor"].mean().unstack()
    c = c.rename(columns=INDICADORES).round(1)
    c.insert(0, "País", c.index.map(PAISES))
    c["Años promediados"] = anios
    c["Fuente"] = fuente
    c = c.sort_values("Nuevas que siguen al año siguiente (%)", ascending=False).reset_index(drop=True)
    c.to_csv(DATOS / "edd_comparacion_paises.csv", index=False, encoding="utf-8-sig")
    print(p.drop(columns="Fuente").to_string(index=False))
    print(c.drop(columns="Fuente").to_string(index=False))


if __name__ == "__main__":
    main()
