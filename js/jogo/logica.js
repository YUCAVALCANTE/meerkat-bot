// Meerkat.bot: regras puras (sem tela), testadas em testes/jogo.mjs. Contas das bancadas, números digitados, níveis e XP.

// ---------- as contas das bancadas ----------
// Quem passa no corte: passa quando a nota é >= corte. itens: [[nota, 0|1], ...]
export function confusao(itens, limiar) {
  const m = { vp: 0, fp: 0, fn: 0, vn: 0 };
  for (const [p, y] of itens) { const prev = p >= limiar - 1e-9 ? 1 : 0; m[prev ? (y ? 'vp' : 'fp') : (y ? 'fn' : 'vn')]++; }
  m.precisao = m.vp + m.fp ? m.vp / (m.vp + m.fp) : 0;
  m.recall = m.vp + m.fn ? m.vp / (m.vp + m.fn) : 0;
  return m;
}
const palavras = s => s.trim().split(/\s+/);
// Recorte por número de palavras; tamanho 0 = por seção (linha em branco). A mesma conta de ferramentas/base.py.
export function recortar(texto, tamanho, sobra) {
  const r = [];
  if (!tamanho) {
    let n = 0;
    for (const sec of texto.split('\n\n')) { const k = palavras(sec).length; r.push([n, n + k]); n += k; }
    return r;
  }
  const n = palavras(texto).length;
  for (let i = 0; i < n; i += tamanho - sobra) { r.push([i, Math.min(n, i + tamanho)]); if (i + tamanho >= n) break; }
  return r;
}
// Em que palavras do texto está o trecho: [começo, fim)
export function vaoDe(texto, trecho) {
  const ws = palavras(texto), a = palavras(trecho);
  const j = ws.findIndex((_, i) => a.every((w, k) => ws[i + k] === w));
  return [j, j + a.length];
}
// Custo do mês (preço por milhão de tokens; o trecho fixo lido do cache custa um décimo), pontos e segundos
export function contaOrcamento({ volume, controles }, escolha) {
  const s = c => controles.reduce((a, x, i) => a + (x.opcoes[escolha[i]][c] || 0), 0);
  const lido = s('cache') ? s('fixo') : 0, ent = s('entrada') + s('fixo');
  return { custo: volume * ((ent - lido) * s('pin') + lido * s('pin') * .1 + s('saida') * s('pout')) / 1e6, q: s('q'), s: s('s') };
}
export const ordemHibrida = (docs, w) => [...docs].sort((a, b) => (w * b.sentido + (1 - w) * b.palavras) - (w * a.sentido + (1 - w) * a.palavras));
export function recallHibrida({ consultas, k }, w) {
  return consultas.reduce((s, { docs }) => s + ordemHibrida(docs, w).slice(0, k).filter(d => d.relevante).length / docs.filter(d => d.relevante).length, 0) / consultas.length;
}

// ---------- mapas de etapas (graph engineering) ----------
// Para onde dá para ir a partir de um ponto, seguindo as setas. Devolve { ponto: [caminho até ele] }.
export function alcance(inicio, setas) {
  const ate = { [inicio]: [inicio] }, fila = [inicio];
  for (let x; (x = fila.shift());) for (const a of setas) if (a.de === x && a.para && !ate[a.para]) { ate[a.para] = [...ate[x], a.para]; fila.push(a.para); }
  return ate;
}
// Uma volta do mapa: o primeiro caminho que sai de um ponto e chega nele de novo
export function volta(setas) {
  for (const a of setas) if (a.para) { const c = alcance(a.para, setas)[a.de]; if (c) return [...c, a.para]; }
  return null;
}
// O primeiro defeito de um mapa, do mais grave ao mais leve, ou null. mapa = { nos: [{ id, le, escreve }], inicio, fim, sensivel, juntos, setas: [{ de, para, sim }], limite }
//   semsim: dá para chegar na ação sensível sem passar por um sim · beco: etapa sem saída · solto: etapa aonde ninguém chega
//   semdado: etapa que lê o que ninguém escreveu antes · fila: pesquisas independentes, uma esperando a outra · gira: volta sem limite
export function defeitoDoMapa({ nos, inicio, fim, sensivel, juntos, setas, limite }) {
  const ate = alcance(inicio, setas), por = Object.fromEntries(nos.map(n => [n.id, n]));
  if (sensivel) { const c = alcance(inicio, setas.filter(a => !a.sim))[sensivel]; if (c) return { tipo: 'semsim', caminho: c, no: sensivel }; }
  for (const n of nos) if (ate[n.id] && n.id !== fim && (!alcance(n.id, setas)[fim] || setas.some(a => a.de === n.id && !a.para))) return { tipo: 'beco', caminho: ate[n.id], no: n.id };
  for (const n of nos) if (!ate[n.id]) return { tipo: 'solto', caminho: [n.id], no: n.id };
  for (const n of nos) {
    // só vale o que foi escrito antes da primeira passagem: a seta de volta que sai da própria etapa não conta
    const ida = setas.filter(a => a.de !== n.id), a1 = alcance(inicio, ida);
    const antes = nos.filter(x => x.id !== n.id && a1[x.id] && alcance(x.id, ida)[n.id]).flatMap(x => x.escreve || []);
    const falta = (n.le || []).find(k => !antes.includes(k));
    if (falta) return { tipo: 'semdado', caminho: ate[n.id], no: n.id, falta };
  }
  if (juntos) { const [a, b] = juntos; for (const [x, y] of [[a, b], [b, a]]) if (setas.some(s => s.de === x && s.para === y)) return { tipo: 'fila', caminho: [x, y], no: y, outro: x }; }
  const v = volta(setas);
  if (v && !limite) return { tipo: 'gira', caminho: v, no: por[v[0]].id };
  return null;
}

// ---------- números digitados ----------
// Arredonda para exibir (vírgula em PT, separador de milhar)
export function fmt(x, casas = 1, lang = 'pt') {
  if (x == null || Number.isNaN(x)) return '—';
  const r = Math.round(x * 10 ** casas) / 10 ** casas;
  return r.toLocaleString(lang === 'en' ? 'en-US' : 'pt-BR', { maximumFractionDigits: casas });
}
// Lê um número digitado em PT ou EN ("12,5", "12.5", " 3 ", "1.000.000" e "1 000 000" valem um milhão)
export function lerNumero(txt) {
  let s = String(txt ?? '').trim().replace(/\s/g, '').replace('−', '-');
  if (/^\d{1,3}([.,]\d{3}){2,}$/.test(s)) s = s.replace(/[.,]/g, '');
  s = s.replace(',', '.');
  if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return null;
  return Number(s);
}
// Confere um número digitado: resp = { valor, tol?, erros?: [{ valor, fb }] }
export function conferirNumero(txt, resp) {
  let x = lerNumero(txt);
  if (x == null) return { ok: false, motivo: 'invalido' };
  const tol = resp.tol ?? 0;
  // "1.250" pode ser mil duzentos e cinquenta ou um vírgula vinte e cinco: vale a leitura que combina com a resposta
  if (/^-?\d{1,3}[.,]\d{3}$/.test(txt.trim()) && Math.abs(resp.valor) >= 100) x = Number(txt.trim().replace(/[.,]/, ''));
  if (Math.abs(x - resp.valor) <= tol + 1e-9) return { ok: true, x, alvo: resp.valor };
  const erro = (resp.erros || []).find(e => Math.abs(x - e.valor) <= (e.tol ?? tol) + 1e-9);
  return { ok: false, motivo: erro ? 'conhecido' : 'longe', erro, x, alvo: resp.valor };
}

// ---------- calibração das previsões ----------
// previsoes: lista de { conf: 1 | 2 | 3, certa: bool }. Devolve, por nível de certeza, quantas e quantas certas.
export function calibracao(previsoes) {
  const niveis = [1, 2, 3].map(conf => {
    const l = previsoes.filter(p => p.conf === conf);
    return { conf, total: l.length, certas: l.filter(p => p.certa).length };
  });
  const surpresas = previsoes.filter(p => p.conf === 3 && !p.certa).length;
  return { niveis, surpresas, total: previsoes.length };
}

// ---------- XP e nível (como no Silk.web: o nível sobe a cada faixa de XP) ----------
export const XP = { licao: 20, desafio: 40, semErro: 10, revisao: 5, diagnostico: 10 };
// Faixas crescentes: 0, 40, 100, 180, 280, 400, 540, 700...
export function limiteNivel(k) { return 20 * k * (k + 1); }
export function nivelPorXP(xp) {
  let k = 0;
  while (xp >= limiteNivel(k + 1)) k++;
  const base = limiteNivel(k), prox = limiteNivel(k + 1);
  return { nivel: k + 1, dentro: xp - base, faixa: prox - base };
}
