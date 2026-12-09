#!/usr/bin/env python3
"""Revisa el sitio generado de la Biblia Reina-Valera 1909 (misma base del verificar_site.py de la Bíblia Traduzida).

1. Versículos: cada página de capítulo, sin el HTML, comparada byte a byte con el VPL
   (fontes/rv1909-actualizada/rv1909-ortografia-actualizada_vpl.txt). 31 102 líneas, ninguna falta ni sobra.
2. 66 libros y 1189 capítulos con página.
3. Enlaces internos (href/src relativos y anclas): 0 rotos.
4. <title> <= 50 y description <= 70, únicos; canonical; sitemap; todas las carpetas con index.html; 404.
5. Palabras prohibidas en los textos del sitio (no en los versículos): niño/niña/niños/niñez/infancia,
   1960, NVI, PIX, vosotros, otras versiones protegidas, anuncios, YouTube, sponsored; "Reina-Valera" siempre con "1909";
   el único correo es el de PayPal.
   Apps: solo los 3 botones de descarga (Inicio y Acerca de, en ninguna otra página) y las 3 páginas
   de las apps en Copiar/Enviar; cualquier otro enlace de app queda prohibido.
6. HTML básico: doctype, lang="es", charset, 1 h1, etiquetas abiertas y cerradas en orden.
Salida: _docs/verificacao.txt
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from livros_es import LIVROS  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
VPL = os.path.join(RAIZ, "fontes", "rv1909-actualizada", "rv1909-ortografia-actualizada_vpl.txt")
PASTA = "biblia-reina-valera-1909-rvr"
SITE = os.path.join(RAIZ, "site", PASTA)
BASE = f"https://www.biblialivre.app.br/{PASTA}/"
PAYPAL = "rocosari@gmail.com"
VAZIAS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

PROIBIDOS = [
    ("correo que no es el de PayPal", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|mailto:", re.I)),
    ("niño/niña/niñez/infancia", re.compile(r"ni[ñn][oa]s?\b|ni[ñn]ez|infancia", re.I)),
    ("1960", re.compile(r"1960")),
    ("NVI y otras versiones protegidas", re.compile(r"\b(NVI|NTV|RVR|RVC|LBLA|NBLA|DHH|TLA|RV60|RV95)\b")),
    ("PIX", re.compile(r"\bPIX\b", re.I)),
    ("vosotros", re.compile(r"vosotros", re.I)),
    ("Reina-Valera sin 1909", re.compile(r"Reina[- ]Valera(?! 1909)(?!-1909)", re.I)),
    ("YouTube", re.compile(r"youtube|youtu\.be", re.I)),
    ("rel=sponsored", re.compile(r"sponsored", re.I)),
    ("anuncio (AdSense)", re.compile(r"adsbygoogle|ca-pub-", re.I)),
]
# Apps (09/12/2026): solo se aceptan los 3 botones de descarga (Inicio y Acerca de) y las 3 páginas
# de las apps en el texto de Copiar/Enviar (js/site.js). Cualquier otro enlace o texto de app queda prohibido.
APPS = re.compile(r"\.apk\b|\bAPK\b|/releases/|\.tar\.gz|-windows-app|-linux-app|android-app|celular-android"
                  r"|descargu?e la app|descargar la app", re.I)
BAIXAR = [
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk/releases/latest/download/BibliaReinaValera1909.apk",
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app/releases/latest/download/BibliaReinaValera1909-Windows.zip",
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app/releases/latest/download/BibliaReinaValera1909-Linux.tar.gz",
]
REPOS_APPS = [
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk",
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app",
    "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app",
]
APPS_PERMITIDO = ["Android: descargue el archivo .apk y tóquelo para instalar.", "archivo .apk", "archivo .tar.gz",
                  "Descargue la app:"]
PAGINAS_BOTOES = ("index.html", "acerca-de.html")
TITULO_BAIXAR = "Descargue la Biblia Reina-Valera 1909 gratis"


def sem_apps_permitidos(t):
    for s in BAIXAR + REPOS_APPS + APPS_PERMITIDO:  # los más largos primero (descarga antes del repositorio)
        t = t.replace(s, "")
    return t


class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids = [], set()
        self.titulo = self.desc = self.canon = None
        self.h1 = ""
        self.n_h1 = 0
        self.noindex, self.refresh = False, None
        self.doctype = False
        self.lang = self.charset = None
        self.pilha, self.erros_tags = [], []
        self.versos = []
        self._em, self._v, self._ign, self._buf = None, None, 0, []
        self._texto = False

    def handle_decl(self, d):
        if d.lower() == "doctype html":
            self.doctype = True

    def handle_starttag(self, tag, at):
        a = dict(at)
        if tag not in VAZIAS:
            self.pilha.append(tag)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta" and "charset" in a:
            self.charset = a["charset"]
        if "id" in a:
            if a["id"] in self.ids:
                self.erros_tags.append("id repetido " + a["id"])
            self.ids.add(a["id"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canon = a.get("href")
        else:
            for k in ("href", "src"):
                if k in a:
                    self.links.append(a[k])
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", ""):
            self.noindex = True
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.refresh = a.get("content", "").split("url=", 1)[-1]
            self.links.append(self.refresh)
        if tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content")
        if tag == "title":
            self._em = "title"; self._buf = []
        if tag == "h1":
            self.n_h1 += 1
            self._em = "h1"; self._buf = []
        if tag == "div" and a.get("class") == "texto":
            self._texto = True
        if self._texto and tag == "p" and a.get("id", "").startswith("v"):
            self._v = int(a["id"][1:]); self._buf = []
        if self._v is not None and tag == "span" and a.get("class") in ("num", "nota"):
            self._ign += 1

    def handle_endtag(self, tag):
        if tag in VAZIAS:
            return
        if not self.pilha or self.pilha[-1] != tag:
            self.erros_tags.append(f"</{tag}> fuera de orden (abierta: {self.pilha[-1] if self.pilha else '-'})")
        else:
            self.pilha.pop()
        if tag == "title" and self._em == "title":
            self.titulo = "".join(self._buf); self._em = None
        if tag == "h1" and self._em == "h1":
            self.h1 = "".join(self._buf); self._em = None
        if tag == "span" and self._ign:
            self._ign -= 1
        if tag == "p" and self._v is not None:
            t = "".join(self._buf)
            if not t.startswith(" "):
                self.erros_tags.append(f"versículo {self._v} sin espacio después del número")
            # versículo vacío: solo queda el espacio antes de la nota
            self.versos.append((self._v, t[1:].rstrip(" ") if not t[1:].strip() else t[1:]))
            self._v = None
        if tag == "div" and self._texto:
            self._texto = False

    def handle_data(self, d):
        if self._em:
            self._buf.append(d)
        elif self._v is not None and not self._ign:
            self._buf.append(d)


def main():
    rel = []
    def dizer(s=""):
        print(s); rel.append(s)

    # ---------- fuente (VPL) ----------
    nome_de = {cod: nome for _n, _pt, cod, nome, _r in LIVROS}
    fonte, ordem_fonte, caps_fonte = {}, [], set()
    linhas = open(VPL, "rb").read().decode("utf-8").split("\n")
    if linhas and linhas[-1] == "":
        linhas.pop()
    for linha in linhas:
        m = re.match(r"^(\w{3}) (\d+):(\d+) (.*)$", linha)
        if not m:
            sys.exit("línea fuera del formato VPL: " + linha[:60])
        k = (nome_de[m.group(1)], int(m.group(2)), int(m.group(3)))
        fonte[k] = m.group(4)
        ordem_fonte.append(k)
        caps_fonte.add(k[:2])
    nomes = [l[3] for l in LIVROS]
    vazios = sum(1 for t in fonte.values() if not t.strip())
    dizer(f"Fuente VPL: {len(linhas)} líneas, {len(fonte)} versículos ({vazios} sin texto), {len(nomes)} libros, {len(caps_fonte)} capítulos")

    # ---------- páginas ----------
    paginas = [os.path.join(d, f) for d, _, fs in os.walk(SITE) for f in fs]
    htmls = [p for p in paginas if p.endswith(".html")]
    lidos = {}
    for p in htmls:
        r = Leitor()
        r.feed(open(p, "rb").read().decode("utf-8"))
        r.close()
        lidos[p] = r
    p404 = os.path.join(SITE, "404.html")
    site_v, caps_site, livros_site = {}, set(), set()
    titulos, descs, problemas, quebrados, fora, html_ruim = {}, {}, [], [], set(), []
    redir = {p: r for p, r in lidos.items() if r.noindex and p != p404}
    for p, r in redir.items():
        relp = os.path.relpath(p, SITE).replace(os.sep, "/")
        alvo = os.path.normpath(os.path.join(os.path.dirname(p), r.refresh or ""))
        if not (relp.endswith("index.html") and r.refresh and os.path.isfile(alvo)):
            problemas.append(f"index de carpeta malo: {relp}")
    for p, r in lidos.items():
        relp = os.path.relpath(p, SITE).replace(os.sep, "/")
        falhas = list(r.erros_tags)
        if not r.doctype: falhas.append("sin doctype")
        if r.lang != "es": falhas.append("lang")
        if (r.charset or "").lower() != "utf-8": falhas.append("charset")
        if r.pilha: falhas.append("etiquetas sin cerrar: " + ",".join(r.pilha))
        if not r.titulo: falhas.append("sin title")
        if p not in redir and r.n_h1 != 1: falhas.append(f"{r.n_h1} h1")
        if falhas:
            html_ruim.append(f"{relp}: {'; '.join(falhas[:3])}")
        if p in redir:
            continue
        if p == p404:
            if not r.noindex or r.canon:
                problemas.append("404 debe tener noindex y no tener canonical")
        else:
            esperado = BASE if relp == "index.html" else BASE + relp
            if r.canon != esperado:
                problemas.append(f"canonical {relp}: {r.canon}")
        titulos.setdefault(r.titulo, []).append(relp)
        descs.setdefault(r.desc, []).append(relp)
        if r.titulo is None or len(r.titulo) > 50:
            problemas.append(f"title > 50 ({len(r.titulo or '')}): {relp}")
        if r.desc is None or len(r.desc) > 70:
            problemas.append(f"description > 70 ({len(r.desc or '')}): {relp}")
        if re.match(r"^([^/]+)/libro-de-\1\.html$", relp):
            livros_site.add(r.h1[len("Libro de "):])
        m = re.match(r"^([^/]+)/\1(\d+)\.html$", relp)
        if m:
            nome, c = r.h1.rsplit(" ", 1)
            if c != m.group(2):
                problemas.append(f"h1 no coincide con la URL: {relp}")
            caps_site.add((nome, int(c)))
            for v, t in r.versos:
                k = (nome, int(c), v)
                if k in site_v:
                    problemas.append(f"versículo repetido {k}")
                site_v[k] = t
        for l in r.links:
            u = urlsplit(l)
            if u.scheme or l.startswith("//"):
                continue
            if u.path.startswith("/"):  # 404.html: camino completo desde la raíz del dominio
                if not u.path.startswith(f"/{PASTA}/"):
                    quebrados.append(f"{relp} -> {l} (fuera de la carpeta)")
                    continue
                alvo = os.path.normpath(os.path.join(SITE, unquote(u.path[len(PASTA) + 2:])))
            else:
                alvo = os.path.normpath(os.path.join(os.path.dirname(p), unquote(u.path))) if u.path else p
            if u.path.endswith("/") or os.path.isdir(alvo):
                alvo = os.path.join(alvo, "index.html")
            if not os.path.abspath(alvo).startswith(os.path.abspath(SITE) + os.sep):
                fora.add(os.path.relpath(alvo, os.path.dirname(SITE)).replace(os.sep, "/"))
                continue
            if not os.path.isfile(alvo):
                quebrados.append(f"{relp} -> {l}")
                continue
            if u.fragment and alvo.endswith(".html"):
                if u.fragment not in lidos[os.path.normpath(alvo)].ids:
                    quebrados.append(f"{relp} -> {l} (ancla)")

    # ---------- versículos ----------
    faltando = [k for k in ordem_fonte if k not in site_v]
    a_mais = [k for k in site_v if k not in fonte]
    diferentes = [k for k in ordem_fonte if k in site_v and site_v[k].encode("utf-8") != fonte[k].encode("utf-8")]
    dizer(f"Sitio: {len(site_v)} versículos en {len(caps_site)} páginas de capítulo")
    dizer(f"Versículos que faltan: {len(faltando)} | sobran: {len(a_mais)} | diferentes del VPL: {len(diferentes)}")
    for k in (faltando + a_mais + diferentes)[:20]:
        dizer(f"  {k}")
    falta_livro = [n for n in nomes if n not in livros_site]
    falta_cap = sorted(caps_fonte - caps_site)
    dizer(f"Libros: {len(livros_site)} de {len(nomes)} | capítulos: {len(caps_site)} de {len(caps_fonte)} | faltan: {len(falta_livro)} libros, {len(falta_cap)} capítulos")
    n_links = sum(len(r.links) for r in lidos.values())
    dizer(f"Enlaces internos: {n_links} revisados, rotos: {len(quebrados)}")
    for q in quebrados[:20]:
        dizer("  " + q)
    dizer("Enlaces fuera de la carpeta: " + (", ".join(sorted(fora)) or "ninguno"))
    rep_t = {k: v for k, v in titulos.items() if len(v) > 1}
    rep_d = {k: v for k, v in descs.items() if len(v) > 1}
    dizer(f"Títulos repetidos: {len(rep_t)} | descripciones repetidas: {len(rep_d)}")
    dizer(f"Problemas de title/description/canonical: {len(problemas)}")
    for q in problemas[:20]:
        dizer("  " + q)
    dizer(f"HTML básico con problema: {len(html_ruim)} de {len(htmls)} páginas")
    for q in html_ruim[:20]:
        dizer("  " + q)

    # ---------- palabras prohibidas (textos del sitio; los versículos quedan fuera) ----------
    achados = []
    for p in paginas:
        if os.path.basename(p) == ".htaccess" or p.endswith((".html", ".css", ".js", ".xml", ".txt")):
            texto = open(p, "rb").read().decode("utf-8")
            sem_biblia = re.sub(r'<div class="texto">.*?</div>', "", texto, flags=re.S)
            for rot, rx in PROIBIDOS:
                for m in rx.finditer(sem_biblia):
                    if rot.startswith("correo") and m.group(0) == PAYPAL:
                        continue
                    achados.append(f"{rot}: {os.path.relpath(p, SITE)} -> {m.group(0)}")
    dizer(f"Prohibidos (niño/infancia, 1960, NVI, PIX, vosotros, Reina-Valera sin 1909, otro correo, anuncios...): {len(achados)}")
    for q in achados[:20]:
        dizer("  " + q)

    # ---------- apps: solo los 3 botones (Inicio y Acerca de) y las 3 páginas en Copiar/Enviar ----------
    textos = {}
    for p in paginas:
        if p.endswith((".html", ".css", ".js", ".xml", ".txt")) or os.path.basename(p) == ".htaccess":
            textos[p] = re.sub(r'<div class="texto">.*?</div>', "", open(p, "rb").read().decode("utf-8"), flags=re.S)
    rel_s = lambda p: os.path.relpath(p, SITE).replace(os.sep, "/")
    # en el CSS solo se ignoran los comentarios /* ... */ (citan el layout del APK; el lector no los ve)
    sem_coment = lambda p, t: re.sub(r"/\*.*?\*/", "", t, flags=re.S) if p.endswith(".css") else t
    apps_fora = sorted(rel_s(p) for p, t in textos.items() if APPS.search(sem_apps_permitidos(sem_coment(p, t))))
    dizer(f"Apps fuera de los 3 botones y de las 3 páginas de las apps: {len(apps_fora)} {apps_fora[:10]}")
    sem_botoes = [n for n in PAGINAS_BOTOES
                  if [textos[os.path.join(SITE, n)].count(f'href="{u}"') for u in BAIXAR] != [1, 1, 1]
                  or TITULO_BAIXAR not in textos[os.path.join(SITE, n)]]
    com_botoes = sorted(rel_s(p) for p, t in textos.items() if p.endswith(".html")
                        and (any(u in t for u in BAIXAR) or "baixar-apps" in t) and rel_s(p) not in PAGINAS_BOTOES)
    dizer(f"Sección de descarga (3 botones) en Inicio y Acerca de: falta en {sem_botoes} | en otras páginas: {com_botoes[:10]}")
    sjs = textos[os.path.join(SITE, "js", "site.js")]
    sem_repos = [u for u in REPOS_APPS if u not in sjs] + ([] if "Descargue la app:" in sjs else ["Descargue la app:"])
    dizer(f"Copiar/Enviar (js/site.js): páginas de las 3 apps; faltan: {sem_repos}")

    # ---------- sitemap, 404 y carpetas ----------
    sm = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    canon = sorted(r.canon for p, r in lidos.items() if p not in redir and p != p404)
    sm_ok = sorted(locs) == canon and len(locs) == 3 + 66 + 1189
    dizer(f"Sitemap: {len(locs)} URLs; iguales a los canonical de las {len(canon)} páginas: {sm_ok}")
    ht = open(os.path.join(SITE, ".htaccess"), encoding="utf-8").read().strip()
    ht_ok = ht == f"ErrorDocument 404 /{PASTA}/404.html" and os.path.isfile(p404)
    dizer(f"404: 404.html y .htaccess correctos: {ht_ok}")
    sem_index = [os.path.relpath(d, SITE) for d, _, fs in os.walk(SITE) if "index.html" not in fs]
    dizer(f"Carpetas: {sum(1 for _ in os.walk(SITE))}, sin index.html: {len(sem_index)} {sem_index}")
    soltos = [f for f in os.listdir(os.path.dirname(SITE)) if f != os.path.basename(SITE)]
    dizer(f"Archivos sueltos fuera de {PASTA}/: {len(soltos)} {soltos}")

    total = sum(os.path.getsize(p) for p in paginas)
    maior = sorted(((os.path.getsize(p), p) for p in htmls), reverse=True)
    dizer(f"Archivos: {len(paginas)} ({len(htmls)} HTML) | total {total/1024/1024:.2f} MB")
    dizer("Páginas más grandes: " + "; ".join(f"{os.path.relpath(p, SITE)} {s/1024:.1f} KB" for s, p in maior[:3]))

    ok = (len(linhas) == 31102 and len(caps_fonte) == 1189 and sm_ok and ht_ok
          and not (faltando or a_mais or diferentes or quebrados or problemas or rep_t or rep_d
                   or html_ruim or achados or apps_fora or sem_botoes or com_botoes or sem_repos or sem_index or soltos or falta_livro or falta_cap))
    dizer("RESULTADO: " + ("PASSOU" if ok else "FALHOU"))
    os.makedirs(os.path.join(RAIZ, "_docs"), exist_ok=True)
    with open(os.path.join(RAIZ, "_docs", "verificacao.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rel) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
