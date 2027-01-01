#!/usr/bin/env python3
"""Grava conteudo/ a partir dos mundos escritos em ferramentas/mundos/ (não precisa de nenhuma biblioteca).

  python3 ferramentas/gerar_conteudo.py             # regrava
  python3 ferramentas/gerar_conteudo.py --conferir  # falha se algo estiver desatualizado (CI)
"""
import importlib
import json
import random
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

RAIZ = AQUI.parent
DEST = RAIZ / "conteudo" / "jogo"
# Quantas lições e missões o certificado pede. Lição nova (nova=True) não aumenta este número: quem já terminou continua com o curso concluído.
MINIMO = 60
# --so 07 gera só o mundo 07 (para quem está escrevendo um mundo enquanto outros escrevem os deles)
SO = sys.argv[sys.argv.index("--so") + 1] if "--so" in sys.argv else None
MODULOS = [importlib.import_module(f"mundos.m{n:02d}") for n in range(1, 11) if (AQUI / "mundos" / f"m{n:02d}.py").exists() and (SO is None or int(SO) == n)]


def embaralhar_respostas(licoes):
    """Nos mundos a resposta certa é escrita primeiro; aqui ela ganha um lugar sorteado, igual em toda geração.

    Cada bloco de quatro perguntas usa uma vez cada lugar (A, B, C, D).
    """
    sorte = random.Random("meerkat-bot")
    fila = []
    for u in sorted(licoes, key=lambda u: u.get("nova", False)):  # as lições que entraram depois ficam por último: nas antigas, nada muda de lugar
        for ex in u["exercicios"]:
            if ex["tipo"] != "escolha":
                continue
            if not fila:
                fila = [0, 1, 2, 3]
                sorte.shuffle(fila)
            certa = next(o for o in ex["opcoes"] if o["ok"])
            outras = [o for o in ex["opcoes"] if not o["ok"]]
            outras.insert(fila.pop(), certa)
            ex["opcoes"] = outras


def conferir_padrao(licoes):
    """A resposta certa não pode ser adivinhada pelo lugar nem pelo tamanho do texto."""
    perguntas = [ex for u in licoes for ex in u["exercicios"] if ex["tipo"] == "escolha"]
    lugares = [next(i for i, o in enumerate(ex["opcoes"]) if o["ok"]) for ex in perguntas]
    justo = len(perguntas) / 4
    for lugar in range(4):
        n = lugares.count(lugar)
        assert 0.75 * justo <= n <= 1.25 * justo + 1, f"resposta certa no lugar {'ABCD'[lugar]}: {n} de {len(perguntas)}"
    for k in ("pt", "en"):
        longas = 0
        for ex in perguntas:
            certa = next(len(o["texto"][k]) for o in ex["opcoes"] if o["ok"])
            outra = max(len(o["texto"][k]) for o in ex["opcoes"] if not o["ok"])
            longas += certa > outra
            assert certa <= max(1.6 * outra, outra + 15), (ex["id"], k, f"resposta certa longa demais: {certa} letras contra {outra}")
        assert longas <= 0.4 * len(perguntas), f"resposta certa é a mais longa em {longas} de {len(perguntas)} perguntas ({k})"


def relatorio_padrao(licoes):
    """Para quem escreve: por mundo, quantas certas são a mais longa (meta: no máximo 1 em cada 3)."""
    for no in sorted({u["mundo"] for u in licoes}):
        ps = [ex for u in licoes if u["mundo"] == no for ex in u["exercicios"] if ex["tipo"] == "escolha"]
        for k in ("pt", "en"):
            ruins = [ex["id"] for ex in ps if next(len(o["texto"][k]) for o in ex["opcoes"] if o["ok"]) > max(len(o["texto"][k]) for o in ex["opcoes"] if not o["ok"])]
            print(f"mundo {no} ({k}): {len(ps)} perguntas de escolha; certa mais longa em {len(ruins)}: {', '.join(ruins)}")


def montar():
    mundos, licoes = [], []
    for m in MODULOS:
        no = m.MUNDO["numero"]
        ids = []
        for i, u in enumerate([*m.LICOES, m.DESAFIO], 1):
            u = {"id": f"m{no}-{'missao' if i > len(m.LICOES) else i}", "mundo": no, "tipo": "desafio" if i > len(m.LICOES) else "licao", **u}
            u.pop("seo", None)
            if (RAIZ / "img" / "cenas" / f"{u['id']}.webp").exists():
                u["figura"] = u["id"]
            for k, ex in enumerate(u["exercicios"], 1):
                ex["id"] = f"{u['id']}.{k}"
            ids.append(u["id"])
            licoes.append(u)
        mundos.append({**m.MUNDO, "jogavel": True, "licoes": ids[:-1], "desafio": ids[-1]})
    embaralhar_respostas(licoes)
    return mundos, licoes


def bilingue(o, onde):
    """Todo texto {pt, en} precisa dos dois lados preenchidos."""
    if isinstance(o, dict):
        if set(o) == {"pt", "en"}:
            assert bool(o["pt"]) == bool(o["en"]), (onde, o)
            return
        for k, v in o.items():
            bilingue(v, f"{onde}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            bilingue(v, f"{onde}[{i}]")


def conferir_conteudo(licoes):
    for u in licoes:
        bilingue(u, u["id"])
        for ex in u["exercicios"]:
            assert len(ex["pistas"]) == 3, (ex["id"], "pistas")
            if ex["tipo"] == "escolha":
                assert len(ex["opcoes"]) == 4, (ex["id"], "toda pergunta de escolha tem 4 etiquetas")
                assert sum(o["ok"] for o in ex["opcoes"]) == 1, ex["id"]
            if ex["tipo"] == "codigo":
                for k in ("pt", "en"):
                    assert "«" not in ex["base"][k] + ex["solucao"][k], ex["id"]
                    assert "___" not in ex["solucao"][k], ex["id"]
                assert ex["verifica"]["pt"], ex["id"]


def main():
    conferir = "--conferir" in sys.argv
    mundos, licoes = montar()
    conferir_conteudo(licoes)
    if "--relatorio" in sys.argv or SO:
        relatorio_padrao(licoes)
    if SO:
        no = mundos[0]["numero"]
        (DEST / f"mundo-{no}.json").write_text(json.dumps(licoes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return print(f"mundo {no}: {len(licoes)} lições e missões, {sum(len(u['exercicios']) for u in licoes)} exercícios (conteudo/jogo/mundo-{no}.json)")
    if "--relatorio" in sys.argv:
        return
    conferir_padrao(licoes)
    assert sum(not u.get("nova") for u in licoes) == MINIMO, "as lições do certificado são as que não têm nova=True"
    enxuto = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
    arqs = {DEST / "mundos.json": enxuto({"versao": 1, "mundos": mundos})}
    for m in mundos:
        arqs[DEST / f"mundo-{m['numero']}.json"] = json.dumps([u for u in licoes if u["mundo"] == m["numero"]], ensure_ascii=False, indent=1) + "\n"
    ruins = []
    for p, txt in arqs.items():
        if conferir:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(str(p.relative_to(RAIZ)))
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    esq = RAIZ / "supabase" / "esquema.sql"
    if conferir and f"'licoes', 'concluida', {MINIMO})" not in esq.read_text(encoding="utf-8"):
        ruins.append(f"supabase/esquema.sql: o mínimo do certificado deve ser {MINIMO}")
    if ruins:
        sys.exit("Conteúdo desatualizado (rode python3 ferramentas/gerar_conteudo.py):\n  " + "\n  ".join(ruins))
    print("conteúdo em dia" if conferir else f"{len(mundos)} mundos, {len(licoes)} lições e missões, {sum(len(u['exercicios']) for u in licoes)} exercícios")


if __name__ == "__main__":
    main()
