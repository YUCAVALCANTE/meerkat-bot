#!/usr/bin/env python3
"""Imprime a arte do jogo: cenas dos mundos, cena da capa, bichos (corpo e cabeça separados, para se mexerem) e ícones.

  python3 ferramentas/arte/renderizar.py            # tudo
  python3 ferramentas/arte/renderizar.py m03 capa   # só o que começa com esses nomes

Precisa do Playwright (Chromium) e do Pillow. A arte nasce em SVG com filtros de tinta e sai em WebP, leve para o celular.
"""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
from ajudantes import calau, esquilo  # noqa: E402
from cena import cena  # noqa: E402
from mundos import CENAS, chao_licao, monte_lado  # noqa: E402
from seri import AZUL, CORAL, PAPEL, ROSA, AREIA, camada, defs  # noqa: E402
from suricato import suricato, suricato4  # noqa: E402

SO = [a for a in sys.argv[1:] if not a.startswith("-")]
quer = lambda n: not SO or any(n.startswith(s) for s in SO)
CAIXA = {"meerkat": ("-70 -275 230 285", suricato), "tico": ("-130 -232 250 240", lambda k, *a: esquilo(k, *a[1:])), "ocre": ("-130 -200 260 290", lambda k, *a: calau(k, *a[1:]))}


def svg(vb, m, k="b"):
    return f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">{defs(k)}{m}</svg>'


def fonte(arq, nome):
    d = base64.b64encode((RAIZ / "fontes" / arq).read_bytes()).decode()
    return f"@font-face{{font-family:'{nome}';src:url(data:font/woff2;base64,{d})}}"


def icone(folga=0):
    """A cabeça do vigia contra o sol: o ícone do jogo."""
    k = "ic"
    m = f'<rect width="512" height="512" rx="{0 if folga else 96}" fill="{AZUL}"/><g transform="translate({folga} {folga}) scale({(512 - 2 * folga) / 512})">'
    m += camada(k, f'<circle cx="268" cy="262" r="214" fill="{ROSA}"/>', 0, 0, 1, "normal") + camada(k, f'<circle cx="274" cy="268" r="160" fill="{AREIA}"/>', 0, 0, 1, "normal")
    m += camada(k, f'<path d="M54 262 A214 214 0 0 0 482 262Z" fill="url(#{k}-retc)" opacity=".4"/>')
    clip = '<clipPath id="ic-c"><rect width="512" height="512" rx="96"/></clipPath>'
    m += f'</g>{clip}<g clip-path="url(#ic-c)"><g transform="translate(296 {900 if folga else 930}) scale({3.0 if folga else 3.25})">{suricato(k)}</g></g>'
    return svg("0 0 512 512", m, k)


def og():
    fs = fonte("archivo-black-latin-400-normal.woff2", "Archivo Black") + fonte("work-sans-latin-600-normal.woff2", "Work Sans")
    return (f'<style>{fs}*{{margin:0}}.t{{position:absolute;left:64px;top:44px;font:400 92px/1 "Archivo Black";color:{AZUL};text-shadow:5px 5px 0 {ROSA};letter-spacing:-2px}}.t b{{color:{CORAL};font-weight:400}}'
            f'.s{{position:absolute;left:68px;top:158px;width:500px;font:600 30px/1.32 "Work Sans";color:{AZUL}}}</style>'
            f'<div style="position:relative;width:1200px;height:630px;overflow:hidden;background:{PAPEL}"><div style="position:absolute;inset:0">{cena("og", "0 100 1440 756").replace("<svg ", "<svg style=display:block;width:1200px;height:630px ")}</div>'
            '<p class="t">Meerkat<b>.bot</b></p><p class="s">Aplicações com IA, busca e agentes. Em Python, jogando, de graça.</p></div>')


def main():
    trabalhos, saidas = [], []
    tmp = Path(tempfile.mkdtemp())

    def pede(nome, conteudo, w, h, destino, largura, qual=82, html=False):
        if not quer(nome):
            return
        s, p = tmp / f"{nome}.svg", tmp / f"{nome}.png"
        s.write_text(conteudo, encoding="utf-8")
        trabalhos.append({"svg": str(s), "png": str(p), "w": w, "h": h, **({"html": conteudo} if html else {})})
        saidas.append((p, RAIZ / destino, largura, qual))

    for n, fn in CENAS.items():
        pede(n, fn(), 1120, 840, f"img/cenas/{n}.webp", 960)
    pede("capa", cena("cp", mascote=False), 2160, 1290, "img/cenas/capa.webp", 1920)
    pede("capa-cel", cena("cc", "640 40 800 800", False, ((760, 768, .75), (912, 792, .55)), True), 1080, 1080, "img/cenas/capa-cel.webp", 900)
    for q, (vb, fn) in CAIXA.items():
        _, _, w, h = map(float, vb.split())
        for parte in (None, "corpo", "cabeca"):
            nome = q + (f"-{parte}" if parte else "")
            pede(nome, svg(vb, fn("b", 0, parte)), int(w * 4), int(h * 4), f"img/bichos/{nome}.webp", int(w * 2.4), 88)
    pede("monte", monte_lado(), 1080, 920, "img/cenas/monte.webp", 620, 86)
    pede("chao", chao_licao(), 2880, 480, "img/cenas/chao.webp", 1440, 52)
    pede("chao-frente", chao_licao("cf", True), 2880, 220, "img/cenas/chao-frente.webp", 1440, 52)
    pede("andando", svg("-140 -186 280 190", suricato4("b").replace(f'fill="{AZUL}"', 'fill="#7a5540"', 1)), 1120, 760, "img/bichos/andando.webp", 620, 88)
    pede("icone", icone(), 512, 512, "img/icone-512.png", 512)
    pede("icone-192", icone(), 384, 384, "img/icone-192.png", 192)
    pede("icone-48", icone(), 384, 384, "img/favicon-48.png", 48)
    pede("icone-mask", icone(52), 512, 512, "img/icone-maskable-512.png", 512)
    pede("icone-apple", icone(20), 512, 512, "img/apple-touch-icon.png", 180)
    pede("og", og(), 1200, 630, "img/og.png", 1200, html=True)
    lista = tmp / "lista.json"
    lista.write_text(json.dumps(trabalhos))
    subprocess.run(["node", str(AQUI / "render.mjs"), str(lista)], check=True)
    for p, d, larg, qual in saidas:
        im = Image.open(p)
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        d.parent.mkdir(parents=True, exist_ok=True)
        if d.suffix == ".webp":
            im.save(d, quality=qual, method=6)
        else:
            (im.convert("RGB") if d.name in ("og.png", "apple-touch-icon.png", "icone-maskable-512.png") else im).quantize(128 if d.name != "og.png" else 256).save(d)
        print(f"{d.relative_to(RAIZ)}  {im.width}x{im.height}  {d.stat().st_size // 1024} KB")
    if quer("vigia"):
        vigia()
    if quer("selos"):
        selos()


# o recorte de cada carimbo: um motivo inteiro da cena (x, y e lado do quadrado, na imagem de 960 x 720)
SELOS = {1: (555, 15, 390), 2: (535, 110, 420), 3: (15, 70, 500), 4: (470, 215, 450), 5: (330, 245, 370), 6: (315, 200, 440),
         7: (478, 70, 370), 8: (530, 180, 420), 9: (75, 240, 450), 10: (205, 130, 480)}


def selos():
    """Os carimbos da coleção, cada um com o seu enquadramento."""
    pasta = RAIZ / "img/selos"
    pasta.mkdir(exist_ok=True)
    for n, (x, y, lado) in SELOS.items():
        cena_n = Image.open(RAIZ / f"img/cenas/m{n:02d}.webp").convert("RGB")
        cena_n.crop((x, y, x + lado, y + lado)).resize((240, 240), Image.LANCZOS).save(pasta / f"m{n:02d}.webp", quality=84, method=6)


def vigia():
    """A cena do topo da ementa: a capa já impressa, com o suricato em cima do cupinzeiro."""
    bicho = Image.open(RAIZ / "img/bichos/meerkat.webp").convert("RGBA")
    # capa, saída, topo do cupinzeiro, altura do suricato e meio dos pés (em pontos da capa)
    for capa, saida, topo, alto, meio in (("capa", "vigia", 737, 470, 1534), ("capa-cel", "vigia-cel", 577, 400, 568)):
        fundo = Image.open(RAIZ / f"img/cenas/{capa}.webp").convert("RGBA")
        if saida == "vigia":  # a marca de registro ficaria cortada na beira da página: papel liso no lugar
            fundo.paste(fundo.crop((1720, 25, 1790, 95)), (1826, 25))
        escala = alto / bicho.height
        fundo.alpha_composite(bicho.resize((round(bicho.width * escala), alto), Image.LANCZOS), (round(meio - 228 * escala), round(topo - 677 * escala)))
        fundo.convert("RGB").save(RAIZ / f"img/cenas/{saida}.webp", quality=86, method=6)


if __name__ == "__main__":
    main()
