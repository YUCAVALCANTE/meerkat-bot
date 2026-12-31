// Meerkat.bot: o caminho no varal. A borda de cima de cada cartaz é a trilha do mundo: ela se pinta conforme as lições ficam
// prontas, e o suricato anda por cima até onde a pessoa chegou. Quando um mundo acaba, ele passa para o cartaz seguinte.
// Toca uma vez, só quando o cartaz aparece na tela; com "reduzir animações", ele já aparece no lugar certo.
import { h } from './ui.js';

const CHAVE = 'meerkat-bot-caminho'; // só para saber de onde ele vem; não é progresso e não vai para a conta
const ler = () => { try { return JSON.parse(localStorage.getItem(CHAVE)) || null; } catch { return null; } };
const guardar = p => { try { localStorage.setItem(CHAVE, JSON.stringify(p)); } catch { /* sem armazenamento */ } };

/** O suricato de quatro poses; a classe `andando` liga os passos. */
export const andarilho = classe => h('span', { class: `anda ${classe}`, 'aria-hidden': 'true' }, h('img', { src: 'img/bichos/passos.webp', alt: '', width: 744, height: 134, draggable: 'false' }));
/** A trilha de um cartaz: a linha pintada até `frac` (0 a 1) e, no mundo atual, o suricato. */
export function trilha(frac, aqui) {
  return h('div', { class: `trilha${aqui ? ' trilha-aqui' : ''}`, 'data-frac': frac, 'aria-hidden': 'true', style: `--f:${frac}` }, h('i'), aqui ? andarilho('trilha-bicho') : null);
}

const VELOCIDADE = 210; // px por segundo
export function animarTrilha(raiz) {
  const nova = raiz.querySelector('.trilha-aqui');
  if (!nova) return;
  const cartaz = nova.closest('.cartaz'), mundo = cartaz.dataset.mundo, frac = Number(nova.dataset.frac);
  const antes = ler(), agora = { mundo, frac };
  if (!antes || (antes.mundo === mundo && antes.frac >= frac) || antes.mundo > mundo || document.documentElement.classList.contains('sem-movimento') || !nova.animate || !window.IntersectionObserver) { guardar(agora); return; }
  const linha = nova.querySelector('i'), bicho = nova.querySelector('.trilha-bicho');
  const largura = nova.offsetWidth, mesmo = antes.mundo === mundo;
  const velha = mesmo ? null : raiz.querySelector(`.cartaz[data-mundo="${antes.mundo}"] .trilha`);
  // de onde ele sai: do ponto anterior neste cartaz, do cartaz vizinho na mesma corda, ou da ponta esquerda
  const vizinho = velha && Math.abs(velha.getBoundingClientRect().top - nova.getBoundingClientRect().top) < 60;
  const inicio = mesmo ? antes.frac * largura : vizinho ? velha.getBoundingClientRect().left - nova.getBoundingClientRect().left + antes.frac * velha.offsetWidth : -70;
  const fim = bicho.offsetLeft + bicho.offsetWidth / 2, ms = Math.min(4200, Math.max(700, Math.abs(fim - inicio) / VELOCIDADE * 1000));
  const parado = [];
  parado.push(bicho.animate([{ transform: `translateX(${inicio - fim}px)` }, { transform: 'none' }], { duration: ms, fill: 'backwards' }));
  parado.push(linha.animate([{ transform: `scaleX(${mesmo ? antes.frac : 0})` }, { transform: `scaleX(${mesmo ? antes.frac : 0})`, offset: inicio < 0 ? Math.min(.98, -inicio / Math.max(1, fim - inicio)) : 0 }, { transform: `scaleX(${frac})` }], { duration: ms, fill: 'backwards' }));
  if (vizinho) parado.push(velha.querySelector('i').animate([{ transform: `scaleX(${antes.frac})` }, { transform: 'scaleX(1)' }], { duration: Math.max(200, (1 - antes.frac) * velha.offsetWidth / (fim - inicio) * ms), fill: 'backwards' }));
  parado.forEach(a => a.pause());
  const olho = new IntersectionObserver(vistos => {
    if (!vistos.some(v => v.isIntersecting)) return;
    olho.disconnect(); guardar(agora);
    bicho.classList.add('andando');
    parado.forEach(a => a.play());
    parado[0].onfinish = () => bicho.classList.remove('andando');
  }, { rootMargin: '0px 0px -18% 0px' });
  olho.observe(bicho.parentElement);
}
