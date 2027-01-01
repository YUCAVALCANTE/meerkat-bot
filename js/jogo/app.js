// Meerkat.bot: entrada do jogo. O endereço raiz abre o jogo: o cartaz da savana com o suricato de vigia no cupinzeiro
// e a oficina de serigrafia da colônia, com os dez mundos impressos e pendurados em quatro varais. Mundo ainda fechado
// é um cartaz de uma tinta só. Telas: #/, #/licao/<id>, #/revisao, #/caderno, #/colecao, #/diagnostico, #/certificado.
import { trilha, animarTrilha } from './caminho.js';
import { t, tx, L, setLang, getLang } from './i18n.js';
import { h, anunciar, limpar, rico, icone, bicho, cena, reagir } from './ui.js';
import * as E from './estado.js';
import { abrirLicao, nomeNivel } from './licao.js';
import { nivelPorXP, calibracao } from './logica.js';
import { folhetoRevisao, telaRevisao } from './revisao.js';
import { secaoConquistas, calcularConquistas } from './conquistas.js';
import { iniciarConta, botaoConta, usuario, telaDeConsulta } from './conta.js';
import { iniciarMetricas } from './metricas.js';
import { telaCertificado, cursoCompleto } from './certificado.js';
import { som, ligarSom, somLigado } from './audio.js';
import { vozDoBicho, ligarVoz, vozLigada } from './voz.js';

const raiz = document.getElementById('app');
const CHAVE_IDIOMA = 'code-fauna-idioma'; // a mesma da ementa e do hub: o idioma acompanha a pessoa
let C = null, encerrarTela = null;

async function carregarConteudo() {
  const base = new URL('../../conteudo/jogo/', import.meta.url);
  const pega = async u => { const r = await fetch(new URL(u, base)); if (!r.ok) throw new Error(u); return r.json(); };
  const j = await pega('mundos.json');
  const licoes = Object.fromEntries((await Promise.all(j.mundos.map(m => pega(`mundo-${m.numero}.json`)))).flat().map(l => [l.id, l]));
  const ordem = j.mundos.flatMap(m => [...m.licoes, m.desafio]);
  // base: as 60 lições e missões do certificado. As que entraram depois (nova) são um extra: não trancam o caminho nem tiram o curso concluído de ninguém
  return { mundos: j.mundos, licoes, ordem, base: ordem.filter(id => !licoes[id].nova) };
}

// clicar no suricato, em qualquer tela, faz ele falar
document.addEventListener('click', e => { if (e.target.closest?.('.capa-meerkat, .vivo-meerkat')) vozDoBicho(); });
function aplicarAjustes() {
  const a = E.estado().ajustes;
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.toggle('texto-maior', !!a.textoMaior);
  document.documentElement.classList.toggle('alto-contraste', !!a.contraste);
  const parado = a.animacoes === false || (a.animacoes == null && reduz);
  document.documentElement.classList.toggle('sem-movimento', parado);
  ligarSom(a.sons !== false);
  ligarVoz(a.somBicho ?? a.sons !== false); // quem já jogava sem som continua sem som
}

function idiomaInicial() {
  const url = new URLSearchParams(location.search).get('lang');
  if (url === 'pt' || url === 'en') return url;
  const a = E.estado().ajustes.idioma;
  if (a) return a;
  try { const v = localStorage.getItem(CHAVE_IDIOMA); if (v === 'pt' || v === 'en') return v; } catch { /* sem armazenamento */ }
  return /^pt/i.test(navigator.language || '') ? 'pt' : 'en';
}

function trocarIdioma(l) {
  setLang(l);
  E.ajustar('idioma', l);
  try { localStorage.setItem(CHAVE_IDIOMA, l); } catch { /* sem armazenamento */ }
  montarTopo();
  rota();
}

// ---------- estado derivado ----------
const feita = id => E.concluida(id);
const totalFeitas = () => C.ordem.filter(feita).length;
const nova = id => !!C.licoes[id].nova;
// Uma lição abre quando a anterior foi concluída (a primeira está sempre aberta). Lição nova por fazer não tranca a seguinte; o que já foi feito fica aberto.
const liberada = id => { const antes = C.ordem.slice(0, C.ordem.indexOf(id)).reverse().find(x => !nova(x)); return !antes || feita(antes) || feita(id); };
// Quem já tinha passado por uma lição nova segue em frente; ela aparece de novo quando o resto acaba
const passou = id => nova(id) && feita(mundoDe(id).desafio);
const proxima = () => C.ordem.find(id => !feita(id) && !passou(id)) || C.ordem.find(id => !feita(id)) || null;
const mundoDe = id => C.mundos.find(m => m.jogavel && (m.licoes.includes(id) || m.desafio === id));
const rotuloMundo = m => `${t('mundo', { n: m.numero })} · ${tx(m.titulo)}`;

// ---------- topo ----------
const algumSom = () => somLigado() || vozLigada(); // o botão do topo cala tudo; na roda dentada cada um tem o seu
const ICONE_SOM = on => icone(on ? 'som' : 'mudo');
function montarTopo() {
  const topo = document.getElementById('topo');
  const st = E.estado();
  const btnSom = h('button', { class: 'botao-icone som-bt', type: 'button', 'aria-pressed': String(algumSom()), 'aria-label': t('sons'), title: t('sons'), onclick: () => {
    const v = !algumSom(); ligarSom(v); ligarVoz(v); E.ajustar('sons', v); E.ajustar('somBicho', v); btnSom.setAttribute('aria-pressed', String(v)); limpar(btnSom).append(ICONE_SOM(v)); if (v) som('ok');
  } }, ICONE_SOM(algumSom()));
  limpar(topo).append(h('div', { class: 'envelope topo-linha' },
    h('a', { class: 'voltar-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '<'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
    h('a', { class: 'marca', href: '#/', 'aria-label': 'Meerkat.bot' }, h('img', { src: 'img/icone-192.png', alt: '', width: 36, height: 36, class: 'marca-icone' }), h('span', { class: 'marca-txt', 'aria-hidden': 'true' }, 'Meerkat', h('b', {}, '.bot'))),
    h('div', { class: 'controles' },
      h('span', { class: 'pilula xp-pil', title: 'XP' }, h('b', {}, String(st.xp || 0)), ' XP'),
      h('span', { class: 'pilula seq-pil', title: L('Dias seguidos', 'Day streak') }, icone('chama'),
        h('b', {}, String(E.sequencia())), h('span', { class: 'visualmente-oculto' }, L(' dias seguidos', ' day streak'))),
      btnSom,
      h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('ajustes'), title: t('ajustes'), onclick: abrirAjustes }, icone('ajustes')),
      botaoConta(),
      h('div', { class: 'idioma', role: 'group', 'aria-label': 'Idioma / Language' },
        ['pt', 'en'].map(l => h('button', { type: 'button', 'aria-pressed': String(getLang() === l), onclick: () => trocarIdioma(l) }, l.toUpperCase()))))));
}

function abrirAjustes() {
  const a = E.estado().ajustes;
  const voltar = document.activeElement;
  const caixa = (rotulo, valor, aoMudar) => h('label', { class: 'ajuste' },
    h('input', { type: 'checkbox', checked: valor, onchange: e => { aoMudar(e.target.checked); aplicarAjustes(); montarTopo(); } }), h('span', {}, rotulo));
  let confirmar = false;
  const apagar = h('button', { class: 'btn perigo mini', type: 'button', onclick: () => {
    if (!confirmar) { confirmar = true; apagar.textContent = t('apagarQ'); return; }
    E.limparProgresso(usuario()?.id); anunciar(t('apagado')); fechar(); montarTopo(); rota();
  } }, usuario() ? L('Apagar meu progresso neste aparelho e na conta', 'Delete my progress on this device and in the account') : t('apagarProgresso'));
  const fechar = () => { dlg.close(); dlg.remove(); if (voltar?.isConnected) voltar.focus?.(); };
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('fechar'), onclick: () => fechar() }, icone('errado'))),
    caixa(L('Sons do jogo', 'Game sounds'), somLigado(), v => { E.ajustar('somBicho', vozLigada()); E.ajustar('sons', v); }),
    caixa(L('Som do bicho', 'Animal sounds'), vozLigada(), v => { E.ajustar('somBicho', v); ligarVoz(v); vozDoBicho(); }),
    caixa(t('textoMaior'), !!a.textoMaior, v => E.ajustar('textoMaior', v)),
    caixa(t('contraste'), !!a.contraste, v => E.ajustar('contraste', v)),
    caixa(t('animacoes'), !document.documentElement.classList.contains('sem-movimento'), v => E.ajustar('animacoes', v)),
    caixa(L('Métricas anônimas', 'Anonymous metrics'), a.metricas !== false, v => E.ajustar('metricas', v)),
    h('p', { class: 'small aj-nota' }, L('Contam, sem nome nem conta, em que passo as pessoas param e que erro mais confunde, para melhorar as lições. Nada do que você digita é enviado. Com “Não rastrear” ligado no navegador, nada sai.', 'They count, with no name or account, where people stop and which mistake confuses most, to improve the lessons. Nothing you type is sent. With “Do Not Track” on in your browser, nothing is sent.')),
    h('hr'), apagar);
  dlg.addEventListener('cancel', e => { e.preventDefault(); fechar(); });
  document.body.append(dlg);
  dlg.showModal();
}

// ---------- o cartaz de abertura e os varais ----------
const idsMundo = m => [...m.licoes, m.desafio];
const completo = m => idsMundo(m).every(id => feita(id) || nova(id));
const ATOS = [
  { pt: 'Primeira vigia', en: 'First watch', dpt: 'O pedido, a chamada e a instrução.', den: 'The request, the call and the instruction.' },
  { pt: 'Dentro da toca', en: 'Inside the burrow', dpt: 'Conversa, sentido e resposta com fonte.', den: 'Conversation, meaning and answers with sources.' },
  { pt: 'Fora da toca', en: 'Out of the burrow', dpt: 'Ferramentas e agentes com permissão medida.', den: 'Tools and agents with measured permission.' },
  { pt: 'Vigia da noite', en: 'Night watch', dpt: 'Provar, atacar, medir e entregar.', den: 'Test, attack, measure and deliver.' }];

function telaInicio() {
  const st = E.estado();
  const prox = proxima();
  const def = prox ? C.licoes[prox] : null;
  const m = prox ? mundoDe(prox) : null;
  const nv = nivelPorXP(st.xp || 0);
  const feitas = totalFeitas();
  const comecou = feitas > 0 || Object.values(st.licoes).some(l => l.passo > 0);
  const conq = calcularConquistas(C, st);
  const guia = bicho('meerkat', 'capa-meerkat');
  guia.addEventListener('pointerenter', () => reagir(guia, 'feliz'));
  guia.addEventListener('click', () => { reagir(guia, 'festa'); });

  const capa = h('section', { class: 'capa', 'aria-labelledby': 'jr-t' },
    h('div', { class: 'capa-arte', 'aria-hidden': 'true' },
      h('picture', {}, h('source', { media: '(max-width: 860px)', srcset: 'img/cenas/capa-cel.webp' }), h('img', { src: 'img/cenas/capa.webp', alt: '', width: 1440, height: 860, decoding: 'async', fetchpriority: 'high' })),
      h('div', { class: 'capa-guia' }, guia)),
    h('div', { class: 'capa-txt' },
      h('p', { class: 'capa-nome', 'aria-hidden': 'true' }, 'Meerkat', h('b', {}, '.bot')),
      h('p', { class: 'capa-sub' }, comecou ? L('O modelo sugere, o código decide, a gente vigia.', 'The model suggests, the code decides, we keep watch.') : L('Aplicações com IA, busca e agentes, em Python. Dez mundos para montar um assistente que mostra a fonte, pede licença e sabe dizer “não sei”.', 'AI applications, search and agents, in Python. Ten worlds to build an assistant that shows its source, asks permission and knows how to say “I don\'t know”.')),
      h('div', { class: 'bilhete' },
        h('p', { class: 'bilhete-n' }, def ? `${t('mundo', { n: m.numero })} · ${def.tipo === 'desafio' ? L('Missão', 'Mission') : L('Lição', 'Lesson')} · ${def.minutos} min` : L('Os dez mundos concluídos', 'All ten worlds complete')),
        h('h2', { id: 'jr-t' }, def ? tx(def.titulo) : L('A colônia inteira está de pé!', 'The whole colony is standing!')),
        def ? h('a', { class: 'btn primario grande', href: `#/licao/${prox}` }, comecou ? L('Continuar a vigia', 'Continue the watch') : L('Começar a vigia', 'Start the watch'))
          : h('a', { class: 'btn primario grande', href: '#/certificado' }, L('Ver o certificado', 'See the certificate'))),
      h('div', { class: 'capa-nivel' },
        h('div', { class: 'barra-xp', role: 'progressbar', 'aria-label': L('XP até o próximo nível', 'XP to next level'), 'aria-valuemin': '0', 'aria-valuemax': String(nv.faixa), 'aria-valuenow': String(nv.dentro) }, h('i', { style: `width:${Math.round((nv.dentro / nv.faixa) * 100)}%` })),
        h('p', {}, h('b', {}, L(`Nível ${nv.nivel}`, `Level ${nv.nivel}`)), ` · ${nomeNivel(nv.nivel)} · `, L(`${feitas} de ${C.ordem.length} feitas`, `${feitas} of ${C.ordem.length} done`)))));

  const aviso = (ic, titulo, txt, href, acao, k) => h('section', { class: `folheto folheto-${k}` }, icone(ic, 'fo-ic'), h('h2', {}, titulo), h('div', { class: 'fo-corpo' }, h('p', {}, txt), h('a', { class: 'seta-link', href }, acao)));
  const nConq = conq.filter(c => c.ganha).length;
  const quadro = h('div', { class: 'tiras' }, [
    folhetoRevisao(C),
    aviso('livro', L('Caderno', 'Notebook'), L('As palavras e as regras das lições que você já fez.', 'The words and rules from the lessons you have done.'), '#/caderno', L('Abrir o caderno', 'Open the notebook'), 2),
    aviso('medalha', L('Coleção', 'Collection'), L(`${nConq} de ${conq.length} carimbos ganhos.`, `${nConq} of ${conq.length} stamps earned.`), '#/colecao', L('Ver os carimbos', 'See the stamps'), 3),
    aviso('bandeira', L('Já sei um pouco', 'I know a bit'), L('Responda algumas perguntas e comece mais adiante.', 'Answer a few questions and start further on.'), '#/diagnostico', L('Fazer o diagnóstico', 'Take the placement test'), 4)]);

  const varais = ATOS.map((a, k) => {
    const ms = C.mundos.filter(x => (x.ato || 1) === k + 1);
    return h('section', { class: `varal varal-${k + 1} de-${ms.length}`, 'aria-labelledby': `ato-${k + 1}` },
      h('header', { class: 'varal-cab' }, h('h2', { id: `ato-${k + 1}` }, L(a.pt, a.en)), h('p', {}, L(a.dpt, a.den))),
      h('ol', { class: 'cartazes' }, ms.map(x => cartaz(x, prox)),
        ms.length < 3 ? h('li', { class: 'varal-bicho', 'aria-hidden': 'true' }, k === 2 ? h('img', { src: 'img/bichos/andando.webp', alt: '', width: 310, height: 210, loading: 'lazy' }) : bicho('ocre')) : null));
  });

  limpar(raiz).append(
    h('h1', { class: 'visualmente-oculto', tabindex: '-1' }, L('Meerkat.bot: aplicações com IA, RAG e agentes em Python', 'Meerkat.bot: AI applications, RAG and agents in Python')),
    capa,
    cursoCompleto(C) ? h('a', { class: 'faixa-cert', href: '#/certificado' }, icone('estrela'), L('Você concluiu os dez mundos. Ver e emitir o certificado', 'You completed all ten worlds. View and issue the certificate')) : null,
    quadro,
    h('div', { class: 'oficina' }, varais),
    rodape());
  animarTrilha(raiz);
}

// Um mundo é um cartaz recém-impresso, preso no varal: a cena, o título e as lições como carimbos na barra do papel
function cartaz(m, prox) {
  const ids = idsMundo(m), n = ids.filter(feita).length;
  const aberta = ids.some(liberada), aqui = ids.includes(prox), fim = completo(m);
  const nn = m.numero, rot = v => v ? L('Fechar as lições', 'Hide the lessons') : L('Ver as lições', 'Show the lessons');
  const lista = h('ol', { class: 'marcos', id: `marcos-${nn}` }, ids.map(id => marco(id, id === prox)));
  const li = h('li', { class: `cartaz tom-${m.lugar} ${aberta ? 'aberto' : 'fechado'} ${aqui ? 'aqui expandido' : ''} ${fim ? 'completo' : ''}`, 'data-mundo': nn },
    aberta || fim ? trilha(n / ids.length, aqui) : null,
    h('span', { class: 'corda', 'aria-hidden': 'true' }), h('span', { class: 'prendedor', 'aria-hidden': 'true' }), h('span', { class: 'prendedor pr-d', 'aria-hidden': 'true' }),
    h('div', { class: 'cartaz-arte' }, cena(m.lugar)), fim ? h('span', { class: 'carimbo-mini', 'aria-hidden': 'true' }, L('impresso', 'printed')) : null,
    h('div', { class: 'cartaz-pe' }, h('div', {},
      h('span', { class: 'cartaz-n', 'aria-hidden': 'true' }, nn),
      h('h3', {}, h('span', { class: 'cartaz-m' }, t('mundo', { n: nn }), ` · ${n}/${ids.length}`), tx(m.titulo)),
      h('p', { class: 'cartaz-txt' }, tx(m.abertura)),
      h('button', { type: 'button', class: 'btn alt mini so-m-bt', 'aria-expanded': String(aqui), 'aria-controls': `marcos-${nn}`, onclick: e => { const v = li.classList.toggle('expandido'); e.currentTarget.setAttribute('aria-expanded', String(v)); e.currentTarget.textContent = rot(v); } }, rot(aqui))),
      lista));
  return li;
}

function marco(id, atual) {
  const def = C.licoes[id];
  const ok = feita(id), livre = liberada(id), missao = def.tipo === 'desafio';
  const estado = ok ? L('Feita', 'Done') : passou(id) ? L('Nova', 'New') : atual ? L('Próxima', 'Next up') : livre ? L('Aberta', 'Open') : L('Fechada', 'Locked');
  const corpo = [h('span', { class: 'marco-pino', 'aria-hidden': 'true' }, icone(ok ? 'certo' : !livre ? 'cadeado' : missao ? 'bandeira' : 'rodar')),
    h('span', { class: 'marco-tira' }, h('b', {}, tx(def.titulo)), h('span', { class: 'marco-estado' }, missao ? L('Missão · ', 'Mission · ') : '', estado))];
  return h('li', { class: `marco ${ok ? 'feito' : ''} ${atual ? 'atual' : ''} ${livre ? '' : 'trancado'} ${missao ? 'missao' : ''}` },
    livre ? h('a', { href: `#/licao/${id}`, 'aria-current': atual ? 'step' : null }, ...corpo) : h('span', { class: 'marco-corpo' }, ...corpo));
}

function rodape() {
  return h('footer', { class: 'rodape-jogo' }, h('div', { class: 'envelope' },
    h('p', {}, L('Meerkat.bot faz parte da Code Fauna: jogos gratuitos e open source para aprender tecnologia.', 'Meerkat.bot is part of Code Fauna: free, open-source games to learn technology.')),
    h('p', { class: 'rodape-links' },
      h('a', { href: 'ementa/' }, L('Ementa completa', 'Full syllabus')), ' · ',
      h('a', { href: 'aulas/' }, L('Aulas abertas', 'Free lessons')), ' · ',
      h('a', { href: '/code-fauna/privacidade/' + L('', '#en') }, L('Privacidade', 'Privacy')), ' · ',
      h('a', { href: '/code-fauna/termos/' + L('', '#en') }, L('Termos de uso', 'Terms of use')), ' · ',
      h('a', { href: 'https://github.com/YUCAVALCANTE/meerkat-bot' }, 'GitHub'), ' · ',
      h('a', { href: 'https://github.com/YUCAVALCANTE/meerkat-bot#o-modelo-simulado' }, L('O modelo simulado', 'The simulated model')), ' · ',
      h('button', { type: 'button', class: 'como-link', onclick: abrirAjustes }, L('Apagar progresso', 'Delete progress'))),
    h('p', { class: 'small' }, L('A colônia, as lojas e os documentos das lições são inventados. O modelo é simulado e roda no seu navegador: nada é enviado a nenhuma IA, e não existe chave para comprar.', 'The colony, the shops and the documents in the lessons are invented. The model is simulated and runs in your browser: nothing is sent to any AI, and there is no key to buy.'))));
}

// cabeçalho das páginas de dentro: título impresso e um bicho da colônia ao lado
function cabPagina(quem, titulo, lead) {
  return h('header', { class: 'pag-cab' },
    h('div', { class: 'pag-txt' }, h('a', { class: 'voltar', href: '#/' }, '← ', t('voltarMapa')), h('h1', { tabindex: '-1' }, titulo), lead ? h('p', { class: 'lead' }, lead) : null),
    h('div', { class: `pag-bicho pag-${quem}`, 'aria-hidden': 'true' }, bicho(quem)));
}

// ---------- caderno de conceitos ----------
function telaCaderno() {
  const st = E.estado();
  const cal = calibracao(st.previsoes || []);
  const nomes = [t('certeza1'), t('certeza2'), t('certeza3')];
  const blocos = C.mundos.filter(m => m.jogavel).map(m => {
    const ids = [...m.licoes, m.desafio];
    const termos = ids.filter(feita).flatMap(id => (C.licoes[id].cartoes || []).filter(c => c.termo).map(c => c.termo));
    const regras = ids.filter(feita).map(id => C.licoes[id].diario).filter(Boolean);
    return h('section', { class: `caderno-mundo tom-${m.lugar}` }, cena(m.lugar),
      h('h2', {}, rotuloMundo(m)),
      termos.length ? h('dl', { class: 'termos' }, termos.flatMap(tm => [h('dt', {}, tx(tm.termo)), h('dd', {}, tx(tm.def))]))
        : h('p', { class: 'vazio-txt' }, L('Página em branco: conclua uma lição deste mundo para as palavras aparecerem aqui.', 'Blank page: complete a lesson in this world for its words to show up here.')),
      regras.length ? h('ul', { class: 'regras' }, regras.map(r => rico(r, 'li'))) : null);
  });
  limpar(raiz).append(h('article', { class: 'pagina envelope' },
    cabPagina('ocre', L('Caderno de conceitos', 'Concept notebook'), L('As palavras e as regras de cada lição concluída, para consultar quando quiser.', 'The words and rules from each completed lesson, to look up whenever you like.')),
    ...blocos,
    h('section', { class: 'cartao calibracao', 'aria-labelledby': 'cal-t' },
      h('h2', { id: 'cal-t' }, L('Suas previsões', 'Your predictions')),
      cal.total ? h('table', { class: 'tab-dados tab-mini' },
        h('caption', {}, L('Acertos por grau de certeza', 'Hits by level of confidence')),
        h('thead', {}, h('tr', {}, [L('Certeza', 'Confidence'), L('Previsões', 'Predictions'), L('Certas', 'Right')].map(c => h('th', { scope: 'col' }, c)))),
        h('tbody', {}, cal.niveis.map((n, k) => h('tr', {}, h('th', { scope: 'row' }, nomes[k]), h('td', { class: 'num' }, n.total), h('td', { class: 'num' }, n.certas)))))
        : h('p', { class: 'vazio-txt' }, L('Em algumas bancadas você faz uma previsão. Aqui aparece o quanto a sua certeza combina com os acertos.', 'At some benches you make a prediction. This is where you see how well your confidence matches your hits.')),
      cal.surpresas ? h('p', { class: 'small' }, L(`Surpresas que ensinaram (tinha certeza e não era): ${cal.surpresas}.`, `Surprises that taught you (sure, but it wasn't so): ${cal.surpresas}.`)) : null)));
}

function telaColecao() {
  limpar(raiz).append(h('article', { class: 'pagina envelope' },
    cabPagina('meerkat', L('Coleção', 'Collection'), L('Um carimbo por mundo impresso, e alguns pelo jeito de estudar.', 'One stamp per printed world, and a few for the way you study.')),
    secaoConquistas(C, E.estado())));
}

// ---------- diagnóstico "Já sei um pouco" ----------
// Escolha até onde pular: duas perguntas de cada mundo anterior. Acertando 3 de cada 4, os mundos anteriores ficam concluídos.
function telaDiagnostico(alvo) {
  const jog = C.mundos.filter(m => m.jogavel);
  const k = jog.findIndex(m => m.numero === alvo);
  if (k <= 0) {
    limpar(raiz).append(h('article', { class: 'pagina envelope' },
      cabPagina('tico', L('Já sei um pouco', 'I know a bit'), L('Se você já monta aplicações com modelos, pode pular mundos. Responda duas perguntas de cada mundo anterior; acertando 3 de cada 4, eles ficam concluídos e você começa direto no mundo escolhido.', 'If you already build applications with models, you can skip worlds. Answer two questions from each earlier world; get 3 out of every 4 right and they are marked complete, so you start straight in the chosen world.')),
      h('ul', { class: 'diag-lista' }, jog.slice(1).map(m => h('li', {}, h('a', { class: `diag-op tom-${m.lugar}`, href: `#/diagnostico/${m.numero}` }, cena(m.lugar),
        h('span', { class: 'diag-txt' }, h('span', { class: 'diag-n' }, t('mundo', { n: m.numero })), h('b', {}, tx(m.titulo)), h('span', { class: 'diag-perg' }, L(`começar aqui · ${(jog.indexOf(m)) * 2} perguntas`, `start here · ${jog.indexOf(m) * 2} questions`))))))),
      h('p', { class: 'small' }, L('Errou? Sem problema: nada se perde, e você começa do Mundo 01 com tudo liberado em ordem.', 'Missed some? No problem: nothing is lost, and you start from World 01 in order.'))));
    return null;
  }
  const exs = jog.slice(0, k).flatMap(m => m.licoes.slice(0, 2).map(id => {
    const d = C.licoes[id];
    const ex = (d.exercicios || []).find(e => ['escolha', 'numero'].includes(e.tipo));
    return ex ? { ...ex, _origem: d.titulo, quem: ex.quem || d.quem, pistas: [] } : null;
  })).filter(Boolean);
  let certas = 0;
  return abrirLicao({ id: 'diagnostico', tipo: 'revisao', titulo: { pt: 'Diagnóstico', en: 'Placement test' }, exercicios: exs }, raiz, {
    C, lugar: 'm09', mundo: L('Diagnóstico', 'Placement test'), aoSair: () => { location.hash = '#/'; },
    revisao: {
      aoResponder: (ex, ok) => { if (ok) certas++; },
      aoFim: ({ palco, botao }) => {
        const passou = certas >= Math.ceil(exs.length * 0.75);
        if (passou) {
          const ids = jog.slice(0, k).flatMap(m => [...m.licoes, m.desafio]);
          E.liberarPorDiagnostico(ids, alvo);
          E.ganharXP(10);
        }
        limpar(palco).append(h('section', { class: 'fim-licao' },
          h('p', { class: 'kicker' }, L('Diagnóstico', 'Placement test')),
          h('h2', { tabindex: '-1' }, L(`Você acertou ${certas} de ${exs.length}`, `You got ${certas} of ${exs.length}`)),
          h('p', {}, passou ? L(`Mundos anteriores concluídos. Você começa no Mundo ${alvo}. Se quiser, as lições puladas continuam abertas para rever.`, `Earlier worlds marked complete. You start at World ${alvo}. The skipped lessons stay open if you want to revisit them.`)
            : L('Ainda não deu para pular, e tudo bem: começar do Mundo 01 vai ser rápido para você. As primeiras lições levam poucos minutos.', 'Not enough to skip yet, and that is fine: starting from World 01 will be quick for you. The first lessons take just a few minutes.'))));
        palco.querySelector('h2').focus();
        som(passou ? 'fim' : 'passo');
        botao(passou ? L('Ir para a colônia', 'Go to the colony') : L('Começar do Mundo 01', 'Start from World 01'), () => { location.hash = passou ? '#/' : `#/licao/${C.ordem[0]}`; });
      },
    },
  });
}

// ---------- rotas ----------
function rota() {
  encerrarTela?.(); encerrarTela = null;
  document.body.classList.remove('em-foco');
  const [, tela, id] = (location.hash || '').match(/^#\/([\w-]+)(?:\/([\w-]+))?/) || [];
  document.title = t('titulo');
  const voltar = () => { location.hash = '#/'; };
  if (tela === 'licao' && C.licoes[id]) {
    if (!liberada(id)) { location.replace('#/'); return; }
    const def = C.licoes[id], m = mundoDe(id);
    const prox = C.ordem.slice(C.ordem.indexOf(id) + 1).find(x => !nova(id) || !feita(x)); // da lição nova, quem já fez o resto do mundo vai para a próxima por fazer
    document.title = `${tx(def.titulo)} · Meerkat.bot`;
    encerrarTela = abrirLicao(def, raiz, { C, refazer: rota, certificado: () => cursoCompleto(C), lugar: m.lugar, aoSair: () => { montarTopo(); voltar(); }, proxima: prox ? () => { montarTopo(); location.hash = `#/licao/${prox}`; } : null });
  } else if (tela === 'revisao') {
    document.title = `${L('Revisão', 'Review')} · Meerkat.bot`;
    encerrarTela = telaRevisao(C, raiz, { aoSair: () => { montarTopo(); voltar(); } });
  } else if (tela === 'diagnostico') {
    document.title = `${L('Diagnóstico', 'Placement test')} · Meerkat.bot`;
    encerrarTela = telaDiagnostico(id);
  } else if (tela === 'caderno') {
    document.title = `${L('Caderno de conceitos', 'Concept notebook')} · Meerkat.bot`;
    telaCaderno();
  } else if (tela === 'colecao') {
    document.title = `${L('Coleção', 'Collection')} · Meerkat.bot`;
    telaColecao();
  } else if (tela === 'certificado') {
    document.title = `${L('Certificado', 'Certificate')} · Meerkat.bot`;
    telaCertificado(C, raiz);
  } else telaInicio();
  const foco = raiz.querySelector('h1');
  if (foco) foco.focus({ preventScroll: true });
  scrollTo(0, 0);
}

async function iniciar() {
  E.carregar();
  setLang(idiomaInicial());
  aplicarAjustes();
  montarTopo();
  try { C = await carregarConteudo(); }
  catch { limpar(raiz).append(h('div', { class: 'envelope vazio' }, h('p', {}, t('erroCarregar')), h('button', { class: 'btn primario', type: 'button', onclick: () => location.reload() }, L('Tentar de novo', 'Try again')))); return; }
  addEventListener('hashchange', rota);
  rota();
  iniciarMetricas();
  const aoMudarConta = () => {
    montarTopo();
    const tela = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
    if (!['licao', 'revisao', 'diagnostico'].includes(tela)) rota();
  };
  // Chegou progresso da conta ou de outra aba: a tela não é refeita por baixo de quem está respondendo, escrevendo ou navegando nela.
  let quem = usuario()?.id;
  const semAtrapalhar = () => {
    const trocou = quem !== usuario()?.id, foco = document.activeElement, campos = 'input, textarea, select, [contenteditable="true"]';
    quem = usuario()?.id;
    const ocupada = raiz.contains(foco) && (trocou ? foco.matches(campos) : foco !== raiz && !foco.matches('h1'));
    if (ocupada || (!trocou && (!telaDeConsulta() || raiz.querySelector('input[type="text"], textarea, [contenteditable="true"]')))) { montarTopo(); return; }
    const y = scrollY; aoMudarConta(); if (!trocou) scrollTo(0, y);
  };
  E.quandoVierDeFora(() => { aplicarAjustes(); semAtrapalhar(); });
  iniciarConta(semAtrapalhar);
}
iniciar();
