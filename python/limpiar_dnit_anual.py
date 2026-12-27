"""
Limpieza de los Excel anuales de la DNIT (repositorio dnit-datos-anuales) para que sean fáciles de usar:
nombres de columnas sin espacios, país con una sola forma (código + nombre), NCM a 8 dígitos, textos sin espacios
sobrantes, año como número y las mismas columnas en el mismo orden en todos los años. No cambia ningún valor.

Lo usa dnit_raw_por_anio.py antes de escribir cada Excel. También se puede aplicar a Excel ya publicados:
    python python/limpiar_dnit_anual.py <carpeta con DNIT_<año>_*.xlsx> <carpeta de salida>
"""
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent

RENOMBRAR = {"AÑO": "ANIO", "MEDIO TRANSPORTE": "MEDIO_TRANSPORTE", "UNIDAD MEDIDA ESTADISTICA": "UNIDAD_ESTADISTICA",
             "CANTIDAD ESTADISTICA": "CANTIDAD_ESTADISTICA", "KILO NETO": "KILO_NETO", "FOB DOLAR": "FOB_USD",
             "FLETE DOLAR": "FLETE_USD", "SEGURO DOLAR": "SEGURO_USD", "IMPONIBLE DOLAR": "IMPONIBLE_USD",
             "IMPONIBLE GS": "IMPONIBLE_GS", "DERECHO": "DERECHO_GS", "ISC": "ISC_GS", "SERVICIO": "SERVICIO_GS",
             "RENTA": "RENTA_GS", "IVA": "IVA_GS", "OTROS": "OTROS_GS",
             "DESC CAPITULO": "DESC_CAPITULO", "DESC PARTIDA": "DESC_PARTIDA", "DESC POSICION": "DESC_POSICION"}
ORDEN = ["ANIO", "OPERACION", "DESTINACION", "SE_CUENTA", "ADUANA", "MEDIO_TRANSPORTE",
         "COD_PAIS_ORIGEN", "PAIS_ORIGEN", "COD_PAIS_PROC_DESTINO", "PAIS_PROC_DESTINO", "USO", "UNIDAD_ESTADISTICA",
         "POSICION", "NCM_8", "ACUERDO", "MOTIVO_ARANCEL", "REGIMEN_TRIBUTARIO", "ITEMS", "DESPACHOS",
         "CANTIDAD_ESTADISTICA", "KILO_NETO", "FOB_USD", "FLETE_USD", "SEGURO_USD", "IMPONIBLE_USD", "IMPONIBLE_GS",
         "DERECHO_GS", "ARANCEL_NOV_2022_ESTIMADO_GS", "ISC_GS", "SERVICIO_GS", "RENTA_GS", "IVA_GS", "OTROS_GS",
         "ALERTA_PESO"]
# Qué es cada columna (va en la hoja «Columnas»): nombre, nombre original en la DNIT, descripción
COLUMNAS = {
    "ANIO": ("AÑO", "Año del despacho."),
    "OPERACION": ("OPERACION", "EXPORTACION o IMPORTACION."),
    "DESTINACION": ("DESTINACION", "Código del régimen aduanero. Su nombre está en la hoja «Regímenes»."),
    "SE_CUENTA": ("(calculada)", "SI = régimen definitivo. Para sumar el comercio sin contar dos veces, filtrar SE_CUENTA = SI."),
    "ADUANA": ("ADUANA", "Aduana o recinto donde se hizo el despacho."),
    "MEDIO_TRANSPORTE": ("MEDIO TRANSPORTE", "Medio de transporte declarado."),
    "COD_PAIS_ORIGEN": ("(calculada)", "Código de 2 letras del país de origen de la mercadería. «NA» es Namibia, no un dato vacío."),
    "PAIS_ORIGEN": ("PAIS ORIGEN", "País de origen, escrito siempre igual (la DNIT usó dos formas: «COLOMBIA» y «CO - COLOMBIA»)."),
    "COD_PAIS_PROC_DESTINO": ("(calculada)", "Código de 2 letras del país de destino (exportaciones) o de procedencia (importaciones). «NA» es Namibia."),
    "PAIS_PROC_DESTINO": ("PAIS PROCEDENCIA/DESTINO", "País de destino (exportaciones) o de procedencia (importaciones), escrito siempre igual."),
    "USO": ("USO", "Estado de la mercadería (nuevo, usado)."),
    "UNIDAD_ESTADISTICA": ("UNIDAD MEDIDA ESTADISTICA", "Unidad de CANTIDAD_ESTADISTICA."),
    "POSICION": ("POSICION", "Posición completa de la DNIT (NCM + apertura nacional + letra de control). Descripción en la hoja «Descripciones»."),
    "NCM_8": ("(calculada)", "Código NCM a 8 dígitos (los primeros 8 de POSICION), para cruzar con otras fuentes."),
    "ACUERDO": ("ACUERDO", "Acuerdo comercial declarado («SIN ACUERDO» si no se usó ninguno)."),
    "MOTIVO_ARANCEL": ("(calculada)", "Solo importaciones. Por qué pagó o no arancel (estimación; ver «Notas»)."),
    "REGIMEN_TRIBUTARIO": ("(calculada)", "Solo importaciones. Según el IVA pagado (ver «Notas»)."),
    "ITEMS": ("(calculada)", "Cantidad de ítems de despacho sumados en la fila."),
    "DESPACHOS": ("(calculada)", "Cantidad de despachos distintos en la fila."),
    "CANTIDAD_ESTADISTICA": ("CANTIDAD ESTADISTICA", "Cantidad en la unidad de UNIDAD_ESTADISTICA."),
    "KILO_NETO": ("KILO NETO", "Peso neto en kilos."),
    "FOB_USD": ("FOB DOLAR", "Valor FOB en dólares."),
    "FLETE_USD": ("FLETE DOLAR", "Flete en dólares."),
    "SEGURO_USD": ("SEGURO DOLAR", "Seguro en dólares."),
    "IMPONIBLE_USD": ("IMPONIBLE DOLAR", "Base imponible en dólares (en importaciones, aproximadamente CIF)."),
    "IMPONIBLE_GS": ("IMPONIBLE GS", "Base imponible en guaraníes."),
    "DERECHO_GS": ("DERECHO", "Arancel pagado, en guaraníes."),
    "ARANCEL_NOV_2022_ESTIMADO_GS": ("(calculada)", "Solo importaciones de 2022: arancel estimado de noviembre (ver «Notas»)."),
    "ISC_GS": ("ISC", "Impuesto selectivo al consumo, en guaraníes."),
    "SERVICIO_GS": ("SERVICIO", "Tasa de servicio de valoración aduanera, en guaraníes."),
    "RENTA_GS": ("RENTA", "Anticipo del impuesto a la renta, en guaraníes."),
    "IVA_GS": ("IVA", "Impuesto al valor agregado, en guaraníes."),
    "OTROS_GS": ("OTROS", "Otros tributos, en guaraníes."),
    "ALERTA_PESO": ("(calculada)", "Aviso de posible error de carga en los kilos (ver «Notas»). Vacío = sin aviso."),
}
# Nombres viejos o con errores de la DNIT que no traen código
EXTRA = {"SAN VICENTE": "VC", "PITCAIM": "PN", "SVALBARD ARCHIPIELAGO": "SJ", "ZAIRE": "CD", "GAZA Y JERICO": "PS",
         "TUVALU": "TV", "BELGICA Y LUXEMBURGO": "BE", "TAHITI": "PF", "ESPA A": "ES"}
# Nombre único para los códigos que la DNIT escribió de varias formas
NOMBRE_FIJO = {"ES": "ESPANA", "BE": "BELGICA", "MK": "REPUBLICA DE MACEDONIA DEL NORTE", "PF": "POLINESIA FRANCESA"}


def _norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z ]", " ", unicodedata.normalize("NFKD", str(t).upper())
                                      .encode("ascii", "ignore").decode())).strip()


def _tablas():
    a_codigo, nombre = dict(EXTRA), {}
    # paises_dnit_con_codigo.csv: cada nombre que la DNIT escribió con código («ZM - ZAMBIA»), de 2004 a 2026
    for archivo, col in (("paises_dnit_con_codigo.csv", "pais_dnit"), ("paises_vue.csv", "pais_vue"), ("paises_dnit.csv", "pais_dnit")):
        t = pd.read_csv(RAIZ / "config" / archivo, dtype=str, keep_default_na=False)
        for n, c in zip(t[col], t["codigo_dnit"]):
            a_codigo.setdefault(_norm(n), c)
            nombre.setdefault(c, n.strip())
    return a_codigo, nombre


A_CODIGO, NOMBRE = _tablas()


def pais(serie):
    """«CO - COLOMBIA» o «COLOMBIA» -> («CO», «COLOMBIA»). Agrupaciones sin código («PAISES VARIOS») quedan sin código."""
    s = serie.fillna("").astype(str).str.strip()
    m = s.str.extract(r"^([A-Z0-9]{2}) - (.+)$")
    cod = m[0].copy()
    sin = cod.isna() & (s != "")
    cod[sin] = s[sin].str.replace(r"^\s*-\s*", "", regex=True).map(_norm).map(A_CODIGO)
    # nombre: el que usa la DNIT con código; si no, el de la tabla; si no hay código, el original
    con_nombre = m[1].str.strip()
    usado = {c: x.value_counts().index[0] for c, x in con_nombre.dropna().groupby(cod[con_nombre.notna()])}
    def nom(c, orig):
        if not isinstance(c, str):
            return orig
        return NOMBRE_FIJO.get(c) or usado.get(c) or NOMBRE.get(c) or orig
    nombres = [nom(c, o) for c, o in zip(cod, s)]
    return cod.fillna(""), pd.Series(nombres, index=s.index)


def limpiar(datos):
    """Devuelve la hoja «Datos» limpia. Si ya está limpia, la devuelve igual."""
    if "PAIS_PROC_DESTINO" in datos.columns:
        return datos
    d = datos.rename(columns=RENOMBRAR)
    for c in d.columns:
        if d[c].dtype == object:
            d[c] = d[c].map(lambda v: re.sub(r"\s+", " ", v).strip() if isinstance(v, str) else v)
    d["ANIO"] = pd.to_numeric(d["ANIO"]).astype(int)
    d["COD_PAIS_ORIGEN"], d["PAIS_ORIGEN"] = pais(d.pop("PAIS ORIGEN"))
    d["COD_PAIS_PROC_DESTINO"], d["PAIS_PROC_DESTINO"] = pais(d.pop("PAIS PROCEDENCIA/DESTINO"))
    dig = d["POSICION"].astype(str).str.replace(r"\D", "", regex=True).str[:8]
    d["NCM_8"] = dig.where(dig.str.len() == 8).str.replace(r"^(\d{4})(\d{2})(\d{2})$", r"\1.\2.\3", regex=True).fillna("")
    resto = [c for c in d.columns if c not in ORDEN]
    assert not resto, f"columnas sin ubicar: {resto}"
    return d[[c for c in ORDEN if c in d.columns]]


def hoja_columnas(datos):
    return pd.DataFrame([(c,) + COLUMNAS[c] for c in datos.columns],
                        columns=["COLUMNA", "NOMBRE_EN_LA_DNIT", "DESCRIPCION"])


def notas_limpias(notas):
    cambios = {"FOB / KILO NETO": "FOB_USD / KILO_NETO", "IMPONIBLE GS": "IMPONIBLE_GS",
               "Valores en dólares, salvo IMPONIBLE_GS y los impuestos (DERECHO a OTROS), en guaraníes.":
               "Las columnas que terminan en _USD están en dólares; las que terminan en _GS, en guaraníes.",
               "Se quitaron TOTAL (= DERECHO + ISC + SERVICIO + RENTA + IVA + OTROS)":
               "Se quitaron TOTAL (= DERECHO_GS + ISC_GS + SERVICIO_GS + RENTA_GS + IVA_GS + OTROS_GS)",
               "'Pagó arancel' = DERECHO > 0": "'Pagó arancel' = DERECHO_GS > 0"}
    out = []
    for n in notas:
        for a, b in cambios.items():
            n = n.replace(a, b)
        out.append(n)
    extra = ("Columnas limpias (desde el 26/12/2026): nombres sin espacios, iguales en todos los años; país con una sola forma "
             "(código de 2 letras + nombre; la DNIT escribió algunos de dos maneras, por ejemplo «COLOMBIA» y «CO - COLOMBIA»); "
             "NCM_8 agregado; textos sin espacios sobrantes. Ningún valor cambió. La hoja «Columnas» explica cada una y su "
             "nombre original. Ojo: el código «NA» es Namibia; en R, Python o Stata, leerlo como texto y no como dato vacío.")
    return out + ([extra] if extra not in out else [])


def escribir(ruta, hojas):
    with pd.ExcelWriter(ruta, engine="xlsxwriter") as w:
        b = w.book
        b.formats[0].set_font_name("Calibri"); b.formats[0].set_font_size(10)
        for hoja, df in hojas.items():
            df.to_excel(w, sheet_name=hoja, index=False)
            if hoja != "Notas":
                w.sheets[hoja].freeze_panes(1, 0)
                w.sheets[hoja].autofilter(0, 0, len(df), len(df.columns) - 1)


def main(entrada, salida):
    salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(entrada).glob("DNIT_*_*.xlsx")):
        h = pd.read_excel(f, sheet_name=None, engine="calamine", dtype=object, keep_default_na=False, na_values=[""])
        antes = h["Datos"]
        d = limpiar(antes)
        assert len(d) == len(antes)
        for c in ("ORIGEN", "PROC_DESTINO"):
            assert not ((d["COD_PAIS_" + c] != "") & (d["PAIS_" + c].fillna("") == "")).any(), f"país sin nombre en {f.name}"
        fob = "FOB DOLAR" if "FOB DOLAR" in antes else "FOB_USD"
        assert abs(pd.to_numeric(antes[fob]).sum() - pd.to_numeric(d["FOB_USD"]).sum()) < 1
        hojas = {"Datos": d, "Columnas": hoja_columnas(d),
                 "Descripciones": h["Descripciones"].rename(columns=RENOMBRAR), "Regímenes": h["Regímenes"],
                 "Notas": pd.DataFrame({"Notas": notas_limpias([n for n in h["Notas"]["Notas"] if isinstance(n, str)])})}
        escribir(salida / f.name, hojas)
        sinc = (d["COD_PAIS_PROC_DESTINO"] == "").sum()
        print(f"{f.name}: {len(d):,} filas; sin código de país (destino/procedencia): {sinc}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
