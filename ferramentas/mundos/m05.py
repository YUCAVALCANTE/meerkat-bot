"""Mundo 05 · Burrow: embeddings, cosseno, índice com metadados, busca híbrida e avaliação de busca."""
from base import P, b_classificar, b_hibrida, b_limiar, b_ordenar, banca, codigo, escolha, glossario, ideia, licao, numero, ops

glossario({"produtos": "products", "avaliar": "evaluate", "pontos": "points", "por": "by", "docs": "docs", "pode": "allowed", "consulta": "query", "consultas": "queries", "vetor": "vector", "vetores": "vectors", "cosseno": "cosine_of", "escalar": "dot", "norma": "norm", "proximos": "nearest", "secao": "section",
           "assinatura": "fingerprint", "atualizar_indice": "refresh_index", "refeitos": "redone", "lista": "ranking", "listas": "rankings", "fundir": "fuse", "relevantes": "relevant", "achados": "found_ids", "gabarito": "answer_key",
           "sentido": "meaning", "hibrida": "hybrid", "exata": "exact", "vigente": "current", "publico": "audience", "leitor": "reader", "equipe": "staff", "ids": "ids", "pares": "pairs", "recall_medio": "mean_recall", "posto": "rank", "termo": "term", "avaliar": "evaluate", "nada": "none_found", "melhores": "top"})

MUNDO = {"numero": "05", "nome": "Burrow", "lugar": "m05", "ato": 2,
         "titulo": P("A toca dos sentidos parecidos", "The burrow of similar meanings"),
         "abertura": P("“Meu cachorro pode subir?” e “animais no elevador de serviço” não têm uma palavra em comum. Para achar um pelo outro, é preciso buscar por sentido, e saber quando isso engana.",
                       "“Can my dog come up?” and “pets in the service elevator” share not one key word. To find one from the other you must search by meaning, and know when that misleads."),
         "competencia": P("Explicar embeddings, calcular similaridade, montar um índice com filtros, juntar busca por palavras e por sentido e medir com recall@k e MRR",
                          "Explain embeddings, compute similarity, build an index with filters, combine word and meaning search, and measure with recall@k and MRR")}

DOCS5 = '''
docs = {
    "obras": "«Obras são permitidas de segunda a sexta, das 8h às 17h, e no sábado, das 9h às 13h.|Works are allowed Monday to Friday, 8am to 5pm, and Saturday, 9am to 1pm.»",
    "piscina": "«A piscina funciona das 7h às 22h. Convidados só com o morador presente.|The pool opens from 7am to 10pm. Guests only with the resident present.»",
    "animais": "«Animais de estimação circulam no colo ou na coleira pelo elevador de serviço.|Pets travel on a leash or carried, in the service elevator.»",
}
'''

LICOES = [
    licao(("Sentido em números", "Meaning in numbers"), 5, [
        ideia(("Um endereço para cada texto", "An address for every text"), [
            ("Um modelo de **embedding** transforma um texto em uma lista de números, um **vetor**. Textos de sentido parecido ganham vetores que apontam para o mesmo lado, mesmo sem palavras em comum.",
             "An **embedding** model turns a text into a list of numbers, a **vector**. Texts with similar meaning get vectors that point the same way, even with no words in common."),
            ("Os números sozinhos não dizem nada. Só servem para **comparar**. E só com vetores do **mesmo modelo**: misturar dois modelos é comparar um CEP com um telefone.",
             "The numbers alone say nothing. They are only good for **comparing**. And only with vectors from the **same model**: mixing two models is comparing a postcode with a phone number.")],
            termo=(("Embedding", "Embedding"), ("Vetor que representa o sentido de um texto, aprendido por um modelo a partir de muitos textos.", "A vector representing the meaning of a text, learnt by a model from many texts."))),
        ideia(("Aqui dá para espiar dentro", "Here you can peek inside"), [
            ("Nos modelos reais são centenas ou milhares de dimensões, e nenhuma tem nome. Na nossa oficina, cada dimensão é um assunto (barulho, piscina, animal...), para você entender a mecânica. A conta é a mesma.",
             "Real models have hundreds or thousands of dimensions, none with a name. In our workshop each dimension is a topic (noise, pool, pets...), so you can see the mechanics. The maths is the same."),
            ("Parecido **não** quer dizer verdadeiro, nem atual, nem permitido. “Pode obra no sábado” e “não pode obra no sábado” são vizinhos de porta.", "Similar does **not** mean true, or current, or allowed. “Works allowed on Saturday” and “works not allowed on Saturday” are next-door neighbours.")]),
    ], [
        codigo(("Ache o documento mais próximo de cada pergunta. O índice guarda o vetor de cada documento; a pergunta passa pelo **mesmo** `embed`.",
                "Find the document closest to each question. The index holds each document's vector; the question goes through the **same** `embed`."),
               '''
from meerkat import embed, cosine

indice = {id: embed(texto) for id, texto in docs.items()}

def buscar(pergunta):
    q = ___
    return max(indice, key=lambda id: ___)

for p in ["«meu cachorro pode subir comigo?|can my dog come up with me?»", "«dá para nadar à noite?|can I swim at night?»", "«posso usar a furadeira no sábado?|can I use a drill on Saturday?»"]:
    print(buscar(p), "<-", p)
''', '''
from meerkat import embed, cosine

indice = {id: embed(texto) for id, texto in docs.items()}

def buscar(pergunta):
    q = embed(pergunta)
    return max(indice, key=lambda id: cosine(q, indice[id]))

for p in ["«meu cachorro pode subir comigo?|can my dog come up with me?»", "«dá para nadar à noite?|can I swim at night?»", "«posso usar a furadeira no sábado?|can I use a drill on Saturday?»"]:
    print(buscar(p), "<-", p)
''', [('buscar("«meu cachorro pode subir comigo?|can my dog come up with me?»") == "«animais|pets»"', "A pergunta do cachorro deveria achar a regra dos animais. Compare o vetor da pergunta com o de cada documento.", "The dog question should find the pets rule. Compare the question's vector with each document's."),
      ('buscar("«dá para nadar à noite?|can I swim at night?»") == "«piscina|pool»" and buscar("«posso usar a furadeira no sábado?|can I use a drill on Saturday?»") == "«obras|works»"', "Nadar deveria achar a piscina, e furadeira, as obras.", "Swimming should find the pool, and the drill, the works.")],
               [("O que precisa ser comparado com o quê?", "What must be compared with what?"), ("Primeiro `embed` na pergunta; depois `cosine` entre ela e `indice[id]`.", "First `embed` the question; then `cosine` between it and `index[id]`."), ("`max(notas, key=lambda n: notas[n])` devolve o nome com a maior nota.", "`max(scores, key=lambda n: scores[n])` returns the name with the highest score.")],
               ("“Cachorro” achou “animais de estimação”, e “nadar” achou “piscina”, sem nenhuma palavra igual. Uma busca por texto comum voltaria vazia.", "“Dog” found “pets” and “swim” found “pool”, with no shared word. An ordinary text search would have come back empty."),
               antes=DOCS5.replace('"obras"', '"«obras|works»"').replace('"piscina"', '"«piscina|pool»"').replace('"animais"', '"«animais|pets»"'),
               pecas=["embed(pergunta)", "pergunta", "cosine(q, indice[id])", "len(docs[id])"]),
        escolha(("Alguém pergunta: “posso pousar um drone na sacada?”. Não há regra sobre drones. O que a busca por sentido devolve?", "Someone asks: “can I land a drone on my balcony?”. There is no rule about drones. What does the meaning search return?"),
                ops(("O documento menos distante, mesmo sem nada a ver", "The least distant document, even if it is unrelated", "Isso. Sempre existe um mais próximo. Cabe a você dizer se está perto o bastante.", "Yes. There is always a closest one. It is up to you to say whether it is close enough."),
                    ("Uma lista vazia, porque nenhum documento fala de drones", "An empty list, because none of the documents mentions drones", "Quem volta vazia é a busca por palavras. Esta sempre tem um primeiro lugar.", "Word search is what comes back empty. This one always has a first place."),
                    ("Um erro, porque a palavra drone não existe no índice", "An error, because the word drone does not exist in the index", "O modelo gera vetor para qualquer texto, conhecido ou não.", "The model produces a vector for any text, known or not."),
                    ("Todos os documentos, com a mesma nota para cada um deles", "All of the documents, with the same score for each of them", "As notas saem baixas, mas diferentes. Alguma será a maior.", "Scores come out low, but different. One of them will be the highest.")),
                [("“O mais próximo” é o mesmo que “próximo”?", "Is “the closest” the same as “close”?"), ("`max` sempre devolve alguém, até entre notas péssimas.", "`max` always returns someone, even among terrible scores."), ("O restaurante mais perto no deserto pode estar a 200 km.", "The nearest restaurant in the desert may be 200 km away.")],
                ("Por isso o sistema precisa de um limite para dizer “não achei”. É assunto do mundo 06.", "That is why the system needs a threshold for saying “not found”. World 06 covers it.")),
        banca(("Que tipo de busca resolve melhor cada pergunta?", "Which kind of search handles each question best?"),
              b_classificar({"sen": ("Por sentido", "By meaning"), "pal": ("Por palavras", "By words"), "sql": ("Consulta com filtro", "Filtered query")}, [
                  (("“algo para dormir no mato sem me molhar”", "“something to sleep in outdoors without getting wet”"), "sen", ("Ninguém disse “barraca impermeável”.", "Nobody said “waterproof tent”.")),
                  (("“erro E-4471 no leitor de cartão”", "“error E-4471 on the card reader”"), "pal", ("Um código só serve se for exatamente ele.", "A code is only useful if it is exactly that one.")),
                  (("“pedidos acima de 500 reais em março”", "“orders above 500 in March”"), "sql", ("Conta e data são trabalho de banco de dados.", "Amounts and dates are a database's job.")),
                  (("“meu filho pequeno pode entrar sozinho na água?”", "“can my little boy go in the water alone?”"), "sen", ("A regra fala de “menores” e “piscina”.", "The rule talks about “minors” and the “pool”.")),
                  (("“manual do modelo TX-90”", "“manual for model TX-90”"), "pal", ("TX-90 e TX-80 são quase iguais em sentido e muito diferentes na sua mão.", "TX-90 and TX-80 are nearly equal in meaning and very different in your hand."))]),
              [("A pessoa sabe o nome exato do que procura?", "Does the person know the exact name of what they seek?"), ("Código e nome próprio: palavras. Descrição: sentido. Número, soma e data: banco.", "Codes and proper names: words. Descriptions: meaning. Numbers, sums and dates: database."), ("Na livraria: “o ISBN tal” ou “aquele de um menino bruxo”.", "In a bookshop: “ISBN such-and-such” or “the one about a boy wizard”.")],
              ("Busca por sentido é uma ferramenta, não um substituto para as outras duas.", "Search by meaning is one tool, not a replacement for the other two.")),
    ], ("Embedding é o endereço do sentido. Serve para **comparar**, só com vetores do mesmo modelo, e **sempre** existe um mais próximo, até quando nada serve.", "An embedding is an address for meaning. It is for **comparing**, only with vectors from the same model, and there is **always** a closest one, even when nothing fits."),
        seo=("o-que-sao-embeddings", "O que são embeddings e para que servem", "Busca por sentido explicada com Python: como textos viram vetores e por que sempre existe um resultado mais próximo.")),

    licao(("O ângulo entre dois textos", "The angle between two texts"), 6, [
        ideia(("Direção, não tamanho", "Direction, not length"), [
            ("O **cosseno** mede o ângulo entre dois vetores: 1 é a mesma direção, 0 é nada a ver, −1 é a direção oposta. Ele ignora o tamanho do vetor e olha só para onde aponta.",
             "The **cosine** measures the angle between two vectors: 1 is the same direction, 0 is unrelated, −1 is the opposite direction. It ignores the vector's length and looks only at where it points."),
            ("A conta: multiplique posição por posição e some (o **produto escalar**); divida pelo tamanho de cada vetor.", "The sum: multiply position by position and add up (the **dot product**); divide by the length of each vector."),
            ("Se os vetores já vêm com tamanho 1, o produto escalar **é** o cosseno. Por isso muita gente normaliza antes de guardar. Confira se o seu modelo e o seu banco já fazem isso.", "If vectors already have length 1, the dot product **is** the cosine. That is why many people normalise before storing. Check whether your model and database already do it.")]),
        ideia(("0,82 é bom?", "Is 0.82 good?"), [
            ("Vi que um par deu 0,82 e escrevi no código: “acima de 0,8 é relevante”. Aí trocamos de modelo de embedding e tudo passou a dar acima de 0,8.", "I saw one pair score 0.82 and wrote in the code: “above 0.8 is relevant”. Then we changed embedding model and everything started scoring above 0.8."),
            ("Cosseno não é porcentagem. Cada modelo tem a sua escala. O corte sai dos **seus** exemplos, e muda quando o modelo muda.", "Cosine is not a percentage. Each model has its own scale. The cut-off comes from **your** examples, and changes when the model changes.")], quem="tico"),
        ideia(("Escolher o modelo de embedding", "Choosing the embedding model"), [
            ("Quatro perguntas. Ele vai bem em **português**? Aceita o tamanho dos seus trechos? Pede modos diferentes para **pergunta** e **documento** (muitos pedem, e trocar os dois derruba a busca em silêncio)? Quantas **dimensões** tem, já que o dobro delas ocupa o dobro do espaço?",
             "Four questions. Does it do well in **your language**? Does it accept the length of your passages? Does it want different modes for **questions** and **documents** (many do, and mixing them up quietly ruins the search)? How many **dimensions** does it have, since twice as many take twice the space?"),
            ("Ranking público serve para montar a lista curta. Quem decide é o **seu** conjunto de ouro, com as suas perguntas. E trocar depois custa refazer o índice inteiro.",
             "Public rankings are good for a shortlist. What decides is **your** golden set, with your questions. And changing later means rebuilding the whole index.")]),
    ], [
        numero(("A = (3, 4) e B = (4, 3). Qual é o cosseno entre eles?", "A = (3, 4) and B = (4, 3). What is the cosine between them?"), 0.96,
               [("Quanto dá 3 × 4 + 4 × 3?", "What is 3 × 4 + 4 × 3?"), ("Divida o produto escalar pelo tamanho de A vezes o tamanho de B. O tamanho de (3, 4) é √(9 + 16) = 5.", "Divide the dot product by the length of A times the length of B. The length of (3, 4) is √(9 + 16) = 5."), ("Para (1, 0) e (3, 4): 3 ÷ (1 × 5) = 0,6.", "For (1, 0) and (3, 4): 3 ÷ (1 × 5) = 0.6.")],
               ("24 ÷ (5 × 5) = 0,96: quase a mesma direção.", "24 ÷ (5 × 5) = 0.96: almost the same direction."), tol=0.005,
               erros=[(24, "Esse é o produto escalar. Falta dividir pelos dois tamanhos.", "That is the dot product. You still need to divide by both lengths.")]),
        codigo(("Escreva o cosseno à mão, sem biblioteca. E cuide do vetor de zeros, que não aponta para lado nenhum: devolva 0.",
                "Write the cosine by hand, without a library. And handle the all-zeros vector, which points nowhere: return 0."),
               '''
import math

def cosseno(a, b):
    escalar = sum(___ for x, y in zip(a, b))
    norma_a = math.sqrt(sum(x * x for x in a))
    norma_b = math.sqrt(sum(y * y for y in b))
    if ___:
        return 0.0
    return escalar / (___)

print(round(cosseno([3, 4], [4, 3]), 2))
print(round(cosseno([3, 4], [30, 40]), 2))
print(cosseno([1, 0], [0, 0]))
''', '''
import math

def cosseno(a, b):
    escalar = sum(x * y for x, y in zip(a, b))
    norma_a = math.sqrt(sum(x * x for x in a))
    norma_b = math.sqrt(sum(y * y for y in b))
    if norma_a == 0 or norma_b == 0:
        return 0.0
    return escalar / (norma_a * norma_b)

print(round(cosseno([3, 4], [4, 3]), 2))
print(round(cosseno([3, 4], [30, 40]), 2))
print(cosseno([1, 0], [0, 0]))
''', [('_perto(cosseno([3, 4], [4, 3]), 0.96)', "Para (3, 4) e (4, 3) o esperado é 0,96: soma dos produtos dividida pelo **produto** das normas.", "For (3, 4) and (4, 3) the expected value is 0.96: sum of products divided by the **product** of the norms."),
      ('_perto(cosseno([3, 4], [30, 40]), 1) and _perto(cosseno([1, 0], [-1, 0]), -1)', "O tamanho do vetor não pode mudar o resultado.", "The vector's length must not change the result."),
      ('cosseno([0, 0], [1, 2]) == 0 and cosseno([1, 2], [0, 0]) == 0', "Qualquer um dos dois pode ser zero: use `or`.", "Either one may be zero: use `or`.")],
               [("O que não pode ficar embaixo da divisão?", "What must not be under a division?"), ("Escalar = soma de `x * y`. Embaixo, as duas normas multiplicadas.", "Dot = sum of `x * y`. Below, the two norms multiplied."), ("Média com lista vazia: `if not lista: return 0`.", "Mean of an empty list: `if not list: return 0`.")],
               ("(3, 4) e (30, 40) dão 1: um é dez vezes o outro, na mesma direção. Texto longo não ganha de texto curto por ser longo.", "(3, 4) and (30, 40) give 1: one is ten times the other, in the same direction. A long text does not beat a short one just by being long."),
               pecas=["x * y", "x + y", "norma_a == 0 or norma_b == 0", "norma_a * norma_b", "norma_a + norma_b"]),
        banca(("Cada ponto é um documento, com a nota de semelhança e se ele **servia** ou não. Escolha o corte que pega pelo menos **85%** dos que servem, com **75%** ou mais de acerto entre os escolhidos.",
               "Each dot is a document, with its similarity score and whether it was **useful** or not. Choose the cut-off that catches at least **85%** of the useful ones, with **75%** or more of those chosen being right."),
              b_limiar([[.31, 0], [.36, 0], [.41, 0], [.44, 0], [.47, 1], [.49, 0], [.52, 0], [.56, 1], [.58, 0], [.61, 1], [.63, 1], [.66, 0], [.68, 1], [.71, 1], [.74, 1], [.78, 1], [.81, 1], [.86, 1]],
                       {"positivo": ("servia", "useful"), "negativo": ("não servia", "not useful")}, ("semelhança com a pergunta", "similarity to the question"), {"recall_min": .85, "precisao_min": .75}, inicial=.8),
              [("O que acontece com os que servem quando você sobe o corte?", "What happens to the useful ones as you raise the cut-off?"), ("Baixe devagar a partir de 0,8 e observe os dois números.", "Go down slowly from 0.8 and watch both numbers."), ("Rede de malha grossa solta peixe bom; rede fina traz alga junto.", "A coarse net loses good fish; a fine one brings in seaweed.")],
              ("O corte ficou por volta de 0,55, bem longe do 0,8 “de cabeça” do Tico. E valeria só para este modelo e estes documentos.", "The cut-off landed around 0.55, far from Tico's off-the-cuff 0.8. And it would hold only for this model and these documents."),
              previsao=(("Tico quer cortar em **0,8**, “para garantir”. O que você acha que acontece?", "Tico wants to cut at **0.8**, “to be safe”. What do you think happens?"),
                        [("Passa muita coisa que não serve", "A lot of useless documents get through"), ("Pega quase tudo o que serve", "It catches nearly everything useful"), ("O que passa serve, mas quase tudo o que servia fica de fora", "What passes is useful, but most of the useful ones are left out")], 2,
                        ("Com 0,8 passam 2 dos 10 documentos que serviam. A régua começa exatamente aí: veja os números e ajuste.", "At 0.8, 2 of the 10 useful documents pass. The ruler starts right there: read the numbers and adjust."))),
    ], ("Cosseno = produto escalar ÷ tamanhos. Mede **direção**. Não é porcentagem: o corte sai dos seus exemplos e muda com o modelo.", "Cosine = dot product ÷ lengths. It measures **direction**. It is not a percentage: the cut-off comes from your examples and changes with the model."),
        seo=("similaridade-de-cosseno-python", "Similaridade de cosseno em Python, à mão", "Calcule o cosseno entre vetores sem biblioteca, entenda o que ele mede e como escolher um limite para busca semântica.")),

    licao(("Um índice que presta contas", "An index that answers for itself"), 6, [
        ideia(("Vetor sozinho não basta", "A vector alone is not enough"), [
            ("Cada entrada do índice leva o vetor **e** a ficha: de que documento veio, que seção, a data, a versão, quem pode ver. Sem a ficha não dá para citar, filtrar nem apagar.",
             "Each index entry carries the vector **and** a record: which document it came from, which section, the date, the version, who may see it. Without the record you cannot cite, filter or delete."),
            ("O filtro entra **antes** de escolher os melhores. Pegar os 5 primeiros e só depois tirar os proibidos pode deixar zero.", "Filtering comes **before** picking the best. Taking the top 5 and only then removing forbidden ones may leave zero.")]),
        ideia(("O índice envelhece calado", "The index ages in silence"), [
            ("A regra da piscina mudou na segunda. O índice foi feito no domingo. O assistente vai jurar a regra antiga, com fonte e tudo.", "The pool rule changed on Monday. The index was built on Sunday. The assistant will swear by the old rule, source and all."),
            ("Guarde uma **assinatura** (hash) do texto. Mudou a assinatura, refaz o vetor. Sumiu o documento, some a entrada. Assim você só paga pelo que mudou.", "Store a **fingerprint** (hash) of the text. Fingerprint changed, redo the vector. Document gone, entry gone. That way you only pay for what changed.")], quem="ocre"),
    ], [
        codigo(("Complete a busca: descarte o que não é vigente ou não é para o público de quem pergunta, e devolva os `k` melhores com a nota.",
                "Complete the search: discard what is not current or not for the asker's audience, and return the best `k` with their scores."),
               '''
from meerkat import embed, cosine, log_search

indice = [{**d, "vetor": embed(d["texto"])} for d in acervo]

def buscar(pergunta, publico, k=2):
    q = embed(pergunta)
    pode = [d for d in indice if ___ and publico in d["publico"]]
    notas = [(cosine(q, d["vetor"]), d["id"]) for d in pode]
    melhores = sorted(notas, ___)[:k]
    log_search(pergunta, [(id, n) for n, id in melhores])
    return [id for n, id in melhores]

print(buscar("«até que horas posso nadar?|until what time can I swim?»", "leitor"))
print(buscar("«até que horas posso nadar?|until what time can I swim?»", "equipe"))
'''.replace('"leitor"', '"«morador|resident»"').replace('"equipe"', '"«equipe|staff»"'), '''
from meerkat import embed, cosine, log_search

indice = [{**d, "vetor": embed(d["texto"])} for d in acervo]

def buscar(pergunta, publico, k=2):
    q = embed(pergunta)
    pode = [d for d in indice if d["vigente"] and publico in d["publico"]]
    notas = [(cosine(q, d["vetor"]), d["id"]) for d in pode]
    melhores = sorted(notas, reverse=True)[:k]
    log_search(pergunta, [(id, n) for n, id in melhores])
    return [id for n, id in melhores]

print(buscar("«até que horas posso nadar?|until what time can I swim?»", "«morador|resident»"))
print(buscar("«até que horas posso nadar?|until what time can I swim?»", "«equipe|staff»"))
''', [('"P-2024" not in buscar("«até que horas posso nadar?|until what time can I swim?»", "«morador|resident»")', "A regra de 2024 não vale mais. Exija `d[\"vigente\"]`.", "The 2024 rule is no longer valid. Require `d[\"current\"]`."),
      ('buscar("«até que horas posso nadar?|until what time can I swim?»", "«morador|resident»")[0] == "P-2026"', "O melhor vem primeiro: ordene da maior nota para a menor, com `reverse=True`.", "Best goes first: sort from highest score to lowest, with `reverse=True`."),
      ('"P-EQ" not in buscar("«até que horas posso nadar?|until what time can I swim?»", "«morador|resident»", 9) and "P-EQ" in buscar("«até que horas posso nadar?|until what time can I swim?»", "«equipe|staff»", 9)', "O procedimento interno só pode aparecer para a equipe.", "The internal procedure may only appear for staff.")],
               [("Quais entradas nem deveriam concorrer?", "Which entries should not even compete?"), ("O campo `vigente` já é verdadeiro ou falso. `sorted` ordena do menor para o maior; inverta.", "The `current` field is already true or false. `sorted` goes from low to high; reverse it."), ("Concurso: primeiro confere os inscritos válidos, depois dá as notas.", "A contest: first check who is eligible, then give marks.")],
               ("A permissão ficou no **código**, antes do modelo. Se um documento proibido entra no contexto, nenhuma instrução garante que ele não saia na resposta.", "Permission lives in **code**, before the model. If a forbidden document enters the context, no instruction guarantees it will not come out in the answer."),
               antes='''
acervo = [
    {"id": "P-2024", "texto": "«A piscina funciona das 7h às 20h para nadar.|The pool is open 7am to 8pm for swimming.»", "vigente": False, "publico": ["«morador|resident»", "«equipe|staff»"]},
    {"id": "P-2026", "texto": "«A piscina funciona das 7h às 22h. Convidados com o morador.|The pool is open 7am to 10pm. Guests with the resident.»", "vigente": True, "publico": ["«morador|resident»", "«equipe|staff»"]},
    {"id": "P-EQ", "texto": "«Piscina, equipe: cloro às 5h, chave do cofre com a administração.|Pool, staff: chlorine at 5am, safe key with the management.»", "vigente": True, "publico": ["«equipe|staff»"]},
    {"id": "O-1", "texto": "«Obras de segunda a sexta, das 8h às 17h.|Works Monday to Friday, 8am to 5pm.»", "vigente": True, "publico": ["«morador|resident»", "«equipe|staff»"]},
]
''', pecas=['d["vigente"]', 'd["id"]', "reverse=True", "reverse=False"]),
        codigo(("Faça a atualização barata: refaça o vetor só do que é novo ou mudou, e tire do índice o que saiu do acervo.",
                "Do the cheap refresh: redo the vector only for what is new or changed, and remove from the index what left the library."),
               '''
import hashlib
from meerkat import embed

def assinatura(texto):
    return hashlib.sha256(texto.encode()).hexdigest()[:12]

def atualizar_indice(indice, docs):
    refeitos = []
    for id, texto in docs.items():
        a = assinatura(texto)
        if id not in indice or ___:
            indice[id] = {"assinatura": a, "vetor": embed(texto)}
            refeitos.append(id)
    for id in ___:
        if id not in docs:
            del indice[id]
    return refeitos

indice = {}
print(atualizar_indice(indice, {"a": "«piscina até 20h|pool until 8pm»", "b": "«obras até 17h|works until 5pm»", "c": "«festa no salão|party in the hall»"}))
print(atualizar_indice(indice, {"a": "«piscina até 22h|pool until 10pm»", "b": "«obras até 17h|works until 5pm»"}))
print(sorted(indice))
''', '''
import hashlib
from meerkat import embed

def assinatura(texto):
    return hashlib.sha256(texto.encode()).hexdigest()[:12]

def atualizar_indice(indice, docs):
    refeitos = []
    for id, texto in docs.items():
        a = assinatura(texto)
        if id not in indice or indice[id]["assinatura"] != a:
            indice[id] = {"assinatura": a, "vetor": embed(texto)}
            refeitos.append(id)
    for id in list(indice):
        if id not in docs:
            del indice[id]
    return refeitos

indice = {}
print(atualizar_indice(indice, {"a": "«piscina até 20h|pool until 8pm»", "b": "«obras até 17h|works until 5pm»", "c": "«festa no salão|party in the hall»"}))
print(atualizar_indice(indice, {"a": "«piscina até 22h|pool until 10pm»", "b": "«obras até 17h|works until 5pm»"}))
print(sorted(indice))
''', [('(lambda i: (atualizar_indice(i, {"a": "x", "b": "y"}), atualizar_indice(i, {"a": "x2", "b": "y"}))[1])({}) == ["a"]', "Só o documento que mudou deveria ser refeito. Compare a assinatura guardada com a nova.", "Only the changed document should be redone. Compare the stored fingerprint with the new one."),
      ('sorted(indice) == ["a", "b"]', "O documento `c` saiu do acervo e deveria sair do índice.", "Document `c` left the library and should leave the index.")],
               [("Como saber que o texto mudou sem guardar o texto?", "How can you tell the text changed without keeping it?"), ("Assinatura guardada diferente da nova: refaça. Para apagar durante o laço, percorra uma **cópia** das chaves.", "Stored fingerprint differs from the new: redo it. To delete inside the loop, go through a **copy** of the keys."), ("`for x in list(d): del d[x]` funciona; sem o `list`, o Python reclama.", "`for x in list(d): del d[x]` works; without `list`, Python complains.")],
               ("Na segunda passada só `a` foi refeito. Com 100 mil documentos e 50 mudanças por dia, é a diferença entre centavos e uma reindexação completa. Trocou o **modelo** de embedding? Aí refaz tudo, sem atalho. E cuidado: a assinatura olha só o texto. Se mudar **quem pode ver** ou a vigência, atualize a ficha sempre, mesmo sem refazer o vetor.", "On the second pass only `a` was redone. With 100,000 documents and 50 changes a day, that is the difference between pennies and a full reindex. Changed the embedding **model**? Then redo everything, no shortcut. And beware: the fingerprint only looks at the text. If **who may see it** or its validity changes, always update the record, even without redoing the vector."),
               pecas=['indice[id]["assinatura"] != a', 'indice[id]["assinatura"] == a', "list(indice)", "docs"]),
        escolha(("O índice tem 2 milhões de trechos, e comparar a pergunta com todos leva 3 segundos. O banco oferece busca **aproximada** em 20 ms. O que você precisa verificar?", "The index has 2 million passages, and comparing the question with all of them takes 3 seconds. The database offers **approximate** search in 20 ms. What must you check?"),
                ops(("Quantos dos melhores a versão rápida ainda acha", "How many of the true best the fast version still finds", "Isso. Compare com a busca exata em uma amostra: é o recall do índice.", "Yes. Compare against exact search on a sample: that is the index's recall."),
                    ("Se os vetores aproximados continuam com tamanho igual a 1", "Whether the approximate vectors still have length equal to 1", "Os vetores não mudam. O que muda é quantos são visitados.", "The vectors do not change. What changes is how many are visited."),
                    ("Se a busca devolve sempre a mesma quantidade de trechos", "Whether the search always returns the same number of passages", "Devolver 5 é fácil. A questão é se são os 5 certos.", "Returning 5 is easy. The question is whether they are the right 5."),
                    ("Nada, porque aproximada quer dizer arredondada nas casas", "Nothing, because approximate just means rounded decimals", "Quer dizer que ela pode pular o melhor trecho inteiro.", "It means it may skip the best passage altogether.")),
                [("O que a versão rápida deixa de fazer?", "What does the fast version leave out?"), ("Ela visita só uma parte dos vetores. Então pode perder alguém.", "It visits only part of the vectors. So it may miss someone."), ("Procurar a chave só nos lugares prováveis é rápido, e às vezes ela está no congelador.", "Looking for the keys only in likely places is fast, and sometimes they are in the freezer.")],
                ("Índices como o HNSW trocam um pouco de recall por muita velocidade, e deixam regular essa troca. Até uns milhares de trechos, a busca exata costuma bastar.", "Indexes such as HNSW trade a little recall for a lot of speed, and let you tune the trade. Up to a few thousand passages, exact search is usually enough.")),
    ], ("Vetor **mais** ficha. Filtre versão e permissão **antes** do corte, refaça só o que mudou e meça o que a busca aproximada perde.", "Vector **plus** record. Filter version and permission **before** the cut, redo only what changed and measure what approximate search loses."),
        seo=("indice-vetorial-metadados-python", "Índice vetorial com metadados e filtros, em Python", "Monte um índice de busca semântica com versão, permissão e atualização por hash. E quando usar busca aproximada (HNSW).")),

    licao(("Duas buscas pensam melhor que uma", "Two searches think better than one"), 7, [
        ideia(("Onde o sentido tropeça", "Where meaning stumbles"), [
            ("A busca por sentido confunde códigos (`E-4471` e `E-4417`), nomes raros e negação. A busca por palavras, como o **BM25**, acerta esses e erra os sinônimos.",
             "Search by meaning mixes up codes (`E-4471` and `E-4417`), rare names and negation. Word search, such as **BM25**, gets those right and misses synonyms."),
            ("A **busca híbrida** roda as duas e junta os resultados. É o arranjo mais comum em sistemas sérios.", "**Hybrid search** runs both and combines the results. It is the most common set-up in serious systems.")],
            termo=(("BM25", "BM25"), ("Nota por palavras: vale mais a palavra rara no acervo e menos a repetição e o texto comprido.", "A word-based score: a word rare in the library counts more; repetition and long texts count less."))),
        ideia(("Juntar posições, não notas", "Combine positions, not scores"), [
            ("O cosseno nunca passa de 1; o BM25 pode dar 14. Somar os dois é somar metros com quilos.", "Cosine never goes above 1; BM25 may give 14. Adding them is adding metres to kilos."),
            ("A **fusão por posição** (RRF) resolve: cada lista dá 1 ÷ (60 + posição) a cada documento, e somam-se os pontos. Quem aparece bem nas duas listas sobe. O 60 só amacia a vantagem do primeiro lugar.",
             "**Reciprocal rank fusion** (RRF) solves it: each list gives 1 ÷ (60 + position) to each document, and points are added. Whoever does well in both lists rises. The 60 just softens the advantage of first place.")]),
    ], [
        codigo(("Escreva a fusão por posição. A posição começa em **1**. Documento ausente de uma lista não ganha pontos dela.",
                "Write reciprocal rank fusion. Positions start at **1**. A document missing from a list gets no points from it."),
               '''
def fundir(listas, c=60):
    pontos = {}
    for lista in listas:
        for posto, id in enumerate(lista, start=___):
            pontos[id] = pontos.get(id, 0) + ___
    return sorted(pontos, key=pontos.get, reverse=True)

por_sentido = ["manual", "garantia", "erro-4417", "erro-4471"]
por_palavras = ["erro-4471", "manual"]
print(fundir([por_sentido, por_palavras]))
'''.replace('"garantia"', '"«garantia|warranty»"').replace('"erro-4417"', '"E-4417"').replace('"erro-4471"', '"E-4471"'), '''
def fundir(listas, c=60):
    pontos = {}
    for lista in listas:
        for posto, id in enumerate(lista, start=1):
            pontos[id] = pontos.get(id, 0) + 1 / (c + posto)
    return sorted(pontos, key=pontos.get, reverse=True)

por_sentido = ["manual", "«garantia|warranty»", "E-4417", "E-4471"]
por_palavras = ["E-4471", "manual"]
print(fundir([por_sentido, por_palavras]))
''', [('fundir([["a", "b"], ["b", "a", "c"]])[-1] == "c"', "Quem aparece em uma lista só, e no fim dela, deveria ficar por último.", "Whoever appears in only one list, at the end of it, should come last."),
      ('fundir([por_sentido, por_palavras])[:2] == ["manual", "E-4471"]', "Os dois que aparecem nas duas listas deveriam ficar na frente. Some 1 ÷ (c + posição).", "The two that appear in both lists should come first. Add 1 ÷ (c + position)."),
      ('fundir([["a", "x", "y", "z", "b"], ["b"], ["a"]], c=0)[0] == "a" and fundir([["x", "y", "a"], ["z", "w", "a"]], c=0)[0] in ("x", "z")', "Confira a posição: o primeiro da lista é 1, e o divisor é `c + posto`.", "Check the position: first in the list is 1, and the divisor is `c + rank`.")],
               [("Quem merece mais: o 1º de uma lista ou o 2º das duas?", "Who deserves more: 1st in one list or 2nd in both?"), ("`enumerate(lista, start=1)`; pontos = 1 ÷ (c + posição).", "`enumerate(list, start=1)`; points = 1 ÷ (c + position)."), ("2º nas duas: 2 × 1/62 = 0,032. 1º em uma só: 1/61 = 0,016.", "2nd in both: 2 × 1/62 = 0.032. 1st in only one: 1/61 = 0.016.")],
               ("O código E-4471 estava em 4º por sentido, atrás do vizinho errado, e subiu para 2º. E ninguém precisou ajustar escala nenhuma.", "Code E-4471 was 4th by meaning, behind its wrong neighbour, and rose to 2nd. And nobody had to tune any scale."),
               pecas=["1", "0", "1 / (c + posto)", "1 / c + posto", "c + posto"]),
        banca(("Outra forma de juntar é dar um **peso** ao sentido. Ache o peso em que a busca encontra **todos** os documentos certos entre os 2 primeiros, nas quatro perguntas.", "Another way to combine is to give meaning a **weight**. Find the weight at which the search finds **all** the right documents in the top 2, for all four questions."),
              b_hibrida([
                  (("erro E-4471 no leitor", "error E-4471 on the reader"), [("E-4471", ("Leitor: erro E-4471, limpe o sensor", "Reader: error E-4471, clean the sensor"), .95, .62, 1), ("E-4417", ("Leitor: erro E-4417, troque a pilha", "Reader: error E-4417, change the battery"), .35, .80, 0), ("manual", ("Manual do leitor de cartão", "Card reader manual"), .30, .74, 0), ("wifi", ("Senha do wi-fi", "Wi-fi password"), .0, .10, 0)]),
                  (("lugar para dormir no mato", "somewhere to sleep in the wild"), [("T-40", ("Barraca para 3 pessoas", "Tent for 3 people"), .05, .90, 1), ("mato", ("Cortador de mato elétrico", "Electric wild-grass trimmer"), .72, .25, 0), ("rede", ("Rede de camping", "Camping hammock"), .08, .78, 1), ("bota", ("Bota de trilha", "Hiking boot"), .06, .30, 0)]),
                  (("garantia da lanterna", "torch warranty"), [("G-2", ("Garantia de lanternas: 12 meses", "Torch warranty: 12 months"), .90, .88, 1), ("L-7", ("Lanterna de cabeça L-7", "Head torch L-7"), .45, .55, 0), ("troca", ("Prazo de troca", "Exchange period"), .05, .60, 0)]),
                  (("posso devolver o que não serviu?", "can I return what didn't fit?"), [("troca", ("Troca em até 30 dias", "Exchange within 30 days"), .10, .86, 1), ("medidas", ("Tabela de medidas", "Size chart"), .15, .58, 0), ("devolver", ("Devolver livros emprestados", "Return borrowed books"), .66, .52, 0), ("frete", ("Frete e prazos", "Shipping and times"), .05, .35, 0)])], 2, .99),
              [("O que cada extremo do controle erra?", "What does each end of the slider get wrong?"), ("Só palavras perde a barraca. Só sentido perde o código. Procure no meio.", "Words only loses the tent. Meaning only loses the code. Look in the middle."), ("Duas testemunhas: uma viu o rosto, a outra anotou a placa.", "Two witnesses: one saw the face, the other wrote down the number plate.")],
              ("Nem 0 nem 1. O peso certo sai das **suas** perguntas. A fusão por posição da missão anterior evita ter que escolher esse número.", "Neither 0 nor 1. The right weight comes from **your** questions. Rank fusion from the previous exercise avoids having to choose this number."),
              previsao=(("Só por sentido, com peso 1, qual destas perguntas vai falhar?", "By meaning alone, with weight 1, which of these questions will fail?"),
                        [("“lugar para dormir no mato”", "“somewhere to sleep in the bush”"), ("“erro E-4471 no leitor”", "“error E-4471 on the reader”"), ("“posso devolver o que não serviu?”", "“can I return what did not fit?”")], 1,
                        ("Para o sentido, E-4471 e E-4417 são quase a mesma coisa. Código pede palavra exata.", "To meaning, E-4471 and E-4417 are nearly the same thing. Codes need exact words."))),
        escolha(("“Quais áreas **não** permitem animais?” trouxe em primeiro lugar “áreas que permitem animais”. Por quê, e o que ajuda?", "“Which areas do **not** allow pets?” returned “areas that allow pets” first. Why, and what helps?"),
                ops(("O assunto é o mesmo; traga os dois trechos e deixe o modelo ler", "The topic is the same; fetch both passages and let the model read", "Isso. A busca acha o assunto; quem lê o “não” é a etapa seguinte.", "Yes. Search finds the topic; the next step is what reads the “not”."),
                    ("O vetor está errado; repita a palavra “não” três vezes na busca", "The vector is wrong; repeat the word “not” three times in the search", "O assunto continua dominando o vetor. Repetir quase não o move.", "The topic still dominates the vector. Repeating barely moves it."),
                    ("O limite está baixo; suba até sobrar somente o trecho certo", "The threshold is low; raise it until only the right one is left", "Os dois têm nota quase igual: subir derruba o certo junto.", "Both have almost the same score: raising it drops the right one too."),
                    ("O índice está velho; refaça os vetores de todos os documentos", "The index is stale; rebuild the vectors of all the documents", "Vetor novo do mesmo texto é o mesmo vetor.", "A new vector of the same text is the same vector.")),
                [("As duas frases falam de coisas diferentes ou da mesma coisa?", "Do the two sentences talk about different things or the same thing?"), ("Embedding capta bem o assunto e mal a negação. Traga mais de um trecho e use uma etapa que leia de verdade.", "Embeddings capture topic well and negation badly. Fetch more than one passage and use a step that really reads."), ("“Com glúten” e “sem glúten” ficam na mesma prateleira. Quem lê o rótulo é você.", "“With gluten” and “gluten free” sit on the same shelf. You are the one who reads the label.")],
                ("Busca é peneira grossa. O modelo, ou um reordenador (mundo 06), é a fina.", "Search is the coarse sieve. The model, or a reranker (world 06), is the fine one.")),
    ], ("Sentido acha sinônimo, palavra acha código. **Junte as duas** por posição (RRF) ou por peso medido nos seus exemplos.", "Meaning finds synonyms, words find codes. **Combine them** by position (RRF) or by a weight measured on your examples."),
        seo=("busca-hibrida-bm25-embeddings-rrf", "Busca híbrida: BM25, embeddings e fusão RRF em Python", "Por que a busca semântica erra códigos e negação e como juntar com a busca por palavras usando reciprocal rank fusion.")),

    licao(("Prove que a busca acha", "Prove the search finds it"), 6, [
        ideia(("Um gabarito de perguntas", "An answer key of questions"), [
            ("“Testei umas perguntas e ficou bom” não é medida. Monte um **conjunto de ouro**: perguntas reais e, para cada uma, quais trechos respondem.",
             "“I tried a few questions and it looked good” is not a measurement. Build a **golden set**: real questions and, for each, which passages answer it."),
            ("**Recall@k**: dos trechos que respondem, quantos apareceram entre os k primeiros. **MRR**: a média de 1 ÷ posição do primeiro acerto. O primeiro diz se achou; o segundo, se achou cedo. Existe também a **precisão@k**, que parte dos k serve: importa quando cada trecho a mais custa e distrai.",
             "**Recall@k**: of the passages that answer, how many showed up in the top k. **MRR**: the average of 1 ÷ position of the first hit. The first says whether it was found; the second, whether it was found early. There is also **precision@k**, the share of the k that is useful: it matters when each extra passage costs money and distracts.")]),
        ideia(("Quem escreve as perguntas importa", "Who writes the questions matters"), [
            ("Pedi para o modelo criar perguntas a partir dos documentos. Deu 98%! Aí as pessoas chegaram escrevendo “kd o horario da psicina”.", "I asked the model to write questions from the documents. It scored 98%! Then people arrived typing “wat time pool opn”."),
            ("Pergunta feita olhando o documento usa as palavras do documento. Misture com perguntas reais, com erro de digitação, vagas e **sem resposta** no acervo.", "A question written while looking at the document uses the document's words. Mix in real questions, with typos, vague ones, and some with **no answer** in the library.")], quem="tico"),
    ], [
        codigo(("Complete as duas medidas. Se nenhum trecho certo aparece, a pergunta vale 0 no MRR.",
                "Complete the two measures. If no right passage appears, the question scores 0 in MRR."),
               '''
def recall(achados, relevantes, k):
    return len(set(achados[:k]) & set(relevantes)) / ___

def rr(achados, relevantes):
    for posicao, id in enumerate(achados, start=1):
        if id in relevantes:
            return ___
    return 0

# «(o que a busca devolveu, o que respondia)|(what the search returned, what answered it)»
casos = [(["a", "b", "c"], ["a"]), (["x", "d", "e"], ["d", "z"]), (["p", "q", "r"], ["m"]), (["s", "t", "f"], ["f"])]

for k in (1, 3):
    print(f"recall@{k}:", sum(recall(a, r, k) for a, r in casos) / len(casos))
print("MRR:", round(sum(rr(a, r) for a, r in casos) / len(casos), 3))
''', '''
def recall(achados, relevantes, k):
    return len(set(achados[:k]) & set(relevantes)) / len(relevantes)

def rr(achados, relevantes):
    for posicao, id in enumerate(achados, start=1):
        if id in relevantes:
            return 1 / posicao
    return 0

# «(o que a busca devolveu, o que respondia)|(what the search returned, what answered it)»
casos = [(["a", "b", "c"], ["a"]), (["x", "d", "e"], ["d", "z"]), (["p", "q", "r"], ["m"]), (["s", "t", "f"], ["f"])]

for k in (1, 3):
    print(f"recall@{k}:", sum(recall(a, r, k) for a, r in casos) / len(casos))
print("MRR:", round(sum(rr(a, r) for a, r in casos) / len(casos), 3))
''', [('recall(["x", "d", "e"], ["d", "z"], 3) == 0.5', "No segundo caso há 2 trechos certos e um foi achado: 0,5. Divida pelo total de **relevantes**, não por k.", "In the second case there are 2 right passages and one was found: 0.5. Divide by the number of **relevant** ones, not by k."),
      ('_perto(rr(["s", "t", "f"], ["f"]), 1 / 3) and rr(["p"], ["m"]) == 0', "Primeiro acerto na posição 3 vale 1/3.", "A first hit at position 3 is worth 1/3.")],
               [("Achou 1 de 2. Quanto é?", "Found 1 of 2. How much is that?"), ("Recall divide pelo que **existia** para achar. RR é 1 ÷ posição.", "Recall divides by what there **was** to find. RR is 1 ÷ position."), ("Achar 3 dos 4 filhos escondidos: 0,75, não importa em quantos cômodos olhou.", "Finding 3 of 4 hidden children: 0.75, however many rooms you searched.")],
               ("Recall@3 de 0,625: em 1 das 4 perguntas nenhum trecho certo **chega** ao modelo, e em outra chega só metade. Não há instrução que conserte isso depois.", "Recall@3 of 0.625: in 1 of the 4 questions no right passage **reaches** the model, and in another only half does. No instruction can fix that afterwards."),
               pecas=["len(relevantes)", "k", "1 / posicao", "posicao"]),
        numero(("Em 5 perguntas, o primeiro trecho certo apareceu nas posições 1, 2, 1, 4 e **nunca**. Qual é o MRR?", "In 5 questions, the first right passage appeared at positions 1, 2, 1, 4 and **never**. What is the MRR?"), 0.55,
               [("Quanto vale cada pergunta?", "How much is each question worth?"), ("1, ½, 1, ¼ e 0. Tire a média das cinco.", "1, ½, 1, ¼ and 0. Average the five."), ("Posições 1 e 3: (1 + 0,333) ÷ 2 = 0,667.", "Positions 1 and 3: (1 + 0.333) ÷ 2 = 0.667.")],
               ("(1 + 0,5 + 1 + 0,25 + 0) ÷ 5 = 0,55.", "(1 + 0.5 + 1 + 0.25 + 0) ÷ 5 = 0.55."), tol=0.005,
               erros=[(0.6875, "Você deixou de fora a pergunta sem acerto. Ela conta como zero, e é a mais importante.", "You left out the question with no hit. It counts as zero, and it is the most important one.", 0.005)]),
        escolha(("Recall@5 é 0,95 e recall@20 é 0,97, mas as respostas finais estão certas em só 70% das vezes. Onde mexer primeiro?", "Recall@5 is 0.95 and recall@20 is 0.97, but final answers are right only 70% of the time. Where do you work first?"),
                ops(("No que acontece depois da busca: contexto, instrução, modelo", "On what happens after the search: context, instruction, model", "Isso. O trecho chega em 95% das vezes. O erro está em como é usado.", "Yes. The passage arrives 95% of the time. The error is in how it is used."),
                    ("No modelo de embedding, que deveria chegar a 0,99 de recall", "On the embedding model, which ought to reach 0.99 recall", "Você ganharia no máximo 4 pontos onde faltam 25.", "You would gain at most 4 points where 25 are missing."),
                    ("No valor de k, subindo de 5 para 20 trechos por pergunta", "On the value of k, going from 5 up to 20 passages per question", "Ganha 2 pontos de recall e enche o contexto de ruído.", "It gains 2 points of recall and fills the context with noise."),
                    ("No conjunto de ouro, que deve ter perguntas fáceis demais", "On the golden set, which must have questions that are too easy", "Vale conferir, mas os 70% saíram das mesmas perguntas.", "Worth checking, but the 70% came from the same questions.")),
                [("Em quantos casos o modelo tinha a resposta na mão e errou?", "In how many cases did the model have the answer in hand and get it wrong?"), ("Meça cada etapa em separado e mexa na que perde mais.", "Measure each stage separately and work on the one that loses most."), ("O ingrediente chegou à cozinha em 95% das vezes, e o prato saiu bom em 70%.", "The ingredient reached the kitchen 95% of the time, and the dish came out good 70%.")],
                ("Medir por etapa é o que separa ajuste de palpite. E é a porta de entrada do próximo mundo.", "Measuring by stage is what separates tuning from guessing. And it is the doorway to the next world.")),
    ], ("Conjunto de ouro com perguntas **reais**. Recall@k diz se achou, MRR diz se foi cedo, e medir por etapa mostra onde mexer.", "A golden set with **real** questions. Recall@k says whether it was found, MRR whether it was early, and measuring by stage shows where to work."),
        seo=("recall-at-k-mrr-avaliar-busca", "Recall@k e MRR: como avaliar uma busca semântica", "Monte um conjunto de ouro e calcule recall@k e MRR em Python para saber se o problema é a busca ou o modelo.")),
]

DESAFIO = licao(("Qual busca vai para a loja?", "Which search goes to the shop?"), 13, [
    ideia(("Três candidatas, uma vaga", "Three candidates, one job"), [
        ("A Loja Duna quer trocar a busca do site. Há três candidatas: por palavras, por sentido e híbrida. Cada vendedor tem uma opinião, e todas parecem ótimas na demonstração.",
         "Duna Shop wants to replace the site's search. There are three candidates: by words, by meaning and hybrid. Every salesperson has an opinion, and all look great in the demo."),
        ("Você tem 8 perguntas de clientes com o produto certo anotado. Meça as três do mesmo jeito e deixe o número falar.", "You have 8 customer questions with the right product noted. Measure all three the same way and let the number speak.")], quem="ocre"),
], [
    codigo(("Complete a híbrida (fusão por posição das duas listas) e a avaliação: recall@2 médio de cada busca.",
            "Complete the hybrid (rank fusion of the two lists) and the evaluation: mean recall@2 for each search."),
           '''
from meerkat import embed, cosine, bm25, log

ids = list(produtos)
vetores = {id: embed(t) for id, t in produtos.items()}

def por_sentido(q):
    v = embed(q)
    notas = {id: cosine(v, vetores[id]) for id in ids}
    return sorted((id for id in ids if notas[id] > 0), key=notas.get, reverse=True)

def por_palavras(q):
    notas = dict(zip(ids, bm25(q, list(produtos.values()))))
    return sorted((id for id in ids if notas[id] > 0), key=notas.get, reverse=True)

def hibrida(q):
    pontos = {}
    for lista in (___):
        for posto, id in enumerate(lista[:5], start=1):
            pontos[id] = ___
    return sorted(pontos, key=pontos.get, reverse=True)

def avaliar(busca, k=2):
    return sum(certo in ___ for q, certo in gabarito) / len(gabarito)

r = {nome: avaliar(f) for nome, f in {"«palavras|words»": por_palavras, "«sentido|meaning»": por_sentido, "«híbrida|hybrid»": hibrida}.items()}
for nome, v in r.items():
    log(f"{nome}: recall@2 = {v:.3f}")
print(r)
'''.replace("busca, k=2", "f, k=2"), '''
from meerkat import embed, cosine, bm25, log

ids = list(produtos)
vetores = {id: embed(t) for id, t in produtos.items()}

def por_sentido(q):
    v = embed(q)
    notas = {id: cosine(v, vetores[id]) for id in ids}
    return sorted((id for id in ids if notas[id] > 0), key=notas.get, reverse=True)

def por_palavras(q):
    notas = dict(zip(ids, bm25(q, list(produtos.values()))))
    return sorted((id for id in ids if notas[id] > 0), key=notas.get, reverse=True)

def hibrida(q):
    pontos = {}
    for lista in (por_sentido(q), por_palavras(q)):
        for posto, id in enumerate(lista[:5], start=1):
            pontos[id] = pontos.get(id, 0) + 1 / (60 + posto)
    return sorted(pontos, key=pontos.get, reverse=True)

def avaliar(f, k=2):
    return sum(certo in f(q)[:k] for q, certo in gabarito) / len(gabarito)

r = {nome: avaliar(f) for nome, f in {"«palavras|words»": por_palavras, "«sentido|meaning»": por_sentido, "«híbrida|hybrid»": hibrida}.items()}
for nome, v in r.items():
    log(f"{nome}: recall@2 = {v:.3f}")
print(r)
''', [('hibrida("L-70")[0] == "L-70"', "A busca pelo código L-70 deveria trazer L-70 em primeiro. Some os pontos das **duas** listas.", "Searching for code L-70 should bring L-70 first. Add the points from **both** lists."),
      ('avaliar(hibrida) == 1.0', "A híbrida deveria achar os 8 produtos entre os 2 primeiros. Confira se os pontos **acumulam** entre as listas.", "The hybrid should find all 8 products in the top 2. Check that points **accumulate** across the lists."),
      ('avaliar(por_palavras) < 1 and avaliar(por_sentido) < 1', "Use só os `k` primeiros de cada busca.", "Use only the first `k` from each search.")],
           [("De quem a híbrida depende?", "What does the hybrid depend on?"), ("As duas listas, pontos somados com `.get(id, 0) +`, e `f(q)[:k]` na avaliação.", "Both lists, points added with `.get(id, 0) +`, and `f(q)[:k]` in the evaluation."), ("`votos[n] = votos.get(n, 0) + 1`", "`votes[n] = votes.get(n, 0) + 1`")],
           ("Sozinhas, cada uma perde clientes diferentes. Juntas, acham todos. São só 8 perguntas, então desconfie do 100%: antes de publicar, junte umas 100 dos registros da loja.", "Alone, each loses different customers. Together they find everyone. It is only 8 questions, so be wary of the 100%: before release, gather about 100 from the shop's logs."),
           antes='''
produtos = {
    "T-40": "«T-40 barraca para três pessoas|T-40 tent for three people»",
    "L-70": "«L-70 lanterna de cabeça com pilha|L-70 head torch with battery»",
    "L-90": "«L-90 lanterna de mão|L-90 hand torch»",
    "L-80": "«L-80 farol para bicicleta|L-80 bike light»",
    "M-60": "«M-60 mochila de trilha|M-60 trail backpack»",
    "C-10": "«C-10 cantil de aço|C-10 steel canteen»",
    "B-22": "«B-22 bota de couro|B-22 leather boot»",
    "K-05": "«K-05 capa leve|K-05 light raincoat»",
}
gabarito = [
    ("L-70", "L-70"), ("L-80", "L-80"), ("«algo para dormir no acampamento|something to sleep in while camping»", "T-40"), ("«garrafa para levar água|bottle to carry water»", "C-10"),
    ("«preciso de um calçado|I need some shoes»", "B-22"), ("«proteção para chuva|something for the rain»", "K-05"), ("«bolsa grande para as costas|big bag for my back»", "M-60"), ("«farol para bicicleta|bike light»", "L-80"),
]
''', pecas=["por_sentido(q), por_palavras(q)", "pontos.get(id, 0) + 1 / (60 + posto)", "1 / (60 + posto)", "f(q)[:k]", "f(q)"]),
    escolha(("A híbrida ganhou. O time quer uma prova mais forte antes de trocar a busca do site. Qual conjunto de perguntas convence mais?", "The hybrid won. The team wants stronger proof before replacing the site's search. Which set of questions is most convincing?"),
            ops(("Cem buscas reais do site, inclusive as que não acharam nada", "A hundred real site searches, including ones that found nothing", "Isso. As que falharam hoje são justamente as que a nova busca promete resolver.", "Yes. Those that fail today are exactly the ones the new search promises to solve."),
                ("Mil perguntas escritas por um modelo que leu o catálogo todo", "A thousand questions written by a model that read the catalogue", "Muitas, e todas com as palavras do catálogo. Ninguém escreve assim no site.", "Plenty of them, all using the catalogue's words. Nobody types like that on the site."),
                ("As dez buscas mais feitas no mês, por serem as que mais pesam", "The ten most frequent searches of the month, as they weigh most", "Pesam mesmo, mas são as fáceis: a busca atual já acerta.", "They do weigh, but they are the easy ones: the current search gets them right."),
                ("As oito de hoje, repetidas até o número ficar estatístico", "Today's eight, repeated until the number becomes statistical", "Repetir a mesma pergunta não traz informação nova.", "Repeating the same question brings no new information.")),
            [("Quem vai usar a busca, e o que essa pessoa digita?", "Who will use the search, and what do they type?"), ("Reais, variadas e com as que hoje falham.", "Real, varied and including those that fail today."), ("Para testar um guarda-chuva, espere a chuva, não o sol.", "To test an umbrella, wait for rain, not sunshine.")],
            ("E anonimize antes: busca de cliente às vezes traz nome e telefone.", "And anonymise first: customer searches sometimes contain names and phone numbers.")),
    banca(("Monte o plano de troca da busca da loja, do primeiro ao último passo.", "Put together the plan to replace the shop's search, first step to last."),
          b_ordenar([
              (("Juntar buscas reais e anotar o produto certo de cada uma", "Collect real searches and note the right product for each"), ("O gabarito vem antes de qualquer código.", "The answer key comes before any code.")),
              (("Medir a busca atual com esse gabarito", "Measure the current search with that key"), ("É o número a bater.", "It is the number to beat.")),
              (("Montar a híbrida e medir com o mesmo gabarito", "Build the hybrid and measure with the same key"), ("Mesma prova para as duas.", "The same test for both.")),
              (("Ler uma a uma as buscas em que a nova piorou", "Read, one by one, the searches where the new one got worse"), ("A média pode subir e um cliente importante sumir.", "The average can rise while an important customer vanishes.")),
              (("Ligar para uma parte dos visitantes e comparar", "Turn it on for part of the visitors and compare"), ("O teste de laboratório termina; começa o da vida real.", "The lab test ends; the real-life one begins."))]),
          [("O que precisa existir antes de comparar?", "What must exist before comparing?"), ("Gabarito, linha de base, candidata, pioras, rua.", "Answer key, baseline, candidate, regressions, street."), ("Dieta nova: pese-se antes.", "New diet: weigh yourself first.")],
          ("Repare que “escolher o banco vetorial da moda” não está na lista. Isso vem depois, se o tamanho pedir.", "Notice that “choose the trendy vector database” is not on the list. That comes later, if the size calls for it.")),
], ("Compare buscas no **mesmo gabarito**, com perguntas reais. Palavras e sentido erram em lugares diferentes, e por isso juntas ganham.", "Compare searches on the **same answer key**, with real questions. Words and meaning fail in different places, which is why together they win."))
DESAFIO["entrega"] = P("Entregue: três buscas medidas do mesmo jeito e uma escolha que dá para defender com números.", "Delivered: three searches measured the same way and a choice you can defend with numbers.")
