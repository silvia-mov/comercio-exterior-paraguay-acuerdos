#!/bin/bash
# Un Excel compacto por año, con tablas dinámicas. Antes: python lee.py <carpeta datos de dnit-datos-anuales>
# Uso: bash python/compacto/hacer.sh 2025   (después, python python/compacto/verifica.py 2025)
# Requiere LibreOffice (soffice, python3-uno) y python/requirements.txt. PY y PYUNO permiten elegir el Python.
cd "$(dirname "$0")"; L=../../salidas/compacto/log/$1
"${PY:-python3}" -W ignore arma.py $1 >$L 2>&1 && "${PY:-python3}" escribe.py $1 >>$L 2>&1 && "${PYUNO:-/usr/bin/python3}" dinamica.py $1 >>$L 2>&1 && echo OK >>$L || echo FALLO >>$L
tail -n1 $L
