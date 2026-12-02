// Vercel Serverless Function: Analizador de imágenes y PDFs para Ensayos de Mecánica de Suelos
// Soporta: Granulometría, Contenido de Humedad, Límites de Atterberg y Compactación Proctor.
// Compatible con Gemini API (GEMINI_API_KEY) o Anthropic Claude (ANTHROPIC_API_KEY).

const TAMICES = ["3in","2in","1_5in","1in","3_4in","1_2in","3_8in","1_4in","n4","n10","n20","n30","n40","n60","n100","n140","n200","pan"];

function getPrompt(tipoEnsayo) {
  if (tipoEnsayo === "humedad") {
    return `Eres un asistente experto de laboratorio de mecánica de suelos. La imagen o PDF es una hoja de registro de ensayo de Contenido de Humedad Natural (ASTM D2216 / NTP 339.127).
Extrae SOLO lo que se vea escrito en la hoja; si un dato no aparece o no se lee con seguridad, usa null. Nunca inventes números. Usa punto decimal.
Devuelve ÚNICAMENTE un objeto JSON (sin texto adicional ni markdown) con esta forma:
{
  "tipo": "humedad",
  "filas": [
    { "num": 1, "id": "C-1", "mr": 25.40, "mh": 105.40, "ms": 92.80 }
  ]
}
Donde:
- "num": número correlativo de determinación (1, 2, 3...)
- "id": número o identificador de recipiente / cápsula / tara
- "mr": masa del recipiente (M1 o Mc) en gramos
- "mh": masa del recipiente + suelo húmedo (M2 o Mhc) en gramos
- "ms": masa del recipiente + suelo seco (M3 o Msc) en gramos`;
  }

  if (tipoEnsayo === "atterberg") {
    return `Eres un asistente de laboratorio de mecánica de suelos. La imagen o PDF es una hoja de ensayo de Límites de Atterberg (ASTM D4318 / NTP 339.129) con datos de Límite Líquido y Límite Plástico.
Extrae SOLO lo que se vea escrito; si un dato no aparece, usa null. Nunca inventes números.
Devuelve ÚNICAMENTE un objeto JSON (sin texto adicional ni markdown) con esta forma:
{
  "tipo": "atterberg",
  "np": false,
  "tipo_muestra": "Secado al aire, tamizado por malla N°40",
  "ll": [
    { "num": 1, "id": "R-01", "intervalo": "25-35", "golpes": 33, "mh": 38.95, "ms": 32.10, "cap": 14.00 }
  ],
  "lp": [
    { "num": 1, "id": "P-01", "mh": 24.30, "ms": 22.35, "cap": 14.10 }
  ],
  "lc": { "vh": null, "vs": null, "mhc": null, "msc": null, "mc": null }
}
Reglas:
- "np": true solo si la hoja indica que el suelo es No Plástico.
- "ll": lista de pruebas de copa de Casagrande. "golpes" es el N° de golpes, "mh" masa húmedo+cápsula, "ms" masa seco+cápsula, "cap" masa de la cápsula.
- "lp": pruebas de Límite Plástico (rollitos).
- "lc": límite de contracción si aparece (opcional).`;
  }

  if (tipoEnsayo === "proctor") {
    return `Eres un asistente de laboratorio de mecánica de suelos. La imagen o PDF es una hoja de ensayo de Compactación Proctor Estándar o Modificado (ASTM D698 / D1557 / NTP 339.141 / 339.142).
Extrae SOLO lo que se vea escrito. Nunca inventes números.
Devuelve ÚNICAMENTE un objeto JSON (sin texto adicional ni markdown) con esta forma:
{
  "tipo": "proctor",
  "volumen_molde": 944.0,
  "peso_molde": 4178.0,
  "puntos": [
    { "num": 1, "msh": 5992.8, "tarro": 50.0, "tsh": 158.0, "tss": 150.0 }
  ]
}
Donde:
- "volumen_molde": volumen del molde en cm³ (generalmente 944 o 2124)
- "peso_molde": masa del molde vacío en gramos
- "msh": masa del MOLDE + suelo húmedo compactado en gramos (NO restes el molde; copia el valor tal como está en la hoja)
- "tarro": masa de la tara / cápsula para humedad en gramos
- "tsh": masa de tara + suelo húmedo en gramos
- "tss": masa de tara + suelo seco en gramos`;
  }

  // Por defecto o "granu": Granulometría o autodetección
  return `Eres un asistente experto de laboratorio de mecánica de suelos. Analiza la imagen o PDF adjunto de una hoja de ensayo.
Detecta de qué ensayo se trata y extrae SOLO lo que se vea escrito; usa null si falta. Devuelve ÚNICAMENTE un objeto JSON:

Si es GRANULOMETRÍA (ASTM D6913):
{
  "tipo": "granu",
  "metodo": "a-simple" | "a-compuesto" | null,
  "columnas": "1" | "2" | null,
  "encabezado": {"informe":null,"calicata":null,"muestra":null,"profundidad":null,"fecha":"AAAA-MM-DD o null","tecnico":null,"horno":null,"balanza":null,"masa-total":null,"masa-gruesa":null,"masa-fina":null},
  "secado": {"g1":null,"g2":null,"g3":null,"f1":null,"f2":null,"f3":null},
  "masa_total": null,
  "masa_lavada": null,
  "tamices": { "<id>": {"m1": null, "m2": null} }
}
Los ids de tamiz válidos son exactamente: ${TAMICES.join(", ")}.

Si es HUMEDAD (ASTM D2216):
{
  "tipo": "humedad",
  "filas": [{ "num": 1, "id": "C-1", "mr": 25.40, "mh": 105.40, "ms": 92.80 }]
}

Si es LÍMITES DE ATTERBERG (ASTM D4318):
{
  "tipo": "atterberg",
  "np": false,
  "tipo_muestra": "Secado al aire",
  "ll": [{ "num": 1, "id": "R-01", "intervalo": "25-35", "golpes": 33, "mh": 38.95, "ms": 32.10, "cap": 14.00 }],
  "lp": [{ "num": 1, "id": "P-01", "mh": 24.30, "ms": 22.35, "cap": 14.10 }]
}

Si es PROCTOR (ASTM D698 / D1557):
{
  "tipo": "proctor",
  "volumen_molde": 944.0,
  "peso_molde": 4178.0,
  "puntos": [{ "num": 1, "msh": 5992.8, "tarro": 50.0, "tsh": 158.0, "tss": 150.0 }]
}`;
}

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "Usa POST" });

  const geminiKey = process.env.GEMINI_API_KEY;
  const anthropicKey = process.env.ANTHROPIC_API_KEY;

  if (!geminiKey && !anthropicKey) {
    return res.status(500).json({
      error: "Falta configurar GEMINI_API_KEY o ANTHROPIC_API_KEY en las variables de entorno de Vercel (Settings → Environment Variables)."
    });
  }

  try {
    const { data, mediaType, tipoEnsayo } = typeof req.body === "string" ? JSON.parse(req.body) : req.body || {};
    if (!data || !mediaType) return res.status(400).json({ error: "Falta el archivo (data o mediaType no proporcionados)." });

    const promptText = getPrompt(tipoEnsayo || "auto");

    // Opción 1: Gemini API si la clave está disponible
    if (geminiKey) {
      const mime = mediaType === "application/pdf" ? "application/pdf" : mediaType;
      const model = process.env.GEMINI_MODEL || "gemini-3.5-flash";
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${geminiKey}`;

      const resp = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          contents: [{
            parts: [
              { inline_data: { mime_type: mime, data: data } },
              { text: promptText }
            ]
          }],
          generationConfig: {
            temperature: 0.1,
            response_mime_type: "application/json"
          }
        })
      });

      const result = await resp.json();
      if (!resp.ok) {
        return res.status(502).json({ error: (result.error && result.error.message) || "Error en Gemini API" });
      }

      const text = result?.candidates?.[0]?.content?.parts?.[0]?.text || "";
      const m = text.match(/\{[\s\S]*\}/);
      if (!m) return res.status(502).json({ error: "No se pudo interpretar la respuesta del modelo Gemini." });
      return res.status(200).json(JSON.parse(m[0]));
    }

    // Opción 2: Anthropic Claude si está configurado
    if (anthropicKey) {
      const bloque = mediaType === "application/pdf"
        ? { type: "document", source: { type: "base64", media_type: "application/pdf", data } }
        : { type: "image", source: { type: "base64", media_type: mediaType, data } };

      const r = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: {
          "x-api-key": anthropicKey,
          "anthropic-version": "2023-06-01",
          "content-type": "application/json"
        },
        body: JSON.stringify({
          model: process.env.ANTHROPIC_MODEL || "claude-sonnet-5-5",
          max_tokens: 3000,
          messages: [{ role: "user", content: [bloque, { type: "text", text: promptText }] }]
        })
      });

      const j = await r.json();
      if (!r.ok) return res.status(502).json({ error: (j.error && j.error.message) || "Error en Anthropic Claude" });

      const texto = (j.content || []).map(c => c.text || "").join("");
      const m = texto.match(/\{[\s\S]*\}/);
      if (!m) return res.status(502).json({ error: "No se pudo interpretar la respuesta de Claude." });
      return res.status(200).json(JSON.parse(m[0]));
    }
  } catch (e) {
    return res.status(500).json({ error: String(e.message || e) });
  }
};
