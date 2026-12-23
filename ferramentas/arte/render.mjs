// Tira a foto de cada SVG (pasta de entrada) em PNG com fundo transparente, no tamanho pedido. Usado por renderizar.py.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const lista = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const b = await chromium.launch();
for (const { svg, png, w, h, html } of lista) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  const corpo = html || fs.readFileSync(svg, 'utf8').replace('<svg ', `<svg style="display:block;width:${w}px;height:${h}px" `);
  await p.setContent(`<!doctype html><body style="margin:0;background:transparent">${corpo}`);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(150);
  await p.screenshot({ path: png, omitBackground: true });
  await p.close();
}
await b.close();
