// Local static host for the official Three.js LDrawLoader diagnostic page.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const port = Number(process.env.PORT || 8765);
const types = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mpd': 'text/plain; charset=utf-8', '.ldr': 'text/plain; charset=utf-8',
  '.dat': 'text/plain; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
};

function receive(req, res, output, maxBytes) {
  const chunks = [];
  let size = 0;
  req.on('data', chunk => {
    size += chunk.length;
    if (size > maxBytes) {
      res.writeHead(413); res.end('too large'); req.destroy();
    } else chunks.push(chunk);
  });
  req.on('end', () => {
    try {
      fs.writeFileSync(output, Buffer.concat(chunks));
      res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{"ok":true}');
    } catch (error) { res.writeHead(500); res.end(String(error)); }
  });
}

http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (req.method === 'POST' && url.pathname.startsWith('/capture/')) {
    const name = path.basename(url.pathname);
    if (!/^\d{4}-(control|side|three-quarter)\.png$/.test(name)) {
      res.writeHead(400); return res.end('bad capture name');
    }
    return receive(req, res, path.join(root, 'captures', name), 16_000_000);
  }
  if (req.method === 'POST' && url.pathname === '/metrics') {
    let body = '';
    req.setEncoding('utf8');
    req.on('data', chunk => { body += chunk; if (body.length > 100_000) req.destroy(); });
    req.on('end', () => {
      try {
        const data = JSON.parse(body);
        if (!['4910', '7310'].includes(data.set)) throw Error('bad set');
        fs.writeFileSync(path.join(root, 'captures', `${data.set}-metrics.json`), JSON.stringify(data, null, 2) + '\n');
        res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{"ok":true}');
      } catch (error) { res.writeHead(400); res.end(String(error)); }
    });
    return;
  }
  if (req.method !== 'GET') { res.writeHead(405); return res.end('method not allowed'); }
  let requested;
  try { requested = decodeURIComponent(url.pathname); } catch { res.writeHead(400); return res.end('bad path'); }
  const file = path.resolve(root, '.' + (requested === '/' ? '/index.html' : requested));
  if (!file.startsWith(root + path.sep)) { res.writeHead(403); return res.end('outside viewer'); }
  fs.readFile(file, (error, bytes) => {
    if (error) { res.writeHead(404); return res.end('not found'); }
    res.writeHead(200, { 'Content-Type': types[path.extname(file).toLowerCase()] || 'application/octet-stream' });
    res.end(bytes);
  });
}).listen(port, '127.0.0.1', () => console.log(`T084 viewer http://127.0.0.1:${port}/`));
