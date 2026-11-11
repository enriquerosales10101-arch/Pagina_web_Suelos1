/* =====================================================================
   PORTADA + ASISTENTE DE CLASIFICACIÓN
   ---------------------------------------------------------------------
   • Pantalla de inicio simple con TODOS los ensayos (clic → se abre el
     ensayo para ingresar los datos).
   • Clasificación SUCS-AASHTO: al hacer clic se abre una guía de 3 pasos
       1) Granulometría   2) Límites de Atterberg   3) Resultado
     y durante el recorrido aparece una barra inferior con "Siguiente".
   No modifica app.js: solo usa sus botones y lee GeoState.
   Se carga DESPUÉS de app.js (ver index.html).
   ===================================================================== */
(function () {
  "use strict";

  const ENSAYOS = [
    { n: "01", clave: "humedad", titulo: "Contenido de Humedad", norma: "ASTM D2216 • NTP 339.127", ir: "btn-goto-humedad", vista: "view-humedad" },
    { n: "02", clave: "volumetrico", titulo: "Peso Volumétrico", norma: "NTP 339.139 • ASTM D7263", ir: "btn-goto-volumetrico", vista: "view-volumetrico" },
    { n: "03", clave: "gravedad", titulo: "Gravedad Específica (Gs)", norma: "ASTM D854 • NTP 339.131", ir: "btn-goto-gravedad", vista: "view-gravedad" },
    { n: "04", clave: "granulometria", titulo: "Granulometría por Tamizado", norma: "ASTM D6913 • NTP 339.128", ir: "btn-goto-granulometria", vista: "view-granulometria" },
    { n: "05", clave: "atterberg", titulo: "Límites de Atterberg", norma: "ASTM D4318 • NTP 339.129", ir: "btn-goto-atterberg", vista: "view-atterberg" },
    { n: "06", clave: "clasificacion", titulo: "Clasificación SUCS y AASHTO", norma: "ASTM D2487 • AASHTO M 145", ir: "btn-goto-clasificacion", vista: "view-clasificacion", guia: true },
    { n: "07", clave: "proctor", titulo: "Compactación Proctor", norma: "ASTM D698 / D1557", ir: "btn-goto-proctor", vista: "view-proctor" }
  ];

  const $ = id => document.getElementById(id);
  const listo = clave => !!(GeoState.ensayos[clave] && GeoState.ensayos[clave].calculado);
  let bypass = false;          // permite que el botón original abra la vista sin pasar por la guía
  let asistente = false;       // true mientras se recorre la guía de Clasificación

  /* ---------- estilos ---------- */
  const css = document.createElement("style");
  css.textContent = `
  #view-portada .pt-head{margin-bottom:1.4rem;}
  #view-portada .pt-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:1rem;}
  .pt-tile{background:var(--bg-card);border:1px solid var(--border-color);border-radius:var(--radius-md);padding:1.1rem 1.2rem;
    display:flex;align-items:flex-start;gap:.9rem;cursor:pointer;text-align:left;font:inherit;color:inherit;box-shadow:none;transition:.15s;position:relative;}
  .pt-tile:hover{border-color:var(--primary);box-shadow:var(--shadow-md);}
  .pt-ico{font-family:var(--font-title);font-weight:700;font-size:1.25rem;color:var(--primary);width:2.8rem;height:2.8rem;display:flex;align-items:center;justify-content:center;background:var(--primary-light);border:1px solid var(--primary-border);border-radius:var(--radius-sm);flex:none;}
  .pt-num{font-size:.72rem;font-weight:600;color:var(--neutral-muted);}
  .pt-tit{font-family:var(--font-title);font-weight:700;font-size:1rem;line-height:1.25;}
  .pt-norma{font-size:.72rem;color:var(--neutral-muted);font-family:var(--font-mono);margin-top:2px;}
  .pt-req{font-size:.72rem;margin-top:3px;color:var(--accent-red);}
  .pt-chip{display:inline-block;margin-top:6px;font-size:.66rem;font-weight:600;padding:2px 8px;border-radius:var(--radius-sm);
    background:var(--bg-card-alt);border:1px solid var(--border-color);}
  .pt-chip.ok{background:var(--accent-green-light);border-color:var(--accent-green-border);color:var(--accent-green);}
  .pt-links{margin-top:1.4rem;display:flex;gap:.6rem;flex-wrap:wrap;}
  /* guía */
  #view-guia-cls .gd-wrap{max-width:720px;margin:0 auto;}
  .gd-step{display:flex;align-items:center;gap:1rem;background:var(--bg-card);border:1px solid var(--border-color);
    border-radius:var(--radius-md);padding:1rem 1.2rem;margin-bottom:.8rem;}
  .gd-step.off{opacity:.55;}
  .gd-dot{width:2.2rem;height:2.2rem;border-radius:var(--radius-sm);display:flex;align-items:center;justify-content:center;font-weight:700;
    background:var(--bg-card-alt);border:2px solid var(--border-color);flex:none;}
  .gd-step.ok .gd-dot{background:var(--accent-green);border-color:var(--accent-green);color:#fff;}
  .gd-step .gd-txt{flex:1;} .gd-step .gd-txt b{display:block;} .gd-step .gd-txt small{opacity:.7;}
  /* barra del asistente */
  #barra-asistente{position:fixed;left:0;right:0;bottom:0;z-index:900;background:var(--bg-card);border-top:1px solid var(--border-color);
    box-shadow:0 -1px 4px rgba(0,0,0,.08);padding:.7rem 1.2rem;display:none;align-items:center;gap:1rem;flex-wrap:wrap;}
  #barra-asistente.on{display:flex;}
  #barra-asistente .ba-info{flex:1;min-width:220px;font-size:.9rem;}
  #barra-asistente .ba-pasos{font-size:.75rem;opacity:.7;}
  body.con-barra .main-content{padding-bottom:5rem;}
  `;
  document.head.appendChild(css);

  /* ---------- vistas nuevas ---------- */
  const main = document.querySelector("main.main-content");
  const dashboard = $("view-dashboard");

  const portada = document.createElement("section");
  portada.className = "view active";
  portada.id = "view-portada";
  portada.innerHTML = `
    <div class="view-header pt-head"><div>
      <h2 class="view-title">Ensayos de Laboratorio</h2>
      <p class="view-desc">Elige un ensayo para ingresar sus datos. La Clasificación SUCS-AASHTO te guiará paso a paso.</p>
    </div></div>
    <div class="pt-grid">${ENSAYOS.map(e => `
      <button class="pt-tile" data-clave="${e.clave}" type="button">
        <span class="pt-ico">${e.n}</span>
        <span>
          <div class="pt-tit">${e.titulo}</div>
          <div class="pt-norma">${e.norma}</div>
          ${e.guia ? `<div class="pt-req">Requiere: Granulometría + Atterberg</div>` : ""}
          <span class="pt-chip" id="pt-chip-${e.clave}">Pendiente</span>
        </span>
      </button>`).join("")}
    </div>
    <div class="pt-links">
      <button class="btn btn-secondary-sm" id="pt-ver-resumen" type="button" style="color:var(--primary);border:1px solid var(--primary-border);background:var(--bg-card);">Ver resumen general de resultados</button>
    </div>`;

  const guia = document.createElement("section");
  guia.className = "view";
  guia.id = "view-guia-cls";
  guia.innerHTML = `
    <div class="view-header"><div>
      <h2 class="view-title">Clasificación SUCS y AASHTO</h2>
      <p class="view-desc">Para clasificar el suelo primero debes ingresar la granulometría y los límites de Atterberg.</p>
    </div></div>
    <div class="gd-wrap">
      <div class="gd-step" id="gd-1"><span class="gd-dot">1</span>
        <span class="gd-txt"><b>Granulometría por tamizado</b><small id="gd-1-t"></small></span>
        <button class="btn btn-primary" id="gd-1-b" type="button"></button></div>
      <div class="gd-step" id="gd-2"><span class="gd-dot">2</span>
        <span class="gd-txt"><b>Límites de Atterberg</b><small id="gd-2-t"></small></span>
        <button class="btn btn-primary" id="gd-2-b" type="button"></button></div>
      <div class="gd-step" id="gd-3"><span class="gd-dot">3</span>
        <span class="gd-txt"><b>Resultado: clasificación SUCS y AASHTO</b><small id="gd-3-t"></small></span>
        <button class="btn btn-primary" id="gd-3-b" type="button">Ver resultado</button></div>
      <div style="margin-top:1rem;"><button class="btn btn-secondary-sm" id="gd-inicio" type="button" style="color:var(--primary);border:1px solid var(--primary-border);background:var(--bg-card);">← Volver al inicio</button></div>
    </div>`;

  main.insertBefore(portada, dashboard);
  main.insertBefore(guia, dashboard);
  dashboard.classList.remove("active");

  // botón "‹ Inicio" dentro del resumen general
  const dashHeader = dashboard.querySelector(".view-header");
  if (dashHeader) {
    const b = document.createElement("button");
    b.className = "btn btn-secondary-sm"; b.type = "button"; b.textContent = "‹ Inicio"; b.style.cssText = "margin-bottom:.8rem;color:var(--primary);border:1px solid var(--primary-border);background:var(--bg-card);";
    b.addEventListener("click", () => irA("view-portada"));
    dashHeader.parentNode.insertBefore(b, dashHeader);
  }

  /* ---------- barra del asistente ---------- */
  const barra = document.createElement("div");
  barra.id = "barra-asistente";
  barra.innerHTML = `
    <div class="ba-info"><div class="ba-pasos" id="ba-pasos"></div><b id="ba-texto"></b></div>
    <button class="btn btn-secondary-sm" id="ba-guia" type="button" style="color:var(--primary);border:1px solid var(--primary-border);background:var(--bg-card);"> Guía</button>
    <button class="btn btn-primary" id="ba-sig" type="button"></button>`;
  document.body.appendChild(barra);

  /* ---------- navegación ---------- */
  function irA(id) {
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    const v = $(id); if (v) v.classList.add("active");
    const nav = $("main-nav");
    if (nav) nav.classList.toggle("hidden", id === "view-portada" || id === "view-dashboard" || id === "view-guia-cls");
    if (id === "view-portada") asistente = false;
    window.scrollTo({ top: 0, behavior: "smooth" });
    refrescar();
  }
  function abrirVistaOriginal(idBoton) { bypass = true; try { $(idBoton).click(); } finally { bypass = false; } refrescar(); }

  // El botón "Panel Principal", la marca y "Volver al Panel" ahora llevan a la portada
  document.addEventListener("click", ev => {
    const t = ev.target;
    if (!t.closest) return;
    if (t.closest("#btn-nav-home, #nav-brand-btn, .btn-back-dashboard")) {
      ev.stopPropagation(); ev.preventDefault(); irA("view-portada");
    }
  }, true);

  // Clasificación (desde cualquier botón de la web) → siempre pasa por la guía
  document.addEventListener("click", ev => {
    if (bypass) return;
    const t = ev.target;
    if (t.closest && t.closest("#btn-goto-clasificacion")) {
      ev.stopPropagation(); ev.preventDefault(); abrirGuia();
    }
  }, true);

  function abrirGuia() { asistente = true; irA("view-guia-cls"); }

  portada.querySelectorAll(".pt-tile").forEach(tile => tile.addEventListener("click", () => {
    const e = ENSAYOS.find(x => x.clave === tile.dataset.clave);
    if (e.guia) return abrirGuia();
    asistente = false; abrirVistaOriginal(e.ir);
  }));
  $("pt-ver-resumen").addEventListener("click", () => { asistente = false; irA("view-dashboard"); });
  $("gd-inicio").addEventListener("click", () => irA("view-portada"));

  // Guía: pasos
  $("gd-1-b").addEventListener("click", () => abrirVistaOriginal("btn-goto-granulometria"));
  $("gd-2-b").addEventListener("click", () => abrirVistaOriginal("btn-goto-atterberg"));
  $("gd-3-b").addEventListener("click", () => { if (listo("granulometria") && listo("atterberg")) irAResultado(); });

  function irAResultado() {
    abrirVistaOriginal("btn-goto-clasificacion");
    // calcula la clasificación con los datos ya ingresados (usa el mismo botón de la web)
    if (!listo("clasificacion")) { const c = $("btn-calcular-cls"); if (c) setTimeout(() => { try { c.click(); } catch (e) { } refrescar(); }, 60); }
  }

  // Barra inferior
  $("ba-guia").addEventListener("click", () => irA("view-guia-cls"));
  $("ba-sig").addEventListener("click", () => {
    const v = vistaActiva();
    if (v === "view-granulometria") { if (listo("granulometria")) abrirVistaOriginal("btn-goto-atterberg"); }
    else if (v === "view-atterberg") { if (listo("atterberg")) irAResultado(); }
    else if (v === "view-clasificacion") irA("view-portada");
  });

  function vistaActiva() { const a = document.querySelector(".view.active"); return a ? a.id : ""; }

  /* ---------- estado visible ---------- */
  function refrescar() {
    // si la web abrió un ensayo por su cuenta, oculta la portada/guía para que no se vean juntas
    const otras = [...document.querySelectorAll(".view.active")].filter(v => v.id !== "view-portada" && v.id !== "view-guia-cls");
    if (otras.length) { [portada, guia].forEach(v => { if (v.classList.contains("active")) v.classList.remove("active"); }); }
    ENSAYOS.forEach(e => {
      const c = $("pt-chip-" + e.clave); if (!c) return;
      const ok = listo(e.clave); c.textContent = ok ? "Calculado" : "Pendiente"; c.classList.toggle("ok", ok);
    });
    const g = listo("granulometria"), a = listo("atterberg"), c = listo("clasificacion");
    const paso = (n, ok, txt, btn) => {
      const el = $("gd-" + n); el.classList.toggle("ok", ok); $("gd-" + n + "-t").textContent = txt;
      el.querySelector(".gd-dot").textContent = ok ? "\u2713" : String(n); if (btn) $("gd-" + n + "-b").textContent = btn;
    };
    paso(1, g, g ? "Listo — puedes revisarlo o editarlo" : "Pendiente: ingresa los pesos retenidos por tamiz", g ? "Revisar" : "Ingresar datos");
    paso(2, a, a ? "Listo — puedes revisarlo o editarlo" : "Pendiente: ingresa límite líquido y límite plástico", a ? "Revisar" : "Ingresar datos");
    paso(3, c, g && a ? (c ? "Clasificación calculada" : "Todo listo: toca para ver la clasificación") : "Se habilita al completar los pasos 1 y 2");
    $("gd-3-b").disabled = !(g && a); $("gd-3").classList.toggle("off", !(g && a));

    // barra inferior
    const v = vistaActiva();
    const enPaso = asistente && (v === "view-granulometria" || v === "view-atterberg" || v === "view-clasificacion");
    barra.classList.toggle("on", enPaso); document.body.classList.toggle("con-barra", enPaso);
    if (!enPaso) return;
    const sig = $("ba-sig");
    if (v === "view-granulometria") {
      $("ba-pasos").textContent = "Clasificación SUCS-AASHTO · Paso 1 de 3";
      $("ba-texto").textContent = g ? "Granulometría lista" : "Ingresa los datos y presiona Calcular";
      sig.textContent = "Siguiente: Atterberg"; sig.disabled = !g;
    } else if (v === "view-atterberg") {
      $("ba-pasos").textContent = "Clasificación SUCS-AASHTO · Paso 2 de 3";
      $("ba-texto").textContent = a ? "Atterberg listo" : "Ingresa los datos y presiona Calcular";
      sig.textContent = "Siguiente: ver clasificación"; sig.disabled = !a;
    } else {
      $("ba-pasos").textContent = "Clasificación SUCS-AASHTO · Paso 3 de 3";
      $("ba-texto").textContent = c ? "Resultado listo" : "Calculando clasificación…";
      sig.textContent = "Finalizar e ir al inicio"; sig.disabled = false;
    }
  }

  // Mantiene todo al día cuando se calcula un ensayo o se cambia de vista
  setInterval(refrescar, 500);
  new MutationObserver(refrescar).observe(main, { attributes: true, subtree: true, attributeFilter: ["class"] });
  // el botón superior ahora lleva al Inicio
  const bh = $("btn-nav-home");
  if (bh) bh.innerHTML = '<span class="nav-icon">‹</span> Inicio';
  irA("view-portada");
})();
