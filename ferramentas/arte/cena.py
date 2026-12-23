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
    return (f'<clipPath id="{cid}"><rect x="{x - 80}" y="{y - 200}" width="160" height="200"/></clipPath>'
            f'<g clip-path="url(#{cid})"><g transform="translate({x + 6} {y + 70 * s / .42}) scale({s})">{suricato(k, olhar)}</g></g>'
            f'<ellipse cx="{x}" cy="{y + 2}" rx="44" ry="11" fill="{AZUL}" opacity=".85"/>')

def cena(k="mc", vb="0 0 1440 860", mascote=True, tocas=((660, 796, .75), (820, 812, .6)), quadrada=False):
    # quadrada: recorte de celular, sem o que ficaria cortado na beira (árvore e pássaro da esquerda, marca de registro)
    s = (f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice" role="img" aria-labelledby="{k}-t">'
         f'<title id="{k}-t">Pôster em serigrafia do deserto do Kalahari: sol enorme, dunas vermelhas, uma acácia de copa chata e o suricato Meerkat de vigia no alto de um cupinzeiro, com outros suricatos espiando das tocas</title>' + defs(k))
    s += f'<rect width="1440" height="860" fill="{PAPEL}"/>'
    SX, SY = 1150, 330
    # tela 1 (rosa): sol e dunas do fundo
    s += camada(k, f'<circle cx="{SX}" cy="{SY}" r="210" fill="{ROSA}"/>'
                   '<path d="M-20 540 C200 504 380 524 560 506 C760 486 960 516 1160 494 C1280 482 1380 488 1460 484 V594 C1380 600 1280 594 1140 604 C940 620 760 590 560 604 C360 618 180 600 0 628Z" fill="' + ROSA + '"/>'
                   + "".join(f'<path d="M{x - 30} {y} C{x - 26} {y - 12} {x + 26} {y - 12} {x + 30} {y}Z M{x - 2} {y} v14 h4 v-14Z" fill="{ROSA}"/>' for x, y in ([] if quadrada else [(160, 512), (420, 500), (640, 492)])), 0, 0)
    # tela 2 (ocre): sol de dentro e a areia
    s += camada(k, f'<circle cx="{SX}" cy="{SY}" r="150" fill="{AREIA}"/>'
                   '<path d="M-20 600 C180 572 360 590 560 576 C760 562 940 592 1140 576 C1280 566 1380 572 1460 566 V860 H-20Z" fill="' + AREIA + '"/>'
                   '<path d="M-20 712 C220 684 420 702 640 690 C860 678 1060 704 1260 690 C1340 684 1400 686 1460 682 V860 H-20Z" fill="' + AREIA + '"/>', 4, 3)
    # tela 3 (coral): cupinzeiro e montinhos de terra das tocas
    mound = ("M1016 800 C1056 792 1074 776 1080 740 C1084 712 1090 690 1096 660 C1100 630 1094 610 1102 590 C1108 570 1112 556 1124 548 "
             "C1130 540 1140 536 1150 540 C1160 546 1162 560 1168 576 C1172 590 1186 600 1184 620 C1182 640 1190 690 1200 736 C1206 772 1226 792 1268 800 C1200 812 1080 812 1016 800Z")
    tufos = "".join(f'<path d="M{x - 70} {y + 6} C{x - 50} {y - 22} {x + 50} {y - 22} {x + 70} {y + 6}Z" fill="{CORAL}"/>' for x, y in [(x, y) for x, y, _ in tocas])
    s += camada(k, f'<path d="{mound}" fill="{CORAL}"/>' + tufos, -3, 2, .8)
    # tela 4 (verde): copa da acácia e capim
    tr, cp = acacia(860, 600, 330, k)
    capim = "".join(f'<path d="M{x} {y} q{-4 + (i % 3) * 4} -18 {-8 + (i % 5) * 4} -30 M{x} {y} q4 -14 {10 + i % 4} -22 M{x} {y} q-8 -10 -14 -16" stroke="{VERDE}" stroke-width="3" fill="none"/>'
                    for i, (x, y) in enumerate([(70, 716), (110, 712), (640, 694), (690, 696), (760, 600), (980, 700), (1010, 698), (1250, 692), (1290, 690), (1390, 686), (360, 704), (560, 590), (1330, 576)]))
    s += camada(k, f'<path d="{cp}" fill="{VERDE}"/>' + capim, 3, -2)
    # retícula: céu perto do horizonte, sombras do cupinzeiro, da copa e da duna da frente, metade do sol
    s += camada(k, retic(k, "M-20 400 C300 380 700 400 1440 370 V500 C1000 520 500 520 0 540Z", op=.14)
                   + retic(k, "M1150 540 C1160 546 1162 560 1168 576 C1172 590 1186 600 1184 620 C1182 640 1190 690 1200 740 C1206 772 1226 792 1256 800 L1166 806 C1160 700 1156 620 1150 540Z", op=.5)
                   + retic(k, f"M{860 - 150} {600 - 330 + 24} C{860 - 80} {600 - 330 + 34} {860 + 100} {600 - 330 + 30} {860 + 170} {600 - 330 + 20} L{860 + 160} {600 - 330 + 10} C{860 + 60} {600 - 330 + 18} {860 - 80} {600 - 330 + 20} {860 - 150} {600 - 330 + 24}Z", True, .6)
                   + retic(k, "M-20 770 C300 750 700 760 1440 742 V860 H-20Z", op=.3)
                   + f'<path d="M{SX - 210} {SY} A210 210 0 0 0 {SX + 210} {SY}Z" fill="url(#{k}-retc)" opacity=".35"/>')
    # tinta-chave
    kk = f'<path d="{tr}" fill="{AZUL}"/>'
    kk += f'<path d="{mound}" fill="none" stroke="{AZUL}" stroke-width="2" opacity=".6"/>'
    kk += "".join(f'<path d="M{1100 + (i % 2) * 40 + i * 2} {610 + i * 34} q10 -6 22 0" stroke="{AZUL}" stroke-width="2" fill="none" opacity=".5"/>' for i in range(5))
    kk += f'<path d="M-20 712 C220 684 420 702 640 690 C860 678 1060 704 1260 690 C1340 684 1400 686 1460 682" stroke="{AZUL}" stroke-width="2.2" fill="none" opacity=".5"/>'
    kk += "".join(f'<path d="M{x} {y} q8 -6 14 0 q6 -6 14 0" stroke="{AZUL}" stroke-width="2.2" fill="none"/>' for x, y in ([(980, 150), (1022, 172)] if quadrada else [(600, 200), (640, 226), (980, 150)]))
    kk += "" if quadrada else registro(1396, 44)
    s += chave(k, kk)
    # tocas com suricatos espiando, no primeiro plano
    s += "".join(toca(x, y, k, e, 0) for x, y, e in tocas)
    # o mascote de vigia no alto do cupinzeiro, recortado contra o sol
    if mascote:
        s += f'<g class="m-flutua" transform="translate(1130 544) scale(1.02)">{suricato(k)}</g>'
    return s + '</svg>'
