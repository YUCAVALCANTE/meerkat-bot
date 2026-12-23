// Raccoon.ml: regras puras (sem tela), testadas em testes/jogo.mjs. Contas das bancadas, números digitados, níveis e XP.

// ---------- as contas das bancadas (as mesmas do scikit-learn, em miniatura) ----------
// Matriz de confusão para um limiar: positivo quando a probabilidade é >= limiar. itens: [[probabilidade, 0|1], ...]
export function confusao(itens, limiar) {
  const m = { vp: 0, fp: 0, fn: 0, vn: 0 };
  for (const [p, y] of itens) { const prev = p >= limiar - 1e-9 ? 1 : 0; m[prev ? (y ? 'vp' : 'fp') : (y ? 'fn' : 'vn')]++; }
  m.precisao = m.vp + m.fp ? m.vp / (m.vp + m.fp) : 0;
  m.recall = m.vp + m.fn ? m.vp / (m.vp + m.fn) : 0;
  m.acuracia = (m.vp + m.vn) / itens.length;
  return m;
}
// Erro absoluto médio da reta y = a·x + b
export const mae = (pontos, a, b) => pontos.reduce((s, [x, y]) => s + Math.abs(y - (a * x + b)), 0) / pontos.length;
// kNN: classe da maioria dos k vizinhos mais perto (distância euclidiana); empate fica com o vizinho mais perto
export function knn(treino, [x, y], k) {
  const viz = treino.map(t => [Math.hypot(t[0] - x, t[1] - y), t[2]]).sort((p, q) => p[0] - q[0]).slice(0, k);
  const votos = {};
  viz.forEach(([, c]) => { votos[c] = (votos[c] || 0) + 1; });
  const max = Math.max(...Object.values(votos));
  return viz.find(([, c]) => votos[c] === max)[1];
}
export const acuraciaKnn = (treino, pontos, k) => pontos.filter(p => knn(treino, p, k) === p[2]).length / pontos.length;
// Primeiro corte de uma árvore: cada lado vale a classe da maioria; devolve erros e Gini ponderado
export function corteArvore(pontos, c) {
  const lado = ps => {
    const n = ps.length, cont = {};
    ps.forEach(p => { cont[p[1]] = (cont[p[1]] || 0) + 1; });
    const maior = Object.entries(cont).sort((a, b) => b[1] - a[1])[0];
    return { n, cont, classe: maior?.[0] ?? null, erros: n - (maior?.[1] || 0), gini: n ? 1 - Object.values(cont).reduce((s, v) => s + (v / n) ** 2, 0) : 0 };
  };
  const esq = lado(pontos.filter(p => p[0] < c)), dir = lado(pontos.filter(p => p[0] >= c));
  return { esq, dir, erros: esq.erros + dir.erros, gini: (esq.n * esq.gini + dir.n * dir.gini) / pontos.length };
}
// k-means: atribuir cada ponto ao centro mais perto, e mover cada centro para a média dos seus pontos
export const atribuir = (pontos, centros) => pontos.map(([x, y]) => centros.reduce((m, c, i) => (Math.hypot(c[0] - x, c[1] - y) < Math.hypot(centros[m][0] - x, centros[m][1] - y) ? i : m), 0));
export function mover(pontos, grupos, centros) {
  return centros.map((c, i) => {
    const ps = pontos.filter((_, j) => grupos[j] === i);
    return ps.length ? [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length] : c;
  });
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
