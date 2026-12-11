import { chromium } from 'playwright-core';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const BUILD_DIR = path.join(ROOT, 'build');
const FRAMES_DIR = path.join(BUILD_DIR, 'frames');
fs.mkdirSync(FRAMES_DIR, { recursive: true });

const cfgPath = fs.existsSync(path.join(ROOT, 'config.json'))
  ? path.join(ROOT, 'config.json')
  : path.join(ROOT, 'config.template.json');
const config = JSON.parse(fs.readFileSync(cfgPath, 'utf-8'));

const manifestPath = path.join(BUILD_DIR, 'assets_manifest.json');
const assets = fs.existsSync(manifestPath)
  ? JSON.parse(fs.readFileSync(manifestPath, 'utf-8'))
  : { projects: [] };

const isVert = config.aspect_ratio === '9:16';
const width = isVert ? 720 : 1280;
const height = isVert ? 1280 : 720;
const TOTAL_FRAMES = 846;

// Allow preview mode: node render.mjs --preview 8,280,725
const previewArgIdx = process.argv.indexOf('--preview');
const frameList = previewArgIdx !== -1 && process.argv[previewArgIdx + 1]
  ? process.argv[previewArgIdx + 1].split(',').map(n => parseInt(n.trim(), 10))
  : Array.from({ length: TOTAL_FRAMES }, (_, i) => i);

async function main() {
  const browser = await chromium.launch({
    executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    headless: true,
    args: ['--no-sandbox', '--disable-gpu-sandbox']
  });
  const page = await browser.newPage({ viewport: { width, height } });
  const sceneUrl = 'file:///' + path.join(ROOT, 'templates', 'scene.html').replace(/\\/g, '/');
  await page.goto(sceneUrl, { waitUntil: 'networkidle' });
  await page.evaluate(({ cfg, ast }) => window.initScene(cfg, ast), { cfg: config, ast: assets });

  const outDir = previewArgIdx !== -1 ? path.join(BUILD_DIR, 'preview') : FRAMES_DIR;
  fs.mkdirSync(outDir, { recursive: true });

  for (const f of frameList) {
    await page.evaluate((idx) => window.renderFrame(idx), f);
    const outPath = path.join(outDir, `f${String(f).padStart(4, '0')}.png`);
    await page.screenshot({ path: outPath, type: 'png' });
    if (previewArgIdx === -1 && f % 100 === 0) console.log(`Rendered frame ${f}/${TOTAL_FRAMES}`);
  }
  await browser.close();
  console.log(`Done! Rendered ${frameList.length} frame(s) at ${width}x${height}.`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
