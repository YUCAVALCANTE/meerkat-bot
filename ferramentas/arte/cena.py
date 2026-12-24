"""Cena do Meerkat.bot: pôster em serigrafia do Kalahari. Sol enorme, dunas vermelhas, acácia de copa chata,
cupinzeiro que serve de posto de vigia e tocas com suricatos espiando. Marcas de registro nos cantos, como numa tela impressa."""
import math, random
from seri import *
from suricato import suricato

def registro(x, y):
    return (f'<g stroke="{AZUL}" stroke-width="1.6" fill="none"><circle cx="{x}" cy="{y}" r="9"/>'
            f'<path d="M{x - 16} {y} H{x + 16} M{x} {y - 16} V{y + 16}"/></g>')

def acacia(x, y, h, k):
    tronco = (f'M{x - 7} {y} C{x - 6} {y - h * .3} {x - 4} {y - h * .45} {x - 10} {y - h * .6} C{x - 30} {y - h * .75} {x - 70} {y - h * .85} {x - 100} {y - h + 20} '
              f'L{x - 96} {y - h + 16} C{x - 66} {y - h * .86} {x - 24} {y - h * .78} {x - 4} {y - h * .66} C{x - 2} {y - h * .8} {x - 10} {y - h * .9} {x - 14} {y - h + 18} '
              f'L{x - 8} {y - h + 16} C{x - 2} {y - h * .9} {x + 4} {y - h * .78} {x + 4} {y - h * .62} C{x + 24} {y - h * .76} {x + 70} {y - h * .86} {x + 110} {y - h + 22} '
              f'L{x + 112} {y - h + 28} C{x + 72} {y - h * .8} {x + 26} {y - h * .66} {x + 8} {y - h * .5} C{x + 4} {y - h * .3} {x + 6} {y - h * .1} {x + 8} {y}Z')
    copa = (f'M{x - 150} {y - h + 24} C{x - 140} {y - h - 14} {x - 60} {y - h - 30} {x + 10} {y - h - 26} '
            f'C{x + 90} {y - h - 34} {x + 160} {y - h - 14} {x + 170} {y - h + 20} C{x + 100} {y - h + 30} {x - 80} {y - h + 34} {x - 150} {y - h + 24}Z')
    return tronco, copa

def toca(x, y, k, s=.42, olhar=0):
    """Toca no chão com um suricato espiando (só cabeça e ombros acima da borda)."""
    cid = f"{k}-toca{x}"
    r = 46 * (s / .42) ** .3
    # um anel de terra: a borda de trás, o buraco, o suricato e a borda da frente
    anel = f'<ellipse cx="{x}" cy="{y + 5}" rx="{1.62 * r:.0f}" ry="{.44 * r:.0f}" fill="#c8803f"/>'
    frente = f"M{x - r} {y + 3} C{x - .8 * r} {y + 15} {x + .8 * r} {y + 15} {x + r} {y + 3} L{x + 1.6 * r} {y + 5} C{x + 1.5 * r} {y + 17} {x + 1.05 * r} {y + 19} {x + .7 * r} {y + 23} C{x + .3 * r} {y + 28} {x - .2 * r} {y + 23} {x - .5 * r} {y + 25} C{x - r} {y + 25} {x - 1.6 * r} {y + 18} {x - 1.6 * r} {y + 5}Z"
    return (camada(k, anel, 0, 0, 1, "normal") + f'<ellipse cx="{x}" cy="{y + 2}" rx="{r:.0f}" ry="11" fill="#4a2c33"/>'
            f'<clipPath id="{cid}"><path d="M{x - 90} {y - 220} H{x + 90} V{y + 4} C{x + r} {y + 14} {x - r} {y + 14} {x - 90} {y + 4}Z"/></clipPath>'
            f'<g clip-path="url(#{cid})"><g transform="translate({x + 6} {y + 70 * s / .42}) scale({s})">{suricato(k, olhar)}</g></g>'
            + camada(k, f'<path d="{frente}" fill="#c8803f"/>', 0, 0, 1, "normal") + camada(k, retic(k, frente, op=.35))
            + chave(k, f'<path d="M{x + 1.6 * r} {y + 5} C{x + 1.5 * r} {y + 17} {x + 1.05 * r} {y + 19} {x + .7 * r} {y + 23} C{x + .3 * r} {y + 28} {x - .2 * r} {y + 23} {x - .5 * r} {y + 25} C{x - r} {y + 25} {x - 1.6 * r} {y + 18} {x - 1.6 * r} {y + 5} M{x - 1.1 * r} {y + 15} l3 3 M{x + .1 * r} {y + 18} l4 2 M{x + .9 * r} {y + 14} l3 2" fill="none" stroke="{AZUL}" stroke-width="2" stroke-linecap="round" opacity=".6"/>'))

def cena(k="mc", vb="0 0 1440 860", mascote=True, tocas=((772, 770, .75), (908, 800, .6)), quadrada=False):
    # quadrada: recorte de celular, sem o que ficaria cortado na beira (árvore e pássaro da esquerda, marca de registro)
    s = (f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice" role="img" aria-labelledby="{k}-t">'
         f'<title id="{k}-t">Pôster em serigrafia do deserto do Kalahari: sol enorme, dunas vermelhas, uma acácia de copa chata e o suricato Meerkat de vigia no alto de um cupinzeiro, com outros suricatos espiando das tocas</title>' + defs(k))
    s += f'<rect width="1440" height="860" fill="{PAPEL}"/>'
    SX, SY = 1150, 330
    # tela 1 (rosa): sol e dunas do fundo
    s += camada(k, f'<circle cx="{SX}" cy="{SY}" r="210" fill="{ROSA}"/>'
                   '<path d="M-20 540 C200 504 380 524 560 506 C760 486 960 516 1160 494 C1280 482 1380 488 1460 484 V594 C1380 600 1280 594 1140 604 C940 620 760 590 560 604 C360 618 180 600 0 628Z" fill="' + ROSA + '"/>'
                   + "".join(f'<path d="M{x - 30} {y} C{x - 26} {y - 12} {x + 26} {y - 12} {x + 30} {y}Z M{x - 2} {y} v14 h4 v-14Z" fill="{ROSA}"/>' for x, y in ([] if quadrada else [(640, 492)])), 0, 0)
    # tela 2 (ocre): sol de dentro e a areia
    s += camada(k, f'<circle cx="{SX}" cy="{SY}" r="150" fill="{AREIA}"/>'
                   '<path d="M-20 600 C180 572 360 590 560 576 C760 562 940 592 1140 576 C1280 566 1380 572 1460 566 V860 H-20Z" fill="' + AREIA + '"/>'
                   '<path d="M-20 712 C220 684 420 702 640 690 C860 678 1060 704 1260 690 C1340 684 1400 686 1460 682 V860 H-20Z" fill="' + AREIA + '"/>', 4, 3)
    # tela 3 (coral): cupinzeiro e montinhos de terra das tocas
    mound = ("M1004 800 C1046 792 1062 772 1068 736 C1072 706 1078 684 1082 656 C1086 630 1076 612 1080 590 C1082 572 1078 560 1086 550 "
             "C1096 541 1110 545 1126 542 C1144 538 1160 545 1178 544 C1192 544 1196 554 1194 570 C1192 590 1200 604 1198 624 C1196 646 1204 690 1212 734 C1218 772 1236 792 1280 800 C1210 814 1080 814 1004 800Z")
    tufos = "".join(f'<path d="M{x - 70} {y + 6} C{x - 50} {y - 22} {x + 50} {y - 22} {x + 70} {y + 6}Z" fill="{CORAL}"/>' for x, y in [])
    s += camada(k, f'<path d="{mound}" fill="{CORAL}"/>' + tufos, -3, 2, .8)
    # tela 4 (verde): copa da acácia e capim
    tr, cp = acacia(860, 600, 330, k)
    capim = "".join(f'<path d="M{x} {y} q{-4 + (i % 3) * 4} -18 {-8 + (i % 5) * 4} -30 M{x} {y} q4 -14 {10 + i % 4} -22 M{x} {y} q-8 -10 -14 -16" stroke="{VERDE}" stroke-width="3" fill="none"/>'
                    for i, (x, y) in enumerate([(70, 716), (110, 712), (640, 694), (690, 696), (760, 600), (980, 700), (1010, 698), (1250, 692), (1290, 690), (1390, 686), (360, 704), (560, 590), (1330, 576)]))
    s += camada(k, f'<path d="{cp}" fill="{VERDE}"/>' + capim, 3, -2)
    # retícula: céu perto do horizonte, sombras do cupinzeiro, da copa e da duna da frente, metade do sol
    s += camada(k, retic(k, "M-20 400 C300 380 700 400 1440 370 V500 C1000 520 500 520 0 540Z", op=.14)
                   + retic(k, "M1160 543 C1168 545 1178 544 1184 545 C1194 548 1195 558 1194 570 C1192 590 1200 604 1198 624 C1196 646 1204 690 1212 740 C1218 772 1236 792 1268 800 L1174 807 C1168 700 1164 620 1160 543Z", op=.5)
                   + retic(k, f"M{860 - 150} {600 - 330 + 24} C{860 - 80} {600 - 330 + 34} {860 + 100} {600 - 330 + 30} {860 + 170} {600 - 330 + 20} L{860 + 160} {600 - 330 + 10} C{860 + 60} {600 - 330 + 18} {860 - 80} {600 - 330 + 20} {860 - 150} {600 - 330 + 24}Z", True, .6)
                   + retic(k, "M-20 770 C300 750 700 760 1440 742 V860 H-20Z", op=.3)
                   + f'<path d="M{SX - 210} {SY} A210 210 0 0 0 {SX + 210} {SY}Z" fill="url(#{k}-retc)" opacity=".35"/>')
    # tinta-chave
    kk = f'<path d="{tr}" fill="{AZUL}"/>'
    kk += f'<path d="{mound}" fill="none" stroke="{AZUL}" stroke-width="2" opacity=".6"/>'
    kk += "".join(f'<path d="M{1100 + (i % 2) * 40 + i * 2} {610 + i * 34} q10 -6 22 0" stroke="{AZUL}" stroke-width="2" fill="none" opacity=".5"/>' for i in range(5))
    # a linha da duna para atrás do cupinzeiro
    kk += f'<clipPath id="{k}-fora"><path clip-rule="evenodd" d="M-20 0 H1460 V860 H-20Z {mound}"/></clipPath><path clip-path="url(#{k}-fora)" d="M-20 712 C220 684 420 702 640 690 C860 678 1060 704 1260 690 C1340 684 1400 686 1460 682" stroke="{AZUL}" stroke-width="2.2" fill="none" opacity=".5"/>'
    kk += "".join(f'<path d="M{x} {y} q8 -6 14 0 q6 -6 14 0" stroke="{AZUL}" stroke-width="2.2" fill="none"/>' for x, y in ([(980, 150), (1022, 172)] if quadrada else [(600, 200), (640, 226), (980, 150)]))
    kk += "" if quadrada else registro(1396, 44)
    s += chave(k, kk)
    # tocas com suricatos espiando, no primeiro plano
    s += "".join(toca(x, y, k, e, 0) for x, y, e in tocas)
    # o mascote de vigia no alto do cupinzeiro, recortado contra o sol
    if mascote:
        s += f'<g class="m-flutua" transform="translate(1130 544) scale(1.02)">{suricato(k)}</g>'
    return s + '</svg>'
