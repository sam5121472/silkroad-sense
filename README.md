# SilkRoad Sense

Paste a Chinese business message → translation (EN/Urdu), hidden meaning + confidence + risk tags, Zhihu community evidence, and a suggested Chinese reply. Built for Zhihu Hackathon S3 (AI × Going Global).

## Files
- `index.html` – the whole frontend (works alone in demo mode with 5 pre-cooked messages)
- `api/analyze.js`, `api/prompt.js` – serverless backend + the system prompt (use as prompt log)
- `server.js` – local dev server

## Run locally
```
cp .env.example .env   # paste your Gemini key into LLM_API_KEY
node server.js         # http://localhost:3000
```

## Deploy on Vercel
1. Put this folder in a GitHub repo (do NOT commit `.env`; it is git-ignored), then Vercel > Add New > Project > import it. Framework preset: "Other". No build command.
   (Alternative without GitHub: `npm i -g vercel`, then `vercel --prod` inside this folder.)
2. Project > Settings > Environment Variables (Production + Preview), add:
   - `LLM_API_KEY` = your Gemini key
   - `LLM_BASE_URL` = `https://generativelanguage.googleapis.com/v1beta/openai`
   - `LLM_MODEL` = `gemini-flash-latest` (any model your key can use, e.g. `gemini-2.5-flash`)
3. Redeploy (Deployments > ... > Redeploy), so the variables take effect.
4. Open `https://YOUR-APP.vercel.app/api/health?test=1` -> should show `"key_configured":true` and `"test":{"ok":true}`. If not, the error text tells you why (wrong key, wrong model name, quota).
5. Open the site, paste a NEW Chinese sentence. The badge must say "Live AI".

## Zhihu evidence
Set `ZHIHU_SEARCH_URL` (+ `ZHIHU_API_KEY`) to the official Zhihu search endpoint you get from the hackathon, and adapt the field names in `fetchZhihu()` in `api/analyze.js`. Without it, the app shows live "Search Zhihu" links per situation, and the demo examples carry clearly labelled paraphrased themes (not quotes).

## Notes
- No database; messages are not stored. Input limited to 1000 chars; simple rate limit.
- Add the official Liu Kanshan mascot asset yourself if you have it (not bundled).
