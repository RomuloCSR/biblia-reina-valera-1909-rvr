// Prueba real en Microsoft Edge (headless), sin dependencias: Node 22 + Chrome DevTools Protocol.
// (Misma base del teste_navegador.js de Preguntas Bíblicas.)
// Levanta un servidor solo local (127.0.0.1) con la carpeta site/, abre un Edge PROPIO (perfil temporal)
// y prueba: Inicio, libro, Juan 3, anterior/siguiente, flechas, marcar + Copiar, Enviar (celular),
// colores, modo oscuro, A+/A−, Acerca de, Política de privacidad, 404, sin JavaScript,
// y la sección de descarga de las 3 apps (solo en Inicio y Acerca de).
// Al final cierra SOLO el Edge que abrió (por su propio proceso); no toca ningún otro programa.
// Prints: _docs/prints/ (celular 412x915 y PC 1360x768).
// Uso (Windows):  node scripts\teste_navegador.js      Salida: _docs/teste-navegador.txt
"use strict";
const http = require("http");
const fs = require("fs");
const path = require("path");
const os = require("os");
const { spawn } = require("child_process");

const PASTA = "biblia-reina-valera-1909-rvr";
const RAIZ = path.dirname(__dirname);
const SITE = path.join(RAIZ, "site");
const OUT = path.join(RAIZ, "_docs", "prints");
const PORTA = 8793, DEPURA = 9336;
const ORIGEM = `http://127.0.0.1:${PORTA}/${PASTA}/`;
const SITE_URL = `https://www.biblialivre.app.br/${PASTA}/`;
const REPO = `https://github.com/RomuloCSR/${PASTA}`;
const EDGE = path.join(process.env["ProgramFiles(x86)"] || "C:\\Program Files (x86)", "Microsoft", "Edge", "Application", "msedge.exe");
const UA_CEL = "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36";
const TIPOS = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".png": "image/png", ".xml": "application/xml", ".txt": "text/plain; charset=utf-8" };
const CEL = { w: 412, h: 915 };
// Sección de descarga de las 3 apps (solo Inicio y Acerca de)
const BOTOES_APPS = "Array.from(document.querySelectorAll('.baixar-apps a')).map(a => a.textContent + ' ' + a.href).join(' | ')";
const BOTOES_ESPERADO = [
  "Androidarchivo .apk https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk/releases/latest/download/BibliaReinaValera1909.apk",
  "Windowsarchivo .zip https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app/releases/latest/download/BibliaReinaValera1909-Windows.zip",
  "Linuxarchivo .tar.gz https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app/releases/latest/download/BibliaReinaValera1909-Linux.tar.gz"].join(" | ");
const TITULO_BAIXAR = "Descargue la Biblia Reina-Valera 1909 gratis";
const REPOS_APPS = ["Android (celular): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk",
  "Windows (computadora): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app",
  "Linux (computadora): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app"];
const SECAO_OK = `(${BOTOES_APPS}) === ${JSON.stringify(BOTOES_ESPERADO)} && document.getElementById('t-baixar').textContent === ${JSON.stringify(TITULO_BAIXAR)}`
  + " && /Las apps tienen el mismo texto, funcionan sin internet y no tienen anuncios\\./.test(document.querySelector('.bloco-baixar').textContent)"
  + " && /Android: descargue el archivo \\.apk y tóquelo para instalar\\./.test(document.querySelector('.bloco-baixar').textContent)";
const SEM_APPS = "!document.querySelector('.baixar-apps') && !/\\.apk|releases|Descargue/i.test(document.documentElement.outerHTML)";

const log = [];
let falhas = 0;
function dizer(s) { console.log(s); log.push(s); }
function conferir(ok, txt) { if (!ok) falhas++; dizer((ok ? "  OK    " : "  FALHA ") + txt); }
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------- servidor local (404 igual al .htaccess del servidor) ----------
const servidor = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0].split("#")[0]);
  if (p.endsWith("/")) p += "index.html";
  const arq = path.normalize(path.join(SITE, p));
  if (!arq.startsWith(SITE) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) {
    res.writeHead(404, { "Content-Type": TIPOS[".html"] });
    fs.createReadStream(path.join(SITE, PASTA, "404.html")).pipe(res);
    return;
  }
  res.writeHead(200, { "Content-Type": TIPOS[path.extname(arq)] || "application/octet-stream" });
  fs.createReadStream(arq).pipe(res);
});

// ---------- CDP ----------
let ws, seq = 0;
const pend = new Map(), ouvintes = [];
function cdp(method, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((ok, erro) => pend.set(id, { ok, erro }));
}
function evento(nome, ms = 15000) {
  return new Promise((ok, erro) => {
    const t = setTimeout(() => erro(new Error("tiempo agotado: " + nome)), ms);
    ouvintes.push({ nome, f: (p) => { clearTimeout(t); ok(p); } });
  });
}
async function js(expr) {
  const r = await cdp("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error("JS: " + (r.exceptionDetails.exception && r.exceptionDetails.exception.description || r.exceptionDetails.text));
  return r.result.value;
}
async function abrir(url) {
  const carregou = evento("Page.loadEventFired");
  await cdp("Page.navigate", { url });
  await carregou;
  await espera(300);
}
async function captura(nome) {
  const r = await cdp("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(OUT, nome + ".png"), Buffer.from(r.data, "base64"));
  dizer("  print " + path.join(OUT, nome + ".png"));
}
let UA_PC = "";
async function tela(tipo) {
  const cel = tipo !== "pc";
  await cdp("Emulation.setDeviceMetricsOverride", cel ? { width: CEL.w, height: CEL.h, deviceScaleFactor: 1, mobile: true }
    : { width: 1360, height: 768, deviceScaleFactor: 1, mobile: false });
  await cdp("Emulation.setTouchEmulationEnabled", cel ? { enabled: true, maxTouchPoints: 5 } : { enabled: false });
  await cdp("Emulation.setUserAgentOverride", { userAgent: cel ? UA_CEL : UA_PC });
}
const texto = (sel) => `(function(){var e=document.querySelector(${JSON.stringify(sel)});return e?e.textContent:null;})()`;
const clicar = (sel) => js(`document.querySelector(${JSON.stringify(sel)}).click()`).then(() => espera(200));
const semRolagem = "document.documentElement.scrollWidth <= innerWidth";

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  for (const f of fs.readdirSync(OUT)) if (f.endsWith(".png")) fs.unlinkSync(path.join(OUT, f));
  await new Promise((r) => servidor.listen(PORTA, "127.0.0.1", r));
  const perfil = fs.mkdtempSync(path.join(os.tmpdir(), "rv1909-edge-"));
  const edge = spawn(EDGE, ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
    `--remote-debugging-port=${DEPURA}`, `--user-data-dir=${perfil}`, "about:blank"], { stdio: "ignore" });
  dizer("Edge propio de la prueba: PID " + edge.pid);
  const erros = [];
  try {
    let alvo = null;
    for (let i = 0; i < 50 && !alvo; i++) {
      await espera(200);
      try { alvo = (await (await fetch(`http://127.0.0.1:${DEPURA}/json/list`)).json()).find((t) => t.type === "page"); } catch (e) { /* abriendo */ }
    }
    if (!alvo) throw new Error("Edge no abrió");
    ws = new WebSocket(alvo.webSocketDebuggerUrl);
    await new Promise((ok, erro) => { ws.onopen = ok; ws.onerror = erro; });
    ws.onmessage = (m) => {
      const d = JSON.parse(m.data);
      if (d.id && pend.has(d.id)) { const p = pend.get(d.id); pend.delete(d.id); d.error ? p.erro(new Error(d.error.message)) : p.ok(d.result); return; }
      if (d.method === "Runtime.exceptionThrown") erros.push(d.params.exceptionDetails.exception ? d.params.exceptionDetails.exception.description.split("\n")[0] : d.params.exceptionDetails.text);
      if (d.method === "Runtime.consoleAPICalled" && d.params.type === "error") erros.push("console.error: " + JSON.stringify(d.params.args.map((a) => a.value)));
      if (d.method === "Log.entryAdded" && d.params.entry.level === "error" && !esperado404(d.params.entry.url)) erros.push("log: " + d.params.entry.text + " " + (d.params.entry.url || ""));
      if (d.method) for (let i = ouvintes.length - 1; i >= 0; i--) if (ouvintes[i].nome === d.method) ouvintes.splice(i, 1)[0].f(d.params);
    };
    await cdp("Page.enable");
    await cdp("Runtime.enable");
    await cdp("Log.enable");
    const versao = await cdp("Browser.getVersion");
    UA_PC = versao.userAgent.replace("HeadlessChrome", "Chrome");
    dizer("Edge: " + versao.product + " | sitio en " + ORIGEM);

    // ===================== PC 1360x768 =====================
    dizer("\nPC 1360x768");
    await tela("pc");
    await abrir(ORIGEM);
    await js("localStorage.clear()");
    await abrir(ORIGEM);
    conferir(await js("document.title") === "Biblia Reina-Valera 1909 · v.12/26", "título del Inicio: " + await js("document.title"));
    conferir(await js("document.documentElement.lang") === "es", "lang es");
    conferir(await js(texto(".marca")) === "Biblia Reina-Valera 1909" && await js(texto(".edicao")) === "Ortografía actualizada 12/2026 · Dominio público",
      "arriba: " + await js(texto(".marca")) + " / " + await js(texto(".edicao")));
    conferir(/^[a-záéíóúñ]+, \d{1,2} de [a-z]+ de \d{4} - \d{1,2}:\d\d/.test(await js(texto("#data-hora"))), "barra de fecha y hora en español: " + await js(texto("#data-hora")));
    conferir(await js("document.querySelector('.banner-arc').href") === "https://www.biblialivre.app.br/preguntas-biblicas/"
      && /^Novedad: Preguntas Bíblicas, 1338 preguntas de los 66 libros, con pista y versículo\. Jugar gratis →$/.test(await js(texto(".banner-arc"))),
      "banner morado: " + await js(texto(".banner-arc")));
    conferir(await js("document.querySelectorAll('#at .grade a').length") === 39 && await js("document.querySelectorAll('#nt .grade a').length") === 27, "Inicio: 39 libros AT + 27 NT");
    conferir(await js("document.querySelector('.rodape').textContent.indexOf('Donativos voluntarios al ministerio por PayPal: rocosari@gmail.com') >= 0")
      && await js("!/PIX|ARC-1911|Windows|Android|Linux/.test(document.querySelector('.rodape').textContent)"), "pie: GitHub, Proyecto abierto, PayPal, Política; sin PIX ni apps");
    conferir(await js(SECAO_OK), "Inicio: sección de descarga con 3 botones: " + await js(BOTOES_APPS));
    await captura("inicio-pc");
    await clicar('#nt a[href="juan/libro-de-juan.html"]');
    await espera(300);
    conferir(await js(texto("h1")) === "Libro de Juan" && await js("document.querySelectorAll('.grade.caps a').length") === 21, "Libro de Juan: 21 capítulos");
    await clicar('.grade.caps a[href="juan3.html"]');
    await espera(300);
    conferir(await js(texto("h1")) === "Juan 3" && await js("document.querySelectorAll('.texto p[id]').length") === 36, "Juan 3: 36 versículos");
    conferir(await js(SEM_APPS), "Juan 3: sin sección de descarga (solo en Inicio y Acerca de)");
    // Juan 3:16 en la pantalla = línea "JOH 3:16" del VPL
    const vpl = fs.readFileSync(path.join(RAIZ, "fontes", "rv1909-actualizada", "rv1909-ortografia-actualizada_vpl.txt"), "utf8")
      .split("\n").find((l) => l.startsWith("JOH 3:16 ")).slice("JOH 3:16 ".length);
    conferir(await js(texto("#v16")) === "[16] " + vpl, "Juan 3:16 igual al VPL: " + await js(texto("#v16")));
    await captura("juan-3-pc");
    // anterior / siguiente y flechas
    conferir(await js("document.querySelector('.barra-baixo a.ant').getAttribute('href')") === "juan2.html"
      && await js("document.querySelector('.barra-baixo a.prox').getAttribute('href')") === "juan4.html", "Juan 3: ‹ Ant. = juan2, Sig. › = juan4");
    let carregou = evento("Page.loadEventFired");
    await cdp("Input.dispatchKeyEvent", { type: "keyDown", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39 });
    await cdp("Input.dispatchKeyEvent", { type: "keyUp", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39 });
    await carregou; await espera(200);
    conferir(await js(texto("h1")) === "Juan 4", "flecha → lleva a Juan 4");
    await abrir(ORIGEM + "malaquias/malaquias4.html");
    conferir(await js("document.querySelector('.barra-baixo a.prox').getAttribute('href')") === "../mateo/mateo1.html", "Malaquías 4 → Mateo 1");
    await abrir(ORIGEM + "genesis/genesis1.html");
    conferir(await js("!!document.querySelector('.barra-baixo .ant.desligado')"), "Génesis 1: sin anterior");
    await abrir(ORIGEM + "apocalipsis/apocalipsis22.html");
    conferir(await js("!!document.querySelector('.barra-baixo .prox.desligado')"), "Apocalipsis 22: sin siguiente");
    // marcar + Copiar
    await abrir(ORIGEM + "juan/juan3.html");
    await js("window.__copiado=null; navigator.clipboard.writeText=function(t){window.__copiado=t;return Promise.resolve();}");
    await clicar("#v16"); await clicar("#v17");
    await clicar('[data-acao="copiar"]');
    const cop = await js("window.__copiado") || "";
    conferir(cop.startsWith("Juan 3:16,17\n\n[16] Porque de tal manera") && cop.includes(SITE_URL + "juan/juan3.html")
      && cop.includes("Proyecto abierto: " + REPO + "\n") && cop.includes("PayPal: rocosari@gmail.com") && !/PIX|1960|releases|\.apk/.test(cop)
      && cop.includes(SITE_URL + "juan/juan3.html\n\nDescargue la app:\n" + REPOS_APPS.join("\n") + "\n")
      && cop.indexOf(REPOS_APPS[2]) < cop.indexOf("PayPal") && cop.includes("12/2026"),
      "Copiar con 2 versículos marcados (referencia, enlace, 3 páginas de las apps, proyecto, 12/2026, PayPal)");
    conferir(await js(texto("#aviso")) === "Versículos copiados", "aviso: " + await js(texto("#aviso")));
    dizer("  texto copiado:\n    " + cop.split("\n").join("\n    "));
    await clicar("#v16"); await clicar("#v17");
    await clicar('[data-acao="copiar"]');
    conferir((await js("window.__copiado") || "").startsWith("Juan 3\n\n[1] ") && await js(texto("#aviso")) === "Capítulo copiado", "Copiar sin marcar: capítulo entero");
    // letra
    const f0 = await js("parseFloat(getComputedStyle(document.querySelector('.texto')).fontSize)");
    await clicar('[data-acao="maior"]');
    const f1 = await js("parseFloat(getComputedStyle(document.querySelector('.texto')).fontSize)");
    await clicar('[data-acao="menor"]');
    conferir(f1 === f0 + 2 && await js("localStorage.getItem('rv1909-fonte')") === String(f0), `A+ / A−: ${f0} → ${f1} → ${f0} px`);
    // colores y modo
    const seqc = [];
    for (let i = 0; i < 4; i++) { await clicar('[data-acao="cor"]'); seqc.push(await js("document.documentElement.getAttribute('data-cor')")); }
    conferir(seqc.join(",") === "azul,vinho,verde,padrao", "botón de color: " + seqc.join(" → "));
    await clicar('[data-acao="cor"]');
    await abrir(ORIGEM + "acerca-de.html");
    conferir(await js("document.documentElement.getAttribute('data-cor')") === "azul", "el color sigue en otra página");
    await clicar('[data-acao="cor"]'); await clicar('[data-acao="cor"]'); await clicar('[data-acao="cor"]');
    await clicar('[data-acao="modo"]');
    conferir(await js("document.documentElement.getAttribute('data-modo')") === "escuro" && await js("localStorage.getItem('rv1909-modo')") === "escuro", "modo oscuro encendido y guardado");
    await captura("acerca-de-oscuro-pc");
    await clicar('[data-acao="modo"]');
    // Acerca de
    const corpo = await js("document.querySelector('main').textContent");
    conferir(await js(`!!document.querySelector('main a[href="${REPO}"]')`), "Acerca de: enlace al repositorio de este sitio");
    conferir(await js(`!!document.querySelector('main a[href="${REPO}/issues"]')`) && corpo.includes("¿Encontró un error? Avise solo por GitHub, en la pestaña Issues."), "Acerca de: errores solo por GitHub Issues");
    conferir(await js(`!!document.querySelector('main a[href="https://github.com/RomuloCSR/reina-valera-1909-ortografia-actualizada"]')`), "Acerca de: enlace al proyecto del texto");
    conferir(corpo.includes("Donativos voluntarios al ministerio por PayPal: rocosari@gmail.com") && !/PIX/.test(corpo), "Acerca de: PayPal, sin PIX");
    conferir(await js(texto("main h1 + p")) === "Versión 12/2026: la ortografía fue actualizada en diciembre de 2026." && corpo.includes("Versión del texto: 12/2026"),
      "Acerca de: Versión 12/2026 y Versión del texto");
    conferir(await js(SECAO_OK), "Acerca de: sección de descarga con 3 botones");
    await abrir(ORIGEM + "politica-de-privacidad.html");
    conferir(/No muestra anuncios/.test(await js("document.body.textContent")) && await js(SEM_APPS), "Política de privacidad: sin anuncios y sin sección de descarga");
    // 404
    await abrir(ORIGEM + "no-existe/pagina.html");
    conferir(await js(texto("h1")) === "Página no encontrada" && await js("document.styleSheets.length>0 && document.styleSheets[0].cssRules.length>50")
      && await js("document.querySelector('main a').getAttribute('href')") === `/${PASTA}/index.html`, "404 en otra carpeta: título, estilos y enlace al inicio");

    // ===================== Celular 412x915 =====================
    dizer(`\nCelular ${CEL.w}x${CEL.h}`);
    await tela("celular");
    await abrir(ORIGEM);
    await js("localStorage.clear()");
    await abrir(ORIGEM);
    conferir(await js("innerWidth") === CEL.w, "ancho de la pantalla: " + await js("innerWidth") + " px");
    conferir(await js(semRolagem), "Inicio sin desplazamiento lateral");
    const lin = await js("(function(e){return e.offsetHeight/parseFloat(getComputedStyle(e).fontSize)})(document.querySelector('.edicao'))");
    conferir(lin < 3.2, "celular: línea «12/2026» arriba en 1-2 líneas (alto/letra = " + lin.toFixed(2) + ")");
    await captura("inicio-celular");
    await js("document.getElementById('t-baixar').scrollIntoView({block: 'start'})");
    await espera(200);
    conferir(await js("(function(r){return r.top>=0 && r.bottom<=innerHeight})(document.querySelector('.baixar-apps').getBoundingClientRect())"),
      "celular: los 3 botones de descarga caben en la pantalla");
    await captura("descarga-celular");
    await abrir(ORIGEM + "juan/juan3.html");
    conferir(await js(semRolagem), "Juan 3 sin desplazamiento lateral");
    await captura("juan-3-celular");
    await js("window.__enviado=null; Object.defineProperty(navigator,'share',{configurable:true,value:function(d){window.__enviado=d;return Promise.resolve();}})");
    await clicar("#v16");
    await clicar('[data-acao="enviar"]');
    const env = await js("window.__enviado") || {};
    conferir(env.title === "Juan 3:16 - Biblia Reina-Valera 1909" && (env.text || "").includes(SITE_URL + "juan/juan3.html"), "Enviar (celular): abrió compartir con " + env.title);
    await abrir(ORIGEM + "acerca-de.html");
    conferir(await js(semRolagem), "Acerca de sin desplazamiento lateral");
    await captura("acerca-de-celular");
    await abrir(ORIGEM + "salmos/salmos119.html");
    conferir(await js(semRolagem), "Salmos 119 sin desplazamiento lateral");

    // ===================== Sin JS =====================
    dizer("\nSin JavaScript (PC)");
    await tela("pc");
    await cdp("Emulation.setScriptExecutionDisabled", { value: true });
    await abrir(ORIGEM + "juan/juan3.html");
    conferir(await js("document.querySelectorAll('.texto p[id]').length") === 36 && await js("getComputedStyle(document.querySelector('.js-so')).display") === "none"
      && await js("!!document.querySelector('.barra-baixo a.prox')"), "sin JS: el texto y anterior/siguiente aparecen; los botones de JS se esconden");
    await cdp("Emulation.setScriptExecutionDisabled", { value: false });
    await abrir(ORIGEM + "juan/juan3.html");
    conferir(await js("getComputedStyle(document.querySelector('.js-so')).display") !== "none", "con JS: botones visibles");

    dizer("\nErrores de JavaScript en las páginas: " + erros.length + (erros.length ? " " + erros.join(" | ") : ""));
    if (erros.length) falhas++;
  } finally {
    try { ws && ws.close(); } catch (e) { /* */ }
    edge.kill();  // solo el Edge que esta prueba abrió
    servidor.close();
    await espera(800);
    try { fs.rmSync(perfil, { recursive: true, force: true }); } catch (e) { /* Edge puede retener la carpeta */ }
  }
  dizer("\nRESULTADO: " + (falhas ? `FALHOU (${falhas})` : "PASSOU"));
  fs.writeFileSync(path.join(RAIZ, "_docs", "teste-navegador.txt"), log.join("\n") + "\n", "utf8");
  process.exit(falhas ? 1 : 0);
}

// El 404 de la prueba "no-existe/pagina.html" es esperado (el servidor responde 404 con la página 404).
function esperado404(url) { return !!url && url.indexOf("/no-existe/") >= 0; }

main().catch((e) => { dizer("ERROR: " + e.stack); fs.writeFileSync(path.join(RAIZ, "_docs", "teste-navegador.txt"), log.join("\n") + "\n", "utf8"); process.exit(2); });
