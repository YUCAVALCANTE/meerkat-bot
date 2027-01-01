// Meerkat.bot · ponta a ponta: um navegador joga as 62 lições e missões até o fim, com as respostas tiradas do próprio
// conteúdo, inclusive o Python de verdade (Pyodide, com o modelo simulado) em cada missão de código. Confere também: errar faz a
// pergunta voltar, XP sobe, o mapa libera em ordem, o painel do turno aparece, o projeto final dá nota e entrega os arquivos, as telas abrem, e o
// console fica limpo. As bancadas são resolvidas com as mesmas contas do jogo (js/jogo/logica.js).
// Uso: node testes/jogo.mjs http://localhost:8765/   (servidor na raiz do repositório)
//   FOTOS=/pasta guarda uma captura de cada bancada e missão · CELULAR=1 joga em tela de celular
//   MUNDOS=03,07 joga só esses mundos (MUNDOS=telas, só as telas) · PYODIDE=/pasta usa uma cópia local do Pyodide em vez da CDN · LINGUA=en joga em inglês
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { confusao, recortar, vaoDe, contaOrcamento, recallHibrida, defeitoDoMapa } = await import('../js/jogo/logica.js');
const { chromium } = require('playwright');

const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const LG = process.env.LINGUA || 'pt';
const ler = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const MUNDOS = ler('conteudo/jogo/mundos.json').mundos;
const LICOES = MUNDOS.flatMap(m => ler(`conteudo/jogo/mundo-${m.numero}.json`));
const DEF = Object.fromEntries(LICOES.map(u => [u.id, u]));
const IDS = MUNDOS.flatMap(m => [...m.licoes, m.desafio]);
const EX = Object.fromEntries(LICOES.flatMap(u => u.exercicios.map(e => [e.id, e])));
const tx = o => (o && typeof o === 'object' && 'pt' in o ? o[LG] : o);
const T = (pt, en) => (LG === 'en' ? en : pt);
const soLetras = s => String(s).replace(/\*\*|`/g, '').replace(/\s+/g, ' ').trim();
const CONTINUAR = T('Continuar', 'Continue');

let falhas = 0, oks = 0, paineis = 0;
const ok = (cond, msg) => { if (cond) oks++; else { falhas++; console.log('  FALHOU:', msg); } };
const erros = [], envios = [];
const b = await chromium.launch();

async function novaPagina(estado) {
  const ctx = await b.newContext({ viewport: process.env.CELULAR ? { width: 390, height: 844 } : { width: 1280, height: 800 }, locale: 'pt-BR' });
  if (process.env.PYODIDE) await ctx.route('https://cdn.jsdelivr.net/**', r => {
    const f = path.join(process.env.PYODIDE, r.request().url().split('/').pop());
    const tipo = { js: 'text/javascript', wasm: 'application/wasm', json: 'application/json' }[f.split('.').pop()] || 'application/octet-stream';
    return fs.existsSync(f) ? r.fulfill({ path: f, contentType: tipo, headers: { 'access-control-allow-origin': '*' } }) : r.abort();
  });
  const p = await ctx.newPage();
  // 404 só conta fora de /code-fauna/ (os arquivos comuns moram no hub e não existem neste servidor local)
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });
  p.on('response', r => { if (r.status() >= 400 && !new URL(r.url()).pathname.startsWith('/code-fauna/')) erros.push(`${r.status()} ${r.url()}`); });
  p.on('pageerror', e => erros.push('PAGEERROR ' + (e.stack || e.message).split('\n').slice(0, 4).join(' | ')));
  p.on('request', r => { if (/supabase\.co\/rest\/v1\/eventos/.test(r.url())) envios.push(r.url()); });
  if (estado) await ctx.addInitScript(e => { if (!localStorage.getItem('meerkat-bot:v1')) localStorage.setItem('meerkat-bot:v1', JSON.stringify(e)); }, estado);
  return p;
}
const comConcluidas = n => ({ v: 1, ajustes: { idioma: LG, sons: false, metricas: false }, licoes: Object.fromEntries(IDS.slice(0, n).map(id => [id, { concluida: true, concluidaEm: Date.now(), passo: 0 }])), xp: 0, dias: [], meta: { porSemana: 0 }, revisao: {}, revisoes: [], previsoes: [], diagnostico: null, antesVisto: true });

// Valores possíveis de um controle deslizante (mínimo + k passos)
const passos = ({ min, max, passo }) => Array.from({ length: Math.round((max - min) / passo) + 1 }, (_, k) => +(min + k * passo).toFixed(6));

async function resolverBancada(p, ex) {
  const d = ex.bancada, area = p.locator('.bancada').last();
  const conferir = () => p.locator('.foco-acoes .foco-btn:visible').click();
  const deslizar = (v, n = 0) => area.locator('input[type=range]').nth(n).evaluate((el, x) => { el.value = String(x); el.dispatchEvent(new Event('input', { bubbles: true })); }, v);
  const arrumar = async certos => {
    for (let pos = 0; pos < certos.length; pos++) for (let g = 0; g < 20; g++) {
      const atuais = (await area.locator('.cartao-txt').allInnerTexts()).map(soLetras);
      if (atuais[pos] === certos[pos]) break;
      await area.locator('.cartao-inst').nth(atuais.indexOf(certos[pos])).locator('.mover').first().click();
    }
  };
  // nos mapas, nenhum nome ou rótulo pode sair da folha
  const cabe = async () => { const fora = await area.locator('.mapa-svg').evaluate(m => [...m.querySelectorAll('text')].filter(x => { const q = x.getBBox(); return q.x < 0 || q.x + q.width > 400; }).map(x => x.textContent)); ok(!fora.length, `${ex.id}: saiu da folha do mapa: ${fora}`); };
  if (d.tipo === 'ordenar') { await arrumar(d.cartoes.map(c => soLetras(tx(c.texto)))); await conferir(); await p.waitForTimeout(1900); }
  else if (d.tipo === 'classificar') { for (let i = 0; i < d.itens.length; i++) await area.locator('.cl-item').nth(i).locator(`input[value="${d.itens[i].certa}"]`).check(); await conferir(); }
  else if (d.tipo === 'limiar') {
    const m = d.meta || {}, custo = c => m.custo ? c.fn * m.custo.fn + c.fp * m.custo.fp : 0;
    const passa = c => (m.recall_min == null || c.recall >= m.recall_min - 1e-9) && (m.precisao_min == null || c.precisao >= m.precisao_min - 1e-9) && (m.custo_max == null || custo(c) <= m.custo_max + 1e-9);
    const v = passos({ min: 0, max: 1, passo: d.passo || 0.05 }).find(l => passa(confusao(d.itens, l)));
    ok(v != null, `${ex.id}: nenhum limiar cumpre a meta`); await deslizar(v); await conferir();
  } else if (d.tipo === 'hibrida') {
    const v = passos({ min: 0, max: 1, passo: 0.1 }).find(w => recallHibrida(d, w) >= d.recall_min - 1e-9);
    ok(v != null, `${ex.id}: nenhum peso cumpre a meta`); await deslizar(v); await conferir();
  } else if (d.tipo === 'rastro') {
    const errada = d.certa ? 0 : 1;
    await area.locator('.rastro-passo').nth(errada).click(); await conferir();
    ok(await area.locator('.rastro-passo.errado').count() === 1, `${ex.id}: o passo errado não foi marcado`);
    await area.locator('.rastro-passo').nth(d.certa).click(); await conferir();
  } else if (d.tipo === 'contexto') {
    for (const [i, x] of d.pecas.entries()) if (x.papel === 'precisa') await area.locator('.ctx-peca').nth(i).click();
    await conferir();
  } else if (d.tipo === 'recorte') {
    const texto = tx(d.texto), vaos = d.respostas.map(r => vaoDe(texto, tx(r.trecho)));
    const serve = (t, s) => { const cs = recortar(texto, t, s); return vaos.every(([a, b]) => cs.some(([x, y]) => x <= a && b <= y)) && cs.map(([x, y]) => y - x).sort((a, b) => b - a).slice(0, d.k).reduce((a, b) => a + b, 0) <= d.maximo; };
    let achou = null;
    d.tamanhos.forEach((t, i) => (t ? d.sobras : [0]).forEach((s, k) => { if (!achou && !(t && s >= t) && serve(t, s)) achou = [i, t ? k : null]; }));
    ok(achou, `${ex.id}: nenhum recorte serve`);
    await area.locator('.chaves').nth(0).locator('input').nth(achou[0]).check();
    if (achou[1] != null) await area.locator('.chaves').nth(1).locator('input').nth(achou[1]).check();
    await conferir();
  } else if (d.tipo === 'orcamento') {
    let achou = null;
    const tenta = esc => { if (achou) return; if (esc.length === d.controles.length) { const r = contaOrcamento(d, esc); if (r.custo <= d.custo_max && r.q >= d.qualidade_min && r.s <= d.espera_max + 1e-9) achou = esc; return; } d.controles[esc.length].opcoes.forEach((_, i) => tenta([...esc, i])); };
    tenta([]); ok(achou, `${ex.id}: nenhuma combinação cumpre as metas`);
    for (const [k, i] of achou.entries()) await area.locator('.chaves').nth(k).locator('input').nth(i).check();
    await conferir();
  } else if (d.tipo === 'aprovar') {
    // erra a primeira de propósito: ela tem de voltar no fim da fila
    let errou = false;
    for (let g = 0; g < d.acoes.length + 1; g++) {
      const nome = (await area.locator('.pedido-nome').innerText()).trim(), ctx = await area.locator('.pedido > p').last().innerText();
      const a = d.acoes.find(x => tx(x.nome) === nome && soLetras(tx(x.contexto)) === soLetras(ctx));
      const alvo = errou ? a.certa : ['liberar', 'pedir', 'barrar'].find(x => x !== a.certa); errou = true;
      await area.locator(`.carimbar.c-${alvo}`).click(); await area.locator('.cancela-volta .btn').click();
    }
  } else if (d.tipo === 'ligar') {
    // primeiro, as pontas trocadas: a explicação aparece e a ficha continua na mesa
    for (const [k, fi] of d.fichas.entries()) {
      const pos = async c => { for (let i = 0; i < 3; i++) await area.locator('.ligar-campo select').nth(i).selectOption(c[i]); await conferir(); };
      if (!fi.certa) { await area.locator('.ligar-mesa > .btn').click(); continue; }
      if (!k) { await pos([...fi.certa].reverse().map((x, i) => i === 1 ? fi.certa[1] : x)); ok(/trocadas|swapped/.test(await p.locator('.foco-rodape').innerText()), `${ex.id}: não explicou as pontas trocadas`); }
      await pos(fi.certa);
    }
    await cabe();
    ok(await area.locator('.mp-seta').count() === d.prontas.length + d.fichas.filter(x => x.certa).length, `${ex.id}: faltou seta no mapa`);
  } else if (d.tipo === 'andar') {
    for (const q of d.perguntas) {
      const fim = q.resposta ?? q.para, busca = [[q.inicio, []]]; let trilha;
      for (let x; (x = busca.shift());) { if (x[0] === fim) { trilha = x[1]; break; } d.setas.filter(a => a.de === x[0]).forEach(a => busca.push([a.para, [...x[1], a]])); }
      ok(trilha && trilha.length <= d.saltos, `${ex.id}: a resposta não cabe nos saltos`);
      await area.locator('.acoes .btn').last().click(); // "não sei" cedo demais não passa
      ok(await p.locator('.foco-rodape.nao').count() === 1, `${ex.id}: aceitou “não sei” sem andar`);
      for (const a of trilha) await area.locator('.andar-saidas .btn', { hasText: tx(d.nos.find(n => n.id === a.para).texto) }).click();
      if (q.resposta) await conferir(); else await area.locator('.acoes .btn').last().click();
    }
  } else if (d.tipo === 'etapas') {
    const monta = esc => ({ ...d, setas: [...d.fixas, ...esc.flatMap((i, k) => d.decisoes[k].opcoes[i].setas)], limite: esc.some((i, k) => d.decisoes[k].opcoes[i].limite) });
    const certa = d.decisoes.map(x => x.opcoes.findIndex(o => o.certa)), marca = async esc => { for (const [k, i] of esc.entries()) await area.locator('.chaves').nth(k).locator('input').nth(i).check(); };
    ok(!defeitoDoMapa(monta(certa)), `${ex.id}: o mapa certo tem defeito ${JSON.stringify(defeitoDoMapa(monta(certa)))}`);
    const ruim = certa.map((_, k) => certa.map((c, j) => j === k ? d.decisoes[k].opcoes.findIndex((o, i) => i !== c) : c)).filter(e => defeitoDoMapa(monta(e)));
    // todas as combinações: só passa a certa; na viagem, também vale montar de novo depois de um "não", porque a volta tem limite
    const todas = d.decisoes.reduce((l, x) => l.flatMap(e => x.opcoes.map((_, i) => [...e, i])), [[]]), passam = todas.filter(e => !defeitoDoMapa(monta(e)));
    ok(passam.length === (ex.id === 'm08-6.2' ? 2 : 1), `${ex.id}: ${passam.length} combinações passam: ${JSON.stringify(passam)}`);
    for (const e of [...ruim, certa]) { await marca(e); await cabe(); }
    await marca(ruim[0]); await conferir(); ok(await area.locator('.mp-no.ruim').count() > 0, `${ex.id}: o defeito não foi mostrado no mapa`);
    await marca(certa); await conferir(); await area.locator('.seq-texto li').nth(d.execucao.length - 1).waitFor({ timeout: 20000 }); await p.waitForTimeout(900);
  } else if (d.tipo === 'defeitos') {
    let errou = false;
    for (let g = 0; g < d.mapas.length + 1; g++) {
      const nome = (await area.locator('.andar-pergunta').innerText()).trim(), m = d.mapas.find(x => tx(x.titulo) === nome), achado = defeitoDoMapa(m); await cabe();
      ok((achado?.tipo || 'certo') === m.certa, `${ex.id}: “${nome}” deveria ser ${m.certa}, a conta diz ${achado?.tipo}`);
      await area.locator(`[data-laudo=${errou ? m.certa : m.certa === 'beco' ? 'gira' : 'beco'}]`).click(); errou = true; await conferir();
    }
  } else if (d.tipo === 'percurso') {
    await cabe();
    ok(await area.locator('.mapa-texto').count() === 1, `${ex.id}: falta o mapa em texto`);
    for (const q of d.passos) {
      await conferir();
      if (q.queda) { const c = q.queda.opcoes.findIndex(o => o.ok), r = q.queda.opcoes.findIndex(o => !o.ok); await area.locator(`.queda [data-op="${r}"]`).click(); ok(await area.locator('.queda .nao').innerText(), `${ex.id}: a retomada errada não foi explicada`); await area.locator(`.queda [data-op="${c}"]`).click(); }
    }
  }
}

const foto = async (p, nome) => { if (process.env.FOTOS) { await p.waitForTimeout(1200); await p.screenshot({ path: path.join(process.env.FOTOS, `${nome}.png`) }); } };

async function jogar(p, id, { errarPrimeira = false } = {}) {
  await p.goto(`${BASE}?lang=${LG}#/licao/${id}`);
  await p.waitForSelector('.foco-btn', { state: 'attached' });
  const btn = p.locator('.foco-btn').first();
  let errou = !errarPrimeira, viuRepetida = false; const vezes = {};
  for (let g = 0; g < 60; g++) {
    if (await p.locator('.fim-licao').count()) return { viuRepetida };
    const t = (await btn.textContent()).trim();
    if (await btn.isVisible() && (t === T('Entendi', 'Got it') || t === CONTINUAR)) { await btn.click(); await p.waitForTimeout(40); continue; }
    const exId = await p.locator('.exercicio').getAttribute('data-ex'), ex = EX[exId];
    vezes[exId] = (vezes[exId] || 0) + 1;
    if (vezes[exId] > 1) viuRepetida = true;
    if (vezes[exId] > 2) { ok(false, `${exId}: não passou`); return { travou: true }; }
    if (ex.tipo === 'escolha') {
      let k = ex.opcoes.findIndex(o => o.ok);
      if (!errou) { k = ex.opcoes.findIndex(o => !o.ok); errou = true; }
      await p.locator('.opcao').nth(k).click(); await btn.click();
    } else if (ex.tipo === 'numero') {
      await p.locator('.campo-num').fill(LG === 'pt' ? String(ex.valor).replace('.', ',') : String(ex.valor)); await btn.click();
    } else if (ex.tipo === 'codigo') {
      await p.locator('.foco textarea').fill(tx(ex.solucao)); await btn.click();
      await p.locator('.foco-rodape.ok, .foco-rodape.nao').waitFor({ timeout: 120000 });
      await foto(p, exId);
      let passou = await p.locator('.foco-rodape.ok').count();
      // SEM_PYTHON=1: sem acesso ao Pyodide (máquina sem rede), segue pela solução comentada para testar o resto
      if (!passou && process.env.SEM_PYTHON) { await p.getByRole('button', { name: T('Ver a solução e seguir', 'See the solution and go on') }).click(); await p.waitForTimeout(80); passou = 1; continue; }
      ok(passou, `${exId}: a solução não passou no navegador: ${(await p.locator('.foco-retorno').innerText()).slice(0, 200)}`);
      if (!passou) return { travou: true };
if (await p.locator('.turno-painel:visible').count()) paineis++;
    } else {
      if (ex.previsao) { await p.locator('.pv-op input').nth(ex.previsao.certa).check(); await p.locator('.pv-conf input').nth(1).check(); await btn.click(); await p.waitForSelector('.bancada'); }
      await foto(p, exId);
      await resolverBancada(p, ex); await p.waitForTimeout(80);
      const t2 = (await btn.textContent()).trim();
      ok(t2 === CONTINUAR && await btn.isVisible(), `${exId} (${ex.bancada.tipo}): a bancada não liberou o Continuar`);
      if (t2 !== CONTINUAR) return { travou: true };
    }
    await p.waitForTimeout(40);
  }
  ok(false, `${id}: a lição não terminou`);
  return { travou: true };
}

// 1. joga os mundos, alguns ao mesmo tempo (cada página abre com os mundos anteriores já concluídos)
const quais = process.env.MUNDOS?.split(','), fila = MUNDOS.filter(m => !quais || quais.includes(m.numero));
await Promise.all(Array.from({ length: Math.min(3, fila.length) }, async () => {
  for (let m; (m = fila.shift());) {
    const ids = [...m.licoes, m.desafio], p = await novaPagina(comConcluidas(IDS.indexOf(ids[0])));
    try {
      for (const id of ids) {
        const r = await jogar(p, id, { errarPrimeira: id === 'm01-1' });
        if (id === 'm01-1') ok(r.viuRepetida, 'a pergunta errada não voltou no fim da lição');
        if (r.travou) break;
        if (id === m.desafio) await foto(p, `${id}-fim`);
        if (DEF[id].projeto && !process.env.SEM_PYTHON) {
          ok(/100/.test(await p.locator('.rubrica caption').innerText()), 'a nota do projeto não apareceu');
          const baixado = {};
          for (const [k, nome] of ['assistente.py', 'meerkat.py', 'README.md'].entries()) {
            const [dl] = await Promise.all([p.waitForEvent('download'), p.locator('.atlas-arquivos .btn').nth(k).click()]);
            ok(dl.suggestedFilename() === nome, `arquivo do projeto: ${dl.suggestedFilename()}`);
            baixado[nome] = fs.readFileSync(await dl.path(), 'utf8');
            if (process.env.SAIDA) fs.writeFileSync(path.join(process.env.SAIDA, nome), baixado[nome]);
          }
          ok(/import meerkat|from meerkat/.test(baixado['assistente.py']) && baixado['meerkat.py'].includes('class Client') && !/undefined/.test(baixado['README.md']), 'os arquivos do projeto saíram incompletos');
        }
      }
      const st = await p.evaluate(() => JSON.parse(localStorage.getItem('meerkat-bot:v1')));
      ok(ids.every(id => st.licoes[id]?.concluida || (process.env.SEM_PYTHON && DEF[id].projeto)), `mundo ${m.numero}: nem tudo ficou concluído`);
      ok(st.xp >= 80, `mundo ${m.numero}: XP baixo (${st.xp})`);
      console.log(`  ✓ mundo ${m.numero}`);
    } catch (e) { ok(false, `mundo ${m.numero}: ${e.message.split('\n').slice(0, 6).join(' | ')}`); }
    await p.context().close();
  }
}));

// 2. telas
if (!quais || quais.includes('telas')) {
  ok(quais || process.env.SEM_PYTHON || paineis > 20, `o painel do turno apareceu só ${paineis} vezes`);
  let p = await novaPagina();
  await p.goto(`${BASE}?lang=pt`); await p.waitForSelector('.bilhete');
  ok(await p.locator('.voltar-cf').count() === 1, 'falta o botão "< Code Fauna" no topo');
  ok(await p.locator('.marcos').count() === 10, 'o mapa não mostra os 10 mundos');
  await p.goto(`${BASE}?lang=pt#/licao/${IDS[1]}`); await p.waitForTimeout(400);
  ok(!(await p.locator('.foco').count()), 'abriu uma lição travada pelo endereço');
  await p.context().close();

  p = await novaPagina(comConcluidas(IDS.length));
  for (const [rota, sel] of [['', '.faixa-cert'], ['caderno', '.termos'], ['colecao', '.conq-lista'], ['certificado', '.certificado'], ['diagnostico', '.diag-lista'], ['revisao', '.exercicio']]) {
    await p.goto(`${BASE}?lang=pt#/${rota}`); await p.waitForTimeout(500);
    ok(await p.locator(sel).count() > 0, `a tela ${rota || 'início'} não mostrou ${sel}`);
  }
  await p.goto(`${BASE}?lang=en#/`); await p.waitForSelector('.bilhete');
  ok(/World 01/i.test(await p.locator('.oficina').textContent()), 'a versão em inglês não traduziu o mapa');
  await p.context().close();

  // quem terminou o curso antes das lições novas continua com certificado, mapa e carimbos; e a lição nova não tranca a seguinte
  const NOVAS = IDS.filter(id => DEF[id].nova);
  const antigo = comConcluidas(IDS.length); NOVAS.forEach(id => delete antigo.licoes[id]);
  ok(NOVAS.length === 2 && Object.keys(antigo.licoes).length === 60, `o certificado pede 60; sem as novas sobraram ${Object.keys(antigo.licoes).length}`);
  p = await novaPagina(antigo);
  await p.goto(`${BASE}?lang=pt#/certificado`); await p.locator('.certificado, .diploma-espera').first().waitFor({ state: 'attached', timeout: 15000 });
  ok(await p.locator('.certificado').count() > 0, 'quem já tinha as 60 perdeu o certificado');
  await p.goto(`${BASE}?lang=pt#/`); await p.waitForSelector('.marcos', { state: 'attached' });
  ok(await p.locator('.carimbo-mini').count() === 10, 'quem já tinha as 60 perdeu o "impresso" de algum mundo');
  for (const id of NOVAS) { await p.goto(`${BASE}?lang=pt#/licao/${id}`); await p.waitForTimeout(400); ok(await p.locator('.foco').count() === 1, `${id}: não abriu para quem já terminou`); }
  await p.context().close();
  const meio = comConcluidas(IDS.indexOf(NOVAS[0]));
  p = await novaPagina(meio);
  await p.goto(`${BASE}?lang=pt#/licao/${IDS[IDS.indexOf(NOVAS[0]) + 1]}`); await p.waitForTimeout(400);
  ok(await p.locator('.foco').count() === 1, 'a lição nova por fazer trancou a seguinte');
  await p.context().close();

  // clique duplo no botão de baixo anda um passo só: o segundo clique não vale para o botão que nasceu no lugar
  p = await novaPagina(comConcluidas(IDS.indexOf(NOVAS[1])));
  await p.goto(`${BASE}?lang=pt#/licao/${NOVAS[1]}`); await p.waitForSelector('.foco-btn'); await p.locator('.foco-btn').dblclick(); await p.waitForTimeout(150);
  ok(/Passo 2\//.test(await p.locator('.foco-cont').innerText()), 'o clique duplo pulou um passo');
  await p.context().close();

  // as peças montam a resposta certa: dentro de aspas entram sem espaço, e palavras vizinhas não grudam
  for (const [id, n, pecas, quer] of [['m01-1', 4, ['user'], '"role": "user"'], ['m06-6', 5, ['r["origem"] in texto', 'and', 'r["destino"] in texto'], 'r["origem"] in texto and r["destino"] in texto']]) {
    const c = comConcluidas(IDS.indexOf(id)); p = await novaPagina({ ...c, licoes: { ...c.licoes, [id]: { concluida: false, passo: n } } });
    await p.goto(`${BASE}?lang=pt#/licao/${id}`); await p.waitForSelector('.ed-area');
    for (const t of pecas) await p.locator('.peca').getByText(t, { exact: true }).first().click();
    ok((await p.locator('.ed-area').inputValue()).includes(quer), `${id}: as peças não montaram ${quer}`);
    await p.context().close();
  }

  // diagnóstico num navegador limpo: acertar tudo libera o mundo 01
  p = await novaPagina();
  await p.goto(`${BASE}?lang=pt#/diagnostico/02`); await p.waitForSelector('.foco-btn', { state: 'attached' });
  for (let g = 0; g < 12 && !(await p.locator('.fim-licao').count()); g++) {
    const ex = EX[await p.locator('.exercicio').getAttribute('data-ex')];
    if (ex.tipo === 'escolha') await p.locator('.opcao').nth(ex.opcoes.findIndex(o => o.ok)).click(); else await p.locator('.campo-num').fill(String(ex.valor).replace('.', ','));
    await p.locator('.foco-btn').click(); await p.waitForTimeout(60); await p.locator('.foco-btn').click(); await p.waitForTimeout(60);
  }
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem('meerkat-bot:v1')));
  ok(MUNDOS[0].licoes.every(id => st.licoes[id]?.concluida), 'o diagnóstico não liberou o Mundo 01');
}
ok(envios.length === 0, 'métricas foram enviadas em localhost');
ok(erros.length === 0, 'erros no console:\n    ' + [...new Set(erros)].join('\n    '));
await b.close();
console.log(`\n${oks} conferências ok, ${falhas} falharam`);
process.exit(falhas ? 1 : 0);
