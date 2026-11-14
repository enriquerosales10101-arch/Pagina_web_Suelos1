// Lector de foto/PDF para Granulometría: envía el archivo a /api/leer-datos y rellena el formulario.
(function () {
  const $ = id => document.getElementById(id);
  const estado = (msg, error) => {
    const el = $("granu-lector-estado");
    if (!el) return;
    el.textContent = msg;
    el.style.color = error ? "#c0392b" : "";
  };

  function setVal(id, v) {
    const el = $(id);
    if (!el || v === null || v === undefined || v === "") return false;
    el.value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.style.outline = "2px solid #f0a500"; // marca lo leído automáticamente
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

  // Reduce la foto (máx. 2000 px) para que viaje rápido y entre en el límite de Vercel
  async function prepararImagen(file) {
    const url = URL.createObjectURL(file);
    const img = await new Promise((ok, fail) => { const i = new Image(); i.onload = () => ok(i); i.onerror = fail; i.src = url; });
    const esc = Math.min(1, 2000 / Math.max(img.width, img.height));
    const c = document.createElement("canvas");
    c.width = Math.round(img.width * esc);
    c.height = Math.round(img.height * esc);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    URL.revokeObjectURL(url);
    const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.85));
    return { data: await aBase64(blob), mediaType: "image/jpeg" };
  }

  function aplicar(d) {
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

  async function procesar(file) {
    try {
      estado("Leyendo el archivo… (puede tardar unos segundos)");
      let payload;
      if (file.type === "application/pdf") {
        if (file.size > 3.2 * 1024 * 1024) throw new Error("El PDF pesa demasiado (máx. ~3 MB). Sube una foto o un PDF más liviano.");
        payload = { data: await aBase64(file), mediaType: "application/pdf" };
      } else {
        payload = await prepararImagen(file);
      }
      const r = await fetch("/api/leer-datos", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(payload)
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "No se pudo leer el archivo.");
      const n = aplicar(d);
      if (!n) throw new Error("No se encontraron datos legibles en el archivo.");
      estado(`Se rellenaron ${n} campos (resaltados en naranja). Revísalos antes de confiar en los resultados.`);
      if ($("granu-lector-autocalc").checked && typeof calcularGranulometria === "function") calcularGranulometria();
    } catch (err) {
      estado(err.message || String(err), true);
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    const btn = $("btn-granu-lector"), inp = $("granu-lector-file");
    if (!btn || !inp) return;
    btn.addEventListener("click", () => inp.click());
    inp.addEventListener("change", () => {
      if (inp.files[0]) procesar(inp.files[0]);
      inp.value = "";
    });
  });
})();
