# Como escrever um mundo do Meerkat.bot

Cada mundo é um arquivo `ferramentas/mundos/mNN.py`. `python3 ferramentas/gerar_conteudo.py` grava `conteudo/jogo/`
e `python3 testes/solucoes.py NN` roda as missões de código daquele mundo, em português e em inglês, com o modelo simulado.

## A história

- **Oficina de serigrafia da colônia**: cada cartaz recebe uma tinta por vez, como uma aplicação de IA recebe suas camadas
  (instrução, memória, documentos, ferramentas, limites). Se uma camada sai do registro, o cartaz inteiro mostra.
- **Meerkat** (`quem="meerkat"`, padrão): suricato (*Suricata suricatta*), o guia. Está sempre de vigia: pergunta de onde veio
  a resposta, quem deixou a ação acontecer e o que houve quando deu errado.
- **Tico** (`quem="tico"`): esquilo-da-terra-do-cabo (*Geosciurus inauris*), o aprendiz. Animado, põe IA em tudo, confia na
  primeira resposta bonita e aprende com o tropeço.
- **Dona Ocre** (`quem="ocre"`): calau-de-bico-amarelo (*Tockus leucomelas*), a mentora. Avisa do alto o que ninguém viu:
  o ataque escondido no documento, o caso que faltou no teste, a conta no fim do mês.

## Fronteiras

- Pôr em produção, monitorar, versionar modelo e cuidar de deriva é do **Orca.ml**. Usar IA no trabalho, sem programar, é do
  **Lynx.ai**. Treinar redes é do **Axolotl.dl**. Aqui se constrói a aplicação.
- Nada de chave de API de verdade, conta em fornecedor ou preço de marca. O conceito vem primeiro; o nome do parâmetro no
  simulador vem com o aviso de que cada fornecedor escreve do seu jeito.

## Pedagogia

- Cada lição ensina uma decisão de engenharia, não um botão: quando usar, quanto custa, como falha, como medir.
- Todo mundo tem código que chama o modelo simulado e pelo menos um caso que dá errado de propósito.
- Avaliação aparece cedo e volta sempre: “funcionou uma vez” não é evidência.
- Resposta sem fonte, ação sem aprovação e laço sem limite são erros, mesmo quando o texto fica bonito.
- Português do Brasil claro, frases curtas, “você”, sem travessão no meio de frase. Inglês natural, não palavra por palavra.
- Três pistas por exercício: uma pergunta, onde olhar, um exemplo resolvido parecido (nunca a resposta).
- Cada opção errada explica o engano. A certa não pode ser sempre a mais longa (`gerar_conteudo.py` mostra o relatório).

## Peças (`ferramentas/base.py`)

- `licao(título, minutos, [ideia(...)], [exercícios], diário, seo=(endereço, título, descrição))`: o `seo` vira a página em `aulas/`.
- Exercícios: `escolha`, `numero`, `codigo` e `banca` com uma das bancadas `b_classificar`, `b_ordenar`, `b_rastro`,
  `b_contexto`, `b_recorte`, `b_aprovar`, `b_orcamento`, `b_hibrida`, `b_limiar`.
- `glossario({...})`, no topo do mundo, traduz nomes de variável; `«português|english»` traduz um texto no meio do código.
- `codigo(...)` leva `base` (com `___`), `solucao`, `verifica` (testes que rodam no navegador) e `antes` (código já pronto,
  que a pessoa pode abrir). O resultado não pode depender de sorte: o simulador responde sempre igual.

## O modelo simulado

`js/python/meerkat.py` só usa a biblioteca padrão do Python. Ao mudar o simulador, rode `testes/solucoes.py` inteiro: as
missões contam com os tokens, os motivos de parada e as falhas que ele devolve.
