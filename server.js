// Local dev server: node server.js  (serves index.html and /api/analyze)
const http = require('http'), fs = require('fs'), path = require('path');
const handler = require('./api/analyze.js'), health = require('./api/health.js');
try { fs.readFileSync('.env', 'utf8').split('\n').forEach(l => { const m = l.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, ''); }); } catch {}
http.createServer((req, res) => {
  res.status = c => { res.statusCode = c; return res; };
  res.json = o => { res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(o)); };
  if (req.url.startsWith('/api/health')) return health(req, res);
  if (req.url.startsWith('/api/analyze')) {
    let b = ''; req.on('data', d => b += d); req.on('end', () => { req.body = b; handler(req, res); }); return;
  }
  res.setHeader('content-type', 'text/html; charset=utf-8');
  res.end(fs.readFileSync(path.join(__dirname, 'index.html')));
}).listen(process.env.PORT || 3000, () => console.log('http://localhost:' + (process.env.PORT || 3000)));
