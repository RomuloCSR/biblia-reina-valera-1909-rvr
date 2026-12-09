#!/usr/bin/env python3
"""Crea el zip para extraer en public_html del cPanel: arriba solo la carpeta biblia-reina-valera-1909-rvr/.
Usa '/' en los nombres (Compress-Archive de PowerShell 5.1 graba '\\', que falla en el Linux del servidor).
Uso: python3 -B scripts/fazer_zip.py [destino.zip]
Por defecto: _docs/biblia-reina-valera-1909-rvr-sitio-AAAA-MM-DD.zip (fuera del git)."""
import datetime
import os
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, "site")
PASTA = "biblia-reina-valera-1909-rvr"
hoje = datetime.date.today().isoformat()
DOCS = os.path.join(RAIZ, "_docs")
os.makedirs(DOCS, exist_ok=True)
destino = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DOCS, f"{PASTA}-sitio-{hoje}.zip")

n = 0
with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for d, subs, fs in os.walk(os.path.join(SITE, PASTA)):
        subs.sort()
        for f in sorted(fs):
            p = os.path.join(d, f)
            z.write(p, os.path.relpath(p, SITE).replace(os.sep, "/"))
            n += 1
with zipfile.ZipFile(destino) as z:
    nomes = z.namelist()
    ruins = [i for i in nomes if not i.startswith(PASTA + "/") or "\\" in i]
    topo = sorted({i.split("/", 1)[0] for i in nomes})
    erro = z.testzip()
print(f"{destino}: {n} archivos, {os.path.getsize(destino)/1024/1024:.2f} MB, arriba={topo}, nombres malos={len(ruins)}, testzip={erro}")
sys.exit(1 if ruins or erro or topo != [PASTA] else 0)
