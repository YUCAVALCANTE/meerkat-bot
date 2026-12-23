// Raccoon.ml: certificado dos 18 mundos (54 lições e 18 missões), com código de validação e QR pela base comum do hub
// (docs/certificados.md da Code Fauna: sigla RML, emissão só para quem entrou e concluiu, conferida no banco).
// Sem conta, o certificado aparece sem código, com o aviso de que só o emitido pela conta é validável.
import { t, tx, L, getLang } from './i18n.js';
import { h, anunciar, limpar, bicho } from './ui.js';
import * as E from './estado.js';
import { usuario, nomeUsuario, abrirConta, emitirCertificado, carregarAjudanteCert } from './conta.js';
import { calcularConquistas, seloSVG } from './conquistas.js';

export const cursoCompleto = C => C.ordem.every(id => E.estado().licoes[id]?.concluida);
const dataLonga = ms => new Intl.DateTimeFormat(getLang() === 'en' ? 'en-GB' : 'pt-BR', { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(ms));

const MOTIVOS = {
  precisa_entrar: () => L('Entre com a sua conta Code Fauna para emitir o certificado com código de validação.', 'Sign in with your Code Fauna account to issue the certificate with a verification code.'),
  curso_incompleto: e => { const n = Math.max(1, (e.minimo || 0) - (e.feitos || 0)); return L(`A conta ainda mostra ${n} ${n === 1 ? 'lição' : 'lições'} por concluir. Se você acabou de terminar, espere alguns segundos e tente de novo.`, `Your account still shows ${n} ${n === 1 ? 'lesson' : 'lessons'} left. If you just finished, wait a few seconds and try again.`); },
  nome_invalido: () => L('O nome precisa ter de 2 a 80 caracteres.', 'The name must be 2 to 80 characters long.'),
  rede: () => L('Não deu para emitir agora. Tente de novo em instantes.', 'Could not issue it right now. Try again in a moment.'),
};

export function telaCertificado(C, raiz) {
  const st = E.estado();
  const total = C.ordem.length;
  const feitas = C.ordem.filter(id => st.licoes[id]?.concluida).length;
  const voltar = h('a', { class: 'voltar', href: '#/' }, '← ', t('voltarMapa'));
  const titulo = L('Certificado', 'Certificate');

  if (feitas < total) {
    limpar(raiz).append(h('article', { class: 'pagina-cert envelope' }, voltar,
      h('h1', { tabindex: '-1' }, titulo),
      h('div', { class: 'diploma-espera' },
        h('div', { class: 'diploma' },
          h('span', { class: 'diploma-fita', 'aria-hidden': 'true' }),
          h('p', { class: 'diploma-cab' }, L('Estação Mosaic · certificado de conclusão', 'Mosaic Station · certificate of completion')),
          h('p', { class: 'diploma-nome', 'aria-hidden': 'true' }, L('(seu nome aqui)', '(your name here)')),
          h('p', {}, L(`Você concluiu ${feitas} de ${total} lições e missões. O certificado sai quando os ${total} estiverem concluídos.`, `You have completed ${feitas} of ${total} lessons and missions. The certificate is available once all ${total} are complete.`)),
          h('p', { class: 'diploma-nota' }, L('Com a conta Code Fauna, ele vem com um código e um QR code que qualquer pessoa pode conferir.', 'With a Code Fauna account, it comes with a code and a QR code anyone can verify.')),
          h('span', { class: 'diploma-carimbo', 'aria-hidden': 'true' }, `${feitas}/${total}`),
          h('div', { class: 'acoes esq' }, h('a', { class: 'btn primario', href: '#/' }, L('Voltar às lições', 'Back to the lessons')))),
        h('div', { class: 'diploma-bichos', 'aria-hidden': 'true' }, h('div', { class: 'db-tavares' }, bicho('tavares')), h('div', { class: 'db-raccoon' }, bicho('raccoon')), h('div', { class: 'db-nina' }, bicho('nina'))))));
    return;
  }

  const quando = Math.max(...C.ordem.map(id => st.licoes[id].concluidaEm || Date.now()));
  const nomeTxt = h('span', { class: 'cert-nome' });
  const nomeAtual = () => (st.ajustes.nome?.trim() || nomeUsuario() || '').slice(0, 80);
  const pintarNome = () => { nomeTxt.textContent = st.certificado?.nome || nomeAtual() || L('(seu nome)', '(your name)'); };
  const campo = h('input', { id: 'cert-nome', type: 'text', maxlength: '80', autocomplete: 'name', value: nomeAtual() });
  campo.addEventListener('input', () => { E.ajustar('nome', campo.value.slice(0, 80)); if (!st.certificado) pintarNome(); });
  const validacao = h('div', { class: 'cert-validacao', hidden: true });
  const status = h('div', { class: 'cert-status', 'aria-live': 'polite' });
  const carga = h('p', { class: 'cert-carga', hidden: true });

  function mostrarCodigo(cert) {
    limpar(validacao);
    const qr = h('div', { class: 'cert-qr' });
    if (cert.qr) {
      const doc = new DOMParser().parseFromString(cert.qr, 'image/svg+xml');
      if (doc.documentElement?.nodeName === 'svg') qr.append(document.importNode(doc.documentElement, true));
    }
    const url = cert.url || `https://yucavalcante.com/code-fauna/validar/?c=${encodeURIComponent(cert.codigo)}`;
    validacao.append(qr, h('div', {},
      h('p', { class: 'cert-codigo-rot' }, L('Código de validação', 'Verification code')),
      h('p', { class: 'cert-codigo' }, cert.codigo),
      h('p', { class: 'cert-verifique' }, L('Confira a autenticidade em', 'Verify at'), ' ', h('a', { href: url }, 'yucavalcante.com/code-fauna/validar/'))));
    validacao.hidden = false;
    pintarNome();
  }

  const emitir = h('button', { class: 'btn primario', type: 'button', onclick: async () => {
    emitir.disabled = true;
    limpar(status).append(h('p', {}, L('Emitindo…', 'Issuing…')));
    try {
      const cert = await emitirCertificado(campo.value.trim() || nomeAtual());
      st.certificado = { codigo: cert.codigo, nome: cert.nome, url: cert.url, qr: cert.qr, em: cert.emitido_em };
      E.salvar();
      mostrarCodigo(st.certificado);
      const ok = L('Certificado emitido.', 'Certificate issued.');
      limpar(status).append(h('p', { class: 'ok' }, ok));
      anunciar(`${ok} ${cert.codigo}`);
    } catch (e) {
      limpar(status).append(h('p', { class: 'erro' }, (MOTIVOS[e.motivo] || MOTIVOS.rede)(e)),
        e.motivo === 'precisa_entrar' ? h('button', { class: 'btn alt mini', type: 'button', onclick: () => abrirConta() }, L('Entrar', 'Sign in')) : null);
    } finally { emitir.disabled = false; }
  } }, st.certificado?.codigo ? L('Emitir de novo (o código continua o mesmo)', 'Issue again (same code)') : L('Emitir com código', 'Issue with code'));

  const blocoEmitir = usuario()
    ? h('section', { class: 'cartao cert-emitir' },
        h('h2', {}, L('Certificado com código de validação', 'Certificate with verification code')),
        h('p', {}, L(`O banco confere no progresso salvo na sua conta se as ${total} lições e missões foram concluídos e gera um código único, com QR code.`, `The database checks the progress saved in your account for all ${total} lessons and missions and generates a unique code, with a QR code.`)),
        h('p', { class: 'cert-campo' }, h('label', { for: 'cert-nome' }, L('Nome no certificado', 'Name on the certificate')), campo,
          h('small', {}, L('Pode ser diferente do nome da conta. Emitir de novo corrige o nome e mantém o código.', 'It can differ from the account name. Issuing again fixes the name and keeps the code.'))),
        h('div', { class: 'acoes esq' }, emitir), status)
    : h('section', { class: 'cartao cert-emitir' },
        h('h2', {}, L('Certificado com código de validação', 'Certificate with verification code')),
        h('p', {}, MOTIVOS.precisa_entrar()),
        h('p', { class: 'cert-campo' }, h('label', { for: 'cert-nome' }, L('Nome no certificado', 'Name on the certificate')), campo),
        h('div', { class: 'acoes esq' }, h('button', { class: 'btn primario', type: 'button', onclick: () => abrirConta() }, L('Entrar', 'Sign in'))),
        h('p', { class: 'small' }, L('Sem conta, o certificado abaixo pode ser impresso, mas não tem código: só o emitido pela conta pode ser validado.', 'Without an account, the certificate below can be printed but has no code: only one issued by the account can be verified.')));

  const conquistas = calcularConquistas(C, st).filter(c => c.ganha);
  const certificado = h('section', { class: 'certificado', 'aria-labelledby': 'cert-h' },
    bicho('raccoon', 'cert-bicho'),
    h('p', { class: 'cert-marca' }, 'Code Fauna · Raccoon.ml'),
    h('h2', { id: 'cert-h' }, L('Certificado de conclusão', 'Certificate of completion')),
    h('p', { class: 'cert-texto' }, L('Certificamos que', 'This certifies that'), ' ', nomeTxt, ' ',
      L('concluiu as 54 lições e as 18 missões dos 18 mundos de Raccoon.ml · Machine learning clássico com Python e scikit-learn: formulação e baseline, dados e divisão sem vazamento, pré-processamento, regressão e regularização, classificação, árvores e florestas, SVM, Naive Bayes, agrupamento, PCA, métricas, validação cruzada, ajuste de hiperparâmetros em pipelines, classes raras e limiares, interpretabilidade e equidade, previsão no tempo, mudança de distribuição, e o projeto final Pipeline da estação.', 'completed all 54 lessons and 18 missions in the 18 worlds of Raccoon.ml · Classic machine learning with Python and scikit-learn: problem framing and baselines, leak-free data splits, preprocessing, regression and regularisation, classification, trees and forests, SVMs, Naive Bayes, clustering, PCA, metrics, cross-validation, hyperparameter tuning in pipelines, rare classes and thresholds, interpretability and fairness, time-series forecasting, distribution shift, and the final project Station pipeline.')),
    h('ul', { class: 'cert-labs' }, C.mundos.filter(m => m.jogavel).map(m => h('li', {}, h('b', {}, L(`Mundo ${m.numero}`, `World ${m.numero}`)), ' · ', h('span', { lang: 'en' }, m.nome), ` · ${tx(m.titulo)}`))),
    carga,
    conquistas.length ? h('div', { class: 'cert-selos' }, conquistas.map(c => h('span', { class: 'selo' }, seloSVG(c, true), h('small', {}, L(c.nome.pt, c.nome.en))))) : null,
    h('p', { class: 'cert-data' }, dataLonga(quando)),
    validacao,
    h('p', { class: 'cert-nota' }, L('Raccoon.ml é um jogo gratuito e open source da Code Fauna. Este certificado registra a conclusão das atividades; não é um diploma nem acreditação profissional.', 'Raccoon.ml is a free, open-source Code Fauna game. This certificate records completion of the activities; it is not a diploma or professional accreditation.')));

  pintarNome();
  if (st.certificado?.codigo) mostrarCodigo(st.certificado);
  // carga horária: a mesma tabela de todos os jogos, no ajudante do hub (só aparece se ele responder)
  carregarAjudanteCert().then(CF => {
    const hrs = CF?.cargaHoraria?.('ml');
    if (hrs) { carga.textContent = L(`Carga horária: ${hrs} h`, `Workload: ${hrs} h`); carga.hidden = false; }
  }).catch(() => {});

  limpar(raiz).append(h('article', { class: 'pagina-cert envelope' }, voltar,
    h('p', { class: 'sobre' }, 'Raccoon.ml'), h('h1', { tabindex: '-1' }, titulo),
    blocoEmitir, certificado,
    h('div', { class: 'acoes esq' }, h('button', { class: 'btn alt', type: 'button', onclick: () => print() }, L('Imprimir ou salvar em PDF', 'Print or save as PDF')))));
}
