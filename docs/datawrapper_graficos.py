"""Gráficos interactivos de Datawrapper para docs/index.html y docs/aduana.html, hechos con los mismos datos que las imágenes.

Uso (desde la raíz del repositorio, con acceso a api.datawrapper.de y la clave de la API ya configurada en el entorno):
    python docs/datawrapper_graficos.py

Crea cada gráfico la primera vez y lo actualiza (datos, textos y estilo) las siguientes. Los números de los gráficos quedan
en docs/datawrapper_ids.json. Las imágenes PNG de siempre se siguen usando al imprimir.
"""
import json
import os
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "docs" / "datos"
IDS = RAIZ / "docs" / "datawrapper_ids.json"
API = "https://api.datawrapper.de/v3"
H = {"Authorization": "Bearer " + os.environ.get("DATAWRAPPER_TOKEN", "proxy-injected")}
FUENTE = {"source-name": "DNIT, despachos aduaneros (cálculo propio)",
          "source-url": "https://silvia-mov.github.io/comercio-exterior-paraguay-acuerdos/", "byline": ""}
VERDE, VERDE2, MENTA, VIOLETA, LILA, GRIS = "#3c6e71", "#284b63", "#8fb8ba", "#a4546b", "#d8a7b1", "#8c8486"
PUBLICAR = {"blocks": {"logo": {"enabled": False}, "embed": False, "download-pdf": False, "download-svg": False,
                       "get-the-data": True, "download-image": True}, "autoDarkMode": True}
MES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre"]


def coma(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def grafico(clave, tipo, titulo, df, describe, visualize, notas="", datos=None):
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    if clave not in ids:
        r = requests.post(f"{API}/charts", headers=H, json={"title": titulo, "type": tipo}, timeout=60)
        r.raise_for_status()
        ids[clave] = r.json()["id"]
        IDS.write_text(json.dumps(ids, indent=1, ensure_ascii=False))
    cid = ids[clave]
    requests.put(f"{API}/charts/{cid}/data", headers={**H, "Content-Type": "text/csv"},
                 data=df.to_csv(index=False).encode("utf-8"), timeout=60).raise_for_status()
    meta = {"describe": {**FUENTE, **describe}, "annotate": {"notes": notas},
            "visualize": {"dark-mode-invert": True, "show-tooltips": True, **visualize}, "publish": PUBLICAR}
    if datos:
        meta["data"] = datos
    requests.patch(f"{API}/charts/{cid}", headers=H, timeout=60,
                   json={"title": titulo, "type": tipo, "language": "es-AR", "metadata": meta}).raise_for_status()
    requests.post(f"{API}/charts/{cid}/publish", headers=H, timeout=120).raise_for_status()
    print(clave, f"https://datawrapper.dwcdn.net/{cid}/")
    return cid


def parcial(meses_por_anio):
    p = [(a, m) for a, m in meses_por_anio.items() if m < 12]
    return (f"* {p[0][0]}: enero a {MES[int(p[0][1])]}.", {a: f"{a}*" if m < 12 else str(a) for a, m in meses_por_anio.items()}) if p \
        else ("", {a: str(a) for a in meses_por_anio})


def destino_aduana_bcp():
    d = pd.read_csv(DATOS / "destino_aduana_bcp.csv", encoding="utf-8-sig")
    w = pd.DataFrame({"Año": sorted(d["AÑO"].unique())})
    for p, n in (("ARGENTINA", "Argentina"), ("URUGUAY", "Uruguay")):
        x = d[d["PAIS"] == p].set_index("AÑO")
        w[f"{n}: destino en la aduana"] = w["Año"].map(x["DNIT_EXPORTADO_USD"] / 1e6).round(1)
        w[f"{n}: destino final (BCP)"] = w["Año"].map(x["BCP_SIN_ELECTRICIDAD_USD"] / 1e6).round(1)
    ult = d[d["AÑO"] == d["AÑO"].max()].set_index("PAIS")["DIFERENCIA_USD"] / 1e6
    w["Año"] = w["Año"].astype(str)
    return grafico("destino_aduana_bcp", "d3-lines",
                   f"En {d['AÑO'].max()}, la aduana anotó USD {coma(ult['ARGENTINA'])} millones más hacia Argentina que el BCP, y "
                   f"{coma(ult['URUGUAY'])} más hacia Uruguay", w,
                   {"intro": "Exportaciones de Paraguay sin electricidad, millones de USD FOB. Línea llena: destino declarado en el despacho "
                             "(DNIT). Línea punteada: destino según el certificado de origen (BCP). La distancia entre las dos es, sobre todo, lo "
                             "que se descarga en ese país y sigue viaje a otro.", "number-format": "0,0", "number-append": ""},
                   {"custom-colors": {"Argentina: destino en la aduana": VERDE, "Argentina: destino final (BCP)": VERDE,
                                      "Uruguay: destino en la aduana": VIOLETA, "Uruguay: destino final (BCP)": VIOLETA},
                    "lines": {"Argentina: destino final (BCP)": {"dash": "style2"}, "Uruguay: destino final (BCP)": {"dash": "style2"}},
                    "labeling": "right", "label-colors": True, "label-margin": 190, "x-tick-format": "YYYY", "tooltip-x-format": "YYYY",
                    "y-grid-format": "0,0", "tooltip-number-format": "0,0", "interpolation": "linear"},
                   "Años completos.")


def importaciones_ventaja():
    d = pd.read_csv(DATOS / "importaciones_acuerdo_ventaja.csv", encoding="utf-8-sig")
    d = d[d["MESES"] == 12]
    ult = d.iloc[-1]
    w = pd.DataFrame({"Año": d["AÑO"].astype(str), "Usó un acuerdo": d["PCT_CON_ACUERDO"].round(1),
                      "Con ventaja arancelaria potencial": d["PCT_CON_VENTAJA_POTENCIAL"].round(1)})
    return grafico("importaciones_ventaja", "d3-lines",
                   f"En {int(ult['AÑO'])}, el {coma(ult['PCT_CON_ACUERDO'], 1)}% de lo importado usó un acuerdo; con ventaja "
                   f"arancelaria potencial, el {coma(ult['PCT_CON_VENTAJA_POTENCIAL'], 1)}%", w,
                   {"intro": "% de lo importado (CIF). Con ventaja potencial: sin los productos con Arancel Externo Común 0% ni los que, "
                             "importados sin acuerdo ese año, casi no pagaron arancel. La franja es lo que usó un acuerdo sin ventaja "
                             "(ya entraba con 0%).", "number-format": "0.[0]"},
                   {"custom-colors": {"Usó un acuerdo": MENTA, "Con ventaja arancelaria potencial": VERDE2},
                    "lines": {"Usó un acuerdo": {"width": "style2"}, "Con ventaja arancelaria potencial": {"width": "style2"}},
                    "labeling": "right", "label-colors": True, "label-margin": 150, "x-tick-format": "YYYY", "tooltip-x-format": "YYYY",
                    "custom-range-y": ["15", "35"], "y-grid-format": "0%", "tooltip-number-format": "0.[0]%", "interpolation": "linear",
                    "custom-area-fills": [{"id": "f1", "from": "Usó un acuerdo", "to": "Con ventaja arancelaria potencial", "color": LILA,
                                    "colorNegative": LILA, "opacity": 0.35, "interpolation": "linear"}]},
                   "Años completos. Despachos definitivos de la DNIT.")


def evolucion_acuerdos():
    corto = {"MERCOSUR intrazona (ACE 18)": "MERCOSUR (ACE 18)", "ALADI Bilateral Brasil (AAP.CE 74)": "Brasil (AAP.CE 74)",
             "ALADI Bilateral Argentina (AAP.CE 13)": "Argentina (AAP.CE 13)", "ALADI Bilateral México (AAP.R 38)": "México (AAP.R 38)",
             "ALADI Preferencia Arancelaria Regional (PAR 4)": "ALADI PAR 4"}
    a = pd.read_csv(DATOS / "comercio_por_acuerdo.csv", encoding="utf-8-sig")
    meses = pd.read_csv(DATOS / "utilizacion_por_anio.csv", encoding="utf-8-sig").set_index("AÑO")["MESES"]
    e = a[(a["OPERACION"] == "EXPORTACION") & a["TIPO_ACUERDO"].isin(["PREFERENCIAL", "MERCOSUR_INTRAZONA"]) & a["AÑO"].map(lambda x: meses.get(x) == 12)]
    e = e.assign(N=e["ACUERDO_CONSOLIDADO"].replace(corto))
    piv = e.pivot_table(index="AÑO", columns="N", values="VALOR_USD", aggfunc="sum").fillna(0) / 1e6
    orden = list(piv.sum().sort_values(ascending=False).index[:9])
    w = piv[orden].round(1).reset_index().rename(columns={"AÑO": "Año"})
    w["Año"] = w["Año"].astype(str)
    ch = piv["Mercosur-Chile (ACE 35)"]
    return grafico("evolucion_acuerdos", "multiple-lines",
                   f"Fuera del MERCOSUR, el acuerdo con Chile es el que más sumó: de {coma(ch.iloc[0])} a {coma(ch.iloc[-1])} millones de USD",
                   w, {"intro": f"Exportaciones de Paraguay con cada acuerdo, millones de USD FOB, {w['Año'].iloc[0]}–{w['Año'].iloc[-1]} "
                                "(años completos). Los 9 acuerdos más usados. <b>Cada panel tiene su propia escala</b>: el MERCOSUR es "
                                "unas diez veces más grande que el que le sigue.", "number-format": "0,0.[0]"},
                   {"independentYScales": True, "gridLayout": "fixedCount", "gridColumnCount": 3, "gridColumnCountMobile": 2,
                    "base-color": VERDE, "x-tick-format": "YYYY", "tooltip-x-format": "YYYY", "tooltip-number-format": "0,0.[0]",
                    "interpolation": "linear"},
                   "Despachos definitivos de la DNIT. Un envío puede usar un acuerdo con un país distinto del destino declarado.")


def diversificacion_y_toneladas():
    c = pd.read_csv(DATOS / "concentracion.csv", encoding="utf-8-sig")
    nota, et = parcial(dict(zip(c["AÑO"], c["MESES"])))
    w = pd.DataFrame({"Año": c["AÑO"].map(et), "Productos exportados": c["PRODUCTOS_EXPORTADOS"],
                      "Productos exportados con acuerdo": c["PRODUCTOS_CON_ACUERDO"]})
    c0, u = c.iloc[0], c[c["MESES"] == 12].iloc[-1]
    grafico("diversificacion", "d3-lines",
            f"Cada vez más productos usan un acuerdo: {int(c0['PRODUCTOS_CON_ACUERDO'])} en {int(c0['AÑO'])}, "
            f"{int(u['PRODUCTOS_CON_ACUERDO'])} en {int(u['AÑO'])}", w,
            {"intro": "Cantidad de productos (partidas de 4 dígitos de la NCM) exportados por Paraguay, en total y con al menos un "
                      "envío con acuerdo.", "number-format": "0,0"},
            {"custom-colors": {"Productos exportados": MENTA, "Productos exportados con acuerdo": VERDE2},
             "lines": {k: {"width": "style2", "symbols": {"enabled": True, "style": "fill", "on": "every"}}
                       for k in ("Productos exportados", "Productos exportados con acuerdo")},
             "labeling": "right", "label-colors": True, "label-margin": 150, "custom-range-y": ["0", ""],
             "y-grid-format": "0,0", "tooltip-number-format": "0,0", "interpolation": "linear"},
            nota)
    t = pd.read_csv(DATOS / "toneladas_por_anio.csv", encoding="utf-8-sig")
    w = pd.DataFrame({"Año": t["AÑO"].map(et), "Con acuerdo": t["MILES_TON_CON_ACUERDO"].round(0),
                      "Sin acuerdo": t["MILES_TON_SIN_ACUERDO"].round(0)})
    tc = t[t["MESES"] == 12]
    pc = lambda r: r["MILES_TON_CON_ACUERDO"] / (r["MILES_TON_CON_ACUERDO"] + r["MILES_TON_SIN_ACUERDO"]) * 100
    grafico("toneladas", "stacked-column-chart",
            f"En toneladas, el {coma(pc(tc.iloc[-1]))}% de lo exportado en {int(tc.iloc[-1]['AÑO'])} usó un acuerdo "
            f"(en {int(tc.iloc[0]['AÑO'])}, el {coma(pc(tc.iloc[0]))}%)", w,
            {"intro": "Exportaciones de Paraguay en miles de toneladas (peso neto), con y sin acuerdo. Separa la cantidad del precio: "
                      "un año con soja cara sube los dólares, no las toneladas.", "number-format": "0,0"},
            {"custom-colors": {"Con acuerdo": VERDE, "Sin acuerdo": "#e3c3ca"}, "stack-percentages": False, "grid-lines": "show",
             "y-grid-format": "0,0", "value-label-format": "0,0", "show-color-key": True, "tooltip-number-format": "0,0"},
            nota, datos={"transpose": True})


def productos():
    p4 = pd.read_excel(RAIZ / "salidas" / "Productos_acuerdos.xlsx", sheet_name="Todos 4 dígitos", dtype={"PRODUCTO": str})
    cortos = pd.read_csv(RAIZ / "config" / "nombres_cortos_ncm.csv", dtype=str).set_index("partida")["nombre_corto"].to_dict()
    anio = int(p4.loc[p4["MESES"] == 12, "AÑO"].max())

    def corto(cod, desc):
        if cod in cortos:
            return cortos[cod]
        d = str(desc).split(",")[0].split(";")[0].strip().capitalize()
        return d if len(d) <= 34 else d[:32].rstrip() + "…"
    for op, nombre, valor in (("EXPORTACION", "exportacion", "FOB"), ("IMPORTACION", "importacion", "CIF")):
        d = p4[(p4["AÑO"] == anio) & (p4["OPERACION"] == op)]
        total_con = d["CON_ACUERDO_USD"].sum()
        d = d.sort_values("CON_ACUERDO_USD", ascending=False).head(12)
        n = [f"{corto(c, x)} ({coma(p)}%)" for c, x, p in zip(d["PRODUCTO"], d["DESCRIPCION"], d["CON_ACUERDO_PCT"])]
        w = pd.DataFrame({"Producto": n, "Usó el acuerdo": (d["CON_ACUERDO_USD"] / 1e6).round(1).values,
                          "Sin acuerdo": ((d["TOTAL_USD"] - d["CON_ACUERDO_USD"]) / 1e6).round(1).values})
        top3 = [corto(c, x).lower() for c, x in zip(d["PRODUCTO"].head(3), d["DESCRIPCION"].head(3))]
        parte = d["CON_ACUERDO_USD"].head(3).sum() / total_con * 100
        verbo = "exportado" if op == "EXPORTACION" else "importado"
        grafico(f"productos_{nombre}", "d3-bars-stacked",
                f"{(top3[0] + ', ' + top3[1] + ' y ' + top3[2]).capitalize()}: el {coma(parte)}% de lo {verbo} con acuerdo en {anio}", w,
                {"intro": f"Los 12 productos con más {'exportaciones' if op == 'EXPORTACION' else 'importaciones'} que usaron un acuerdo "
                          f"comercial, millones de USD {valor}, {anio}. Entre paréntesis, la parte de todo lo comerciado del producto que "
                          "usó un acuerdo. 4 dígitos de la NCM.", "number-format": "0,0"},
                {"custom-colors": {"Usó el acuerdo": VERDE, "Sin acuerdo": "#e3c3ca"}, "show-color-key": True,
                 "value-label-format": "0,0", "tooltip-number-format": "0,0.[0]", "sort-bars": False, "thick": True},
                "Despachos definitivos de la DNIT.")


def turismo_y_celulares():
    c = pd.read_csv(DATOS / "celulares_doble_conteo.csv", encoding="utf-8-sig").set_index("AÑO").loc[2023] / 1e6
    w = pd.DataFrame({"Forma de contar": ["Sumando todas las filas", "Contando una sola vez (SE_CUENTA = SI)", "Cifra oficial en UN Comtrade"],
                      "Millones de USD": [round(c["TODOS_LOS_REGIMENES_USD"]), round(c["SE_CUENTA_SI_USD"]), 1729]})
    grafico("celulares_doble_conteo", "d3-bars", "Celulares importados en 2023: sumar todo casi duplica el valor", w,
            {"intro": "Teléfonos celulares (NCM 8517.13 y la anterior 8517.12), millones de USD CIF. Lo que pasa por zona franca o "
                      "depósito figura dos veces en los datos. Contando una sola vez, la cifra queda cerca de la oficial.",
             "number-format": "0,0", "number-prepend": "USD ", "number-append": " millones"},
            {"base-color": VERDE, "custom-colors": {"Sumando todas las filas": VIOLETA, "Cifra oficial en UN Comtrade": GRIS},
             "value-label-format": "0,0", "show-values": True},
            "UN Comtrade: importaciones de Paraguay, partida 8517.13, 2023.")


def cuatro_series():
    d = pd.read_csv(DATOS / "utilizacion_por_anio.csv", encoding="utf-8-sig")
    nota, et = parcial(dict(zip(d["AÑO"], d["MESES"])))
    w = pd.DataFrame({"Año": d["AÑO"].map(et),
                      "BCP, exportaciones registradas": (d["BCP_SIN_ELECTRICIDAD_USD"] / 1e6).round(1),
                      "DNIT, despachos": (d["DNIT_EXPORTADO_USD"] / 1e6).round(1),
                      "Espejo, lo que declaran los socios": (d["ESPEJO_SIN_ELECTRICIDAD_USD_CIF"] / 1e6).round(1),
                      "VUE, certificados de origen": (d["VUE_CERTIFICADOS_USD"] / 1e6).round(1)})
    return grafico("cuatro_series", "d3-lines", "Cuatro fuentes, casi la misma cifra de exportaciones", w,
                   {"intro": "Exportaciones de Paraguay sin electricidad, millones de USD.",
                    "source-name": "DNIT; VUE (Ministerio de Industria y Comercio); BCP; UN Comtrade (cálculo propio)", "number-format": "0,0", "number-append": ""},
                   {"custom-colors": {"BCP, exportaciones registradas": "#3a3536", "DNIT, despachos": VERDE,
                                      "Espejo, lo que declaran los socios": "#8c8486", "VUE, certificados de origen": VIOLETA},
                    "lines": {"Espejo, lo que declaran los socios": {"dash": "style2", "symbols": {"enabled": True, "on": "every", "style": "fill"}},
                              "DNIT, despachos": {"symbols": {"enabled": True, "on": "every", "style": "fill"}},
                              "VUE, certificados de origen": {"symbols": {"enabled": True, "on": "every", "style": "fill"}}},
                    "labeling": "off", "show-color-key": True, "y-grid-format": "0,0", "tooltip-number-format": "0,0",
                    "interpolation": "linear", "x-grid": "off", "plotHeightMode": "fixed", "plotHeightFixed": 300},
                   (nota + " " if nota else "") + "DNIT, VUE y BCP en FOB; el espejo en CIF. El espejo de 2026 todavía no existe.")


NOMBRES_CORTOS = {"MERCOSUR intrazona (ACE 18)": "MERCOSUR (ACE 18)", "ALADI Bilateral Argentina (AAP.CE 13)": "Argentina (AAP.CE 13)",
                  "ALADI Bilateral Brasil (AAP.CE 74)": "Brasil (AAP.CE 74)", "ALADI Bilateral México (AAP.R 38)": "México (AAP.R 38)",
                  "ALADI Preferencia Arancelaria Regional (PAR 4)": "ALADI PAR 4"}


def acuerdos_ultimo_anio(anio=2025):
    """Tabla interactiva por acuerdo de un año (una por año, 2011-2026; la de 2025 se muestra al abrir la página)."""
    d = pd.read_csv(DATOS / "comercio_por_acuerdo.csv", encoding="utf-8-sig")
    d = d[d["AÑO"] == anio].copy()
    d["con"] = d["TIPO_ACUERDO"].isin(["PREFERENCIAL", "MERCOSUR_INTRAZONA"])
    meses = int(pd.read_csv(DATOS / "utilizacion_por_anio.csv", encoding="utf-8-sig").set_index("AÑO")["MESES"][anio])
    pct = {op: 100 * d.loc[(d["OPERACION"] == op) & d["con"], "VALOR_USD"].sum() / d.loc[d["OPERACION"] == op, "VALOR_USD"].sum()
           for op in ("EXPORTACION", "IMPORTACION")}
    d["Acuerdo"] = d["ACUERDO_CONSOLIDADO"].replace(NOMBRES_CORTOS)
    w = d.pivot_table(index=["Acuerdo", "con"], columns="OPERACION", values="VALOR_USD", aggfunc="sum").reset_index()
    w = w.rename(columns={"EXPORTACION": "Exportado (FOB)", "IMPORTACION": "Importado (CIF)"})
    for c in ("Exportado (FOB)", "Importado (CIF)"):
        w[c] = (w[c] / 1e6).round(1)
    w = w[(w["Exportado (FOB)"].fillna(0) >= 1) | (w["Importado (CIF)"].fillna(0) >= 1)]
    w["Tipo"] = w["con"].map({True: "Con acuerdo", False: "Sin acuerdo"})
    w = w.sort_values(["con", "Exportado (FOB)"], ascending=[False, False])[["Acuerdo", "Tipo", "Exportado (FOB)", "Importado (CIF)"]]
    col = {"showAsBar": True, "format": "0,0.0", "alignment": "right"}
    return grafico("acuerdos_ultimo_anio" if anio == 2025 else f"acuerdos_{anio}", "tables",
                   f"En {anio}, el {pct['EXPORTACION']:.0f}% de lo exportado y el {pct['IMPORTACION']:.0f}% de lo importado usaron un acuerdo comercial",
                   w, {"intro": f"Comercio de Paraguay según el acuerdo declarado en el despacho, {anio}. Millones de USD. Se puede ordenar "
                                "cada columna y buscar un acuerdo. Solo acuerdos con al menos USD 1 millón en alguna de las dos columnas."
                                + (f" {anio}: enero a {MES[meses]}." if meses < 12 else ""),
                       "number-format": "0,0.[0]"},
                   {"columns": {"Exportado (FOB)": {**col, "barColor": VERDE}, "Importado (CIF)": {**col, "barColor": VERDE2},
                                "Tipo": {"alignment": "left"}},
                    "sortTable": True, "searchable": True, "pagination": {"enabled": False}, "perPage": 40,
                    "striped": True, "showHeader": True, "compactMode": True},
                   "Las barras son proporcionales al valor: el MERCOSUR es tan grande que los acuerdos chicos casi no se ven; "
                   "por eso también se muestra la cifra.")


def turismo_compras():
    t = pd.read_csv(DATOS / "turismo_compras_por_anio.csv", encoding="utf-8-sig")
    b = pd.read_csv(DATOS / "turismo_bcp_por_anio.csv", encoding="utf-8-sig").set_index("AÑO")
    nota, et = parcial(dict(zip(t["AÑO"], t["MESES"])))
    w = pd.DataFrame({"Año": t["AÑO"].map(et),
                      "Lista actual (Decreto 2063/2024)": t["PCT_TURISMO_COMPRAS"].round(1),
                      "Total con IVA reducido": (t["PCT_TURISMO_COMPRAS"] + t["PCT_IVA_REDUCIDO_OTRO"]).round(1),
                      "BCP, Régimen de Turismo": t["AÑO"].map(b["PCT_REGIMEN_TURISMO"]).round(1)})
    u = t.iloc[-1]
    return grafico("turismo_compras", "d3-lines",
                   f"Cerca de una quinta parte de lo importado entra con IVA reducido ({coma(u['PCT_TURISMO_COMPRAS'] + u['PCT_IVA_REDUCIDO_OTRO'], 1)}% en {et[u['AÑO']]})",
                   w, {"intro": "Porcentaje del valor importado (FOB). La línea de la lista actual usa los códigos del Decreto 2063/2024; antes "
                                "de 2022 los mismos productos tenían otros códigos y por eso esa línea baja, pero el total no. La línea "
                                "punteada es el Régimen de Turismo según el BCP.", "number-format": "0.0", "number-append": "%"},
                   {"custom-colors": {"Lista actual (Decreto 2063/2024)": LILA, "Total con IVA reducido": VERDE, "BCP, Régimen de Turismo": "#3a3536"},
                    "lines": {"BCP, Régimen de Turismo": {"dash": "style2"},
                              "Total con IVA reducido": {"symbols": {"enabled": True, "on": "every", "style": "fill"}}},
                    "labeling": "right", "label-colors": True, "label-margin": 170, "y-grid-format": "0", "tooltip-number-format": "0.0",
                    "custom-range-y": [0, 30], "interpolation": "linear", "x-grid": "off", "plotHeightMode": "fixed", "plotHeightFixed": 300},
                   (nota + " " if nota else "") + "BCP: Anexo Estadístico, Cuadro 52a (2026: Serie detallada); divide por la importación registrada, un total mayor que el de los despachos definitivos.")


def con_y_sin_acuerdo():
    """Gráfico principal: exportaciones con y sin acuerdo por año (antes era un SVG propio de la página)."""
    d = pd.read_csv(DATOS / "utilizacion_por_anio.csv", encoding="utf-8-sig")
    nota, et = parcial(dict(zip(d["AÑO"], d["MESES"])))
    w = pd.DataFrame({"Año": d["AÑO"].map(et),
                      "Con acuerdo": (d["DNIT_CON_ACUERDO_USD"] / 1e6).round(0).astype(int),
                      "Sin acuerdo": (d["DNIT_SIN_ACUERDO_USD"] / 1e6).round(0).astype(int)})
    p = d["TASA_UTILIZACION_PCT"]
    completos = d[d["MESES"] == 12]
    imax = completos["TASA_UTILIZACION_PCT"].idxmax()
    return grafico("con_y_sin_acuerdo", "stacked-column-chart",
                   f"Lo exportado con acuerdo pasó del {coma(p.iloc[0], 1)}% en {d['AÑO'].iloc[0]} "
                   f"al {coma(p.iloc[-1], 1)}% en {d['AÑO'].iloc[-1]}", w,
                   {"intro": "Exportaciones de Paraguay en millones de USD FOB, con y sin acuerdo comercial. "
                             "Pasá el cursor (o tocá) una barra para ver los valores.", "number-format": "0,0"},
                   {"custom-colors": {"Con acuerdo": VERDE, "Sin acuerdo": "#e3c3ca"}, "stack-percentages": False,
                    "grid-lines": "show", "y-grid-format": "0,0", "value-label-format": "0,0", "show-color-key": True,
                    "tooltip-number-format": "0,0"},
                   (nota + " " if nota else "") + f"% exportado con acuerdo: máximo {coma(d.loc[imax, 'TASA_UTILIZACION_PCT'], 1)}% "
                   f"en {d.loc[imax, 'AÑO']}. " + "; ".join(f"{a}{'*' if m < 12 else ''}: {coma(x, 1)}%"
                                                          for a, m, x in zip(d["AÑO"], d["MESES"], p)) + ".",
                   datos={"transpose": True})


def empresas_exportadoras():
    """Recuadro de empresas exportadoras: Exporter Dynamics Database del Banco Mundial (python/edd_exportadores.py)."""
    c = pd.read_csv(DATOS / "edd_comparacion_paises.csv", encoding="utf-8-sig")
    col = "Nuevas que siguen al año siguiente (%)"
    w = c[["País", col]].rename(columns={col: "Siguen exportando al año siguiente (%)"})
    py = c[c["País"] == "Paraguay"].iloc[0]
    grafico("empresas_exportadoras", "d3-bars",
            f"De cada 100 empresas que empezaron a exportar, {coma(py[col])} siguieron al año siguiente en Paraguay, "
            "más que en otros siete países de Sudamérica", w,
            {"intro": "Empresas que empezaron a exportar y siguieron exportando al año siguiente, % de las que empezaron. "
                      "Promedio de 2008 a 2011 o 2012, según el país.", "number-format": "0.0",
             "source-name": "Banco Mundial, Exporter Dynamics Database (Fernandes, Freund y Pierola, 2016)",
             "source-url": "https://www.worldbank.org/en/research/brief/exporter-dynamics-database"},
            {"base-color": MENTA, "custom-colors": {"Paraguay": VERDE}, "show-values": True, "value-label-format": "0.0",
             "sort-bars": False, "thick": False},
            "Datos de aduana de cada país, empresa por empresa. No incluye combustibles ni electricidad (capítulo 27). "
            "La base solo llega hasta 2012 para Paraguay.")


if __name__ == "__main__":
    con_y_sin_acuerdo()
    cuatro_series()
    destino_aduana_bcp()
    importaciones_ventaja()
    evolucion_acuerdos()
    diversificacion_y_toneladas()
    productos()
    turismo_y_celulares()
    for a in range(2011, 2027):
        acuerdos_ultimo_anio(a)
    turismo_compras()
    empresas_exportadoras()
