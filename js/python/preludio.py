"""Meerkat.bot: o que existe em volta do código da pessoa.

- meerkat: o SDK simulado (js/python/meerkat.py), importado como qualquer biblioteca.
- time.sleep e time.monotonic usam o relógio simulado: esperar 30 s não prende a tela e aparece no painel.
- _rodar(): executa o código, guarda a saída e os eventos do painel e roda as verificações da missão, na ordem.
"""
import ast
import contextlib
import copy
import io
import json
import math
import os
import random
import re
import sys
import time
import traceback
import types
import warnings

import meerkat


def _perto(a, b, tol=.01):
    """a está perto de b? tol é relativa (0.01 = 1%)."""
    try:
        return abs(float(a) - float(b)) <= max(abs(b) * tol, 1e-9)
    except (TypeError, ValueError):
        return False


def _usa(codigo, *nomes):
    """O código usa algum destes nomes (função, método, atributo, argumento ou texto)? Comentários não contam."""
    try:
        arv = ast.parse(codigo)
    except SyntaxError:
        return False
    vistos = {n.id for n in ast.walk(arv) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(arv) if isinstance(n, ast.Attribute)}
    vistos |= {n.arg for n in ast.walk(arv) if isinstance(n, ast.keyword)} | {str(n.value) for n in ast.walk(arv) if isinstance(n, ast.Constant)}
    return any(n in vistos for n in nomes)


def _levanta(f, *a, **k):
    """Que exceção f(*a, **k) levanta? Devolve o nome da classe, ou None se nada falhou."""
    try:
        f(*a, **k)
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    return None


def _conta(tipo, eventos):
    """Quantos eventos deste tipo o painel recebeu: chamada, falha, busca, ferramenta, espera ou nota."""
    return sum(e["tipo"] == {"falha": "erro"}.get(tipo, tipo) for e in eventos)


def _tempo_simulado():
    """Uma cópia do módulo time em que dormir só adianta o relógio simulado."""
    t = types.ModuleType("time")
    t.__dict__.update({k: v for k, v in time.__dict__.items() if not k.startswith("__")})
    t.sleep, t.monotonic, t.perf_counter = meerkat._dormir, meerkat._agora, meerkat._agora
    t.time = lambda: 1_800_000_000 + meerkat._agora()
    return t


def _rodar(pedido):
    p = json.loads(pedido)
    meerkat._EVENTOS.clear()
    meerkat._RELOGIO["t"] = 0.0
    os.environ["MEERKAT_API_KEY"] = "mk-sim-0000"
    random.seed(7)
    for nome, txt in p.get("arquivos", {}).items():
        if os.path.dirname(nome):
            os.makedirs(os.path.dirname(nome), exist_ok=True)
        with open(nome, "w", encoding="utf-8") as f:
            f.write(txt)
    saida = io.StringIO()
    ns = {"__name__": "__main__"}
    r = {"ok": True, "erro": None, "verifica": None}
    real, sys.modules["time"] = sys.modules["time"], _tempo_simulado()
    try:
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                if p.get("antes"):
                    exec(compile(p["antes"], "<antes>", "exec"), ns)
                arv = ast.parse(p["codigo"], "<codigo>")
                # como num notebook: se a última linha é uma expressão, o valor dela aparece
                fim = arv.body.pop() if arv.body and isinstance(arv.body[-1], ast.Expr) else None
                exec(compile(arv, "<codigo>", "exec"), ns)
                if fim is not None:
                    v = eval(compile(ast.Expression(fim.value), "<codigo>", "eval"), ns)
                    if v is not None:
                        print(v)
            except BaseException as e:  # noqa: BLE001
                r["ok"] = False
                linha = getattr(e, "lineno", None) if isinstance(e, SyntaxError) else None
                if linha is None:
                    for q in traceback.extract_tb(e.__traceback__):
                        if q.filename == "<codigo>":
                            linha = q.lineno
                r["erro"] = {"tipo": type(e).__name__, "msg": str(e.msg if isinstance(e, SyntaxError) else e)[:400], "linha": linha}
        txt = saida.getvalue()
        r["saida"] = txt if len(txt) < 6000 else txt[:6000] + "\n(...)"
        eventos = copy.deepcopy(meerkat._EVENTOS)  # o que as verificações fizerem depois não aparece no painel
        r["segundos"] = round(meerkat._RELOGIO["t"], 1)
        if r["ok"] and p.get("verifica"):
            ns.update(_perto=_perto, _usa=_usa, _levanta=_levanta, _saida=txt, _n=lambda t: _conta(t, eventos), _esperas=[e["s"] for e in eventos if e["tipo"] == "espera"], _codigo=p["codigo"], math=math, re=re, json=json, _meerkat=meerkat)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                for i, teste in enumerate(p["verifica"]):
                    try:
                        bom = bool(eval(teste, ns))
                    except Exception as e:  # noqa: BLE001
                        bom = False
                        r["falha"] = f"{type(e).__name__}: {e}"
                    if not bom:
                        r["verifica"] = i
                        break
                else:
                    r["verifica"] = -1
    finally:
        sys.modules["time"] = real
    r["eventos"] = eventos
    return json.dumps(r, allow_nan=False, default=str)
