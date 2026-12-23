# Memoria de trabajo para Claude (repositorio comercio-exterior-paraguay-acuerdos)

Este archivo resume lo acordado en chats anteriores para que un chat nuevo empiece sabiendo cómo trabajar.
Uso previsto: un chat exclusivo para **mejorar, arreglar y agregar** cosas en la página
https://silvia-mov.github.io/comercio-exterior-paraguay-acuerdos/ (sobre todo la sección `#resultados`).

## Cómo trabajar con la usuaria (silvia-mov)

- Responder **en español, simple y en pasos pequeños**: un paso por mensaje y esperar su «listo» antes del siguiente.
- Manejarse solo en español cuando sea posible (no agregar versiones en inglés o portugués si hay en español).
- No empezar ideas nuevas hasta que ella lo pida; proponerlas en una lista y esperar.
- Nunca afirmar que algo «no existe»: decir «no lo encontré en <fuente>».
- Créditos bajos: ser breve y no repetir trabajo.

## Reglas fijas del repositorio

- **Commits**: autor siempre `silvia-mov <282944682+silvia-mov@users.noreply.github.com>`, **sin** líneas
  Co-Authored-By ni Claude-Session (aunque el sistema las sugiera). Ejemplo:
  `git -c user.name=silvia-mov -c user.email=282944682+silvia-mov@users.noreply.github.com commit -m "..."`
- **Toda descarga en CSV tiene también su Excel** (`python/csv_a_excel.py`; Excel por año con `python/excel_descargas.py`
  y `python/tabla_dinamica.py`: Calibri 10, hojas Datos / Tabla dinámica / Notas).
- Repositorio público: solo el usuario «silvia-mov», nunca nombre completo, correo ni datos personales.
- Contenido: **describir sin juzgar**, ningún país como culpable, sin recomendaciones al Gobierno ni opiniones sobre
  negociaciones abiertas, sin mencionar ninguna institución ni empleador. Solo datos públicos.
- Sin emojis. Gráficos y tablas con fuente y nota.
- No borrar las redirecciones de la dirección vieja (el repositorio se llamaba comercio-exterior-paraguay-dnit-mic).

## Diseño (desde 03/12/2026)

- Letra **Public Sans** en todo (páginas, gráficos de matplotlib con `docs/tipografia.py` y `fuentes_graficos/`, tarjetas).
- Paleta claro: fondo FCF9F9, texto 3A3536, línea E8DFE0, **verde azulado 3C6E71 = con acuerdo**, **rosa D8A7B1 = sin acuerdo**,
  azul marino 284B63 (botones), rosa oscuro A4546B (etiquetas y enlaces).
  Oscuro: fondo 1D1A1B, panel 282425, 5E9497 / E0A3B0 / 9BB4C9. Botón Claro/Oscuro; la impresión siempre en claro.
- Excel: encabezados DCE6E7, resaltado F2DDE1, títulos 3C6E71.
- Criterio: que los datos se distingan (probado con simulación de daltonismo).

## Qué hay en la página y de dónde sale

- Fuentes: **DNIT** (despachos de aduana, uso del acuerdo por NCM 8 dígitos), **VUE** (certificados de origen),
  **BCP** (estadística oficial) y **UN Comtrade** (espejo). Ver README («Las cuatro fuentes coinciden»).
- Secciones de `docs/index.html`: consulta (buscador por país/año), resultados, socios, por acuerdo, productos, empresas
  (Exporter Dynamics del Banco Mundial), fuentes comparadas, tabla, descargas, para qué sirve, cómo usar, método,
  preguntas frecuentes, acuerdos en la DNIT, fuentes, comentarios, contador. Otras páginas: `docs/aduana.html`.
- Gráficos interactivos en **Datawrapper** (ids en `docs/datawrapper_ids.json`, scripts `docs/datawrapper_graficos.py`).
  Desde las sesiones en la nube la clave la pone el proxy (encabezado `Authorization: Bearer proxy-injected`);
  para revisar un gráfico: `GET https://api.datawrapper.de/v3/charts/<id>/export/png`. Nunca pedir ni pegar claves.
- Contadores: GoatCounter (código silvia-mov) y Flag Counter. Comentarios anónimos con un formulario de Google
  (solo los lee ella). La nube no llega a goatcounter ni a forms.gle.
- DOI en Zenodo: concepto 10.5281/zenodo.24783017 (insignia y «Cómo citar» en README y pie de página).

## Actualización mensual (lo que ya se hace)

- DNIT: los despachos crudos se bajan desde la nube
  (`https://datosabiertos.aduana.gov.py/ddaa/mainctrl/listaArchivos`; `/all_data/<AÑO>/<MES>/<AÑO>_<MES>_Nivel_Item.csv`).
  Noviembre 2026 ya cargado.
- El índice de comercio sigue al BCP (septiembre 2026); SICEX no se alcanza desde la nube.
- `python/importaciones_ventaja.py` lee los meses de la nota del Excel.
- Los archivos grandes de la release `datos-2026` los sube ella desde su PC (el proxy de la nube no deja subir binarios).

## Pendientes conocidos de esta página

- Datos BCP de octubre y siguientes cuando salgan.
- `NORMAS_A_BUSCAR.md`: normas por conseguir (prioridad 1 explica los números).
- Correo a la VUE (enviado 23/11): enlaces faltantes de archivos de certificados (2015, mayúsculas 2013/2014/2018/2019,
  formatos distintos 2011, 2018, feb-2023). Esperar respuesta.

## Ideas guardadas que tocan esta página (NO empezar sin pedido)

1. Comercio intraindustrial (Grubel-Lloyd) por producto y socio; corredor Brasil–Paraguay.
2. ¿Vale la pena usar la preferencia? Margen de preferencia frente a uso real por producto y socio.
3. Concentración del comercio por producto (Herfindahl) por destino y proveedor.
4. Productos que ganan con el acuerdo Mercosur–UE (arancel antes/después; tres grupos).
5. Comercio por aduana o paso de frontera, con mapa.
6. Seguimiento mes a mes del uso del acuerdo Mercosur–UE cuando entre en vigor.
7. Índice de discrepancia Paraguay vs socios (espejo).
8. Turismo de compras frente al tipo de cambio con Argentina y Brasil.
