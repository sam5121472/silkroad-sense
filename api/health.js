// GET /api/health        -> shows whether env vars are set (never shows the key)
// GET /api/health?test=1 -> also sends a tiny request to the model and reports the result
const a = require('./analyze.js');
module.exports = async (req, res) => {
  res.setHeader('cache-control', 'no-store');
  const out = { key_configured: !!process.env.LLM_API_KEY, base_url: a.BASE(), models: a.MODELS(), zhihu_configured: !!process.env.ZHIHU_SEARCH_URL };
  if (req.url && req.url.includes('test=1') && out.key_configured) {
    for (const m of a.MODELS()) {
      try { const r = await a.chat(m, [{ role: 'user', content: 'Reply with the single word: ok' }], AbortSignal.timeout(20000)); out.test = { model: m, ok: true, reply: String(r).slice(0, 40) }; break; }
      catch (e) { out.test = { model: m, ok: false, error: e.message.replace(process.env.LLM_API_KEY, '***') }; }
    }
  }
  res.status(200).json(out);
};
