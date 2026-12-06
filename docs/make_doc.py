from docx import Document
from docx.shared import Pt, RGBColor
d = Document()
st = d.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(11)
def H(t,l=1): d.add_heading(t,level=l)
def P(t,b=False):
    p=d.add_paragraph(); r=p.add_run(t); r.bold=b; return p
def B(items):
    for i in items: d.add_paragraph(i,style='List Bullet')
d.add_heading('SilkRoad Sense',0)
P('AI Chinese Business Communication Assistant',True)
P('Zhihu Hackathon S3 · Greater Bay Area Co-Creation Season · AI × Going Global track')
P('Part 1: Project write-up   |   Part 2: Demo video script   |   Part 3: Submission checklist   |   Part 4: Deployment steps')

H('Part 1 – Project write-up')
H('Summary',2)
P('SilkRoad Sense is a one-page web app that helps international traders, for example South Asian buyers, understand Chinese business messages. The user pastes a Chinese message such as a WeChat text from a supplier. The app returns four cards: (1) an English and Urdu translation, (2) the likely intent behind the words with a confidence level and risk tags, (3) community evidence from Zhihu discussions about similar situations, and (4) a polite Chinese reply the user can send, with the reason it works.')
H('The problem',2)
P('Business Chinese is often indirect. "我们再考虑一下" literally means "we will think about it", but in context it is usually a gentle "no". Vague price offers ("价格好商量"), soft delivery promises ("交期我们尽量安排") and upfront payment requests ("请先付款，再寄样品") can hide risk. Word-by-word translators cannot capture this. A trader may spend weeks chasing a sale that is already declined, accept an unsafe payment request, or reply in a way that causes offence. Practical advice exists on Zhihu, but it is in Chinese and hard for foreign traders to find.')
H('The solution',2)
B(['Translation: fluent English, plus Urdu with a one-tap toggle.',
 'Hidden meaning: literal meaning versus probable intent, a low/medium/high confidence label, and neutral risk tags such as "Payment risk" or "Soft rejection".',
 'Community evidence: the AI proposes Chinese search queries; the backend fetches Zhihu excerpts when the Zhihu search API is available, and always provides links that open live Zhihu searches. Source links are shown so the user can check the original answers.',
 'Suggested reply: a polite Chinese reply with pinyin, an English meaning, a short rationale, and a copy button. Placeholders such as [quantity] show what the user must fill in.'])
H('Why it fits the hackathon',2)
P('The project targets the "出海 / Going Global" theme: a real cross-cultural B2B pain point in China–South Asia trade. It also touches "知识与探索 / Knowledge & Exploration" by turning Zhihu community knowledge into guidance for people who cannot read Chinese. It needs no accounts and no database, so it is realistic for the 48-hour build.')
H('How it works',2)
B(['Frontend: a single HTML page (no build step), mobile-friendly, light and dark mode.',
 'Backend: one serverless function, /api/analyze. It calls an OpenAI-compatible chat model with a structured-JSON prompt, then optionally calls the Zhihu search endpoint using the model\'s search queries.',
 'Reliability: five pre-cooked demo messages work even with no network or API key, so the live demo cannot fail. If the model call fails, the user sees a clear message. If Zhihu is unavailable, the evidence card falls back to search links.',
 'Model output fields: translation_en, translation_ur, literal, intent, confidence, risk_tags, search_queries, suggested_reply, reply_pinyin, reply_en, reply_reason.'])
H('Responsible-use design',2)
B(['No message storage. Users are warned not to paste contracts or personal data.',
 'Not legal or financial advice. Risk labels are neutral cautions to verify, never accusations such as "fraud".',
 'Low-confidence answers are labelled as such. The prompt tells the model not to invent Zhihu quotes; the demo evidence is clearly marked as paraphrased themes and links to real searches.',
 'Input is limited to 1000 characters with a simple rate limit; the page renders model output as plain text to avoid injection.'])
H('Roadmap after the hackathon',2)
B(['Fine-tune Urdu output and add Roman Urdu.','More scenario tags (deposit vs vague specification, MOQ, shipping terms).','Voice and image (screenshot) input for WeChat messages.','Native Zhihu-source citation quality checks.'])
H('Team and roles',2)
B(['Member A (Pakistan): UI, prompts, English/Urdu copy, model integration, demo video.','Member B (China): Zhihu API access, checking Chinese output quality, deployment, finalist pitch.'])
P('Roman Urdu summary: SilkRoad Sense aik AI website hai jo Chinese business messages ka English/Urdu translation deti hai, un ka asal maqsad aur possible risk batati hai, aur ek mohazzab jawab suggest karti hai. Yeh Pakistani traders ko Chinese suppliers ke indirect messages galat samajhne se bachati hai. Apne asli contracts ya private data paste na karein; yeh tool qanooni ya maali mashwara nahi deta aur koi data store nahi karta.')

H('Part 2 – Demo video script (about 2 minutes)')
t=d.add_table(rows=1,cols=3); t.style='Light Grid Accent 1'
for i,x in enumerate(['Time','On screen','Say']): t.rows[0].cells[i].text=x
rows=[('0:00–0:20','Title slide, then the app home','"Meet Ali, a Pakistani buyer. His supplier writes on WeChat: 我们再考虑一下. A translator says: we will think about it. Ali waits for weeks. It was a soft no. Chinese business messages are indirect, and that costs small traders time and money."'),
('0:20–0:50','Tap 我们再考虑一下 → four cards appear','"SilkRoad Sense shows four things. The translation. The hidden meaning: literal versus probable intent, probably a polite refusal, medium confidence. What other traders say, with links into Zhihu discussions. And a polite Chinese reply Ali can copy and send."'),
('0:50–1:20','Tap 请先付款，再寄样品','"Next: the supplier asks him to pay before sending the sample. The app tags Payment risk and Verify supplier, shows community advice, and suggests a reply that agrees but asks for a business licence, a company account and a protected payment route."'),
('1:20–1:40','Tap 价格好商量, then toggle Urdu','"Here, the price is negotiable is not a discount. The app suggests a concrete counter-offer. And with one tap, Ali reads the explanation in Urdu."'),
('1:40–2:00','Paste a NEW sentence live (shows Live AI badge), then closing slide','"It also works on any new message. SilkRoad Sense turns Zhihu knowledge into guidance for global traders: AI × Going Global. Next: more scenarios, better Urdu, and screenshot input. Thank you."')]
for r in rows:
    c=t.add_row().cells
    for i,x in enumerate(r): c[i].text=x
P('')
P('Recording tips: record at 1080p, use the deployed link, run through once before recording so the first request is warm, keep a demo-mode fallback (the example chips) in case the live call is slow.')

H('Part 3 – Submission checklist')
for x in ['Deploy on Vercel (Part 4) and test the public link on your phone.',
 'Rotate or restrict the Gemini API key after submission (it was shared in a chat).',
 'Check /api/health?test=1, then paste one NEW Chinese sentence and confirm the badge says "Live AI".',
 'Record the 2-minute demo video using the script above.',
 'Prepare the write-up: Part 1 of this document, exported to PDF if the form needs it.',
 'Prepare development notes: api/prompt.js (prompt), README.md, a few design screenshots.',
 'Confirm every team member is registered with a phone- and identity-verified Zhihu account and that the team size is within the limit.',
 'Claim the AI token credits if you have not already.',
 'Re-check the official hackathon page for the exact submission format, form and deadline (the event runs Dec 5–7, 2026; confirm the cut-off time in China Standard Time, UTC+8, which is 3 hours ahead of Pakistan).',
 'Confirm originality: all code is new for this hackathon.',
 'Submit early; do not wait for the last hour.']:
    d.add_paragraph('☐ '+x)

H('Part 4 – Deployment steps on Vercel (about 10 minutes)')
for x in ['Put the project folder in a GitHub repository (the .env file is git-ignored; never commit the API key), or install the Vercel CLI and run "vercel --prod" in the folder.',
 'In Vercel choose Add New → Project → import the repository. Framework preset: Other. No build command.',
 'Project Settings → Environment Variables. Add LLM_API_KEY (your Gemini key), LLM_BASE_URL = https://generativelanguage.googleapis.com/v1beta/openai , LLM_MODEL = gemini-flash-latest.',
 'Redeploy so the variables apply.',
 'Open YOUR-APP.vercel.app/api/health?test=1. It must show key_configured true and test ok true. If it shows an error, read the message (wrong key, wrong model name, quota).',
 'Open the site. Tap an example (Demo badge) and paste a new Chinese sentence (Live AI badge).',
 'Optional: set ZHIHU_SEARCH_URL and ZHIHU_API_KEY and adapt fetchZhihu() in api/analyze.js to the official Zhihu response.',
 'If live mode fails close to the deadline, the five example messages still work end to end. Say so honestly in the write-up.']:
    d.add_paragraph(x,style='List Number')
d.save('/home/claude/silkroad-sense/SilkRoad Sense Submission Pack.docx')
