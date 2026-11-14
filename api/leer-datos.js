// Vercel Serverless Function: lee una foto/PDF de la hoja de granulometría y devuelve JSON.
// Requiere la variable de entorno ANTHROPIC_API_KEY en Vercel.
const TAMICES = ["3in","2in","1_5in","1in","3_4in","1_2in","3_8in","1_4in","n4","n10","n20","n30","n40","n60","n100","n140","n200","pan"];

const PROMPT = `Eres un asistente de laboratorio de mecánica de suelos. La imagen/PDF es una hoja de datos de un ensayo de granulometría por tamizado (formato UNI FIC AT-PR.4-F1 u otro similar).
Extrae SOLO lo que se vea escrito; si un dato no aparece o no se lee con seguridad, usa null. Nunca inventes números. Usa punto decimal.
Devuelve ÚNICAMENTE un objeto JSON (sin texto adicional, sin markdown) con esta forma:
{
 "metodo": "a-simple" | "a-compuesto" | "b-simple" | null,
 "columnas": "1" | "2" | null,
 "encabezado": {"informe":null,"calicata":null,"muestra":null,"profundidad":null,"fecha":"AAAA-MM-DD o null","tecnico":null,"horno":null,"balanza":null,"masa-total":null,"masa-gruesa":null,"masa-fina":null},
 "secado": {"g1":null,"g2":null,"g3":null,"f1":null,"f2":null,"f3":null},
 "masa_total": null,
 "masa_lavada": null,
 "tamices": { "<id>": {"m1": null, "m2": null} }
}
Reglas: "metodo": A simple = T.M. menor a 3/4"; A compuesto = T.M. mayor a 3/4" (parte gruesa + parte fina); B simple = T.M. menor a N°4. "columnas": en compuesto, "2" si hay columnas de masa 1 (gruesa) y masa 2 (fina), "1" si hay una sola columna.
"secado": masas en g de la parte gruesa (g) y fina (f): 1 = húmeda, 2 = seca, 3 = lavada y seca.
"masa_total"/"masa_lavada": masa seca total y masa seca lavada (g), solo para tamizado de una columna.
Los ids de tamiz válidos son exactamente: ${TAMICES.join(", ")} (3", 2", 1 1/2", 1", 3/4", 1/2", 3/8", 1/4", N°4, N°10, N°20, N°30, N°40, N°60, N°100, N°140, N°200 y platillo/fondo = pan).
"m1" es la masa retenida de la columna 1 (o única) y "m2" la de la columna 2 (null si no hay).`;

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "Usa POST" });
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) return res.status(500).json({ error: "Falta configurar ANTHROPIC_API_KEY en Vercel (Settings → Environment Variables)." });
  try {
    const { data, mediaType } = typeof req.body === "string" ? JSON.parse(req.body) : req.body || {};
    if (!data || !mediaType) return res.status(400).json({ error: "Falta el archivo." });
    const bloque = mediaType === "application/pdf"
      ? { type: "document", source: { type: "base64", media_type: "application/pdf", data } }
      : { type: "image", source: { type: "base64", media_type: mediaType, data } };
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({
        model: process.env.ANTHROPIC_MODEL || "claude-sonnet-5-5",
        max_tokens: 2500,
        messages: [{ role: "user", content: [bloque, { type: "text", text: PROMPT }] }]
      })
    });
    const j = await r.json();
    if (!r.ok) return res.status(502).json({ error: (j.error && j.error.message) || "Error del modelo" });
    const texto = (j.content || []).map(c => c.text || "").join("");
    const m = texto.match(/\{[\s\S]*\}/);
    if (!m) return res.status(502).json({ error: "No se pudo interpretar la respuesta." });
    return res.status(200).json(JSON.parse(m[0]));
  } catch (e) {
    return res.status(500).json({ error: String(e.message || e) });
  }
};
