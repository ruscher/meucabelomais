#!/usr/bin/env python3
"""Cria um ZIP determinístico (datas fixas, ordem estável) sem depender do binário `zip`.
Uso: python3 scripts/lib/zip.py SAIDA.zip PASTA_BASE arquivo1 [arquivo2 ...]  (caminhos relativos à pasta base)"""
import sys
import zipfile
from pathlib import Path

saida, base, *arquivos = sys.argv[1:]
with zipfile.ZipFile(saida, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for nome in sorted(arquivos):
        info = zipfile.ZipInfo(nome, date_time=(2026, 11, 16, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, (Path(base) / nome).read_bytes())
