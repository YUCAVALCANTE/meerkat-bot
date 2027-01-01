// Meerkat.bot: conquistas, os carimbos da coleção. Celebram o que o próprio jogo consegue observar (concluir um mundo,
// prever bem, acertar sem errar, revisar). Não liberam nada: XP e carimbos não substituem domínio.
import { L } from './i18n.js';
import { h, icone } from './ui.js';

const doMundo = (no, icone, pt, en, dpt, den) => ({
  id: `mundo-${no}`, icone, nome: { pt, en }, desc: { pt: `Mundo ${no}: ${dpt}.`, en: `World ${no}: ${den}.` },
  medir: (C, st) => {
    const m = C.mundos.find(x => x.numero === no);
    const ids = m ? [...m.licoes, m.desafio].filter(id => !C.licoes[id].nova) : []; // lição nova não tira o carimbo de quem já tinha
    return { feitos: ids.filter(id => st.licoes[id]?.concluida).length, total: ids.length };
  },
});

export const CONQUISTAS = [
  doMundo('01', 'lupa', 'Triagem aberta', 'Triage open', 'regra, busca ou modelo, pelo preço do erro', 'rule, search or model, by the price of an error'),
  doMundo('02', 'rodar', 'Chamada segura', 'Safe call', 'tokens, custo, espera e nova tentativa', 'tokens, cost, waiting and retries'),
  doMundo('03', 'livro', 'Contrato assinado', 'Signed contract', 'instrução clara e saída validada', 'clear instruction and validated output'),
  doMundo('04', 'camadas', 'Fio da conversa', 'Thread of talk', 'histórico, resumo e memória', 'history, summary and memory'),
  doMundo('05', 'rosa', 'Vizinhança certa', 'Right neighbourhood', 'vetores, busca híbrida e reordenação', 'vectors, hybrid search and reranking'),
  doMundo('06', 'certo', 'Fonte na mesa', 'Source on the table', 'recorte, citação e recusa honesta', 'chunking, citation and honest refusal'),
  doMundo('07', 'ajustes', 'Mãos com luvas', 'Gloves on', 'ferramentas com contrato e permissão', 'tools with contracts and permission'),
  doMundo('08', 'seta', 'Passos contados', 'Counted steps', 'agentes que sabem parar', 'agents that know when to stop'),
  doMundo('09', 'cadeado', 'Olho aberto', 'Eyes open', 'provas, ataques e defesas', 'tests, attacks and defences'),
  doMundo('10', 'estrela', 'Colônia de pé', 'Colony standing', 'um assistente inteiro, com os limites escritos', 'a whole assistant, with its limits in writing'),
  {
    id: 'previsor', icone: 'lampada', nome: { pt: 'Faro de suricato', en: 'Meerkat nose' },
    desc: { pt: 'Acertou 6 previsões antes de testar.', en: 'Got 6 predictions right before testing.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.certa).length, 6), total: 6 }),
  },
  {
    id: 'surpresa', icone: 'volta', nome: { pt: 'Hipótese descartada', en: 'Hypothesis dropped' },
    desc: { pt: 'Teve certeza, viu que não era e mudou de ideia. Duas vezes.', en: 'Was sure, saw it was not so and changed your mind. Twice.' },
    medir: (C, st) => ({ feitos: Math.min((st.previsoes || []).filter(p => p.conf === 3 && !p.certa).length, 2), total: 2 }),
  },
  {
    id: 'limpo', icone: 'certo', nome: { pt: 'Tiragem limpa', en: 'Clean print run' },
    desc: { pt: 'Concluiu 5 lições sem errar nenhuma resposta.', en: 'Completed 5 lessons without a single wrong answer.' },
    medir: (C, st) => ({ feitos: Math.min(Object.values(st.licoes).filter(r => r.concluida && r.semErro).length, 5), total: 5 }),
  },
  {
    id: 'memoria', icone: 'chama', nome: { pt: 'Memória de colônia', en: 'Colony memory' },
    desc: { pt: 'Fez a revisão em 3 dias diferentes. Suricato lembra o caminho de cada toca.', en: 'Did the review on 3 different days. A meerkat remembers the way to every burrow.' },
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

// O carimbo redondo: os de mundo levam a cena do mundo impressa; os outros, o ícone. Por ganhar, só uma tinta.
export const seloSVG = (c, ganha = true) => {
  const no = c.id.startsWith('mundo-') ? c.id.slice(6) : null;
  return h('span', { class: `carimbo ${ganha ? 'ganho' : ''} ${no ? 'de-mundo' : ''}`, 'aria-hidden': 'true' },
    no ? h('img', { class: 'carimbo-cena', src: `img/selos/m${no}.webp`, alt: '', loading: 'lazy' }) : icone(c.icone),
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
