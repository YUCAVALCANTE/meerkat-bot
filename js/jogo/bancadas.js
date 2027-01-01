// Meerkat.bot: as bancadas do posto (missões sem código). Cada uma devolve { el, conf, ret, pronta() }:
// - conf e ret: o botão de conferir e a explicação; a lição põe os dois na faixa de baixo, sempre à vista.
// - pronta(): a meta foi cumprida; ctx.aoMeta() é chamado na primeira vez; ctx.aoErro(detalhe) a cada tentativa errada.
// Nada exige arrastar: todo controle é botão, opção ou controle deslizante nativo.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, tabelaDados, icone } from './ui.js';
import { som } from './audio.js';
import { ligar, andar, etapas, defeitos, percurso } from './mapas.js';
import { fmt, confusao, recortar, vaoDe, contaOrcamento, recallHibrida, ordemHibrida } from './logica.js';

const f = (x, c = 0) => fmt(x, c, getLang());
const pc = x => `${f(x * 100, 0)}%`;
let serial = 0;
export const espera = ms => new Promise(r => setTimeout(r, document.documentElement.classList.contains('sem-movimento') ? 0 : ms));
export const areaRet = () => h('div', { class: 'retorno-area', 'aria-live': 'polite' });
export const aviso = (ret, ok, ...txt) => limpar(ret).append(txt.filter(Boolean).map(x => x instanceof Node ? x : rico(x, 'p', { class: ok ? 'ok' : null })));
export const conferirBtn = (rotulo, fn) => h('button', { class: 'btn primario foco-btn', type: 'button', onclick: fn }, rotulo || t('conferir'));
// Controle deslizante com rótulo e valor à vista (o valor também vai para o leitor de tela pelo <output>)
function deslizante(rotulo, { min, max, passo, inicial }, formato, aoMudar) {
  const id = `dz${++serial}`;
  const inp = h('input', { id, type: 'range', min, max, step: passo, value: inicial });
  const out = h('output', { for: id });
  const mostra = () => { out.textContent = formato(Number(inp.value)); inp.setAttribute('aria-valuetext', out.textContent); };
  inp.addEventListener('input', () => { mostra(); aoMudar(Number(inp.value)); });
  mostra();
  return { el: h('div', { class: 'deslizante' }, h('label', { for: id }, rotulo), inp, out), inp };
}
// Uma escolha entre poucas opções, em chaves lado a lado
export function chaves(rotulo, opcoes, inicial, aoMudar) {
  const nome = `ch${++serial}`;
  return h('fieldset', { class: 'chaves' }, h('legend', {}, rotulo), h('div', { class: 'chaves-ops' }, opcoes.map((o, i) =>
    h('label', { class: 'chave' }, h('input', { type: 'radio', name: nome, value: i, checked: i === inicial, onchange: () => { som('mover'); aoMudar(i); } }), h('span', {}, o)))));
}
// Medidor: faixa de tinta que cresce, com a marca da meta. ok = dentro da meta
const medidor = (rotulo, valor, meta, parte, marca, ok) => h('div', { class: `medidor ${ok ? 'dentro' : 'fora'}` },
  h('p', { class: 'medidor-rot' }, h('span', {}, rotulo), h('b', {}, valor)),
  h('div', { class: 'medidor-faixa', 'aria-hidden': 'true' }, h('i', { style: `width:${Math.min(100, Math.max(1, parte * 100))}%` }), h('u', { style: `left:${Math.min(100, marca * 100)}%` })),
  h('p', { class: 'medidor-meta' }, icone(ok ? 'certo' : 'errado'), meta));

function tabela(def) { return { el: h('div', { class: 'bancada-tabela' }, tabelaDados(def)), pronta: () => true }; }

// ---------- Rastro: achar o primeiro passo que falhou ----------
const ELOS = {
  usuario: ['pessoa', 'Pessoa', 'Person'], busca: ['lupa', 'Busca', 'Search'], contexto: ['camadas', 'Contexto', 'Context'], modelo: ['lampada', 'Modelo', 'Model'],
  ferramenta: ['ajustes', 'Ferramenta', 'Tool'], codigo: ['rodar', 'Código', 'Code'], pessoa: ['pessoa', 'Atendente', 'Staff'],
};
function rastro(def, ctx) {
  let sel = null, feita = false;
  const ret = areaRet();
  const itens = def.passos.map((p, i) => {
    const [ic, pt, en] = ELOS[p.elo];
    const fb = h('div', { class: 'rastro-fb', 'aria-live': 'polite' });
    const b = h('button', { class: `rastro-passo elo-${p.elo}`, type: 'button', 'aria-pressed': 'false', onclick: () => {
      if (feita) return;
      sel = i; som('clique'); itens.forEach((x, k) => x.b.setAttribute('aria-pressed', String(k === i)));
    } }, h('span', { class: 'rastro-elo' }, icone(ic), L(pt, en)), h('span', { class: 'rastro-txt' }, h('b', {}, `${i + 1}. ${tx(p.titulo)}`), rico(p.texto, 'span')));
    return { b, fb, li: h('li', {}, b, fb) };
  });
  const conf = conferirBtn(L('A falha começou aqui', 'The failure started here'), () => {
    if (feita) return;
    if (sel == null) { aviso(ret, false, L('Toque no passo em que a falha começou.', 'Tap the step where the failure started.')); return; }
    const { b, fb } = itens[sel];
    limpar(fb).append(rico(def.passos[sel].fb));
    if (sel === def.certa) {
      feita = true; b.classList.add('certo'); itens.forEach((x, k) => { x.b.disabled = true; if (k > sel) x.li.classList.add('depois'); });
      aviso(ret, true, L('Achou o começo. O que veio depois só carregou o erro adiante.', 'You found the start. Everything after it just carried the error along.')); ctx.aoMeta(); return;
    }
    som('erro'); b.classList.add('errado'); b.setAttribute('aria-pressed', 'false');
    aviso(ret, false, sel > def.certa ? L('Aqui a falha já tinha acontecido. Volte mais para trás.', 'By this point the failure had already happened. Go further back.') : L('Este passo ainda estava certo. Siga adiante.', 'This step was still fine. Move forward.'));
    ctx.aoErro?.(`rastro:${sel}`); sel = null;
  });
  return { el: h('div', { class: 'bancada-rastro banc-duas' }, h('ol', { class: 'rastro' }, itens.map(x => x.li)), ctx.ilustra?.()), conf, ret, pronta: () => feita };
}

// ---------- Contexto: escolher o que entra na janela ----------
function contexto(def, ctx) {
  const dentro = new Set(); let feita = false;
  const ret = areaRet(), janela = h('div', { class: 'janela-pilha' }), conta = h('div', { role: 'status' });
  const pecas = def.pecas.map((p, i) => {
    const fb = h('p', { class: 'peca-fb' });
    const b = h('button', { class: `ctx-peca cor-${i % 5}`, type: 'button', 'aria-pressed': 'false', onclick: () => {
      if (feita) return;
      dentro.has(i) ? dentro.delete(i) : dentro.add(i); b.setAttribute('aria-pressed', String(dentro.has(i))); b.classList.remove('errado'); fb.textContent = ''; som('mover'); atualizar();
    } }, rico(p.texto, 'span'), h('span', { class: 'ctx-tk' }, `${f(p.tokens)} tokens`));
    return { b, fb, el: h('li', {}, b, fb) };
  });
  const soma = () => [...dentro].reduce((a, i) => a + def.pecas[i].tokens, 0);
  function atualizar() {
    const n = soma(), teto = def.limite * 1.35;
    limpar(janela).append([...dentro].map(i => h('i', { class: `cor-${i % 5}`, style: `height:${(def.pecas[i].tokens / teto) * 100}%;--l:${(def.pecas[i].tokens / teto) * 100}%` })), h('u', { style: `bottom:${100 / 1.35}%` }));
    janela.classList.toggle('estourou', n > def.limite);
    limpar(conta).append(h('p', { class: 'janela-conta' }, h('b', {}, f(n)), ` / ${f(def.limite)} tokens`), n > def.limite ? h('p', { class: 'janela-aviso' }, L('Passou do limite.', 'Over the limit.')) : null);
  }
  const conf = conferirBtn(L('Enviar este contexto', 'Send this context'), () => {
    if (feita) return;
    const falta = def.pecas.findIndex((p, i) => p.papel === 'precisa' && !dentro.has(i));
    const proibida = def.pecas.findIndex((p, i) => p.papel === 'proibida' && dentro.has(i));
    const n = soma();
    pecas.forEach(x => { x.b.classList.remove('errado'); x.fb.textContent = ''; });
    const aponta = i => { pecas[i].b.classList.add('errado'); limpar(pecas[i].fb).append(rico(def.pecas[i].fb, 'span')); };
    if (proibida < 0 && n <= def.limite && falta < 0) {
      feita = true; def.pecas.forEach((p, i) => { limpar(pecas[i].fb).append(rico(p.fb, 'span')); pecas[i].b.disabled = true; });
      aviso(ret, true, L(`Contexto pronto com ${f(n)} de ${f(def.limite)} tokens: tudo o que a resposta precisa.`, `Context ready with ${f(n)} of ${f(def.limite)} tokens: everything the answer needs.`)); ctx.aoMeta(); return;
    }
    som('erro');
    if (proibida >= 0) { aponta(proibida); aviso(ret, false, L('Tem uma peça que não pode entrar. A explicação está embaixo dela.', 'One piece must not go in. The explanation is right under it.')); ctx.aoErro?.(`contexto:proibida${proibida}`); }
    else if (n > def.limite) {
      const sobra = [...dentro].find(i => def.pecas[i].papel === 'sobra'); if (sobra != null) aponta(sobra);
      aviso(ret, false, L(`Não cabe: passou ${f(n - def.limite)} tokens. Tire o que não muda a resposta.`, `It does not fit: ${f(n - def.limite)} tokens over. Take out what does not change the answer.`)); ctx.aoErro?.('contexto:estourou');
    } else { aviso(ret, false, L('Coube, mas falta algo sem o qual o modelo chuta. Releia a pergunta e veja que dado ela pede.', 'It fits, but something is missing and the model will guess. Reread the question and see which data it needs.')); ctx.aoErro?.(`contexto:falta${falta}`); }
  });
  atualizar();
  return { el: h('div', { class: 'bancada-contexto' }, h('ul', { class: 'ctx-pecas' }, pecas.map(p => p.el)),
    h('div', { class: 'janela' }, h('p', { class: 'medidor-rot' }, L('Janela de contexto', 'Context window')), h('div', { class: 'janela-moldura', 'aria-hidden': 'true' }, janela), conta)), conf, ret, pronta: () => feita };
}

// ---------- Recorte: em que pedaços o documento entra no índice ----------
function recorte(def, ctx) {
  const texto = tx(def.texto), vaos = def.respostas.map(r => vaoDe(texto, tx(r.trecho)));
  let it = 0, is = 0, feita = false;
  const ret = areaRet(), folha = h('div', { class: 'recorte-folha' }), lista = h('ul', { class: 'recorte-respostas', 'aria-live': 'polite' }), conta = h('div');
  const estado = () => {
    const cs = recortar(texto, def.tamanhos[it], def.tamanhos[it] ? def.sobras[is] : 0);
    const onde = vaos.map(([a, b]) => cs.findIndex(([x, y]) => x <= a && b <= y));
    const custo = cs.map(([x, y]) => y - x).sort((a, b) => b - a).slice(0, def.k).reduce((a, b) => a + b, 0);
    return { cs, onde, custo };
  };
  function atualizar() {
    const { cs, onde, custo } = estado();
    const ws = texto.split(/\s+/), secoes = []; let n = 0;
    texto.split('\n\n').forEach(x => { n += x.split(/\s+/).length; secoes.push(n); });
    limpar(folha);
    let par = h('p'); folha.append(par);
    ws.forEach((w, i) => {
      const em = cs.map(([x, y], k) => (x <= i && i < y ? k : -1)).filter(k => k >= 0);
      const resp = vaos.some(([a, b]) => a <= i && i < b);
      const ini = cs.findIndex(([x]) => x === i);
      if (ini >= 0) par.append(h('sup', { class: 'recorte-n' }, ini + 1));
      par.append(h('span', { class: `w pd-${em[0] % 4}${em.length > 1 ? ' dobra' : ''}${resp ? ' resp' : ''}` }, w), ' ');
      if (secoes.includes(i + 1) && i + 1 < ws.length) { par = h('p'); folha.append(par); }
    });
    limpar(lista).append(def.respostas.map((r, i) => h('li', { class: onde[i] >= 0 ? 'inteira' : 'partida' }, icone(onde[i] >= 0 ? 'certo' : 'errado'),
      h('span', {}, rico(r.pergunta, 'b'), ' ', onde[i] >= 0 ? L(`resposta inteira no pedaço ${onde[i] + 1}`, `whole answer in chunk ${onde[i] + 1}`) : L('resposta cortada ao meio', 'answer cut in half')))));
    limpar(conta).append(medidor(L(`Custo de mandar ${def.k} pedaços`, `Cost of sending ${def.k} chunks`), L(`${custo} palavras`, `${custo} words`), L(`até ${def.maximo} palavras`, `up to ${def.maximo} words`), custo / (def.maximo * 1.4), 1 / 1.4, custo <= def.maximo));
  }
  const sob = chaves(L('Sobreposição', 'Overlap'), def.sobras.map(x => x ? L(`${x} palavras`, `${x} words`) : L('nenhuma', 'none')), 0, i => { is = i; atualizar(); });
  const tam = chaves(L('Tamanho do pedaço', 'Chunk size'), def.tamanhos.map(x => x ? L(`${x} palavras`, `${x} words`) : L('por seção', 'by section')), 0, i => { it = i; sob.disabled = !def.tamanhos[i]; atualizar(); });
  sob.disabled = !def.tamanhos[0];
  const conf = conferirBtn(L('Indexar assim', 'Index it this way'), () => {
    if (feita) return;
    const { onde, custo } = estado();
    const partidas = onde.filter(x => x < 0).length;
    if (!partidas && custo <= def.maximo) { feita = true; tam.disabled = sob.disabled = true; aviso(ret, true, L('Cada resposta cabe inteira num pedaço, e o envio fica no orçamento.', 'Every answer fits whole in one chunk, and the send stays within budget.')); ctx.aoMeta(); return; }
    som('erro');
    aviso(ret, false, partidas ? L(`${partidas === 1 ? 'Uma resposta foi cortada' : `${partidas} respostas foram cortadas`} ao meio: a busca acharia só um pedaço dela. As palavras sublinhadas são as respostas.`, `${partidas === 1 ? 'One answer was cut' : `${partidas} answers were cut`} in half: search would find only part of it. The underlined words are the answers.`)
      : L('As respostas cabem, mas os pedaços são grandes demais: você pagaria por texto que não ajuda.', 'The answers fit, but the chunks are too big: you would pay for text that does not help.'));
    ctx.aoErro?.(`recorte:${def.tamanhos[it]}/${def.sobras[is]}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-recorte banc-duas' }, folha, h('div', { class: 'banc-lado' }, tam, sob, lista, conta)), conf, ret, pronta: () => feita };
}

// ---------- Aprovar: a cancela do vigia. Uma ação por vez, três carimbos ----------
const CARIMBOS = { liberar: ['certo', 'Liberar', 'Allow'], pedir: ['pessoa', 'Pedir um sim', 'Ask for a yes'], barrar: ['cadeado', 'Barrar', 'Block'] };
function aprovar(def, ctx) {
  const fila = def.acoes.map((_, i) => i); let feitas = 0, feita = false;
  const pilha = h('div', { class: 'cancela' }), livro = h('ol', { class: 'cancela-livro' });
  const cab = h('p', { class: 'cancela-cont', role: 'status' });
  function mostrar(foco) {
    cab.textContent = L(`${feitas} de ${def.acoes.length} ações decididas`, `${feitas} of ${def.acoes.length} actions decided`);
    if (!fila.length) { limpar(pilha); feita = true; ctx.aoMeta(); return; }
    const a = def.acoes[fila[0]];
    const volta = h('div', { class: 'cancela-volta', 'aria-live': 'polite' });
    const botoes = Object.entries(CARIMBOS).map(([id, [ic, pt, en]]) => h('button', { class: `carimbar c-${id}`, type: 'button', onclick: () => decidir(id) }, icone(ic), h('span', {}, L(pt, en))));
    const ficha = h('div', { class: 'pedido' }, h('p', { class: 'pedido-rot' }, L('O agente quer chamar', 'The agent wants to call')), h('p', { class: 'pedido-nome', tabindex: '-1' }, h('code', {}, tx(a.nome))),
      h('p', { class: 'pedido-args' }, h('code', {}, tx(a.args))), rico(a.contexto));
    const grupo = h('div', { class: 'carimbos-acoes', role: 'group', 'aria-label': L('Sua decisão', 'Your decision') }, botoes);
    limpar(pilha).append(ficha, grupo, volta);
    if (foco) ficha.querySelector('.pedido-nome').focus({ preventScroll: true });
    function decidir(id) {
      const ok = id === a.certa, i = fila.shift();
      botoes.forEach(b => { b.disabled = true; });
      ficha.append(h('span', { class: `selo-decisao c-${a.certa}` }, L(CARIMBOS[a.certa][1], CARIMBOS[a.certa][2])));
      if (ok) { feitas++; som('prensa'); livro.append(h('li', { class: `c-${id}` }, h('code', {}, tx(a.nome)), h('b', {}, L(CARIMBOS[id][1], CARIMBOS[id][2])))); }
      else { fila.push(i); som('erro'); ctx.aoErro?.(`aprovar:${i}:${id}`); }
      const seguir = h('button', { class: 'btn alt mini', type: 'button', onclick: () => mostrar(true) }, fila.length ? L('Próxima ação', 'Next action') : L('Fechar o turno', 'Close the shift'));
      volta.className = `cancela-volta ${ok ? 'ok' : 'nao'}`;
      limpar(volta).append(h('p', {}, h('b', {}, ok ? L('Decisão certa. ', 'Right call. ') : L(`O certo era: ${CARIMBOS[a.certa][1].toLowerCase()}. Ela volta no fim da fila. `, `The right call was: ${CARIMBOS[a.certa][2].toLowerCase()}. It comes back at the end of the queue. `)), rico(a.fb, 'span')), seguir);
      seguir.focus({ preventScroll: true });
    }
  }
  const el = h('div', { class: 'bancada-aprovar banc-duas' }, h('div', {}, h('div', { class: 'regra-posto' }, h('p', { class: 'medidor-rot' }, L('Regra do posto', 'Post rule')), rico(def.regra)), pilha),
    h('div', { class: 'banc-lado' }, cab, livro, ctx.ilustra?.()));
  mostrar();
  return { el, conf: null, ret: null, pronta: () => feita };
}

// ---------- Orçamento: custo, qualidade e espera ao mesmo tempo ----------
function orcamento(def, ctx) {
  const esc = def.controles.map(() => 0); let feita = false;
  const ret = areaRet(), painel = h('div', { class: 'medidores', role: 'status' });
  const conta = () => contaOrcamento(def, esc);
  const okC = r => r.custo <= def.custo_max, okQ = r => r.q >= def.qualidade_min, okS = r => r.s <= def.espera_max + 1e-9;
  function atualizar() {
    const r = conta();
    limpar(painel).append(
      medidor(L('Custo por mês', 'Cost per month'), L(`${f(r.custo)} créditos`, `${f(r.custo)} credits`), L(`até ${f(def.custo_max)}`, `up to ${f(def.custo_max)}`), r.custo / (def.custo_max * 2.2), 1 / 2.2, okC(r)),
      medidor(L('Qualidade na prova', 'Quality on the test set'), f(r.q), L(`pelo menos ${def.qualidade_min}`, `at least ${def.qualidade_min}`), r.q / 100, def.qualidade_min / 100, okQ(r)),
      medidor(L('Espera por resposta', 'Wait per answer'), `${f(r.s, 1)} s`, L(`até ${f(def.espera_max, 1)} s`, `up to ${f(def.espera_max, 1)} s`), r.s / (def.espera_max * 1.8), 1 / 1.8, okS(r)));
  }
  const cs = def.controles.map((c, k) => chaves(tx(c.rotulo), c.opcoes.map(o => tx(o.texto)), 0, i => { esc[k] = i; atualizar(); }));
  const conf = conferirBtn(L('Fechar este orçamento', 'Close this budget'), () => {
    if (feita) return;
    const r = conta();
    if (okC(r) && okQ(r) && okS(r)) { feita = true; cs.forEach(x => { x.disabled = true; }); aviso(ret, true, L('As três metas cumpridas juntas.', 'All three targets met together.')); ctx.aoMeta(); return; }
    som('erro');
    aviso(ret, false, !okQ(r) && !okC(r) ? L('Está caro e ainda acerta pouco. Comece pelo que se repete em toda chamada e troque uma escolha de cada vez, olhando as três barras.', 'It is expensive and still gets too little right. Start with what repeats on every call and change one choice at a time, watching all three bars.')
      : !okQ(r) ? L('A economia comeu a qualidade. Um corte barato que derruba acertos sai caro no atendimento.', 'The savings ate the quality. A cheap cut that drops correct answers gets expensive in support.')
      : !okC(r) ? L('Qualidade boa, conta alta. Veja o que se repete em toda chamada: é ali que o corte não dói.', 'Good quality, high bill. Look at what repeats on every call: that is where cutting does not hurt.')
        : L('Custo e qualidade no lugar, mas a pessoa espera demais. Procure a escolha que soma segundos sem somar acertos.', 'Cost and quality in place, but people wait too long. Look for the choice that adds seconds without adding correct answers.'));
    ctx.aoErro?.(`orcamento:${esc.join('')}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-orcamento banc-duas' }, h('div', { class: 'mesa-som' }, cs), h('div', { class: 'banc-lado' }, h('p', { class: 'medidor-rot' }, L(`${f(def.volume)} pedidos por mês`, `${f(def.volume)} requests per month`)), painel)), conf, ret, pronta: () => feita };
}

// ---------- Busca híbrida: quanto pesa o sentido, quanto pesa a palavra ----------
function hibrida(def, ctx) {
  let w = 0, feita = false;
  const ret = areaRet(), listas = h('div', { class: 'hib-consultas' }), painel = h('div', { role: 'status' });
  function atualizar() {
    limpar(listas).append(def.consultas.map(c => h('section', { class: 'hib-consulta' }, h('h2', {}, icone('lupa'), tx(c.texto)),
      h('ol', {}, ordemHibrida(c.docs, w).map((d, i) => h('li', { class: `${i < def.k ? 'no-topo' : 'fora'} ${d.relevante ? 'serve' : ''}` },
        h('span', { class: 'hib-nota' }, f(w * d.sentido + (1 - w) * d.palavras, 2)), h('span', { class: 'hib-doc' }, tx(d.texto), h('small', {}, L(`palavras\u00a0${f(d.palavras, 2)} · sentido\u00a0${f(d.sentido, 2)}`, `words\u00a0${f(d.palavras, 2)} · meaning\u00a0${f(d.sentido, 2)}`))),
        h('span', { class: 'hib-selo' }, d.relevante ? i < def.k ? L('serve, entrou', 'useful, in') : L('serve, ficou fora', 'useful, left out') : i < def.k ? L('não serve, entrou', 'not useful, in') : '')))))));
    const r = recallHibrida(def, w);
    limpar(painel).append(medidor(L(`Achados entre os ${def.k} primeiros`, `Found in the top ${def.k}`), pc(r), L(`pelo menos ${pc(def.recall_min)}`, `at least ${pc(def.recall_min)}`), r, def.recall_min, r >= def.recall_min - 1e-9));
  }
  const dz = deslizante(L('Peso do sentido', 'Weight of meaning'), { min: 0, max: 1, passo: 0.1, inicial: 0 }, v => L(`${pc(v)} sentido, ${pc(1 - v)} palavras`, `${pc(v)} meaning, ${pc(1 - v)} words`), v => { w = v; som('mover'); atualizar(); });
  const conf = conferirBtn(L('Ficar com este peso', 'Keep this weight'), () => {
    if (feita) return;
    if (recallHibrida(def, w) >= def.recall_min - 1e-9) { feita = true; dz.inp.disabled = true; aviso(ret, true, L('Código exato e frase solta, os dois achados com o mesmo peso.', 'Exact code and loose phrase, both found with the same weight.')); ctx.aoMeta(); return; }
    som('erro'); aviso(ret, false, w < .5 ? L('Só palavras não reconhecem quem fala de outro jeito. Dê mais peso ao sentido.', 'Words alone miss people who phrase it differently. Give meaning more weight.') : L('Só sentido confunde códigos quase iguais. Devolva um pouco de peso às palavras.', 'Meaning alone mixes up near-identical codes. Give some weight back to words.'));
    ctx.aoErro?.(`hibrida:${w}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-hibrida' }, h('div', { class: 'hib-topo' }, dz.el, painel), listas), conf, ret, pronta: () => feita };
}

// ---------- Limiar: mover o corte e ver acertos, enganos e custo mudarem ----------
function limiar(def, ctx) {
  let lim = def.inicial ?? 0.5, feita = false;
  const ret = areaRet(), meta = def.meta;
  const pos = tx(def.rotulos.positivo), neg = tx(def.rotulos.negativo);
  const custo = m => meta.custo ? m.fn * meta.custo.fn + m.fp * meta.custo.fp : null;
  const falta = m => meta.recall_min != null && m.recall < meta.recall_min - 1e-9 ? 'recall' : meta.precisao_min != null && m.precisao < meta.precisao_min - 1e-9 ? 'precisao' : meta.custo_max != null && custo(m) > meta.custo_max + 1e-9 ? 'custo' : null;
  const X = p => 24 + p * 592;
  const regua = s('svg', { viewBox: '0 0 640 230', class: 'regua', 'aria-hidden': 'true' });
  const matriz = h('table', { class: 'matriz' }), numeros = h('div', { class: 'medidores', role: 'status' });
  function atualizar() {
    const m = confusao(def.itens, lim), pilha = {};
    limpar(regua).append(s('rect', { class: 'regua-passa', x: X(lim), y: 14, width: 616 - X(lim), height: 176 }), s('line', { class: 'regua-chao', x1: 20, x2: 620, y1: 102, y2: 102.6 }),
      def.itens.map(([p, y]) => {
        const k = `${y}${Math.round(p * 22)}`, n = pilha[k] = (pilha[k] ?? -1) + 1, cy = y ? 82 - n * 24 : 124 + n * 24;
        return y ? s('circle', { class: `rg-pos ${p >= lim - 1e-9 ? '' : 'oco'}`, cx: X(p), cy, r: 9 }) : s('rect', { class: `rg-neg ${p >= lim - 1e-9 ? '' : 'oco'}`, x: X(p) - 8, y: cy - 8, width: 16, height: 16 });
      }),
      s('line', { class: 'regua-corte', x1: X(lim), x2: X(lim) + .6, y1: 8, y2: 196 }),
      [0, .25, .5, .75, 1].map(v => s('text', { x: X(v), y: 214, 'text-anchor': 'middle' }, f(v, 2))));
    limpar(matriz).append(h('caption', {}, L('Onde cada caso caiu', 'Where each case landed')),
      h('thead', {}, h('tr', {}, h('td'), h('th', { scope: 'col' }, L('passou', 'passed')), h('th', { scope: 'col' }, L('ficou', 'held back')))),
      h('tbody', {}, h('tr', {}, h('th', { scope: 'row' }, pos), h('td', { class: 'bom' }, m.vp), h('td', { class: 'ruim' }, m.fn)), h('tr', {}, h('th', { scope: 'row' }, neg), h('td', { class: 'ruim' }, m.fp), h('td', { class: 'bom' }, m.vn))));
    limpar(numeros).append(
      meta.recall_min != null ? medidor('Recall', pc(m.recall), L(`pelo menos ${pc(meta.recall_min)}`, `at least ${pc(meta.recall_min)}`), m.recall, meta.recall_min, m.recall >= meta.recall_min - 1e-9) : null,
      meta.precisao_min != null ? medidor(L('Precisão', 'Precision'), pc(m.precisao), L(`pelo menos ${pc(meta.precisao_min)}`, `at least ${pc(meta.precisao_min)}`), m.precisao, meta.precisao_min, m.precisao >= meta.precisao_min - 1e-9) : null,
      meta.custo ? medidor(L('Custo dos enganos', 'Cost of mistakes'), `${m.fn}×${meta.custo.fn} + ${m.fp}×${meta.custo.fp} = ${custo(m)}`, L(`até ${meta.custo_max}`, `up to ${meta.custo_max}`), custo(m) / (meta.custo_max * 3), 1 / 3, custo(m) <= meta.custo_max) : null);
  }
  const dz = deslizante(L('Corte', 'Cut-off'), { min: 0, max: 1, passo: def.passo, inicial: lim }, v => f(v, 2), v => { lim = v; som('mover'); atualizar(); });
  const conf = conferirBtn(L('Ficar com este corte', 'Keep this cut-off'), () => {
    if (feita) return;
    const m = confusao(def.itens, lim), q = falta(m);
    if (!q) { feita = true; dz.inp.disabled = true; aviso(ret, true, L(`Corte em ${f(lim, 2)}: meta cumprida.`, `Cut-off at ${f(lim, 2)}: goal met.`)); ctx.aoMeta(); return; }
    som('erro');
    aviso(ret, false, { recall: L(`Ficou de fora muito “${pos}”. Baixar o corte deixa mais casos passarem.`, `Too many “${pos}” cases were held back. Lowering the cut-off lets more through.`),
      precisao: L(`Passou muito “${neg}”. Subir o corte segura os casos duvidosos.`, `Too many “${neg}” cases got through. Raising the cut-off holds back the doubtful ones.`),
      custo: L(`Os enganos somam ${custo(m)}. Compare o preço de cada tipo de engano e procure o corte mais barato.`, `Mistakes add up to ${custo(m)}. Compare the price of each kind of mistake and look for the cheapest cut-off.`) }[q]);
    ctx.aoErro?.(`limiar:${lim}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-limiar banc-duas' }, h('div', {}, regua, h('p', { class: 'regua-eixo' }, tx(def.eixo)),
    h('ul', { class: 'regua-legenda' }, h('li', { class: 'lg-pos' }, pos), h('li', { class: 'lg-neg' }, neg), h('li', { class: 'lg-oco' }, L('vazado: ficou abaixo do corte', 'hollow: below the cut-off'))), dz.el), h('div', { class: 'banc-lado' }, numeros, matriz)), conf, ret, pronta: () => feita };
}

// ---------- Classificar ----------
function classificar(def, ctx) {
  const id = `cl${++serial}`;
  let feita = false;
  const linhas = def.itens.map((it, i) => {
    const nome = `${id}-${i}`;
    const fb = h('p', { class: 'cl-fb', 'aria-live': 'polite' });
    const fs = h('fieldset', { class: 'cl-item' },
      h('legend', {}, rico(it.texto, 'span')),
      h('div', { class: 'cl-opcoes' }, def.categorias.map(c => h('label', { class: 'cl-op' },
        h('input', { type: 'radio', name: nome, value: c.id, onchange: () => som('clique') }), h('span', {}, tx(c.texto))))),
      fb);
    return { it, fs, fb, nome };
  });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const conferir = h('button', { class: 'btn primario foco-btn', type: 'button', onclick: () => {
    let certas = 0, vazias = 0;
    linhas.forEach(({ it, fs, fb, nome }) => {
      const v = fs.querySelector(`input[name="${nome}"]:checked`)?.value;
      fs.classList.remove('certo', 'errado');
      fb.textContent = '';
      if (!v) { vazias++; return; }
      if (v === it.certa) { certas++; fs.classList.add('certo'); }
      else { fs.classList.add('errado'); fb.textContent = tx(it.fb) || L('Releia o caderno de palavras.', 'Reread the word notebook.'); }
    });
    const total = linhas.length;
    if (certas === total) {
      limpar(ret).append(h('p', { class: 'ok' }, L(`Todas as ${total} certas.`, `All ${total} correct.`)));
      if (!feita) { feita = true; ctx.aoMeta(); }
    } else {
      som('erro');
      const msg = vazias ? L(`${certas} de ${total} certas; faltam ${vazias} sem resposta.`, `${certas} of ${total} correct; ${vazias} still unanswered.`)
        : L(`${certas} de ${total} certas. As marcadas têm uma explicação embaixo.`, `${certas} of ${total} correct. The marked ones have an explanation underneath.`);
      limpar(ret).append(h('p', {}, msg));
      // quem confere no fim da lista vê o primeiro item que pede atenção
      (linhas.find(l => l.fs.classList.contains('errado')) || linhas.find(l => !l.fs.querySelector('input:checked'))).fs.scrollIntoView({ block: 'nearest' });
      ctx.aoErro?.(`classificar:${certas}/${total}`);
    }
  } }, t('conferir'));
  return { el: h('div', { class: 'bancada-classificar banc-duas' }, h('div', {}, h('p', { class: 'cl-ajuda' }, L('Marque uma opção em cada item.', 'Mark one option for each item.')), ...linhas.map(l => l.fs)), ctx.ilustra?.()), conf: conferir, ret, pronta: () => feita };
}

// Ordenar: pôr os passos na sequência certa, com os botões ↑ ↓ ou arrastando. def.cartoes vem na ordem CERTA.
function ordenar(def, ctx) {
  let ordem = [...(def.embaralho || def.cartoes.map((_, i) => i).reverse())];
  let feita = false;
  const lista = h('ol', { class: 'cartoes' });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const recuo = c => (c.recuo ? ` recuo-${c.recuo}` : '');

  function desenhar(focoIdx = null, focoDir = null) {
    limpar(lista).append(ordem.map((k, pos) => {
      const c = def.cartoes[k];
      const cima = h('button', { class: 'mover', type: 'button', 'aria-label': L(`Subir: ${tx(c.texto)}`, `Move up: ${tx(c.texto)}`), disabled: pos === 0 || feita ? true : null, onclick: () => trocar(pos, pos - 1, 'cima') }, '↑');
      const baixo = h('button', { class: 'mover', type: 'button', 'aria-label': L(`Descer: ${tx(c.texto)}`, `Move down: ${tx(c.texto)}`), disabled: pos === ordem.length - 1 || feita ? true : null, onclick: () => trocar(pos, pos + 1, 'baixo') }, '↓');
      const li = h('li', { class: `cartao-inst${recuo(c)}`, 'data-pos': pos, draggable: feita ? null : 'true' },
        h('span', { class: 'cartao-n', 'aria-hidden': 'true' }, pos + 1),
        h('span', { class: 'cartao-txt' }, rico(c.texto, 'span')),
        h('span', { class: 'cartao-mover' }, cima, baixo));
      arrastavel(li, pos);
      return li;
    }));
    if (focoIdx != null) lista.children[focoIdx]?.querySelector(focoDir === 'cima' ? '.mover' : '.mover:last-child')?.focus();
  }
  function trocar(a, b, dir) {
    if (b < 0 || b >= ordem.length) return;
    [ordem[a], ordem[b]] = [ordem[b], ordem[a]];
    som('mover');
    lista.querySelectorAll('.cartao-inst').forEach(x => x.classList.remove('certo', 'errado'));
    desenhar(b, dir === 'cima' && b === 0 ? 'baixo' : dir === 'baixo' && b === ordem.length - 1 ? 'cima' : dir);
    anunciar(L(`${tx(def.cartoes[ordem[b]].texto)}: agora na posição ${b + 1}.`, `${tx(def.cartoes[ordem[b]].texto)}: now in position ${b + 1}.`));
  }
  // arrastar (ponteiro): soltar sobre outro cartão troca de lugar
  let origem = null;
  function arrastavel(li, pos) {
    li.addEventListener('dragstart', e => { origem = pos; li.classList.add('arrastando'); e.dataTransfer?.setData('text/plain', String(pos)); });
    li.addEventListener('dragend', () => li.classList.remove('arrastando'));
    li.addEventListener('dragover', e => { e.preventDefault(); li.classList.add('alvo-drop'); });
    li.addEventListener('dragleave', () => li.classList.remove('alvo-drop'));
    li.addEventListener('drop', e => {
      e.preventDefault(); li.classList.remove('alvo-drop');
      if (origem == null || origem === pos) return;
      const [x] = ordem.splice(origem, 1);
      ordem.splice(pos, 0, x);
      origem = null; som('mover'); desenhar();
    });
  }
  const conferir = h('button', { class: 'btn primario foco-btn', type: 'button', onclick: () => {
    const els = [...lista.children];
    let primeiroErro = -1;
    ordem.forEach((k, pos) => {
      const ok = def.cartoes[pos] && tx(def.cartoes[k].texto) === tx(def.cartoes[pos].texto); // cartões iguais podem trocar entre si
      els[pos].classList.toggle('certo', ok); els[pos].classList.toggle('errado', !ok);
      if (!ok && primeiroErro < 0) primeiroErro = pos;
    });
    if (primeiroErro < 0) {
      limpar(ret).append(h('p', { class: 'ok' }, L('A sequência funciona do começo ao fim.', 'The sequence works from start to finish.')));
      if (!feita) { feita = true; desenhar(); executar(); }
    } else {
      som('erro');
      const k = ordem[primeiroErro];
      const certos = ordem.filter((x, p) => tx(def.cartoes[x].texto) === tx(def.cartoes[p].texto)).length;
      limpar(ret).append(h('p', {}, L(`${certos} de ${ordem.length} no lugar certo. O cartão ${primeiroErro + 1} ainda não:`, `${certos} of ${ordem.length} in the right place. Card ${primeiroErro + 1} is not yet:`)),
        def.cartoes[k].fb ? rico(def.cartoes[k].fb, 'p', { class: 'small' }) : null);
      ctx.aoErro?.(`ordenar:${certos}/${ordem.length}`);
    }
  } }, L('Conferir a ordem', 'Check the order'));
  // depois de acertar, "executa" a sequência: cada cartão acende por vez
  async function executar() {
    conferir.hidden = true;
    const els = [...lista.children];
    for (const el of els) { el.classList.add('rodando'); som('passo'); await espera(260); el.classList.remove('rodando'); el.classList.add('feito'); }
    ctx.aoMeta();
  }
  desenhar();
  return { el: h('div', { class: 'bancada-ordenar' },
    h('p', { class: 'dica-teclado small' }, L('Use ↑ e ↓ em cada cartão, ou arraste. Depois confira.', 'Use ↑ and ↓ on each card, or drag. Then check.')),
    h('div', { class: 'banc-duas' }, lista, ctx.ilustra?.())), conf: conferir, ret, pronta: () => feita };
}

const TIPOS = { tabela, rastro, contexto, recorte, aprovar, orcamento, hibrida, limiar, classificar, ordenar, ligar, andar, etapas, defeitos, percurso };
export const criarBancada = (def, ctx) => TIPOS[def.tipo](def, ctx);
