// Meerkat.bot: roda o Python (Pyodide) fora da página. Um laço infinito não trava a tela: o jogo encerra este worker e abre outro.
// O Pyodide vem do jsDelivr, só quando a pessoa abre a primeira lição com código. Nenhuma biblioteca extra é baixada:
// o SDK simulado da oficina (meerkat.py) é Python puro e mora neste repositório.
// O código da pessoa não alcança a rede nem a página: o módulo "js" do Python recebe um objeto quase vazio.
const BASE = 'https://cdn.jsdelivr.net/pyodide/v0.27.2/full/';
importScripts(BASE + 'pyodide.js');

let pronto = null, rodar = null;

async function iniciar() {
  const py = await loadPyodide({ indexURL: BASE, jsglobals: { setTimeout: (...a) => setTimeout(...a), clearTimeout: n => clearTimeout(n), Object } });
  const pega = async nome => { const r = await fetch(new URL(nome + self.location.search, self.location.href)); if (!r.ok) throw new Error(nome); return r.text(); };
  const [sdk, txt] = await Promise.all([pega('meerkat.py'), pega('preludio.py')]);
  py.FS.mkdirTree('/oficina');
  py.FS.writeFile('/oficina/meerkat.py', sdk);
  py.runPython("import sys; sys.path.insert(0, '/oficina')");
  const ns = py.globals.get('dict')();
  ns.set('__name__', 'preludio');
  py.runPython(txt, { globals: ns });
  rodar = ns.get('_rodar');
  return py;
}

self.onmessage = async e => {
  const { id, tipo, pedido } = e.data;
  try {
    await (pronto = pronto || iniciar());
    if (tipo === 'preparar') { self.postMessage({ id, fim: true }); return; }
    self.postMessage({ id, fase: 'rodando' });
    self.postMessage({ id, fim: true, r: JSON.parse(rodar(JSON.stringify(pedido))) });
  } catch (err) {
    self.postMessage({ id, fim: true, falha: String(err?.message || err).slice(0, 300) });
  }
};
