# Acessibilidade · Meerkat.bot

Meta: WCAG 2.2 nível AA em todas as telas do jogo, da ementa e das aulas abertas.

## Teste automático (`testes/acessibilidade.mjs`, roda no CI e o PR só entra com zero problemas)

- axe-core com as regras WCAG 2.0, 2.1 e 2.2 A/AA e boas práticas, no computador (1280 px), num iPhone 13 emulado e em 320 px.
- Telas: início (primeira visita e com progresso), ajustes, janela de entrar, cartão de lição, escolha marcada, retorno certo e errado, pistas, "Revisar conceito", cada bancada (classificar, ordenar, rastro, contexto, recorte, aprovar, orçamento, busca híbrida, limiar, ligar fichas, andar no mapa, ligar etapas, revisar mapas, retomar do ponto salvo), missão de código (editor, código pronto aberto, Python sem conexão, solução comentada), fim de lição, revisão, caderno, coleção, diagnóstico, certificado, inglês, ementa, aulas e 404.
- Também confere rolagem lateral (reflow), alvos de toque menores que 24 px e foco escondido atrás da faixa fixa de baixo (WCAG 2.4.11).

## Decisões

- Tudo funciona só com teclado; o foco é sempre visível (contorno azul-escuro com borda clara).
- Nenhuma informação depende só de cor: medidores dizem o valor e a meta em texto, com ícone de dentro ou fora; no corte, a forma separa os dois grupos (círculo e quadrado) e o vazado marca quem ficou abaixo, com a contagem em tabela; no recorte, cada pedaço tem número.
- Nos mapas de nós e setas, o desenho tem a mesma informação em texto ("Ler o mapa em texto"), o tipo de cada nó vem escrito, o caminho com problema fica tracejado e é dito por extenso, e tudo se monta com listas e botões, sem arrastar.
- O painel do turno é uma lista em ordem, com o tipo de cada evento escrito.
- Opção marcada muda de espessura ou ganha barra, além da cor.
- Ajustes: texto maior, alto contraste, animações e sons; "reduzir movimento" do sistema é respeitado.
- Mascotes e cenas são decorativos (`aria-hidden`); o texto diz tudo.
- O editor de código é um `textarea` com realce por baixo, com peças e símbolos clicáveis para quem não tem teclado físico.

Testes com pessoas e tecnologias assistivas ainda são necessários antes de declarar conformidade total.
