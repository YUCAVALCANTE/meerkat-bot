# Como contribuir

1. Abra uma issue contando o que quer mudar (erro de conteúdo, tradução, acessibilidade, ideia de lição).
2. Faça um fork, crie uma branch com nome descritivo e mande um pull request para a `main`.
3. Onde fica cada coisa:
   - regras de autoria (história, pedagogia, formato dos exercícios): `ferramentas/AUTORIA.md`;
   - lições e missões: `ferramentas/mundos/m01.py` a `m18.py` (rode `python3 ferramentas/gerar_conteudo.py` para regravar `conteudo/jogo/`);
   - códigos das missões: `python3 testes/solucoes.py` confere cada solução com as bibliotecas instaladas (`pip install numpy==2.0.2 pandas==2.2.3 scikit-learn==1.6.1`, as versões do Pyodide);
   - ementa: textos em `ementa/fonte/` e `python3 ferramentas/gerar_ementa.py`;
   - aulas abertas: `python3 ferramentas/gerar_aulas.py` (títulos de busca em `ferramentas/aulas_seo.py`);
   - página do jogo e 404: `python3 ferramentas/gerar_pagina.py`; arte: `python3 ferramentas/arte/gerar_arte.py`;
   - o jogo: `js/jogo/`, `js/python/` e `css/jogo.css`.
4. Sirva a pasta (`python3 -m http.server 8765`), instale `npm i --no-save playwright axe-core` e rode os testes do README. O check `conteudo` do CI precisa passar.

Regras de conteúdo: todo texto em português e inglês; toda medida e todo eixo dizem a unidade; toda comparação de modelo traz a baseline; dado inventado aparece como inventado; três pistas por exercício (pergunta, onde olhar, exemplo resolvido); cor nunca como único sinal; tudo jogável só com teclado. O currículo segue o GDD do Raccoon.ml no hub da Code Fauna: mudanças de currículo começam lá.

Ao contribuir, você concorda em licenciar o código sob AGPL-3.0 e o conteúdo sob CC BY-NC-SA 4.0.
