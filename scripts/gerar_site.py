#!/usr/bin/env python3
"""Genera el sitio estático de la Biblia Reina-Valera 1909 (ortografía actualizada), 09/12/2026.

Misma fórmula del sitio de la Bíblia Traduzida (biblia-traduzida/site/scripts/gerar_site.py).
Fuente única del texto (solo lectura): fontes/rv1909-actualizada/rv1909-ortografia-actualizada_vpl.txt
(formato "GEN 1:1 texto"). El texto se copia tal cual (solo escapado para HTML): no cambia NADA.
Nombres de los libros en español: scripts/livros_es.py.
Se puede repetir: cada ejecución borra y rehace toda la carpeta de salida.

Uso (WSL):  python3 -B scripts/gerar_site.py
Salida: site/biblia-reina-valera-1909/
"""
import html
import os
import re
import shutil
import sys

from livros_es import LIVROS, slug

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
VPL = os.path.join(RAIZ, "fontes", "rv1909-actualizada", "rv1909-ortografia-actualizada_vpl.txt")
ASSETS = os.path.join(RAIZ, "assets")
PASTA = "biblia-reina-valera-1909-rvr"
SAIDA = os.path.join(RAIZ, "site", PASTA)

BASE = f"https://www.biblialivre.app.br/{PASTA}/"
RAIZ_WEB = f"/{PASTA}/"  # solo en la página 404 (el servidor la abre en cualquier carpeta)
NOME = "Biblia Reina-Valera 1909"
CURTO = "Reina-Valera 1909"  # siempre con "1909" (la de 1960 tiene dueño)
LINHA = "Ortografía actualizada 12/2026 · Dominio público"  # "12/2026" siempre arriba, en todas las páginas
V = " · v.12/26"  # versión del texto en el <title> (donde cabe en 50 caracteres)
N_AT = 39
VERSAO_CSS = "20261209c"  # cambia en cada envío: el navegador busca el CSS/JS nuevo

GITHUB = "https://github.com/RomuloCSR"
REPO = f"https://github.com/RomuloCSR/{PASTA}"
ISSUES = REPO + "/issues"
TEXTO_PROJ = "https://github.com/RomuloCSR/reina-valera-1909-ortografia-actualizada"
QUIZ = "https://www.biblialivre.app.br/preguntas-biblicas/"
PAYPAL = "rocosari@gmail.com"
PAYPAL_LINHA = f"Donativos voluntarios al ministerio por PayPal: {PAYPAL}"
# Botones de descarga de las 3 apps 1.0 (misma forma de Preguntas Bíblicas). Solo en Inicio y Acerca de.
BAIXAR = [
    ("Android", "archivo .apk", "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk/releases/latest/download/BibliaReinaValera1909.apk"),
    ("Windows", "archivo .zip", "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app/releases/latest/download/BibliaReinaValera1909-Windows.zip"),
    ("Linux", "archivo .tar.gz", "https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app/releases/latest/download/BibliaReinaValera1909-Linux.tar.gz"),
]

E = html.escape


def ler_livros():
    """Lee el VPL y arma los 66 libros en el orden de livros_es.py."""
    versos = {}
    with open(VPL, "rb") as fh:
        linhas = fh.read().decode("utf-8").split("\n")
    if linhas and linhas[-1] == "":
        linhas.pop()
    for n, linha in enumerate(linhas, 1):
        m = re.match(r"^(\w{3}) (\d+):(\d+) (.*)$", linha)
        if not m:
            sys.exit(f"línea {n} fuera del formato VPL: {linha[:60]!r}")
        cod, c, v, t = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        cap = versos.setdefault(cod, {}).setdefault(c, {})
        if v in cap:
            sys.exit(f"versículo repetido {cod} {c}:{v}")
        cap[v] = t
    if len(linhas) != 31102:
        sys.exit(f"esperaba 31102 líneas, hay {len(linhas)}")
    livros = []
    for i, (_n, _pt, cod, nome, _ref) in enumerate(LIVROS):
        if cod not in versos:
            sys.exit("libro sin texto: " + cod)
        caps = versos.pop(cod)
        ordem = sorted(caps)
        if ordem != list(range(1, len(ordem) + 1)):
            sys.exit("capítulos que faltan o fuera de orden en " + cod)
        livros.append({
            "i": i, "cod": cod, "nome": nome, "slug": slug(nome),
            "t": 1 if i < N_AT else 2,
            "caps": [sorted(caps[c].items()) for c in ordem],
        })
    if versos:
        sys.exit("códigos VPL sin libro: " + ", ".join(versos))
    if len(livros) != 66 or len({l["slug"] for l in livros}) != 66:
        sys.exit("se esperaban 66 libros con nombres de carpeta distintos")
    return livros


def pag_livro(livro):
    return f"libro-de-{livro['slug']}.html"


def pag_cap(livro, c):
    return f"{livro['slug']}{c}.html"


def curto(*opcoes, limite):
    for o in opcoes:
        if len(o) <= limite:
            return o
    sys.exit("texto demasiado largo: " + opcoes[-1])


def cabeca(titulo, desc, url, prefixo, tipo="website", indexar=True):
    canon = (f'<link rel="canonical" href="{url}">\n' if indexar
             else '<meta name="robots" content="noindex">\n')
    return (
        '<!DOCTYPE html>\n<html lang="es" data-cor="padrao" data-modo="claro">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{E(titulo)}</title>\n"
        f'<meta name="description" content="{E(desc)}">\n'
        + canon +
        f'<meta property="og:type" content="{tipo}">\n'
        '<meta property="og:locale" content="es_419">\n'
        f'<meta property="og:site_name" content="{E(NOME)}">\n'
        f'<meta property="og:title" content="{E(titulo)}">\n'
        f'<meta property="og:description" content="{E(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta property="og:image" content="{BASE}imagens/icone.png">\n'
        '<meta name="theme-color" content="#3700B3">\n'
        f'<link rel="icon" href="{prefixo}imagens/icone.png" type="image/png">\n'
        f'<link rel="stylesheet" href="{prefixo}css/estilo.css?v={VERSAO_CSS}">\n'
        f'<script src="{prefixo}js/site.js?v={VERSAO_CSS}"></script>\n'
        f'<script src="{prefixo}js/relogio.js?v={VERSAO_CSS}" defer></script>\n'
        "</head>\n<body>\n"
        '<a class="pular" href="#conteudo">Ir al texto</a>\n'
    )


def banner():
    # PADRAO-SITES.md, ítem 2: barra de fecha y hora, después el banner morado (aquí, de Preguntas Bíblicas).
    return ('<div id="data-hora" class="data-hora" aria-live="off"></div>\n'
            f'<a class="banner-arc" href="{QUIZ}">Novedad: <strong>Preguntas Bíblicas</strong>, '
            "1338 preguntas de los 66 libros, con pista y versículo. Jugar gratis &rarr;</a>\n")


def topo(prefixo, onde):
    return (
        banner()
        + '<header class="topo">\n'
        + f'<a class="logo" href="{prefixo}index.html" title="Inicio"><img src="{prefixo}imagens/icone.png" '
        f'width="44" height="44" alt="{E(NOME)} - Inicio"></a>\n'
        + '<div class="info">\n'
        # "Reina-Valera 1909" no se parte en el celular (el "1909" no queda solo en otra línea)
        f'<p class="marca"><a href="{prefixo}index.html">Biblia <span class="junto">Reina-Valera 1909</span></a></p>\n'
        f'<p class="edicao">{E(LINHA)}</p>\n'
        f'<p class="onde">{onde}</p>\n</div>\n'
        '<button class="icone js-so" type="button" data-acao="cor" '
        'title="Color: Original, Azul, Vino o Verde" aria-label="Cambiar el color"><span class="amostra"></span></button>\n'
        '<button class="icone js-so" type="button" data-acao="modo" '
        'title="Modo: claro u oscuro" aria-label="Cambiar entre modo claro y oscuro">◐</button>\n'
        f'<a class="botao icone" href="{prefixo}acerca-de.html" title="Acerca de esta Biblia" '
        'aria-label="Acerca de esta Biblia"><span class="info-i">i</span></a>\n'
        "</header>\n"
    )


def baixar(idt):
    """Sección 'Descargue la Biblia Reina-Valera 1909 gratis' (3 botones). Solo en Inicio y Acerca de."""
    botoes = "".join(
        f'<li><a class="botao" href="{u}" rel="noopener">{n}<small>{E(sub)}</small></a></li>\n'
        for n, sub, u in BAIXAR
    )
    return (
        f'<section class="bloco-baixar" aria-labelledby="{idt}">\n'
        f'<h2 id="{idt}">Descargue la Biblia Reina-Valera 1909 gratis</h2>\n'
        "<p>Las apps tienen el mismo texto, funcionan sin internet y no tienen anuncios.</p>\n"
        f'<ul class="baixar-apps">\n{botoes}</ul>\n'
        '<p class="nota-pequena">Android: descargue el archivo .apk y tóquelo para instalar.</p>\n'
        "</section>\n"
    )


def rodape(prefixo):
    return (
        '<footer class="rodape">\n'
        f'<p><a class="botao" href="{GITHUB}" target="_blank" rel="noopener noreferrer">'
        'Vea todos los proyectos en GitHub (código abierto, para que usted lo compruebe) <span aria-hidden="true">→</span></a></p>\n'
        '<p class="rodape-aberto">Proyecto abierto: github.com/RomuloCSR</p>\n'
        f'<p class="rodape-aberto">{E(PAYPAL_LINHA)}</p>\n'
        f'<p><a class="botao contorno" href="{prefixo}politica-de-privacidad.html">Política de privacidad</a></p>\n'
        "</footer>\n</body>\n</html>\n"
    )


def seletores(prefixo, livro=None, cap=None):
    if livro is None:
        return (
            '<nav class="seletores" aria-label="Testamentos">\n'
            '<a class="botao" href="#at">Antiguo Testamento</a>\n'
            '<a class="botao" href="#nt">Nuevo Testamento</a>\n</nav>\n'
        )
    t = "at" if livro["t"] == 1 else "nt"
    sigla = "AT" if livro["t"] == 1 else "NT"
    nome_t = "Antiguo Testamento" if livro["t"] == 1 else "Nuevo Testamento"
    capb = (f'<a class="botao" href="{pag_livro(livro)}" title="Elegir el capítulo">Cap. {cap}</a>\n'
            if cap else '<span class="botao ativo" aria-current="page">Capítulos</span>\n')
    return (
        '<nav class="seletores" aria-label="Elegir testamento, libro y capítulo">\n'
        f'<a class="botao" href="{prefixo}index.html#{t}" title="{nome_t}">{sigla}</a>\n'
        f'<a class="botao" href="{pag_livro(livro)}" title="Elegir el capítulo">{E(livro["nome"])}</a>\n'
        f"{capb}</nav>\n"
    )


def voltar():
    return '<nav class="seletores" aria-label="Volver">\n<a class="botao" href="index.html">‹ Inicio</a>\n</nav>\n'


def href_cap(de_livro, para_livro, c):
    if de_livro["slug"] == para_livro["slug"]:
        return pag_cap(para_livro, c)
    return f"../{para_livro['slug']}/{pag_cap(para_livro, c)}"


def verso_html(v, t):
    if t.strip():
        return f'<p id="v{v}"><span class="num">[{v}]</span> {E(t, quote=False)}</p>\n'
    # Versículo sin texto en la fuente (18 casos; el texto está en el versículo vecino). El número queda, con una nota.
    return (f'<p id="v{v}"><span class="num">[{v}]</span> '
            '<span class="nota">(sin texto en este versículo en la fuente)</span></p>\n')


def pagina_capitulo(livros, livro, c):
    pre = "../"
    nome = livro["nome"]
    ref = f"{nome} {c}"
    url = f"{BASE}{livro['slug']}/{pag_cap(livro, c)}"
    titulo = curto(f"{ref} | {NOME}{V}", f"{ref} | {CURTO}{V}", f"{ref} | {NOME}", f"{ref} | {CURTO}", limite=50)
    desc = curto(f"{ref} en la {NOME}, con ortografía actualizada.",
                 f"{ref} en la {NOME}, ortografía actualizada.",
                 f"{ref}, {NOME}, ortografía actualizada.",
                 f"{ref}, {NOME}.", limite=70)
    i = livro["i"]
    if c > 1:
        ant = (href_cap(livro, livro, c - 1), f"{nome} {c - 1}")
    elif i > 0:
        lv = livros[i - 1]
        ant = (href_cap(livro, lv, len(lv["caps"])), f"{lv['nome']} {len(lv['caps'])}")
    else:
        ant = None
    if c < len(livro["caps"]):
        prox = (href_cap(livro, livro, c + 1), f"{nome} {c + 1}")
    elif i < 65:
        lv = livros[i + 1]
        prox = (href_cap(livro, lv, 1), f"{lv['nome']} 1")
    else:
        prox = None
    versos = "".join(verso_html(v, t) for v, t in livro["caps"][c - 1])

    def lado(par, rotulo, cls):
        if not par:
            return f'<span class="botao desligado {cls}" aria-disabled="true">{rotulo}</span>\n'
        rel = "prev" if cls == "ant" else "next"
        return f'<a class="botao {cls}" href="{par[0]}" rel="{rel}" title="{E(par[1])}">{rotulo}</a>\n'
    return (
        cabeca(titulo, desc, url, pre, "article")
        + topo(pre, f"{E(nome)} • Capítulo {c}")
        + seletores(pre, livro, c)
        + f'<main id="conteudo" class="leitura">\n<h1>{E(ref)}</h1>\n<div class="texto">\n{versos}</div>\n</main>\n'
        + '<nav class="barra-baixo" aria-label="Capítulos">\n'
        + lado(ant, "‹ Ant.", "ant")
        + '<button class="meio js-so" type="button" data-acao="menor" title="Letra más pequeña" aria-label="Letra más pequeña">A−</button>\n'
        + '<button class="meio js-so" type="button" data-acao="maior" title="Letra más grande" aria-label="Letra más grande">A+</button>\n'
        + '<button class="js-so" type="button" data-acao="copiar" title="Copiar el capítulo o los versículos marcados">Copiar</button>\n'
        + '<button class="js-so" type="button" data-acao="enviar" title="Enviar el capítulo o los versículos marcados">Enviar</button>\n'
        + lado(prox, "Sig. ›", "prox")
        + "</nav>\n"
        + rodape(pre)
    )


def pagina_livro(livro):
    pre = "../"
    nome = livro["nome"]
    n = len(livro["caps"])
    url = f"{BASE}{livro['slug']}/{pag_livro(livro)}"
    ln = f"Libro de {nome}"
    pl = f"{n} capítulo{'s' if n > 1 else ''}"
    titulo = curto(f"{ln} | {NOME}{V}", f"{ln} | {CURTO}{V}", f"{ln} | {NOME}", f"{ln} | {CURTO}", limite=50)
    desc = curto(f"{ln}: {pl} en la {NOME}, para leer en línea.",
                 f"{ln}: {pl} en la {NOME}.",
                 f"{ln}: {pl}, {CURTO}.", limite=70)
    caps = "".join(f'<li><a class="botao" href="{pag_cap(livro, c)}">{c}</a></li>\n' for c in range(1, n + 1))
    return (
        cabeca(titulo, desc, url, pre)
        + topo(pre, f"{E(nome)} • {pl}")
        + seletores(pre, livro)
        + f'<main id="conteudo" class="painel">\n<h1>{E(ln)}</h1>\n<p class="dica">Elija el capítulo:</p>\n'
        + f'<ul class="grade caps">\n{caps}</ul>\n</main>\n'
        + rodape(pre)
    )


def pagina_inicio(livros):
    pre = ""
    desc = curto("Lea en línea la Biblia Reina-Valera 1909: los 66 libros, gratis.", limite=70)

    def grade(t):
        return "".join(
            f'<li><a class="botao" href="{l["slug"]}/{pag_livro(l)}">{E(l["nome"])}</a></li>\n'
            for l in livros if l["t"] == t
        )
    return (
        cabeca(curto(f"{NOME}{V}", limite=50), desc, BASE, pre)
        + topo(pre, "66 libros • Antiguo y Nuevo Testamento")
        + seletores(pre)
        + '<main id="conteudo" class="painel">\n'
        + f'<h1 class="so-leitor">{E(NOME)}, ortografía actualizada</h1>\n'
        + f'<section id="at" aria-labelledby="t-at">\n<h2 id="t-at">Antiguo Testamento</h2>\n<ul class="grade livros">\n{grade(1)}</ul>\n</section>\n'
        + f'<section id="nt" aria-labelledby="t-nt">\n<h2 id="t-nt">Nuevo Testamento</h2>\n<ul class="grade livros">\n{grade(2)}</ul>\n</section>\n'
        + baixar("t-baixar")
        + "</main>\n"
        + rodape(pre)
    )


def pagina_sobre():
    pre = ""
    url = BASE + "acerca-de.html"
    return (
        cabeca(f"Acerca de | {NOME}{V}", "Qué es esta Biblia Reina-Valera 1909 y cómo avisar un error.", url, pre)
        + topo(pre, "Acerca de esta Biblia")
        + voltar()
        + '<main id="conteudo" class="painel sobre">\n<h1>Acerca de esta Biblia</h1>\n'
        + "<p><b>Versión 12/2026: la ortografía fue actualizada en diciembre de 2026.</b></p>\n"
        + f"<p><b>{E(NOME)}</b> – {E(LINHA)}</p>\n"
        + "<p>Versión del texto: 12/2026</p>\n"
        + "<h2>Qué es</h2>\n"
        + "<p>Es la Santa Biblia Reina-Valera 1909, de dominio público. Solo se puso al día la ortografía "
        "(por ejemplo, «fué» pasó a «fue»). Las palabras y el sentido son los mismos de 1909.</p>\n"
        + "<p>Los 66 libros, 1189 capítulos y 31 102 versículos. Gratis, sin anuncios y sin registro.</p>\n"
        + "<h2>De dónde viene el texto</h2>\n"
        + "<p>El texto viene del proyecto abierto «Reina-Valera 1909, ortografía actualizada» (dominio público, CC0).</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{TEXTO_PROJ}" target="_blank" rel="noopener noreferrer">Ver el proyecto del texto</a>\n</div>\n'
        + "<h2>Proyecto abierto</h2>\n"
        + f"<p>github.com/RomuloCSR/{PASTA}</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{REPO}" target="_blank" rel="noopener noreferrer">Abrir GitHub</a>\n</div>\n'
        + "<p>¿Encontró un error? Avise solo por GitHub, en la pestaña Issues.</p>\n"
        + f'<div class="acoes">\n<a class="botao contorno" href="{ISSUES}" target="_blank" rel="noopener noreferrer">'
        'Avisar un error en GitHub <span aria-hidden="true">→</span></a>\n</div>\n'
        + "<h2>Donativos</h2>\n"
        + f"<p>{E(PAYPAL_LINHA)}</p>\n"
        + baixar("t-baixar")
        + "</main>\n"
        + rodape(pre)
    )


def pagina_politica():
    pre = ""
    url = BASE + "politica-de-privacidad.html"
    return (
        cabeca(curto(f"Política de privacidad | {CURTO}{V}", f"Privacidad | {CURTO}{V}", limite=50),
               "Privacidad en la Biblia Reina-Valera 1909: sin registro ni anuncios.", url, pre)
        + topo(pre, "Política de privacidad")
        + voltar()
        + '<main id="conteudo" class="painel sobre">\n<h1>Política de privacidad</h1>\n'
        + "<p>Última actualización: 9 de diciembre de 2026</p>\n"
        + "<h2>Resumen</h2>\n"
        + f"<p>Este sitio ({BASE.replace('https://', '')}) no tiene registro, ni inicio de sesión, ni formularios, "
        "y no pide su correo. No muestra anuncios y no carga nada de otras empresas: sin cookies de terceros, "
        "sin rastreo, sin analítica.</p>\n"
        + "<h2>Lo que queda en su dispositivo</h2>\n"
        + "<p>Si usted elige otro color, el modo oscuro u otro tamaño de letra, esa elección se guarda solo en su "
        "propio navegador (localStorage). No contiene datos personales y no se nos envía. Para borrarla, borre "
        "los datos de este sitio en su navegador.</p>\n"
        + "<h2>Registros del servidor</h2>\n"
        + "<p>Como cualquier sitio web, el servidor de alojamiento puede guardar registros técnicos de cada visita "
        "(como la dirección IP, la fecha y la hora, y el tipo de navegador) para la seguridad y el funcionamiento. "
        "No los usamos para identificarle ni rastrearle, y no los vendemos ni compartimos.</p>\n"
        + "<h2>Donativos</h2>\n"
        + f"<p>Los donativos son voluntarios y se hacen por PayPal ({PAYPAL}), en el propio sitio de PayPal y bajo "
        "la política de privacidad de PayPal. Este sitio no maneja ningún dato de pago.</p>\n"
        + "<h2>Enlaces a otros sitios</h2>\n"
        + "<p>Los botones a GitHub y a Preguntas Bíblicas abren otras páginas, que tienen sus propias políticas.</p>\n"
        + "<h2>Sus derechos</h2>\n"
        + "<p>Según la Ley General de Protección de Datos de Brasil (LGPD, Ley 13.709/2018) y leyes semejantes, "
        "usted puede pedir la confirmación, el acceso, la corrección o el borrado de datos personales. Como este "
        "sitio no recoge datos personales, normalmente no hay nada que entregar, pero usted siempre puede escribirnos.</p>\n"
        + f"<p>Contacto: {PAYPAL}</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{ISSUES}" target="_blank" rel="noopener noreferrer">Abrir las Issues en GitHub</a>\n'
        + '</div>\n</main>\n'
        + rodape(pre)
    )


def pagina_404():
    """El servidor la abre en cualquier carpeta (.htaccess ErrorDocument): enlaces con el camino completo."""
    pre = RAIZ_WEB
    return (
        cabeca(f"Página no encontrada | {CURTO}{V}", "La página que usted buscó no existe en este sitio.",
               BASE + "404.html", pre, indexar=False)
        + topo(pre, "Página no encontrada")
        + '<main id="conteudo" class="painel sobre">\n<h1>Página no encontrada</h1>\n'
        + "<p>La página que usted buscó no existe o cambió de lugar.</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{pre}index.html">Ir al inicio</a>\n'
        + f'<a class="botao contorno" href="{pre}index.html#nt">Elegir un libro</a>\n</div>\n'
        + "</main>\n"
        + rodape(pre)
    )


def pagina_redir(destino, canonico, rotulo):
    """index.html mínimo de carpeta: abrir la carpeta lleva a la página correcta (sin 403). Fuera del sitemap."""
    return (
        '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{E(rotulo)}</title>\n"
        '<meta name="robots" content="noindex">\n'
        f'<link rel="canonical" href="{canonico}">\n'
        f'<meta http-equiv="refresh" content="0; url={destino}">\n'
        "</head>\n<body>\n"
        f'<p><a href="{destino}">{E(rotulo)}</a></p>\n'
        "</body>\n</html>\n"
    )


def sitemap(urls):
    corpo = "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{corpo}</urlset>\n")


def gravar(rel, texto):
    caminho = os.path.join(SAIDA, rel)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "wb") as fh:
        fh.write(texto.encode("utf-8"))


def main():
    livros = ler_livros()
    if os.path.isdir(SAIDA):
        shutil.rmtree(SAIDA)
    os.makedirs(SAIDA)
    for sub in ("css", "js", "imagens"):
        shutil.copytree(os.path.join(ASSETS, sub), os.path.join(SAIDA, sub))
        gravar(f"{sub}/index.html", pagina_redir("../index.html", BASE, NOME))
    urls = [BASE, BASE + "acerca-de.html", BASE + "politica-de-privacidad.html"]
    gravar("index.html", pagina_inicio(livros))
    gravar("acerca-de.html", pagina_sobre())
    gravar("politica-de-privacidad.html", pagina_politica())
    gravar("404.html", pagina_404())
    gravar(".htaccess", f"ErrorDocument 404 {RAIZ_WEB}404.html\n")
    total_caps = total_versos = vazios = 0
    for lv in livros:
        gravar(f"{lv['slug']}/{pag_livro(lv)}", pagina_livro(lv))
        gravar(f"{lv['slug']}/index.html", pagina_redir(
            pag_livro(lv), f"{BASE}{lv['slug']}/{pag_livro(lv)}", f"Libro de {lv['nome']}"))
        urls.append(f"{BASE}{lv['slug']}/{pag_livro(lv)}")
        for c in range(1, len(lv["caps"]) + 1):
            gravar(f"{lv['slug']}/{pag_cap(lv, c)}", pagina_capitulo(livros, lv, c))
            urls.append(f"{BASE}{lv['slug']}/{pag_cap(lv, c)}")
            total_caps += 1
            total_versos += len(lv["caps"][c - 1])
            vazios += sum(1 for _, t in lv["caps"][c - 1] if not t.strip())
    gravar("sitemap.xml", sitemap(urls))
    # robots.txt: Google solo lee el de la raíz del dominio; este queda como referencia del sitemap.
    gravar("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    print(f"libros=66 capitulos={total_caps} versiculos={total_versos} (sin texto en la fuente: {vazios}) urls={len(urls)}")
    os.makedirs(os.path.join(RAIZ, "_docs"), exist_ok=True)
    with open(os.path.join(RAIZ, "_docs", "libros-urls.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("codigo_vpl\tnombre\tcarpeta\tpagina_del_libro\tcapitulos\tprimer_capitulo\n")
        for lv in livros:
            fh.write(f"{lv['cod']}\t{lv['nome']}\t{lv['slug']}/\t{pag_livro(lv)}\t{len(lv['caps'])}\t{pag_cap(lv, 1)}\n")


if __name__ == "__main__":
    main()
