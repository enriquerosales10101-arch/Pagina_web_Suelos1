// Lector inteligente de fotos y PDFs para Mecánica de Suelos (IA OCR)
// Compatible con Granulometría, Contenido de Humedad, Límites de Atterberg y Compactación Proctor.
(function () {
  const $ = id => document.getElementById(id);

  function setVal(id, v) {
    const el = $(id);
    if (!el || v === null || v === undefined || v === "") return false;
    el.value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.style.outline = "2px solid #f0a500"; // marca lo leído automáticamente en naranja
    return true;
  }

  function setRadio(name, value) {
    const r = document.querySelector(`input[name="${name}"][value="${value}"]`);
    if (!r) return;
    r.checked = true;
    r.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function aBase64(blob) {
    return new Promise((ok, fail) => {
      const fr = new FileReader();
      fr.onload = () => ok(String(fr.result).split(",")[1]);
      fr.onerror = fail;
      fr.readAsDataURL(blob);
    });
  }

  // Comprime y reduce la foto (máx. 2000 px) para que viaje rápido y no supere límites de Vercel
  async function prepararImagen(file) {
    const url = URL.createObjectURL(file);
    const img = await new Promise((ok, fail) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = fail;
      i.src = url;
    });
    const esc = Math.min(1, 2000 / Math.max(img.width, img.height));
    const c = document.createElement("canvas");
    c.width = Math.round(img.width * esc);
    c.height = Math.round(img.height * esc);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    URL.revokeObjectURL(url);
    const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.85));
    return { data: await aBase64(blob), mediaType: "image/jpeg" };
  }

  // --- APLICADORES POR ENSAYO ---

  function aplicarGranu(d) {
    let n = 0;
    const cuenta = ok => { if (ok) n++; };
    if (d.metodo) setRadio("granu-metodo", d.metodo);
    if (d.metodo === "a-compuesto" && d.columnas) setRadio("granu-comp-cols", d.columnas);
    const e = d.encabezado || {};
    ["informe", "calicata", "muestra", "profundidad", "fecha", "tecnico", "horno", "balanza", "masa-total", "masa-gruesa", "masa-fina"]
      .forEach(k => cuenta(setVal("granu-hdr-" + k, e[k])));
    const s = d.secado || {};
    ["g1", "g2", "g3", "f1", "f2", "f3"].forEach(k => cuenta(setVal(`sec-${k}-masa`, s[k])));
    cuenta(setVal("granu-masa-total", d.masa_total));
    cuenta(setVal("granu-masa-lavada", d.masa_lavada));
    const t = d.tamices || {};
    Object.keys(t).forEach(id => {
      cuenta(setVal("granu-ret-" + id, t[id] && t[id].m1));
      cuenta(setVal("granu-ret2-" + id, t[id] && t[id].m2));
    });
    return n;
  }

  function aplicarHumedad(d) {
    let n = 0;
    const cuenta = ok => { if (ok) n++; };
    const filas = d.filas || [];
    if (!filas.length) return 0;
    const cantEl = $("hum-cant");
    if (cantEl && filas.length !== parseInt(cantEl.value)) {
      cantEl.value = String(Math.min(10, Math.max(1, filas.length)));
      if (typeof renderHumedadTable === "function") renderHumedadTable();
    }
    filas.forEach((f, idx) => {
      const i = f.num || (idx + 1);
      cuenta(setVal(`hum-id-${i}`, f.id));
      cuenta(setVal(`hum-mr-${i}`, f.mr));
      cuenta(setVal(`hum-mh-${i}`, f.mh));
      cuenta(setVal(`hum-ms-${i}`, f.ms));
    });
    return n;
  }

  function aplicarAtterberg(d) {
    let n = 0;
    const cuenta = ok => { if (ok) n++; };
    if (d.np === true) {
      const npEl = $("att-np");
      if (npEl) {
        npEl.checked = true;
        npEl.dispatchEvent(new Event("change"));
        return 1;
      }
    }
    cuenta(setVal("att-tipo-muestra", d.tipo_muestra));
    (d.ll || []).forEach((p, idx) => {
      const i = p.num || (idx + 1);
      cuenta(setVal(`att-ll-${i}-id`, p.id));
      cuenta(setVal(`att-ll-${i}-intervalo`, p.intervalo));
      cuenta(setVal(`att-ll-${i}-golpes`, p.golpes));
      cuenta(setVal(`att-ll-${i}-mh`, p.mh));
      cuenta(setVal(`att-ll-${i}-ms`, p.ms));
      cuenta(setVal(`att-ll-${i}-cap`, p.cap));
    });
    (d.lp || []).forEach((p, idx) => {
      const i = p.num || (idx + 1);
      cuenta(setVal(`att-lp-${i}-id`, p.id));
      cuenta(setVal(`att-lp-${i}-mh`, p.mh));
      cuenta(setVal(`att-lp-${i}-ms`, p.ms));
      cuenta(setVal(`att-lp-${i}-cap`, p.cap));
    });
    return n;
  }

  function aplicarProctor(d) {
    let n = 0;
    const cuenta = ok => { if (ok) n++; };
    cuenta(setVal("pro-vol", d.volumen_molde));
    cuenta(setVal("pro-molde", d.peso_molde));
    (d.puntos || []).forEach((p, idx) => {
      const i = p.num || (idx + 1);
      cuenta(setVal(`pro-${i}-msh`, p.msh));
      cuenta(setVal(`pro-${i}-tarro`, p.tarro));
      cuenta(setVal(`pro-${i}-tsh`, p.tsh));
      cuenta(setVal(`pro-${i}-tss`, p.tss));
    });
    return n;
  }

  // --- MOTOR COMÚN DE PROCESAMIENTO ---

  async function procesarArchivo(file, tipoEnsayo, config) {
    const estado = (msg, error) => {
      const el = $(config.estadoId);
      if (!el) return;
      el.textContent = msg;
      el.style.color = error ? "#c0392b" : "var(--primary)";
    };

    try {
      estado("Procesando imagen con IA… (esto puede tardar unos segundos)");
      let payload;
      if (file.type === "application/pdf") {
        if (file.size > 3 * 1024 * 1024) throw new Error("El PDF supera 3 MB. Sube una foto o comprime el documento.");
        payload = { data: await aBase64(file), mediaType: "application/pdf", tipoEnsayo };
      } else {
        const prep = await prepararImagen(file);
        payload = { data: prep.data, mediaType: prep.mediaType, tipoEnsayo };
      }

      const r = await fetch("/api/leer-datos", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(payload)
      });
      let d;
      try { d = await r.json(); }
      catch (_) {
        throw new Error(r.status === 413
          ? "El archivo es demasiado grande para enviarlo. Usa una foto más liviana o un PDF menor a 3 MB."
          : `El servidor respondió con un error inesperado (código ${r.status}). Intenta de nuevo.`);
      }
      if (!r.ok) throw new Error(d.error || "No se pudo interpretar la hoja de laboratorio.");

      let n = 0;
      const t = d.tipo || tipoEnsayo;
      if (t === "granu") n = aplicarGranu(d);
      else if (t === "humedad") n = aplicarHumedad(d);
      else if (t === "atterberg") n = aplicarAtterberg(d);
      else if (t === "proctor") n = aplicarProctor(d);
      else {
        // intento genérico
        n = aplicarGranu(d) || aplicarHumedad(d) || aplicarAtterberg(d) || aplicarProctor(d);
      }

      if (!n) throw new Error("No se detectaron datos válidos del ensayo en la imagen.");
      estado(`✓ ¡Listo! Se rellenaron ${n} campos (resaltados en naranja). Verifica antes de continuar.`);

      const autocalc = $(config.autocalcId);
      if (autocalc && autocalc.checked && typeof config.calcFn === "function") {
        setTimeout(config.calcFn, 100);
      }
    } catch (err) {
      estado("Error: " + (err.message || String(err)), true);
    }
  }

  function setupLector(btnId, fileId, estadoId, autocalcId, tipoEnsayo, calcFnName) {
    const btn = $(btnId), inp = $(fileId);
    if (!btn || !inp) return;
    btn.addEventListener("click", () => inp.click());
    inp.addEventListener("change", () => {
      if (inp.files[0]) {
        procesarArchivo(inp.files[0], tipoEnsayo, {
          estadoId,
          autocalcId,
          calcFn: () => {
            if (typeof window[calcFnName] === "function") window[calcFnName]();
          }
        });
      }
      inp.value = "";
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    // 1. Granulometría
    setupLector("btn-granu-lector", "granu-lector-file", "granu-lector-estado", "granu-lector-autocalc", "granu", "calcularGranulometria");
    // 2. Humedad
    setupLector("btn-hum-lector", "hum-lector-file", "hum-lector-estado", "hum-lector-autocalc", "humedad", "calcularHumedad");
    // 3. Atterberg
    setupLector("btn-att-lector", "att-lector-file", "att-lector-estado", "att-lector-autocalc", "atterberg", "calcularAtterberg");
    // 4. Proctor
    setupLector("btn-pro-lector", "pro-lector-file", "pro-lector-estado", "pro-lector-autocalc", "proctor", "calcularProctor");
  });
})();
