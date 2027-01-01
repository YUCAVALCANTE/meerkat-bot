// Meerkat.bot: a missão de código. O editor fica na folha; ao lado (no celular, embaixo) ficam o painel do turno, que
// mostra cada chamada ao modelo, busca, ferramenta, espera e falha que o código provocou, e a saída.
import { tx, L } from './i18n.js';
import { h, limpar, rico, icone, anunciar, bicho } from './ui.js';
import { criarEditor, trecho } from './editor.js';
import { painelTurno } from './painel.js';
import { rodar } from './python.js';
import { som } from './audio.js';

// Os erros do Python em linguagem de gente. O texto original continua embaixo, porque também é para aprender a ler.
function traduzErro(e) {
  const m = e.msg || '', nome = (m.match(/'([^']+)'/) || [])[1];
  const T = {
    NameError: () => m.includes("'___'") ? L('Ainda tem lacuna `___` no código. Preencha todas antes de rodar.', 'There is still a `___` blank in the code. Fill them all before running.')
      : L(`O nome \`${nome}\` não existe até aqui. Confira a escrita, ou se ele foi criado numa linha mais acima.`, `The name \`${nome}\` does not exist yet. Check the spelling, or whether it was created on an earlier line.`),
    SyntaxError: () => L('O Python não entendeu a escrita dessa linha. Procure parêntese, aspas, vírgula ou dois-pontos faltando.', 'Python could not read this line. Look for a missing bracket, quote, comma or colon.'),
    IndentationError: () => L('O recuo dessa linha não combina com o bloco. Dentro de `for`, `if` e `def` use quatro espaços.', 'The indent of this line does not match its block. Inside `for`, `if` and `def` use four spaces.'),
    KeyError: () => L(`Não existe a chave ${m}. Confira o nome exato no dicionário, ou use \`.get()\` quando ela puder faltar.`, `There is no key ${m}. Check the exact name in the dictionary, or use \`.get()\` when it may be missing.`),
    IndexError: () => L('A lista tem menos itens do que o código pediu. Ela pode estar vazia?', 'The list has fewer items than the code asked for. Could it be empty?'),
    AttributeError: () => L('Esse objeto não tem o método ou atributo pedido. Confira a escrita, e se ele não é `None`.', 'This object does not have that method or attribute. Check the spelling, and that it is not `None`.'),
    TypeError: () => /type function|'function'|function object/.test(m) ? L('Ficou uma função no lugar do resultado dela. Para chamar, ponha os parênteses com o que ela recebe, como em `funcao(valor)`.', 'There is a function where its result should be. To call it, add brackets with what it takes, as in `function(value)`.')
      : L('Os tipos não combinam: talvez um texto no lugar de um número, ou um argumento a mais ou a menos.', 'The types do not match: perhaps text where a number should be, or one argument too many or too few.'),
    ValueError: () => L('O valor chegou, mas não serve para essa conta ou conversão.', 'The value arrived, but it does not work for that operation or conversion.'),
    JSONDecodeError: () => L('O texto não é um JSON válido. Modelo também erra vírgula e aspas: valide antes de confiar.', 'The text is not valid JSON. Models also get commas and quotes wrong: validate before you trust it.'),
    ModuleNotFoundError: () => L(`A biblioteca \`${nome}\` não está disponível aqui. Esta missão se resolve com o que já foi importado.`, `The library \`${nome}\` is not available here. This mission can be solved with what is already imported.`),
    BadRequestError: () => L('O pedido foi recusado antes de chegar ao modelo (erro 400). Tentar de novo igual não adianta: leia o motivo e conserte o pedido.', 'The request was rejected before reaching the model (error 400). Retrying it unchanged will not help: read the reason and fix the request.'),
    RateLimitError: () => L('O modelo respondeu 429: pedidos demais. Esse erro passa; o código precisa esperar e tentar de novo.', 'The model answered 429: too many requests. This error passes; the code has to wait and retry.'),
    ServerError: () => L('O serviço está sobrecarregado (503). Esse erro passa; o código precisa esperar e tentar de novo.', 'The service is overloaded (503). This error passes; the code has to wait and retry.'),
    APITimeoutError: () => L('A resposta não chegou a tempo. O código precisa decidir: tentar de novo ou avisar a pessoa.', 'The answer did not arrive in time. The code has to decide: retry or tell the person.'),
    RuntimeError: () => m.includes('script ended') ? L('O código chamou o modelo mais vezes do que devia. Tem alguma repetição que não sabe parar?', 'The code called the model more times than it should. Is there a loop that does not know when to stop?') : L('O código parou com este aviso.', 'The code stopped with this message.'),
    ZeroDivisionError: () => L('Alguma conta dividiu por zero.', 'Something was divided by zero.'),
    Tempo: () => L('O código passou de 15 segundos e foi interrompido. Tem algum laço que não termina?', 'The code ran for over 15 seconds and was stopped. Is there a loop that never ends?'),
  };
  return (T[e.tipo] || (() => L('O Python parou com um erro.', 'Python stopped with an error.')))();
}

export function exercicioCodigo(c) {
  const { ex, corpo, lado, botao, principal } = c;
  const sol = tx(ex.solucao);
  const ed = criarEditor({ codigo: tx(ex.base), pecas: ex.pecas ? tx(ex.pecas) : [], aoMudar: () => { if (!c.feito()) principal.disabled = false; } });
  const vazia = () => h('p', { class: 'saida-vazia' }, L('Rode o código para ver a saída aqui.', 'Run the code to see its output here.'));
  const saida = h('div', { class: 'saida', role: 'region', 'aria-label': L('Resultado do código', 'Code output'), tabindex: '0' }, vazia());
  const painel = painelTurno();
  const progresso = h('p', { class: 'py-estado', role: 'status' });
  let tentativas = 0, ocupado = false;

  const pronto = ex.antes ? h('details', { class: 'ja-pronto' }, h('summary', {}, L('O que já está pronto', 'What is already there')), trecho(tx(ex.antes).trim())) : null;
  const ilus = c.ilustra();
  limpar(lado).append(h('div', { class: 'turno' }, ilus, painel.el, bicho(c.quem, 'turno-bicho'), h('div', { class: 'saida-bloco' }, h('p', { class: 'saida-rot' }, L('Saída', 'Output')), saida)));
  const refazer = h('button', { class: 'btn alt mini', type: 'button', onclick: () => { ed.valor = tx(ex.base); som('virar'); ed.area.focus(); } }, icone('volta'), L('Recomeçar', 'Reset'));
  corpo.append(h('div', { class: 'cod' }, pronto, ed.el, progresso));
  ed.el.querySelector('.ed-simbolos').append(refazer);
  principal.title = L('Ctrl + Enter também roda', 'Ctrl + Enter also runs');
  ed.area.addEventListener('focus', () => corpo.closest('.foco')?.classList.remove('rodou'));
  ed.area.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!principal.disabled) principal.click(); } });

  function mostrarSaida(r) {
    limpar(saida).append(r.saida ? h('pre', {}, r.saida.replace(/\n$/, '')) : r.erro ? null : h('p', { class: 'saida-vazia' }, L('O código rodou e não escreveu nada.', 'The code ran and printed nothing.')),
      r.erro ? h('div', { class: 'saida-erro' }, rico(traduzErro(r.erro)), r.erro.msg ? h('pre', {}, `${r.erro.linha ? `${L('linha', 'line')} ${r.erro.linha} · ` : ''}${r.erro.tipo}: ${r.erro.msg}`) : null) : null);
    painel.mostrar(r); ilus.hidden = !!r.eventos?.length;
    ed.area.scrollLeft = 0;
    // no celular as peças se recolhem e o resultado sobe para junto do código, que continua à vista
    corpo.closest('.foco').classList.add('rodou');
    const suave = document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth';
    if (matchMedia('(max-width: 900px)').matches) scrollTo({ top: Math.max(0, lado.getBoundingClientRect().top + scrollY - innerHeight * .34), behavior: suave });
    else scrollTo({ top: 0, behavior: suave });
  }
  function semPython() {
    // Sem rede ou navegador antigo: dá para seguir lendo a solução comentada e o resultado
    c.mostrarRetorno(false, L('O Python não abriu aqui', 'Python did not open here'), L('Pode ser a conexão. Tente de novo ou siga vendo a solução comentada; a lição conta do mesmo jeito.', 'It may be your connection. Try again, or go on by reading the explained solution; the lesson still counts.'),
      h('div', { class: 'acoes esq' }, h('button', { class: 'btn alt mini', type: 'button', onclick: () => { c.limparRetorno(); mostrarSolucao(); c.acertou(null); } }, L('Ver a solução e seguir', 'See the solution and go on'))));
  }
  const mostrarSolucao = () => { c.aoVerSolucao?.(); if (!corpo.querySelector('.solucao')) corpo.append(h('div', { class: 'solucao' }, h('p', { class: 'pista-rot' }, L('Solução comentada', 'Explained solution')), trecho(sol))); };

  async function executar() {
    if (ocupado || c.feito()) return;
    ocupado = true; principal.disabled = true; c.limparRetorno();
    corpo.closest('.foco')?.classList.add('trabalha'); // quem ajuda confere a folha enquanto o código roda
    progresso.textContent = L('Preparando o Python… na primeira vez, demora um pouco.', 'Getting Python ready… the first time takes a moment.');
    const r = await rodar({ antes: ex.antes ? tx(ex.antes) : '', codigo: ed.valor, verifica: tx(ex.verifica).map(v => v.teste) }, () => { progresso.textContent = L('Rodando…', 'Running…'); });
    ocupado = false;
    document.querySelector('.foco.trabalha')?.classList.remove('trabalha');
    if (!corpo.isConnected) return;
    progresso.textContent = '';
    principal.disabled = false;
    if (r.falha) { semPython(); return; }
    mostrarSaida(r);
    if (r.ok && r.verifica === -1) { som('ok'); if (ex.exporta) c.aoExportar?.({ codigo: ed.valor, saida: r.saida }); c.acertou(ex.certo); ed.area.readOnly = true; return; }
    tentativas++;
    const v = r.ok ? tx(ex.verifica)[r.verifica] : null;
    const fb = v ? v.fb : traduzErro(r.erro);
    c.errou(null, r.ok ? `teste${r.verifica}` : r.erro.tipo);
    c.mostrarRetorno(false, r.ok ? L('Rodou, mas ainda não responde', 'It ran, but does not answer yet') : L(`Parou${r.erro.linha ? ` na linha ${r.erro.linha}` : ''}`, `Stopped${r.erro.linha ? ` at line ${r.erro.linha}` : ''}`), fb,
      tentativas >= 3 && !corpo.querySelector('.solucao') ? h('div', { class: 'acoes esq' }, h('button', { class: 'btn alt mini', type: 'button', onclick: () => { mostrarSolucao(); corpo.querySelector('.solucao .trecho').focus(); } }, L('Ver a solução comentada', 'See the explained solution'))) : null);
    anunciar(L('Ainda não. A explicação está no rodapé.', 'Not yet. The explanation is at the bottom.'));
  }
  botao(L('Rodar o código', 'Run the code'), executar);
}
