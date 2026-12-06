// POST /api/analyze  { text: "中文消息" }
// Works as a Vercel serverless function and under the local server.js.
//
// Env vars:
//   LLM_API_KEY   (required)  key for an OpenAI-compatible chat-completions API
//   LLM_BASE_URL  (optional)  default Google Gemini's OpenAI-compatible endpoint
//   LLM_MODEL     (optional)  default gemini-flash-latest (falls back to gemini-2.5-flash)
//   ZHIHU_SEARCH_URL / ZHIHU_API_KEY (optional) see fetchZhihu() below
const SYSTEM = require('./prompt.js');

const MAX_LEN = 1000;
const hits = new Map(); // tiny per-instance rate limit: 20 req / 10 min / IP
function limited(ip){
  const now = Date.now(), win = 10 * 60 * 1000;
  const arr = (hits.get(ip) || []).filter(t => now - t < win);
  arr.push(now); hits.set(ip, arr);
  return arr.length > 20;
}

function extractJson(s){
  const a = s.indexOf('{'), b = s.lastIndexOf('}');
  if (a < 0 || b < a) throw new Error('No JSON in model output');
  return JSON.parse(s.slice(a, b + 1));
}

const BASE = () => (process.env.LLM_BASE_URL || 'https://generativelanguage.googleapis.com/v1beta/openai').replace(/\/$/, '');
const MODELS = () => [process.env.LLM_MODEL || 'gemini-flash-latest', 'gemini-2.5-flash'].filter((m, i, a) => a.indexOf(m) === i);

async function chat(model, messages, signal){
  // Speed: turn off the model's hidden "thinking" and ask for JSON directly.
  // If the model rejects one of these options we retry without it.
  const effort = process.env.LLM_REASONING === undefined ? 'none' : process.env.LLM_REASONING; // set LLM_REASONING= (empty) to disable
  const variants = [
    { reasoning_effort: effort || undefined, response_format: { type: 'json_object' } },
    { response_format: { type: 'json_object' } },
    {}
  ];
  let lastErr;
  for (const extra of variants) {
    const res = await fetch(BASE() + '/chat/completions', {
      method: 'POST',
      headers: { 'content-type': 'application/json', authorization: 'Bearer ' + process.env.LLM_API_KEY },
      body: JSON.stringify({ model, temperature: 0.2, max_tokens: 1800, messages, ...extra }),
      signal
    });
    if (res.ok) { const data = await res.json(); return data.choices[0].message.content; }
    const t = await res.text().catch(() => '');
    lastErr = new Error('LLM HTTP ' + res.status + ' ' + t.slice(0, 300)); lastErr.status = res.status;
    if (res.status !== 400) throw lastErr;   // only a 400 can mean "unsupported option": try the next variant
  }
  throw lastErr;
}

async function callLLM(text){
  const messages = [
    { role: 'system', content: SYSTEM },
    { role: 'user', content: 'Chinese message:\n"""\n' + text + '\n"""' }
  ];
  let lastErr;
  for (const model of MODELS()) {
    for (let attempt = 0; attempt < 2; attempt++) {           // one retry for a malformed JSON reply
      try { return extractJson(await chat(model, messages, AbortSignal.timeout(40000))); }
      catch (e) {
        lastErr = e;
        if (e.status === 404 || e.status === 400) break;      // bad model name: try the next model
        if (e.status === 401 || e.status === 403) throw e;    // bad key: stop
      }
    }
  }
  throw lastErr;
}
// Optional Zhihu evidence. The exact endpoint and response shape depend on the official Zhihu
// developer API you get access to. Set ZHIHU_SEARCH_URL to a URL that accepts ?q=<query> and
// returns JSON; adapt pick() below to the real field names. If anything fails we return [] and
// the frontend falls back to "Search Zhihu" links, so the app never breaks.
async function fetchZhihu(queries){
  const url = process.env.ZHIHU_SEARCH_URL;
  if (!url || !queries.length) return [];
  const out = [];
  for (const q of queries.slice(0, 2)) {
    try {
      const res = await fetch(url + (url.includes('?') ? '&' : '?') + 'q=' + encodeURIComponent(q), {
        headers: process.env.ZHIHU_API_KEY ? { authorization: 'Bearer ' + process.env.ZHIHU_API_KEY } : {},
        signal: AbortSignal.timeout(8000)
      });
      if (!res.ok) continue;
      const j = await res.json();
      const list = j.data || j.results || j.items || [];
      for (const it of list.slice(0, 2)) {
        const excerpt = String(it.excerpt || it.content || it.summary || it.title || '').replace(/<[^>]+>/g, '').slice(0, 220);
        if (excerpt) out.push({ text: excerpt, source: 'Zhihu', url: it.url || it.link, query: q });
      }
    } catch (_) { /* ignore, best effort */ }
  }
  return out;
}

const handler = async (req, res) => {
  res.setHeader('cache-control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ error: 'POST only' });
  const ip = (req.headers['x-forwarded-for'] || req.socket?.remoteAddress || '').toString().split(',')[0];
  if (limited(ip)) return res.status(429).json({ error: 'Too many requests, try again later.' });
  if (!process.env.LLM_API_KEY) return res.status(503).json({ error: 'LLM_API_KEY not configured' });

  let body = req.body;
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch { body = {}; } }
  const text = String(body?.text || '').trim().slice(0, MAX_LEN);
  if (!/[一-鿿]/.test(text)) return res.status(400).json({ error: 'Please send a Chinese message.' });

  try {
    const ai = await callLLM(text);
    const queries = Array.isArray(ai.search_queries) ? ai.search_queries.filter(q => typeof q === 'string').slice(0, 3) : [];
    let evidence = await fetchZhihu(queries);
    let evidence_note;
    if (evidence.length) {
      evidence_note = 'Excerpts from Zhihu answers. Open the link to read the full discussion.';
    } else {
      evidence = queries.map(q => ({ text: 'Related Zhihu discussions for this situation.', query: q }));
      evidence_note = 'Zhihu excerpts unavailable right now. These links open live Zhihu searches for similar situations.';
    }
    delete ai.search_queries;
    // never trust model output shape blindly
    ai.risk_tags = (Array.isArray(ai.risk_tags) ? ai.risk_tags : []).slice(0, 3).map(t => Array.isArray(t) ? [String(t[0]), String(t[1] || 'soft')] : [String(t), 'soft']);
    return res.status(200).json({ ...ai, evidence, evidence_note });
  } catch (e) {
    console.error('analyze failed:', e.message);
    return res.status(502).json({ error: 'Analysis failed. Please try again.' });
  }
};

module.exports = handler;
module.exports.chat = chat;
module.exports.MODELS = MODELS;
module.exports.BASE = BASE;
