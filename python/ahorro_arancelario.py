"""Ahorro arancelario estimado de las importaciones con acuerdo, y lo que se pagó por productos de origen MERCOSUR
importados sin usar el acuerdo. También: exportaciones al MERCOSUR con ventaja arancelaria potencial.

Uso (desde la raíz del repositorio):  python python/ahorro_arancelario.py
Lee salidas/dnit_anual/DNIT_<año>_{importacion,exportacion}.xlsx y config/aec_por_anio.csv.gz.
Salidas: docs/datos/ahorro_arancelario.csv y docs/datos/ahorro_productos_mercosur_sin_acuerdo.csv

Método (aproximación):
- Ahorro estimado = base imponible (USD) x tasa que pagó ese año el mismo producto (NCM 8 dígitos) importado SIN acuerdo
  (derecho / base imponible). Si ese año nadie lo importó sin acuerdo, se usa el AEC de la versión de la NCM vigente.
- Pagado sin usar el MERCOSUR = derecho aduanero (en USD) de lo importado SIN acuerdo con país de ORIGEN Argentina, Brasil
  o Uruguay. Una parte es legítima: el azúcar y el sector automotor están fuera del libre comercio del MERCOSUR, y hay
  mercadería que no cumple las reglas de origen.
- Exportaciones al MERCOSUR: Argentina, Brasil y Uruguay aplican el AEC a terceros (salvo sus excepciones nacionales);
  con ventaja potencial = el AEC del producto ese año es mayor a 0.
- 2022: el arancel de noviembre es una estimación (python/arancel_nov_2022.py), porque la DNIT lo publicó en 0.
"""
from pathlib import Path

import pandas as pd

import arancel_nov_2022


# Desde el 26/12/2026 los Excel anuales de la DNIT tienen columnas limpias (PAIS_PROC_DESTINO, FOB_USD...).
# Esta función los lee con los nombres de antes, para que este programa siga igual. El país vuelve como «CO - COLOMBIA».
_DNIT_NUEVO = {"AÑO": "ANIO", "MEDIO TRANSPORTE": "MEDIO_TRANSPORTE", "UNIDAD MEDIDA ESTADISTICA": "UNIDAD_ESTADISTICA",
               "CANTIDAD ESTADISTICA": "CANTIDAD_ESTADISTICA", "KILO NETO": "KILO_NETO", "FOB DOLAR": "FOB_USD",
               "FLETE DOLAR": "FLETE_USD", "SEGURO DOLAR": "SEGURO_USD", "IMPONIBLE DOLAR": "IMPONIBLE_USD",
               "IMPONIBLE GS": "IMPONIBLE_GS", "DERECHO": "DERECHO_GS", "ISC": "ISC_GS", "SERVICIO": "SERVICIO_GS",
               "RENTA": "RENTA_GS", "IVA": "IVA_GS", "OTROS": "OTROS_GS", "PAIS ORIGEN": "PAIS_ORIGEN",
               "PAIS PROCEDENCIA/DESTINO": "PAIS_PROC_DESTINO", "DESC CAPITULO": "DESC_CAPITULO",
               "DESC PARTIDA": "DESC_PARTIDA", "DESC POSICION": "DESC_POSICION"}
_DNIT_VIEJO = {v: k for k, v in _DNIT_NUEVO.items()}


def leer_dnit_anual(ruta, sheet_name="Datos", usecols=None, **kw):
    import pandas as pd
    kw.setdefault("engine", "calamine")
    if sheet_name is None:
        return {k: v.rename(columns=_DNIT_VIEJO) for k, v in pd.read_excel(ruta, sheet_name=None, **kw).items()}
    cab = pd.read_excel(ruta, sheet_name=sheet_name, nrows=0, engine=kw["engine"]).columns
    if "PAIS_PROC_DESTINO" not in cab:          # archivo con el formato anterior
        return pd.read_excel(ruta, sheet_name=sheet_name, usecols=usecols, **kw)
    uc = None
    if usecols is not None:
        uc = []
        for c in usecols:
            n = _DNIT_NUEVO.get(c, c)
            uc += [n] + (["COD_" + n] if n in ("PAIS_ORIGEN", "PAIS_PROC_DESTINO") else [])
    kw.pop("keep_default_na", None); kw.pop("na_values", None)
    d = pd.read_excel(ruta, sheet_name=sheet_name, usecols=uc, keep_default_na=False, na_values=[""], **kw)
    for n in ("PAIS_ORIGEN", "PAIS_PROC_DESTINO"):
        if n in d and "COD_" + n in d:
            cod = d.pop("COD_" + n).fillna("").astype(str)
            d[n] = (cod + " - " + d[n].fillna("").astype(str)).where(cod != "", d[n])
    return d.rename(columns=_DNIT_VIEJO)

RAIZ = Path(__file__).resolve().parent.parent
MERCOSUR = {"ARGENTINA", "BRASIL", "URUGUAY"}
AEC = pd.read_csv(RAIZ / "config" / "aec_por_anio.csv.gz", dtype={"NCM": str})


def pais(s):
    """Algunos años la DNIT escribe "BR - BRASIL" en lugar de "BRASIL"."""
    return s.astype(str).str.upper().str.replace(r"^[A-Z]{2} - ", "", regex=True).str.strip()


def ncm(s):
    return s.astype(str).str.replace(".", "", regex=False).str[:8]


def main():
    filas, prods = [], []
    for a in range(2011, 2027):
        ruta = RAIZ / "salidas" / "dnit_anual" / f"DNIT_{a}_importacion.xlsx"
        if not ruta.exists():
            continue
        d = leer_dnit_anual(ruta, sheet_name="Datos", engine="calamine",
                          usecols=["SE_CUENTA", "DESTINACION", "PAIS ORIGEN", "POSICION", "ACUERDO", "MOTIVO_ARANCEL",
                                   "IMPONIBLE DOLAR", "IMPONIBLE GS", "DERECHO"])
        if a == 2022:                               # la DNIT publicó en 0 el arancel de noviembre de 2022
            d["DERECHO"] = arancel_nov_2022.sumar_a(d)
        d = d[d["SE_CUENTA"] == "SI"].copy()
        d["NCM"] = ncm(d["POSICION"])
        cot = d["IMPONIBLE GS"].sum() / d["IMPONIBLE DOLAR"].sum()          # guaraníes por dólar del año
        d["DERECHO_USD"] = d["DERECHO"] / cot
        ca = d["MOTIVO_ARANCEL"].str.startswith("Con acuerdo")
        s = d[~ca].groupby("NCM")[["DERECHO", "IMPONIBLE GS"]].sum()
        tasa = (s["DERECHO"] / s["IMPONIBLE GS"]).where(s["IMPONIBLE GS"] > 0)
        aec = AEC[AEC["ANIO"] == min(a, AEC["ANIO"].max())].set_index("NCM")["AEC"] / 100
        d["TASA"] = d["NCM"].map(tasa).fillna(d["NCM"].map(aec)).fillna(0)
        ahorro = (d.loc[ca, "IMPONIBLE DOLAR"] * d.loc[ca, "TASA"]).sum()
        ms = ~ca & pais(d["PAIS ORIGEN"]).isin(MERCOSUR)
        pagado = d.loc[ms, "DERECHO_USD"].sum()
        g = d[ms].groupby("NCM").agg(IMPORTADO_USD=("IMPONIBLE DOLAR", "sum"), DERECHO_USD=("DERECHO_USD", "sum"))
        g = g[g["DERECHO_USD"] > 0].reset_index().assign(AÑO=a)
        prods.append(g)
        # exportaciones al MERCOSUR
        e = leer_dnit_anual(RAIZ / "salidas" / "dnit_anual" / f"DNIT_{a}_exportacion.xlsx", sheet_name="Datos", engine="calamine",
                          usecols=["SE_CUENTA", "PAIS ORIGEN", "PAIS PROCEDENCIA/DESTINO", "POSICION", "ACUERDO", "FOB DOLAR"])
        e = e[(e["SE_CUENTA"] == "SI") & pais(e["PAIS ORIGEN"]).eq("PARAGUAY")
              & pais(e["PAIS PROCEDENCIA/DESTINO"]).isin(MERCOSUR)].copy()
        e["AEC"] = ncm(e["POSICION"]).map(aec)
        eca = ~e["ACUERDO"].astype(str).str.upper().isin(["SIN ACUERDO", "OMC", "NAN", ""])
        filas.append({"AÑO": a, "IMPORTADO_CON_ACUERDO_USD": d.loc[ca, "IMPONIBLE DOLAR"].sum(),
                      "AHORRO_ESTIMADO_USD": ahorro, "DERECHO_PAGADO_TOTAL_USD": d["DERECHO_USD"].sum(),
                      "IMPORTADO_MERCOSUR_SIN_ACUERDO_USD": d.loc[ms, "IMPONIBLE DOLAR"].sum(),
                      "DERECHO_PAGADO_ORIGEN_MERCOSUR_SIN_ACUERDO_USD": pagado,
                      "EXPORTADO_AL_MERCOSUR_USD": e["FOB DOLAR"].sum(),
                      "EXPORT_MERCOSUR_CON_ACUERDO_USD": e.loc[eca, "FOB DOLAR"].sum(),
                      "EXPORT_MERCOSUR_CON_ACUERDO_AEC_MAYOR_0_USD": e.loc[eca & (e["AEC"] > 0), "FOB DOLAR"].sum(),
                      "EXPORT_MERCOSUR_SIN_ACUERDO_AEC_MAYOR_0_USD": e.loc[~eca & (e["AEC"] > 0), "FOB DOLAR"].sum()})
        print(a, "listo", flush=True)
    out = RAIZ / "docs" / "datos"
    r = pd.DataFrame(filas)
    r.round(2).to_csv(out / "ahorro_arancelario.csv", index=False, encoding="utf-8-sig")
    p = pd.concat(prods)
    p.sort_values(["AÑO", "DERECHO_USD"], ascending=[True, False]).round(2).to_csv(
        out / "ahorro_productos_mercosur_sin_acuerdo.csv", index=False, encoding="utf-8-sig")
    print((r.set_index("AÑO") / 1e6).round(1).to_string())


if __name__ == "__main__":
    main()
