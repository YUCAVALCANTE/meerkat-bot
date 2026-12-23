// Raccoon.ml: o projeto final (mundo 18). Nota por critério e os arquivos do projeto para levar embora.
import { L, tx } from './i18n.js';
import { h, icone } from './ui.js';

// Pesos da rubrica do projeto final (GDD: baseline, pré-processamento sem vazamento, comparação e métrica, relatório
// de limites). Quem resolve sozinho, mesmo depois de tentar várias vezes, leva o critério inteiro; quem precisou da
// resposta pronta leva 60%. Com 75 o projeto conta, e dá para refazer quantas vezes quiser.
export const RUBRICA = { formulacao: 20, pipeline: 30, avaliacao: 25, relatorio: 25 };
export const MINIMO = 75;
const NOMES = {
  formulacao: ['Pergunta, dados e baseline', 'Question, data and baseline'],
  pipeline: ['Pipeline sem vazamento', 'Leak-free pipeline'],
  avaliacao: ['Comparação, métrica e teste usado uma vez', 'Comparison, metric and test used once'],
  relatorio: ['Relatório de limites', 'Limitations report'],
};
export const pontos = notas => Object.entries(RUBRICA).reduce((s, [k, p]) => s + Math.round(p * (notas[k] ?? 0)), 0);

export function tabelaRubrica(notas) {
  const n = pontos(notas);
  return h('table', { class: 'rubrica' }, h('caption', {}, n >= MINIMO ? L(`Seu projeto: ${n} de 100`, `Your project: ${n} out of 100`) : L(`Seu projeto: ${n} de 100. O mínimo é ${MINIMO}.`, `Your project: ${n} out of 100. The minimum is ${MINIMO}.`)),
    h('tbody', {}, Object.entries(RUBRICA).map(([k, p]) => h('tr', {}, h('th', { scope: 'row' }, L(...NOMES[k])), h('td', {}, `${Math.round(p * (notas[k] ?? 0))}/${p}`)))));
}

// O SVG do jogo depende do CSS da página; para abrir fora daqui, cada peça leva o próprio estilo.
const PROPS = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'stroke-opacity', 'opacity', 'font-family', 'font-size', 'font-weight', 'text-anchor', 'paint-order', 'letter-spacing'];
export function svgSolto(svg) {
  const c = svg.cloneNode(true), a = [svg, ...svg.querySelectorAll('*')], b = [c, ...c.querySelectorAll('*')];
  a.forEach((x, i) => {
    if (x.closest('defs')) return;
    const e = getComputedStyle(x);
// como atributos, e não como style: a política de segurança da página recusa o atributo style
    for (const k of PROPS) { const v = e.getPropertyValue(k); if (v && v !== 'normal' && v !== 'auto') b[i].setAttribute(k, v.replace(/url\(["'][^"'#]*#/g, m => `url(${m[4]}#`)); }
    b[i].removeAttribute('class');
  });
  c.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  const [, , w, alt] = svg.getAttribute('viewBox').split(/\s+/);
  c.setAttribute('width', w); c.setAttribute('height', alt);
  return new XMLSerializer().serializeToString(c);
}

const baixar = (nome, tipo, txt) => {
  const a = h('a', { href: URL.createObjectURL(new Blob([txt], { type: `${tipo};charset=utf-8` })), download: nome });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
};

// plotar() e fronteira() só existem no jogo: no roteiro baixado, viram gráficos do Matplotlib.
const CABECALHO = () => L(`# Pipeline da estação Mosaic, feito no Raccoon.ml
# Precisa de: pip install scikit-learn matplotlib
import matplotlib.pyplot as plt

def plotar(x, y=None, classes=None, tipo="pontos", tinta=None, nome=None):
    plt.plot(x, y, label=nome) if tipo == "linha" else plt.scatter(x, y, c=classes, label=nome)

def fronteira(modelo, X, nome=None, passos=36):
    pass  # no jogo, pinta a região de cada classe

`, `# Mosaic station pipeline, made in Raccoon.ml
# Needs: pip install scikit-learn matplotlib
import matplotlib.pyplot as plt

def plot(x, y=None, classes=None, kind="points", ink=None, name=None):
    plt.plot(x, y, label=name) if kind == "line" else plt.scatter(x, y, c=classes, label=name)

def boundary(model, X, name=None, steps=36):
    pass  # in the game, paints each class region

`);

const leiame = (p, notas, ex) => {
  const linhas = Object.entries(RUBRICA).map(([k, v]) => `| ${L(...NOMES[k])} | ${Math.round(v * (notas[k] ?? 0))}/${v} |`).join('\n');
  return L(`# Pipeline da estação Mosaic

${ex.fonte ? `## Dados\n${tx(ex.fonte)}\n\n` : ''}## Relatório
\`\`\`
${p.saida.trim()}
\`\`\`

## Como reproduzir
\`python pipeline.py\` (com scikit-learn 1.6 ou mais novo). Todo sorteio usa random_state fixo.

## Nota no Raccoon.ml
| Critério | Pontos |
| --- | --- |
${linhas}
`, `# Mosaic station pipeline

${ex.fonte ? `## Data\n${tx(ex.fonte)}\n\n` : ''}## Report
\`\`\`
${p.saida.trim()}
\`\`\`

## How to reproduce
\`python pipeline.py\` (with scikit-learn 1.6 or newer). Every random draw uses a fixed random_state.

## Score in Raccoon.ml
| Criterion | Points |
| --- | --- |
${linhas}
`);
};

export function botoesProjeto(p, notas, ex) {
  const b = (rot, fn) => h('button', { class: 'btn alt mini', type: 'button', onclick: fn }, icone('baixar'), rot);
  return h('div', { class: 'atlas-arquivos', role: 'group', 'aria-label': L('Baixar o projeto', 'Download the project') },
    b(L('Roteiro (.py)', 'Script (.py)'), () => baixar('pipeline.py', 'text/x-python', CABECALHO() + p.codigo.trimEnd() + '\n')),
    b(L('Relatório (README.md)', 'Report (README.md)'), () => baixar('README.md', 'text/markdown', leiame(p, notas, ex))));
}
