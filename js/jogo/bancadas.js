// Raccoon.ml: as bancadas (missões sem código). Cada uma devolve { el, conf, ret, pronta() }:
// - conf e ret: o botão de conferir e a explicação; a lição põe os dois na faixa de baixo, sempre à vista.
// - pronta(): a meta foi cumprida; ctx.aoMeta() é chamado na primeira vez; ctx.aoErro(detalhe) a cada tentativa errada.
// Nada exige arrastar: todo controle é botão, campo ou controle deslizante nativo, e toda prancha tem a tabela dos números.
import { t, tx, L, getLang } from './i18n.js';
import { h, anunciar, limpar, rico, tabelaDados } from './ui.js';
import { som } from './audio.js';
import { fmt, confusao, mae, acuraciaKnn, corteArvore, atribuir, mover } from './logica.js';
import { pranchaDados } from './prancha.js';

const f = (x, c = 0) => fmt(x, c, getLang());
const pc = x => `${f(x * 100, 0)}%`;
let serial = 0;
const espera = ms => new Promise(r => setTimeout(r, document.documentElement.classList.contains('sem-movimento') ? 0 : ms));
const aviso = (ret, ok, ...txt) => limpar(ret).append(txt.filter(Boolean).map(x => x instanceof Node ? x : rico(x, 'p', { class: ok ? 'ok' : null })));
const conferirBtn = (rotulo, fn) => h('button', { class: 'btn primario foco-btn', type: 'button', onclick: fn }, rotulo || t('conferir'));
// Controle deslizante com rótulo e valor à vista (o valor também vai para o leitor de tela pelo <output>)
function deslizante(rotulo, { min, max, passo, inicial }, formato, aoMudar) {
  const id = `dz${++serial}`;
  const inp = h('input', { id, type: 'range', min, max, step: passo, value: inicial });
  const out = h('output', { for: id });
  const mostra = () => { out.textContent = formato(Number(inp.value)); };
  inp.addEventListener('input', () => { mostra(); aoMudar(Number(inp.value)); });
  mostra();
  return { el: h('div', { class: 'deslizante' }, h('label', { for: id }, rotulo), inp, out), inp, mostra };
}
const placar = linhas => h('dl', { class: 'placar' }, linhas.map(([a, b, cl]) => h('div', { class: cl || null }, h('dt', {}, a), h('dd', {}, b))));

function tabela(def) { return { el: h('div', { class: 'bancada-tabela' }, tabelaDados(def)), pronta: () => true }; }

// Limiar de decisão: mover o limiar e ver a matriz de confusão, a precisão, o recall e o custo mudarem.
function limiar(def, ctx) {
  let lim = def.inicial ?? 0.5, feita = false;
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const pos = tx(def.rotulos?.pos) || L('positivo', 'positive'), neg = tx(def.rotulos?.neg) || L('negativo', 'negative');
  const meta = def.meta || {};
  const custo = m => meta.custo ? m.fn * meta.custo.fn + m.fp * meta.custo.fp : null;
  const passa = m => (meta.recall_min == null || m.recall >= meta.recall_min - 1e-9) && (meta.precisao_min == null || m.precisao >= meta.precisao_min - 1e-9) && (meta.custo_max == null || custo(m) <= meta.custo_max + 1e-9);
  // a régua: cada amostra é uma etiqueta na posição da sua probabilidade, e o limiar é o fio vertical
  const ordem = [...def.itens].sort((a, b) => a[0] - b[0]);
  const prancha = pranchaDados({ classe: 'prancha-limiar', semY: true, vazio: { pt: 'aro vazio: abaixo do limiar, previsto como ' + neg, en: 'hollow: below the threshold, predicted ' + neg }, janela: [0, 1, -0.6, 1.6], eixos: { x: { pt: 'probabilidade que o modelo deu', en: 'probability the model gave' }, y: { pt: 'classe real', en: 'true class' } }, classes: { 0: def.rotulos?.neg || { pt: 'negativo', en: 'negative' }, 1: def.rotulos?.pos || { pt: 'positivo', en: 'positive' } } });
  const matriz = h('table', { class: 'matriz' }), numeros = h('div', { role: 'status' });
  function atualizar() {
    const m = confusao(def.itens, lim);
    prancha.desenhar([{ tipo: 'pontos', x: ordem.map(i => i[0]), y: ordem.map((i, k) => i[1] + ((k % 3) - 1) * 0.18), c: ordem.map(i => String(i[1])), vazio: ordem.map(i => i[0] < lim - 1e-9) }, { tipo: 'corte', x: lim }]);
    limpar(matriz).append(h('caption', {}, L('Matriz de confusão', 'Confusion matrix')),
      h('thead', {}, h('tr', {}, h('td'), h('th', { scope: 'col' }, L(`previsto ${pos}`, `predicted ${pos}`)), h('th', { scope: 'col' }, L(`previsto ${neg}`, `predicted ${neg}`)))),
      h('tbody', {}, h('tr', {}, h('th', { scope: 'row' }, L(`é ${pos}`, `is ${pos}`)), h('td', { class: 'vp' }, m.vp), h('td', { class: 'fn' }, m.fn)),
        h('tr', {}, h('th', { scope: 'row' }, L(`é ${neg}`, `is ${neg}`)), h('td', { class: 'fp' }, m.fp), h('td', { class: 'vn' }, m.vn))));
    limpar(numeros).append(placar([[L('Precisão', 'Precision'), pc(m.precisao)], [L('Recall', 'Recall'), pc(m.recall)], [L('Acurácia', 'Accuracy'), pc(m.acuracia)],
      ...(meta.custo ? [[L('Custo dos erros', 'Cost of errors'), `${m.fn}×${meta.custo.fn} + ${m.fp}×${meta.custo.fp} = ${custo(m)}`, 'destaque']] : [])]));
  }
  const dz = deslizante(L('Limiar de decisão', 'Decision threshold'), { min: 0, max: 1, passo: def.passo || 0.05, inicial: lim }, v => f(v, 2), v => { lim = v; som('mover'); atualizar(); });
  const metaTxt = [meta.recall_min != null ? L(`recall de pelo menos ${pc(meta.recall_min)}`, `recall of at least ${pc(meta.recall_min)}`) : null,
    meta.precisao_min != null ? L(`precisão de pelo menos ${pc(meta.precisao_min)}`, `precision of at least ${pc(meta.precisao_min)}`) : null,
    meta.custo_max != null ? L(`custo total até ${meta.custo_max}`, `total cost up to ${meta.custo_max}`) : null].filter(Boolean).join(L(' e ', ' and '));
  const conf = conferirBtn(L('Ficar com este limiar', 'Keep this threshold'), () => {
    if (feita) return;
    const m = confusao(def.itens, lim);
    if (passa(m)) { feita = true; dz.inp.disabled = true; som('ok'); aviso(ret, true, L(`Limiar ${f(lim, 2)}: ${metaTxt}. Meta cumprida.`, `Threshold ${f(lim, 2)}: ${metaTxt}. Goal met.`)); ctx.aoMeta(); return; }
    som('erro');
    const dica = meta.recall_min != null && m.recall < meta.recall_min ? L('Ainda escapam positivos demais. Baixar o limiar pega mais deles (e alarma mais à toa).', 'Too many positives still slip through. Lowering the threshold catches more (and raises more false alarms).')
      : meta.precisao_min != null && m.precisao < meta.precisao_min ? L('Alarme falso demais. Subir o limiar deixa só os casos mais certos.', 'Too many false alarms. Raising the threshold keeps only the surest cases.')
        : L(`Custo ${custo(m)}: compare quanto custa cada falso negativo e cada falso positivo, e procure o limiar mais barato.`, `Cost ${custo(m)}: compare what each false negative and each false positive costs, and look for the cheapest threshold.`);
    aviso(ret, false, dica); ctx.aoErro?.(`limiar:${lim}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-limiar banc-duas' }, prancha.el, h('div', { class: 'banc-lado' }, h('p', { class: 'meta-banc' }, h('b', {}, L('Meta: ', 'Goal: ')), metaTxt), dz.el, matriz, numeros)), conf, ret, pronta: () => feita };
}

// Reta à mão: dois controles (inclinação e intercepto) e o erro médio na hora.
function reta(def, ctx) {
  let a = def.a.inicial, b = def.b.inicial, feita = false;
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' }), numeros = h('div', { role: 'status' });
  const xs = def.pontos.map(p => p[0]), x0 = Math.min(...xs), x1 = Math.max(...xs);
  const prancha = pranchaDados({ eixos: def.eixos });
  const atualizar = () => {
    prancha.desenhar([{ tipo: 'pontos', x: xs, y: def.pontos.map(p => p[1]), tinta: 'indigo', nome: L('medições', 'measurements') }, { tipo: 'linha', x: [x0, x1], y: [a * x0 + b, a * x1 + b], tinta: 'ambar', nome: L('sua reta', 'your line') }]);
    limpar(numeros).append(placar([[L('Reta', 'Line'), `y = ${f(a, 2)}·x ${b < 0 ? '−' : '+'} ${f(Math.abs(b), 1)}`], [L('Erro médio (MAE)', 'Mean error (MAE)'), f(mae(def.pontos, a, b), 2), 'destaque'], [L('Meta', 'Goal'), `≤ ${f(def.meta.mae_max, 2)}`]]));
  };
  const casas = p => Math.max(0, -Math.floor(Math.log10(p) + 1e-9));
  const da = deslizante(L('Inclinação (a)', 'Slope (a)'), def.a, v => f(v, casas(def.a.passo)), v => { a = v; som('mover'); atualizar(); });
  const db = deslizante(L('Intercepto (b)', 'Intercept (b)'), def.b, v => f(v, casas(def.b.passo)), v => { b = v; som('mover'); atualizar(); });
  const conf = conferirBtn(L('Fixar esta reta', 'Pin this line'), () => {
    if (feita) return;
    const e = mae(def.pontos, a, b);
    if (e <= def.meta.mae_max + 1e-9) { feita = true; da.inp.disabled = db.inp.disabled = true; som('ok'); aviso(ret, true, L(`Erro médio ${f(e, 2)}: a reta passa pelo meio da nuvem.`, `Mean error ${f(e, 2)}: the line runs through the middle of the cloud.`)); ctx.aoMeta(); return; }
    const acima = def.pontos.filter(([x, y]) => y > a * x + b).length;
    som('erro');
    aviso(ret, false, acima > def.pontos.length * 0.65 ? L('A maioria dos pontos ficou acima da reta: suba o intercepto ou incline mais.', 'Most points are above the line: raise the intercept or tilt it more.')
      : acima < def.pontos.length * 0.35 ? L('A maioria dos pontos ficou abaixo da reta: desça o intercepto ou incline menos.', 'Most points are below the line: lower the intercept or tilt it less.')
        : L('Metade acima, metade abaixo, mas ainda torta: ajuste a inclinação para acompanhar a subida dos pontos.', 'Half above, half below, but still off: adjust the slope to follow how the points rise.'));
    ctx.aoErro?.(`reta:${f(e, 1)}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-reta banc-duas' }, prancha.el, h('div', { class: 'banc-lado' }, da.el, db.el, numeros)), conf, ret, pronta: () => feita };
}

// k do kNN: os pontos de validação aparecem vazados; cada k mostra a acurácia de treino e de validação.
function vizinhos(def, ctx) {
  const id = `kv${++serial}`;
  let k = def.ks[0], feita = false;
  const vistos = new Set();
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' }), numeros = h('div', { role: 'status' });
  const prancha = pranchaDados({ eixos: def.eixos, classes: def.classes, vazio: { pt: 'aro vazio: ponto de validação', en: 'hollow: validation point' } });
  const linhaTab = h('tbody');
  const atualizar = () => {
    const tr = acuraciaKnn(def.treino, def.treino, k), va = acuraciaKnn(def.treino, def.val, k);
    vistos.add(k);
    prancha.desenhar([{ tipo: 'pontos', x: def.treino.map(p => p[0]), y: def.treino.map(p => p[1]), c: def.treino.map(p => p[2]) },
      { tipo: 'pontos', x: def.val.map(p => p[0]), y: def.val.map(p => p[1]), c: def.val.map(p => p[2]), vazio: def.val.map(() => true), nome: L('validação', 'validation') }]);
    limpar(numeros).append(placar([[L('Acurácia no treino', 'Training accuracy'), pc(tr)], [L('Acurácia na validação', 'Validation accuracy'), pc(va), 'destaque']]));
    limpar(linhaTab).append([...vistos].sort((p, q) => p - q).map(kk => h('tr', { class: kk === k ? 'atual' : null }, h('th', { scope: 'row' }, `k = ${kk}`), h('td', {}, pc(acuraciaKnn(def.treino, def.treino, kk))), h('td', {}, pc(acuraciaKnn(def.treino, def.val, kk))))));
  };
  const ks = h('fieldset', { class: 'ks' }, h('legend', {}, L('Quantos vizinhos votam (k)', 'How many neighbours vote (k)')),
    def.ks.map(v => h('label', { class: 'k-op' }, h('input', { type: 'radio', name: id, value: v, checked: v === k, onchange: () => { k = v; som('mover'); atualizar(); } }), h('span', {}, String(v)))));
  const conf = conferirBtn(L('Ficar com este k', 'Keep this k'), () => {
    if (feita) return;
    if (def.aceita.includes(k)) { feita = true; ks.querySelectorAll('input').forEach(i => { i.disabled = true; }); som('ok'); aviso(ret, true, L(`k = ${k} tem a melhor acurácia na validação, que é a nota que vale.`, `k = ${k} has the best validation accuracy, which is the score that counts.`)); ctx.aoMeta(); return; }
    som('erro');
    aviso(ret, false, k === 1 ? L('Com k = 1 o treino dá 100%: cada ponto é vizinho de si mesmo. Quem decide é a validação.', 'With k = 1 training is 100%: each point is its own neighbour. Validation decides.')
      : vistos.size < 3 ? L('Experimente outros k e compare a coluna da validação.', 'Try other values of k and compare the validation column.')
        : L('Há um k com validação melhor. Olhe a tabela: o treino engana.', 'There is a k with better validation. Look at the table: training fools you.'));
    ctx.aoErro?.(`k:${k}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-vizinhos banc-duas' }, prancha.el, h('div', { class: 'banc-lado' }, ks, numeros,
    h('table', { class: 'tab-dados tab-mini' }, h('caption', {}, L('Os k que você já testou', 'The k values you tried')), h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'k'), h('th', { scope: 'col' }, L('treino', 'train')), h('th', { scope: 'col' }, L('validação', 'validation')))), linhaTab))), conf, ret, pronta: () => feita };
}

// O primeiro corte de uma árvore: um fio que separa a régua em dois lados, cada lado vota na sua maioria.
function corte(def, ctx) {
  let c = def.inicial, feita = false;
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' }), numeros = h('div', { role: 'status' });
  const xs = def.pontos.map(p => p[0]);
  const prancha = pranchaDados({ classe: 'prancha-corte', semY: true, eixos: { x: def.eixo, y: { pt: ' ', en: ' ' } }, classes: def.classes, janela: [Math.min(...xs) - def.passo, Math.max(...xs) + def.passo, -1, 1] });
  const nome = v => (v == null ? '—' : tx(def.classes?.[v]) || v);
  const atualizar = () => {
    const r = corteArvore(def.pontos, c);
    prancha.desenhar([{ tipo: 'pontos', x: xs, y: def.pontos.map((p, i) => ((i * 7) % 5 - 2) * 0.16), c: def.pontos.map(p => p[1]) }, { tipo: 'corte', x: c }]);
    limpar(numeros).append(placar([[L(`À esquerda (< ${f(c, 1)})`, `Left (< ${f(c, 1)})`), L(`${r.esq.n} pontos → ${nome(r.esq.classe)}`, `${r.esq.n} points → ${nome(r.esq.classe)}`)],
      [L(`À direita (≥ ${f(c, 1)})`, `Right (≥ ${f(c, 1)})`), L(`${r.dir.n} pontos → ${nome(r.dir.classe)}`, `${r.dir.n} points → ${nome(r.dir.classe)}`)],
      [L('Erros', 'Errors'), String(r.erros), 'destaque'], [L('Gini ponderado', 'Weighted Gini'), f(r.gini, 3)]]));
  };
  const dz = deslizante(tx(def.eixo), { min: Math.min(...xs), max: Math.max(...xs) + def.passo, passo: def.passo, inicial: c }, v => f(v, 1), v => { c = v; som('mover'); atualizar(); });
  const conf = conferirBtn(L('Cortar aqui', 'Cut here'), () => {
    if (feita) return;
    const r = corteArvore(def.pontos, c);
    if (r.erros <= def.meta.erros_max) { feita = true; dz.inp.disabled = true; som('ok'); aviso(ret, true, L(`${r.erros} erro(s) e Gini ${f(r.gini, 3)}: os dois lados ficaram quase puros.`, `${r.erros} error(s) and Gini ${f(r.gini, 3)}: both sides are nearly pure.`)); ctx.aoMeta(); return; }
    som('erro'); aviso(ret, false, L(`${r.erros} erros. Procure o ponto da régua onde as cores mudam de lado; a meta é no máximo ${def.meta.erros_max}.`, `${r.erros} errors. Look for the spot where the colours switch; the goal is at most ${def.meta.erros_max}.`));
    ctx.aoErro?.(`corte:${c}`);
  });
  atualizar();
  return { el: h('div', { class: 'bancada-corte banc-duas' }, prancha.el, h('div', { class: 'banc-lado' }, dz.el, numeros)), conf, ret, pronta: () => feita };
}

// k-means à mão: atribuir cada ponto ao centro mais perto, mover os centros, repetir até nada mudar.
function centros(def, ctx) {
  let cs = def.centros.map(c => [...c]), grupos = null, fase = 'atribuir', rodada = 0, feita = false;
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' }), estado = h('p', { class: 'conta-viva', role: 'status' });
  const prancha = pranchaDados({ eixos: def.eixos });
  const desenhar = () => prancha.desenhar([{ tipo: 'pontos', x: def.pontos.map(p => p[0]), y: def.pontos.map(p => p[1]), c: grupos ? grupos.map(g => `G${g + 1}`) : null, tinta: 'tinta' }, { tipo: 'centros', x: cs.map(c => c[0]), y: cs.map(c => c[1]) }]);
  const btA = h('button', { class: 'btn alt', type: 'button', onclick: () => passo('atribuir') }, L('1. Atribuir ao centro mais perto', '1. Assign to the nearest centre'));
  const btM = h('button', { class: 'btn alt', type: 'button', onclick: () => passo('mover') }, L('2. Mover os centros para a média', '2. Move centres to the mean'));
  function passo(qual) {
    if (feita) return;
    if (qual !== fase) { som('erro'); aviso(ret, false, fase === 'atribuir' ? L('Primeiro cada ponto escolhe o centro mais perto; só depois o centro se move.', 'First each point picks the nearest centre; only then does the centre move.') : L('Os pontos já escolheram. Agora cada centro vai para a média do seu grupo.', 'The points have chosen. Now each centre moves to its group\'s mean.')); ctx.aoErro?.(`centros:${qual}`); return; }
    if (qual === 'atribuir') {
      const novos = atribuir(def.pontos, cs);
      const mudou = !grupos || novos.some((g, i) => g !== grupos[i]);
      grupos = novos; fase = 'mover'; som('mover'); desenhar();
      if (!mudou) { feita = true; btA.disabled = btM.disabled = true; estado.textContent = L(`Nenhum ponto trocou de grupo na rodada ${rodada}: o k-means parou.`, `No point changed group in round ${rodada}: k-means has converged.`); aviso(ret, true, L('Convergiu. Os centros agora são a média dos seus grupos, e cada ponto está com o centro mais perto.', 'Converged. Each centre is now its group\'s mean, and every point sits with its nearest centre.')); som('ok'); ctx.aoMeta(); return; }
      rodada++;
      estado.textContent = L(`Rodada ${rodada}: ${cs.map((_, i) => `G${i + 1} com ${grupos.filter(g => g === i).length}`).join(', ')} pontos.`, `Round ${rodada}: ${cs.map((_, i) => `G${i + 1} with ${grupos.filter(g => g === i).length}`).join(', ')} points.`);
    } else {
      cs = mover(def.pontos, grupos, cs); fase = 'atribuir'; som('passo'); desenhar();
      estado.textContent = L(`Centros movidos: ${cs.map(c => `(${f(c[0], 1)}; ${f(c[1], 1)})`).join(', ')}. Atribua de novo.`, `Centres moved: ${cs.map(c => `(${f(c[0], 1)}, ${f(c[1], 1)})`).join(', ')}. Assign again.`);
    }
    limpar(ret);
  }
  desenhar();
  estado.textContent = L(`${cs.length} centros sorteados. Comece atribuindo os pontos.`, `${cs.length} random centres. Start by assigning the points.`);
  return { el: h('div', { class: 'bancada-centros banc-duas' }, prancha.el, h('div', { class: 'banc-lado' }, h('div', { class: 'acoes-banc' }, btA, btM), estado)), ret, pronta: () => feita };
}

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
      ctx.aoErro?.(`classificar:${certas}/${total}`);
    }
  } }, t('conferir'));
  return { el: h('div', { class: 'bancada-classificar banc-duas' }, h('div', {}, h('p', { class: 'cl-ajuda' }, L('Marque uma opção em cada ficha.', 'Mark one option on each card.')), ...linhas.map(l => l.fs)), ctx.ilustra?.()), conf: conferir, ret, pronta: () => feita };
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

const TIPOS = { tabela, classificar, ordenar, limiar, reta, vizinhos, corte, centros };
export function criarBancada(def, ctx) {
  const fn = TIPOS[def.tipo];
  if (!fn) throw new Error('bancada desconhecida: ' + def.tipo);
  return fn(def, ctx);
}
