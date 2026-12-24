// Meerkat.bot: sons sintetizados na hora (WebAudio), sem arquivos. O tema é a mbira, o piano de polegar do sul da África:
// lâminas de metal com ataque curto e um zumbido leve, na escala pentatônica, e o pio do suricato de vigia.
// Ligados por padrão; o botão do topo desliga. Nada toca antes da primeira interação (regra dos navegadores).
let ligado = true, AC = null, saida = null;
export const somLigado = () => ligado;
export function ligarSom(v) { ligado = !!v; }

const D = 261.63, r = n => D * 2 ** (n / 12); // semitons a partir da nota mais grave
const N = { re: r(0), mi: r(2), fas: r(4), la: r(7), si: r(9), re2: r(12), mi2: r(14), fas2: r(16), la2: r(19), si2: r(21), re3: r(24) };

function ctx() {
  if (!AC) {
    AC = new (window.AudioContext || window.webkitAudioContext)();
    saida = AC.createGain(); saida.gain.value = 0.14; saida.connect(AC.destination);
  }
  if (AC.state === 'suspended') AC.resume();
  return AC;
}
function tom(f, t, dur, vol, tipo = 'sine') {
  const o = AC.createOscillator(), e = AC.createGain();
  o.type = tipo; o.frequency.value = f;
  e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(vol, t + 0.006); e.gain.exponentialRampToValueAtTime(0.0006, t + dur);
  o.connect(e).connect(saida); o.start(t); o.stop(t + dur + 0.05);
}
// lâmina comprida da mbira: fundamental que dura e parciais inarmônicos que somem antes
const vidro = (f, t, dur = 1.1, v = 0.5) => { tom(f, t, dur, v, 'triangle'); tom(f * 2.01, t, dur * 0.3, v * 0.12, 'sawtooth'); tom(f * 5.6, t, dur * 0.12, v * 0.14); };
// lâmina curta, tocada com a unha
const marimba = (f, t, v = 0.7) => { tom(f, t, 0.62, v, 'triangle'); tom(f * 6.2, t, 0.05, v * 0.22); };
// o pio de vigia: nota curta que escorrega para cima
const pio = (t, f = 1300, v = 0.22) => { const o = AC.createOscillator(), e = AC.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 1.55, t + 0.07); e.gain.setValueAtTime(v, t); e.gain.exponentialRampToValueAtTime(0.0006, t + 0.1); o.connect(e).connect(saida); o.start(t); o.stop(t + 0.12); };
const alfinete = (t, f = 1900, v = 0.35) => tom(f, t, 0.035, v, 'triangle');
const frase = (t, ns, passo = 0.09, fn = marimba) => ns.forEach((n, i) => fn(N[n], t + i * passo));

const SONS = {
  chamado: t => { pio(t); pio(t + 0.16); pio(t + 0.3, 1450); },
  clique: t => alfinete(t),
  mover: t => { alfinete(t, 1500, 0.25); alfinete(t + 0.04, 1800, 0.18); },
  passo: t => marimba(N.la, t, 0.45),
  virar: t => { alfinete(t, 1200, 0.3); marimba(N.re, t + 0.03, 0.35); },
  prensa: t => { marimba(N.re, t, 0.6); alfinete(t + 0.08, 2200, 0.3); },
  ok: t => { frase(t, ['fas', 'la', 're2'], 0.07); vidro(N.re3, t + 0.2, 0.9, 0.25); },
  erro: t => { marimba(N.mi, t, 0.55); marimba(N.re, t + 0.11, 0.45); },
  fim: t => { frase(t, ['re', 'fas', 'la', 'si', 're2', 'fas2', 'la2']); vidro(N.re2, t + 0.62, 1.6, 0.35); vidro(N.la2, t + 0.66, 1.4, 0.2); },
  conquista: t => { frase(t, ['la', 'si', 're2', 'mi2', 'fas2', 'la2'], 0.08, (f, q) => vidro(f, q, 0.8, 0.35)); },
  nivel: t => { pio(t + 1.3); pio(t + 1.44, 1450); frase(t, ['re', 'la', 're2', 'fas2', 'la2', 'si2', 're3'], 0.08); [0.6, 0.66].forEach((d, i) => vidro(i ? N.fas2 : N.re2, t + d, 1.6, 0.3)); },
};
export function som(tipo) {
  if (!ligado || !SONS[tipo]) return;
  try { const c = ctx(); SONS[tipo](c.currentTime + 0.01); } catch { /* sem áudio, sem problema */ }
}
