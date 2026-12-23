"""Suricato sentinela em serigrafia: em pé nas patas de trás, cauda fina de apoio no chão,
patas da frente caídas no peito, máscara escura nos olhos, orelhas pequenas em meia-lua,
focinho fino e faixas escuras nas costas. Sem contorno de figurinha: só chapadas, retícula e a tinta-chave."""
from seri import *

CAUDA = "M34 -28 C58 -19 74 -7 91 0 C108 5.5 129 5 147 1 C129 -4.5 109 -6 93 -12 C79 -18 63 -31 36 -43Z"
PONTA = "M121 4 C130 4.4 139 3 147 1 C139 -1.6 130 -3.6 121 -4.4Z"
CORPO = ("M-8 -214 C-16 -202 -22 -188 -25 -172 C-30 -146 -35 -112 -34 -78 C-33 -48 -26 -22 -10 -8 L38 -8 "
         "C54 -18 58 -42 52 -70 C46 -104 36 -146 28 -180 C24 -198 18 -212 12 -222Z")
COXA = "M2 -44 C2 -66 18 -80 36 -74 C54 -66 58 -40 50 -20 C44 -8 30 -6 16 -8 C6 -12 2 -28 2 -44Z"
# pés: compridos, com quatro dedos e garras à mostra; o de trás aparece um pouco mais à direita
PE1 = ("M14 -12 C2 -15 -12 -15 -22 -12 C-26 -13 -31 -12 -33 -9 C-38 -9 -42 -7 -43 -4 C-44 0 -40 2 -36 1 C-33 4 -28 4 -25 2 C-22 4 -17 4 -14 2 L14 1 C20 0 20 -10 14 -12Z")
PE2 = "M40 -12 C28 -15 14 -14 6 -12 C2 -12 -2 -10 -3 -7 C-8 -6 -8 -2 -4 -1 C0 1 6 1 10 -1 L40 -1 C47 -2 46 -10 40 -12Z"
BARRIGA = "M-22 -170 C-30 -134 -32 -84 -24 -36 C-14 -56 -12 -110 -14 -168Z"
CABECA = ("M14 -252 C4 -266 -16 -264 -28 -252 C-38 -244 -49 -234 -57 -228 C-60 -224 -58 -219 -52 -218 "
          "C-38 -215 -24 -212 -13 -208 C1 -204 15 -210 20 -222 C24 -234 22 -246 14 -252Z")
FOCINHO = "M-30 -230 C-40 -228 -50 -224 -55 -219 C-50 -217 -38 -215 -24 -212 C-14 -209 -6 -211 -4 -215 C-12 -221 -20 -227 -30 -230Z"
# pata da frente: ombro → cotovelo → punho dobrado, mão caída com garras
BRACO = ("M-2 -192 C-14 -190 -24 -180 -30 -166 C-34 -158 -38 -152 -44 -150 C-48 -146 -50 -140 -48 -136 "
         "C-44 -140 -40 -142 -36 -144 C-30 -148 -24 -156 -18 -164 C-12 -172 -4 -176 2 -178Z")
FAIXAS = [(26, -168, 16, 5, -8), (30, -150, 18, 6, -10), (33, -132, 19, 5, -8), (37, -114, 19, 6, -10),
          (40, -97, 18, 5, -9), (43, -80, 16, 5, -8), (46, -64, 13, 5, -12)]

COXA_SOMBRA = "M2 -44 C2 -66 18 -80 36 -74 C28 -74 16 -66 12 -50 C10 -36 12 -20 20 -8 C8 -12 2 -28 2 -44Z"
BRACO_SOMBRA = "M-36 -144 C-30 -148 -24 -156 -18 -164 C-12 -172 -4 -176 2 -178 L4 -170 C-6 -168 -14 -160 -22 -150 C-28 -144 -32 -140 -36 -138Z"

def faixa(x, y, w, h, r, i):
    # faixa escura irregular das costas (pelos com ponta escura)
    return (f'<path d="M{x - w / 2:.0f} {y + h / 2:.0f} C{x - w / 4:.0f} {y - h:.0f} {x + w / 4:.0f} {y - h / 2 - 1:.0f} {x + w / 2 + 2:.0f} {y - 1 - i % 2:.0f} '
            f'C{x + w / 4:.0f} {y + h / 3:.0f} {x - w / 4:.0f} {y + h:.0f} {x - w / 2:.0f} {y + h / 2:.0f}Z" transform="rotate({r} {x} {y})"/>')

def separar(svg, parte):
    """Do desenho inteiro, deixa só a cabeça ou só o corpo (as peças que o jogo anima)."""
    import re
    if not parte:
        return svg
    blocos = re.compile(r'<g class="m-cabeca">.*?</g>', re.S)
    if parte == "corpo":
        return blocos.sub("", svg)
    # cabeça: dentro de cada tinta, fica só o bloco da cabeça
    return re.sub(r'(<g filter="[^"]*"[^>]*>)(.*?)(</g>)(?=<g filter|</g>$)', lambda m: m[1] + "".join(blocos.findall(m[2] + m[3])) + m[3], svg, flags=re.S)


def suricato(k, olhar=0, parte=None):
    s = ""
    base = (f'<path d="{CAUDA}" fill="{PELO}"/><path d="{PE2}" fill="#b98b58"/><g transform="translate(-7 17)"><path d="{BRACO}" fill="#b98b58"/></g>'
            f'<path d="{CORPO}" fill="{PELO}"/><path d="{BARRIGA}" fill="{PELO_C}"/>'
            f'<path d="{COXA}" fill="{PELO}"/><path d="{PE1}" fill="{PELO}"/>'
            f'<path d="M-10 -174 C-18 -168 -23 -160 -26 -154 C-30 -150 -36 -148 -39 -144 C-41 -139 -40 -136 -38 -133 C-33 -138 -27 -141 -22 -146 C-16 -152 -10 -160 -4 -166Z" fill="#c99a63"/><path d="{BRACO}" fill="{PELO}"/>'
            f'<g class="m-cabeca"><path d="{CABECA}" fill="{PELO}"/><path d="{FOCINHO}" fill="{PELO_C}"/>'
            f'<path d="M-20 -212 C-10 -210 0 -212 8 -218 C4 -208 -8 -204 -18 -206Z" fill="{PELO_C}"/></g>')
    s += camada(k, base, 2, 1)
    # segunda tela (marrom translúcido): faixas das costas, dobra da coxa, sombra embaixo do braço, ponta das orelhas do pelo
    fx = "".join(faixa(x, y, w, h, r, i) for i, (x, y, w, h, r) in enumerate(FAIXAS))
    s += camada(k, f'<g fill="{PELO_E}">{fx}<path d="{COXA_SOMBRA}"/><path d="{BRACO_SOMBRA}"/></g>', -1, 1, .85)
    # retícula (sombras): costas, embaixo da cabeça, atrás do braço, coxa e cauda
    s += camada(k, retic(k, "M28 -180 C38 -140 50 -96 54 -66 C58 -40 52 -16 38 -8 C44 -36 40 -76 32 -118 C27 -146 22 -170 18 -200Z", op=.5)
                + retic(k, "M-20 -198 C-10 -204 6 -206 16 -212 C10 -200 -2 -192 -16 -188Z", op=.35)
                + retic(k, "M-22 -146 C-16 -156 -8 -164 0 -168 C-4 -158 -12 -150 -20 -140Z", op=.5)
                + retic(k, "M14 -10 C30 -8 44 -12 50 -22 C48 -10 38 -6 22 -6Z", op=.6)
                + retic(k, "M40 -32 C60 -26 76 -12 92 -6 C76 -8 60 -20 40 -26Z", op=.5))
    L = f'stroke="{AZUL}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    kk = f'<path d="{PONTA}" fill="{AZUL}"/>'
    kk += f'<path d="M52 -20 C68 -12 78 -5 91 0 C102 3.6 112 4.4 121 4 M46 -38 C64 -30 79 -18 93 -12 C102 -8.6 112 -6 121 -4.4" {L} stroke-width="1.7" opacity=".8"/>'
    kk += f'<path d="M-34 -78 C-33 -48 -26 -22 -10 -8" {L} stroke-width="1.8" opacity=".75"/>'
    kk += f'<path d="M30 -176 C38 -146 46 -104 52 -70 C58 -42 54 -18 38 -8" {L} stroke-width="1.6" opacity=".6"/>'
    kk += f'<path d="M4 -52 C8 -68 22 -78 38 -72" {L} stroke-width="1.6" opacity=".7"/>'
    kk += f'<path d="M-22 -12 C-26 -13 -31 -12 -33 -9 C-38 -9 -42 -7 -43 -4 C-44 0 -40 2 -36 1 C-33 4 -28 4 -25 2 C-22 4 -17 4 -14 2 L14 1" {L} stroke-width="1.8" opacity=".85"/>'
    kk += f'<path d="M-33 -9 C-30 -7 -28 -4 -28 -1 M-22 -12 C-19 -9 -17 -5 -17 -1 M-43 -3 l-6 3 M-36 1 l-6 3 M-25 2 l-5 4" {L} stroke-width="1.7"/>'
    kk += f'<path d="M20 0 L40 -1 M-3 -7 C-8 -6 -8 -2 -4 -1" {L} stroke-width="1.6" opacity=".7"/>'
    for y in range(-156, -60, 16):
        kk += f'<path d="M{-27 - (y + 160) * .05:.0f} {y} l2 7" {L} stroke-width="1.2" opacity=".5"/>'
    kk += (f'<g transform="translate(-7 17)"><path d="M-49 -137 l-3 9 M-46 -138 l-1 10 M-42 -140 l2 9 M-44 -150 C-48 -146 -50 -140 -48 -136" {L} stroke-width="1.8"/></g>'
           f'<path d="M-49 -137 l-3 11 M-46 -138 l-1 12 M-42 -140 l2 11" {L} stroke-width="2"/>'
           f'<path d="M-2 -192 C-14 -190 -24 -180 -30 -166 C-34 -158 -38 -152 -44 -150 C-48 -146 -50 -140 -48 -136" {L} stroke-width="1.7" opacity=".8"/>'
           f'<path d="M-36 -144 C-30 -148 -24 -156 -18 -164" {L} stroke-width="1.3" opacity=".6"/>')
    kk += ('<g class="m-cabeca">'
           '<path d="M-1 -246 C-7 -252 -22 -251 -28 -243 C-31 -236 -25 -231 -16 -232 C-6 -234 1 -240 -1 -246Z" fill="' + AZUL + '"/>'
           f'<circle cx="{-16 + olhar}" cy="-241" r="3.2" fill="{CREME}"/><circle cx="{-17.2 + olhar}" cy="-242.2" r="1.3" fill="#fff"/>'
           '<path d="M5 -249 C15 -253 21 -243 16 -232 C13 -238 10 -244 5 -249Z" fill="' + AZUL + '"/>'
           '<path d="M-61 -225 C-61 -229 -56 -230 -53 -227 C-52 -223 -55 -220 -59 -221Z" fill="' + AZUL + '"/>'
           f'<path d="M-53 -218 L-42 -216" {L} stroke-width="1.5"/>'
           f'<path d="M-57 -228 C-48 -236 -38 -246 -28 -252 C-16 -264 4 -266 14 -252" {L} stroke-width="1.8" opacity=".75"/>'
           f'<path d="M22 -236 C22 -226 18 -214 10 -208" {L} stroke-width="1.6" opacity=".6"/>'
           f'<path d="M-36 -222 l-2 4 M-40 -221 l-2 4" {L} stroke-width="1" opacity=".5"/></g>')
    s += chave(k, kk)
    s += camada(k, f'<g class="m-cabeca"><path d="M-22 -252 C-12 -259 2 -259 9 -252 C0 -255 -12 -253 -22 -247Z" fill="#fff6e0"/></g>', 0, 0, .9)
    return separar('<g style="isolation:isolate">' + s + '</g>', parte)


# ---------- o suricato andando nas quatro patas ----------
CORPO4 = "M-66 -96 C-44 -100 -22 -88 8 -90 C40 -94 74 -88 86 -64 C92 -48 86 -34 74 -30 C40 -22 -10 -22 -42 -30 C-60 -38 -72 -54 -72 -72Z"
CAUDA4 = "M76 -76 C98 -82 108 -104 106 -132 C105 -150 110 -164 120 -174 C114 -156 115 -144 114 -128 C113 -96 104 -70 80 -54Z"
FRENTE4 = "M-60 -58 C-48 -62 -36 -52 -37 -38 C-38 -26 -42 -16 -42 -8 C-40 -5 -41 -1 -45 0 L-66 0 C-69 -3 -66 -7 -58 -8 C-56 -20 -62 -32 -65 -44Z"
TRAS4 = "M42 -68 C60 -78 88 -66 86 -44 C84 -30 72 -26 68 -16 C68 -10 72 -6 68 0 L38 0 C35 -4 40 -8 50 -9 C54 -16 46 -24 42 -34 C38 -46 36 -60 42 -68Z"


def suricato4(k, passo=10):
    """Mesma espécie, de perfil, caminhando: costas arqueadas com faixas, cauda erguida de ponta escura."""
    L = f'stroke="{AZUL}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    longe = camada(k, f'<g fill="{PELO_E}"><g transform="translate({passo + 6} 0)"><path d="{FRENTE4}"/></g><g transform="translate({-passo - 12} 0)"><path d="{TRAS4}"/></g></g>', 1, 1)
    s = camada(k, f'<path d="{CAUDA4}" fill="{PELO}"/><path d="{CORPO4}" fill="{PELO}"/><path d="M-60 -44 C-30 -30 30 -28 66 -36 C40 -22 -10 -22 -42 -30Z" fill="{PELO_C}"/><path d="{FRENTE4}" fill="{PELO}"/><path d="{TRAS4}" fill="{PELO}"/>', 2, 1, 1, "normal")
    fx = "".join(f'<path d="M{x - 3} {y} C{x + 3} {y + 8} {x + 5} {y + 18} {x + 1} {y + 26} C{x + 9} {y + 18} {x + 9} {y + 6} {x + 4} {y - 2}Z"/>' for x, y in ((-18, -86), (-2, -88), (14, -89), (30, -90), (46, -88), (60, -82)))
    s += camada(k, f'<g fill="{PELO_E}">{fx}</g>', -1, 1, .85)
    s += camada(k, retic(k, "M-42 -30 C-10 -22 40 -22 74 -30 C86 -34 90 -48 86 -62 C78 -44 50 -36 20 -36 C-10 -36 -34 -38 -42 -30Z", op=.45) + retic(k, "M84 -44 C82 -30 72 -26 68 -16 C68 -10 72 -6 68 0 L58 0 C58 -14 66 -28 76 -40Z", op=.5))
    kk = (f'<path d="M106 -132 C105 -150 110 -164 120 -174 C114 -156 115 -144 114 -132Z" fill="{AZUL}"/>'
          f'<path d="M-46 -98 C-24 -90 -8 -90 8 -90 C40 -94 74 -88 86 -64" {L} stroke-width="1.7" opacity=".7"/>'
          f'<path d="M42 -68 C36 -60 38 -46 42 -34 C46 -24 54 -16 50 -9 C40 -8 35 -4 38 0 H68" {L} stroke-width="1.7" opacity=".8"/>'
          f'<path d="M-37 -38 C-38 -26 -42 -16 -42 -8 C-40 -5 -41 -1 -45 0 H-66" {L} stroke-width="1.7" opacity=".8"/>'
          f'<path d="M-66 -1 l-6 2 M-62 -4 l-7 2 M38 -1 l-6 2 M42 -5 l-7 2" {L} stroke-width="1.8"/>')
    s += chave(k, kk)
    cab = suricato(k, 0, "cabeca")
    return f'<g style="isolation:isolate">{longe}{s}<g transform="translate(-62 122)">{cab}</g></g>'
