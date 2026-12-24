// Meerkat.bot · ementa e páginas estáticas no Chromium: idioma, links para o jogo,
// celular sem rolagem lateral, movimento reduzido, páginas de aula e 404.
// Uso: node testes/e2e.js http://localhost:8765/   (servidor na raiz do repositório)
const { chromium, devices } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
let falhas = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };

(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ locale: 'pt-BR' })).newPage();
  const erros = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });

  await p.goto(BASE + 'ementa/?lang=pt');
  ok(await p.locator('.voltar-cf').count() === 1, 'ementa sem "< Code Fauna"');
  ok((await p.textContent('#jornada h2')).includes('quatro tintas'), 'título da ementa em português');
  ok(await p.locator('a[href="../"]').count() >= 1, 'a ementa não leva ao jogo (../)');
  ok(await p.locator('.no').count() === 10, 'a ementa não lista os 10 mundos');
  await p.click('[data-set-lang="en"]');
  ok((await p.textContent('#jornada h2')).includes('four inks'), 'o botão de idioma não traduziu a ementa');
  ok(await p.evaluate(() => document.documentElement.lang) === 'en', 'lang do documento não mudou');

  // celular
  const m = await (await b.newContext({ ...devices['iPhone 13'] })).newPage();
  for (const u of ['ementa/', '', 'aulas/o-que-sao-embeddings/']) {
    await m.goto(BASE + u); await m.waitForTimeout(500);
    ok(await m.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), `rolagem lateral no celular em /${u}`);
  }
  // movimento reduzido: nada anima
  const r = await (await b.newContext({ reducedMotion: 'reduce' })).newPage();
  await r.goto(BASE + 'ementa/'); await r.waitForTimeout(300);
  ok(await r.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches && !document.getAnimations().some(a => a.playState === 'running')), 'ementa não pausou as animações com movimento reduzido');
  await r.goto(BASE); await r.waitForSelector('.bilhete');
  ok(await r.evaluate(() => document.documentElement.classList.contains('sem-movimento')), 'jogo não respeitou movimento reduzido');
  // aulas
  await p.goto(BASE + 'aulas/o-que-sao-embeddings/');
  ok(await p.locator('a[href="../../#/licao/m05-1"]').count() >= 1, 'a aula não leva à lição no jogo');
  ok(await p.locator('script[type="application/ld+json"]').count() === 1, 'a aula não tem JSON-LD');
  ok(!erros.length, 'erros no console: ' + erros.join(' | '));
  ok((await p.textContent('.marca')).trim() === 'Meerkat.bot', 'a marca da aula está errada');
  await p.goto(BASE + 'aulas/');
  ok(await p.locator('.mundo li a').count() === 50, 'o índice não lista as 50 aulas');
  await p.goto(BASE + '?lang=pt'); await p.waitForSelector('.bilhete');
  ok(await p.locator('.rodape-jogo a[href="aulas/"]').count() === 1, 'o jogo não leva às aulas abertas');
  // 404 (usa caminhos absolutos /meerkat-bot/, que só existem no GitHub Pages: por isso fica fora da conferência do console)
  await p.goto(BASE + '404.html');
  ok(await p.locator('a[href="/meerkat-bot/"]').count() >= 1, 'a 404 não leva ao jogo');
  await b.close();
  console.log(`${oks} conferências ok, ${falhas} falharam`);
  process.exit(falhas ? 1 : 0);
})();
