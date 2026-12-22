# Meerkat.bot

**Build it. Watch it.**

Na oficina dos suricatos, cada pedido vira um assistente montado em camadas: modelo, memória, busca, ferramentas e avaliação. Depois vem o turno de vigia, para achar resposta sem fonte e ação que precisava de aprovação.

Site da ementa: https://yucavalcante.com/meerkat-bot/

O jogo ainda está em desenho. Este repositório guarda, por enquanto, o site com a ementa do curso (10 mundos, em português e inglês), montado a partir do [GDD do Meerkat.bot](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/meerkat-bot.md) no repositório da [Code Fauna](https://yucavalcante.com/code-fauna/).

## Como mexer no site

- Textos (PT e EN), mundos, atos e personagens: `conteudo/site.json`.
- Arte (mascote, fundo, personagens): `conteudo/arte/*.svg`; ícones dos mundos: `conteudo/icones.json`.
- Cores, fontes e animações do jogo: `css/tema.css`. Estrutura comum: `css/estilo.css`.
- Depois de mudar o conteúdo: `python3 scripts/gerar.py` (escreve o `index.html`; não edite o HTML à mão).
- Acessibilidade: `python3 -m http.server 8000` e `node testes/acessibilidade.mjs` (precisa de `playwright` e `axe-core`). O CI roda as duas conferências em todo PR.

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Nome e logo seguem a política de marca da Code Fauna.
