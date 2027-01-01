// Meerkat.bot: o editor de Python. Um <textarea> comum (teclado, leitor de tela e celular funcionam como em qualquer campo),
// com as cores por baixo, números de linha e peças que preenchem a próxima lacuna ___.
import { L } from './i18n.js';
import { h, limpar } from './ui.js';
import { som } from './audio.js';

const PALAVRAS = new Set('and as assert break class continue def del elif else except False finally for from if import in is lambda None not or pass raise return True try while with yield'.split(' '));
const RE = /(#.*)|("""[\s\S]*?"""|f?"(?:[^"\\\n]|\\.)*"|f?'(?:[^'\\\n]|\\.)*')|(___)|(\b\d+(?:\.\d+)?\b)|([A-Za-zÀ-ÿ_]\w*)(?=(\s*\()?)/g;
export function colorir(cod) {
  const fr = document.createDocumentFragment(); let u = 0;
  for (const m of cod.matchAll(RE)) {
    if (m.index > u) fr.append(cod.slice(u, m.index));
    const c = m[1] ? 'com' : m[2] ? 'txt' : m[3] ? 'lac' : m[4] ? 'num' : PALAVRAS.has(m[5]) ? 'pal' : m[6] ? 'fun' : '';
    fr.append(c ? h('span', { class: `py-${c}` }, m[0]) : m[0]); u = m.index + m[0].length;
  }
  fr.append(cod.slice(u)); return fr;
}
// Cada linha vira um bloco com o seu número: quando a tela é estreita, a linha dobra e o número continua no lugar certo
function emLinhas(cod) {
  const saida = document.createDocumentFragment(); let linha = h('span', { class: 'ed-linha' });
  const vira = () => { if (!linha.textContent) linha.append('\u200b'); saida.append(linha); linha = h('span', { class: 'ed-linha' }); };
  for (const no of [...colorir(cod).childNodes]) no.textContent.split('\n').forEach((txt, i) => {
    if (i) vira();
    if (txt) linha.append(no.nodeType === 1 ? h('span', { class: no.className }, txt) : txt);
  });
  vira(); return saida;
}
// Trecho de código só para ler
export const trecho = cod => h('pre', { class: 'trecho', tabindex: '0', role: 'group', 'aria-label': L('Trecho de código Python', 'Python code snippet') }, h('code', {}, colorir(cod)));

export function criarEditor({ codigo, pecas = [], rotulo, aoMudar }) {
  const area = h('textarea', { class: 'ed-area', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off', wrap: 'soft', 'aria-label': rotulo || L('Código Python', 'Python code') });
  const cores = h('pre', { class: 'ed-cores', 'aria-hidden': 'true' });
  const pintar = () => { limpar(cores).append(emLinhas(area.value)); aoMudar?.(area.value); };
  area.value = codigo;
  area.addEventListener('input', pintar);
  const inserir = txt => {
    const i = area.value.indexOf('___');
    const [a, b] = i >= 0 ? [i, i + 3] : [area.selectionStart, area.selectionEnd];
    // uma peça ao lado da outra não pode grudar: textoand, notachou
    const antes = area.value.slice(0, a), depois = area.value.slice(b), palavra = /^(and|or|not|in|is|if|else)\b/;
    const aspas = (antes.split('\n').pop().match(/"/g) || []).length % 2; // dentro de aspas, a peça entra como está
    const e1 = aspas ? '' : /[\w\])"']$/.test(antes) && (/^\w/.test(txt) || (/\b(and|or|not|in|is|if|else)$/.test(antes) && /^["'([]/.test(txt))) ? ' ' : '';
    const e2 = !aspas && (/\w$/.test(txt) && /^\w/.test(depois) || (/[\w\])"']$/.test(txt) && palavra.test(depois))) ? ' ' : '';
    area.setRangeText(e1 + txt + e2, a, b, 'end'); som('clique'); pintar(); mostrarTrecho(a, a + txt.length);
  };
  // no celular a folha rola para o lado: a peça que acabou de entrar tem de ficar à vista
  const mostrarTrecho = (a, b) => {
    const folha = cores.closest('.ed-folha'), antes = area.value.slice(0, a).split('\n'), linha = cores.children[antes.length - 1];
    if (!folha || !linha || folha.scrollWidth <= folha.clientWidth) return;
    const r = document.createRange(); r.selectNodeContents(linha);
    const letra = r.getBoundingClientRect().width / linha.textContent.length, x = linha.offsetLeft + antes.at(-1).length * letra, larg = (b - a) * letra;
    folha.scrollLeft = Math.max(0, Math.min(x - 48, x + larg + 24 - folha.clientWidth > x - 48 ? x - 48 : x + larg + 24 - folha.clientWidth));
  };
  area.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey && !e.shiftKey) { // mantém o recuo da linha de cima
      const l = area.value.slice(0, area.selectionStart).split('\n').pop(), r = (l.match(/^ */) || [''])[0] + (/:\s*$/.test(l) ? '    ' : '');
      if (r) { e.preventDefault(); area.setRangeText('\n' + r, area.selectionStart, area.selectionEnd, 'end'); pintar(); }
    }
  });
  const barra = h('div', { class: 'ed-simbolos', role: 'group', 'aria-label': L('Símbolos e recuo', 'Symbols and indent') },
    [['    ', L('recuo', 'indent')], ['()', '( )'], ['[]', '[ ]'], ['""', '" "'], ['_', '_'], ['=', '='], ['.', '.'], [',', ',']].map(([v, r]) => h('button', { type: 'button', class: 'simb', onclick: () => {
      area.setRangeText(v, area.selectionStart, area.selectionEnd, 'end'); if (/^(\(\)|\[\]|"")$/.test(v)) area.selectionStart = area.selectionEnd = area.selectionEnd - 1; pintar(); area.focus(); } }, r)));
  const chips = pecas.length ? h('div', { class: 'ed-pecas', role: 'group', 'aria-label': L('Peças que preenchem a próxima lacuna', 'Pieces that fill the next blank') }, h('span', { class: 'ed-pecas-rot' }, L('Peças', 'Pieces')), pecas.map(p => h('button', { type: 'button', class: 'peca', onclick: () => inserir(p) }, h('code', {}, p)))) : null;
  const el = h('div', { class: 'editor' }, h('div', { class: 'ed-folha' }, h('div', { class: 'ed-pilha' }, cores, area)), chips, barra);
  pintar();
  return { el, area, get valor() { return area.value; }, set valor(v) { area.value = v; pintar(); } };
}
