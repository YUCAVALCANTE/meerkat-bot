#!/usr/bin/env python3
"""Gera index.html (o jogo, no endereço raiz) e 404.html, com a arte dos bichos e os ícones embutidos.

  python3 ferramentas/gerar_pagina.py             # regrava
  python3 ferramentas/gerar_pagina.py --conferir  # falha se estiver desatualizado (CI)
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
URL = "https://yucavalcante.com/raccoon-ml/"
VERSAO = "1"
TITULO = "Curso de machine learning grátis, com Python · Raccoon.ml"
DESC = "Aprenda machine learning de graça e jogando, com Python e scikit-learn de verdade no navegador: baseline, dados sem vazamento, regressão, árvores, SVM, métricas, validação cruzada e pipelines. 18 mundos."
OG_ALT = "Mão-pelada de papel recortado na bancada de um laboratório de manguezal à noite, com uma prancha de pontos alfinetados e o nome Raccoon.ml."
SUPABASE = "https://mssudkzjvzbbdnlwnxso.supabase.co"
CSP = (f"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; worker-src 'self'; "
       f"connect-src 'self' {SUPABASE} https://*.goatcounter.com; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
e = lambda s: html.escape(s, quote=True)


def cabeca(titulo, desc, url, raiz="", tipo="website", extra=""):
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#1b2150">
<meta name="color-scheme" content="light">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{url}">
<link rel="icon" href="{raiz}img/icone.svg" type="image/svg+xml">
<link rel="icon" href="{raiz}img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="{raiz}img/apple-touch-icon.png">
<link rel="manifest" href="{raiz}manifest.webmanifest">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{URL}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT)}">
<meta name="twitter:card" content="summary_large_image">
{extra}"""


def mundos():
    return json.loads((RAIZ / "conteudo/jogo/mundos.json").read_text(encoding="utf-8"))["mundos"]


def json_ld():
    d = {"@context": "https://schema.org", "@type": "Course", "name": TITULO, "description": DESC, "url": URL, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True,
         "educationalLevel": "Intermediário", "coursePrerequisites": "Noções de Python: variáveis, listas, funções e condições",
         "teaches": ["Machine learning", "Python", "scikit-learn", "Baseline", "Divisão treino, validação e teste", "Vazamento de dados", "Regressão linear e regularização", "Classificação", "Árvores de decisão e florestas aleatórias", "SVM", "Naive Bayes", "K-means", "PCA", "Métricas de avaliação", "Validação cruzada", "Pipelines", "Classes desbalanceadas", "Interpretabilidade", "Séries temporais", "Mudança de distribuição"],
         "image": URL + "img/og.png", "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"},
         "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"}, "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": "PT14H"}, "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
         "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']}: {m['titulo']['pt']}", "description": m["competencia"]["pt"]} for m in mundos()]}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def simbolos():
    s = (RAIZ / "img/ui/icones.svg").read_text(encoding="utf-8").strip()
    s = s.replace('symbol id="', 'symbol id="i-')
    return re.sub(r"^<svg[^>]*>", '<svg class="simbolos" width="0" height="0" aria-hidden="true" focusable="false">', s)


def bichos():
    return "\n".join(f'<template id="tpl-{q}">{(RAIZ / f"img/bichos/{q}.svg").read_text(encoding="utf-8").strip()}</template>' for q in ("raccoon", "nina", "tavares"))


def pagina():
    ms = "".join(f"<li><b>{e(m['titulo']['pt'])}</b>: {e(m['competencia']['pt'])}.</li>" for m in mundos())
    pre = '<link rel="preload" href="fontes/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="fontes/source-serif-4-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>'
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
{cabeca(TITULO, DESC, URL, extra=pre)}
<link rel="stylesheet" href="css/jogo.css?v={VERSAO}">
<link rel="modulepreload" href="js/jogo/app.js">
<script type="application/ld+json">{json_ld()}</script>
</head>
<body>
<!-- Gerado por ferramentas/gerar_pagina.py. Não edite à mão. -->
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="envelope vazio">
    <h1>Raccoon.ml: curso de machine learning com Python, grátis</h1>
    <p>{e(DESC)}</p>
    <ol>{ms}</ol>
    <p><a href="ementa/">Ementa completa</a> · <a href="aulas/">Aulas abertas</a> · <a href="/code-fauna/">Todos os jogos da Code Fauna</a></p>
    <noscript><p><b>O jogo precisa de JavaScript.</b> A ementa e as aulas abertas funcionam sem ele.</p></noscript>
  </div>
</main>
<div id="anuncio" class="visualmente-oculto" role="status" aria-live="polite"></div>
{simbolos()}
{bichos()}
<script type="module" src="js/jogo/app.js"></script>
<script src="/code-fauna/js/medicao.js" defer></script>
</body>
</html>
"""


def pagina_404():
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
{cabeca("Ficha perdida · Raccoon.ml", "Esta página não existe no Raccoon.ml.", URL, "/raccoon-ml/").replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"', 1)}
<link rel="stylesheet" href="/raccoon-ml/css/jogo.css?v={VERSAO}">
</head>
<body>
<header class="topo"><div class="envelope topo-linha"><a class="voltar-cf" href="/code-fauna/" aria-label="Voltar para a Code Fauna"><span aria-hidden="true">&lt;</span><span class="vt" aria-hidden="true"> Code Fauna</span></a><a class="marca" href="/raccoon-ml/">Raccoon<b>.ml</b></a></div></header>
<main class="envelope pagina">
  <img src="/raccoon-ml/img/bichos/raccoon.svg" alt="" width="390" height="256">
  <h1>Ficha perdida</h1>
  <p class="lead">Este endereço não existe no catálogo. Nem a baseline acertaria esta.</p>
  <p class="lead" lang="en">This address is not in the catalogue. Not even the baseline would get this one right.</p>
  <p><a class="btn primario" href="/raccoon-ml/">Voltar ao jogo / Back to the game</a></p>
</main>
<script src="/code-fauna/js/medicao.js" defer></script>
</body>
</html>
"""


def main():
    ruins = []
    for nome, txt in {"index.html": pagina(), "404.html": pagina_404()}.items():
        p = RAIZ / nome
        if "--conferir" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(nome)
        else:
            p.write_text(txt, encoding="utf-8")
    if ruins:
        sys.exit("Desatualizado (rode python3 ferramentas/gerar_pagina.py): " + ", ".join(ruins))
    print("página em dia" if "--conferir" in sys.argv else "index.html e 404.html gravados")


if __name__ == "__main__":
    main()
