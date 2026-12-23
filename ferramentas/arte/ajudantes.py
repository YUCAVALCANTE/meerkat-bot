"""Ajudantes do Meerkat.bot, na mesma serigrafia: esquilo-terrícola-do-cabo (aprendiz) e calau-de-bico-amarelo (mentor).
Os dois vivem no Kalahari junto dos suricatos; o calau até fica de vigia com eles."""
from seri import *
from suricato import separar
L = f'stroke="{AZUL}" fill="none" stroke-linecap="round" stroke-linejoin="round"'

def esquilo(k, parte=None):
    """Esquilo-terrícola-do-cabo: em pé nas quatro patas, cauda chata e peluda erguida como guarda-sol,
    listra branca no flanco, anel branco no olho, orelhas pequenas, garras compridas."""
    CORPO = ("M-58 -60 C-48 -78 -10 -84 24 -80 C52 -76 70 -62 72 -42 C72 -26 60 -18 44 -18 L-30 -18 "
             "C-48 -20 -60 -34 -58 -60Z")
    CAB = ("M-52 -64 C-60 -80 -78 -86 -94 -80 C-104 -76 -112 -66 -114 -58 C-112 -52 -104 -50 -94 -50 "
           "C-80 -48 -64 -46 -54 -50Z")
    CAUDA = ("M58 -58 C86 -80 104 -120 92 -160 C80 -196 40 -210 4 -200 C-16 -194 -26 -180 -20 -166 "
             "C0 -168 26 -166 40 -150 C52 -136 46 -104 36 -76Z")
    FRANJA = ("M92 -160 C80 -196 40 -210 4 -200 C-16 -194 -26 -180 -20 -166 C-34 -180 -22 -208 6 -214 "
              "C50 -224 100 -204 108 -160 C114 -126 100 -92 74 -64 C96 -94 102 -128 92 -160Z")
    # patas: a de trás dobra no joelho e no calcanhar e pisa com o pé comprido; a da frente desce do ombro até a mão
    ATRAS = "M34 -40 C50 -46 66 -40 66 -28 C66 -20 70 -14 76 -10 C78 -6 74 -2 68 -1 L46 0 C40 0 40 -6 46 -7 L56 -9 C48 -14 38 -20 34 -28Z"
    FRENTE = "M-50 -52 C-36 -56 -24 -48 -25 -36 C-26 -26 -32 -18 -34 -8 C-34 -4 -36 -1 -41 0 L-55 0 C-60 -1 -59 -6 -54 -7 L-47 -9 C-46 -18 -52 -26 -54 -36Z"
    COXA = "M22 -56 C30 -74 58 -78 70 -62 C78 -50 74 -36 64 -28 C58 -23 58 -18 62 -13 C66 -8 64 -2 58 -1 L28 0 C20 0 19 -6 26 -8 L42 -10 C44 -16 38 -20 32 -26 C24 -34 18 -44 22 -56Z"
    LONGE = f'<g transform="translate(-34 0)"><path d="{ATRAS}"/></g><g transform="translate(13 0)"><path d="{FRENTE}"/></g>'
    PERTO = f'<path d="{COXA}"/><path d="{FRENTE}"/>'
    s = camada(k, f'<path d="{CAUDA}" fill="#b47a4a"/><path d="{FRANJA}" fill="{CREME}"/>'
                  f'<path d="{CORPO}" fill="#c78d5a"/><path d="M-56 -46 C-40 -30 10 -24 60 -30 C52 -20 44 -18 40 -18 L-30 -18 C-44 -20 -54 -30 -56 -46Z" fill="{CREME}"/>'
                  f'<path d="M-50 -58 C-20 -54 20 -54 64 -50 C40 -46 -10 -46 -46 -50Z" fill="#fbf3e1"/>'
                  f'<g class="m-cabeca"><path d="{CAB}" fill="#c78d5a"/><path d="M-110 -58 C-100 -56 -86 -54 -72 -52 C-84 -48 -100 -48 -110 -54Z" fill="{CREME}"/></g>', 2, 1, 1, "normal")
    s += camada(k, f'<g fill="{PELO_E}" opacity=".8"><path d="M58 -58 C86 -80 104 -120 92 -160 C88 -120 76 -90 50 -66Z"/>'
                   '<path d="M-50 -72 C-20 -84 30 -82 60 -68 C30 -76 -20 -76 -48 -66Z"/>'
                   '<path d="M2 -192 C30 -198 62 -190 80 -170 C66 -186 36 -196 6 -198Z"/></g>', -1, 1, .8)
    s += camada(k, retic(k, "M44 -18 C60 -18 72 -26 72 -42 C66 -30 56 -26 40 -26Z", op=.6)
                   + retic(k, "M36 -76 C52 -110 54 -140 40 -152 C46 -128 44 -100 30 -80Z", op=.45)
                   + '<g class="m-cabeca">' + retic(k, "M-54 -50 C-64 -46 -80 -48 -94 -50 C-80 -44 -64 -42 -52 -44Z", op=.5) + '</g>')
    kk = (''
          f'<path d="M-58 -60 C-48 -78 -10 -84 24 -80 C52 -76 70 -62 72 -42" {L} stroke-width="1.6" opacity=".7"/>'
          f'<g class="m-cabeca"><path d="M-114 -58 C-112 -66 -104 -76 -94 -80 C-80 -86 -62 -80 -54 -66" {L} stroke-width="1.6" opacity=".7"/>'
          '<circle cx="-86" cy="-68" r="7" fill="#fbf3e1"/><circle cx="-87" cy="-68" r="4.6" fill="' + AZUL + '"/><circle cx="-88.5" cy="-69.5" r="1.4" fill="#fff"/>'
          '<path d="M-66 -78 C-64 -88 -56 -88 -56 -78Z" fill="' + PELO_E + '"/><path d="M-66 -78 C-64 -88 -56 -88 -56 -78" ' + L + ' stroke-width="1.5"/>'
          '<path d="M-116 -58 C-116 -62 -112 -62 -110 -59 C-110 -56 -113 -55 -116 -56Z" fill="' + AZUL + '"/>'
          f'<path d="M-112 -54 L-102 -52 M-104 -58 l14 -2 M-104 -56 l14 2" {L} stroke-width="1" opacity=".6"/></g>')
    for x in range(-14, 100, 9):
        kk += f'<path d="M{x} {-206 + abs(x - 44) * .45:.0f} l{(x - 40) * .1:.1f} -9" {L} stroke-width="1.2" opacity=".55"/>'
    longe = camada(k, f'<g fill="#9a6238">{LONGE}</g>', 1, 1)
    perto = camada(k, f'<g fill="#c78d5a">{PERTO}</g>', 2, 1, 1, "normal") + camada(k, retic(k, "M70 -62 C78 -50 74 -36 64 -28 C58 -23 58 -18 62 -13 C54 -18 52 -26 58 -34 C64 -42 68 -52 70 -62Z", op=.55), -1, 1)
    garras = "".join(f'M{x} -5 l-5 5 ' for x in (-55, -50, -45, 26, 32, 38))
    kp = chave(k, f'<path d="M22 -56 C30 -74 58 -78 70 -62 C78 -50 74 -36 64 -28 C58 -23 58 -18 62 -13 C66 -8 64 -2 58 -1 L28 0 C20 0 19 -6 26 -8 L42 -10 C44 -16 38 -20 32 -26" {L} stroke-width="1.7" opacity=".85"/>'
                  f'<path d="M-25 -40 C-26 -26 -32 -18 -34 -8 C-34 -4 -36 -1 -41 0 L-55 0 C-60 -1 -59 -6 -54 -7 L-47 -9 C-46 -18 -52 -26 -54 -36" {L} stroke-width="1.7" opacity=".85"/>'
                  f'<path d="{garras}" {L} stroke-width="1.5"/><path d="M-14 0 l-5 1 M-22 1 l-4 0 M24 1 l-5 0" {L} stroke-width="1.4" opacity=".7"/>')
    if parte == "cabeca":
        return f'<g style="isolation:isolate" transform="translate(0 -14)">{separar("<g>" + s + chave(k, kk) + "</g>", parte)}</g>'
    if parte:
        s, kk = separar(s, parte), separar(kk, parte)
    return f'<g style="isolation:isolate">{longe}<g transform="translate(0 -14)">{s}{chave(k, kk)}</g>{perto}{kp}</g>'

def calau(k, parte=None):
    """Calau-de-bico-amarelo pousado num galho: bico grande curvo amarelo, cabeça clara com coroa escura,
    asas pretas pintadas de branco, barriga branca e cauda comprida."""
    GALHO = "M-120 4 C-60 -4 20 2 120 -6 L122 4 C40 12 -50 10 -120 14Z"
    CORPO = ("M-20 -150 C-2 -164 26 -160 38 -140 C50 -118 48 -84 36 -56 C30 -40 20 -24 6 -12 "
             "C-6 -10 -16 -16 -22 -30 C-34 -60 -38 -110 -20 -150Z")
    CAUDA = "M6 -30 C20 -6 34 28 46 66 L38 72 L30 64 L24 74 L16 66 C10 30 2 0 -8 -24Z"
    ASA = ("M8 -146 C30 -150 46 -130 46 -100 C46 -70 34 -42 18 -24 C10 -50 6 -80 2 -110 C0 -126 2 -140 8 -146Z")
    CAB = ("M-28 -150 C-30 -170 -18 -186 0 -186 C16 -186 26 -174 24 -158 C22 -146 10 -140 -6 -140 C-18 -140 -26 -144 -28 -150Z")
    BICO = ("M-24 -168 C-44 -172 -66 -164 -84 -140 C-90 -132 -92 -124 -90 -118 C-80 -132 -60 -146 -40 -150 "
            "C-32 -152 -26 -152 -22 -152Z")
    s = camada(k, f'<path d="{GALHO}" fill="#8a6a4a"/><path d="{CAUDA}" fill="#3a3550"/><path d="{CORPO}" fill="#fbf3e1"/>'
                  f'<path d="{ASA}" fill="#3a3550"/><g class="m-cabeca"><path d="{CAB}" fill="#e8e2d6"/><path d="{BICO}" fill="#f2c230"/>'
                  '<path d="M-24 -184 C-10 -192 12 -190 22 -174 C10 -180 -6 -182 -20 -176Z" fill="#3a3550"/></g>', 2, 1)
    s += camada(k, f'<g class="m-cabeca"><path d="M-40 -150 C-56 -146 -76 -132 -90 -118 C-80 -128 -62 -138 -44 -142Z" fill="{CORAL}" opacity=".7"/>'
                   '<path d="M-18 -164 C-12 -168 -6 -168 -2 -164 C-6 -160 -14 -158 -18 -164Z" fill="' + ROSA + '"/></g>', -1, 1)
    spots = "".join(f'<ellipse cx="{x}" cy="{y}" rx="3.4" ry="2.4" fill="#fbf3e1" transform="rotate(-30 {x} {y})"/>'
                    for x, y in [(16, -126), (28, -118), (20, -104), (34, -100), (26, -86), (36, -76), (24, -66), (30, -54), (18, -46), (14, -88), (40, -120), (30, -136)])
    s += camada(k, spots, 0, 0, 1, "normal") + camada(k, retic(k, "M-20 -150 C-36 -110 -32 -60 -22 -30 C-26 -70 -26 -110 -12 -146Z", op=.35)
                   + retic(k, "M-120 4 C-60 -4 20 2 120 -6 L120 0 C20 6 -60 4 -120 10Z", True, .5))
    kk = (f'<path d="M-20 -150 C-38 -110 -34 -60 -22 -30 C-16 -16 -6 -10 6 -12" {L} stroke-width="1.6" opacity=".7"/>'
          f'<g class="m-cabeca"><path d="M-28 -150 C-30 -170 -18 -186 0 -186 C16 -186 26 -174 24 -158" {L} stroke-width="1.6" opacity=".7"/>'
          f'<path d="{BICO}" {L} stroke-width="1.8"/><path d="M-26 -160 C-44 -160 -66 -148 -86 -126" {L} stroke-width="1.2" opacity=".7"/>'
          f'<path d="M-24 -168 C-40 -176 -56 -172 -66 -164 C-50 -168 -36 -168 -24 -164Z" fill="#f2c230" stroke="{AZUL}" stroke-width="1.4"/>'
          '<circle cx="-10" cy="-164" r="4" fill="#f6d36a"/><circle cx="-10" cy="-164" r="2" fill="' + AZUL + '"/></g>'
          f'<path d="M8 -146 C30 -150 46 -130 46 -100 C46 -70 34 -42 18 -24" {L} stroke-width="1.6" opacity=".7"/>'
          f'<path d="M14 -40 C22 -60 30 -90 32 -120 M22 -32 C30 -54 38 -80 40 -110" {L} stroke-width="1.2" opacity=".5"/>'
          f'<path d="M-6 -12 l-8 13 m8 -13 l0 15 m0 -15 l7 13 M10 -14 l-6 14 m6 -14 l2 15 m-2 -15 l9 12" {L} stroke-width="3.2"/>'
          f'<path d="M28 66 C20 30 12 0 4 -20 M38 64 C30 30 20 0 10 -24" {L} stroke-width="1" opacity=".5"/>')
    return separar('<g style="isolation:isolate">' + s + chave(k, kk) + '</g>', parte)
