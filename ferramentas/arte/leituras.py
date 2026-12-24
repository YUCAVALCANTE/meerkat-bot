#!/usr/bin/env python3
"""As telas da missão de exemplo da ementa: papel rasgado, tinta fora do registro e as nove fichas do regulamento.

    python3 ferramentas/arte/leituras.py

Escreve ementa/fonte/arte/leitura-{1,2,3}{,b}.svg. O sufixo "b" é a tela depois da resposta certa.
"""
import random
from pathlib import Path

SAIDA = Path(__file__).resolve().parents[2] / "ementa" / "fonte" / "arte"
PAPEL, CLARO, AZUL, AREIA, CORAL, ROSA, VERDE = "#f2e7d0", "#fbf5e6", "#25284a", "#e7b45a", "#b8452f", "#f0a0a8", "#1f6e68"
LADO_CLARO = "#cfe6dc"
FONTE = 'font-family="Work Sans, sans-serif"'


def texto(x, y, pt, en, tam=15.5, peso=700, cor=AZUL, meio=False):
    ancora = "middle" if meio else "start"
    return (f'<text x="{x}" y="{y}" data-pt="{pt}" data-en="{en}" text-anchor="{ancora}" {FONTE} '
            f'font-weight="{peso}" font-size="{tam}" fill="{cor}">{pt}</text>')


def rasgo(sorte, x, y, w, h, solto=1.6, passo=17):
    """Contorno de um pedaço de papel cortado à mão."""
    pts = []
    nx, ny = max(2, round(w / passo)), max(2, round(h / passo))
    j = lambda: sorte.uniform(-solto, solto)
    pts += [(x + w * k / nx, y + j()) for k in range(nx)]
    pts += [(x + w + j(), y + h * k / ny) for k in range(ny)]
    pts += [(x + w - w * k / nx, y + h + j()) for k in range(nx)]
    pts += [(x + j(), y + h - h * k / ny) for k in range(ny)]
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + "Z"


def papel(sorte, x, y, w, h, tinta, sombra=AZUL, dx=4, dy=4, borda=True):
    d = rasgo(sorte, x, y, w, h)
    traco = f' stroke="{AZUL}" stroke-width="2" stroke-linejoin="round"' if borda else ""
    return f'<path d="{d}" transform="translate({dx} {dy})" fill="{sombra}"/><path d="{d}" fill="{tinta}"{traco}/>'


def fala(sorte, x, y, w, h, tinta, lado, linhas):
    """Balão recortado em papel; o bico sai do lado de quem fala."""
    bx = x + w - 34 if lado == "dir" else x + 14
    ponta = x + w + 8 if lado == "dir" else x - 8
    pontos = [p.split(" ") for p in rasgo(sorte, x, y, w, h)[1:-1].split(" L")]
    baixo = next(i for i, (px, py) in enumerate(pontos) if float(py) > y + h - 4 and float(px) < bx + 20)
    fica = [p for i, p in enumerate(pontos) if i < baixo or float(p[0]) < bx]
    corte = [[f"{bx + 20}", f"{y + h}"], [f"{ponta}", f"{y + h + 13}"], [f"{bx}", f"{y + h}"]]
    d = "M" + " L".join(" ".join(p) for p in fica[:baixo] + corte + fica[baixo:]) + "Z"
    corpo = f'<path d="{d}" transform="translate(4 4)" fill="{AZUL}"/><path d="{d}" fill="{tinta}" stroke="{AZUL}" stroke-width="2" stroke-linejoin="round"/>'
    base = y + h / 2 + 5.5 - 19 * (len(linhas) - 1) / 2
    return corpo + "".join(texto(x + 16, round(base + 19 * k, 1), *t) for k, t in enumerate(linhas))


def fichario(sorte, y, vieram, certas=()):
    """As nove fichas do regulamento: as que a busca puxou sobem e ganham tinta."""
    s = f'<path d="M14 {y + 30} H346" stroke="{AZUL}" stroke-width="3"/>'
    for n in range(1, 10):
        x = 16 + (n - 1) * 36.8
        veio = n in vieram
        cor = (VERDE if n in certas else CORAL if certas or certas is None else AREIA) if veio else CLARO
        alto = y if veio else y + 9
        d = rasgo(sorte, x, alto, 31, y + 29 - alto, 1, 12)
        s += f'<path d="{d}" fill="{cor}" stroke="{AZUL}" stroke-width="1.6"/>'
        s += texto(round(x + 15.5, 1), y + 24, str(n), str(n), 13, 700, "#fff" if cor in (VERDE, CORAL) else AZUL, True)
    return s


def trecho(sorte, y, n, pt, en, marca=None):
    cor = marca or AREIA
    s = papel(sorte, 14, y, 330, 32, CLARO, cor, 3, 4)
    s += f'<path d="{rasgo(sorte, 14, y, 34, 32, 1, 12)}" fill="{cor}" stroke="{AZUL}" stroke-width="2"/>'
    s += texto(31, y + 21.5, str(n), str(n), 16, 700, "#fff" if marca else AZUL, True)
    return s + texto(58, y + 21.5, pt, en, 14.5)


FESTAS = (2, "Festas: sábado até as 22h", "Parties: Saturday until 10pm")
PISCINA = (3, "Piscina: fechada na segunda", "Pool: closed on Monday")
OBRAS = (5, "Obras: sábado, das 9h às 13h", "Works: Saturday, 9am to 1pm")
OBRA = [("Posso fazer obra no sábado?", "Can I do works on Saturday?")]
GALINHA = [("Posso criar galinhas aqui?", "Can I keep chickens here?")]


def tela(nome, pergunta, trechos, resposta, tinta, contagem, marcas=None, certas=()):
    sorte = random.Random(nome)
    alto_tela = 330 if nome.startswith("leitura-1") else 304
    s = f'<svg viewBox="0 0 360 {alto_tela}" xmlns="http://www.w3.org/2000/svg"><rect width="360" height="{alto_tela}" fill="{PAPEL}"/>'
    s += fala(sorte, 72, 8, 262, 36, ROSA, "dir", pergunta)
    s += texto(14, 78, "O que a busca trouxe:", "What search brought:", 14.5)
    y = 86
    for k, t in enumerate(trechos):
        s += trecho(sorte, y, *t, marca=marcas[k] if marcas else None)
        y += 40
    if not trechos:
        d = rasgo(sorte, 14, y, 330, 32)
        s += f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="2.4" stroke-dasharray="7 6"/>'
        s += texto(179, y + 21.5, "nenhum trecho sobre isso", "no passage about this", 14.5, meio=True)
        y += 40
    s += texto(14, y + 15, *contagem, 13, 400)
    s += fichario(sorte, y + 20, [t[0] for t in trechos], certas)
    alto = 34 if len(resposta) == 1 else 24 + 19 * len(resposta)
    s += fala(sorte, 26, y + 72, 300, alto, tinta, "esq", resposta)
    (SAIDA / f"{nome}.svg").write_text(s + "</svg>\n", encoding="utf-8")


conta = lambda n: (f"{n} de 9 fichas do regulamento", f"{n} of 9 cards from the rules")
tela("leitura-1", OBRA, [FESTAS, PISCINA], [("Sim, no sábado pode!", "Yes, Saturday is fine!")], AREIA, conta(2))
tela("leitura-1b", OBRA, [FESTAS, PISCINA, OBRAS], [("Achei! É o trecho 5.", "Found it! Passage 5.")], LADO_CLARO, conta(3), [CORAL, CORAL, VERDE], (5,))
tela("leitura-2", OBRA, [OBRAS], [("Sim, no sábado pode!", "Yes, Saturday is fine!")], AREIA, ("1 de 9 fichas do regulamento", "1 of 9 cards from the rules"))
tela("leitura-2b", OBRA, [OBRAS], [("Pode, das 9h às 13h.", "Yes, 9am to 1pm."), ("Fora disso, não.", "Outside that, no."), ("Fonte: trecho 5", "Source: passage 5")], LADO_CLARO, ("1 de 9 fichas do regulamento", "1 of 9 cards from the rules"), [VERDE], (5,))
tela("leitura-3", GALINHA, [], [("Claro! Galinhas são", "Sure! Chickens are"), ("muito bem-vindas.", "most welcome.")], AREIA, ("0 de 9 fichas do regulamento", "0 of 9 cards from the rules"))
tela("leitura-3b", GALINHA, [], [("Não sei. O regulamento", "I do not know. The rules"), ("não fala de galinhas.", "do not mention chickens."), ("Pergunte à síndica.", "Ask the manager.")], LADO_CLARO, ("0 de 9 fichas do regulamento", "0 of 9 cards from the rules"))
