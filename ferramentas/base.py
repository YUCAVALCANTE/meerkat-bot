"""Meerkat.bot · peças para escrever as lições: textos bilíngues, código traduzido, cartões, exercícios e camadas.

O código das missões é escrito uma vez, em português, e vira inglês pelo glossário (nomes de variável, coluna e arquivo).
Onde o glossário não basta: «português|english» no meio do código e, nos comentários, "# português || english".
"""
import json
import re
from pathlib import Path


# Nomes que aparecem no código. A tradução vale para palavras inteiras, também em nomes de arquivo e de coluna.
# Cada mundo pode acrescentar os seus com glossario({...}) no topo do arquivo, antes de escrever o código.
GLOSSARIO = {
    "SISTEMA": "SYSTEM", "TETO": "CEILING", "PRECO": "PRICE", "PASSAGEIROS": "TRANSIENT", "LONGA": "LONG_TEXT", "LIMIAR": "THRESHOLD", "PALAVRAS": "WORDS", "DOCS": "DOCS",
    "cliente": "client", "resposta": "reply", "respostas": "replies", "pergunta": "question", "perguntas": "questions", "mensagens": "messages", "mensagem": "message",
    "historico": "history", "pedido": "request", "pedidos": "requests", "texto": "text", "textos": "texts", "custo": "spend", "custos": "costs", "sistema": "system_prompt",
    "trecho": "passage", "trechos": "passages", "nota": "score", "notas": "scores", "busca": "search", "buscar": "search_docs", "indice": "index", "acervo": "library",
    "nome": "name", "dados": "data", "erro": "error", "erros": "errors", "teste": "test", "testes": "tests", "caso": "case", "casos": "cases", "certo": "right", "certos": "hits",
    "total": "total", "media": "mean", "limite": "limit", "limites": "limits", "tentativa": "attempt", "tentativas": "attempts", "espera": "wait", "resultado": "result", "resultados": "results",
    "ferramenta": "tool", "ferramentas": "tools", "argumentos": "args", "estoque": "stock", "produto": "product", "quantidade": "quantity", "preco": "price", "ficha": "record", "esquema": "schema",
    "regra": "rule", "regras": "rules", "rota": "route", "passo": "step", "passos": "steps", "melhor": "best", "ordem": "order", "posicao": "position", "fonte": "source", "fontes": "sources",
    "valor": "value", "valores": "values", "chave": "key", "chaves": "keys", "linha": "line", "linhas": "lines", "palavra": "word", "palavras": "words", "data": "date", "tipo": "kind",
    "responder": "answer", "chamar": "call", "validar": "check", "conferir": "verify", "saida": "output", "entrada": "incoming", "usuario": "user", "nivel": "level", "motivo": "reason",
}


_COMUM = dict(GLOSSARIO)


def glossario(novos):
    """Nomes deste mundo, além dos comuns (chame uma vez no topo do mundo, antes de qualquer codigo()).

    Um nome comum não pode mudar de tradução; os de um mundo não passam para o seguinte."""
    GLOSSARIO.clear()
    GLOSSARIO.update(_COMUM)
    for k, v in novos.items():
        assert GLOSSARIO.get(k, v) == v, f"glossário: {k!r} já traduz para {GLOSSARIO[k]!r}, não para {v!r}"
    GLOSSARIO.update(novos)


def P(pt, en):
    return {"pt": pt, "en": en}


def _marcas(t, k):
    return re.sub(r"«([^|»]*)\|([^»]*)»", lambda m: m.group(k), t)


def _glossar(t):
    """Traduz os nomes do código; o que veio marcado com « » fica como foi escrito."""
    partes = re.split(r"(«[^|»]*\|[^»]*»)", t)
    return "".join(_marcas(p, 2) if p.startswith("«") else re.sub(r"[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_]*", lambda m: _nome(m.group(0)), p) for p in partes)


def _nome(w):
    if w.startswith("_"):  # nomes internos das verificações
        return w
    if w in GLOSSARIO:
        return GLOSSARIO[w]
    if w.endswith("_") and w[:-1] in GLOSSARIO:  # pedaço de f-string: "vermelho_{quando}.csv"
        return GLOSSARIO[w[:-1]] + "_"
    if w.endswith("_") or w in GLOSSARIO.values():
        return w
    if "_" in w:  # nomes compostos: total_km, km_rota
        return "_".join(GLOSSARIO.get(x, x) for x in w.split("_"))
    return w


def cod(t):
    """Código em português -> {"pt": ..., "en": ...}."""
    t = t.strip("\n")
    pt, en = [], []
    for lin in t.split("\n"):
        c, sep, com = lin.partition("# ")
        if sep and "||" in com and c.count('"') % 2 == 0:
            a, b = com.split("||", 1)
            pt.append(_marcas(c, 1) + "# " + a.strip())
            en.append(_glossar(c) + "# " + b.strip())
        else:
            pt.append(_marcas(lin, 1))
            en.append(_glossar(lin))
    return {"pt": "\n".join(pt), "en": "\n".join(en)}


def arq(**nomes):
    """Arquivos da missão: nome_sem_extensao=(extensão, texto pt, texto en)."""
    r = {"pt": {}, "en": {}}
    for n, (ext, a, b) in nomes.items():
        r["pt"][f"{n}.{ext}"] = a
        r["en"][f"{_nome(n)}.{ext}"] = b
    return r


def csv(colunas, linhas):
    def um(k):
        f = lambda v: "" if v is None else str(v[k] if isinstance(v, dict) else v)
        return "\n".join([",".join(c if k == "pt" else _nome(c) for c in colunas)] + [",".join(map(f, ln)) for ln in linhas]) + "\n"
    return "csv", um("pt"), um("en")


# ---------- cartões e exercícios ----------
def ideia(titulo, texto, quem=None, termo=None, **mais):
    c = {"titulo": P(*titulo), "texto": [P(*t) for t in texto]}
    if quem:
        c["quem"] = quem
    if termo:
        c["termo"] = {"termo": P(*termo[0]), "def": P(*termo[1])}
    c.update(mais)
    return c


def _mais(e, quem, mais):
    if quem:
        e["quem"] = quem
    e.update(mais)
    return e


def op(pt, en, fb_pt, fb_en, ok=False):
    return {"texto": P(pt, en), "ok": ok, "fb": P(fb_pt, fb_en)}


def escolha(pergunta, opcoes, pistas, explica, quem=None, **mais):
    return _mais({"tipo": "escolha", "pergunta": P(*pergunta), "opcoes": opcoes, "pistas": [P(*p) for p in pistas], "explicacao": P(*explica)}, quem, mais)


def numero(pergunta, valor, pistas, explica, tol=0, unidade=None, erros=(), quem=None, **mais):
    e = {"tipo": "numero", "pergunta": P(*pergunta), "valor": valor, "tol": tol, "erros": [{"valor": v, "fb": P(a, b), **({"tol": t[0]} if t else {})} for v, a, b, *t in erros],
         "pistas": [P(*p) for p in pistas], "explicacao": P(*explica)}
    if unidade:
        e["unidade"] = P(*unidade)
    return _mais(e, quem, mais)


def banca(pergunta, bancada, pistas, explica, previsao=None, quem=None, **mais):
    e = {"tipo": "bancada", "pergunta": P(*pergunta), "bancada": bancada, "pistas": [P(*p) for p in pistas], "explicacao": P(*explica)}
    if previsao:
        q, ops, certa, ex = previsao
        e["previsao"] = {"pergunta": P(*q), "opcoes": [P(*o) for o in ops], "certa": certa, "explica": P(*ex)}
    return _mais(e, quem, mais)


def codigo(pergunta, base, solucao, verifica, pistas, certo, pecas=(), arquivos=None, antes=None, quem=None, **mais):
    """verifica: [(teste em Python, retorno pt, retorno en)], do erro mais comum para o mais fino."""
    v = {"pt": [], "en": []}
    for teste, a, b in verifica:
        c = cod(re.sub(r'_n\("(\w+)"\)', r'_n("«\1|\1»")', teste))  # nomes de evento não se traduzem
        v["pt"].append({"teste": c["pt"], "fb": a})
        v["en"].append({"teste": c["en"], "fb": b})
    e = {"tipo": "codigo", "pergunta": P(*pergunta), "base": cod(base), "solucao": cod(solucao), "verifica": v,
         "pistas": [P(*p) for p in pistas], "certo": P(*certo)}
    if pecas:
        cs = [cod(p) for p in pecas]
        e["pecas"] = {"pt": [c["pt"] for c in cs], "en": [c["en"] for c in cs]}
    if antes:
        e["antes"] = cod(antes)
    if arquivos:
        e["arquivos"] = arquivos
    return _mais(e, quem, mais)


def licao(titulo, minutos, cartoes, exercicios, diario, quem="meerkat", seo=None, nova=False):
    """nova=True: entrou depois do lançamento. Não conta para o mínimo do certificado nem tira o carimbo de quem já terminou o mundo."""
    return {"titulo": P(*titulo), "minutos": minutos, "quem": quem, "cartoes": cartoes, "exercicios": exercicios, "diario": P(*diario), "seo": seo, **({"nova": True} if nova else {})}


# ---------- bancadas do turno de vigia ----------
def _pp(x):
    """(pt, en) vira {pt, en}; texto solto vale para as duas línguas."""
    return P(*x) if isinstance(x, tuple) else x


def b_classificar(categorias, itens):
    """categorias: {id: (pt, en)}; itens: [((pt, en), id certa, (retorno pt, en))]."""
    assert all(c in categorias for _, c, _ in itens)
    return {"tipo": "classificar", "categorias": [{"id": k, "texto": P(*v)} for k, v in categorias.items()],
            "itens": [{"texto": P(*t), "certa": c, "fb": P(*fb)} for t, c, fb in itens]}


def b_ordenar(cartoes):
    """Na ordem certa: [((pt, en), (retorno pt, en))]. O jogo embaralha."""
    return {"tipo": "ordenar", "cartoes": [{"texto": P(*t), "fb": P(*fb)} for t, fb in cartoes]}


ELOS = ("usuario", "busca", "contexto", "modelo", "ferramenta", "codigo", "pessoa")


def b_rastro(passos, certa):
    """O rastro de uma execução: [(elo, (título pt, en), (texto pt, en), (retorno pt, en))]; certa = índice do passo em que a falha começou."""
    assert all(p[0] in ELOS for p in passos) and 0 <= certa < len(passos)
    return {"tipo": "rastro", "certa": certa, "passos": [{"elo": a, "titulo": P(*b), "texto": P(*c), "fb": P(*d)} for a, b, c, d in passos]}


def b_contexto(limite, pecas):
    """Montar o contexto: [((pt, en), tokens, papel, (retorno pt, en))], papel = precisa, sobra ou proibida."""
    precisa = sum(p[1] for p in pecas if p[2] == "precisa")
    livres = sum(p[1] for p in pecas if p[2] != "proibida")
    assert precisa <= limite < livres, ("o limite precisa obrigar a escolher", precisa, limite, livres)
    return {"tipo": "contexto", "limite": limite, "pecas": [{"texto": P(*a), "tokens": b, "papel": c, "fb": P(*d)} for a, b, c, d in pecas]}


def recortar(texto, tamanho, sobra):
    """Recorte por número de palavras; tamanho 0 = por seção (linha em branco). A mesma conta de js/jogo/logica.js."""
    if tamanho == 0:
        r, n = [], 0
        for sec in texto.split("\n\n"):
            k = len(sec.split())
            r.append((n, n + k))
            n += k
        return r
    n, r, i = len(texto.split()), [], 0
    while i < n:
        r.append((i, min(n, i + tamanho)))
        if i + tamanho >= n:
            break
        i += tamanho - sobra
    return r


def b_recorte(texto, tamanhos, sobras, respostas, k, maximo):
    """Recorte de documento: cada resposta ((pergunta), (trecho literal)) tem de caber inteira num pedaço, e k pedaços têm de caber em maximo palavras."""
    boas = {}
    for lg in (0, 1):
        ws, boas[lg] = texto[lg].split(), []
        for t in tamanhos:
            for s in sobras if t else [0]:
                if t and s >= t:
                    continue
                cs = recortar(texto[lg], t, s)
                vaos = []
                for _, tr in respostas:
                    a = tr[lg].split()
                    j = next((i for i in range(len(ws)) if ws[i:i + len(a)] == a), None)
                    assert j is not None, ("trecho não está no texto", tr[lg])
                    vaos.append((j, j + len(a)))
                if all(any(x <= a and b <= y for x, y in cs) for a, b in vaos) and sum(sorted((y - x for x, y in cs), reverse=True)[:k]) <= maximo:
                    boas[lg].append((t, s))
        total = sum(len(sobras) if t else 1 for t in tamanhos)
        assert 0 < len(boas[lg]) < total * .6, ("recortes que servem", lg, boas[lg], total)
    return {"tipo": "recorte", "texto": P(*texto), "tamanhos": tamanhos, "sobras": sobras, "respostas": [{"pergunta": P(*a), "trecho": P(*b)} for a, b in respostas], "k": k, "maximo": maximo}


def b_aprovar(regra, acoes):
    """Fila de ações de um agente: [(nome, (argumentos pt, en), (contexto pt, en), decisão, (consequência pt, en))]; decisão = liberar, pedir ou barrar."""
    assert all(a[3] in ("liberar", "pedir", "barrar") for a in acoes)
    return {"tipo": "aprovar", "regra": P(*regra), "acoes": [{"nome": _pp(a), "args": P(*b), "contexto": P(*c), "certa": d, "fb": P(*e)} for a, b, c, d, e in acoes]}


def b_orcamento(volume, controles, custo_max, qualidade_min, espera_max):
    """Orçamento mensal: controles = [((rótulo), [((texto), {entrada, saida, pin, pout, fixo, cache, q, s})])]. Some tokens e pontos; o modelo dá os preços."""
    from itertools import product
    cs = [{"rotulo": P(*r), "opcoes": [{"texto": P(*t), **v} for t, v in ops]} for r, ops in controles]

    def conta(escolha):
        s = lambda c: sum(o.get(c, 0) for o in escolha)
        lido = s("fixo") if s("cache") else 0
        ent = s("entrada") + s("fixo")
        return volume * ((ent - lido) * s("pin") + lido * s("pin") * .1 + s("saida") * s("pout")) / 1e6, s("q"), s("s")
    todas = [conta(e) for e in product(*[c["opcoes"] for c in cs])]
    boas = [r for r in todas if r[0] <= custo_max and r[1] >= qualidade_min and r[2] <= espera_max + 1e-9]
    assert 0 < len(boas) <= max(3, len(todas) * .2), ("combinações que servem", len(boas), len(todas), sorted(todas)[:12])
    ini = conta([c["opcoes"][0] for c in cs])
    assert not (ini[0] <= custo_max and ini[1] >= qualidade_min and ini[2] <= espera_max), "a escolha inicial já cumpre a meta"
    return {"tipo": "orcamento", "volume": volume, "controles": cs, "custo_max": custo_max, "qualidade_min": qualidade_min, "espera_max": espera_max}


def b_hibrida(consultas, k, recall_min):
    """Busca híbrida: [((consulta), [(id, (texto), nota por palavras 0-1, nota por sentido 0-1, relevante)])]. Um controle dá o peso do sentido."""
    def recall(w):
        r = []
        for _, ds in consultas:
            top = sorted(ds, key=lambda d: -(w * d[3] + (1 - w) * d[2]))[:k]
            r.append(sum(d[4] for d in top) / sum(d[4] for d in ds))
        return sum(r) / len(r)
    rs = [recall(i / 10) for i in range(11)]
    assert rs[0] < recall_min and rs[10] < recall_min and any(x >= recall_min for x in rs), rs
    return {"tipo": "hibrida", "k": k, "recall_min": recall_min, "consultas": [{"texto": P(*q), "docs": [{"id": i, "texto": P(*t), "palavras": a, "sentido": b, "relevante": bool(c)} for i, t, a, b, c in ds]} for q, ds in consultas]}


def b_limiar(itens, rotulos, eixo, meta, inicial=0.5, passo=0.05):
    """Escolher um corte: itens [[nota 0-1, 0|1]]; meta = {recall_min, precisao_min} ou {custo: {fn, fp}, custo_max}."""
    def ok(c):
        vp = sum(p >= c - 1e-9 and y for p, y in itens); fp = sum(p >= c - 1e-9 and not y for p, y in itens); fn = sum(p < c - 1e-9 and y for p, y in itens)
        if meta.get("recall_min") and vp / (vp + fn) < meta["recall_min"] - 1e-9:
            return False
        if meta.get("precisao_min") and (not vp or vp / (vp + fp) < meta["precisao_min"] - 1e-9):
            return False
        return not meta.get("custo") or fn * meta["custo"]["fn"] + fp * meta["custo"]["fp"] <= meta["custo_max"]
    n = round(1 / passo)
    boas = [round(i * passo, 2) for i in range(n + 1) if ok(i * passo)]
    assert boas and inicial not in boas, boas
    return {"tipo": "limiar", "itens": itens, "inicial": inicial, "passo": passo, "rotulos": {k: P(*v) for k, v in rotulos.items()}, "eixo": P(*eixo), "meta": meta}


# ---------- bancadas de mapa (js/jogo/mapas.js) ----------
TIPOS_NO = ("modelo", "codigo", "pessoa", "fim", "empresa", "obra", "lugar", "gente")


def nos_(lista):
    """[(id, (texto pt, en), tipo, x, y, {le: [...], escreve: [...], sensivel: True})]; a folha tem 400 de largura."""
    r = [{"id": i, "texto": P(*t), "tipo": k, "x": x, "y": y, **(mais[0] if mais else {})} for i, t, k, x, y, *mais in lista]
    assert all(n["tipo"] in TIPOS_NO for n in r) and len({n["id"] for n in r}) == len(r)
    return r


def seta(de, para, rot=None, ficha=None, sim=False):
    return {"de": de, "para": para, **({"rot": P(*rot)} if rot else {}), **({"ficha": ficha} if ficha else {}), **({"sim": True} if sim else {})}


def b_ligar(nos, relacoes, fichas, prontas):
    """Extrair ligações: relacoes {id: (pt, en)}; fichas [(id, (texto), (de, relação, para) ou None, (retorno))]; prontas = setas que já estão no mapa."""
    ids = {n["id"] for n in nos}
    assert all(c is None or (c[0] in ids and c[1] in relacoes and c[2] in ids) for _, _, c, _ in fichas)
    return {"tipo": "ligar", "nos": nos, "relacoes": [{"id": k, "texto": P(*v)} for k, v in relacoes.items()], "prontas": prontas,
            "fichas": [{"id": i, "texto": P(*t), "certa": list(c) if c else None, "fb": P(*fb)} for i, t, c, fb in fichas]}


def b_andar(nos, setas, saltos, perguntas):
    """Andar no mapa: perguntas [((texto), início, resposta ou None, ponto onde o mapa acaba ou None, (resposta escrita), {ponto: (retorno)})]."""
    for _, ini, r, para, *_ in perguntas:
        ate, borda = {ini}, {ini}
        for _ in range(saltos):
            borda = {a["para"] for a in setas if a["de"] in borda} - ate
            ate |= borda
        assert (r in ate) if r else (para in ate and not any(a["de"] == para for a in setas)), (ini, r, para, ate)
    return {"tipo": "andar", "nos": nos, "setas": setas, "saltos": saltos,
            "perguntas": [{"texto": P(*t), "inicio": i, "resposta": r, "para": p, "fb": P(*fb), "fbs": {k: P(*v) for k, v in fbs.items()}} for t, i, r, p, fb, fbs in perguntas]}


def b_etapas(nos, dados, inicio, sensivel, juntos, fixas, decisoes, execucao, pronto):
    """Montar o mapa das etapas: decisoes [((rótulo), [((texto), [setas], limite?, certa?)])]; execucao [([nós], (texto))]. O jogo confere com defeitoDoMapa()."""
    ds = [{"rotulo": P(*r), "opcoes": [{"texto": P(*t), "setas": st, **({"limite": True} if "limite" in m else {}), **({"certa": True} if "certa" in m else {})} for t, st, *m in ops]} for r, ops in decisoes]
    assert all(sum(o.get("certa", False) for o in d["opcoes"]) == 1 for d in ds)
    usados = {x for n in nos for x in [*n.get("le", []), *n.get("escreve", [])]}
    assert usados <= set(dados), usados - set(dados)
    return {"tipo": "etapas", "nos": nos, "dados": {k: P(*v) for k, v in dados.items()}, "inicio": inicio, "fim": "fim", "sensivel": sensivel, **({"juntos": juntos} if juntos else {}),
            "fixas": fixas, "decisoes": ds, "execucao": [{"nos": n, "texto": P(*t)} for n, t in execucao], "pronto": P(*pronto)}


def b_defeitos(regra, mapas):
    """Revisar mapas prontos: [((título), nós, início, sensível, setas, limite?, (nota) ou None, laudo, (retorno))]; laudo = beco, gira, semsim ou certo."""
    return {"tipo": "defeitos", "regra": P(*regra), "mapas": [{"titulo": P(*t), "nos": n, "inicio": i, "fim": "fim", "sensivel": sv, "setas": st, "limite": lim, **({"nota": P(*nota)} if nota else {}), "certa": c, "fb": P(*fb)}
                                                            for t, n, i, sv, st, lim, nota, c, fb in mapas]}


def b_percurso(nos, dados, setas, passos, pronto):
    """Rodar etapa por etapa: passos [(nó, (texto), {dado: (valor)}, queda ou None)]; queda = ((pergunta), [((opção), (retorno), certa?)])."""
    return {"tipo": "percurso", "nos": nos, "dados": {k: P(*v) for k, v in dados.items()}, "setas": setas, "pronto": P(*pronto),
            "passos": [{"no": n, "texto": P(*t), "escreve": {k: P(*v) for k, v in e.items()}, **({"queda": {"pergunta": P(*q[0]), "opcoes": [{"texto": P(*a), "fb": P(*b), **({"ok": True} if c else {})} for a, b, *c in q[1]]}} if q else {})} for n, t, e, q in passos]}


def ops(*lista):
    """Quatro opções (texto pt, en, retorno pt, en); a primeira é a certa."""
    assert len(lista) == 4
    return [op(*o, ok=(i == 0)) for i, o in enumerate(lista)]
