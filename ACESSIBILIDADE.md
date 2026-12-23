# Acessibilidade · Raccoon.ml

Meta: WCAG 2.2 nível AA em todas as telas do jogo, da ementa e das aulas abertas.

## Teste automático (`testes/acessibilidade.mjs`, roda no CI e o PR só entra com zero problemas)

- axe-core com as regras WCAG 2.0, 2.1 e 2.2 A/AA e boas práticas, no computador (1280 px), num iPhone 13 emulado e em 320 px.
- Telas: início (primeira visita e com progresso), ajustes, janela de entrar, cartão de lição, escolha marcada, retorno certo e errado, pistas, "Revisar conceito", cada bancada (ordenar, classificar, limiar, reta, vizinhos, corte, centros) com a previsão antes, missão de código (editor, dados abertos, Python sem conexão, solução comentada), fim de lição, revisão, caderno, coleção, diagnóstico, certificado, inglês, ementa, aulas e 404.
- Também confere rolagem lateral (reflow), alvos de toque menores que 24 px e foco escondido atrás da faixa fixa de baixo (WCAG 2.4.11).

## Decisões

- Tudo funciona só com teclado; o foco é sempre visível (contorno âmbar com borda escura).
- Gráficos (pranchas) têm título com resumo em texto e uma tabela "Ver os números da prancha"; nenhuma informação depende só de cor: pontos de validação e previsões abaixo do limiar são vazados e explicados na legenda, acerto e erro têm ícone e texto.
- Rádios desenhados com ponto escuro quando marcados (o estado não é só a cor da etiqueta).
- Ajustes: texto maior, alto contraste, animações e sons; "reduzir movimento" do sistema é respeitado.
- Mascotes e cenas são decorativos (`aria-hidden`); o texto diz tudo.
- O editor de código é um `textarea` com realce por baixo, com peças e símbolos clicáveis para quem não tem teclado físico.

Testes com pessoas e tecnologias assistivas ainda são necessários antes de declarar conformidade total.
