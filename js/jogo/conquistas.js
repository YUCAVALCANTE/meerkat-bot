// Raccoon.ml: conquistas, os carimbos da coleção. Celebram o que o próprio jogo consegue observar (concluir um mundo,
// prever bem, acertar sem errar, revisar). Não liberam nada: XP e carimbos não substituem domínio.
import { L } from './i18n.js';
import { h, icone } from './ui.js';

const doMundo = (no, icone, pt, en, dpt, den) => ({
  id: `mundo-${no}`, icone, nome: { pt, en }, desc: { pt: `Mundo ${no}: ${dpt}.`, en: `World ${no}: ${den}.` },
  medir: (C, st) => {
    const m = C.mundos.find(x => x.numero === no);
    const ids = m ? [...m.licoes, m.desafio] : [];
    return { feitos: ids.filter(id => st.licoes[id]?.concluida).length, total: ids.length };
  },
});

export const CONQUISTAS = [
  doMundo('01', 'lupa', 'Quem só chuta?', 'Who just guesses?', 'a pergunta certa e a baseline ao lado', 'the right question with the baseline beside it'),
  doMundo('02', 'camadas', 'Dias que não se misturam', 'Days that never mix', 'treino, validação e teste sem vazamento', 'train, validation and test without leakage'),
  doMundo('03', 'regua', 'Régua na mesma escala', 'Same-scale ruler', 'colunas transformadas sem espiar o teste', 'columns transformed without peeking at the test'),
  doMundo('04', 'seta', 'Reta domada', 'Tamed line', 'regressão com o excesso de ajuste sob controle', 'regression with overfitting under control'),
  doMundo('05', 'pino', 'Linha na areia', 'Line in the sand', 'logística, kNN e fronteiras', 'logistic regression, kNN and boundaries'),
  doMundo('06', 'casa', 'Floresta inteira', 'Whole forest', 'árvores e florestas', 'trees and forests'),
  doMundo('07', 'ajustes', 'Rua mais larga', 'Widest street', 'margens e kernels', 'margins and kernels'),
  doMundo('08', 'livro', 'Contar para decidir', 'Count to decide', 'Naive Bayes e seus pressupostos', 'Naive Bayes and its assumptions'),
  doMundo('09', 'rosa', 'Grupos sem rótulo', 'Groups without labels', 'k-means e agrupamento hierárquico', 'k-means and hierarchical clustering'),
  doMundo('10', 'lampada', 'Sombra que resume', 'A shadow that sums up', 'PCA e escalonamento', 'PCA and scaling'),
  doMundo('11', 'medalha', 'Régua certa', 'The right ruler', 'métricas escolhidas pelo problema', 'metrics chosen for the problem'),
  doMundo('12', 'volta', 'Dobras honestas', 'Honest folds', 'validação cruzada sem tocar no teste', 'cross-validation without touching the test'),
  doMundo('13', 'rodar', 'Botões no lugar', 'Knobs in place', 'hiperparâmetros dentro de um pipeline', 'hyperparameters inside a pipeline'),
  doMundo('14', 'bandeira', 'Raro, mas achado', 'Rare, but found', 'limiares e custos para a classe rara', 'thresholds and costs for the rare class'),
  doMundo('15', 'pessoa', 'Alarme explicado', 'Alarm explained', 'interpretabilidade e equidade', 'interpretability and fairness'),
  doMundo('16', 'chama', 'Sem espiar o futuro', 'No peeking at the future', 'validação no tempo e previsão', 'time validation and forecasting'),
  doMundo('17', 'errado', 'Sensor desconfiado', 'Suspicious sensor', 'mudança de distribuição percebida', 'distribution shift spotted'),
  doMundo('18', 'estrela', 'Pipeline assinado', 'Signed pipeline', 'um projeto inteiro, do dado ao relatório', 'a whole project, from data to report'),
  {
    id: 'previsor', icone: 'lampada', nome: { pt: 'Faro de guaxinim', en: 'Raccoon nose' },
    desc: { pt: 'Acertou 6 previsões antes de testar.', en: 'Got 6 predictions right before testing.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.certa).length, 6), total: 6 }),
  },
  {
    id: 'surpresa', icone: 'volta', nome: { pt: 'Hipótese descartada', en: 'Hypothesis dropped' },
    desc: { pt: 'Teve certeza, viu que não era e mudou de ideia. Duas vezes.', en: 'Was sure, saw it was not so and changed your mind. Twice.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.conf === 3 && !p.certa).length, 2), total: 2 }),
  },
  {
    id: 'limpo', icone: 'certo', nome: { pt: 'Ficha sem rasura', en: 'Record without a smudge' },
    desc: { pt: 'Concluiu 5 lições sem errar nenhuma resposta.', en: 'Completed 5 lessons without a single wrong answer.' },
    medir: (C, st) => ({ feitos: Math.min(Object.values(st.licoes).filter(r => r.concluida && r.semErro).length, 5), total: 5 }),
  },
  {
    id: 'memoria', icone: 'chama', nome: { pt: 'Memória de mão-pelada', en: 'Raccoon memory' },
    desc: { pt: 'Fez a revisão em 3 dias diferentes. Mão-pelada lembra onde escondeu cada caranguejo.', en: 'Did the review on 3 different days. A raccoon remembers where it hid every crab.' },
    medir: (C, st) => ({ feitos: Math.min((st.revisoes || []).length, 3), total: 3 }),
  },
];

export function calcularConquistas(C, st) {
  return CONQUISTAS.map(c => {
    const { feitos, total } = c.medir(C, st);
    return { ...c, feitos, total, ganha: total > 0 && feitos >= total };
  });
}
export const idsGanhas = (C, st) => new Set(calcularConquistas(C, st).filter(c => c.ganha).map(c => c.id));
export const novasDesde = (C, st, antes) => calcularConquistas(C, st).filter(c => c.ganha && !antes.has(c.id));

// O carimbo: um bloco de madeira entintado com o ícone vazado; por ganhar, só o contorno
// Os carimbos de mundo levam a cena do mundo entintada (o objeto daquela bancada); os outros, o ícone.
export const seloSVG = (c, ganha = true) => {
  const no = c.id.startsWith('mundo-') ? c.id.slice(6) : null;
  return h('span', { class: `carimbo ${ganha ? 'ganho' : ''} ${no ? 'de-mundo' : ''}`, 'aria-hidden': 'true' },
    no ? h('img', { class: 'carimbo-cena', src: `img/cenas/m${no}.svg`, alt: '', loading: 'lazy' }) : icone(c.icone),
    no ? h('span', { class: 'carimbo-n' }, no) : null);
};

const rotuloProgresso = c => c.ganha ? L('Conquistada', 'Earned') : L(`${c.feitos} de ${c.total}`, `${c.feitos} of ${c.total}`);

// Seção do mapa com todas as conquistas e quanto falta para cada uma
export function secaoConquistas(C, st) {
  const lista = calcularConquistas(C, st);
  const n = lista.filter(c => c.ganha).length;
  return h('section', { class: 'conquistas', 'aria-labelledby': 'conq-t' },
    h('div', { class: 'conq-cab' }, h('h2', { id: 'conq-t' }, L('Carimbos', 'Stamps')),
      h('p', { class: 'small' }, L(`${n} de ${lista.length}. Marcam o caminho; não liberam nada.`, `${n} of ${lista.length}. They mark the path; they don't unlock anything.`))),
    h('ul', { class: 'conq-lista' }, lista.map(c => h('li', { class: `conq ${c.ganha ? 'ganha' : ''}` },
      seloSVG(c, c.ganha),
      h('div', {}, h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en)),
        h('p', { class: 'conq-prog' }, rotuloProgresso(c),
          c.ganha ? null : h('progress', { class: 'conq-barra', max: c.total, value: c.feitos, 'aria-hidden': 'true' })))))));
}

// Cartão que aparece quando uma conquista nova chega (fim de missão ou de revisão)
export function avisoNovas(novas) {
  if (!novas.length) return null;
  return h('div', { class: 'conq-nova', role: 'status' },
    ...novas.map(c => h('div', { class: 'conq-nova-item' }, seloSVG(c, true),
      h('div', {}, h('p', { class: 'kicker' }, L('Novo carimbo', 'New stamp')), h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en))))));
}
