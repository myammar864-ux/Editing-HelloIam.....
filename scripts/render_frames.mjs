import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const OUT_FRAMES = path.join(ROOT, 'build', 'frames');
fs.mkdirSync(OUT_FRAMES, { recursive: true });

// Auto-detect Chrome or Edge on Windows/macOS/Linux
const BROWSER_CANDIDATES = [
  process.env.CHROME_PATH,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
].filter(Boolean);

const BROWSER = BROWSER_CANDIDATES.find((p) => fs.existsSync(p));
if (!BROWSER) throw new Error('Chrome/Edge not found. Set CHROME_PATH env variable.');

const USER_DATA = path.join(ROOT, 'build', '_chrome_profile');
fs.mkdirSync(USER_DATA, { recursive: true });

if (!fs.existsSync(path.join(ROOT, 'config.json'))) {
  throw new Error('Missing config.json in skill root. Copy config.example.json to config.json first.');
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
};

const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
  const fullPath = path.join(ROOT, urlPath === '/' ? 'templates/scene.html' : urlPath);
  if (fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
    const ext = path.extname(fullPath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
    fs.createReadStream(fullPath).pipe(res);
  } else {
    res.writeHead(404);
    res.end('Not found');
  }
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;
const sceneUrl = `http://127.0.0.1:${port}/templates/scene.html`;
console.log('Serving template at:', sceneUrl);

const debugPort = 9231;
const chrome = spawn(BROWSER, [
  '--headless=new',
  `--remote-debugging-port=${debugPort}`,
  `--user-data-dir=${USER_DATA}`,
  '--window-size=1080,1920',
  '--force-device-scale-factor=1',
  '--hide-scrollbars',
  '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding',
  '--no-first-run',
  '--no-default-browser-check',
  'about:blank'
], { stdio: 'ignore' });

async function waitForCDP() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${debugPort}/json/list`);
      const list = await r.json();
      const page = list.find((t) => t.type === 'page');
      if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch {}
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error('Browser CDP did not start in time');
}

const wsUrl = await waitForCDP();
const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => {
  ws.addEventListener('open', res, { once: true });
  ws.addEventListener('error', rej, { once: true });
});

let msgId = 0;
const pending = new Map();
ws.addEventListener('message', (ev) => {
  const data = JSON.parse(ev.data.toString());
  if (data.id && pending.has(data.id)) {
    const { resolve, reject } = pending.get(data.id);
    pending.delete(data.id);
    if (data.error) reject(new Error(data.error.message));
    else resolve(data.result);
  }
});

const send = (method, params = {}) => new Promise((resolve, reject) => {
  const id = ++msgId;
  pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params }));
});

try {
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: sceneUrl });

  const readyRes = await send('Runtime.evaluate', {
    expression: `(async () => {
      await new Promise(r => document.readyState === 'complete' ? r() : window.addEventListener('load', r, { once: true }));
      const info = await window.__SCENE_READY__;
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      return info;
    })()`,
    awaitPromise: true,
    returnByValue: true,
  });
  console.log('Scene ready:', JSON.stringify(readyRes.result.value));

  const START_FRAME = Number(process.env.START_FRAME ?? 0);
  const END_FRAME = Number(process.env.END_FRAME ?? 425);
  const t0 = Date.now();
  for (let f = START_FRAME; f <= END_FRAME; f++) {
    await send('Runtime.evaluate', {
      expression: `(async () => { window.renderFrame(${f}); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); })()`,
      awaitPromise: true,
    });
    const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
    fs.writeFileSync(path.join(OUT_FRAMES, `f_${String(f).padStart(4, '0')}.png`), Buffer.from(shot.data, 'base64'));
    if (f % 50 === 0 || f === END_FRAME) {
      console.log(`Rendered frame ${f}/${END_FRAME} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    }
  }
  console.log('ALL FRAMES RENDERED SUCCESSFULLY!');
} finally {
  ws.close();
  chrome.kill();
  server.close();
}
