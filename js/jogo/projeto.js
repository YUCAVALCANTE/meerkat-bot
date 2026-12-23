// Meerkat.bot: o projeto final (mundo 10). Nota por critério e os arquivos do projeto para levar embora.
import { L, tx } from './i18n.js';
import { h, icone } from './ui.js';

// Pesos da rubrica do projeto final. Quem resolve sozinho, mesmo depois de tentar várias vezes, leva o critério
// inteiro; quem precisou da resposta pronta leva 60%. Com 75 o projeto conta, e dá para refazer quantas vezes quiser.
export const RUBRICA = { arquitetura: 20, fundamentacao: 25, limites: 25, avaliacao: 30 };
export const MINIMO = 75;
const NOMES = {
  arquitetura: ['Arquitetura justificada', 'Justified architecture'],
  fundamentacao: ['Resposta com fonte vigente', 'Answers from current sources'],
  limites: ['Ações com limite e aprovação', 'Actions with limits and approval'],
  avaliacao: ['Prova, ataques e relatório', 'Tests, attacks and report'],
};
export const pontos = notas => Object.entries(RUBRICA).reduce((s, [k, p]) => s + Math.round(p * (notas[k] ?? 0)), 0);

export function tabelaRubrica(notas) {
  const n = pontos(notas);
  return h('table', { class: 'rubrica' }, h('caption', {}, n >= MINIMO ? L(`Seu projeto: ${n} de 100`, `Your project: ${n} out of 100`) : L(`Seu projeto: ${n} de 100. O mínimo é ${MINIMO}.`, `Your project: ${n} out of 100. The minimum is ${MINIMO}.`)),
    h('tbody', {}, Object.entries(RUBRICA).map(([k, p]) => h('tr', {}, h('th', { scope: 'row' }, L(...NOMES[k])), h('td', {}, `${Math.round(p * (notas[k] ?? 0))}/${p}`)))));
}

const baixar = (nome, tipo, txt) => {
  const a = h('a', { href: URL.createObjectURL(new Blob([txt], { type: `${tipo};charset=utf-8` })), download: nome });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
};

const leiame = (p, notas) => {
  const linhas = Object.entries(RUBRICA).map(([k, v]) => `| ${L(...NOMES[k])} | ${Math.round(v * (notas[k] ?? 0))}/${v} |`).join('\n');
  return L(`# O assistente da Biblioteca Baobá

Feito no Meerkat.bot, projeto final do curso de aplicações com IA, RAG e agentes.

## Relatório
\`\`\`
${p.saida.trim()}
\`\`\`

## Como rodar
\`python assistente.py\`, com meerkat.py na mesma pasta. Não precisa instalar nada nem ter chave.

O arquivo meerkat.py é um modelo **simulado**: responde sempre igual, para dar para testar. Para usar um modelo de
verdade, troque o cliente pelo SDK do seu provedor e refaça a prova: os números acima valem só para o simulado.

## Nota no Meerkat.bot
| Critério | Pontos |
| --- | --- |
${linhas}
`, `# The Baobab Library assistant

Made in Meerkat.bot, final project of the course on AI applications, RAG and agents.

## Report
\`\`\`
${p.saida.trim()}
\`\`\`

## How to run
\`python assistente.py\`, with meerkat.py in the same folder. Nothing to install and no key needed.

The file meerkat.py is a **simulated** model: it always answers the same way, so it can be tested. To use a real model,
swap the client for your provider's SDK and run the tests again: the numbers above only hold for the simulated one.

## Score in Meerkat.bot
| Criterion | Points |
| --- | --- |
${linhas}
`);
};

export function botoesProjeto(p, notas, ex) {
  const b = (rot, fn) => h('button', { class: 'btn alt mini', type: 'button', onclick: fn }, icone('baixar'), rot);
  const sdk = async () => baixar('meerkat.py', 'text/x-python', await (await fetch(new URL('../python/meerkat.py', import.meta.url))).text());
  return h('div', { class: 'atlas-arquivos', role: 'group', 'aria-label': L('Baixar o projeto', 'Download the project') },
    b(L('Assistente (.py)', 'Assistant (.py)'), () => baixar('assistente.py', 'text/x-python', `${ex.antes ? `${tx(ex.antes).trimEnd()}\n\n` : ''}${p.codigo.trimEnd()}\n`)),
    b(L('Modelo simulado (.py)', 'Simulated model (.py)'), sdk),
    b(L('Relatório (README.md)', 'Report (README.md)'), () => baixar('README.md', 'text/markdown', leiame(p, notas))));
}
