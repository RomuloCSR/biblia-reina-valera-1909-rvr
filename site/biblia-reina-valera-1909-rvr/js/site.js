/* Biblia Reina-Valera 1909 (mismo JS del sitio de la Bíblia Traduzida) — JS opcional: color (Original, Azul, Vino, Verde),
   modo (claro/oscuro) y tamaño de la letra, guardados en el navegador (localStorage).
   Sin este archivo el texto aparece igual, en color Original claro; solo desaparecen los botones de color, modo, A−/A+, Copiar y Enviar. */
(function () {
  "use strict";
  var raiz = document.documentElement;
  var CORES = ["padrao", "azul", "vinho", "verde"];
  var NOMES = { padrao: "Original", azul: "Azul", vinho: "Vino", verde: "Verde" };
  var MODOS = ["claro", "escuro"];
  var NOMES_MODO = { claro: "claro", escuro: "oscuro" };
  var SITIO = "Biblia Reina-Valera 1909";
  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  raiz.classList.add("js");
  var cor = ler("rv1909-cor");
  if (CORES.indexOf(cor) < 0) cor = "padrao";
  var modo = ler("rv1909-modo");
  if (MODOS.indexOf(modo) < 0) modo = "claro";
  raiz.setAttribute("data-cor", cor);
  raiz.setAttribute("data-modo", modo);
  var fonte = parseInt(ler("rv1909-fonte"), 10);
  if (fonte >= 14 && fonte <= 40) raiz.style.setProperty("--fonte", fonte + "px");

  function rotular() {
    var b = document.querySelector('[data-acao="cor"]');
    if (b) b.setAttribute("aria-label", "Cambiar el color (ahora: " + NOMES[cor] + ")");
    var m = document.querySelector('[data-acao="modo"]');
    if (m) m.setAttribute("aria-label", "Cambiar el modo (ahora: " + NOMES_MODO[modo] + ")");
  }
  document.addEventListener("DOMContentLoaded", rotular);

  function fonteAtual() {
    var el = document.querySelector(".texto");
    return el ? Math.round(parseFloat(getComputedStyle(el).fontSize)) : 18;
  }
  function mudarFonte(d) {
    var n = Math.max(14, Math.min(40, fonteAtual() + d));
    raiz.style.setProperty("--fonte", n + "px");
    guardar("rv1909-fonte", n);
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-acao]");
    if (!b) return;
    var a = b.getAttribute("data-acao");
    if (a === "cor") {
      cor = CORES[(CORES.indexOf(cor) + 1) % CORES.length];
      raiz.setAttribute("data-cor", cor);
      guardar("rv1909-cor", cor);
      rotular();
    } else if (a === "modo") {
      modo = modo === "claro" ? "escuro" : "claro";
      raiz.setAttribute("data-modo", modo);
      guardar("rv1909-modo", modo);
      rotular();
    } else if (a === "maior") mudarFonte(2);
    else if (a === "menor") mudarFonte(-2);
    else if (a === "copiar") copiar();
    else if (a === "enviar") compartilhar();
  });

  /* ---------- Marcar versículos (toque o clic), como en las apps ---------- */
  document.addEventListener("click", function (e) {
    if (window.getSelection && String(window.getSelection()).length) return;
    var p = e.target.closest && e.target.closest(".texto p[id]");
    if (p) p.classList.toggle("marcado");
  });

  /* ---------- Copiar / Enviar: capítulo entero o solo los versículos marcados ---------- */
  function montarTexto() {
    var h1 = document.querySelector(".leitura h1");
    if (!h1) return null;
    var todos = document.querySelectorAll(".texto p[id]");
    var marc = document.querySelectorAll(".texto p.marcado");
    var lista = marc.length ? marc : todos;
    var ref = h1.textContent, nums = [], linhas = [];
    for (var i = 0; i < lista.length; i++) {
      linhas.push(lista[i].textContent);
      nums.push(lista[i].id.slice(1));
    }
    if (marc.length) ref += ":" + nums.join(",");
    var canon = document.querySelector('link[rel="canonical"]');
    var url = canon ? canon.href : location.href;
    var texto = ref + "\n\n" + linhas.join("\n\n") + "\n\n" + url + "\n\n" +
      "Descargue la app:\n" +
      "Android (celular): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-celular-android-apk\n" +
      "Windows (computadora): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-windows-app\n" +
      "Linux (computadora): https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr-linux-app" +
      "\n\n—\n" + SITIO + "\nOrtografía actualizada 12/2026 · Dominio público\n" +
      "Proyecto abierto: https://github.com/RomuloCSR/biblia-reina-valera-1909-rvr\n" +
      "Donativos voluntarios al ministerio por PayPal: rocosari@gmail.com";
    return { ref: ref, url: url, texto: texto, versos: marc.length };
  }
  function aviso(txt) {
    var a = document.getElementById("aviso");
    if (!a) {
      a = document.createElement("div");
      a.id = "aviso"; a.setAttribute("role", "status");
      document.body.appendChild(a);
    }
    a.textContent = txt;
    a.classList.add("visivel");
    clearTimeout(aviso.t);
    aviso.t = setTimeout(function () { a.classList.remove("visivel"); }, 1800);
  }
  function paraArea(texto, ok) {
    function reserva() {
      var t = document.createElement("textarea");
      t.value = texto; t.setAttribute("readonly", "");
      t.style.position = "fixed"; t.style.opacity = "0";
      document.body.appendChild(t); t.select();
      var deu = false;
      try { deu = document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(t);
      aviso(deu ? ok : "No se pudo copiar");
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texto).then(function () { aviso(ok); }, reserva);
    } else reserva();
  }
  function copiar() {
    var m = montarTexto();
    if (m) paraArea(m.texto, m.versos ? "Versículos copiados" : "Capítulo copiado");
  }
  function compartilhar() {
    var m = montarTexto();
    if (!m) return;
    if (navigator.share) {
      navigator.share({ title: m.ref + " - " + SITIO, text: m.texto })
        .catch(function () {});
    } else paraArea(m.texto, "Copiado: péguelo en la red social");
  }

  /* Las flechas del teclado cambian de capítulo, como en las apps */
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target.tagName;
    if (t === "INPUT" || t === "TEXTAREA") return;
    var rel = e.key === "ArrowRight" ? "next" : e.key === "ArrowLeft" ? "prev" : null;
    if (!rel) return;
    var l = document.querySelector('.barra-baixo a[rel="' + rel + '"]');
    if (l) location.href = l.href;
  });
})();
