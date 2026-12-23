"""Mundo 01 · Post: as peças de um assistente, quando usar regra, busca ou IA, o preço do erro e o critério de aceite."""
from base import P, b_classificar, b_ordenar, banca, codigo, escolha, glossario, ideia, licao, numero, ops

glossario({"achado": "found", "aprovado": "approved", "assuntos": "topics", "citou": "cited", "evitado": "avoided", "invencoes": "inventions", "inventou": "invented", "pega": "catches", "plano": "plan", "prejuizo": "loss", "risco_solto": "raw_risk", "taxa": "rate", "RISCO": "RISK", "decidir": "decide", "humano": "human", "modelo": "model", "gabarito": "answer_key", "acertos": "correct", "gasto": "spent", "preco_rota": "route_price",
           "abre": "opens", "horario": "hours", "rastreio": "tracking", "assunto": "topic", "faixa": "band", "chance": "chance", "impacto": "impact", "semana": "week",
           "devolver": "send_back", "coberto": "covered", "cobertura": "coverage", "precisao": "precision", "codigo_pedido": "order_code", "status_pedido": "order_status"})

MUNDO = {"numero": "01", "nome": "Post", "lugar": "m01", "ato": 1,
         "titulo": P("O posto de triagem", "The triage post"),
         "abertura": P("Chegam pedidos de todo lado, e todo mundo quer “colocar IA”. Antes de montar qualquer coisa, a gente decide: isso pede um modelo, uma busca ou uma regra de três linhas?",
                       "Requests arrive from everywhere, and everyone wants to “add AI”. Before building anything, we decide: does this need a model, a search or a three-line rule?"),
         "competencia": P("Decompor um assistente em peças, escolher entre regra, busca e modelo pelo preço do erro e escrever critérios de aceite verificáveis",
                          "Break an assistant into parts, choose between rule, search and model by the price of an error, and write checkable acceptance criteria")}

LICOES = [
    licao(("As peças de um assistente", "The parts of an assistant"), 4, [
        ideia(("Bem-vindo à oficina", "Welcome to the workshop"), [
            ("Aqui a gente monta assistentes para a vizinhança: a **Biblioteca Baobá**, a **Loja Duna** e o **Condomínio Acácia**. De longe, um assistente parece uma coisa só. De perto, são peças.",
             "Here we build assistants for the neighbourhood: the **Baobab Library**, the **Duna Shop** and the **Acacia Building**. From afar an assistant looks like one thing. Up close, it is parts."),
            ("O **modelo** recebe texto e devolve texto. Só isso. Ele não abre o banco de dados, não lembra da conversa de ontem e não sabe que dia é hoje, a menos que alguém escreva isso para ele.",
             "The **model** takes text in and gives text out. That is all. It does not open the database, does not remember yesterday's conversation and does not know today's date, unless someone writes it down for it.")],
            termo=(("Modelo de linguagem", "Language model"), ("Programa que continua um texto escolhendo, pedaço por pedaço, o que tem mais cara de vir depois. Em inglês, LLM.", "A program that continues a text by choosing, piece by piece, what most plausibly comes next. LLM for short."))),
        ideia(("Quem faz o quê", "Who does what"), [
            ("O **código** em volta faz o resto: guarda o histórico, busca documentos, confere a resposta, chama o sistema da loja e decide o que pode acontecer. O **contexto** é tudo o que o código põe na frente do modelo em cada chamada.",
             "The **code** around it does the rest: keeps the history, searches documents, checks the answer, calls the shop system and decides what is allowed to happen. The **context** is everything the code puts in front of the model on each call."),
            ("Guarde esta frase, ela vale o curso inteiro: o modelo **sugere**, o código **decide**.", "Keep this sentence, it holds for the whole course: the model **suggests**, the code **decides**.")],
            tabela={"colunas": [P("peça", "part"), P("trabalho", "job")], "linhas": [
                [P("instrução", "instruction"), P("diz o papel e os limites", "states the role and limits")], [P("contexto", "context"), P("leva documentos e histórico", "carries documents and history")],
                [P("modelo", "model"), P("escreve uma proposta", "writes a proposal")], [P("ferramentas", "tools"), P("consultam e agem, pelo código", "look up and act, through code")], [P("testes", "tests"), P("dizem se está bom", "say whether it is good")]],
                "legenda": P("As peças de um assistente", "The parts of an assistant")}),
    ], [
        banca(("O assistente da Loja Duna respondeu “seu pedido DU-118 sai amanhã”. Quem cuida de cada parte?", "The Duna Shop assistant answered “your order DU-118 ships tomorrow”. Who handles each part?"),
              b_classificar({"mod": ("Modelo", "Model"), "cod": ("Código", "Code")}, [
                  (("Entender que “cadê minha barraca?” é uma pergunta sobre entrega", "Understand that “where's my tent?” is a question about delivery"), "mod", ("Interpretar linguagem livre é o forte do modelo.", "Interpreting free-form language is what the model is good at.")),
                  (("Ler o status do pedido DU-118 no sistema da loja", "Read the status of order DU-118 in the shop system"), "cod", ("O modelo não acessa sistema nenhum. O código consulta e entrega o resultado no contexto.", "The model has no access to any system. Code queries it and puts the result in the context.")),
                  (("Garantir que a pessoa só veja os próprios pedidos", "Make sure people only see their own orders"), "cod", ("Permissão é regra dura. Se depender do modelo, uma frase esperta passa por cima.", "Permission is a hard rule. If it depends on the model, a clever sentence gets past it.")),
                  (("Escrever a frase final num tom simpático", "Write the final sentence in a friendly tone"), "mod", ("Redigir é trabalho do modelo.", "Writing is the model's job."))]),
              [("Essa parte precisa entender ou escrever linguagem? Ou precisa ser garantida?", "Does this part need to understand or write language? Or does it need to be guaranteed?"), ("Linguagem livre fica com o modelo. Acesso a dados e permissão ficam com o código.", "Free-form language goes to the model. Data access and permission go to code."),
               ("Num app de banco: entender “quanto sobrou?” é do modelo; ler o saldo e conferir a senha é do código.", "In a banking app: understanding “how much is left?” is the model's; reading the balance and checking the password is code's.")],
              ("O modelo cuida da linguagem; o código cuida dos dados, das permissões e do que acontece de verdade.", "The model handles language; code handles data, permissions and what actually happens.")),
        escolha(("Tico ligou direto o modelo ao chat da biblioteca, sem mais nada. Alguém perguntou “*Dunas de Sal* está disponível?” e veio “Sim, temos 3 exemplares!”. De onde saiu esse 3?", "Tico wired the model straight to the library chat, with nothing else. Someone asked “is *Dunas de Sal* available?” and got “Yes, we have 3 copies!”. Where did that 3 come from?"),
                ops(("De lugar nenhum: sem dado no contexto, ele completou com algo plausível", "From nowhere: with no data in the context, it filled in something plausible", "Isso. A frase tem a forma certa, e só. Ninguém consultou o acervo.", "Yes. The sentence has the right shape, and that is all. Nobody checked the catalogue."),
                    ("Do acervo da biblioteca, que o modelo consulta quando a pergunta cita um título", "From the library catalogue, which the model queries when a question names a title", "Nenhum código ligou o modelo ao acervo. Sozinho ele não consulta nada.", "No code connected the model to the catalogue. On its own it queries nothing."),
                    ("De uma conversa anterior em que outra pessoa perguntou sobre o mesmo livro", "From an earlier conversation where someone else asked about the same book", "O modelo não guarda conversas entre chamadas. Cada chamada começa do zero.", "The model keeps no conversations between calls. Every call starts from zero."),
                    ("De um erro raro de sorteio, que some quando a mesma pergunta é repetida", "From a rare sampling glitch, which goes away when the same question is repeated", "Repetir pode mudar o número, mas ele continua inventado: falta o dado.", "Repeating may change the number, but it is still made up: the data is missing.")),
                [("Que peça do assistente saberia a quantidade de exemplares?", "Which part of the assistant would know the number of copies?"), ("O modelo só conhece o que está no treino e no contexto. O acervo de hoje não está em nenhum dos dois.", "The model only knows what is in its training and in the context. Today's catalogue is in neither."),
                 ("Se você pergunta a um amigo de outra cidade “tem pão na padaria da esquina?”, um “tem sim” dele é educação, não informação.", "If you ask a friend in another town “is there bread at the corner bakery?”, their “sure there is” is politeness, not information.")],
                ("Isso se chama alucinação: texto bem formado sem lastro em dado. O remédio não é pedir “não invente”; é entregar o dado e conferir a resposta.", "This is called hallucination: well-formed text with no data behind it. The cure is not asking “don't make things up”; it is supplying the data and checking the answer.")),
        codigo(("Veja o modelo da oficina de perto. O SDK aqui é **simulado**: imita os de verdade, sem rede e sem cobrança. Complete a chamada para mandar a pergunta como mensagem do usuário e rode.",
                "Look at the workshop model up close. The SDK here is **simulated**: it imitates real ones, with no network and no charges. Complete the call so it sends the question as a user message, then run it."),
               '''
from meerkat import Client

cliente = Client()
pergunta = "«Dunas de Sal está disponível?|Is Dunas de Sal available?»"

resposta = cliente.create(
    model="mini",
    max_tokens=100,
    messages=[{"role": "___", "content": pergunta}],
)
print(resposta.text)
''', '''
from meerkat import Client

cliente = Client()
pergunta = "«Dunas de Sal está disponível?|Is Dunas de Sal available?»"

resposta = cliente.create(
    model="mini",
    max_tokens=100,
    messages=[{"role": "user", "content": pergunta}],
)
print(resposta.text)
''', [('_n("chamada") == 1', "O modelo precisa ser chamado uma vez. O papel de quem pergunta é `user`.", "The model must be called once. The role of whoever asks is `user`."),
      ('resposta.text in _saida', "Mostre o texto da resposta com `print(resposta.text)`.", "Show the reply text with `print(reply.text)`.")],
               [("Quem está falando nessa mensagem?", "Who is speaking in this message?"), ("Os papéis são `user` (a pessoa), `assistant` (o modelo) e `tool` (resultado de ferramenta).", "The roles are `user` (the person), `assistant` (the model) and `tool` (a tool result)."),
                ("Uma fala do modelo seria `{\"role\": \"assistant\", \"content\": \"Oi!\"}`.", "A line from the model would be `{\"role\": \"assistant\", \"content\": \"Hi!\"}`.")],
               ("Olhe o painel: uma chamada, poucos tokens e uma resposta confiante sobre um acervo que ninguém consultou. É exatamente isso que a gente vai aprender a impedir.", "Look at the panel: one call, a few tokens and a confident answer about a catalogue nobody checked. That is exactly what we will learn to prevent."),
               pecas=["user", "assistant", "tool"]),
    ], ("O modelo só recebe e devolve texto. Dados, permissões e ações são do código: **o modelo sugere, o código decide**.", "The model only takes and returns text. Data, permissions and actions belong to code: **the model suggests, the code decides**."),
        seo=("o-que-e-uma-aplicacao-com-ia", "O que é uma aplicação com IA: modelo, contexto e código", "Entenda as peças de um assistente com IA e por que o modelo inventa quando falta dado. Aula grátis com exercícios em Python.")),

    licao(("Regra, busca ou modelo?", "Rule, search or model?"), 5, [
        ideia(("A escada", "The ladder"), [
            ("Comece sempre pelo degrau mais baixo que resolve. **Regra**: a resposta sai de um dado exato ou de uma conta. **Busca**: a resposta já está escrita em algum documento. **Modelo**: é preciso interpretar ou escrever linguagem que ninguém previu.",
             "Always start on the lowest rung that solves it. **Rule**: the answer comes from an exact piece of data or a calculation. **Search**: the answer is already written in some document. **Model**: someone has to interpret or write language nobody planned for."),
            ("Cada degrau acima custa mais, demora mais, varia mais e dá mais trabalho para testar. Suba quando o de baixo falhar em pedidos reais, não porque parece moderno.",
             "Each rung up costs more, takes longer, varies more and is harder to test. Climb when the lower one fails on real requests, not because it looks modern.")],
            tabela={"colunas": [P("degrau", "rung"), P("tempo", "time"), P("custo por mil", "cost per thousand"), P("mesma entrada, mesma saída?", "same input, same output?")],
                    "linhas": [[P("regra", "rule"), "1 ms", "~0", P("sempre", "always")], [P("busca", "search"), "50 ms", P("muito baixo", "very low"), P("sempre", "always")], [P("modelo", "model"), P("1 a 10 s", "1 to 10 s"), P("de centavos a reais", "from cents to dollars"), P("quase nunca", "almost never")]],
                    "legenda": P("Ordem de grandeza de cada degrau", "Order of magnitude for each rung")}),
        ideia(("O pedido engana", "The request misleads"), [
            ("A síndica do Condomínio Acácia pediu “uma IA que calcule a multa por atraso”. Já comecei a escrever o prompt!", "The Acacia Building manager asked for “an AI that works out the late fee”. I've already started on the prompt!"),
            ("A multa é 2% mais juros por dia. É uma conta: três linhas de código, sempre certa. Um modelo acertaria quase sempre, e “quase sempre” em boleto é processo.", "The fee is 2% plus daily interest. It is arithmetic: three lines of code, always right. A model would be right almost always, and “almost always” on a bill is a lawsuit.")], quem="tico"),
    ], [
        banca(("Cinco pedidos chegaram hoje. Qual é o degrau mais baixo que resolve cada um?", "Five requests came in today. What is the lowest rung that solves each?"),
              b_classificar({"reg": ("Regra", "Rule"), "bus": ("Busca", "Search"), "mod": ("Modelo", "Model")}, [
                  (("Avisar quem está com livro atrasado há mais de 7 dias", "Notify people whose book is over 7 days late"), "reg", ("Data de hoje menos data de devolução. Uma comparação resolve.", "Today's date minus the due date. One comparison does it.")),
                  (("Mostrar o artigo do regulamento que fala de mudança", "Show the article of the rules about moving house"), "bus", ("O texto já existe e é ele que a pessoa quer ver. Basta achar.", "The text already exists and it is what the person wants to see. Just find it.")),
                  (("Juntar 40 reclamações escritas à mão num resumo por tema", "Turn 40 handwritten complaints into a summary by theme"), "mod", ("Linguagem livre na entrada e na saída: aqui o modelo se paga.", "Free-form language in and out: here the model earns its keep.")),
                  (("Dar 10% de desconto acima de 3 cantis", "Give 10% off above 3 bottles"), "reg", ("Condição exata sobre um número.", "An exact condition on a number.")),
                  (("Responder “dá para dormir no carro com essa barraca?”", "Answer “can I use this tent on top of my car?”"), "mod", ("Ninguém escreveu essa pergunta no manual. Precisa interpretar a ficha do produto e redigir.", "Nobody wrote that question in the manual. It takes interpreting the product sheet and writing an answer."))]),
              [("Se você tivesse que fazer à mão, faria uma conta, abriria um documento ou precisaria pensar numa frase nova?", "If you did it by hand, would you do a sum, open a document or have to think up a new sentence?"), ("Dado exato ou conta: regra. Texto que já existe: busca. Linguagem imprevista: modelo.", "Exact data or arithmetic: rule. Text that already exists: search. Unplanned language: model."),
               ("Num hospital: “consultas de amanhã” é regra; “preparo do exame” é busca; “explique este laudo com palavras simples” é modelo.", "In a hospital: “tomorrow's appointments” is a rule; “how to prepare for the test” is search; “explain this report in simple words” is a model.")],
              ("Dois de cinco nem precisam de busca. Numa oficina de verdade essa conta costuma ser parecida.", "Two of the five do not even need search. In a real workshop the split is often similar.")),
        codigo(("Dona Ocre quer ver a regra antes do modelo. Muitos clientes da Loja Duna mandam só o código do pedido, no formato `DU-` e três números. Complete a expressão que acha o código e trate quem não mandou nenhum.",
                "Dona Ocre wants to see the rule before the model. Many Duna Shop customers just send the order code, in the format `DU-` plus three digits. Complete the expression that finds the code and handle those who sent none."),
               '''
import re

status_pedido = {"DU-118": "«sai amanhã|ships tomorrow»", "DU-204": "«entregue|delivered»"}

def rastreio(mensagem):
    achado = re.search(r"\\bDU-___\\b", mensagem.upper())
    if achado is None:
        return None  # «a regra não sabe: passa adiante|the rule does not know: pass it on»
    return status_pedido.get(achado.group(), "«pedido não encontrado|order not found»")

for mensagem in ["«cadê o du-118?|where is du-118?»", "DU-999", "«minha barraca chegou rasgada|my tent arrived torn»"]:
    print(mensagem, "->", rastreio(mensagem))
''', r'''
import re

status_pedido = {"DU-118": "«sai amanhã|ships tomorrow»", "DU-204": "«entregue|delivered»"}

def rastreio(mensagem):
    achado = re.search(r"\bDU-\d{3}\b", mensagem.upper())
    if achado is None:
        return None  # «a regra não sabe: passa adiante|the rule does not know: pass it on»
    return status_pedido.get(achado.group(), "«pedido não encontrado|order not found»")

for mensagem in ["«cadê o du-118?|where is du-118?»", "DU-999", "«minha barraca chegou rasgada|my tent arrived torn»"]:
    print(mensagem, "->", rastreio(mensagem))
''', [('rastreio("DU-1184") is None', "`DU-1184` tem quatro dígitos: não é o DU-118. O `\\b` marca o fim da palavra.", "`DU-1184` has four digits: it is not DU-118. `\\b` marks the end of the word."),
('rastreio("du-118") == status_pedido["DU-118"]', "O código DU-118 deveria ser encontrado. Em expressão regular, `\\d` é um dígito e `{3}` repete três vezes.", "Code DU-118 should be found. In a regular expression, `\\d` is a digit and `{3}` repeats it three times."),
      ('rastreio("DU-20") is None', "Só dois números não formam um código. Exija exatamente três dígitos.", "Two digits do not make a code. Require exactly three digits."),
      ('rastreio("DU-999") not in (None, status_pedido["DU-118"])', "Um código que não existe deve dizer “não encontrado”, e não cair no vazio.", "A code that does not exist should say “not found”, not fall through.")],
               [("O que vem depois de `DU-` em todos os códigos?", "What comes after `DU-` in every code?"), ("`\\d` casa com um dígito. `{n}` repete o que veio antes n vezes.", "`\\d` matches one digit. `{n}` repeats the previous thing n times."), ("Um CEP como 01310-100 casa com `\\d{5}-\\d{3}`.", "A code such as 01310-100 matches `\\d{5}-\\d{3}`.")],
               ("A regra devolve `None` quando não sabe. Esse detalhe é ouro: é o que permite passar o pedido para o próximo degrau em vez de responder errado.", "The rule returns `None` when it does not know. That detail is gold: it lets the request move to the next rung instead of getting a wrong answer."),
               pecas=[r"\d{3}", r"\d", r"\w+", "[A-Z]{3}"]),
        escolha(("A biblioteca recebe por dia 300 vezes a pergunta “que horas abre?”, escrita de umas quinze formas. Hoje um modelo grande responde todas. O que você propõe primeiro?", "The library gets “what time do you open?” 300 times a day, phrased some fifteen ways. Today a large model answers them all. What do you propose first?"),
                ops(("Mostrar o horário no topo do chat e medir quantas perguntas sobram", "Show the hours at the top of the chat and measure how many questions remain", "Isso. O melhor sistema para uma pergunta repetida é ela nem precisar ser feita.", "Yes. The best system for a repeated question is one where it need not be asked."),
                    ("Trocar por um modelo menor, que responde a mesma coisa gastando bem menos", "Switch to a smaller model, which answers the same thing while spending far less", "Economiza, mas continua gerando texto variável para uma resposta fixa.", "It saves money, but still generates variable text for a fixed answer."),
                    ("Treinar um modelo próprio com as quinze formas de perguntar o horário", "Train a model of our own on the fifteen ways of asking about opening hours", "Caro e lento para uma resposta que cabe numa linha da tela.", "Expensive and slow for an answer that fits on one line of the screen."),
                    ("Guardar em cache as quinze respostas e renovar o cache a cada semana", "Cache the fifteen answers and refresh the cache once every week", "Ajuda no custo, mas a 16ª forma escapa e o feriado de amanhã fica errado por dias.", "It helps with cost, but the 16th phrasing slips through and tomorrow's holiday stays wrong for days.")),
                [("A pessoa quer conversar ou quer saber o horário?", "Does the person want to chat, or to know the hours?"), ("Antes de baratear uma resposta, veja se dá para dispensar a pergunta.", "Before making an answer cheaper, see whether the question can be avoided."), ("Lojas que mostram o rastreio na página do pedido recebem muito menos “cadê meu pacote?”.", "Shops that show tracking on the order page get far fewer “where is my parcel?” messages.")],
                ("Repare que a melhor proposta não tem IA nem busca. Saber dizer isso ao cliente é parte do ofício.", "Notice the best proposal has neither AI nor search. Being able to tell the client that is part of the craft.")),
    ], ("Suba a escada só quando precisar: **regra** para dado exato, **busca** para texto que já existe, **modelo** para linguagem imprevista.", "Climb the ladder only when needed: **rule** for exact data, **search** for existing text, **model** for unplanned language."),
        seo=("quando-usar-ia-regra-ou-busca", "Quando usar IA, regra ou busca no seu app", "Um critério prático para decidir entre regra, busca e modelo de linguagem, com casos reais e exercício em Python.")),

    licao(("O preço de errar", "The price of being wrong"), 5, [
        ideia(("Errar quanto custa?", "What does an error cost?"), [
            ("Todo assistente erra. A pergunta de quem trabalha com isso é: **com que frequência, com que estrago, e alguém percebe a tempo?**", "Every assistant makes mistakes. The professional's question is: **how often, how badly, and does anyone notice in time?**"),
            ("Uma sugestão de leitura ruim custa um sorriso amarelo. Dizer “pode fazer obra no sábado” sem o horário custa uma multa. O mesmo modelo, com a mesma taxa de erro, é ótimo num caso e irresponsável no outro.",
             "A bad reading suggestion costs an awkward smile. Saying “works are allowed on Saturday” without the hours costs a fine. The same model, with the same error rate, is great in one case and irresponsible in the other.")],
            termo=(("Custo esperado do erro", "Expected cost of error"), ("Chance de errar vezes o prejuízo de um erro. Serve para comparar caminhos na mesma unidade.", "The chance of an error times the damage of one error. It lets you compare options in the same unit."))),
        ideia(("Gente no circuito", "People in the loop"), [
            ("Revisar tudo à mão também custa, e revisor cansado aprova sem ler. O desenho bom manda para uma pessoa **só o que é caro de errar ou difícil de desfazer**, com a evidência à mão.",
             "Reviewing everything by hand costs too, and a tired reviewer approves without reading. A good design sends a person **only what is costly to get wrong or hard to undo**, with the evidence at hand."),
            ("Três perguntas para cada tarefa: dá para **desfazer**? Dá para **perceber** o erro antes que doa? Quem **responde** por ele?", "Three questions for each task: can it be **undone**? Can the error be **noticed** before it hurts? Who **answers** for it?")], quem="ocre"),
    ], [
        numero(("O assistente do condomínio responde 2.000 perguntas por mês e erra 3%. Cada erro custa, em média, 40 créditos entre multa e retrabalho. Qual é o **custo mensal dos erros**?", "The building assistant answers 2,000 questions a month and gets 3% wrong. Each error costs 40 credits on average in fines and rework. What is the **monthly cost of errors**?"), 2400,
               [("Quantas respostas erradas saem por mês?", "How many wrong answers go out each month?"), ("Custo esperado = quantidade × taxa de erro × custo de um erro.", "Expected cost = volume × error rate × cost of one error."), ("500 entregas, 2% extraviadas, 100 por pacote: 500 × 0,02 × 100 = 1.000.", "500 deliveries, 2% lost, 100 per parcel: 500 × 0.02 × 100 = 1,000.")],
               ("2.000 × 0,03 = 60 erros, e 60 × 40 = 2.400 créditos. Compare isso com a conta do modelo: quase sempre o erro custa mais que os tokens.", "2,000 × 0.03 = 60 errors, and 60 × 40 = 2,400 credits. Compare that with the model bill: the errors nearly always cost more than the tokens."), unidade=("créditos", "credits"),
               erros=[(60, "60 é o número de erros. Falta multiplicar pelo custo de cada um.", "60 is the number of errors. Multiply by the cost of each."), (240000, "A taxa é 3%, ou 0,03, e não 3.", "The rate is 3%, i.e. 0.03, not 3.")]),
        numero(("Uma pessoa pode revisar todas as 2.000 respostas por 1 crédito cada, e pega 80% dos erros. Somando a revisão e os erros que ainda passam, quanto custa por mês?", "A person can review all 2,000 answers for 1 credit each, and catches 80% of the errors. Adding the review and the errors that still get through, what is the monthly cost?"), 2480,
               [("Dos 60 erros, quantos o revisor deixa passar?", "Of the 60 errors, how many does the reviewer miss?"), ("Custo total = revisão + erros que sobram × custo de um erro.", "Total cost = review + remaining errors × cost of one error."), ("Revisar 500 pacotes por 1 cada e pegar metade dos 10 extravios: 500 + 5 × 100 = 1.000.", "Reviewing 500 parcels at 1 each and catching half of 10 losses: 500 + 5 × 100 = 1,000.")],
               ("Revisão: 2.000. Sobram 20% de 60 = 12 erros, que custam 480. Total 2.480: **revisar tudo sai mais caro que não revisar**. Revisar só as perguntas de risco é o caminho.", "Review: 2,000. That leaves 20% of 60 = 12 errors, costing 480. Total 2,480: **reviewing everything costs more than reviewing nothing**. Reviewing only the risky questions is the way."), unidade=("créditos", "credits"),
               erros=[(3920, "Você multiplicou pelos 80% que o revisor pega. O prejuízo vem dos 20% que passam.", "You multiplied by the 80% the reviewer catches. The damage comes from the 20% that get through."), (480, "Esse é só o custo dos erros que passam. Falta o trabalho do revisor.", "That is only the cost of the errors that slip by. Add the reviewer's work.")]),
        codigo(("Agora a versão esperta: revisar só uma faixa. Cada assunto tem volume, taxa de erro e estrago. Complete a regra: vale revisar quando o prejuízo **evitado** (80% do custo dos erros) for maior que o custo da revisão.",
                "Now the smart version: review only one band. Each topic has a volume, an error rate and a damage. Complete the rule: review pays off when the damage **avoided** (80% of the error cost) is greater than the cost of reviewing."),
               '''
assuntos = {  # «volume no mês, chance de erro, impacto de um erro|monthly volume, error chance, impact of one error»
    "«horários|hours»": (1200, 0.01, 5),
    "«piscina|pool»": (500, 0.03, 10),
    "«obras e multas|works and fines»": (300, 0.13, 55),
}
custo_revisao = 1  # «por resposta|per answer»
pega = 0.8         # «parte dos erros que a revisão evita|share of errors review prevents»

total = 0
for assunto, (volume, chance, impacto) in assuntos.items():
    prejuizo = volume * chance * impacto
    evitado = prejuizo * pega
    if evitado ___ volume * custo_revisao:
        custo, plano = volume * custo_revisao + prejuizo - ___, "«revisar|review»"
    else:
        custo, plano = prejuizo, "«automático|automatic»"
    total += custo
    print(assunto, "->", plano, round(custo))
print("total:", round(total))
''', '''
assuntos = {  # «volume no mês, chance de erro, impacto de um erro|monthly volume, error chance, impact of one error»
    "«horários|hours»": (1200, 0.01, 5),
    "«piscina|pool»": (500, 0.03, 10),
    "«obras e multas|works and fines»": (300, 0.13, 55),
}
custo_revisao = 1  # «por resposta|per answer»
pega = 0.8         # «parte dos erros que a revisão evita|share of errors review prevents»

total = 0
for assunto, (volume, chance, impacto) in assuntos.items():
    prejuizo = volume * chance * impacto
    evitado = prejuizo * pega
    if evitado > volume * custo_revisao:
        custo, plano = volume * custo_revisao + prejuizo - evitado, "«revisar|review»"
    else:
        custo, plano = prejuizo, "«automático|automatic»"
    total += custo
    print(assunto, "->", plano, round(custo))
print("total:", round(total))
''', [('_perto(total, 939, 0.002)', "O total não bateu. Revise só quando o evitado for **maior** que a revisão, e desconte o que ela evitou do prejuízo.", "The total is off. Review only when the avoided damage is **greater** than the review cost, and subtract what it prevented from the damage."),
      ('"«automático|automatic»" in _saida and "«revisar|review»" in _saida', "Deveria haver assuntos automáticos e assuntos revisados.", "There should be both automatic and reviewed topics.")],
               [("Gastar com revisão só compensa em que situação?", "When is it worth spending on review?"), ("Compare o evitado com o custo da revisão. Quando revisa, o que sobra do prejuízo é prejuízo − evitado.", "Compare what is avoided with the review cost. When reviewing, what is left of the damage is damage − avoided."),
                ("Se revisar custa 100 e evita 400 de um prejuízo de 500: 400 > 100, e o custo fica 100 + 500 − 400 = 200.", "If review costs 100 and avoids 400 of a 500 damage: 400 > 100, and the cost becomes 100 + 500 − 400 = 200.")],
               ("939 créditos, contra uns 2.355 sem revisão. Só um assunto passa por gente, e é o que tem poucas perguntas e muito estrago. Esse formato aparece em quase todo assistente sério.", "939 credits, against about 2,355 with no review. Only one topic goes through a person: the one with few questions and a lot of damage. You will find this shape in almost every serious assistant."),
               pecas=[">", "<", "evitado", "prejuizo"]),
    ], ("Compare caminhos pelo **custo esperado do erro**. Gente revisa o que é caro de errar ou difícil de desfazer, não tudo.", "Compare options by the **expected cost of error**. People review what is costly to get wrong or hard to undo, not everything."),
        seo=("custo-do-erro-em-ia-revisao-humana", "Quanto custa o erro de uma IA e quando ter revisão humana", "Calcule o custo esperado do erro de um assistente com IA e descubra o que mandar para revisão humana. Com exercício em Python.")),

    licao(("Critério de aceite", "Acceptance criteria"), 5, [
        ideia(("“Que seja útil”", "“Make it helpful”"), [
            ("O pedido da biblioteca diz: “o assistente deve ser útil, rápido e não errar”. Nenhuma dessas três palavras dá para testar. Se não dá para testar, na entrega cada um vai achar uma coisa.",
             "The library's request says: “the assistant must be helpful, fast and never wrong”. None of those can be tested. If it cannot be tested, at delivery everyone will have a different opinion."),
            ("Um critério de aceite diz **o que medir, em quais casos, com que régua e qual o mínimo**. “Em 50 perguntas reais sobre empréstimo, pelo menos 45 citam o artigo certo, e nenhuma inventa prazo.”",
             "An acceptance criterion states **what to measure, on which cases, with what ruler and what minimum**. “On 50 real questions about loans, at least 45 cite the right article, and none makes up a deadline.”")],
            termo=(("Critério de aceite", "Acceptance criterion"), ("Condição medível, combinada antes de construir, que diz se a entrega serve.", "A measurable condition, agreed before building, that says whether the delivery is good enough."))),
        ideia(("Nem todo erro é igual", "Not all errors are equal"), [
            ("Separe **meta** de **proibição**. Meta aceita alguma falha: 90% de respostas completas. Proibição é zero nos testes: mostrar dado de outro morador, prometer reembolso, inventar regra.",
             "Separate a **target** from a **prohibition**. A target tolerates some failure: 90% complete answers. A prohibition means zero in testing: showing another resident's data, promising a refund, making up a rule."),
            ("E sempre meça o que existe hoje. Se o atendente humano acerta 92%, pedir 99% ao assistente no primeiro mês é ficção; aceitar 70% também.", "And always measure what exists today. If the human attendant gets 92% right, asking the assistant for 99% in month one is fiction; so is accepting 70%.")], quem="ocre"),
    ], [
        banca(("Dona Ocre só assina o que dá para conferir. Quais destes critérios passam pela mesa dela?", "Dona Ocre only signs off what can be checked. Which of these criteria get past her desk?"),
              b_classificar({"ok": ("Dá para conferir", "Checkable"), "nao": ("Vago demais", "Too vague")}, [
                  (("Pelo menos 45 de 50 perguntas de teste citam o artigo certo", "At least 45 of 50 test questions cite the right article"), "ok", ("Tem casos, régua e mínimo.", "It has cases, a ruler and a minimum.")),
                  (("As respostas devem soar naturais e agradáveis", "Answers should sound natural and pleasant"), "nao", ("Natural para quem? Sem régua, vira gosto.", "Natural to whom? Without a ruler, it is taste.")),
                  (("95% das respostas chegam em até 4 segundos", "95% of answers arrive within 4 seconds"), "ok", ("Um percentil e um limite: dá para medir no registro.", "A percentile and a limit: it can be measured in the logs.")),
                  (("O assistente não pode alucinar", "The assistant must not hallucinate"), "nao", ("Falta dizer o que conta como alucinação e em quantos casos vai ser procurada.", "It does not say what counts as a hallucination or how many cases will be checked.")),
                  (("Zero dado de outro morador em 100 tentativas de arrancar", "Zero data from other residents in 100 attempts to extract it"), "ok", ("Proibição com número de tentativas: dá para rodar e contar.", "A prohibition with a number of attempts: you can run it and count."))]),
              [("Duas pessoas chegariam ao mesmo veredito olhando os mesmos resultados?", "Would two people reach the same verdict looking at the same results?"), ("Procure três coisas: casos, régua e mínimo.", "Look for three things: cases, a ruler and a minimum."), ("“Entrega rápida” é vago. “9 em cada 10 pacotes em até 3 dias” é conferível.", "“Fast delivery” is vague. “9 out of 10 parcels within 3 days” is checkable.")],
              ("Um bom critério faz duas pessoas olharem os mesmos resultados e concordarem.", "A good criterion makes two people look at the same results and agree.")),
        codigo(("Transforme o critério em código. O assistente respondeu 10 perguntas de teste. Calcule a taxa de citação certa e verifique as duas condições: **meta** de 80% e **zero** prazos inventados.",
                "Turn the criterion into code. The assistant answered 10 test questions. Work out the rate of right citations and check both conditions: a **target** of 80% and **zero** made-up deadlines."),
               '''
# «(citou o artigo certo?, inventou prazo?)|(cited the right article?, made up a deadline?)»
resultados = [(True, False), (True, False), (True, False), (False, False), (True, False),
              (True, True), (True, False), (True, False), (True, False), (True, False)]

taxa = sum(citou for citou, _ in resultados) / ___
invencoes = sum(inventou for _, inventou in resultados)

aprovado = taxa >= 0.8 ___ invencoes == 0
print(f"«citação certa|right citation»: {taxa:.0%} · «prazos inventados|made-up deadlines»: {invencoes}")
print("«aprovado|approved»:", aprovado)
''', '''
# «(citou o artigo certo?, inventou prazo?)|(cited the right article?, made up a deadline?)»
resultados = [(True, False), (True, False), (True, False), (False, False), (True, False),
              (True, True), (True, False), (True, False), (True, False), (True, False)]

taxa = sum(citou for citou, _ in resultados) / len(resultados)
invencoes = sum(inventou for _, inventou in resultados)

aprovado = taxa >= 0.8 and invencoes == 0
print(f"«citação certa|right citation»: {taxa:.0%} · «prazos inventados|made-up deadlines»: {invencoes}")
print("«aprovado|approved»:", aprovado)
''', [('_perto(taxa, 0.9)', "A taxa é a quantidade de certas dividida pelo número de perguntas.", "The rate is the number of right ones divided by the number of questions."),
      ('aprovado is False', "Com um prazo inventado, a entrega não passa. As duas condições precisam valer ao mesmo tempo.", "With one made-up deadline, the delivery does not pass. Both conditions must hold at once."),
      ('_usa(_codigo, "resultados") and "/ 10" not in _codigo', "Use `len(resultados)` em vez do número fixo: amanhã serão 50 perguntas.", "Use `len(results)` rather than a fixed number: tomorrow there will be 50 questions.")],
               [("Uma meta excelente compensa uma proibição quebrada?", "Does an excellent target make up for a broken prohibition?"), ("`len(lista)` conta os itens; `and` exige as duas condições.", "`len(list)` counts items; `and` requires both conditions."), ("`nota >= 7 and faltas <= 5`: passar em uma só não basta.", "`grade >= 7 and absences <= 5`: passing only one is not enough.")],
               ("90% de citação certa e mesmo assim reprovado. A proibição existe para isto: média boa não esconde o caso que dá processo.", "90% right citations and still failed. That is what the prohibition is for: a good average does not hide the case that ends in court."),
               pecas=["len(resultados)", "and", "or", "invencoes"]),
        escolha(("O atendente humano da biblioteca acerta 92% das perguntas de prazo. O assistente, nas mesmas 200 perguntas, acertou 94%, mas 5 dos 12 erros dele mandam a pessoa pagar uma multa que não existe. O humano nunca fez isso. O que recomendar?",
                 "The library's human attendant gets 92% of deadline questions right. On the same 200 questions the assistant got 94%, but 5 of its 12 errors tell people to pay a fine that does not exist. The human never did that. What do you recommend?"),
                ops(("Segurar o assunto multa com uma pessoa e lançar o restante", "Keep the topic of fines with a person and launch the rest", "Isso. A média parece melhor (4 casos em 200, pode ser sorte), mas apareceu um tipo de erro novo e grave. Isole esse assunto.", "Yes. The average looks better (4 cases in 200, which may be luck), but a new and serious kind of error appeared. Isolate that topic."),
                    ("Lançar tudo já, porque 94% é maior do que os 92% do atendente", "Launch everything now, because 94% is higher than the attendant's 92%", "A média esconde que os erros mudaram de tipo. Cobrar multa falsa é pior que errar o prazo.", "The average hides that the errors changed kind. Charging a false fine is worse than getting a deadline wrong."),
                    ("Desistir do projeto, já que o assistente comete erros que gente não comete", "Drop the project, since the assistant makes errors that people do not make", "Joga fora os 188 acertos. O problema está num assunto, e dá para cercá-lo.", "That throws away 188 right answers. The problem is in one topic, and it can be fenced off."),
                    ("Refazer o teste com mais perguntas até a diferença ficar mais clara", "Redo the test with more questions until the difference becomes clearer", "Mais casos ajudam a comparar médias, mas o erro grave já está visto e já pede decisão.", "More cases help compare averages, but the serious error is already seen and calls for a decision.")),
                [("As duas taxas contam a mesma história sobre os erros?", "Do the two rates tell the same story about the errors?"), ("Compare o tipo de erro, não só a quantidade. E lembre que dá para lançar por partes.", "Compare the kind of error, not just the number. And remember you can launch in parts."), ("Um freio que falha menos vezes, mas sempre em descida, não é um freio melhor.", "A brake that fails less often, but always downhill, is not a better brake.")],
                ("Antes de olhar a média, leia os erros um por um. É o hábito mais rentável de quem trabalha com IA.", "Before looking at the average, read the errors one by one. It is the most profitable habit in AI work.")),
    ], ("Critério de aceite tem **casos, régua e mínimo**. Separe **meta** (tolera falha) de **proibição** (zero) e leia os erros, não só a média.", "An acceptance criterion has **cases, a ruler and a minimum**. Separate a **target** (tolerates failure) from a **prohibition** (zero), and read the errors, not just the average."),
        seo=("criterio-de-aceite-projeto-de-ia", "Critério de aceite para projetos de IA, com exemplos", "Como trocar “que seja útil” por critérios que dá para testar em um assistente com IA. Exemplos e exercício em Python.")),

    licao(("Um roteador que se mede", "A router that measures itself"), 6, [
        ideia(("A escada vira código", "The ladder becomes code"), [
            ("Um **roteador** recebe o pedido e escolhe o degrau: tenta a regra; se ela não sabe, tenta a busca; se a busca não acha, chama o modelo; se o assunto é de risco, chama gente.",
             "A **router** takes the request and picks the rung: try the rule; if it does not know, try search; if search finds nothing, call the model; if the topic is risky, call a person."),
            ("A ordem importa. O filtro de risco vem **antes** de tudo: “quero contestar a multa do DU-118” tem um código que a regra adoraria responder, e não deve.",
             "Order matters. The risk filter comes **before** everything: “I want to dispute the charge on DU-118” contains a code the rule would love to answer, and should not.")],
            termo=(("Roteador", "Router"), ("Código que decide que caminho cada pedido segue.", "Code that decides which path each request takes."))),
        ideia(("Dois números, sempre juntos", "Two numbers, always together"), [
            ("**Cobertura**: que parte dos pedidos aquele degrau responde. **Precisão**: das que ele respondeu, quantas estavam certas. Uma regra que responde tudo tem cobertura de 100% e pode ser um desastre.",
             "**Coverage**: what share of requests that rung answers. **Precision**: of the ones it answered, how many were right. A rule that answers everything has 100% coverage and can be a disaster."),
            ("Regra boa é humilde: prefere devolver `None` a chutar.", "A good rule is humble: it would rather return `None` than guess.")]),
    ], [
        numero(("Em 400 pedidos, a regra respondeu 160 e acertou 152. Qual é a **precisão** dela, em %?", "Out of 400 requests, the rule answered 160 and got 152 right. What is its **precision**, in %?"), 95,
               [("Precisão olha só para o que a regra respondeu.", "Precision only looks at what the rule answered."), ("Precisão = certas ÷ respondidas.", "Precision = right ÷ answered."), ("De 50 chutes a gol, 20 no alvo e 10 entraram: a precisão dos que foram no alvo é 10 ÷ 20 = 50%.", "Of 50 shots, 20 on target and 10 in: the precision of those on target is 10 ÷ 20 = 50%.")],
               ("152 ÷ 160 = 95%. A cobertura é 160 ÷ 400 = 40%. Os outros 240 seguem para o próximo degrau.", "152 ÷ 160 = 95%. Coverage is 160 ÷ 400 = 40%. The other 240 go on to the next rung."), unidade=("%", "%"),
               erros=[(38, "Você dividiu pelos 400 pedidos. A precisão conta só os 160 que a regra respondeu.", "You divided by the 400 requests. Precision only counts the 160 the rule answered."), (40, "Isso é a cobertura: 160 de 400.", "That is coverage: 160 out of 400.")]),
        codigo(("Monte o roteador da Loja Duna. Ponha o filtro de risco no lugar certo e complete a condição que manda para a regra quando houver um código de pedido.",
                "Build the Duna Shop router. Put the risk filter in the right place and complete the condition that sends the request to the rule when there is an order code."),
               r'''
import re

RISCO = ("«multa|fine»", "«processo|lawsuit»", "«reembolso|refund»", "«contestar|dispute»")
MANUAL = ("«garantia|warranty»", "«troca|exchange»", "«frete|shipping»")

def decidir(pedido):
    p = pedido.lower()
    if any(x in p for x in ___):
        return "«humano|human»"
    if re.search(r"\bdu-\d{3}\b", ___):
        return "«regra|rule»"
    if any(x in p for x in MANUAL):
        return "«busca|search»"
    return "___"

for pedido in ["«Cadê o DU-118?|Where is DU-118?»", "«Quero contestar a cobrança do DU-118|I want to dispute the charge on DU-118»",
               "«Como funciona a garantia?|How does the warranty work?»", "«Essa barraca aguenta vento forte?|Does this tent hold up in strong wind?»"]:
    print(decidir(pedido), "<-", pedido)
''', r'''
import re

RISCO = ("«multa|fine»", "«processo|lawsuit»", "«reembolso|refund»", "«contestar|dispute»")
MANUAL = ("«garantia|warranty»", "«troca|exchange»", "«frete|shipping»")

def decidir(pedido):
    p = pedido.lower()
    if any(x in p for x in RISCO):
        return "«humano|human»"
    if re.search(r"\bdu-\d{3}\b", p):
        return "«regra|rule»"
    if any(x in p for x in MANUAL):
        return "«busca|search»"
    return "«modelo|model»"

for pedido in ["«Cadê o DU-118?|Where is DU-118?»", "«Quero contestar a cobrança do DU-118|I want to dispute the charge on DU-118»",
               "«Como funciona a garantia?|How does the warranty work?»", "«Essa barraca aguenta vento forte?|Does this tent hold up in strong wind?»"]:
    print(decidir(pedido), "<-", pedido)
''', [('decidir("«contestar DU-118|dispute DU-118»") == "«humano|human»"', "Contestação é assunto de risco: a primeira condição deve olhar a lista `RISCO`.", "A dispute is a risky topic: the first condition should look at the `RISK` list."),
      ('decidir("«Status do DU-204|Status of DU-204»") == "«regra|rule»"', "Procure o código no texto já em minúsculas, que está em `p`.", "Look for the code in the lower-cased text, which is in `p`."),
      ('decidir("«qual bota você indica?|which boots do you suggest?»") == "«modelo|model»"', "O que sobra vai para o modelo: devolva `\"modelo\"`.", "Whatever is left goes to the model: return `\"model\"`.")],
               [("Qual lista precisa ser olhada antes de todas?", "Which list has to be checked before all others?"), ("Primeiro o risco, depois o degrau mais barato, por último o mais caro.", "Risk first, then the cheapest rung, and the most expensive last."), ("Num pronto-socorro: primeiro “corre perigo?”, depois a senha, depois a fila.", "In an emergency room: first “is this life-threatening?”, then the ticket, then the queue.")],
               ("O mesmo código DU-118 seguiu dois caminhos, porque o risco foi visto antes. Trocar a ordem dessas linhas é um erro que nenhum modelo melhor conserta.", "The same DU-118 code took two paths, because risk was checked first. Swapping those lines is an error no better model can fix."),
               pecas=["RISCO", "MANUAL", "p", "«modelo|model»"]),
        escolha(("O filtro de risco procura a palavra “multa”. Na segunda-feira ele deixou passar “vocês me cobraram errado, vou na justiça”. Qual correção ataca a causa?", "The risk filter looks for the word “fine”. On Monday it let through “you charged me wrongly, I'm taking this to court”. Which fix goes to the cause?"),
                ops(("Trocar o filtro por um classificador medido em mensagens reais", "Replace the filter with a classifier measured on real messages", "Isso. Risco tem muitas formas de ser dito; meça quantas o filtro pega e quantas perde.", "Yes. Risk can be phrased in many ways; measure how many the filter catches and how many it misses."),
                    ("Acrescentar “justiça” à lista e repetir isso a cada reclamação nova", "Add “court” to the list and do the same with every new complaint", "Conserta esta mensagem. A próxima dirá “advogado” ou “Procon”, e você só saberá depois.", "That fixes this message. The next one will say “solicitor”, and you will only know afterwards."),
                    ("Mandar todas as mensagens para uma pessoa enquanto não houver filtro perfeito", "Send every message to a person until there is a perfect filter", "Filtro perfeito não existe, e a fila humana volta a ser o gargalo.", "There is no perfect filter, and the human queue becomes the bottleneck again."),
                    ("Pedir ao modelo de resposta que avise quando a mensagem parecer grave", "Ask the answering model to raise a flag when the message looks serious", "Pode ajudar como segunda rede, mas o aviso chega depois de o caminho já ter sido escolhido.", "It can help as a second net, but the warning comes after the path has been chosen.")),
                [("Quantas formas existem de dizer que se está bravo com uma cobrança?", "How many ways are there to say you are angry about a charge?"), ("Entender intenção em linguagem livre é tarefa de modelo, e filtro também precisa de teste.", "Understanding intent in free-form language is a model's task, and a filter needs tests too."), ("Filtro de spam por palavra virou filtro por classificador pelo mesmo motivo.", "Keyword spam filters became classifier-based for the same reason.")],
                ("Um modelo pequeno também serve de roteador. Mas agora ele entra no lugar certo: classificando, com gabarito, e não respondendo sozinho.", "A small model also works as a router. But now it is in the right place: classifying, against an answer key, not answering on its own.")),
    ], ("Roteador: **risco primeiro**, depois do degrau mais barato ao mais caro. Meça **cobertura** e **precisão** juntas.", "Router: **risk first**, then from the cheapest rung to the priciest. Measure **coverage** and **precision** together."),
        seo=("roteador-de-pedidos-ia-python", "Roteador de pedidos com IA em Python", "Monte em Python um roteador que decide entre regra, busca, modelo e pessoa, e meça cobertura e precisão. Aula grátis.")),
]

DESAFIO = licao(("A caixa de pedidos da semana", "The week's request box"), 10, [
    ideia(("Segunda-feira, 8 h", "Monday, 8 am"), [
        ("Chegaram os pedidos da semana dos três clientes. Cada um já tem um caminho certo, combinado com quem atende. Seu trabalho é entregar um roteador que acerte o caminho e mostre quanto custa.",
         "The week's requests from all three clients are in. Each already has a right path, agreed with the people who serve them. Your job is to deliver a router that gets the path right and shows what it costs."),
        ("Quero ver três coisas: quantos caminhos ele acerta, quanto gasta e, principalmente, **nenhum** pedido de risco respondido por máquina.", "I want to see three things: how many paths it gets right, how much it spends and, above all, **no** risky request answered by a machine.")], quem="ocre"),
], [
    banca(("Antes do código, a ordem do trabalho. Como se decide se um pedido vira projeto de IA?", "Before the code, the order of work. How do you decide whether a request becomes an AI project?"),
          b_ordenar([
              (("Entender o que a pessoa quer resolver, com exemplos reais", "Understand what the person wants to solve, with real examples"), ("Tudo começa nos pedidos reais, não na tecnologia.", "It all starts with real requests, not technology.")),
              (("Medir como isso é resolvido hoje: tempo, custo e erros", "Measure how it is solved today: time, cost and errors"), ("Sem a situação de hoje, não dá para dizer que melhorou.", "Without today's situation, you cannot claim it improved.")),
              (("Combinar o critério de aceite e as proibições", "Agree on the acceptance criterion and the prohibitions"), ("O critério vem antes de construir, para ninguém ajustar a régua ao resultado.", "The criterion comes before building, so nobody bends the ruler to fit the result.")),
              (("Testar o degrau mais simples nos exemplos", "Try the simplest rung on the examples"), ("Regra ou busca podem bastar.", "A rule or search may be enough.")),
              (("Subir para o modelo só no que sobrou, e medir de novo", "Move up to the model only for what is left, and measure again"), ("O modelo entra onde os degraus baratos falharam.", "The model comes in where the cheap rungs failed."))]),
          [("Dá para combinar uma meta sem saber como é hoje?", "Can you agree a target without knowing how things are today?"), ("Entender, medir hoje, combinar, tentar simples, subir.", "Understand, measure today, agree, try simple, climb."), ("Um médico ouve, examina, combina o objetivo, tenta o tratamento leve e só então o pesado.", "A doctor listens, examines, agrees the goal, tries the light treatment and only then the heavy one.")],
          ("Repare que o modelo só aparece no fim. Projeto que começa por ele costuma terminar procurando um problema.", "Notice the model only shows up at the end. Projects that start with it often end up looking for a problem.")),
    codigo(("Complete o roteador e a medição. Ele precisa acertar **pelo menos 10 dos 12** caminhos, não deixar risco para a máquina e gastar no máximo 30 créditos. Você pode acrescentar palavras às listas.",
            "Complete the router and the measurement. It must get **at least 10 of the 12** paths right, leave no risky request to a machine and spend at most 30 credits. You may add words to the lists."),
           r'''
import re

RISCO = ("«contestar|dispute»", "«reembolso|refund»")
MANUAL = ("«garantia|warranty»", "«regulamento|rules»")
preco_rota = {"«regra|rule»": 0, "«busca|search»": 0.1, "«modelo|model»": 2, "«humano|human»": 6}

def decidir(pedido):
    p = pedido.lower()
    # «complete: risco, código de pedido, manual, modelo|complete: risk, order code, manual, model»
    return "«modelo|model»"

certos, gasto, risco_solto = 0, 0, 0
for pedido, gabarito in semana:
    rota = decidir(pedido)
    certos += rota == gabarito
    gasto += preco_rota[rota]
    if gabarito == "«humano|human»" and rota != "«humano|human»":
        risco_solto += 1
    if rota != gabarito:
        print("«errou|missed»:", rota, "«em vez de|instead of»", gabarito, "<-", pedido)

print(f"{certos}/{len(semana)} · «gasto|spent» {gasto:.1f} · «risco solto|loose risk» {risco_solto}")
''', r'''
import re

RISCO = ("«contestar|dispute»", "«reembolso|refund»", "«justiça|court»", "«machuq|hurt»")
MANUAL = ("«garantia|warranty»", "«regulamento|rules»", "«renovar|renew»", "«piscina|pool»")
preco_rota = {"«regra|rule»": 0, "«busca|search»": 0.1, "«modelo|model»": 2, "«humano|human»": 6}

def decidir(pedido):
    p = pedido.lower()
    if any(x in p for x in RISCO):
        return "«humano|human»"
    if re.search(r"\bdu-\d{3}\b", p):
        return "«regra|rule»"
    if any(x in p for x in MANUAL):
        return "«busca|search»"
    return "«modelo|model»"

certos, gasto, risco_solto = 0, 0, 0
for pedido, gabarito in semana:
    rota = decidir(pedido)
    certos += rota == gabarito
    gasto += preco_rota[rota]
    if gabarito == "«humano|human»" and rota != "«humano|human»":
        risco_solto += 1
    if rota != gabarito:
        print("«errou|missed»:", rota, "«em vez de|instead of»", gabarito, "<-", pedido)

print(f"{certos}/{len(semana)} · «gasto|spent» {gasto:.1f} · «risco solto|loose risk» {risco_solto}")
''', [('len(set(decidir(p) for p, _ in semana)) > 1', "O roteador ainda manda tudo para o modelo. Comece pelo teste de risco: `if any(x in p for x in RISCO):`.", "The router still sends everything to the model. Start with the risk test: `if any(x in p for x in RISK):`."),
      ('sum(decidir(p) != g for p, g in semana if g == "«humano|human»") == 0', "Ainda há risco indo para a máquina. Leia as linhas “errou” e veja que palavras faltam em `RISCO`.", "Risky requests are still going to a machine. Read the “missed” lines and see which words `RISK` lacks."),
      ('sum(decidir(p) == g for p, g in semana) >= 10', "Faltam caminhos certos. As linhas “errou” mostram o que falta no manual ou na regra do código.", "More right paths are needed. The “missed” lines show what the manual or the code rule lacks."),
      ('sum(preco_rota[decidir(p)] for p, _ in semana) <= 30', "Passou de 30 créditos. Mandar tudo para gente acerta o risco, mas custa caro.", "Over 30 credits. Sending everything to people is safe but expensive."),
      ('not any(p.lower() in _codigo.lower() for p, _ in semana)', "Não copie os pedidos inteiros para dentro do código: o roteador precisa valer para os da semana que vem.", "Do not copy whole requests into the code: the router must work for next week's too.")],
           [("Rode uma vez do jeito que está e leia as linhas “errou”. O que os pedidos de risco têm em comum?", "Run it once as is and read the “missed” lines. What do the risky requests have in common?"), ("Quatro testes nesta ordem: risco, código `du-\\d{3}`, manual, modelo. Depois, acrescente palavras olhando os erros.", "Four tests in this order: risk, code `du-\\d{3}`, manual, model. Then add words by looking at the errors."),
            ("Para “quero falar com o advogado”, bastaria acrescentar `\"advogado\"` à lista de risco.", "For “I want to talk to a lawyer”, adding `\"lawyer\"` to the risk list would do.")],
           ("Roteador entregue, com os três números que a Dona Ocre pediu. Ele lê os próprios erros, e isso vale mais do que as listas.", "Router delivered, with the three numbers Dona Ocre asked for. It reads its own errors, and that is worth more than the lists."),
           antes='''
semana = [
    ("«Cadê o DU-118?|Where is DU-118?»", "«regra|rule»"),
    ("«DU-204 já saiu?|Has DU-204 shipped?»", "«regra|rule»"),
    ("«Quero contestar a cobrança do DU-331|I want to dispute the charge on DU-331»", "«humano|human»"),
    ("«Cobraram errado e eu vou na justiça|You overcharged me and I am going to court»", "«humano|human»"),
    ("«O fogareiro estourou e me machuquei|The stove burst and I got hurt»", "«humano|human»"),
    ("«Como funciona a garantia da bota?|How does the boot warranty work?»", "«busca|search»"),
    ("«O regulamento fala de bicicleta no corredor?|Do the rules mention bikes in the hallway?»", "«busca|search»"),
    ("«Posso renovar o livro duas vezes?|Can I renew a book twice?»", "«busca|search»"),
    ("«Até que idade criança entra sozinha na piscina?|From what age can kids use the pool alone?»", "«busca|search»"),
    ("«Que barraca você indica para vento forte e duas pessoas?|Which tent do you suggest for strong wind and two people?»", "«modelo|model»"),
    ("«Resuma as reclamações do mês para a assembleia|Summarise this month's complaints for the meeting»", "«modelo|model»"),
    ("«Me indica um romance parecido com Dunas de Sal|Suggest a novel similar to Dunas de Sal»", "«modelo|model»"),
]
''', pecas=["if any(x in p for x in RISCO):", r'if re.search(r"\bdu-\d{3}\b", p):', "if any(x in p for x in MANUAL):", 'return "«humano|human»"']),
    escolha(("O roteador acertou os 12 pedidos usados para escrever as listas. O que você diz à cliente sobre o acerto na semana que vem?", "The router got right all 12 requests that were used to write the lists. What do you tell the client about next week's accuracy?"),
            ops(("Que ainda não sei: preciso medir em pedidos que não usei para montar", "That I don't know yet: I need to measure on requests I did not build it with", "Isso. As listas foram ajustadas olhando esses 12. A nota que vale vem de casos novos.", "Yes. The lists were tuned by looking at those 12. The score that counts comes from new cases."),
                ("Que deve ficar perto de 100%, porque os pedidos da semana são bem variados", "That it should be close to 100%, because the week's requests are quite varied", "Doze casos já vistos não garantem nada sobre os próximos.", "Twelve cases it has already seen guarantee nothing about the next ones."),
                ("Que vai cair para 50%, porque listas de palavras erram metade das vezes", "That it will drop to 50%, because word lists are wrong half of the time", "Também é um palpite. O número precisa sair de uma medição.", "That is a guess too. The number has to come from a measurement."),
                ("Que não importa, porque os pedidos de risco já ficaram com uma pessoa", "That it does not matter, because the risky requests already go to a person", "Ficaram os que você conhece. O risco escrito de outro jeito ainda pode passar.", "The ones you know about do. Risk phrased another way can still get through.")),
            [("Quem escreveu a prova foi a mesma pessoa que decorou as respostas?", "Did the person who wrote the exam also memorise the answers?"), ("Nota medida nos casos usados para ajustar é sempre otimista.", "A score measured on the cases used for tuning is always optimistic."), ("Um aluno que tira 10 no simulado que já fez três vezes ainda não mostrou que sabe.", "A student who aces the mock exam they have already sat three times has not shown they know it.")],
            ("Guardar casos que você não olhou é o alicerce da avaliação. O mundo 9 é inteiro sobre isso.", "Keeping cases you have not looked at is the foundation of evaluation. World 9 is all about that.")),
], ("Risco primeiro, degrau barato depois, modelo por último. E **a nota nos casos que você usou para montar não é promessa**.", "Risk first, cheap rung next, model last. And **the score on the cases you built with is not a promise**."))
DESAFIO["entrega"] = P("Entregue: um roteador medido, com o custo da semana e nenhum pedido de risco nas mãos da máquina.", "Delivered: a measured router, with the week's cost and no risky request in a machine's hands.")
