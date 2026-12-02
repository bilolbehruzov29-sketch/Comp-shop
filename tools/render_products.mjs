#!/usr/bin/env node
/**
 * Render product "photos" with the procedural 3D models.
 *
 *   python manage.py export_render_jobs > /tmp/jobs.json
 *   node tools/render_products.mjs /tmp/jobs.json demo_media/products [--only slug1,slug2] [--views 2]
 *   python manage.py import_product_renders demo_media/products
 *
 * Requires Playwright with Chromium (`npm i -D playwright && npx playwright install chromium`).
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [jobsFile, outDir, ...rest] = process.argv.slice(2);
if (!jobsFile || !outDir) { console.error('usage: render_products.mjs jobs.json outDir [--only a,b] [--views 2]'); process.exit(1); }
const arg = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : d; };
const only = arg('--only', '') ? new Set(arg('--only').split(',')) : null;
const views = +arg('--views', 2);
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8')).filter(j => !only || only.has(j.slug));
fs.mkdirSync(outDir, { recursive: true });

const types = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.css': 'text/css' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  const file = url === '/' ? path.join(ROOT, 'tools/studio/index.html') : path.join(ROOT, url);
  if (!file.startsWith(ROOT) || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1000, height: 750 } });
page.on('pageerror', e => console.error('pageerror:', e.message));
await page.goto(`http://127.0.0.1:${port}/`);
await page.waitForFunction(() => window.studioReady === true, null, { timeout: 60000 });
let done = 0;
for (const job of jobs) {
  for (let v = 0; v < views; v++) {
    const data = await page.evaluate(([j, vi]) => window.renderJob(j, vi), [job, v]);
    fs.writeFileSync(path.join(outDir, `${job.slug}-${v + 1}.webp`), Buffer.from(data.split(',')[1], 'base64'));
  }
  done++;
  if (done % 10 === 0 || done === jobs.length) console.log(`${done}/${jobs.length}`);
}
await browser.close();
server.close();
