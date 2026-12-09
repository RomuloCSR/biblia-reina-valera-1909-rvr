# Biblia Reina-Valera 1909 — Ortografía actualizada · Dominio público

**Versión 12/2026 · ortografía actualizada en diciembre de 2026**

Sitio gratis para leer en línea la **Biblia Reina-Valera 1909** con la ortografía puesta al día:
los 66 libros, 1189 capítulos y 31 102 versículos. Sin anuncios y sin registro.

- **Lea en línea:** [biblialivre.app.br/biblia-reina-valera-1909-rvr](https://www.biblialivre.app.br/biblia-reina-valera-1909-rvr/)
- **Texto:** Santa Biblia Reina-Valera 1909, de dominio público. Solo se actualizó la ortografía
  (por ejemplo, «fué» pasó a «fue»); las palabras y el sentido son los de 1909.
  Proyecto del texto: [reina-valera-1909-ortografia-actualizada](https://github.com/RomuloCSR/reina-valera-1909-ortografia-actualizada).
- El sitio copia el texto tal cual: un programa revisa que cada versículo sea idéntico a la fuente.

## Apps

El mismo texto, sin internet y sin anuncios (la sección de descarga está en el Inicio y en Acerca de):

| Sistema | Repositorio | Descarga directa |
|---|---|---|
| Android (celular) | [biblia-reina-valera-1909-rvr-celular-android-apk](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk) | [BibliaReinaValera1909.apk](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk/releases/latest/download/BibliaReinaValera1909.apk) |
| Windows (computadora) | [biblia-reina-valera-1909-rvr-windows-app](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app) | [BibliaReinaValera1909-Windows.zip](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app/releases/latest/download/BibliaReinaValera1909-Windows.zip) |
| Linux (computadora) | [biblia-reina-valera-1909-rvr-linux-app](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app) | [BibliaReinaValera1909-Linux.tar.gz](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app/releases/latest/download/BibliaReinaValera1909-Linux.tar.gz) |

## Qué tiene el sitio

- Inicio con los 66 libros (Antiguo y Nuevo Testamento), una página por libro y una por capítulo.
- Botones ‹ Ant. y Sig. › (y las flechas del teclado) para cambiar de capítulo.
- Toque un versículo para marcarlo; **Copiar** y **Enviar** llevan el capítulo o solo los versículos marcados.
- Cuatro colores, modo claro y oscuro, letra más grande o más pequeña (se guardan en el navegador).
- Acerca de, Política de privacidad, página 404 y `sitemap.xml`.
- Sección «Descargue la Biblia Reina-Valera 1909 gratis» con 3 botones (Android, Windows, Linux), solo en Inicio y Acerca de;
  Copiar y Enviar incluyen las páginas de las 3 apps.

## Carpetas

| Carpeta / archivo | Qué contiene |
|---|---|
| [fontes](fontes) | el texto (copia exacta, CC0). Vea [fontes/LEIA-ME.md](fontes/LEIA-ME.md) |
| [assets](assets) | estilo (CSS), JavaScript y el ícono |
| [scripts](scripts) | generador, verificador, prueba en el navegador y zip |
| [site/biblia-reina-valera-1909-rvr](site/biblia-reina-valera-1909-rvr) | el sitio listo (HTML estático), generado por el script |
| `atualizar-site.ps1` | hace los pasos 1 a 4 de una vez en Windows |
| `_docs/` | prints, informes y el zip (fuera del git) |

Los nombres de algunos scripts están en portugués (`gerar` = generar, `verificar` = revisar, `fazer_zip` = hacer el zip,
`fontes` = fuentes), igual que en los otros proyectos del autor.

## Cómo generar y probar

Requisitos: Python 3 (sin bibliotecas extra) y, para la prueba en el navegador, Node.js 22 con Microsoft Edge.
Ejecute los comandos dentro de la carpeta del repositorio:

| Paso | Comando | Qué hace |
|---|---|---|
| 1 | `python3 -B scripts/gerar_site.py` | genera el sitio en `site/biblia-reina-valera-1909-rvr/` |
| 2 | `python3 -B scripts/verificar_site.py` | revisa todo sin internet: cada versículo igual al VPL, 0 enlaces rotos, títulos, palabras prohibidas (debe dar `PASSOU`) |
| 3 | `node scripts/teste_navegador.js` | abre un Edge propio (perfil temporal, servidor 127.0.0.1), prueba los botones, 0 errores de JavaScript, prints en `_docs/prints/` (debe dar `PASSOU`) |
| 4 | `python3 -B scripts/fazer_zip.py` | crea el zip para el cPanel en `_docs/` (arriba solo la carpeta `biblia-reina-valera-1909-rvr/`) |

En Windows todo junto: `powershell -ExecutionPolicy Bypass -File atualizar-site.ps1`.
Con WSL: `wsl -e bash -c "cd /mnt/c/.../biblia-reina-valera-1909 && python3 -B scripts/gerar_site.py"`.

Para publicar: en el cPanel, suba el zip a `public_html`, extráigalo allí (acepte reemplazar) y borre el zip.

## ¿Encontró un error?

Avise solo por GitHub, en la pestaña [Issues](https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr/issues).
Escriba el libro, el capítulo, el versículo y lo que está mal.

## Licencia

Todo el proyecto (texto, código y páginas) está en el **dominio público**, bajo [CC0 1.0](LICENSE), igual que la
Bíblia Traduzida. Cualquiera puede copiar, usar, cambiar y publicar, sin pedir permiso.

## Donativos

Donativos voluntarios al ministerio por PayPal: rocosari@gmail.com
