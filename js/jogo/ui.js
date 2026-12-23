// Raccoon.ml: peças de tela.
import { t, tx, L } from './i18n.js';

export function h(tag, attrs = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    // estilo pelo CSSOM (a política de segurança da página não aceita o atributo style)
    else if (k === 'style') String(v).split(';').forEach(d => { const i = d.indexOf(':'); if (i > 0) el.style.setProperty(d.slice(0, i).trim(), d.slice(i + 1).trim()); });
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const f of filhos.flat(Infinity)) if (f != null && f !== false) el.append(f instanceof Node ? f : document.createTextNode(String(f)));
  return el;
}

// Elementos SVG (h() cria HTML)
const NS = 'http://www.w3.org/2000/svg';
export function s(tag, attrs = {}, ...filhos) {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
    else if (k === 'style') String(v).split(';').forEach(d => { const i = d.indexOf(':'); if (i > 0) el.style.setProperty(d.slice(0, i).trim(), d.slice(i + 1).trim()); });
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const f of filhos.flat(Infinity)) if (f != null && f !== false) el.append(f instanceof Node ? f : document.createTextNode(String(f)));
  return el;
}

let vivo;
export function anunciar(msg) {
  vivo = vivo || document.getElementById('anuncio');
  if (!vivo) return;
  vivo.textContent = '';
  setTimeout(() => { vivo.textContent = msg; }, 50);
}

// Esvazia o elemento e devolve um append que ignora null/false (o append nativo escreveria "null")
export const limpar = el => {
  el.replaceChildren();
  return { append: (...k) => { el.append(...k.flat(Infinity).filter(x => x != null && x !== false)); return el; } };
};

export function svgUso(simbolo, viewBox, classe) {
  return s('svg', { viewBox, 'aria-hidden': 'true', class: classe }, s('use', { href: `#${simbolo}` }));
}

// Ícones entalhados (símbolos na página, de img/ui/icones.svg)
export const icone = (nome, classe = '') => svgUso(`i-${nome}`, '0 0 64 64', `ic ${classe}`);

// Os bichos: Raccoon (mão-pelada, guia), Nina (gambá-de-orelha-branca, aprendiz) e Dr. Tavares (morcego-fruteiro, chefe).
// Cada um é um <template> na página; clonar deixa as partes (cabeça, olhos, pálpebras, cauda) livres para se mexer.
const QUEM = { raccoon: ['Raccoon', 'Raccoon'], nina: ['Nina', 'Nina'], tavares: ['Dr. Tavares', 'Dr. Tavares'] };
export const nomeQuem = q => L(...(QUEM[q] || QUEM.raccoon));
export function bicho(quem, classe = '') {
  const el = (document.getElementById(`tpl-${quem}`) || document.getElementById('tpl-raccoon')).content.firstElementChild.cloneNode(true);
  el.setAttribute('class', `vivo vivo-${quem} ${classe}`); el.setAttribute('aria-hidden', 'true');
  return el;
}
// A cena de cada mundo: um canto do laboratório da estação, montado em recorte de papel
export function cena(nome, classe = '') {
  return h('div', { class: `cena ${classe}`, 'aria-hidden': 'true' },
    h('img', { src: `img/cenas/${nome}.svg`, alt: '', width: 560, height: 420, decoding: 'async' }));
}
// Reação momentânea do bicho: feliz (pula), pensa (inclina a cabeça), erro (encolhe), festa (dança)
export function reagir(el, tipo) {
  if (!el) return;
  ['feliz', 'pensa', 'erro', 'festa'].forEach(c => el.classList.remove('r-' + c));
  void el.getBoundingClientRect();
  el.classList.add('r-' + tipo);
  clearTimeout(el._r); el._r = setTimeout(() => el.classList.remove('r-' + tipo), 1400);
}
// Pose que fica: no acerto a cabeça sobe e a cauda abana, no erro a cabeça baixa e o olho semicerra
export function posar(el, tipo) {
  el.classList.remove('p-feliz', 'p-erro', 'p-festa');
  if (tipo) el.classList.add('p-' + tipo);
}

export function fala(quem, ...conteudo) {
  return h('div', { class: `fala fala-${quem}` }, h('div', { class: 'fala-poca' }, bicho(quem, 'fala-bicho')), h('div', { class: 'fala-tira' }, h('p', { class: 'fala-quem' }, nomeQuem(quem)), ...conteudo));
}

// Texto do conteúdo com **destaque** e `código` (nada de HTML vindo do JSON)
export function rico(o, tag = 'p', attrs = {}) {
  const el = h(tag, attrs);
  String(tx(o)).split(/(\*\*[^*]+\*\*|`[^`]+`)/).forEach(p => {
    if (/^\*\*[^*]+\*\*$/.test(p)) el.append(h('strong', {}, p.slice(2, -2)));
    else if (/^`[^`]+`$/.test(p)) el.append(h('code', {}, p.slice(1, -1)));
    else if (p) el.append(p);
  });
  return el;
}

export function retorno(tipo, titulo, ...texto) {
  return h('div', { class: `retorno retorno-${tipo}`, role: tipo === 'nao' ? 'alert' : 'status' },
    h('p', { class: 'retorno-titulo' }, titulo), ...texto.filter(Boolean).map(x => typeof x === 'string' || (x && !(x instanceof Node)) ? rico(x) : x));
}

// Tabela simples de dados (fichas de campo). Valor null aparece como "sem registro".
export function tabelaDados({ colunas, linhas, legenda }) {
  return h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(legenda) || L('Tabela de dados', 'Data table') },
    h('table', { class: 'tab-dados' },
      legenda ? h('caption', {}, tx(legenda)) : null,
      h('thead', {}, h('tr', {}, colunas.map(c => h('th', { scope: 'col' }, tx(c))))),
      h('tbody', {}, linhas.map(l => h('tr', {}, l.map(v => v == null
        ? h('td', { class: 'nulo' }, h('span', { 'aria-hidden': 'true' }, '—'), h('span', { class: 'visualmente-oculto' }, L('sem registro', 'no record')))
        : h('td', { class: typeof v === 'number' ? 'num' : null }, typeof v === 'number' ? String(v).replace('.', L(',', '.')) : tx(v))))))));
}
export { L };
