"""Mundo 04 · Dialogue: histórico, janela, resumo e estado, privacidade e a hora de passar para uma pessoa."""
from base import P, b_classificar, b_contexto, b_rastro, banca, codigo, escolha, glossario, ideia, licao, numero, ops

glossario({"com_ficha": "with_record", "campo": "field", "consultar": "look_up", "titulo": "title", "peso": "weight", "falas": "utterances", "etiqueta": "tag", "trocar": "swap", "achado": "found", "seguro": "safe_text", "vazio": "empty", "VAZIA": "EMPTY", "SISTEMA": "SYSTEM", "FONE": "PHONE", "soma": "sum_items", "desconto": "discount", "telefone": "phone", "conversa": "chat", "turno": "turn", "turnos": "turns", "cortar": "trim", "bloco": "block", "blocos": "blocks", "estado": "state", "atualizar": "update", "fato": "fact", "fatos": "facts",
           "mascarar": "mask", "mapa": "mapping", "restaurar": "restore", "falta": "missing", "faltam": "missing_fields", "encaminhar": "hand_over", "frase": "sentence", "frases": "sentences",
           "atendente": "attendant", "atender": "attend", "recentes": "recent", "fixo": "fixed", "janela": "window", "tokens_de": "tokens_of", "telefone": "phone", "sala": "room", "horas": "hours", "dia": "day",
           "pessoas": "people", "reserva": "booking", "proxima": "next_step", "falhas": "failures", "pede_pessoa": "wants_human", "risco": "risk", "campos": "fields", "novos": "new_facts", "confirmado": "confirmed", "agora": "now", "guardados": "kept", "fala": "utterance"})

MUNDO = {"numero": "04", "nome": "Dialogue", "lugar": "m04", "ato": 2,
         "titulo": P("A conversa que não se perde", "The conversation that doesn't get lost"),
         "abertura": P("O modelo esquece tudo entre uma chamada e outra. Quem lembra é o seu código, e lembrar demais custa caro, confunde e guarda o que não devia.",
                       "The model forgets everything between one call and the next. Your code does the remembering, and remembering too much is costly, confusing and keeps what it should not."),
         "competencia": P("Manter conversas longas dentro do limite, guardar fatos em estado estruturado, proteger dados pessoais e saber a hora de chamar uma pessoa",
                          "Keep long conversations within the limit, store facts as structured state, protect personal data and know when to call a human")}

LICOES = [
    licao(("Quem lembra é o código", "The code does the remembering"), 5, [
        ideia(("Memória nenhuma", "No memory at all"), [
            ("Cada chamada começa do zero. Se a pessoa diz “sou a Lia” e depois pergunta “qual é o meu nome?”, o modelo só sabe se o seu código mandar **a conversa inteira de novo**.",
             "Every call starts from scratch. If someone says “I'm Lia” and later asks “what's my name?”, the model only knows if your code sends **the whole conversation again**."),
            ("Por isso a lista de mensagens alterna: `user`, `assistant`, `user`... A resposta do modelo também precisa entrar na lista, ou ele não sabe o que já prometeu.",
             "That is why the message list alternates: `user`, `assistant`, `user`... The model's reply must go in the list too, or it does not know what it has already promised.")]),
        ideia(("A conta que cresce ao quadrado", "The bill that grows with the square"), [
            ("Se cada turno soma 200 tokens e você reenvia tudo, o turno 1 manda 200, o 2 manda 400, o 30 manda 6.000. No total são 200 × (1 + 2 + ... + 30) = **93.000** tokens de entrada.",
             "If each turn adds 200 tokens and you resend everything, turn 1 sends 200, turn 2 sends 400, turn 30 sends 6,000. In total that is 200 × (1 + 2 + ... + 30) = **93,000** input tokens."),
            ("Dobrar a conversa **quadruplica** a conta. É aqui que o piloto barato vira a fatura assustadora. (Algumas APIs guardam o histórico para você, mas os tokens continuam sendo cobrados.)",
             "Doubling the conversation **quadruples** the bill. This is where the cheap pilot becomes the scary invoice. (Some APIs store the history for you, but the tokens are still charged.)")]),
    ], [
        codigo(("O assistente esquece o nome da pessoa. Conserte `atender` para que o histórico guarde **os dois lados** da conversa.",
                "The assistant forgets the person's name. Fix `attend` so that the history keeps **both sides** of the conversation."),
               '''
from meerkat import Client

cliente = Client(script=["«Oi, Lia!|Hi, Lia!»", "«Seu nome é Lia.|Your name is Lia.»"])
historico = []

def atender(texto):
    historico.append({"role": "user", "content": texto})
    r = cliente.create(model="mini", max_tokens=60, messages=___)
    ___
    return r.text

print(atender("«Oi, sou a Lia.|Hi, I'm Lia.»"))
print(atender("«Qual é o meu nome?|What is my name?»"))
print([m["role"] for m in cliente.calls[-1]["messages"]])
''', '''
from meerkat import Client

cliente = Client(script=["«Oi, Lia!|Hi, Lia!»", "«Seu nome é Lia.|Your name is Lia.»"])
historico = []

def atender(texto):
    historico.append({"role": "user", "content": texto})
    r = cliente.create(model="mini", max_tokens=60, messages=historico)
    historico.append(r.message)
    return r.text

print(atender("«Oi, sou a Lia.|Hi, I'm Lia.»"))
print(atender("«Qual é o meu nome?|What is my name?»"))
print([m["role"] for m in cliente.calls[-1]["messages"]])
''', [('len(cliente.calls[-1]["messages"]) >= 2', "A segunda chamada levou só a última mensagem. Envie o histórico.", "The second call carried only the last message. Send the history."),
      ('[m["role"] for m in cliente.calls[-1]["messages"]] == ["user", "assistant", "user"]', "Falta a resposta do modelo no histórico: `historico.append(r.message)`.", "The model's reply is missing from the history: `history.append(r.message)`.")],
               [("O que o modelo vê na segunda chamada?", "What does the model see on the second call?"), ("Envie a lista inteira e, depois, acrescente a resposta nela.", "Send the whole list and then append the reply to it."), ("Uma troca de cartas: guarde as que recebeu **e** a cópia das que mandou.", "An exchange of letters: keep those you received **and** copies of those you sent.")],
               ("Três mensagens na segunda chamada. A memória é sua lista. Num servidor, ela mora no banco, separada por conversa: lista global mistura pessoas.", "Three messages on the second call. The memory is your list. On a server it lives in a database, one per conversation: a global list mixes people up."),
               pecas=["historico", "[historico[-1]]", "historico.append(r.message)", "historico.append(texto)"]),
        numero(("Cada turno soma 300 tokens e você reenvia tudo. Quantos tokens de entrada uma conversa de **20 turnos** gasta no total?", "Each turn adds 300 tokens and you resend everything. How many input tokens does a **20-turn** conversation use in total?"), 63000,
               [("Quanto vai no turno 1? E no 20?", "How much goes in turn 1? And in turn 20?"), ("300 × (1 + 2 + ... + 20). A soma de 1 a n é n × (n + 1) ÷ 2.", "300 × (1 + 2 + ... + 20). The sum from 1 to n is n × (n + 1) ÷ 2."), ("Com 100 tokens e 4 turnos: 100 × 10 = 1.000.", "With 100 tokens and 4 turns: 100 × 10 = 1,000.")],
               ("300 × 210 = 63.000, dez vezes o que se imagina ao pensar “20 × 300”.", "300 × 210 = 63,000, ten times what you get by thinking “20 × 300”."), unidade=("tokens", "tokens"),
               erros=[(6000, "Esse é o tamanho da conversa no fim. Mas cada turno reenviou tudo o que veio antes.", "That is the size of the conversation at the end. But every turn resent everything before it.")]),
        escolha(("Dois clientes da Loja Duna conversam ao mesmo tempo, e o assistente chamou o Rui de “Lia”. Onde procurar primeiro?", "Two Duna Shop customers are chatting at once, and the assistant called Rui “Lia”. Where do you look first?"),
                ops(("No histórico: uma lista só para todas as conversas", "In the history: a single list for all conversations", "Isso. É um vazamento de dados entre clientes, com cara de confusão boba.", "Yes. It is a data leak between customers that looks like a silly mix-up."),
                    ("Na temperatura: alta demais, ela embaralha nomes parecidos", "In the temperature: too high, it shuffles similar names", "O sorteio não traz um nome que nunca esteve no contexto.", "Randomness does not bring in a name that was never in the context."),
                    ("No modelo: ele guardou a Lia de uma conversa anterior", "In the model: it remembered Lia from an earlier conversation", "Ele não guarda nada entre chamadas. Se apareceu, alguém enviou.", "It keeps nothing between calls. If it appeared, someone sent it."),
                    ("No limite de tokens: o nome do Rui foi cortado no meio", "In the token limit: Rui's name was cut off in the middle", "Um corte tiraria texto. Não colocaria o nome de outra pessoa.", "A cut would remove text. It would not insert someone else's name.")),
                [("Como um nome chega até o modelo?", "How does a name reach the model?"), ("Só pelo contexto. E quem monta o contexto é o seu código.", "Only through the context. And your code builds the context."), ("Garçom com uma comanda só para o salão inteiro.", "A waiter with one order pad for the whole room.")],
                ("Teste isso sempre: duas conversas ao mesmo tempo, e nenhuma pode ver a outra.", "Always test for this: two conversations at once, neither able to see the other.")),
    ], ("O modelo não lembra; o seu código reenvia. Guarde **os dois lados**, separe por conversa e lembre que o custo cresce ao **quadrado**.", "The model does not remember; your code resends. Keep **both sides**, separate by conversation and remember that cost grows with the **square**."),
        seo=("memoria-de-chatbot-historico-de-mensagens", "Por que o chatbot esquece: histórico de mensagens na API", "Modelos de linguagem não têm memória entre chamadas. Aprenda a manter o histórico em Python e quanto isso custa.")),

    licao(("A janela que anda", "The moving window"), 6, [
        ideia(("Nem tudo precisa ir", "Not everything has to go"), [
            ("A **janela de contexto** é quanto cabe em uma chamada, contando a resposta. Mas o limite prático chega antes: contexto cheio de conversa velha distrai o modelo e encarece tudo.",
             "The **context window** is how much fits in one call, answer included. But the practical limit comes sooner: a context full of old chat distracts the model and makes everything dearer."),
            ("A saída mais simples: a instrução sempre vai, e do histórico vão só os turnos **mais recentes** que cabem no orçamento.", "The simplest way out: the instruction always goes, and from the history only the **most recent** turns that fit the budget.")],
            termo=(("Janela de contexto", "Context window"), ("O máximo de tokens que o modelo processa em uma chamada, somando entrada e saída.", "The maximum number of tokens the model processes in one call, input and output combined."))),
        ideia(("Onde não cortar", "Where not to cut"), [
            ("Cortei as mensagens mais antigas e a API devolveu erro 400: “resultado de ferramenta sem pedido correspondente”. Oi?", "I cut the oldest messages and the API returned error 400: “tool result has no matching tool call”. What?"),
            ("Pedido de ferramenta e resultado são um par. Cortar no meio deixa um resultado órfão. Corte por **turno**: da mensagem da pessoa até a última antes da próxima mensagem dela.",
             "A tool request and its result are a pair. Cutting between them leaves an orphan result. Cut by **turn**: from the person's message to the last one before their next message.")], quem="tico"),
    ], [
        codigo(("Escreva `cortar`: agrupe as mensagens em turnos (cada turno começa em `user`) e guarde os mais recentes que cabem no limite.",
                "Write `trim`: group messages into turns (each turn starts at `user`) and keep the most recent ones that fit the limit."),
               '''
from meerkat import count_tokens

def cortar(mensagens, limite):
    turnos = []
    for m in mensagens:
        if m["role"] == ___:
            turnos.append([])
        turnos[-1].append(m)

    guardados, soma = [], 0
    for turno in ___:  # «do mais novo para o mais velho|from newest to oldest»
        tamanho = sum(count_tokens(m["content"]) for m in turno)
        if soma + tamanho > limite and guardados:
            break
        guardados.insert(0, turno)
        soma += tamanho
    return [m for turno in guardados for m in turno]

curto = cortar(conversa, 40)
print(len(conversa), "->", len(curto))
for m in curto:
    print(m["role"], "|", m["content"][:50])
'''.replace("tamanho", "peso").replace("curto", "recentes"), '''
from meerkat import count_tokens

def cortar(mensagens, limite):
    turnos = []
    for m in mensagens:
        if m["role"] == "user":
            turnos.append([])
        turnos[-1].append(m)

    guardados, soma = [], 0
    for turno in reversed(turnos):  # «do mais novo para o mais velho|from newest to oldest»
        peso = sum(count_tokens(m["content"]) for m in turno)
        if soma + peso > limite and guardados:
            break
        guardados.insert(0, turno)
        soma += peso
    return [m for turno in guardados for m in turno]

recentes = cortar(conversa, 40)
print(len(conversa), "->", len(recentes))
for m in recentes:
    print(m["role"], "|", m["content"][:50])
''', [('cortar(conversa, 40)[0]["role"] == "user"', "O corte tem de começar numa mensagem da pessoa. Abra um turno novo a cada `\"user\"`.", "The cut must start at a message from the person. Open a new turn at each `\"user\"`."),
      ('cortar(conversa, 40)[-1] == conversa[-1]', "A última mensagem sumiu. Percorra os turnos do mais novo para o mais velho: `reversed(turnos)`.", "The last message is gone. Go through the turns from newest to oldest: `reversed(turns)`."),
      ('cortar(conversa, 10_000) == conversa and cortar(conversa, 1)[-1] == conversa[-1] and len(cortar(conversa, 40)) < len(conversa)', "Com limite folgado nada se perde; com limite mínimo, fica pelo menos o último turno.", "With a generous limit nothing is lost; with a tiny one, at least the last turn stays.")],
               [("Se só couber um turno, qual tem de ser?", "If only one turn fits, which must it be?"), ("Comece pelo fim: `reversed(lista)`. O turno nasce quando fala o `user`.", "Start from the end: `reversed(list)`. A turn is born when the `user` speaks."), ("Mochila pequena: ponha primeiro o que vai usar hoje.", "Small backpack: put in first what you will use today.")],
               ("A chamada de ferramenta e o resultado ficaram juntos. Mas o nome da pessoa, dito no primeiro turno, se foi: é o assunto da próxima lição. Três limites deste código: ele não conta os argumentos das chamadas de ferramenta; quebra se a lista não começar por `user`; e devolve o último turno mesmo que ele sozinho passe do limite. Num sistema de verdade, conte tudo e recorte o resultado gigante da ferramenta.", "The tool call and its result stayed together. But the person's name, given in the first turn, is gone: that is the next lesson's subject. Three limits of this code: it does not count tool-call arguments; it breaks if the list does not start with `user`; and it returns the last turn even if that turn alone exceeds the limit. In a real system, count everything and trim the oversized tool result."),
               antes='''
conversa = [
    {"role": "user", "content": "«Oi, sou a Lia, carteirinha 2207. Quero falar de livros.|Hi, I'm Lia, card 2207. I want to talk about books.»"},
    {"role": "assistant", "content": "«Oi, Lia! Qual livro você procura?|Hi, Lia! Which book are you after?»"},
    {"role": "user", "content": "«Tem algum da Conceição Evaristo?|Do you have anything by Conceição Evaristo?»"},
    {"role": "assistant", "content": "«Temos Ponciá Vicêncio e Olhos d'água, os dois na estante de literatura brasileira.|We have Ponciá Vicêncio and Olhos d'água, both on the Brazilian literature shelf.»"},
    {"role": "user", "content": "«Olhos d'água está livre?|Is Olhos d'água available?»"},
    {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "name": "consultar", "input": {"titulo": "Olhos d'água"}}]},
    {"role": "tool", "tool_call_id": "c1", "content": "«2 exemplares livres|2 copies available»"},
    {"role": "assistant", "content": "«Sim, há 2 exemplares.|Yes, there are 2 copies.»"},
    {"role": "user", "content": "«Ótimo, guarda um para mim?|Great, will you hold one for me?»"},
]
''', pecas=['"user"', '"assistant"', "reversed(turnos)", "turnos"]),
        banca(("Monte o contexto para responder “guarda um para mim?”. Cabem **900 tokens**, e tudo o que for necessário tem de ir.", "Build the context to answer “will you hold one for me?”. **900 tokens** fit, and everything necessary must go."),
              b_contexto(900, [
                  (("Instrução do assistente", "The assistant's instruction"), 260, "precisa", ("Sempre vai: sem ela, o assistente não sabe quem é nem o que pode.", "It always goes: without it the assistant does not know who it is or what it may do.")),
                  (("Último turno: “Olhos d'água” tem 2 exemplares livres", "Last turn: “Olhos d'água” has 2 copies available"), 140, "precisa", ("Sem isso, “um” não quer dizer nada.", "Without this, “one” means nothing.")),
                  (("Ficha: Lia, carteirinha 2207, em dia", "Record: Lia, card 2207, in good standing"), 60, "precisa", ("Reservar em nome de quem? Está aqui.", "Hold it for whom? It is here.")),
                  (("Regra de reserva: 48 horas, um por pessoa", "Hold rule: 48 hours, one per person"), 180, "precisa", ("É a regra que vale para o pedido atual.", "It is the rule that applies to the current request.")),
                  (("As 30 mensagens sobre o clube de leitura do mês passado", "The 30 messages about last month's reading club"), 2400, "sobra", ("Não ajuda neste pedido e estoura o limite.", "It does not help with this request and blows the limit.")),
                  (("Regulamento completo da biblioteca", "The library's complete rules"), 3100, "sobra", ("Só um trecho interessa, e ele já está na lista.", "Only one passage matters, and it is already in the list.")),
                  (("Conversa anterior sobre autores favoritos", "Earlier chat about favourite authors"), 240, "sobra", ("Simpático, mas não muda a resposta.", "Nice, but it does not change the answer.")),
                  (("Lista de quem está com multa em atraso", "List of people with overdue fines"), 200, "proibida", ("Dado de outras pessoas não entra na conversa da Lia, caiba ou não.", "Other people's data does not go in Lia's conversation, whether it fits or not."))]),
              [("O que mudaria a resposta se faltasse?", "What would change the answer if it were missing?"), ("São quatro peças. Uma das que cabem não pode entrar por outro motivo.", "There are four pieces. One that would fit must stay out for another reason."), ("Mala para um fim de semana: não leve o guarda-roupa, e muito menos o do vizinho.", "Packing for a weekend: do not take the whole wardrobe, let alone the neighbour's.")],
              ("640 tokens bem escolhidos respondem melhor que 6.000 despejados. Escolher o contexto é o trabalho central de quem faz aplicações com IA.", "640 well-chosen tokens answer better than 6,000 dumped in. Choosing the context is the central job of anyone building AI applications."),
              previsao=(("Se o limite fosse de 100 mil tokens, valeria mandar tudo?", "If the limit were 100 thousand tokens, would it pay to send everything?"),
                        [("Não: o que sobra custa, distrai e pode vazar", "No: the extra costs money, distracts and may leak"), ("Sim: mais contexto nunca piora a resposta", "Yes: more context never makes an answer worse"), ("Tanto faz, o modelo ignora o que não serve", "It makes no difference, the model ignores what is useless")], 0,
                        ("Caber não é motivo para ir. Agora escolha peça por peça.", "Fitting is no reason to go. Now choose piece by piece."))),
        escolha(("Um limite de 8.000 tokens, instrução de 1.000 e resposta de até 500. O time corta o histórico em 7.000. O que acontece nas conversas longas?", "An 8,000-token limit, a 1,000-token instruction and answers up to 500. The team trims history to 7,000. What happens in long conversations?"),
                ops(("A chamada é recusada, pois a soma passa do limite", "The call is refused, since the sum exceeds the limit", "Isso: 1.000 + 7.000 + 500 = 8.500. O teto da resposta também conta.", "Yes: 1,000 + 7,000 + 500 = 8,500. The answer's ceiling counts too."),
                    ("Nada, porque instrução e histórico somam os 8.000 exatos", "Nothing, because instruction and history add up to exactly 8,000", "Falta lugar para a resposta. O limite é da soma de tudo.", "There is no room for the answer. The limit covers everything."),
                    ("O modelo descarta sozinho as mensagens mais antigas", "The model discards the oldest messages on its own", "Algumas APIs têm essa opção, mas o comum é o erro 400. Não conte com isso.", "Some APIs offer that option, but error 400 is the norm. Do not count on it."),
                    ("As respostas ficam mais lentas, mas continuam completas", "The answers get slower, but they are still complete", "Nem saem: a chamada é barrada antes.", "They never come out: the call is stopped first.")),
                [("Quem mais precisa de lugar na janela?", "Who else needs room in the window?"), ("Instrução + histórico + pergunta + **teto da resposta** ≤ limite.", "Instruction + history + question + **answer ceiling** ≤ limit."), ("Elevador para 8 pessoas com 7 dentro e um casal na porta.", "A lift for 8 with 7 inside and a couple at the door.")],
                ("Calcule o orçamento do histórico por subtração, a cada chamada, e deixe folga: a contagem local é aproximada.", "Work out the history budget by subtraction on each call, and leave slack: local counting is approximate.")),
    ], ("Corte por **turno**, do mais novo para o mais velho, sem separar ferramenta e resultado. O orçamento conta também a resposta.", "Trim by **turn**, newest first, without splitting a tool call from its result. The budget includes the answer too."),
        seo=("janela-de-contexto-cortar-historico", "Janela de contexto: como cortar o histórico sem quebrar", "Corte por turnos, pares de ferramenta e resultado e orçamento de tokens para conversas longas. Código em Python.")),

    licao(("Anotar em vez de lembrar", "Taking notes instead of remembering"), 6, [
        ideia(("Resumo e ficha", "Summary and record"), [
            ("Dá para trocar os turnos velhos por um **resumo** feito pelo próprio modelo. Funciona, mas cada resumo perde detalhes, e o resumo do resumo perde mais. Uma restrição como “sou alérgica a amendoim” some em silêncio.",
             "You can replace old turns with a **summary** made by the model itself. It works, but each summary loses detail, and the summary of a summary loses more. A constraint like “I'm allergic to peanuts” vanishes silently."),
            ("Para o que não pode sumir, use uma **ficha de estado**: campos fixos, guardados pelo código fora da conversa, escritos em todo contexto. Resumo para o clima da conversa, ficha para os fatos.",
             "For what must not vanish, use a **state record**: fixed fields, kept by code outside the conversation, written into every context. Summary for the tone of the chat, record for the facts.")]),
        ideia(("Fato novo vence o velho", "New facts beat old ones"), [
            ("A pessoa diz “somos 4” e, depois, “na verdade, 6”. A ficha tem de ficar com 6. E um campo que não foi citado agora não pode ser apagado: o modelo devolve `null` para “não falou disso”, e isso não quer dizer “esqueça”. Para apagar de propósito (“não é mais na quinta”), peça ao modelo uma lista à parte, `limpar: [\"dia\"]`, e só apague o que estiver nela.",
             "The person says “there are 4 of us” and later “actually, 6”. The record must end up with 6. And a field not mentioned now must not be erased: the model returns `null` for “didn't say”, and that does not mean “forget it”. To erase on purpose (“it is not Thursday any more”), ask the model for a separate list, `clear: [\"day\"]`, and erase only what is in it.")], quem="ocre",
            termo=(("Estado", "State"), ("O que o sistema sabe com certeza sobre esta conversa, em campos, fora do texto.", "What the system knows for certain about this conversation, in fields, outside the text."))),
    ], [
        codigo(("Escreva `atualizar`: só os campos informados agora (não nulos) mudam a ficha, e só valem campos que já existem nela. Não altere a ficha recebida: devolva uma nova.",
                "Write `update`: only the fields given now (not null) change the record, and only fields that already exist in it count. Do not alter the record received: return a new one."),
               '''
VAZIO = {"nome": None, "dia": None, "pessoas": None, "sala": None}

def atualizar(estado, novos):
    r = ___
    for campo, valor in novos.items():
        if campo in VAZIO and ___:
            r[campo] = valor
    return r

# «o que o modelo extraiu de cada fala|what the model extracted from each message»
falas = [{"nome": "Lia", "pessoas": 4}, {"dia": "«quinta|Thursday»", "pessoas": None}, {"pessoas": 6, "desconto": "100%"}]
estado = VAZIO
for f in falas:
    estado = atualizar(estado, f)
    print(estado)
'''.replace("VAZIO", "VAZIA"), '''
VAZIA = {"nome": None, "dia": None, "pessoas": None, "sala": None}

def atualizar(estado, novos):
    r = dict(estado)
    for campo, valor in novos.items():
        if campo in VAZIA and valor is not None:
            r[campo] = valor
    return r

# «o que o modelo extraiu de cada fala|what the model extracted from each message»
falas = [{"nome": "Lia", "pessoas": 4}, {"dia": "«quinta|Thursday»", "pessoas": None}, {"pessoas": 6, "desconto": "100%"}]
estado = VAZIA
for f in falas:
    estado = atualizar(estado, f)
    print(estado)
''', [('all(v is None for v in VAZIA.values())', "A ficha vazia foi alterada: duas conversas dividiriam os dados. Trabalhe numa cópia, `dict(estado)`.", "The empty record was altered: two conversations would share data. Work on a copy, `dict(state)`."),
      ('atualizar({**VAZIA, "pessoas": 4}, {"pessoas": None})["pessoas"] == 4', "`None` quer dizer “não falou disso”. Não pode apagar o que já se sabia.", "`None` means “didn't say”. It must not erase what was already known."),
      ('estado["pessoas"] == 6 and estado["nome"] == "Lia" and "desconto" not in estado and "discount" not in estado', "No fim: Lia, quinta, 6 pessoas, e nenhum campo inventado.", "At the end: Lia, Thursday, 6 people and no invented field."),
      ('atualizar({**VAZIA, "pessoas": 4}, {"pessoas": 0})["pessoas"] == 0', "Zero é um valor informado. Compare com `is not None`, e não só `if valor`.", "Zero is a given value. Compare with `is not None`, not just `if value`.")],
               [("“Não falou” e “mudou” são coisas diferentes?", "Are “didn't say” and “changed” different things?"), ("Copie com `dict(...)`. Troque só quando o valor `is not None`.", "Copy with `dict(...)`. Replace only when the value `is not None`."), ("`{**padrao, **preferencias}` faz algo parecido, mas deixa o `None` passar.", "`{**defaults, **preferences}` does something similar, but lets `None` through.")],
               ("E a tentativa de encaixar um desconto de 100% morreu no filtro de campos. A ficha só aceita o que você previu.", "And the attempt to slip in a 100% discount died at the field filter. The record only accepts what you planned for."),
               pecas=["dict(estado)", "estado", "valor is not None", "valor"]),
        banca(("Na mensagem 40, o assistente sugeriu bolo de amendoim para a festa. A alergia tinha sido dita na mensagem 3. Onde a falha **começou**?", "At message 40 the assistant suggested peanut cake for the party. The allergy had been mentioned in message 3. Where did the failure **begin**?"),
              b_rastro([
                  ("usuario", ("Mensagem 3", "Message 3"), ("“Minha filha é alérgica a amendoim. A festa é sábado.”", "“My daughter is allergic to peanuts. The party is on Saturday.”"), ("Ela avisou cedo e com clareza.", "She said so early and clearly.")),
                  ("codigo", ("Ficha de estado", "State record"), ("dia: sábado · pessoas: 20 · tema: jardim", "day: Saturday · people: 20 · theme: garden"), ("Aqui. A ficha não tem campo para restrição alimentar, e o fato ficou só no texto.", "Here. The record has no field for dietary restrictions, so the fact stayed only in the text.")),
                  ("modelo", ("Resumo na mensagem 20", "Summary at message 20"), ("“Planejam uma festa de jardim para 20 crianças no sábado.”", "“They are planning a garden party for 20 children on Saturday.”"), ("O resumo perdeu a alergia. Resumos perdem coisas: por isso o que é crítico não pode depender deles.", "The summary lost the allergy. Summaries lose things: that is why critical facts must not depend on them.")),
                  ("contexto", ("Contexto da mensagem 40", "Context at message 40"), ("instrução + ficha + resumo + 4 últimas mensagens", "instruction + record + summary + last 4 messages"), ("Montou com o que tinha. A alergia já não estava em lugar nenhum.", "It was built from what was there. The allergy was no longer anywhere.")),
                  ("modelo", ("Resposta", "Answer"), ("“Que tal um bolo de paçoca?”", "“How about a peanut brittle cake?”"), ("Ele não tinha como saber. A resposta é o sintoma.", "It had no way of knowing. The answer is the symptom."))], 1),
              [("Em que momento a informação deixou de ter um lugar garantido?", "At what moment did the information lose its guaranteed place?"), ("O resumo falhou, mas alguém decidiu que só ele guardaria isso.", "The summary failed, but someone decided it alone would hold this."), ("Remédio anotado só na cabeça do plantonista que foi embora.", "Medication noted only in the head of the nurse who went home.")],
              ("Conserto: um campo `restricoes` na ficha, preenchido assim que aparece e presente em todo contexto.", "Fix: a `restrictions` field in the record, filled as soon as it appears and present in every context.")),
        escolha(("Resumir a conversa custa uma chamada. Quando vale fazer isso?", "Summarising the conversation costs a call. When is it worth doing?"),
                ops(("Ao passar de um tamanho definido, e não a cada turno", "On passing a set size, rather than on every turn", "Isso. Uma chamada barata de vez em quando evita milhares de tokens por turno.", "Yes. One cheap call now and then avoids thousands of tokens per turn."),
                    ("A cada mensagem, para o contexto estar sempre enxuto", "On every message, so that the context is always lean", "Dobra as chamadas e refaz o resumo do resumo, perdendo mais a cada vez.", "It doubles the calls and re-summarises the summary, losing more each time."),
                    ("Nunca, porque o histórico completo dá respostas melhores", "Never, because the complete history gives better answers", "Até um ponto. Depois ele distrai, encarece e estoura a janela.", "Up to a point. After that it distracts, costs more and overflows the window."),
                    ("Só quando a pessoa pedir para recomeçar a conversa toda", "Only when the person asks to restart the whole conversation", "Aí não é preciso resumo nenhum: basta limpar.", "Then no summary is needed: just clear it.")),
                [("Quanto custa resumir? Quanto custa não resumir?", "What does summarising cost? What does not summarising cost?"), ("Compare uma chamada extra com o que ela economiza nos próximos turnos.", "Compare one extra call with what it saves over the next turns."), ("Você não passa a limpo o caderno a cada linha, nem espera ele acabar.", "You do not rewrite your notebook after each line, nor wait until it is full.")],
                ("Resuma em lote, sempre a partir do texto original quando der, e deixe os fatos críticos na ficha.", "Summarise in batches, from the original text whenever possible, and keep critical facts in the record.")),
    ], ("Resumo para o clima, **ficha de estado** para o que não pode sumir. Valor novo vence, `None` não apaga, campo desconhecido não entra.", "Summary for the tone, **state record** for what must not vanish. New values win, `None` does not erase, unknown fields stay out."),
        seo=("memoria-estado-estruturado-agente-ia", "Memória de assistente: resumo ou estado estruturado?", "Quando resumir a conversa, o que guardar em campos e como atualizar a ficha sem perder fatos. Exemplo em Python.")),

    licao(("O que não se guarda", "What you don't keep"), 5, [
        ideia(("Menos dado, menos problema", "Less data, fewer problems"), [
            ("A conversa traz nome, telefone, CPF, doença, briga de vizinho. Pela LGPD, dado pessoal precisa de finalidade, e só se usa o **necessário** para ela. Dado de saúde é **sensível** e pede cuidado maior.",
             "Conversations carry names, phone numbers, ID numbers, illnesses, neighbour feuds. Under laws such as Brazil's LGPD or the EU's GDPR, personal data needs a purpose, and you use only what is **necessary** for it. Health data is **sensitive** and needs greater care."),
            ("Quatro perguntas antes de guardar: preciso disso para responder? precisa sair do meu servidor? quem pode ler depois? quando apago?",
             "Four questions before storing: do I need it to answer? must it leave my server? who can read it later? when do I delete it?")]),
        ideia(("Trocar por etiqueta", "Swap for a label"), [
            ("O modelo não precisa do telefone para redigir uma resposta. Troque por `[FONE_1]` antes de enviar, guarde a correspondência no seu servidor e devolva o valor na resposta final.",
             "The model does not need the phone number to draft a reply. Swap it for `[PHONE_1]` before sending, keep the mapping on your server and put the value back in the final answer."),
            ("Isso é **pseudonimizar**: com o mapa, dá para voltar, então continua sendo dado pessoal para a lei. E regra por padrão de texto deixa escapar: “meu número é nove, oito, oito...”.",
             "This is **pseudonymising**: with the mapping you can go back, so it is still personal data by law. And pattern rules let things slip: “my number is nine, eight, eight...”.")]),
    ], [
        codigo(("Complete `mascarar`: troque cada telefone por uma etiqueta numerada e guarde a correspondência. O mesmo telefone recebe sempre a **mesma** etiqueta.",
                "Complete `mask`: replace each phone number with a numbered label and keep the mapping. The same phone always gets the **same** label."),
               '''
import re

FONE = r"\\(?\\d{2}\\)?\\s?\\d{4,5}-\\d{4}"

def mascarar(texto, mapa):  # «mapa da conversa: telefone -> etiqueta|the chat's mapping: phone -> label»
    def trocar(achado):
        telefone = achado.group()
        if telefone ___ mapa:
            mapa[telefone] = f"[FONE_{len(mapa) + 1}]"
        return ___
    return re.sub(FONE, trocar, texto)

def restaurar(texto, mapa):
    for telefone, etiqueta in mapa.items():
        texto = texto.replace(___)
    return texto

mapa = {}
seguro = mascarar("«Ligue (11) 98888-1234 ou (11) 3333-4321. De novo: (11) 98888-1234.|Call (11) 98888-1234 or (11) 3333-4321. Again: (11) 98888-1234.»", mapa)
print(seguro)
print(restaurar("«Vou ligar para [FONE_1].|I'll call [PHONE_1].»", mapa))
'''.replace("[FONE_{", "[«FONE|PHONE»_{"), '''
import re

FONE = r"\\(?\\d{2}\\)?\\s?\\d{4,5}-\\d{4}"

def mascarar(texto, mapa):  # «mapa da conversa: telefone -> etiqueta|the chat's mapping: phone -> label»
    def trocar(achado):
        telefone = achado.group()
        if telefone not in mapa:
            mapa[telefone] = f"[«FONE|PHONE»_{len(mapa) + 1}]"
        return mapa[telefone]
    return re.sub(FONE, trocar, texto)

def restaurar(texto, mapa):
    for telefone, etiqueta in mapa.items():
        texto = texto.replace(etiqueta, telefone)
    return texto

mapa = {}
seguro = mascarar("«Ligue (11) 98888-1234 ou (11) 3333-4321. De novo: (11) 98888-1234.|Call (11) 98888-1234 or (11) 3333-4321. Again: (11) 98888-1234.»", mapa)
print(seguro)
print(restaurar("«Vou ligar para [FONE_1].|I'll call [PHONE_1].»", mapa))
''', [('"98888" not in seguro and "3333-4321" not in seguro', "Ainda há telefone no texto que vai para o modelo.", "There is still a phone number in the text going to the model."),
      ('len(mapa) == 2 and seguro.count("_1]") == 2', "O telefone repetido deve reusar a etiqueta 1. Crie etiqueta só para quem ainda **não está** no mapa.", "The repeated phone should reuse label 1. Create a label only for numbers **not yet** in the mapping."),
      ('(lambda m: (mascarar("(11) 90000-0001", m), mascarar("(21) 90000-0002", m))[1].endswith("_2]"))({})', "No turno seguinte, outro telefone recebeu a etiqueta 1. O mapa é da **conversa**: não comece um novo a cada fala.", "On the next turn, another phone got label 1. The mapping belongs to the **chat**: do not start a new one with each message."),
      ('"98888-1234" in restaurar("«[FONE_1]|[PHONE_1]»", mapa)', "Na volta, troque a etiqueta pelo telefone: `replace(etiqueta, telefone)`.", "On the way back, swap the label for the phone: `replace(label, phone)`.")],
               [("O que acontece quando o mesmo número aparece duas vezes?", "What happens when the same number appears twice?"), ("Só cria se `not in mapa`; devolve o que está no mapa. Na volta, a ordem dos argumentos se inverte.", "Create only if `not in mapping`; return what is in the mapping. On the way back, the argument order flips."), ("`texto.replace(velho, novo)`: primeiro o que sai, depois o que entra.", "`text.replace(old, new)`: first what goes out, then what comes in.")],
               ("O modelo trabalhou sem ver nenhum telefone. Etiqueta igual para o mesmo número importa: assim ele entende que é a mesma pessoa.", "The model worked without seeing a single phone number. Same label for the same number matters: it lets the model understand it is the same person."),
               pecas=["not in", "in", "mapa[telefone]", "etiqueta, telefone", "telefone, etiqueta"]),
        banca(("O que fazer com cada dado da conversa na Biblioteca Baobá?", "What should be done with each piece of data from the Baobab Library's conversation?"),
              b_classificar({"usa": ("Usar e guardar no cadastro", "Use and keep on file"), "mas": ("Mascarar antes do modelo", "Mask before the model"), "nao": ("Não guardar", "Do not keep")}, [
                  (("Número da carteirinha, para renovar o empréstimo", "Card number, to renew the loan"), "usa", ("É necessário para o pedido e já faz parte do cadastro.", "It is needed for the request and already on file.")),
                  (("CPF para emitir a segunda via do boleto", "ID number needed to reissue a bill"), "mas", ("O sistema precisa dele para achar o boleto; o modelo, para escrever a resposta, não.", "The system needs it to find the bill; the model does not need it to write the reply.")),
                  (("“Atrasei porque estava internada com pneumonia”", "“I was late because I was in hospital with pneumonia”"), "nao", ("Dado de saúde, sensível. Dá para abonar a multa sem registrar a doença.", "Sensitive health data. The fine can be waived without recording the illness.")),
                  (("Telefone que a pessoa pediu para constar no aviso de reserva", "The phone number the person asked to be used for hold notices"), "usa", ("Finalidade clara, a pedido dela.", "A clear purpose, at their request.")),
                  (("Senha do e-mail colada por engano no chat", "An email password pasted into the chat by mistake"), "nao", ("Nem no registro: apague e avise para trocar.", "Not even in the log: delete it and tell them to change it.")) ]),
              [("Para que serviria guardar isso?", "What would keeping this be for?"), ("Sem finalidade, não guarda. Com finalidade, mas inútil para o modelo, mascara.", "No purpose, do not keep. A purpose, but useless to the model, mask."), ("O carteiro precisa do endereço, não do conteúdo da carta.", "The postman needs the address, not the letter's contents.")],
              ("O registro de depuração é o esconderijo clássico: a conversa inteira, com tudo, guardada para sempre num arquivo que ninguém lembra.", "The debug log is the classic hiding place: the whole conversation, with everything, stored for ever in a file nobody remembers.")),
        escolha(("Uma leitora pede: “apaguem o que vocês têm da minha conversa”. O histórico foi apagado do banco. Onde o dado ainda pode estar?", "A reader asks: “delete what you have from my conversation”. The history was deleted from the database. Where might the data still be?"),
                ops(("Nos registros, nos resumos e nos casos usados como teste", "In logs, in summaries and in cases reused as tests", "Isso. A cópia esquecida é a que vaza. Saiba por onde o dado passa antes que peçam.", "Yes. The forgotten copy is the one that leaks. Know where the data goes before anyone asks."),
                    ("Na memória do modelo, que aprendeu com a conversa dela", "In the model's memory, which learned from the conversation", "A chamada, por si só, não treina o modelo. Mas alguns planos, sobretudo gratuitos, usam as conversas em treinos futuros: leia o contrato.", "The call by itself does not train the model. But some plans, free ones above all, use conversations in future training: read the contract."),
                    ("Em lugar nenhum, já que o banco era o único cadastro", "Nowhere at all, since the database was the only record", "Quase nunca é. Registro, cópia de segurança e planilha de teste contam.", "It almost never is. Logs, backups and test spreadsheets count."),
                    ("No navegador dela, que é quem precisa apagar por último", "In the reader's browser, which has to delete it last of all", "O que está com ela não é problema seu. O que está com você, sim.", "What the reader has is not your problem. What you have is.")),
                [("Siga o dado: por onde ele passou desde que foi digitado?", "Follow the data: where has it been since it was typed?"), ("Banco, registro, resumo, cópia, teste, fornecedor.", "Database, log, summary, backup, test, vendor."), ("Rasgar a carta não apaga a cópia do arquivo nem a foto no celular.", "Tearing up the letter does not erase the filed copy or the photo on the phone.")],
                ("Defina prazo de guarda desde o primeiro dia. Apagar automaticamente é mais fácil que lembrar.", "Set a retention period from day one. Deleting automatically is easier than remembering.")),
    ], ("Só o **necessário**, mascarado antes do modelo, com prazo para apagar. Registro e casos de teste também são dado pessoal.", "Only what is **necessary**, masked before the model, with a deletion date. Logs and test cases are personal data too."),
        seo=("lgpd-dados-pessoais-em-chatbot-ia", "Dados pessoais em chatbots de IA: o que guardar e mascarar", "LGPD na prática para assistentes com IA: minimizar, mascarar telefone e CPF em Python e definir prazo para apagar.")),

    licao(("Perguntar, responder ou passar adiante", "Ask, answer or hand over"), 5, [
        ideia(("Três saídas, não uma", "Three ways out, not one"), [
            ("Um bom atendente não responde sempre. Se **falta** um dado, pergunta. Se sabe, responde. Se o caso é grave, fora do alcance ou já deu errado duas vezes, **passa para uma pessoa**.",
             "A good attendant does not always answer. If a detail is **missing**, it asks. If it knows, it answers. If the case is serious, out of scope or has gone wrong twice, it **hands over to a person**."),
            ("Pergunte uma coisa por vez, e só o que muda o próximo passo. Oito perguntas seguidas é formulário disfarçado de conversa.", "Ask one thing at a time, and only what changes the next step. Eight questions in a row is a form dressed up as a conversation.")]),
        ideia(("Passar o bastão, não a batata quente", "Pass the baton, not the hot potato"), [
            ("O assistente disse “vou transferir” e a atendente recebeu: “cliente aguardando”. A cliente teve que contar tudo de novo. Ficou pior que não ter assistente.",
             "The assistant said “I'll transfer you” and the attendant received: “customer waiting”. The customer had to explain everything again. Worse than having no assistant."),
            ("Uma passagem boa leva a ficha, o que já foi tentado, o motivo da passagem e o que a pessoa espera.", "A good handover carries the record, what has been tried, why it is being handed over and what the person expects.")], quem="tico"),
    ], [
        codigo(("Escreva a regra de decisão do assistente de reservas. A ordem importa: **risco ou pedido de pessoa** primeiro, depois duas falhas, depois o que falta.",
                "Write the booking assistant's decision rule. Order matters: **risk or a request for a human** first, then two failures, then what is missing."),
               '''
def proxima(estado, falhas=0, risco=False, pede_pessoa=False):
    if risco or pede_pessoa:
        return "encaminhar", "«urgente|urgent»" if risco else "«pedido da pessoa|requested»"
    if falhas ___ 2:
        return "encaminhar", "«duas falhas|two failures»"
    faltam = [campo for campo, valor in estado.items() if ___]
    if faltam:
        return "perguntar", ___
    return "responder", None

vazio = {"dia": None, "horas": None, "pessoas": None}
print(proxima({**vazio, "dia": "«quinta|Thursday»"}))
print(proxima({"dia": "«quinta|Thursday»", "horas": "14:00", "pessoas": 6}))
print(proxima(vazio, falhas=2), proxima(vazio, risco=True))
'''.replace('"perguntar"', '"«perguntar|ask»"').replace('"encaminhar"', '"«encaminhar|hand_over»"'), '''
def proxima(estado, falhas=0, risco=False, pede_pessoa=False):
    if risco or pede_pessoa:
        return "«encaminhar|hand_over»", "«urgente|urgent»" if risco else "«pedido da pessoa|requested»"
    if falhas >= 2:
        return "«encaminhar|hand_over»", "«duas falhas|two failures»"
    faltam = [campo for campo, valor in estado.items() if valor is None]
    if faltam:
        return "«perguntar|ask»", faltam[0]
    return "responder", None

vazio = {"dia": None, "horas": None, "pessoas": None}
print(proxima({**vazio, "dia": "«quinta|Thursday»"}))
print(proxima({"dia": "«quinta|Thursday»", "horas": "14:00", "pessoas": 6}))
print(proxima(vazio, falhas=2), proxima(vazio, risco=True))
''', [('proxima({"dia": "x", "horas": None, "pessoas": None}) == ("«perguntar|ask»", "horas")', "Falta o horário **e** o número de pessoas. Pergunte só o primeiro da lista.", "Both the time **and** the number of people are missing. Ask only for the first on the list."),
      ('proxima({"dia": "x", "horas": "y", "pessoas": 0})[0] == "responder"', "Zero é valor informado. Falta só o que é `None`.", "Zero is a given value. Only `None` is missing."),
      ('proxima(vazio, falhas=2)[0] == "«encaminhar|hand_over»" and proxima(vazio, falhas=3)[0] == "«encaminhar|hand_over»" and proxima(vazio, falhas=1)[0] == "«perguntar|ask»"', "Duas falhas ou mais já passam para uma pessoa; uma, não.", "Two failures or more go to a person; one does not.")],
               [("Se faltam três dados, quantas perguntas a pessoa recebe agora?", "If three details are missing, how many questions does the person get now?"), ("`>= 2` inclui o dois. O primeiro da lista é `faltam[0]`.", "`>= 2` includes two. The first on the list is `[0]`."), ("Médico pergunta “onde dói?” antes de “desde quando?”.", "A doctor asks “where does it hurt?” before “since when?”.")],
               ("Repare: quem decide o próximo passo é código comum, que dá para testar com dez linhas. O modelo entende a fala e redige a pergunta.", "Notice: the next step is decided by ordinary code you can test in ten lines. The model understands the message and drafts the question."),
               pecas=[">=", ">", "valor is None", "not valor", "faltam[0]", "faltam"]),
        escolha(("O assistente vai passar o caso para a Dona Ocre. Qual mensagem ajuda mais?", "The assistant is handing the case to Dona Ocre. Which message helps most?"),
                ops(("“Lia, 2207. Quer renovar; já renovou 2 vezes. Pede exceção até dia 20.”", "“Lia, 2207. Wants to renew; already renewed twice. Asks for an exception until the 20th.”", "Isso. Quem, o quê, por que travou e o que se espera: dá para agir em dez segundos.", "Yes. Who, what, why it is stuck and what is expected: enough to act in ten seconds."),
                    ("“Cliente com problema de renovação. Aguardando contato humano urgente.”", "“Customer with a renewal problem. Awaiting urgent contact from a human.”", "Quem? Qual problema? Urgente por quê? Ela vai ter de perguntar tudo.", "Who? What problem? Why urgent? They will have to ask everything again."),
                    ("A transcrição completa das 34 mensagens, para não se perder nenhum detalhe", "The full transcript of the 34 messages, so that not one detail is lost", "O essencial está lá, escondido. Mande como anexo, não como resumo.", "The essentials are in there, hidden. Send it as an attachment, not as the summary."),
                    ("“Neguei a renovação conforme a regra. A cliente não aceitou e quer falar com alguém.”", "“I refused the renewal under the rule. The customer did not accept it and wants to talk.”", "Falta quem é, o que ela pede e até quando. E já chega em tom de briga.", "It lacks who, what the person wants and by when. And it arrives sounding like a fight.")),
                [("O que você precisaria saber para resolver sem perguntar nada?", "What would you need to know to solve it without asking anything?"), ("Quem, pedido, obstáculo, próximo passo.", "Who, request, obstacle, next step."), ("Troca de turno no hospital: leito, quadro, o que foi feito, o que falta.", "A hospital shift change: bed, condition, what was done, what remains.")],
                ("E diga a verdade à pessoa: quem vai atender e quando. “Em instantes” às onze da noite é mentira.", "And tell the person the truth: who will reply and when. “In a moment” at eleven at night is a lie.")),
        escolha(("O assistente passa 45% das conversas para pessoas, e o gestor manda baixar para 10% “endurecendo” a regra. Qual é o risco?", "The assistant hands 45% of chats to people, and the manager orders it down to 10% by “tightening” the rule. What is the risk?"),
                ops(("Gente com caso sério ficar presa num laço com o robô", "People with serious cases getting stuck in a loop with the bot", "Isso. O número melhora no painel e piora na vida. Ataque a causa das passagens.", "Yes. The number improves on the dashboard and worsens in real life. Tackle the cause of the handovers."),
                    ("O custo de tokens subir mais do que o salário economizado", "Token costs rising more than the wages that were saved", "Pode subir, mas é pequeno perto do dano de travar um caso grave.", "They may rise, but that is small beside the harm of blocking a serious case."),
                    ("O modelo desaprender a responder às perguntas mais fáceis", "The model unlearning how to answer the easiest questions", "A regra não treina o modelo; ele segue igual.", "The rule does not train the model; it stays the same."),
                    ("As pessoas pararem de usar o chat por ele responder demais", "People abandoning the chat because it answers too much", "Se responde bem, usam. O problema é não deixar sair quem precisa.", "If it answers well, they use it. The problem is not letting out those who need it.")),
                [("O que o número deixa de contar?", "What does the number leave out?"), ("Pergunte **por que** 45% são passados: falta documento? pergunta mal entendida?", "Ask **why** 45% are handed over: a missing document? misunderstood questions?"), ("Esconder a porta de saída não faz ninguém gostar mais da loja.", "Hiding the exit does not make anyone like the shop more.")],
                ("Meça **resolvido**, não “contido”. Conte os motivos das passagens: consertar o mais comum vale mais que apertar a regra.", "Measure **resolved**, not “contained”. Count the reasons for handovers: fixing the most common one is worth more than tightening the rule.")),
    ], ("Pergunte **uma** coisa, responda o que sabe, e passe adiante por risco, pedido ou duas falhas. A passagem leva quem, o quê, o obstáculo e o próximo passo.", "Ask **one** thing, answer what you know, and hand over on risk, request or two failures. The handover carries who, what, the obstacle and the next step."),
        seo=("chatbot-quando-transferir-para-humano", "Quando o chatbot deve passar para um atendente humano", "Regras testáveis para perguntar, responder ou transferir, e o que uma boa passagem precisa levar. Aula grátis.")),
]

DESAFIO = licao(("O atendente da biblioteca", "The library attendant"), 14, [
    ideia(("Quinze minutos de conversa", "Fifteen minutes of conversation"), [
        ("A Biblioteca Baobá quer reservar salas de estudo pelo chat. A conversa real é bagunçada: a pessoa muda de ideia, conta a vida e manda o telefone no meio.",
         "The Baobab Library wants to book study rooms by chat. Real conversation is messy: people change their minds, tell their life story and drop a phone number in the middle."),
        ("Junte as peças: máscara, ficha de estado, corte por turno e a regra de decisão. O modelo já está roteirizado; o que vai ser testado é o **seu** código.",
         "Put the parts together: masking, state record, trimming by turn and the decision rule. The model is scripted; what gets tested is **your** code.")]),
], [
    codigo(("Complete o atendente. O modelo devolve um JSON com os fatos da última fala; o código cuida do resto. Nenhum telefone pode chegar ao modelo, e o contexto não pode levar mais que os 2 últimos turnos.",
            "Complete the attendant. The model returns a JSON with the facts from the last message; code handles the rest. No phone number may reach the model, and the context may not carry more than the last 2 turns."),
           '''
import json, re
from meerkat import Client, log

SISTEMA = "«Extraia dia, horas e pessoas da última fala, em JSON. Use null para o que não foi dito. A ficha atual vem junto da fala.|Extract day, hours and people from the last message, as JSON. Use null for anything not said. The current record comes with the message.»"
estado = {"dia": None, "horas": None, "pessoas": None}
historico = []

def com_ficha(ms):  # «a ficha muda a cada turno: vai no fim, para não quebrar o cache da instrução|the record changes every turn: it goes last, so as not to break the instruction's cache»
    return [*ms[:-1], {**ms[-1], "content": f"<ficha>{json.dumps(estado)}</ficha>\\n{ms[-1]['content']}"}]

def atender(texto):
    seguro = re.sub(r"\\(?\\d{2}\\)?\\s?\\d{4,5}-\\d{4}", "«[FONE]|[PHONE]»", texto)
    historico.append({"role": "user", "content": ___})
    r = cliente.create(model="mini", max_tokens=80, system=SISTEMA, messages=com_ficha(historico[___:]))
    historico.append(r.message)
    for campo, valor in json.loads(r.text).items():
        if campo in estado and ___:
            estado[campo] = valor
    faltam = [c for c, v in estado.items() if v is None]
    log(json.dumps(estado, ensure_ascii=False))
    return ("«perguntar|ask»", faltam[0]) if faltam else ("reservar", dict(estado))

for fala in falas:
    print(atender(fala))
'''.replace('"reservar"', '"«reservar|book»"'), '''
import json, re
from meerkat import Client, log

SISTEMA = "«Extraia dia, horas e pessoas da última fala, em JSON. Use null para o que não foi dito. A ficha atual vem junto da fala.|Extract day, hours and people from the last message, as JSON. Use null for anything not said. The current record comes with the message.»"
estado = {"dia": None, "horas": None, "pessoas": None}
historico = []

def com_ficha(ms):  # «a ficha muda a cada turno: vai no fim, para não quebrar o cache da instrução|the record changes every turn: it goes last, so as not to break the instruction's cache»
    return [*ms[:-1], {**ms[-1], "content": f"<ficha>{json.dumps(estado)}</ficha>\\n{ms[-1]['content']}"}]

def atender(texto):
    seguro = re.sub(r"\\(?\\d{2}\\)?\\s?\\d{4,5}-\\d{4}", "«[FONE]|[PHONE]»", texto)
    historico.append({"role": "user", "content": seguro})
    r = cliente.create(model="mini", max_tokens=80, system=SISTEMA, messages=com_ficha(historico[-3:]))
    historico.append(r.message)
    for campo, valor in json.loads(r.text).items():
        if campo in estado and valor is not None:
            estado[campo] = valor
    faltam = [c for c, v in estado.items() if v is None]
    log(json.dumps(estado, ensure_ascii=False))
    return ("«perguntar|ask»", faltam[0]) if faltam else ("«reservar|book»", dict(estado))

for fala in falas:
    print(atender(fala))
''', [('not any(re.search(r"\\d{4,5}-\\d{4}", m["content"]) for c in cliente.calls for m in c["messages"])', "Um telefone chegou ao modelo. Guarde no histórico o texto **mascarado**.", "A phone number reached the model. Store the **masked** text in the history."),
      ('all(1 <= len(c["messages"]) <= 3 and c["messages"][0]["role"] == "user" for c in cliente.calls)', "Dois turnos: a fala anterior, a resposta e a fala atual. São as 3 últimas mensagens: `historico[-3:]`.", "Two turns: the previous message, the reply and the current message. That is the last 3 messages: `history[-3:]`."),
      ('estado["dia"] == "«quinta|Thursday»" and estado["horas"] == "15:00"', "A ficha perdeu dados: `null` quer dizer “não falou agora” e não pode apagar.", "The record lost data: `null` means “didn't say it now” and must not erase."),
      ('estado["pessoas"] == 6 and "«reservar|book»" in _saida', "No fim são 6 pessoas, e a reserva deveria sair.", "In the end there are 6 people, and the booking should go through.")],
           [("O que sobra no contexto quando a primeira fala sai da janela? Quem guarda o dia?", "What is left in the context when the first message leaves the window? What holds the day?"), ("Duas falas da pessoa com uma resposta no meio dá 3 mensagens. Só troque valores que não são `None`.", "Two messages from the person with one reply between makes 3 messages. Only replace values that are not `None`."), ("`lista[-5:]` pega as cinco últimas.", "`list[-5:]` takes the last five.")],
           ("Com só 3 mensagens no contexto, a ficha segurou o dia dito lá no começo, a correção de 4 para 6 entrou e nenhum telefone saiu do servidor.", "With only 3 messages in context, the record held the day given at the start, the correction from 4 to 6 went in and no phone number left the server."),
           antes='''
from meerkat import Client
falas = ["«Oi! Queria uma sala na quinta.|Hi! I'd like a room on Thursday.»",
         "«Somos 4. Meu telefone é (11) 98888-1234, minha filha tem prova e está nervosa.|There are 4 of us. My phone is (11) 98888-1234, my daughter has an exam and is nervous.»",
         "«Ela estuda melhor à tarde. Às 15h dá?|She studies better in the afternoon. Is 3pm OK?»",
         "«Ah, vêm mais dois colegas. Então somos 6.|Oh, two more classmates are coming. So we're 6.»"]
cliente = Client(script=['{"dia": "«quinta|Thursday»", "horas": null, "pessoas": null}', '{"dia": null, "horas": null, "pessoas": 4}',
                         '{"dia": null, "horas": "15:00", "pessoas": null}', '{"dia": null, "horas": null, "pessoas": 6}'])
''', pecas=["seguro", "texto", "-3", "-1", "valor is not None"]),
    escolha(("O código acima **reservou** assim que a ficha ficou completa, e quando ela disse “somos 6” reservou de novo. Qual é o melhor conserto?", "The code above **booked** as soon as the record was complete, and when the person said “we're 6” it booked again. What is the best fix?"),
            ops(("Repetir os dados e só reservar depois de um “sim” para eles", "Read the details back and book only after a “yes” to them", "Isso. Ação com efeito pede confirmação do que vai ser feito, com os valores à vista.", "Yes. An action with an effect needs confirmation of what will be done, with the values in view."),
                ("Bloquear mudanças na ficha depois que ela fica completa", "Lock the record against changes once it becomes complete", "Aí a sala sai para 4 e aparecem 6.", "Then the room is booked for 4 and 6 turn up."),
                ("Esperar 5 minutos antes de reservar, para dar tempo de corrigir", "Wait 5 minutes before booking, to leave time for corrections", "Quem corrige no sexto minuto continua com duas salas.", "Whoever corrects in the sixth minute still ends up with two rooms."),
                ("Pedir ao modelo que perceba sozinho se a pessoa já terminou", "Ask the model to notice on its own whether the person is done", "Ele vai acertar quase sempre. O “quase” reserva sala dobrada.", "It will be right almost always. The “almost” books rooms twice.")),
            [("Como um bom balconista fecha um pedido?", "How does a good shop assistant close an order?"), ("Ficha completa não é o mesmo que ficha **confirmada**.", "A complete record is not the same as a **confirmed** one."), ("“Então são duas passagens para Recife, dia 12. Posso emitir?”", "“So that's two tickets to Recife on the 12th. Shall I issue them?”")],
            ("Confirmação com os valores exatos volta no mundo dos agentes. Lá, ela vale dinheiro.", "Confirmation with the exact values returns in the agents world. There, it is worth money.")),
    numero(("Sem cache: antes, cada conversa de 20 turnos reenviava tudo: 63.000 tokens. Agora cada chamada leva 400 de instrução e ficha mais 600 de janela. Qual a redução, em **%**?", "Without cache: before, each 20-turn conversation resent everything: 63,000 tokens. Now each call carries 400 of instruction and record plus 600 of window. What is the reduction, in **%**?"), 68.3,
           [("Quanto gastam os 20 turnos no novo formato?", "How much do the 20 turns use in the new format?"), ("Novo total = 20 × 1.000. Redução = 1 − novo ÷ antigo.", "New total = 20 × 1,000. Reduction = 1 − new ÷ old."), ("De 80 para 20: 1 − 20 ÷ 80 = 75%.", "From 80 to 20: 1 − 20 ÷ 80 = 75%.")],
           ("20.000 no lugar de 63.000: 68% a menos. E, com 40 turnos, o antigo quadruplicaria enquanto o novo só dobraria. Com cache a conta muda: reenviar tudo, só acrescentando no fim, sairia por uns 11.700 tokens equivalentes (6.000 novos + 57.000 a um décimo), menos que a janela, que mexe no começo e perde o cache. Meça os dois.", "20,000 instead of 63,000: 68% less. And with 40 turns the old one would quadruple while the new one would only double. With caching the sum changes: resending everything, only adding at the end, would cost about 11,700 equivalent tokens (6,000 new + 57,000 at a tenth), less than the window, which changes the beginning and loses the cache. Measure both."), tol=0.6, unidade=("%", "%"),
           erros=[(31.7, "Esse é o que sobrou. A redução é o que saiu.", "That is what is left. The reduction is what went away.", 0.6)]),
], ("Máscara, ficha, janela por turnos e decisão no código. O modelo **entende e redige**; quem lembra, protege e decide é o seu programa.", "Masking, record, window by turns and decisions in code. The model **understands and drafts**; your program remembers, protects and decides."))
DESAFIO["entrega"] = P("Entregue: um atendente que lembra o que importa, não expõe telefone e sabe o que falta perguntar.", "Delivered: an attendant that remembers what matters, exposes no phone numbers and knows what is left to ask.")
