"""
Arma los resúmenes de salidas/ que usan los demás programas, sin volver a leer los despachos de todos los años.

Al actualizar el año en curso solo hace falta leer los despachos de ese año. Los años anteriores salen de lo que ya
está publicado en docs/descargas/dnit/DNIT_<año>.xlsx, que es el mismo resumen (producto, país y acuerdo).

Pasos (desde la raíz del repositorio):
    python python/descargar_dnit.py --anios 2026 --fuente github
    python python/resumen_productos.py datos_dnit --anios 2026      -> salidas/productos/productos_2026.csv
    python python/resumen_desde_publicado.py --nuevos 2026

Escribe, para cada año:
  salidas/productos/productos_<año>.csv (los años anteriores) y descripciones_ncm_publicadas.csv
  salidas/resumen_dnit/ y, si el año está incompleto, salidas/resumen_dnit_ene_<mes>/   (cruzar_fuentes.py)
  salidas/por_acuerdo/por_acuerdo_<año>.csv                             (datos_web.py y figuras.py)
"""
import argparse
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import procesar_despachos as pd_dnit  # noqa: E402
from cruzar_fuentes import carpeta_meses  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SAL = RAIZ / "salidas"
WEB = RAIZ / "docs" / "datos"
PUBLICADO = RAIZ / "docs" / "descargas" / "dnit"
CLAVES = ["AÑO", "OPERACION", "NCM", "CODIGO_PAIS", "TIPO_ACUERDO", "ACUERDO_CONSOLIDADO"]


def desde_publicado(anio):
    ruta = PUBLICADO / f"DNIT_{anio}.xlsx"
    op = dict(keep_default_na=False, na_values=[""])          # "NA" es Namibia, no un vacío
    d = pd.read_excel(ruta, sheet_name="Datos", dtype={"NCM": str, "CODIGO_PAIS": str}, **op)
    notas = " ".join(pd.read_excel(ruta, sheet_name="Notas", header=None, dtype=str, **op).iloc[:, 0].fillna(""))
    d = d[CLAVES + ["VALOR_USD", "PESO_NETO_KG"]]
    d["MESES"] = int(re.search(r"Meses incluidos: (\d+)", notas).group(1))
    d.to_csv(SAL / "productos" / f"productos_{anio}.csv", index=False, encoding="utf-8-sig")
    return anio


def descripciones():
    """Descripciones ya publicadas (productos a 8 y a 4 dígitos de docs/datos/), en un solo archivo. productos_acuerdos.py
    lo lee último, así los productos conocidos conservan su texto y solo los nuevos toman el del año nuevo."""
    op = dict(dtype={"PRODUCTO": str}, keep_default_na=False, encoding="utf-8-sig")
    p8 = pd.read_csv(WEB / "productos_8_digitos.zip", usecols=["PRODUCTO", "DESCRIPCION"], **op).drop_duplicates("PRODUCTO")
    p4 = pd.read_csv(WEB / "productos_4_digitos.csv", usecols=["PRODUCTO", "DESCRIPCION"], **op).drop_duplicates("PRODUCTO")
    p8 = p8.rename(columns={"PRODUCTO": "NCM", "DESCRIPCION": "DESCRIPCION_COMPLETA"})
    p8["DESCRIPCION_PARTIDA"] = p8["NCM"].str[:4].map(p4.set_index("PRODUCTO")["DESCRIPCION"]).fillna("")
    p8.to_csv(SAL / "productos" / "descripciones_ncm_publicadas.csv", index=False, encoding="utf-8-sig")


def nombres_paises():
    """Nombre de cada país como ya figura en la página; los que falten, de config/paises_dnit.csv."""
    p = pd.read_csv(RAIZ / "config" / "paises_dnit.csv", dtype=str, keep_default_na=False)
    n = p.drop_duplicates("codigo_dnit").set_index("codigo_dnit")["pais_dnit"].to_dict()
    web = pd.read_csv(WEB / "exportaciones_por_pais.csv", keep_default_na=False, encoding="utf-8-sig")
    n.update(web.drop_duplicates("CODIGO_PAIS").set_index("CODIGO_PAIS")["PAIS"].to_dict())
    return n


def resumenes(anio, nombres, publicado):
    r = pd.read_csv(SAL / "productos" / f"productos_{anio}.csv", dtype={"NCM": str, "CODIGO_PAIS": str},
                    keep_default_na=False, na_values=[""], encoding="utf-8-sig", float_precision="round_trip")
    meses = int(r["MESES"].max())
    x = r[r["OPERACION"] == "EXPORTACION"].copy()
    x["PARTIDA"] = x["NCM"].str[:4]
    x["CON"] = np.where(x["TIPO_ACUERDO"].isin(pd_dnit.TIPOS_CON_ACUERDO), x["VALOR_USD"], 0.0)
    x["SIN"] = x["VALOR_USD"] - x["CON"]
    s = (x.groupby(["AÑO", "CODIGO_PAIS", "PARTIDA"], as_index=False)
          .agg(DNIT_FOB_TOTAL=("VALOR_USD", "sum"), DNIT_FOB_CON_ACUERDO=("CON", "sum"), DNIT_FOB_SIN_ACUERDO=("SIN", "sum")))
    s["DNIT_NOMBRE_PAIS"] = s["CODIGO_PAIS"].map(nombres).fillna(s["CODIGO_PAIS"])
    s["DNIT_MESES"] = meses
    for c in ["resumen_dnit"] + ([f"resumen_dnit_{carpeta_meses(meses)}"] if meses < 12 else []):
        (SAL / c).mkdir(exist_ok=True)
        s.to_csv(SAL / c / f"dnit_exportaciones_{anio}.csv", index=False, encoding="utf-8-sig")
    a = r.groupby(["AÑO", "OPERACION", "TIPO_ACUERDO", "ACUERDO_CONSOLIDADO"], as_index=False)["VALOR_USD"].sum()
    a = a.sort_values(["OPERACION", "VALOR_USD"], ascending=[True, False])
    # Años anteriores: las filas publicadas, en su orden (deben sumar lo mismo)
    ya = pd.read_csv(WEB / "comercio_por_acuerdo.csv", encoding="utf-8-sig", float_precision="round_trip").query(f"AÑO == {anio}")
    if publicado:
        k = ["OPERACION", "ACUERDO_CONSOLIDADO"]
        dif = (a.set_index(k)["VALOR_USD"].sub(ya.set_index(k)["VALOR_USD"], fill_value=0)).abs().max()
        assert dif < 1, f"{anio}: comercio_por_acuerdo.csv difiere en USD {dif:,.2f} de DNIT_{anio}.xlsx"
        a = ya
    a = a.rename(columns={"VALOR_USD": "VALOR_DOLAR"})
    a.to_csv(SAL / "por_acuerdo" / f"por_acuerdo_{anio}.csv", index=False, encoding="utf-8-sig")
    print(f"{anio}: {meses} meses, exportaciones USD {s['DNIT_FOB_TOTAL'].sum() / 1e6:,.1f} M", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nuevos", required=True, help="años ya calculados con resumen_productos.py, p. ej. 2026")
    nuevos = pd_dnit.leer_rango_anios(ap.parse_args().nuevos)
    for c in ("productos", "resumen_dnit", "por_acuerdo"):
        (SAL / c).mkdir(parents=True, exist_ok=True)
    for a in nuevos:
        if not (SAL / "productos" / f"productos_{a}.csv").exists():
            sys.exit(f"Falta salidas/productos/productos_{a}.csv: corra antes resumen_productos.py --anios {a}")
    anteriores = sorted(int(p.stem[-4:]) for p in PUBLICADO.glob("DNIT_20*.xlsx") if int(p.stem[-4:]) not in nuevos)
    with ProcessPoolExecutor(3) as e:
        list(e.map(desde_publicado, anteriores))
    descripciones()
    n = nombres_paises()
    for a in anteriores + nuevos:
        resumenes(a, n, a not in nuevos)


if __name__ == "__main__":
    main()
