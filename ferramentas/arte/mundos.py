"""As dez cenas dos mundos do Meerkat.bot, 560 x 420, na mesma serigrafia: chapadas fora de registro, retícula e tinta-chave.

Cada pôster conta o assunto do mundo com bichos e coisas do Kalahari, sem texto (as telas do jogo dizem o nome).
"""
from ajudantes import calau, esquilo
from cena import acacia
from seri import AREIA, AZUL, CORAL, CREME, PAPEL, PELO, PELO_C, PELO_E, ROSA, VERDE, camada, chave, defs, retic
from suricato import suricato, suricato4

W, H = 560, 420
BRANCO = "#fbf5e6"
MAD = "#b9824c"


def t(d, c=AZUL, w=2.6, op=1):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'


def f(d, c, op=1):
    return f'<path d="{d}" fill="{c}" opacity="{op}"/>'


def ci(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def ret(x, y, w, h, c, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'


def poe(m, x, y, s=.5, vira=False):
    return f'<g transform="translate({x} {y}) scale({-s if vira else s} {s})">{m}</g>'


def capim(x, y, c=VERDE):
    return t(f"M{x} {y} q-3 -13 -8 -22 M{x} {y} q3 -11 10 -17 M{x} {y} q-6 -8 -12 -11", c, 2.8)


def duna(y, a=10, b=-8, fim=H):
    return f"M-6 {y} C{W * .22} {y - a} {W * .45} {y - b} {W * .66} {y - a * .4} C{W * .84} {y - a} {W * .94} {y + b * .3} {W + 6} {y - 4} V{fim + 30} H-30 V{y}Z"


def monte(x, base, topo, larg=44):
    h = base - topo
    return (f"M{x - larg * 1.5} {base} C{x - larg} {base - 4} {x - larg * .85} {base - h * .3} {x - larg * .7} {base - h * .55} "
            f"C{x - larg * .62} {base - h * .85} {x - larg * .78} {topo + 2} {x - larg * .5} {topo} C{x - larg * .2} {topo - 4} {x + larg * .2} {topo + 3} {x + larg * .5} {topo} C{x + larg * .76} {topo + 2} {x + larg * .56} {base - h * .8} {x + larg * .62} {base - h * .55} "
            f"C{x + larg * .8} {base - h * .3} {x + larg} {base - 4} {x + larg * 1.6} {base}Z")


def cupim(k, x, base, topo, larg=44):
    d = monte(x, base, topo, larg)
    sombra = f"M{x + larg * .3} {topo} H{x + larg * .5} C{x + larg * .76} {topo + 2} {x + larg * .56} {base - (base - topo) * .8} {x + larg * .62} {base - (base - topo) * .55} C{x + larg * .8} {base - (base - topo) * .3} {x + larg} {base - 4} {x + larg * 1.6} {base} H{x + larg * .4}Z"
    riscos = "".join(t(f"M{x - larg * .3 + (i % 2) * larg * .3} {topo + 26 + i * 24} q8 -5 18 0", w=1.8, op=.5) for i in range(max(1, int((base - topo) / 30))))
    return camada(k, f(d, CORAL), -2, 2, 1, "normal") + camada(k, retic(k, sombra, op=.5)) + chave(k, t(d.rsplit("Z", 1)[0], w=2.2, op=.65) + riscos)


def arvore(k, x, y, h):
    tr, cp = acacia(0, 0, 330, k)
    e = f'transform="translate({x} {y}) scale({h / 330:.3f})"'
    return camada(k, f'<g {e}><path d="{cp}" fill="{VERDE}"/></g>', 3, -2) + camada(k, f'<g {e}>{retic(k, "M-150 -306 C-80 -296 100 -300 170 -310 L160 -320 C60 -312 -80 -310 -150 -306Z", True, .6)}</g>') + chave(k, f'<g {e}><path d="{tr}" fill="{AZUL}"/></g>')


def sol(k, x, y, r, dentro=AREIA, fora=ROSA):
    return camada(k, ci(x, y, r * 1.42, fora), -2, 1) + camada(k, ci(x, y, r, dentro), 3, 2) + camada(k, f'<path d="M{x - r * 1.42} {y} A{r * 1.42} {r * 1.42} 0 0 0 {x + r * 1.42} {y}Z" fill="url(#{k}-retc)" opacity=".35"/>')


def chao(k, y, cor=AREIA, longe=ROSA, dy=34):
    s = camada(k, f(duna(y - dy, 8, -6), longe), -2, 1) if longe else ""
    return s + camada(k, f(duna(y), cor), 3, 2) + camada(k, retic(k, duna(y + 74, 6, -10), op=.22)) + chave(k, t(duna(y).split(" V")[0], w=2, op=.45))


def placa(x, y, dentro, cor, h=74, incl=0):
    """Placa de madeira num poste, com um desenho no meio."""
    return (f'<g transform="translate({x} {y}) rotate({incl})">' + ret(-5, -4, 10, h, MAD) + t(f"M-5 0 V{h - 4} M5 0 V{h - 4}", w=2)
            + ret(-34, -56, 68, 54, cor, 3) + ret(-34, -56, 68, 54, "none", 3, f'stroke="{AZUL}" stroke-width="2.6"') + dentro + "</g>")


def balao(x, y, w, h, c, lado="e", dentro="", op=1):
    b = f"M{x + 18} {y + h - 2} L{x + 6} {y + h + 18} L{x + 40} {y + h - 2}Z" if lado == "e" else f"M{x + w - 18} {y + h - 2} L{x + w - 6} {y + h + 18} L{x + w - 40} {y + h - 2}Z"
    return f'<g opacity="{op}">' + f(b, c) + ret(x, y, w, h, c, 9) + dentro + "</g>"


def linhas(x, y, larguras, c, passo=12, w=5):
    return "".join(t(f"M{x} {y + i * passo} h{n}", c, w) for i, n in enumerate(larguras))


def moldura(k, corpo, papel=PAPEL):
    return (f'<svg viewBox="0 0 {W} {H}" width="{W * 2}" height="{H * 2}" xmlns="http://www.w3.org/2000/svg">{defs(k)}'
            f'<rect width="{W}" height="{H}" fill="{papel}"/>{corpo}</svg>')


# ---------- 01 Posto: três caminhos saem da toca, cada um com a sua placa: régua, modelo ou pessoa ----------
def m01(k="c1"):
    s = sol(k, 436, 118, 62) + chao(k, 238)
    trilhas = "M96 372 C150 330 150 290 146 262 C158 262 164 262 172 262 C182 296 186 330 160 384Z M112 380 C190 330 250 300 268 262 C282 262 288 262 296 262 C284 310 220 350 160 394Z M130 392 C240 372 330 346 372 322 C384 326 392 330 398 338 C350 364 250 396 150 404Z"
    s += camada(k, f(trilhas, BRANCO), 2, 1, 1, "normal") + camada(k, retic(k, trilhas, op=.12))
    regua = ret(-24, -40, 48, 20, AREIA) + t("M-24 -40 h48 v20 h-48Z M-14 -40 v8 M-4 -40 v11 M6 -40 v8 M16 -40 v11", w=2.2)
    fala = balao(-22, -48, 44, 28, BRANCO, "e", linhas(-14, -38, (28, 18), AZUL, 9, 3.4))
    gente = ci(0, -40, 9, BRANCO) + f("M-18 -10 C-18 -30 18 -30 18 -10Z", BRANCO)
    s += camada(k, placa(156, 208, regua, CREME, incl=-3) + placa(284, 212, fala, VERDE, incl=2), 0, 0, 1, "normal")
    s += cupim(k, 452, 356, 236, 46) + poe(suricato(k), 446, 240, .68)
    s += camada(k, placa(356, 300, gente, CORAL, 64, -2), 0, 0, 1, "normal")
    s += camada(k, f"<ellipse cx='104' cy='388' rx='70' ry='15' fill='{CORAL}'/><ellipse cx='104' cy='386' rx='48' ry='10' fill='{AZUL}'/>", 0, 0, 1, "normal")
    s += poe(esquilo(k), 72, 382, .52, True) + camada(k, capim(424, 396) + capim(520, 392) + capim(26, 272))
    return moldura(k, s)


# ---------- 02 Chamada: o grito atravessa o vale em pedaços e volta uma resposta ----------
def m02(k="c2"):
    s = camada(k, ci(300, 96, 40, CREME), 0, 0, 1, "normal") + camada(k, f(duna(222, 8, -6), "#8fbfae"), 0, 0, 1, "normal") + camada(k, f(duna(262), VERDE), 0, 0, 1, "normal") + camada(k, retic(k, duna(330, 6, -10), op=.35)) + chave(k, t(duna(262).split(" V")[0], w=2, op=.45))
    ondas = "".join(f'<path d="M{150 + r * .8:.0f} {120 - r * .55:.0f} A{r} {r} 0 0 1 {150 + r * .8:.0f} {120 + r * .55:.0f}" fill="none" stroke="{CORAL}" stroke-width="{9 - i}" stroke-linecap="round"/>' for i, r in enumerate((44, 80, 118, 158)))
    s += camada(k, ondas, 0, 0, .95)
    # os pedacinhos (tokens) viajam na onda
    x = 196
    peças = ""
    for i, w in enumerate((30, 18, 42, 24, 34, 16)):
        y = 190 + [0, 7, 2, 9, 4, 10][i]
        peças += ret(x, y, w, 22, (CREME, BRANCO, ROSA)[i % 3], 3, f'stroke="{AZUL}" stroke-width="2.4"') + t(f"M{x + 7} {y + 11} h{w - 14}", w=3)
        x += w + 8
    s += camada(k, peças, 0, 0, 1, "normal")
    s += cupim(k, 118, 372, 222, 54) + poe(suricato(k), 122, 226, .74, True)
    s += cupim(k, 470, 318, 222, 34) + poe(suricato(k), 464, 224, .42)
    s += camada(k, balao(356, 78, 92, 50, VERDE, "d", linhas(370, 95, (62, 40), BRANCO, 14, 5)), 0, 0, 1, "normal")
    # moedas: cada pedacinho tem preço
    moedas = "".join(f'<ellipse cx="{268 + i * 3 % 5}" cy="{384 - i * 9}" rx="22" ry="8" fill="{AREIA if i % 2 else CREME}" stroke="{AZUL}" stroke-width="2.2"/>' for i in range(4))
    moedas += "".join(f'<ellipse cx="{322 + i * 2}" cy="{388 - i * 9}" rx="22" ry="8" fill="{CREME if i % 2 else AREIA}" stroke="{AZUL}" stroke-width="2.2"/>' for i in range(2))
    s += camada(k, moedas, 0, 0, 1, "normal") + camada(k, capim(214, 384) + capim(392, 372) + capim(536, 384))
    return moldura(k, s, "#f3c9c0")


# ---------- 03 Brief: a tela com o molde recortado e o que sai dela ----------
def silhueta(x, y, s, c, extra=""):
    from suricato import CABECA, CAUDA, CORPO, PE1, BRACO
    return f'<g transform="translate({x} {y}) scale({s})" fill="{c}" {extra}><path d="{CORPO}"/><path d="{CABECA}"/><path d="{BRACO}"/><path d="{CAUDA}"/><path d="{PE1}"/></g>'


def m03(k="c3"):
    s = camada(k, f(f"M-20 318 H{W + 20} V{H + 30} H-20Z", MAD), 0, 0, 1, "normal") + camada(k, retic(k, f"M-20 372 H{W + 20} V{H + 30} H-20Z", op=.3)) + chave(k, t(f"M0 318 H{W} M40 344 h120 M220 360 h160 M430 338 h90", w=2, op=.5))
    # varal com as impressões prontas
    s += chave(k, t("M286 56 C380 70 470 66 566 48 M286 56 q-7 12 -3 24", w=2.6)) + camada(k, ci(286, 54, 6, AREIA), 0, 0, 1, "normal") + chave(k, f'<circle cx="286" cy="54" r="6" fill="none" stroke="{AZUL}" stroke-width="2.4"/>')
    def folha(x, y, cor, inc, dx=0):
        return f'<g transform="translate({x} {y}) rotate({inc})">' + ret(5, 7, 104, 138, "#17254466") + ret(0, 0, 104, 138, BRANCO) + ci(64, 48, 26, ROSA if not dx else "none") + silhueta(56 + dx, 128, .4, cor) + ret(44, -12, 14, 26, AREIA, 2, f'stroke="{AZUL}" stroke-width="2"') + "</g>"
    s += camada(k, folha(312, 62, CORAL, -2) + folha(438, 62, CORAL, 3), 0, 0, 1, "normal")
    # a tela inclinada: moldura de madeira, seda e o molde vazado
    s += '<g transform="rotate(-5 160 230)">' + camada(k, ret(40, 60, 224, 270, MAD) + ret(62, 82, 180, 226, VERDE) + silhueta(150, 286, .74, PAPEL), 0, 0, 1, "normal")
    s += camada(k, retic(k, "M62 82 H242 V308 H62Z", op=.2)) + chave(k, t("M40 60 h224 v270 h-224Z M62 82 h180 v226 h-180Z M40 60 l22 22 M264 60 l-22 22 M40 330 l22 -22 M264 330 l-22 -22", w=2.4)) + "</g>"
    # rodo com tinta
    s += camada(k, '<g transform="translate(28 6) rotate(6 330 330)">' + ret(270, 322, 132, 26, MAD, 4, f'stroke="{AZUL}" stroke-width="2.4"') + ret(276, 348, 120, 14, AZUL) + f("M276 362 H396 C392 376 360 372 340 378 C310 384 290 374 276 372Z", CORAL) + "</g>", 0, 0, 1, "normal")
    s += camada(k, ret(462, 322, 60, 56, AZUL, 4) + f"<ellipse cx='492' cy='322' rx='30' ry='9' fill='{CORAL}' stroke='{AZUL}' stroke-width='3'/>", 0, 0, 1, "normal")
    return moldura(k, s, "#dfeae0")


# ---------- 04 Conversa: as falas antigas somem do pano; só as últimas estão nítidas ----------
def m04(k="c4"):
    s = camada(k, ci(280, 232, 96, CORAL), 0, 0, 1, "normal") + camada(k, f'<path d="M184 232 A96 96 0 0 0 376 232Z" fill="url(#{k}-retp)" opacity=".5"/>', 0, 0, 1, "normal")
    s += camada(k, f(duna(258, 8, -6), "#b9485a"), 0, 0, 1, "normal") + camada(k, f(duna(288), AREIA), 2, 1, 1, "normal") + camada(k, retic(k, duna(362, 6, -8), op=.25))
    vel = [(18, 66, 70, .22), (104, 44, 78, .36), (198, 70, 62, .55)]
    s += camada(k, "".join(f'<g opacity="{op}">' + balao(x, y, w, 40, CREME, "e" if i % 2 else "d") + "</g>" for i, (x, y, w, op) in enumerate(vel)), 0, 0, 1, "normal")
    s += camada(k, balao(272, 48, 98, 52, ROSA, "d", linhas(286, 66, (68, 44), AZUL, 14, 5)) + balao(400, 18, 130, 66, CREME, "e", linhas(416, 38, (98, 74, 88), AZUL, 13, 5)), 0, 0, 1, "normal")
    s += poe(suricato(k), 408, 356, .82) + poe(esquilo(k), 158, 354, .84, True)
    peg = "".join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="4" fill="{AZUL}" opacity="{op}"/>' for x, y, op in ((8, 392, .15), (36, 384, .25), (66, 394, .35), (98, 386, .45), (130, 396, .6), (164, 388, .75), (198, 396, .85)))
    s += camada(k, peg, 0, 0, 1, "normal") + camada(k, capim(270, 384) + capim(532, 392) + capim(20, 330))
    return moldura(k, s, "#3a3f78")


# ---------- 05 Toca: câmaras com coisas parecidas perto umas das outras; o faro acha a mais próxima ----------
def m05(k="c5"):
    s = camada(k, ci(92, 40, 34, AREIA), 0, 0) + arvore(k, 440, 92, 74)
    s += camada(k, f(f"M-6 92 C120 84 260 98 380 90 C460 86 520 92 {W + 6} 88 V{H + 6} H-6Z", "#c9793f"), 0, 0, 1, "normal")
    s += camada(k, retic(k, f"M-6 300 C160 280 360 310 {W + 6} 290 V{H + 6} H-6Z", op=.28)) + chave(k, t(f"M-6 92 C120 84 260 98 380 90 C460 86 520 92 {W + 6} 88", w=2.6))
    vao = "".join(f(d, "#4a2c33") for d in ("M236 84 C240 130 226 156 214 178 L262 184 C276 156 284 130 282 86Z",
           "M150 246 C150 188 210 168 286 168 C366 168 416 200 414 250 C412 300 350 318 280 318 C206 318 150 300 150 246Z"))
    tun = [("M176 220 C140 196 122 176 104 164", 26), ("M170 278 C140 312 124 322 112 338", 26), ("M396 214 C424 192 440 182 458 170", 26), ("M392 284 C420 306 436 316 456 332", 26)]
    cam = [(84, 156), (92, 350), (478, 160), (476, 346)]
    s += camada(k, vao + "".join(t(d, "#4a2c33", w) for d, w in tun) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="62" ry="44" fill="#4a2c33"/>' for x, y in cam), 0, 0, 1, "normal")
    ovos = "".join(f'<ellipse cx="{84 + dx}" cy="{166 + dy}" rx="11" ry="14" fill="{BRANCO}" transform="rotate({r} {84 + dx} {166 + dy})"/>' for dx, dy, r in ((-28, 4, -10), (-6, 8, 4), (18, 5, 12), (-16, -14, 0), (8, -13, 8)))
    def besouro(x, y, r):
        return f'<g transform="translate({x} {y}) rotate({r})">' + t("M-9 -4 l-8 -5 M-10 1 h-9 M-9 6 l-7 5 M9 -4 l8 -5 M10 1 h9 M9 6 l7 5", VERDE, 2.4) + f'<ellipse rx="10" ry="13" fill="{VERDE}"/><circle cy="-13" r="6" fill="{CREME}"/>' + t("M0 -8 V12", "#4a2c33", 2) + "</g>"
    raiz = "".join(f(f"M{x} {y} C{x + 7} {y + 10} {x + 5} {y + 26} {x} {y + 40} C{x - 6} {y + 26} {x - 8} {y + 10} {x} {y}Z", CORAL) + t(f"M{x} {y} q-3 -9 -8 -13 M{x} {y} q3 -9 8 -12", VERDE, 3) for x, y in ((448, 142), (470, 134), (494, 140), (512, 150)))
    seme = "".join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="6" fill="{AREIA}" transform="rotate({r} {x} {y})"/>' for x, y, r in ((446, 356, 20), (466, 364, -15), (488, 360, 30), (508, 352, 0), (460, 344, -30), (482, 340, 10), (500, 336, -20)))
    s += camada(k, ovos + besouro(66, 344, -12) + besouro(96, 358, 10) + besouro(122, 338, 24) + raiz + seme, 0, 0, 1, "normal")
    # o faro: linha pontilhada até a câmara mais parecida
    s += camada(k, f'<path d="M206 262 C180 236 140 206 112 184" fill="none" stroke="{ROSA}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 13"/>', 0, 0, 1, "normal")
    s += poe(suricato4(k), 296, 312, .72)
    return moldura(k, s, "#f6dfb4")


# ---------- 06 Fontes: a resposta sai da pedra gravada, com a linha certa marcada ----------
def m06(k="c6"):
    s = sol(k, 104, 92, 44, CREME, "#f3c9c0") + arvore(k, 456, 222, 160) + chao(k, 226)
    agua = "M36 342 C86 312 220 308 300 322 C360 330 366 362 316 380 C230 404 90 400 50 380 C28 368 22 352 36 342Z"
    s += camada(k, f(agua, VERDE), 0, 0, 1, "normal") + camada(k, t("M96 340 h70 M190 334 h54 M80 362 h90 M206 370 h76 M250 350 h50", BRANCO, 3.4), 0, 0, .8, "normal") + chave(k, t(agua, w=2.2, op=.6))
    rocha = "M196 300 C186 268 190 226 214 206 C226 178 262 176 284 160 C316 140 356 146 380 166 C412 170 432 196 430 226 C446 250 442 284 432 306 C360 316 270 314 196 300Z"
    sombra = "M380 166 C412 170 432 196 430 226 C446 250 442 284 432 306 C414 308 396 309 378 310 C410 270 410 212 380 166Z"
    fenda = "M284 160 C292 176 284 186 292 198 M214 206 C226 212 232 206 240 212 M430 226 C420 230 416 226 408 232"
    grav = "".join(t(f"M{x} {y} h{n}", BRANCO if y == 252 else AZUL, 4.6) for y, ns in ((218, (44, 70)), (235, (60, 38)), (252, (52, 64)), (269, (36, 50)), (286, (66, 30))) for x, n in zip((232, 232 + ns[0] + 14), ns))
    s += camada(k, f(rocha, "#cbb79f") + ret(220, 243, 158, 18, CORAL, 3) + grav, 0, 0, 1, "normal") + camada(k, retic(k, sombra, op=.5)) + chave(k, t(rocha, w=2.4) + t(fenda, w=2, op=.7))
    s += camada(k, f("M300 156 C312 146 326 146 334 156 M0 0", AZUL, 0), 0, 0, 1, "normal")
    s += poe(suricato4(k), 440, 398, .82) + poe(esquilo(k), 108, 318, .58, True) + camada(k, capim(24, 322) + capim(372, 408) + capim(24, 262))
    return moldura(k, s)


# ---------- 07 Ferramentas: o varal de ferramentas; uma delas só sai com etiqueta ----------
def m07(k="c7"):
    # o sol se põe atrás do horizonte
    s = f'<clipPath id="{k}-ceu"><path d="{duna(308, fim=-60)}"/></clipPath><g clip-path="url(#{k}-ceu)">' + camada(k, ci(296, 210, 128, AREIA), 0, 0) + '</g>' + chao(k, 306, CORAL, None) + arvore(k, 88, 308, 156)
    s += camada(k, ret(498, 66, 16, 262, MAD) + ret(168, 62, 16, 264, MAD), 0, 0, 1, "normal") + chave(k, t("M498 66 V328 M514 66 V328 M498 66 h16 M168 62 V326 M184 62 V326 M168 62 h16", w=2.4) + t("M176 78 C270 106 400 104 504 82", w=3))
    peg = lambda x, y: ret(x - 6, y - 12, 12, 26, AREIA, 2, f'stroke="{AZUL}" stroke-width="2"')
    rodo = ret(186, 120, 74, 20, MAD, 4) + ret(190, 140, 66, 14, AZUL) + t("M223 120 L224 98 M222 119 h2", w=4)
    pincel = ret(292, 112, 12, 62, VERDE, 5) + ret(287, 172, 22, 14, CREME, 0, f'stroke="{AZUL}" stroke-width="2"') + f("M287 186 H309 C310 204 302 214 298 222 C292 212 286 204 287 186Z", CORAL)
    lupa = f'<circle cx="362" cy="148" r="24" fill="{BRANCO}" stroke="{AZUL}" stroke-width="7"/>' + t("M362 172 V212", CORAL, 11) + t("M352 140 q8 -10 18 -6", ROSA, 4)
    ch = f'<circle cx="440" cy="126" r="16" fill="none" stroke="{AREIA}" stroke-width="10"/>' + t("M440 142 V198 M440 180 h14 M440 196 h12", AREIA, 9) + f("M462 132 L494 146 L486 172 L454 158Z", CORAL) + ci(466, 143, 3.4, BRANCO) + t("M456 122 L465 141", w=2)
    s += camada(k, rodo + pincel + lupa + ch + peg(223, 100) + peg(298, 102) + peg(362, 104) + peg(440, 98), 0, 0, 1, "normal")
    s += poe(suricato(k), 408, 366, .62) + poe(esquilo(k), 204, 368, .7, True) + camada(k, capim(30, 356) + capim(318, 372) + capim(540, 366))
    return moldura(k, s, "#d5e6de")


# ---------- 08 Agentes: o caminho em passos, com uma cancela que só abre com um sim ----------
def m08(k="c8"):
    s = sol(k, 448, 96, 46) + camada(k, f(duna(176, 14, -10), ROSA), -2, 1) + camada(k, f(duna(222, 12, -14), AREIA), 3, 2) + camada(k, f(duna(300, 8, -8), AREIA), 2, 1) + camada(k, retic(k, duna(352), op=.22))
    via = "M-6 372 C100 330 210 382 300 344 C390 306 300 270 336 240 C366 214 430 216 440 176 L452 176 C452 226 392 232 366 252 C340 276 440 306 344 366 C250 420 110 374 -6 412Z"
    s += camada(k, f(via, BRANCO), 0, 0, 1, "normal") + chave(k, t(via, w=1.8, op=.45))
    s += chave(k, f("M444 178 h4 V126 h-4Z", AZUL)) + camada(k, f("M447 128 L484 139 L447 152Z", VERDE), 0, 0, 1, "normal")
    marco = lambda x, y, r, ok: ci(x, y, r, VERDE if ok else BRANCO) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{AZUL}" stroke-width="2.6"/>' + (t(f"M{x - r * .45} {y} l{r * .35} {r * .4} l{r * .6} -{r * .8}", BRANCO, 3.4) if ok else "")
    s += camada(k, marco(26, 374, 12, 1) + marco(372, 306, 13, 0) + marco(352, 250, 10, 0) + marco(434, 208, 8, 0), 0, 0, 1, "normal")
    # cancela
    s += camada(k, ret(384, 268, 16, 104, MAD, 2, f'stroke="{AZUL}" stroke-width="2.4"') + '<g transform="rotate(-4 392 300)">' + ret(236, 292, 158, 16, BRANCO, 3, f'stroke="{AZUL}" stroke-width="2.4"') + "".join(ret(246 + i * 38, 293, 18, 14, CORAL) for i in range(4)) + "</g>", 0, 0, 1, "normal")
    s += poe(suricato4(k), 126, 372, .68, True) + poe(calau(k), 392, 267, .5)
    s += camada(k, capim(446, 404) + capim(530, 366) + capim(200, 246))
    return moldura(k, s)


# ---------- 09 Vigia: de noite, a carta que traz uma cobra dentro ----------
def m09(k="c9"):
    est = "".join(ci(x, y, r, CREME) for x, y, r in ((46, 48, 2.4), (120, 92, 1.8), (196, 38, 2.6), (262, 84, 1.8), (332, 40, 2.2), (520, 60, 2.4), (496, 138, 1.8), (30, 150, 1.8), (228, 142, 1.6)))
    s = camada(k, est, 0, 0, 1, "normal") + camada(k, ci(404, 104, 78, "#4a5096") + ci(404, 104, 54, CREME), 0, 0, 1, "normal") + camada(k, retic(k, "M350 104 A54 54 0 0 0 458 104Z", op=.25))
    s += camada(k, f(duna(236, 10, -8), "#3f4585"), 0, 0, 1, "normal") + camada(k, f(duna(282, 8, -10), VERDE), 0, 0, 1, "normal") + camada(k, retic(k, duna(330), op=.4))
    # luz da lanterna do vigia até a carta
    s += camada(k, f("M338 158 L62 268 C70 352 214 398 292 366 L350 176Z", CREME), 0, 0, .3, "normal")
    s += cupim(k, 422, 376, 238, 50) + poe(suricato(k), 414, 242, .78)
    s += '<g transform="translate(374 141) rotate(146)">' + camada(k, ret(-10, -6, 30, 12, AZUL, 3) + f("M18 -7 L34 -14 V14 L18 7Z", CORAL) + ret(32, -14, 6, 28, CREME, 2), 0, 0, 1, "normal") + chave(k, t("M18 -7 L34 -14 H38 V14 H34 L18 7Z", w=2.2)) + "</g>" + camada(k, t("M368 134 q3 5 1 11 M374 132 q3 6 1 12", PELO, 3.4), 0, 0, 1, "normal")
    # a carta: fundo, naja-do-cabo saindo de dentro com o capuz aberto, e a frente do envelope
    s += camada(k, f("M92 330 L236 312 L166 262Z", ROSA), 0, 0, 1, "normal") + chave(k, t("M92 330 L166 262 L236 312", w=2.4))
    corpo = "M168 372 C160 344 142 326 148 300 C152 280 178 276 182 252"
    capuz = "M182 262 C158 256 144 228 154 200 C160 184 172 176 184 176 C198 176 210 184 216 200 C224 228 208 256 188 262Z"
    cabeca = "M168 184 C166 166 172 152 186 152 C200 152 206 166 202 184 C198 194 172 194 168 184Z"
    s += camada(k, t(corpo, AREIA, 21) + f(capuz, AREIA) + f("M185 258 C174 244 172 214 178 194 H193 C198 214 196 244 185 258Z", CREME) + f(cabeca, "#d39a3f"), 0, 0, 1, "normal")
    s += camada(k, t("M178 208 h15 M176 220 h19 M176 232 h18 M179 244 h13", PELO_E, 3.4) + t("M154 206 C152 226 158 244 170 254 M216 206 C218 226 212 244 200 254", PELO_E, 5), 0, 0, .8, "normal")
    s += camada(k, retic(k, "M196 178 C208 182 214 190 216 200 C224 228 208 256 188 262 C204 240 208 206 196 178Z", op=.5))
    s += chave(k, t(capuz, w=2.2, op=.8) + t(cabeca, w=2.2, op=.8) + f("M174 168 l9 4 l-8 4Z M197 168 l-9 4 l8 4Z", AZUL) + t("M185 189 l1 12 l-5 8 M186 201 l6 7", CORAL, 2.8))
    s += camada(k, f("M92 330 L166 366 L236 312 L252 380 L108 398Z", BRANCO), 0, 0, 1, "normal") + chave(k, t("M92 330 L166 366 L236 312 L252 380 L108 398Z M108 398 L156 361 M252 380 L186 352", w=2.4))
    s += camada(k, "".join(capim(x, y, "#8fcab8") for x, y in ((40, 356), (300, 392), (330, 330), (532, 372), (70, 404))), 0, 0, 1, "normal")
    return moldura(k, s, AZUL)


# ---------- 10 Colônia: todo mundo de pé ao nascer do sol ----------
def m10(k="c0"):
    raios = "".join(f"M280 236 L{280 + 460 * __import__('math').cos(a):.0f} {236 - 460 * __import__('math').sin(a):.0f} L{280 + 460 * __import__('math').cos(a + .13):.0f} {236 - 460 * __import__('math').sin(a + .13):.0f}Z " for a in [i * .285 + .03 for i in range(11)])
    s = camada(k, f(raios, "#f6c9a0"), 0, 0) + sol(k, 280, 226, 104, AREIA, ROSA) + arvore(k, 446, 262, 172) + chao(k, 262)
    s += cupim(k, 280, 372, 292, 62)
    s += poe(suricato(k), 278, 296, .78)
    s += poe(suricato(k), 178, 366, .66) + poe(suricato(k), 112, 382, .46) + poe(suricato(k), 402, 370, .62, True)
    s += poe(suricato(k), 460, 392, .36, True) + poe(suricato(k), 494, 396, .3, True) + poe(esquilo(k), 54, 398, .42, True)
    s += camada(k, capim(222, 402) + capim(340, 404) + capim(538, 330) + capim(24, 300))
    return moldura(k, s, "#f7e3c0")


# ---------- as duas lições de mapa: uma folha impressa, esticada entre dois paus ----------
def _folha(k, x, y, w, h):
    pano = f"M{x} {y + 4} L{x + w * .5} {y} L{x + w} {y + 5} L{x + w - 3} {y + h} L{x + w * .46} {y + h - 4} L{x + 3} {y + h + 2}Z"
    paus = "".join(ret(px, y - 20, 13, h + 74, MAD, 2, f'stroke="{AZUL}" stroke-width="2.2"') for px in (x - 20, x + w + 8))
    cordas = t(f"M{x - 8} {y + 2} L{x + 6} {y + 12} M{x + w + 9} {y + 2} L{x + w - 6} {y + 13} M{x - 8} {y + h - 2} L{x + 7} {y + h - 8} M{x + w + 9} {y + h} L{x + w - 8} {y + h - 8}", w=2.4)
    return camada(k, f'<path d="{pano}" transform="translate(7 8)" fill="{AZUL}" opacity=".55"/>' + paus + f(pano, BRANCO), 0, 0, 1, "normal") + chave(k, t(pano, w=2.4) + cordas)


def _no(x, y, w, h, c, r):
    return ret(x - w / 2 + 4, y - h / 2 + 5, w, h, c, r), ret(x - w / 2, y - h / 2, w, h, "none", r, f'stroke="{AZUL}" stroke-width="2.8"')


def _seta(d, x, y, rumo="b", c=AZUL, w=3.4):
    gira = {"b": 0, "e": 90, "c": 180, "d": -90}[rumo]
    return t(d, c, w) + f'<path d="M0 0 L-8 -13 H8Z" fill="{c}" transform="translate({x} {y}) rotate({gira})"/>'


def m06_6(k="c66"):
    """Quem liga com quem: três pontos, duas setas e, presa em cada seta, a ficha que prova a ligação."""
    s = sol(k, 96, 84, 42, CREME, "#f3c9c0") + chao(k, 236)
    s += _folha(k, 150, 52, 286, 236)
    nos = [_no(212, 104, 84, 44, AREIA, 3), _no(294, 176, 84, 44, ROSA, 12), _no(376, 248, 84, 44, VERDE, 22)]
    casa = f("M196 112 V98 L212 88 L228 98 V112Z", AZUL) + ret(208, 102, 8, 10, AREIA)
    onda = t("M270 170 q6 -6 12 0 t12 0 t12 0 t12 0 M270 182 q6 -6 12 0 t12 0 t12 0 t12 0", AZUL, 3.2)
    gente = ci(376, 241, 7, AZUL) + f("M361 264 C361 249 391 249 391 264Z", AZUL)
    s += camada(k, "".join(a for a, _ in nos), 1, 1, 1, "normal")
    s += chave(k, "".join(b for _, b in nos) + casa + onda + gente + _seta("M254 104 H294 V138", 294, 152) + _seta("M336 176 H376 V210", 376, 224))
    ficha = lambda x, y, g: f'<g transform="translate({x} {y}) rotate({g})">' + ret(4, 5, 54, 34, AZUL) + ret(0, 0, 54, 34, CREME, 0, f'stroke="{AZUL}" stroke-width="2.2"') + t("M8 11 h36 M8 19 h26 M8 27 h32", AZUL, 2.6) + ci(27, 0, 5, CORAL) + "</g>"
    s += camada(k, ficha(316, 84, 5) + ficha(250, 226, -6), 0, 0, 1, "normal") + chave(k, t("M320 112 Q310 126 297 128 M303 232 Q346 222 373 197", CORAL, 2.2))
    s += poe(esquilo(k), 92, 366, .74, True) + poe(suricato(k), 494, 388, .66) + camada(k, capim(24, 330) + capim(262, 378) + capim(376, 396) + capim(20, 398))
    return moldura(k, s)


def m08_6(k="c86"):
    """O trabalho em etapas: abre em duas, junta, volta uma vez (coral) e só segue depois de uma pessoa (verde)."""
    s = sol(k, 82, 92, 44) + camada(k, f(duna(214, 12, -12), ROSA), -2, 1) + camada(k, f(duna(262, 10, -10), AREIA), 3, 2) + camada(k, retic(k, duna(330), op=.22))
    s += _folha(k, 176, 48, 250, 268)
    nos = [_no(300, 78, 70, 30, ROSA, 10), _no(244, 134, 70, 30, AREIA, 2), _no(356, 134, 70, 30, AREIA, 2), _no(300, 190, 70, 30, ROSA, 10), _no(300, 242, 70, 30, VERDE, 15)]
    s += camada(k, "".join(a for a, _ in nos), 1, 1, 1, "normal")
    setas = _seta("M290 93 C288 108 244 100 244 110", 244, 118) + _seta("M310 93 C312 108 356 100 356 110", 356, 118) + _seta("M244 149 C244 164 284 158 286 166", 287, 174) + _seta("M356 149 C356 164 316 158 314 166", 313, 174) + _seta("M300 205 V216", 300, 226) + _seta("M300 257 V274", 300, 286)
    s += chave(k, "".join(b for _, b in nos) + setas + ci(300, 237, 5, AZUL) + f("M289 253 C289 242 311 242 311 253Z", AZUL) + ci(300, 298, 9, AZUL))
    s += camada(k, _seta("M335 242 H402 V190 H350", 338, 190, "e", CORAL, 4.4), 0, 0, 1, "normal")
    s += cupim(k, 496, 412, 352, 40) + poe(suricato4(k), 92, 384, .7, True) + poe(calau(k), 496, 352, .7) + camada(k, capim(24, 398) + capim(250, 392) + capim(372, 380) + capim(540, 404))
    return moldura(k, s)


def monte_lado(k="ml"):
    """O cupinzeiro onde o bicho pousa nas telas de lição: topo largo, base que some atrás da barra de baixo."""
    s = cupim(k, 270, 470, 26, 118)
    return f'<svg viewBox="0 0 540 460" xmlns="http://www.w3.org/2000/svg">{defs(k)}{s}</svg>'


def chao_licao(k="cl", frente=False):
    """O chão das telas de lição, em toda a largura: o horizonte de trás e a duna que esconde o pé do cupinzeiro."""
    if frente:
        d = "M-10 40 C180 14 420 52 700 30 C960 10 1180 48 1450 22 V140 H-10Z"
        s = camada(k, f(d, "#cf6433"), 0, 0, 1, "normal") + camada(k, retic(k, d, op=.32)) + chave(k, t(d.split(" V")[0], w=2.4, op=.6))
        s += camada(k, "".join(capim(x, y, AZUL) for x, y in ((70, 60), (520, 66), (900, 52), (1290, 58))), 0, 0, .8, "normal")
        return f'<svg viewBox="0 0 1440 110" xmlns="http://www.w3.org/2000/svg">{defs(k)}{s}</svg>'
    longe = "M-10 40 C260 12 520 46 800 26 C1060 10 1260 40 1450 24 V270 H-10Z"
    perto = "M-10 96 C240 74 560 108 860 86 C1120 68 1300 98 1450 82 V270 H-10Z"
    s = camada(k, f(longe, "#e58a5c"), 0, 0, 1, "normal") + camada(k, f(perto, "#d9743f"), 0, 0, 1, "normal") + camada(k, retic(k, "M-10 150 C300 130 700 166 1450 138 V270 H-10Z", op=.25))
    s += chave(k, t(longe.split(" V")[0], w=2.2, op=.5) + t(perto.split(" V")[0], w=1.8, op=.35))
    s += camada(k, "".join(capim(x, y, VERDE) for x, y in ((150, 132), (640, 140), (1040, 122), (1370, 134))), 0, 0, 1, "normal")
    return f'<svg viewBox="0 0 1440 240" xmlns="http://www.w3.org/2000/svg">{defs(k)}{s}</svg>'


CENAS = {f"m{i:02d}": fn for i, fn in enumerate((m01, m02, m03, m04, m05, m06, m07, m08, m09, m10), 1)}
CENAS |= {"m06-6": m06_6, "m08-6": m08_6}
