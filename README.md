# Meerkat.bot

**Build it. Watch it.** · Monte. E fique de olho.

Curso de aplicações com IA, RAG e agentes em Python, grátis e jogável no navegador. Na oficina de serigrafia dos suricatos, o Meerkat (suricato, vigia), o Tico (esquilo-da-terra-do-cabo, aprendiz) e a Dona Ocre (calau-de-bico-amarelo, mentora) montam assistentes em camadas e ficam de vigia: de onde veio a resposta, quem aprovou a ação, quanto custou.

Jogar: https://yucavalcante.com/meerkat-bot/ · Ementa: https://yucavalcante.com/meerkat-bot/ementa/ · Aulas abertas: https://yucavalcante.com/meerkat-bot/aulas/

Faz parte da [Code Fauna](https://yucavalcante.com/code-fauna/). O currículo segue o [GDD do Meerkat.bot](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/meerkat-bot.md) no hub.

## O que tem

- **10 mundos em 4 atos**: triagem (regra, busca ou modelo), chamadas e custo, instrução e saída estruturada, conversa e memória, busca semântica e híbrida, RAG com fonte e GraphRAG, ferramentas e MCP, agentes com limites e graph engineering, avaliação e segurança, e o assistente final.
- **52 lições, 9 missões e o projeto final, com 201 exercícios**: cartões curtos, perguntas, bancadas (rastro da falha, montar o contexto, recortar documentos, cancela de aprovação, orçamento, busca híbrida, corte, mapa de relações, mapa de etapas) e Python de verdade no navegador (Pyodide, num worker).
- **Painel do turno**: cada chamada, busca, ferramenta, espera e falha que o código provocou, com tokens, custo e motivo da parada.
- **Projeto final** com rubrica (arquitetura, fundamentação, limites, avaliação; nota mínima 75) e download de `assistente.py`, `meerkat.py` e `README.md`.
- XP, níveis, sequência de dias, revisão espaçada, caderno de conceitos, carimbos, diagnóstico "Já sei um pouco", sons e certificado com código de validação (conta Code Fauna).
- Português e inglês em tudo; acessibilidade WCAG 2.2 AA testada no CI (ver `ACESSIBILIDADE.md`).

Fronteiras: colocar em produção, monitorar e lidar com deriva é assunto do Orca.ml; usar IA no trabalho, sem programar, é do Lynx.ai.

## O modelo simulado

`js/python/meerkat.py` é um SDK de mentira com a forma dos de verdade: `client.create(...)`, tokens, preço em créditos, motivo de parada, ferramentas, esquema, cache, erros 400, 429 e 503. Ele roda no navegador e responde sempre igual, para as missões poderem ser conferidas. Nada é enviado a serviço de IA e o jogo nunca pede chave de API. Preços e limites são do simulador; os conceitos valem para qualquer fornecedor.

## Como rodar e testar

```bash
python3 -m http.server 8765               # na raiz do repositório
npm i --no-save playwright axe-core
mkdir -p code-fauna/js && printf '' > code-fauna/js/medicao.js   # contador comum do hub, vazio no teste local
node testes/e2e.js http://localhost:8765/           # ementa, aulas, 404, celular, movimento reduzido
node testes/jogo.mjs http://localhost:8765/         # joga as 62 unidades (PYODIDE=/pasta usa uma cópia local do Pyodide)
node testes/conta.mjs http://localhost:8765/        # biblioteca de login e fluxo da conta
node testes/acessibilidade.mjs http://localhost:8765/
python3 testes/solucoes.py                          # roda cada solução em português e em inglês
```

## Onde fica cada coisa

- Lições e missões: `ferramentas/mundos/m01.py` a `m10.py` (regras em `ferramentas/AUTORIA.md`); `python3 ferramentas/gerar_conteudo.py` grava `conteudo/jogo/`.
- Página do jogo e 404: `ferramentas/gerar_pagina.py`; ementa: `ferramentas/gerar_ementa.py` (textos em `ementa/fonte/`); aulas abertas: `ferramentas/gerar_aulas.py`.
- Arte (cenas, bichos, ícones): `python3 ferramentas/arte/renderizar.py`.
- Jogo: `js/jogo/`, Python no navegador: `js/python/`, estilo: `css/jogo.css`.
- Banco (Supabase): `supabase/esquema.sql` (tabela `progresso_bot`, certificado `bot`, sigla MKT, mínimo 60: as duas lições de janeiro de 2027, marcadas com `nova=True`, não contam para o certificado nem trancam o caminho).

Todos os geradores têm `--conferir`, que o CI usa para barrar página desatualizada. Não edite HTML gerado à mão.

## Créditos

- As lojas, a biblioteca, o condomínio e todos os documentos das lições são inventados para ensinar.
- Fontes: Archivo Black, Work Sans e JetBrains Mono, sob SIL Open Font License (`fontes/LICENCA-*.txt`).
- Pyodide (MPL-2.0) e supabase-js (MIT, `js/vendor/`).

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Nome e logo seguem a política de marca da Code Fauna.
