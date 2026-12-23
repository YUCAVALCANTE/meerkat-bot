// Raccoon.ml: a prancha. Todo gráfico do jogo é uma folha de catálogo presa na parede do laboratório: eixos a nanquim,
// cada ponto é um alfinete de cabeça colorida, a reta é um barbante âmbar, a região de cada classe é papel vegetal.
// Camadas (as mesmas que o Python manda com plotar() e fronteira()):
//   { tipo: 'pontos', x: [], y: [], c?: [], tinta, nome }   { tipo: 'linha', x: [], y: [], tinta, nome }
//   { tipo: 'barras', x: [nomes], y: [], tinta, nome }      { tipo: 'regiao', caixa: [x0, x1, y0, y1], grade: [[classe]] }
//   { tipo: 'corte', x }  (linha vertical)                   { tipo: 'centros', x: [], y: [] }  (os centros do k-means)
// Toda prancha tem a tabela dos números logo abaixo, para quem não vê o desenho.
import { tx, L, getLang } from './i18n.js';
import { h, s, limpar } from './ui.js';
import { fmt } from './logica.js';

const W = 560, H = 400, M = { e: 58, d: 18, c: 20, b: 46 };
const TINTA = { indigo: 'var(--indigo)', ambar: 'var(--ambar)', kraft: 'var(--kraft)', tinta: 'var(--tinta)', cinza: 'var(--cinza)', vermelho: 'var(--carimbo)' };
const CLASSES = ['var(--indigo)', 'var(--ambar)', 'var(--carimbo)', 'var(--verde)', 'var(--kraft)', 'var(--cinza)'];
const n = v => typeof v === 'number' && Number.isFinite(v);
const f = (v, c) => fmt(v, c, getLang());
let serial = 0;

// Valores "redondos" para as marcas do eixo
function marcas(a, b, quantas = 5) {
  if (a === b) { a -= 1; b += 1; }
  const passo0 = (b - a) / quantas, mag = 10 ** Math.floor(Math.log10(passo0)), r = passo0 / mag;
  const passo = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * mag;
  const ms = [];
  for (let v = Math.ceil(a / passo) * passo; v <= b + passo * 1e-6; v += passo) ms.push(+v.toFixed(10));
  return { ms, casas: Math.max(0, -Math.floor(Math.log10(passo) + 1e-9)) };
}

export function pranchaDados(o = {}) {
  const id = `pr${++serial}`;
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'prancha-svg', role: 'img', 'aria-labelledby': `${id}-t` });
  const titulo = s('title', { id: `${id}-t` });
  const tabela = h('details', { class: 'prancha-numeros' }, h('summary', {}, L('Ver os números da prancha', 'See the numbers on the board')));
  const legenda = h('ul', { class: 'prancha-legenda', 'aria-hidden': 'true' });
  const el = h('figure', { class: `prancha ${o.classe || ''}` }, o.titulo ? h('figcaption', { class: 'prancha-tit' }, tx(o.titulo)) : null, svg, legenda, tabela);
  let camadas = [];

  function cores(cs) {
    const ordem = [...new Set(cs)].sort((a, b) => String(a).localeCompare(String(b), 'en', { numeric: true }));
    return Object.fromEntries(ordem.map((c, i) => [c, CLASSES[i % CLASSES.length]]));
  }
  function nomeClasse(c) { return o.classes?.[c] ? tx(o.classes[c]) : String(c); }

  function desenhar(novas = camadas, opts = {}) {
    camadas = novas || [];
    limpar(svg).append(titulo);
    const barras = camadas.find(c => c.tipo === 'barras');
    // extensão dos eixos
    let xs = [], ys = [];
    for (const c of camadas) {
      if (c.tipo === 'pontos' || c.tipo === 'linha' || c.tipo === 'centros') { xs.push(...c.x.filter(n)); ys.push(...c.y.filter(n)); }
      if (c.tipo === 'regiao') { xs.push(c.caixa[0], c.caixa[1]); ys.push(c.caixa[2], c.caixa[3]); }
      if (c.tipo === 'corte' && n(c.x)) xs.push(c.x);
      if (c.tipo === 'barras') ys.push(0, ...c.y.filter(n));
    }
    if (o.janela) { xs.push(o.janela[0], o.janela[1]); ys.push(o.janela[2], o.janela[3]); }
    const temDados = barras || xs.length;
    const [x0, x1] = xs.length ? [Math.min(...xs), Math.max(...xs)] : [0, 1];
    const [y0, y1] = ys.length ? [Math.min(...ys), Math.max(...ys)] : [0, 1];
    const fx = (x1 - x0) * .05 || 1, fy = (y1 - y0) * .07 || 1;
    const ex = o.janela ? [o.janela[0], o.janela[1]] : [x0 - fx, x1 + fx], ey = o.janela ? [o.janela[2], o.janela[3]] : [barras ? (y0 < 0 ? y0 - fy : 0) : y0 - fy, y1 + fy];
    const px = x => M.e + ((x - ex[0]) / (ex[1] - ex[0])) * (W - M.e - M.d);
    const py = y => H - M.b - ((y - ey[0]) / (ey[1] - ey[0])) * (H - M.c - M.b);

    // papel, grade a lápis e eixos a nanquim
    svg.append(s('rect', { class: 'pr-papel', x: 4, y: 4, width: W - 8, height: H - 8, rx: 3 }));
    const g = s('g', { class: 'pr-grade' });
    const mx = barras ? { ms: [] } : marcas(ex[0], ex[1]), my = o.semY ? { ms: [] } : marcas(ey[0], ey[1], 4);
    mx.ms.forEach(v => g.append(s('line', { x1: px(v), x2: px(v), y1: M.c, y2: H - M.b }), s('text', { class: 'pr-num', x: px(v), y: H - M.b + 17, 'text-anchor': 'middle' }, f(v, mx.casas))));
    my.ms.forEach(v => g.append(s('line', { x1: M.e, x2: W - M.d, y1: py(v), y2: py(v) }), s('text', { class: 'pr-num', x: M.e - 7, y: py(v) + 4, 'text-anchor': 'end' }, f(v, my.casas))));
    svg.append(g, s('path', { class: 'pr-eixo', d: `M${M.e} ${M.c - 6}V${H - M.b}H${W - M.d + 4}` }));
    if (o.eixos?.x) svg.append(s('text', { class: 'pr-rot', x: (M.e + W - M.d) / 2, y: H - 9, 'text-anchor': 'middle' }, tx(o.eixos.x)));
    if (o.eixos?.y) svg.append(s('text', { class: 'pr-rot', x: 15, y: (M.c + H - M.b) / 2, 'text-anchor': 'middle', transform: `rotate(-90 15 ${(M.c + H - M.b) / 2})` }, tx(o.eixos.y)));

    // a cor de cada classe vale para a prancha inteira (regiões e alfinetes combinam)
    const todas = camadas.flatMap(c => c.tipo === 'pontos' && c.c ? c.c : c.tipo === 'regiao' ? c.grade.flat() : []);
    const cor = cores(todas);
    let nPontos = 0;
    const leg = [];
    const camadaG = s('g', { class: opts.anima ? 'pr-camadas anima' : 'pr-camadas' });
    for (const c of camadas) {
      if (c.tipo === 'regiao') {
        const [a, b, cc, d] = c.caixa, lin = c.grade.length, col = c.grade[0]?.length || 1;
        const w = (px(b) - px(a)) / col, hh = (py(cc) - py(d)) / lin;
        const rg = s('g', { class: 'pr-regiao' });
        c.grade.forEach((linha, i) => linha.forEach((v, j) => rg.append(s('rect', { x: px(a) + j * w - .4, y: py(cc) - (i + 1) * hh - .4, width: w + .8, height: hh + .8, fill: cor[v] }))));
        camadaG.append(rg);
      } else if (c.tipo === 'linha') {
        const d = c.x.map((x, i) => (n(x) && n(c.y[i]) ? `${i ? 'L' : 'M'}${px(x).toFixed(1)} ${py(c.y[i]).toFixed(1)}` : '')).join('');
        camadaG.append(s('path', { class: 'pr-linha', d, stroke: TINTA[c.tinta] || TINTA.ambar }));
        if (c.nome) leg.push([c.nome, TINTA[c.tinta] || TINTA.ambar, 'linha']);
      } else if (c.tipo === 'barras') {
        const k = c.x.length, larg = (W - M.e - M.d) / k;
        c.x.forEach((nome, i) => {
          const x = M.e + i * larg + larg * .18, y1 = py(c.y[i] || 0), y0 = py(0), y = Math.min(y0, y1);
          camadaG.append(s('rect', { class: 'pr-barra', x, y, width: larg * .64, height: Math.abs(y0 - y1), fill: TINTA[c.tinta] || TINTA.indigo }),
            s('text', { class: 'pr-num', x: x + larg * .32, y: H - M.b + 17, 'text-anchor': 'middle' }, String(nome).slice(0, 12)));
        });
        if (c.nome) leg.push([c.nome, TINTA[c.tinta] || TINTA.indigo, 'barra']);
      } else if (c.tipo === 'corte') {
        camadaG.append(s('line', { class: 'pr-corte', x1: px(c.x), x2: px(c.x), y1: M.c - 4, y2: H - M.b }));
      } else if (c.tipo === 'pontos' || c.tipo === 'centros') {
        const pg = s('g', { class: c.tipo === 'centros' ? 'pr-centros' : 'pr-pontos' });
        c.x.forEach((x, i) => {
          const y = c.y[i];
          if (!n(x) || !n(y)) return;
          const fill = c.c ? cor[c.c[i]] : TINTA[c.tinta] || TINTA.indigo;
          const X = px(x), Y = py(y);
          if (c.tipo === 'centros') pg.append(s('path', { class: 'pr-centro', d: `M${X - 9} ${Y - 9}L${X + 9} ${Y + 9}M${X + 9} ${Y - 9}L${X - 9} ${Y + 9}`, stroke: CLASSES[i % CLASSES.length] }));
          else {
            const vazio = c.vazio?.[i];
            pg.append(s('g', { class: `pr-alfinete${vazio ? ' vazio' : ''}`, style: `--i:${nPontos++ % 40}` }, s('ellipse', { class: 'pr-sombra', cx: X + 2.2, cy: Y + 2.6, rx: 4.6, ry: 3.4 }),
              s('circle', { cx: X, cy: Y, r: 4.8, fill: vazio ? 'var(--papel)' : fill, stroke: fill }), s('circle', { class: 'pr-brilho', cx: X - 1.5, cy: Y - 1.6, r: 1.3 })));
          }
        });
        camadaG.append(pg);
        if (c.c) [...new Set(c.c)].forEach(v => { if (!leg.some(l => l[0] === nomeClasse(v))) leg.push([nomeClasse(v), cor[v], 'ponto']); });
        else if (c.nome) leg.push([c.nome, TINTA[c.tinta] || TINTA.indigo, 'ponto']);
      }
    }
    svg.append(camadaG);
    if (!temDados) svg.append(s('text', { class: 'pr-vazio', x: W / 2, y: H / 2, 'text-anchor': 'middle' }, L('Prancha vazia: o desenho aparece quando o código usar plotar(...)', 'Empty board: the drawing appears when the code uses plot(...)')));
    limpar(legenda).append(leg.map(([nome, c, tipo]) => h('li', { class: `leg-${tipo}`, style: `--c:${c}` }, nome)));
    if (o.vazio && camadas.some(c => c.tipo === 'pontos' && c.vazio?.some(Boolean))) legenda.append(h('li', { class: 'leg-vazio' }, tx(o.vazio)));
    titulo.textContent = resumo();
    tabelaNumeros();
  }

  function resumo() {
    const partes = camadas.filter(c => c.tipo !== 'corte').map(c => c.tipo === 'pontos' ? L(`${c.x.length} pontos${c.nome ? ` (${c.nome})` : ''}`, `${c.x.length} points${c.nome ? ` (${c.nome})` : ''}`)
      : c.tipo === 'linha' ? L(`uma linha${c.nome ? ` (${c.nome})` : ''}`, `a line${c.nome ? ` (${c.nome})` : ''}`) : c.tipo === 'barras' ? L(`${c.x.length} barras`, `${c.x.length} bars`)
        : c.tipo === 'regiao' ? L('regiões coloridas de cada classe', 'coloured regions for each class') : L(`${c.x.length} centros`, `${c.x.length} centres`));
    return `${L('Prancha', 'Board')}${o.eixos ? `: ${tx(o.eixos.x)} × ${tx(o.eixos.y)}` : ''}. ${partes.join('; ') || L('vazia', 'empty')}.`;
  }

  function tabelaNumeros() {
    const lin = [];
    camadas.forEach(c => {
      if (c.tipo === 'regiao' || c.tipo === 'corte') return;
      c.x.slice(0, 60).forEach((x, i) => lin.push([c.nome || (c.tipo === 'centros' ? L('centro', 'centre') : ''), typeof x === 'number' ? f(x, 2) : x, n(c.y[i]) ? f(c.y[i], 2) : '', c.c ? nomeClasse(c.c[i]) : '']));
    });
    tabela.querySelector('.tab-rolagem')?.remove();
    if (!lin.length) return;
    const cols = [L('camada', 'layer'), o.eixos?.x ? tx(o.eixos.x) : 'x', o.eixos?.y ? tx(o.eixos.y) : 'y', L('classe', 'class')];
    tabela.append(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Números da prancha', 'Board numbers') },
      h('table', { class: 'tab-dados tab-mini' }, h('thead', {}, h('tr', {}, cols.map(c => h('th', { scope: 'col' }, c)))), h('tbody', {}, lin.map(l => h('tr', {}, l.map(v => h('td', {}, v))))))));
  }

  desenhar(o.camadas || []);
  return { el, desenhar, svg };
}
