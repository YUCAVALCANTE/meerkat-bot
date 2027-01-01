// Meerkat.bot: as bancadas de mapa. Dois mapas diferentes com o mesmo desenho de pontos e setas:
// - o mapa de quem liga com quem (GraphRAG, mundo 06) organiza o conhecimento: ligar() monta, andar() percorre;
// - o mapa das etapas (graph engineering, mundo 08) organiza o trabalho: etapas() monta, defeitos() revisa, percurso() roda e retoma.
// O desenho é só para os olhos (aria-hidden): tudo o que ele mostra também está escrito nos controles ou na lista ao lado.
import { tx, L } from './i18n.js';
import { h, s, limpar, rico, icone, anunciar } from './ui.js';
import { som } from './audio.js';
import { areaRet, aviso, conferirBtn, chaves, espera } from './bancadas.js';
import { defeitoDoMapa } from './logica.js';

const LARG = 400, NW = 172, NH = 64, ESTICA = 1.18; // as alturas do conteúdo são esticadas para a letra grande caber entre as caixas
let serie = 0;
const TIPOS = {
  modelo: ['modelo', 'model'], codigo: ['código', 'code'], pessoa: ['pessoa', 'person'], fim: ['', ''],
  empresa: ['empresa', 'company'], obra: ['obra', 'works'], lugar: ['lugar', 'place'], gente: ['pessoa', 'person'],
};
const nomeTipo = k => L(...TIPOS[k]);
// Quebra o nome em até duas linhas que cabem na caixa
function linhasDe(txt) {
  if (txt.length <= 15) return [txt];
  const ws = txt.split(' '); let melhor = [txt];
  for (let i = 1; i < ws.length; i++) { const d = [ws.slice(0, i).join(' '), ws.slice(i).join(' ')]; if (melhor.length === 1 || Math.max(...d.map(x => x.length)) < Math.max(...melhor.map(x => x.length))) melhor = d; }
  return melhor;
}
const alturaDe = n => n.tipo === 'fim' ? 44 : linhasDe(tx(n.texto)).length > 1 ? 84 : NH;
const larguraDe = n => n.tipo === 'fim' ? 84 : NW;
const dentroDe = (n, x, y, folga = 6) => Math.abs(x - n.x) < larguraDe(n) / 2 + folga && Math.abs(y - n.y) < alturaDe(n) / 2 + folga;

// O caminho de uma seta: reto para baixo quando nada atrapalha; por fora, pela beirada, quando volta ou pula etapas
function rota(a, b, nos, usadas) {
  const ha = alturaDe(a) / 2, hb = alturaDe(b) / 2, outros = nos.filter(n => n !== a && n !== b);
  if (Math.abs(a.y - b.y) < 20) { const d = Math.sign(b.x - a.x), x1 = a.x + d * larguraDe(a) / 2, x2 = b.x - d * (larguraDe(b) / 2 + 7); return { d: `M${x1} ${a.y} L${x2} ${b.y}`, lx: (x1 + x2) / 2, ly: a.y - 10, anc: 'middle', rumo: [d, 0], fim: [x2, b.y] }; }
  if (b.y > a.y) {
    const y1 = a.y + ha, y2 = b.y - hb - 7, m = (y1 + y2) / 2, livre = [...Array(9)].every((_, i) => {
      const t = (i + 1) / 10, u = 1 - t, x = (u ** 3 + 3 * u * u * t) * a.x + (3 * u * t * t + t ** 3) * b.x, y = u ** 3 * y1 + 3 * u * u * t * m + 3 * u * t * t * m + t ** 3 * y2;
      return !outros.some(n => dentroDe(n, x, y));
    });
    if (livre) return { d: `M${a.x} ${y1} C${a.x} ${m} ${b.x} ${m} ${b.x} ${y2}`, lx: a.x === b.x ? a.x + (a.x > 250 ? -9 : 9) : b.x > a.x ? Math.max((a.x + b.x) / 2 + 9, a.x + larguraDe(a) / 2 + 10) : Math.min((a.x + b.x) / 2 - 9, a.x - larguraDe(a) / 2 - 6), ly: a.x === b.x ? m + 5 : m - 7, // na seta inclinada, o rótulo fica do lado de fora da curva
       anc: a.x === b.x ? (a.x > 250 ? 'end' : 'start') : b.x > a.x ? 'start' : 'end', torta: a.x !== b.x, rumo: [0, 1], fim: [b.x, y2] };
  }
  // pela beirada: o lado com menos caixas no caminho
  const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y), lado = [-1, 1].map(d => {
    const vizinhas = usadas.filter(u => u.d === d && u.y0 < y1 && y0 < u.y1).length; // setas que já passam por esta beirada, na mesma altura
    const x = (d < 0 ? Math.min(a.x - larguraDe(a) / 2, b.x - larguraDe(b) / 2) : Math.max(a.x + larguraDe(a) / 2, b.x + larguraDe(b) / 2)) + d * (22 + 15 * vizinhas);
    const ys = [...Array(13)].map((_, i) => a.y + (b.y - a.y) * i / 12), bate = outros.filter(n => ys.some(y => dentroDe(n, x, y))).length;
    return { d, x: Math.max(8, Math.min(LARG - 8, x)), peso: bate * 10 + vizinhas * 3 + (d > 0 ? (b.y < a.y ? .5 : 0) : (b.y < a.y ? 0 : .5)) };
  }).sort((p, q) => p.peso - q.peso)[0];
  usadas.push({ d: lado.d, y0, y1 });
  const { d, x } = lado, x1 = a.x + d * larguraDe(a) / 2, x2 = b.x + d * (larguraDe(b) / 2 + 7), v = Math.sign(b.y - a.y), ya = a.y + v * 8, yb = b.y - v * 8;
  return { d: `M${x1} ${ya} H${x - d * 6} Q${x} ${ya} ${x} ${ya + v * 6} V${yb - v * 6} Q${x} ${yb} ${x - d * 6} ${yb} H${x2 + d * 6}`, ...(x < 40 || x > LARG - 40 ? { lx: x - d * 9, ly: yb - 9, anc: d < 0 ? 'start' : 'end' } : { lx: x + d * 5, ly: (ya + yb) / 2 + 5, anc: d < 0 ? 'end' : 'start' }), // sem espaço do lado de fora, o rótulo vai para cima da chegada
    rumo: [-d, 0], fim: [x2, yb] };
}

// Desenha o mapa. setas: [{ de, para, rot, ficha }]. Devolve { el, pintar(setas), acender(ids), marcar(caminho, classe) }.
function desenho(crus, { altura, classe = '', janela = false } = {}) {
  const nos = crus.map(n => ({ ...n, y: n.y * ESTICA })), id = `mp${++serie}`;
  const alt = altura || Math.max(...nos.map(n => n.y + alturaDe(n) / 2)) + 14;
  const gs = s('g'), gr = s('g'), gn = s('g'), por = Object.fromEntries(nos.map(n => [n.id, n])), els = {};
  for (const n of nos) {
    const w = larguraDe(n), a = alturaDe(n), ls = linhasDe(tx(n.texto)), r = n.tipo === 'pessoa' || n.tipo === 'gente' || n.tipo === 'fim' ? a / 2 : n.tipo === 'modelo' || n.tipo === 'obra' ? 14 : 4;
    const tem = n.tipo !== 'fim', y0 = n.y + (tem ? 16 : 6) - (ls.length - 1) * 8;
    els[n.id] = s('g', { class: `mp-no mp-${n.tipo}${n.sensivel ? ' mp-sensivel' : ''}` },
      s('rect', { class: 'mp-tinta', x: n.x - w / 2 + 5, y: n.y - a / 2 + 6, width: w, height: a, rx: r }), tem ? [s('clipPath', { id: `${id}-${n.id}` }, s('rect', { x: n.x - w / 2 + 5, y: n.y - a / 2 + 6, width: w, height: a, rx: r })), s('path', { class: 'mp-ret', fill: `url(#${id}-ret)`, 'clip-path': `url(#${id}-${n.id})`, d: `M${n.x + w / 2 + 6} ${n.y - a * .1} V${n.y + a / 2 + 7} H${n.x + w / 2 - 74} Q${n.x + w / 2 - 20} ${n.y + a * .42} ${n.x + w / 2 + 6} ${n.y - a * .1}Z` })] : null,
      s('rect', { class: 'mp-chapa', x: n.x - w / 2, y: n.y - a / 2, width: w, height: a, rx: r }),
      tem ? s('text', { class: 'mp-tipo', x: n.x, y: n.y - a / 2 + 21, 'text-anchor': 'middle' }, nomeTipo(n.tipo)) : null,
      ls.map((l, i) => s('text', { class: 'mp-nome', x: n.x, y: y0 + i * 20, 'text-anchor': 'middle' }, l)), n.sensivel ? cadeado(n.x + w / 2 - 6, n.y - a / 2 + 4) : null);
    gn.append(els[n.id]);
  }
  const svg = s('svg', { viewBox: `0 0 ${LARG} ${alt}`, class: `mapa-svg ${classe}`, style: `--alt:${Math.round(alt * .78)}px`, 'aria-hidden': 'true' }, s('defs', {}, s('pattern', { id: `${id}-ret`, width: 6, height: 6, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(30)' }, s('circle', { cx: 3, cy: 3, r: 1.35, class: 'mp-ponto' }))), gs, gn, gr);
  // com texto maior no celular, o mapa fica mais largo que a folha e rola para o lado
  // janela: no celular, o mapa das etapas fica preso no alto, numa janela que acompanha a seta que está sendo escolhida
  const rola = document.documentElement.classList.contains('texto-maior') || (janela && preso()) ? { tabindex: '0', role: 'group', 'aria-label': L('Desenho do mapa', 'Map drawing') } : {};
  const legenda = nos.some(n => n.sensivel) ? h('p', { class: 'mapa-legenda' }, s('svg', { viewBox: '-15 -15 30 30', class: 'mapa-cadeado', 'aria-hidden': 'true' }, cadeado(0, 0)), L('Cadeado: gasta ou publica, então pede um sim antes.', 'Padlock: it spends or publishes, so it needs a yes first.')) : null;
  const el = h('div', { class: 'mapa-desenho' }, h('div', { class: 'mapa-rolo', ...rola }, svg), janela ? null : legenda);
  // quando o mapa rola para o lado, o ponto em que a pessoa está fica no meio
  const centra = (...is) => { const r = svg.parentNode, ps = is.map(i => por[i]).filter(Boolean); if (!rola.tabindex || !ps.length) return; const meio = k => ps.reduce((t, n) => t + n[k], 0) / ps.length; r.scrollTo({ left: meio('x') / LARG * r.scrollWidth - r.clientWidth / 2, top: meio('y') / alt * r.scrollHeight - r.clientHeight / 2, behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' }); };
  requestAnimationFrame(() => centra(nos[0].id));
  let setasEl = [];
  function pintar(setas) {
    const usadas = []; limpar(gr);
    setasEl = setas.map(a => {
      const de = por[a.de], semFim = !a.para, r = semFim ? null : rota(de, por[a.para], nos, usadas);
      if (r && por[a.para].x === de.x && a.rot && setas.some(x => x.de === a.de && x.para && por[x.para].x !== de.x && por[x.para].y > de.y)) r.ly += 11; // divide a saída com uma seta inclinada: o rótulo desce para não encostar nela
      const rot = [a.rot ? tx(a.rot) : null, a.ficha].filter(Boolean), junto = r?.torta && rot.length > 1; // na seta inclinada, o rótulo vai em uma linha só, acima dela
      const g = s('g', { class: `mp-seta${a.nova ? ' mp-nova' : ''}` }, semFim ? [s('path', { class: 'mp-linha', d: `M${de.x} ${de.y + alturaDe(de) / 2} v26` }), s('text', { class: 'mp-nome', x: de.x, y: de.y + alturaDe(de) / 2 + 46, 'text-anchor': 'middle' }, '?')]
        : [s('path', { class: 'mp-linha', d: r.d }), s('path', { class: 'mp-ponta', d: ponta(r) })]);
      if (!semFim && rot.length) gr.append(s('text', { class: 'mp-rot', ...aperta(rot, r), x: r.lx, y: junto ? r.ly : r.ly - (rot.length - 1) * 10, 'text-anchor': r.anc }, rot.map((t, i) => s('tspan', { x: junto && i ? null : r.lx, dx: junto && i ? 7 : null, dy: i && !junto ? 21 : 0, class: i ? 'mp-ficha' : null }, t)))); // os rótulos ficam por cima de todas as linhas
      return { a, g };
    });
    limpar(gs).append(setasEl.map(x => x.g));
  }
  const limparMarcas = c => { Object.values(els).forEach(e => e.classList.remove(c)); setasEl.forEach(x => x.g.classList.remove(c)); };
  const acender = ids => { limparMarcas('aceso'); ids.forEach(i => els[i]?.classList.add('aceso')); centra(ids[0]); };
  const marcar = (caminho, c) => { limparMarcas(c); caminho.forEach((id, i) => { els[id]?.classList.add(c); setasEl.filter(x => x.a.de === id && x.a.para === caminho[i + 1]).forEach(x => { x.g.classList.add(c); gs.append(x.g); }); }); }; // a seta marcada sai por cima das outras
  return { el, legenda, centra, pintar, acender, marcar, feitos: ids => ids.forEach(i => els[i]?.classList.add('passou')) };
}
const cadeado = (x, y) => s('g', { class: 'mp-cadeado', transform: `translate(${x} ${y})` }, s('circle', { r: 13 }), s('path', { d: 'M-4 -1 V-4 a4 4 0 0 1 8 0 V-1', class: 'mp-alca' }), s('rect', { x: -6.5, y: -1.5, width: 13, height: 9, rx: 1.5 }));
function ponta({ rumo: [dx, dy], fim: [x, y] }) { const t = 9, x0 = x + dx * 7, y0 = y + dy * 7; return `M${x0} ${y0} L${x0 - dx * t * 1.5 - dy * t * .8} ${y0 - dy * t * 1.5 - dx * t * .8} L${x0 - dx * t * 1.5 + dy * t * .8} ${y0 - dy * t * 1.5 + dx * t * .8} Z`; }

// rótulo comprido na segunda raia da beirada: as letras se juntam um pouco para caber na folha
const aperta = (rot, r) => { const sobra = r.anc === 'start' ? LARG - 3 - r.lx : r.anc === 'end' ? r.lx - 3 : LARG; return rot.length === 1 && rot[0].length * 9.9 > sobra ? { textLength: sobra, lengthAdjust: 'spacingAndGlyphs' } : {}; };
const lista = xs => xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} ${L('e', 'and')} ${xs.at(-1)}`;
const nomeDe = (nos, id) => tx(nos.find(n => n.id === id).texto);
const trilhaTxt = (nos, ids) => ids.map(i => nomeDe(nos, i)).join(' → ');
// O mapa em palavras, para quem não vê o desenho ou prefere ler
const emTexto = (nos, setas, nota) => h('details', { class: 'mapa-texto' }, h('summary', {}, L('Ler o mapa em texto', 'Read the map as text')),
  h('ul', {}, setas.map(a => h('li', {}, nomeDe(nos, a.de), a.rot ? ` (${tx(a.rot)})` : '', ' → ', a.para ? nomeDe(nos, a.para) : '?', a.ficha ? ` [${a.ficha}]` : '')), nota ? h('li', {}, nota) : null));
const noCelular = () => matchMedia('(max-width: 1100px)').matches;
const preso = () => matchMedia('(max-width: 1100px) and (min-height: 600px)').matches; // igual ao css: só prende o mapa no alto quando sobra tela para as escolhas
// rola até a linha ou caixa que acabou de aparecer, logo abaixo do que estiver preso no alto
const sob = (el, caixa, block = 'nearest') => { if (!noCelular()) { if (block === 'start') el.scrollIntoView({ block: 'nearest' }); return; } el.style.scrollMarginTop = preso() ? `${caixa.offsetHeight + parseFloat(getComputedStyle(caixa).top) - parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + 12}px` : ''; el.scrollIntoView({ block }); };
const mostrarMapa = el => { if (noCelular()) el.scrollIntoView({ behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth', block: 'center' }); };

// ---------- Ligar: tirar de cada ficha quem liga com quem ----------
export function ligar(def, ctx) {
  let k = 0, feita = false;
  const ret = areaRet(), setas = def.prontas.map(a => ({ ...a })), mapa = desenho(def.nos, { janela: true }), mesa = h('div', { class: 'ligar-mesa' }), cont = h('p', { class: 'cancela-cont', role: 'status' }), lista = h('ul', { class: 'ligar-lista' });
  const frase = a => `${nomeDe(def.nos, a.de)} · ${tx(a.rot)} · ${nomeDe(def.nos, a.para)} [${a.ficha}]`;
  const conta = () => limpar(lista).append(setas.map(a => h('li', {}, frase(a))));
  const sel = (rotulo, ops) => { const id = `lg${rotulo.length}${k}${Math.random().toString(36).slice(2, 6)}`; const e = h('select', { id, onchange: () => som('mover') }, h('option', { value: '' }, L('escolha…', 'choose…')), ops.map(([v, x]) => h('option', { value: v }, x))); return { e, el: h('p', { class: 'ligar-campo' }, h('label', { for: id }, rotulo), e) }; };
  let campos;
  function mostrar(foco) {
    const f = def.fichas[k];
    cont.textContent = L(`Ficha ${k + 1} de ${def.fichas.length}`, `Card ${k + 1} of ${def.fichas.length}`);
    const nos = def.nos.map(n => [n.id, tx(n.texto)]);
    campos = [sel(L('De', 'From'), nos), sel(L('Ligação', 'Link'), def.relacoes.map(r => [r.id, tx(r.texto)])), sel(L('Para', 'To'), nos)];
    const nenhum = h('button', { class: 'btn alt mini', type: 'button', onclick: () => decidir(null) }, L('Esta ficha não liga ninguém', 'This card links nobody'));
    limpar(mesa).append(h('div', { class: 'pedido ficha-mapa' }, h('p', { class: 'pedido-rot' }, L('Ficha', 'Card'), ` ${f.id}`), rico(f.texto, 'p', { class: 'ficha-txt', tabindex: '-1' })), h('div', { class: 'ligar-campos' }, campos.map(c => c.el)), nenhum);
    if (foco) { mesa.querySelector('.ficha-txt').focus({ preventScroll: true }); if (noCelular()) (innerWidth <= 360 ? mesa : cont).scrollIntoView({ block: 'start' }); } // a ficha nova sempre à vista
  }
  function decidir(r) {
    if (feita) return;
    const f = def.fichas[k], c = f.certa;
    if (r && r.some(v => !v)) { aviso(ret, false, L('Escolha as três partes: de onde sai, qual é a ligação e aonde chega.', 'Choose all three parts: where it starts, what the link is and where it ends.')); return; }
    const ok = c ? r && r[0] === c[0] && r[1] === c[1] && r[2] === c[2] : !r;
    if (!ok) {
      som('erro');
      const trocada = c && r && r[0] === c[2] && r[2] === c[0];
      aviso(ret, false, trocada ? L('As pontas estão trocadas. Leia a ligação em voz alta: “de” tem de ser quem a frase diz primeiro nela.', 'The ends are swapped. Read the link aloud: “from” must be the one the link starts with.') : !r ? L('Esta ficha liga duas coisas do mapa, sim. Procure dois nomes na mesma frase.', 'This card does link two things on the map. Look for two names in the same sentence.') : f.fb);
      ctx.aoErro?.(`ligar:${f.id}`); return;
    }
    if (c) { setas.forEach(a => { a.nova = false; }); setas.push({ de: c[0], para: c[2], rot: def.relacoes.find(x => x.id === c[1]).texto, ficha: f.id, nova: true }); mapa.pintar(setas); mapa.centra(c[0], c[2]); som('prensa'); } else som('passo');
    conta(); k++;
    if (k >= def.fichas.length) { feita = true; limpar(mesa); cont.textContent = L('Todas as fichas lidas', 'All cards read'); aviso(ret, true, L('Mapa pronto: cada seta sabe de que ficha saiu.', 'Map ready: every arrow knows which card it came from.')); ctx.aoMeta(); return; }
    mostrar(true);
    aviso(ret, true, c ? L(`Ligou, com a ficha ${f.id} como prova. Próxima.`, `Linked, with card ${f.id} as proof. Next one.`) : L(`Isso: a ficha ${f.id} tem um fato, mas não liga dois pontos. Próxima.`, `Right: card ${f.id} has a fact, but it does not link two points. Next one.`));
  }
  const conf = conferirBtn(L('Pôr no mapa', 'Put on the map'), () => decidir(campos.map(c => c.e.value)));
  mapa.pintar(setas); conta(); mostrar();
  return { el: h('div', { class: 'bancada-mapa banc-duas com-janela' }, h('div', { class: 'mapa-controles' }, cont, mesa, h('p', { class: 'medidor-rot' }, L('Ligações no mapa', 'Links on the map')), lista), h('div', { class: 'mapa-folha' }, mapa.el)), conf, ret, pronta: () => feita };
}

// ---------- Andar: seguir as ligações até a resposta, com limite de saltos ----------
export function andar(def, ctx) {
  let k = 0, trilha = [], feita = false;
  const ret = areaRet(), mapa = desenho(def.nos), mesa = h('div', { class: 'andar-mesa' });
  const onde = () => trilha.length ? trilha[trilha.length - 1].para : def.perguntas[k].inicio;
  const caminho = () => [def.perguntas[k].inicio, ...trilha.map(a => a.para)];
  function mostrar(foco) {
    const q = def.perguntas[k], aqui = onde(), saidas = def.setas.filter(a => a.de === aqui), cheio = trilha.length >= def.saltos;
    mapa.acender([aqui]); mapa.marcar(caminho(), 'andado');
    limpar(mesa).append(h('p', { class: 'cancela-cont' }, L(`Pergunta ${k + 1} de ${def.perguntas.length}`, `Question ${k + 1} of ${def.perguntas.length}`)), rico(q.texto, 'p', { class: 'andar-pergunta' }),
      h('p', { class: 'andar-onde', tabindex: '-1', role: 'status' }, L('Você está em ', 'You are at '), h('b', {}, nomeDe(def.nos, aqui)), L(`. Saltos: ${trilha.length} de ${def.saltos}.`, `. Hops: ${trilha.length} of ${def.saltos}.`)),
      h('p', { class: 'andar-trilha' }, caminho().map((id, i) => [i ? h('span', { class: 'andar-ficha' }, ` → [${trilha[i - 1].ficha}] `) : null, nomeDe(def.nos, id)])),
      h('div', { class: 'andar-saidas', role: 'group', 'aria-label': L('Para onde ir', 'Where to go') }, cheio ? h('p', { class: 'small' }, L('Acabaram os saltos.', 'No hops left.')) : saidas.length ? saidas.map(a => h('button', { class: 'btn alt mini', type: 'button', onclick: () => { trilha.push(a); som('passo'); limpar(ret); mostrar(true); } }, `${tx(a.rot)} → ${nomeDe(def.nos, a.para)}`)) : h('p', { class: 'small' }, L('Nenhuma seta sai daqui.', 'No arrow leaves from here.'))),
      h('div', { class: 'acoes esq' }, trilha.length ? h('button', { class: 'btn alt mini', type: 'button', onclick: () => { trilha.pop(); som('virar'); limpar(ret); mostrar(true); } }, icone('volta'), L('Voltar um salto', 'Go back one hop')) : null,
        h('button', { class: 'btn alt mini', type: 'button', onclick: () => responder(true) }, L('Responder “não sei”', 'Answer “I don\'t know”'))));
    if (foco) mesa.querySelector('.andar-onde').focus({ preventScroll: true });
  }
  function responder(naoSei) {
    if (feita) return;
    const q = def.perguntas[k], aqui = onde(), certo = naoSei ? q.resposta == null && aqui === q.para : aqui === q.resposta;
    if (!certo) {
      som('erro'); ctx.aoErro?.(`andar:${k}:${naoSei ? 'naosei' : aqui}`);
      aviso(ret, false, naoSei ? q.resposta != null ? aqui === q.resposta ? L('Você parou num ponto que responde. Releia a pergunta e olhe onde está.', 'You stopped at a point that answers it. Read the question again and look where you are.') : trilha.length >= def.saltos || !def.setas.some(a => a.de === aqui) ? L('Este caminho não leva à resposta, mas outro leva. Volte um salto e escolha outra seta.', 'This path does not lead to the answer, but another one does. Go back one hop and pick another arrow.') : L('Ainda há seta para seguir. “Não sei” só vale depois de andar até onde o mapa deixa.', 'There are still arrows to follow. “I don\'t know” only counts after walking as far as the map allows.') : L('É “não sei”, mas diga de onde: ande até o ponto em que o mapa acaba, para apontar a ligação que falta.', 'It is “I don\'t know”, but say from where: walk to the point where the map ends, so you can name the missing link.')
        : q.fbs?.[aqui] || L('Este ponto não responde à pergunta. Siga as setas a partir dele, ou volte um salto.', 'This point does not answer the question. Follow the arrows from it, or go back one hop.')); return;
    }
    som('prensa');
    if (k + 1 >= def.perguntas.length) { feita = true; limpar(mesa).append(rico(q.fb, 'p', { class: 'andar-resposta', role: 'status' })); aviso(ret, true, L('As duas respostas saíram do mapa, cada passo com a sua ficha.', 'Both answers came from the map, each step with its card.')); ctx.aoMeta(); return; }
    const dita = q.fb; k++; trilha = []; mostrar(true); mesa.prepend(rico(dita, 'p', { class: 'andar-resposta', role: 'status' })); limpar(ret);
  }
  const conf = conferirBtn(L('Responder com este ponto', 'Answer with this point'), () => responder(false));
  mapa.pintar(def.setas); mostrar();
  return { el: h('div', { class: 'bancada-mapa banc-duas' }, h('div', { class: 'mapa-controles' }, mesa), h('div', { class: 'mapa-folha' }, mapa.el, emTexto(def.nos, def.setas))), conf, ret, pronta: () => feita };
}

// ---------- Etapas: escolher para onde vai cada seta e rodar o mapa ----------
const oQueFalta = (def, d) => {
  const n = id => nomeDe(def.nos, id), cam = trilhaTxt(def.nos, d.caminho);
  const comNao = d.tipo === 'semsim' && d.caminho.some(id => def.nos.find(x => x.id === id).tipo === 'pessoa');
  return { semsim: () => comNao ? L(`Mesmo com um “não”, o trabalho chega a “${n(d.no)}”: ${cam}.`, `Even with a “no”, work reaches “${n(d.no)}”: ${cam}.`) : L(`Dá para chegar a “${n(d.no)}” sem nenhum sim: ${cam}.`, `“${n(d.no)}” can be reached with no yes at all: ${cam}.`),
    beco: () => L(`O trabalho entra em “${n(d.no)}” e não consegue chegar ao fim.`, `Work enters “${n(d.no)}” and cannot reach the end.`),
    solto: () => L(`Nenhuma seta chega em “${n(d.no)}”. Essa etapa nunca roda.`, `No arrow reaches “${n(d.no)}”. That step never runs.`),
    semdado: () => L(`“${n(d.no)}” lê “${tx(def.dados?.[d.falta]) || d.falta}”, e nenhuma etapa antes dela escreveu isso.`, `“${n(d.no)}” reads “${tx(def.dados?.[d.falta]) || d.falta}”, and no earlier step wrote it.`),
    fila: () => L(`Funciona, mas “${n(d.no)}” espera “${n(d.outro)}” sem precisar. Uma não lê nada da outra: podem sair juntas.`, `It works, but “${n(d.no)}” waits for “${n(d.outro)}” for no reason. Neither reads anything from the other: they can start together.`),
    gira: () => L(`O mapa pode girar para sempre: ${cam}. Falta um limite de voltas.`, `The map can go round forever: ${cam}. It needs a limit on rounds.`) }[d.tipo]();
};
export function etapas(def, ctx) {
  const esc = def.decisoes.map(() => -1); let feita = false;
  const ret = areaRet(), mapa = desenho(def.nos, { janela: true }), seq = h('ol', { class: 'seq-texto' }), caixaSeq = h('div', { class: 'seq', hidden: true }, h('p', { class: 'medidor-rot' }, L('O mapa rodando', 'The map running')), seq);
  const montado = () => ({ ...def, setas: [...def.fixas, ...esc.flatMap((i, k) => i < 0 ? [] : def.decisoes[k].opcoes[i].setas || [])], limite: esc.some((i, k) => i >= 0 && def.decisoes[k].opcoes[i].limite) });
  const escrito = h('div', {}); // as setas em palavras, refeitas a cada escolha
  const pintar = () => { const aberto = escrito.querySelector('details')?.open, m = montado(); mapa.pintar(m.setas); mapa.marcar([], 'ruim'); limpar(escrito).append(emTexto(def.nos, m.setas)); escrito.firstChild.open = !!aberto; };
  const cs = def.decisoes.map((d, k) => chaves(tx(d.rotulo), d.opcoes.map(o => tx(o.texto)), -1, i => { esc[k] = i; pintar(); const a = d.opcoes[i].setas || []; mapa.centra(...a.flatMap(x => [x.de, x.para])); }));
  const conf = conferirBtn(L('Rodar o mapa', 'Run the map'), () => {
    if (feita) return;
    const faltam = esc.filter(i => i < 0).length;
    if (faltam) { aviso(ret, false, faltam === 1 ? L('Falta decidir uma seta.', 'One arrow is still undecided.') : L(`Faltam ${faltam} setas por decidir.`, `${faltam} arrows are still undecided.`)); return; }
    const d = defeitoDoMapa(montado());
    if (d) { som('erro'); mapa.marcar(d.caminho, 'ruim'); if (preso()) mapa.centra(...d.caminho.slice(-2)); else mostrarMapa(mapa.el); aviso(ret, false, oQueFalta(def, d)); ctx.aoErro?.(`etapas:${d.tipo}`); return; }
    feita = true; cs.forEach(x => { x.disabled = true; }); rodar();
  });
  async function rodar() {
    conf.disabled = true; caixaSeq.hidden = false; if (!noCelular()) mostrarMapa(mapa.el); limpar(ret);
    for (const p of def.execucao) {
      if (!mapa.el.isConnected) return;
      mapa.acender(p.nos); mapa.feitos(p.nos); seq.append(h('li', {}, h('b', {}, p.nos.map(i => nomeDe(def.nos, i)).join(' + ')), ': ', rico(p.texto, 'span'))); som('passo'); if (noCelular()) seq.lastChild.scrollIntoView({ block: 'nearest' }); await espera(620);
    }
    aviso(ret, true, tx(def.pronto)); ctx.aoMeta();
    // a faixa do acerto cresce: as últimas linhas sobem junto
    if (noCelular()) requestAnimationFrame(() => { const faixa = document.querySelector('.foco-rodape'), falta = seq.getBoundingClientRect().bottom - faixa.getBoundingClientRect().top + 12; if (falta > 0) scrollBy({ top: falta }); });
  }
  pintar();
  return { el: h('div', { class: 'bancada-mapa banc-duas com-janela' }, h('div', { class: 'mapa-controles' }, cs, caixaSeq), h('div', { class: 'mapa-folha' }, mapa.el), h('div', { class: 'mapa-le' }, mapa.legenda, h('p', { class: 'medidor-rot' }, L('O que cada etapa lê e escreve', 'What each step reads and writes')), h('ul', { class: 'mapa-estado' }, def.nos.filter(n => n.le || n.escreve).map(n => h('li', {}, h('b', {}, tx(n.texto)), ': ',
    [n.le?.length ? L('lê ', 'reads ') + lista(n.le.map(x => tx(def.dados[x]))) : null, n.escreve?.length ? L('escreve ', 'writes ') + lista(n.escreve.map(x => tx(def.dados[x]))) : null].filter(Boolean).join('; ')))), escrito)), conf, ret, pronta: () => feita };
}

// ---------- Defeitos: revisar mapas prontos ----------
const LAUDOS = { beco: ['Beco sem saída', 'Dead end'], gira: ['Gira sem limite', 'Loops with no limit'], semsim: ['Age sem aprovação', 'Acts without approval'], certo: ['Está certo', 'It is right'] };
export function defeitos(def, ctx) {
  const fila = def.mapas.map((_, i) => i); let prontos = 0, feita = false;
  const cont = h('p', { class: 'cancela-cont', role: 'status' }), mesa = h('div', { class: 'defeitos-mesa' }), folha = h('div', { class: 'mapa-folha' });
  const contar = () => { cont.textContent = L(`${prontos} de ${def.mapas.length} mapas revisados`, `${prontos} of ${def.mapas.length} maps reviewed`); };
  const conf = conferirBtn(L('Próximo mapa', 'Next map'), () => mostrar(true));
  function mostrar(foco) {
    contar(); conf.hidden = true;
    if (!fila.length) { feita = true; ctx.aoMeta(); return; }
    const i = fila[0], m = def.mapas[i], mapa = desenho(m.nos), volta = h('div', { class: 'cancela-volta', 'aria-live': 'polite' });
    mapa.pintar(m.setas);
    limpar(folha).append(mapa.el, emTexto(m.nos, m.setas, m.nota ? tx(m.nota) : null));
    const botoes = Object.entries(LAUDOS).map(([id, r]) => h('button', { class: 'btn alt laudo', type: 'button', 'data-laudo': id, onclick: () => decidir(id) }, L(...r)));
    limpar(mesa).append(h('p', { class: 'andar-pergunta', tabindex: '-1' }, tx(m.titulo)), m.nota ? rico(m.nota) : null, h('div', { class: 'laudos', role: 'group', 'aria-label': L('O seu laudo', 'Your verdict') }, botoes), volta);
    if (foco) { mesa.querySelector('.andar-pergunta').focus({ preventScroll: true }); (noCelular() ? mesa : el).scrollIntoView({ block: 'start' }); } // a regra da volta tem de ser lida antes do desenho
    function decidir(id) {
      const ok = id === m.certa; fila.shift(); botoes.forEach(b => { b.disabled = true; if (b.dataset.laudo === m.certa) b.classList.add('era'); });
      const d = defeitoDoMapa(m); if (d) mapa.marcar(d.caminho, 'ruim');
      if (ok) { prontos++; som('prensa'); } else { fila.push(i); som('erro'); ctx.aoErro?.(`defeitos:${i}:${id}`); }
      contar(); if (!fila.length) conf.textContent = L('Fechar a revisão', 'Close the review');
      volta.className = `cancela-volta ${ok ? 'ok' : 'nao'}`;
      limpar(volta).append(h('p', {}, h('b', {}, ok ? L('Laudo certo. ', 'Right verdict. ') : L(`O laudo era: ${LAUDOS[m.certa][0].toLowerCase()}. Este mapa volta no fim da fila. `, `The verdict was: ${LAUDOS[m.certa][1].toLowerCase()}. This map comes back at the end of the queue. `)), rico(m.fb, 'span')));
      conf.hidden = false; conf.focus({ preventScroll: true });
    }
  }
  const el = h('div', { class: 'bancada-mapa banc-duas' }, h('div', { class: 'mapa-controles' }, cont, h('div', { class: 'regra-posto' }, h('p', { class: 'medidor-rot' }, L('Regra da revisão', 'Review rule')), rico(def.regra)), mesa), folha);
  mostrar();
  return { el, conf, ret: areaRet(), pronta: () => feita };
}

// ---------- Percurso: rodar etapa por etapa, cair no meio e retomar ----------
export function percurso(def, ctx) {
  let k = 0, feita = false, caido = false;
  const ret = areaRet(), mapa = desenho(def.nos), seq = h('ol', { class: 'seq-texto' }), estado = h('dl', { class: 'estado-dl' }), queda = h('div', { class: 'queda', 'aria-live': 'polite' }), guardado = {};
  const caixa = h('div', { class: 'estado-caixa', tabindex: '0', role: 'group', 'aria-label': L('Estado salvo', 'Saved state') }, h('p', { class: 'medidor-rot' }, L('Estado salvo', 'Saved state')), estado);
  const pintarEstado = () => { limpar(estado).append(Object.entries(guardado).map(([a, v]) => [h('dt', {}, tx(def.dados[a])), h('dd', {}, tx(v))]), Object.keys(guardado).length ? null : [h('dt', {}, L('vazio', 'empty')), h('dd', {}, L('nada rodou ainda', 'nothing has run yet'))]); caixa.scrollTop = caixa.scrollHeight; }; // a linha nova fica à vista na caixa presa
  const conf = conferirBtn(L('Próxima etapa', 'Next step'), () => {
    if (feita || caido) return;
    const p = def.passos[k];
    limpar(ret); mapa.acender([p.no]);
    if (p.queda) { caido = true; conf.hidden = true; som('erro'); seq.append(h('li', { class: 'caiu' }, h('b', {}, nomeDe(def.nos, p.no)), ': ', rico(p.texto, 'span'))); perguntar(p); return; }
    Object.assign(guardado, p.escreve || {}); mapa.feitos([p.no]); seq.append(h('li', {}, h('b', {}, nomeDe(def.nos, p.no)), ': ', rico(p.texto, 'span'))); pintarEstado(); som('passo'); sob(seq.lastChild, caixa); k++;
    if (k >= def.passos.length) { feita = true; aviso(ret, true, tx(def.pronto)); ctx.aoMeta(); }
  });
  conf.classList.add('passo-a-passo'); // botão feito para apertar várias vezes seguidas
  function perguntar(p) {
    const fb = h('div', { class: 'cancela-volta', hidden: true });
    limpar(queda).append(h('p', { class: 'queda-rot', tabindex: '-1' }, icone('errado'), L('O processo caiu', 'The process crashed')), rico(p.queda.pergunta), h('div', { class: 'laudos' }, p.queda.opcoes.map((o, i) => h('button', { class: 'btn alt laudo', type: 'button', 'data-op': i, onclick: e => {
      fb.hidden = false;
      if (o.ok) { caido = false; k++; conf.hidden = false; som('prensa'); mapa.feitos([p.no]); Object.assign(guardado, p.escreve || {}); pintarEstado(); seq.append(h('li', {}, h('b', {}, L('Retomada', 'Resumed')), ': ', rico(o.fb, 'span'))); limpar(queda); sob(seq.lastChild, caixa); conf.focus({ preventScroll: true }); anunciar(tx(o.fb)); if (k >= def.passos.length) { feita = true; ctx.aoMeta(); } return; }
      som('erro'); e.currentTarget.disabled = true; fb.className = 'cancela-volta nao'; limpar(fb).append(rico(o.fb)); ctx.aoErro?.(`percurso:${k}:${i}`);
    } }, tx(o.texto)))), fb);
    queda.querySelector('.queda-rot').focus({ preventScroll: true }); sob(queda, caixa, 'start');
  }
  mapa.pintar(def.setas); pintarEstado();
  return { el: h('div', { class: 'bancada-mapa banc-duas com-estado' }, h('div', { class: 'mapa-controles' }, h('div', { class: 'seq' }, h('p', { class: 'medidor-rot' }, L('O que já rodou', 'What has run')), seq), queda, caixa), h('div', { class: 'mapa-folha' }, mapa.el, emTexto(def.nos, def.setas))), conf, ret, pronta: () => feita };
}
