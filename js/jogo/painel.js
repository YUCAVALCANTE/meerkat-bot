// Meerkat.bot: o painel do turno. O que o código da pessoa provocou, na ordem em que aconteceu: chamadas ao modelo (com
// tokens, custo e motivo da parada), falhas, buscas, ferramentas, esperas e notas. Os eventos vêm de js/python/meerkat.py.
import { L, getLang } from './i18n.js';
import { h, limpar, icone } from './ui.js';
import { fmt } from './logica.js';

const f = (x, c = 0) => fmt(x, c, getLang());
const MOTIVOS = {
  end_turn: () => L('terminou', 'finished'), max_tokens: () => L('cortada pelo limite de saída', 'cut by the output limit'),
  tool_use: () => L('pediu ferramenta', 'asked for a tool'), refusal: () => L('recusou responder', 'refused to answer'),
};
const curto = (s, n = 170) => (s.length > n ? `${s.slice(0, n).trimEnd()}…` : s);
const TIPOS = {
  chamada: e => ['lampada', L(`Modelo ${e.modelo}`, `Model ${e.modelo}`), [
    e.texto ? h('span', { class: 'ev-fala' }, curto(e.texto)) : null,
    (e.ferramentas || []).map(x => h('code', { class: 'ev-pede' }, `${x.nome}(${curto(x.args, 110)})`)),
    h('span', { class: 'ev-meta' }, L(`${f(e.entrada)} tokens entram${e.cache ? ` (${f(e.cache)} do cache)` : ''}, ${f(e.saida)} saem · ${f(e.custo, 5)} créditos`, `${f(e.entrada)} tokens in${e.cache ? ` (${f(e.cache)} cached)` : ''}, ${f(e.saida)} out · ${f(e.custo, 5)} credits`)),
    e.motivo !== 'end_turn' ? h('b', { class: `ev-motivo m-${e.motivo}` }, MOTIVOS[e.motivo]?.() || e.motivo) : null]],
  erro: e => ['errado', L(`Falha ${e.codigo}`, `Failure ${e.codigo}`), [h('span', {}, curto(e.texto))]],
  busca: e => ['lupa', L('Busca', 'Search'), [h('span', { class: 'ev-fala' }, curto(e.texto)), h('span', { class: 'ev-docs' }, (e.docs || []).map(([id, n]) => h('span', {}, h('code', {}, id), ` ${f(n, 2)}`)))]],
  ferramenta: e => ['ajustes', e.nome, [h('code', { class: 'ev-pede' }, curto(e.args, 130)), h('span', {}, curto(e.texto))]],
  espera: e => ['volta', L(`Esperou ${f(e.s, 1)} s`, `Waited ${f(e.s, 1)} s`), []],
  nota: e => [e.ok === false ? 'errado' : 'certo', L('Nota', 'Note'), [h('span', {}, curto(e.texto))]],
};
const LIMITE = 10;

export function painelTurno() {
  const lista = h('ol', { class: 'eventos' }), resto = h('ol', { class: 'eventos' });
  const mais = h('details', { class: 'turno-mais', hidden: true }, h('summary', {}), resto);
  const soma = h('p', { class: 'turno-soma' });
  const el = h('section', { class: 'turno-painel', hidden: true, 'aria-label': L('Painel do turno', 'Shift panel') },
    h('header', { class: 'turno-cab' }, h('h3', {}, L('Painel do turno', 'Shift panel')), soma), h('div', { class: 'turno-rolo', tabindex: '0', role: 'region', 'aria-label': L('Eventos do turno', 'Shift events') }, lista, mais));
  const linha = (e, i) => {
    const [ic, tit, partes] = TIPOS[e.tipo](e);
    return h('li', { class: `ev ev-${e.tipo} ${e.ok === false ? 'ev-ruim' : ''}`, style: `--i:${Math.min(i, 12)}` }, h('span', { class: 'ev-ic', 'aria-hidden': 'true' }, icone(ic)), h('div', { class: 'ev-corpo' }, h('b', { class: 'ev-tit' }, tit), ...partes.flat()));
  };
  return { el, mostrar(r) {
    const evs = (r.eventos || []).filter(e => TIPOS[e.tipo]);
    el.hidden = !evs.length;
    if (!evs.length) return;
    limpar(lista).append(evs.slice(0, LIMITE).map(linha));
    limpar(resto).append(evs.slice(LIMITE).map(linha));
    mais.hidden = evs.length <= LIMITE; mais.open = false;
    mais.querySelector('summary').textContent = L(`Mais ${evs.length - LIMITE} eventos`, `${evs.length - LIMITE} more events`);
    const ch = evs.filter(e => e.tipo === 'chamada'), custo = ch.reduce((a, e) => a + e.custo, 0);
    const fa = evs.filter(e => e.tipo === 'erro').length;
    soma.textContent = L(`${ch.length} ${ch.length === 1 ? 'resposta' : 'respostas'}${fa ? ` · ${fa} ${fa === 1 ? 'falha' : 'falhas'}` : ''} · ${f(custo, 5)} créditos · ${f(r.segundos, 1)}\u00a0s`, `${ch.length} ${ch.length === 1 ? 'reply' : 'replies'}${fa ? ` · ${fa} ${fa === 1 ? 'failure' : 'failures'}` : ''} · ${f(custo, 5)} credits · ${f(r.segundos, 1)}\u00a0s`);
  } };
}
