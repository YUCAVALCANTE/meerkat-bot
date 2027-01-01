"""Mundo 06 · Sources: RAG ponta a ponta, recorte, citação conferida, abstenção, reordenação e permissões."""
from base import P, b_andar, b_classificar, b_contexto, b_ligar, b_limiar, b_rastro, b_recorte, banca, codigo, escolha, glossario, ideia, licao, nos_, numero, ops, seta

glossario({"reescrever": "rewrite", "REESCRITA": "REWRITE", "solta": "standalone", "achar": "find_doc", "tabela": "table", "cabecalho": "header", "linhas_em_frases": "rows_to_text", "SAIDA": "EXIT", "enviados": "sent", "secoes": "sections", "max_palavras": "max_words", "muitos": "many", "poucos": "few", "funil": "funnel", "vigente": "current", "publico": "audience", "pode": "allowed", "contexto": "context", "acervo": "library", "montar": "build", "citadas": "cited", "citacoes": "citations", "permitidas": "allowed_ids", "sem_fonte": "unsourced", "frase": "sentence", "frases": "sentences", "pedaco": "chunk", "pedacos": "chunks",
           "recortar": "split", "tamanho": "size", "sobra": "overlap", "passo": "step", "melhores": "top", "corte": "cutoff", "seguro": "safe_text", "reordenar": "rerank", "candidatos": "candidates", "vigentes": "current_docs",
           "secao": "section", "titulo": "title", "avaliar": "evaluate", "fundamentada": "grounded", "recusou": "refused", "gabarito": "answer_key", "consulta": "query", "completa": "standalone", "conferida": "verified", "tem": "has",
           "relacoes": "relations", "aceitas": "accepted", "revisar": "to_review", "origem": "origin", "liga": "link", "destino": "target", "fichas": "cards", "separar": "sort_out", "extrair": "extract", "andar": "walk", "inicio": "start", "procura": "goal", "saltos": "hops", "fila": "queue",
           "trilha": "trail", "lugar": "place", "longe": "farthest", "nova": "longer", "vistos": "seen", "mapa": "graph", "achou": "found", "provas": "proof", "fim": "end", "ADM": "MANAGED"})

MUNDO = {"numero": "06", "nome": "Sources", "lugar": "m06", "ato": 2,
         "titulo": P("Nenhuma resposta sem fonte", "No answer without a source"),
         "abertura": P("A busca achou. Agora o assistente precisa responder só com o que achou, mostrar de onde tirou e ter coragem de dizer “não sei”. É aqui que a maioria dos projetos escorrega.",
                       "The search found it. Now the assistant must answer only from what was found, show where it came from and have the courage to say “I don't know”. This is where most projects slip."),
         "competencia": P("Construir um RAG que recorta bem, cita fontes conferidas por código, sabe se abster e respeita versão e permissão",
                          "Build a RAG system that chunks well, cites sources verified by code, knows when to abstain and respects version and permission")}

REGRAS6 = '''
docs = {
    "R-12": "«Obras são permitidas de segunda a sexta, das 8h às 17h. No sábado, das 9h às 13h. Domingo e feriado, proibidas.|Works are allowed Monday to Friday, 8am to 5pm. On Saturday, 9am to 1pm. Sundays and holidays, forbidden.»",
    "R-20": "«A piscina funciona das 7h às 22h. Convidados só com o morador presente.|The pool opens from 7am to 10pm. Guests only with the resident present.»",
    "R-31": "«Animais de estimação circulam no colo ou na coleira, pelo elevador de serviço.|Pets travel on a leash or carried, in the service elevator.»",
}
'''

REG_PT = """Artigo 12. Obras e reformas são permitidas de segunda a sexta, das 8h às 17h. No sábado, somente serviços sem ruído, das 9h às 13h.

Artigo 13. O morador deve avisar a portaria com 2 dias de antecedência e informar nome e documento de cada prestador de serviço.

Artigo 14. O entulho deve ser retirado pelo próprio morador, em sacos fechados, pelo elevador de serviço. A multa por entulho nas áreas comuns é de 200 reais por dia."""
REG_EN = """Article 12. Works and renovations are allowed Monday to Friday, 8am to 5pm. On Saturday, only quiet work, from 9am to 1pm.

Article 13. The resident must tell the front desk 2 days in advance and give the name and document of every worker who will be coming.

Article 14. Rubble must be removed by the resident, in closed bags, using the service elevator. The fine for rubble left in shared areas is 200 per day."""

# ---------- o mapa de quem liga com quem (GraphRAG) ----------
NOS6 = nos_([
    ("duna", ("Empresa Duna", "Duna company"), "empresa", 95, 38), ("serra", ("Empresa Serra", "Serra company"), "empresa", 305, 38),
    ("piscina", ("Obra da piscina", "Pool works"), "obra", 95, 136), ("telhado", ("Obra do telhado", "Roof works"), "obra", 305, 136),
    ("blocob", ("Bloco B", "Block B"), "lugar", 95, 234), ("blocoa", ("Bloco A", "Block A"), "lugar", 305, 318),
    ("ana", ("Ana", "Ana"), "gente", 95, 344), ("beto", ("Beto", "Beto"), "gente", 305, 416)])
SETAS6 = [seta("duna", "piscina", ("faz", "is doing"), "F1"), seta("piscina", "blocob", ("fica a cargo de", "belongs to"), "F2"), seta("blocob", "ana", ("gerido por", "managed by"), "F3"),
          seta("blocob", "blocoa", ("vizinho de", "next to"), "F4"), seta("blocoa", "beto", ("gerido por", "managed by"), "F5"), seta("serra", "telhado", ("faz", "is doing"), "F6")]

FICHAS6 = '''
fichas = {
    "F1": "«A empresa Duna faz a obra da piscina.|The Duna company is doing the pool works.»",
    "F2": "«A obra da piscina é responsabilidade do Bloco B.|The pool works are the responsibility of Block B.»",
    "F5": "«O síndico do Bloco A é Beto.|The manager of Block A is Beto.»",
}
'''
CODIGO6A = '''
import json
from meerkat import Client

cliente = Client(script=[json.dumps([
    {"origem": "Duna", "liga": "«faz|is doing»", "destino": "«obra da piscina|pool works»", "fonte": "F1"},
    {"origem": "«obra da piscina|pool works»", "liga": "«fica a cargo de|belongs to»", "destino": "«Bloco B|Block B»", "fonte": "F2"},
    {"origem": "«obra do telhado|roof works»", "liga": "«fica a cargo de|belongs to»", "destino": "«Bloco A|Block A»", "fonte": "F5"},
    {"origem": "Serra", "liga": "«faz|is doing»", "destino": "«obra da piscina|pool works»", "fonte": "F9"},
])])

def extrair(fichas):
    acervo = "\\n".join(f"[{id}] {texto}" for id, texto in fichas.items())
    r = cliente.create(model="mini", max_tokens=400, system="«Liste as ligações em JSON: origem, liga, destino e a fonte de cada uma.|List the links as JSON: origin, link, target and the source of each one.»",
                       messages=[{"role": "user", "content": acervo}])
    return json.loads(r.text)

def separar(relacoes, fichas):
    aceitas, revisar = [], []
    for r in relacoes:
        texto = fichas.get(r["fonte"], "")  # «ficha que não existe vira texto vazio|a card that does not exist becomes empty text»
        if @@:
            aceitas.append(r)
        else:
            revisar.append(r)
    return aceitas, revisar

aceitas, revisar = separar(extrair(fichas), fichas)
for r in aceitas:
    print("«aceita |accepted»", r["fonte"], r["origem"], "->", r["destino"])
for r in revisar:
    print("«revisar|review  »", r["fonte"], r["origem"], "->", r["destino"])
'''
MAPA6 = '''
ADM = "«gerido por|managed by»"
mapa = [
    {"origem": "Duna", "liga": "«faz|is doing»", "destino": "«obra da piscina|pool works»", "fonte": "F1"},
    {"origem": "«obra da piscina|pool works»", "liga": "«fica a cargo de|belongs to»", "destino": "«Bloco B|Block B»", "fonte": "F2"},
    {"origem": "«Bloco B|Block B»", "liga": ADM, "destino": "Ana", "fonte": "F3"},
    {"origem": "«Bloco B|Block B»", "liga": "«vizinho de|next to»", "destino": "«Bloco A|Block A»", "fonte": "F4"},
    {"origem": "«Bloco A|Block A»", "liga": ADM, "destino": "Beto", "fonte": "F5"},
    {"origem": "Serra", "liga": "«faz|is doing»", "destino": "«obra do telhado|roof works»", "fonte": "F6"},
]
def _sem(f):
    return [r for r in mapa if r["fonte"] != f]
def _troca(f, quem):
    return [{**r, "destino": quem} if r["fonte"] == f else r for r in mapa]
'''
CODIGO6B = '''
from collections import deque

def andar(relacoes, inicio, procura, saltos=3):
    # «fila: cada lugar a visitar, com a trilha de setas até ele|queue: each place to visit, with the trail of arrows up to it»
    # «longe: a trilha mais comprida, para contar até onde deu|farthest: the longest trail, to say how far we got»
    fila, vistos, longe = deque([(inicio, [])]), {inicio}, []
    while fila:
        lugar, trilha = fila.popleft()
        if len(trilha) > len(longe):
            longe = trilha
        if len(trilha) == @1:
            continue  # «daqui não se anda mais|no walking further from here»
        for r in relacoes:
            if r["origem"] == lugar and r["destino"] not in vistos:
                vistos.add(r["destino"])
                nova = trilha + [r]
                if r["liga"] == procura:
                    return nova, True
                fila.append((r["destino"], @2))
    return longe, False

def responder(relacoes, inicio):
    trilha, achou = andar(relacoes, inicio, ADM)
    fim = trilha[-1]["destino"] if trilha else inicio
    provas = " ".join(f"[{r['fonte']}]" for r in trilha)
    if @3:
        return f"«Não sei: nenhuma seta “{ADM}” no caminho. Cheguei até {fim}|I don't know: no “{MANAGED}” arrow on the way. I got as far as {end}» {provas}"
    return f"«Fale com|Talk to» {fim} {provas}"

print(responder(mapa, "Duna"))
print(responder(_troca("F3", "Célia"), "Duna"))  # «trocou a síndica|new manager»
print(responder(_sem("F3"), "Duna"))  # «rasgou a ficha dela|tore up the manager's card»
print(responder(mapa, "Serra"))
'''

LICOES = [
    licao(("Da pergunta à resposta com fonte", "From question to sourced answer"), 6, [
        ideia(("Prova com consulta", "Open-book exam"), [
            ("**RAG** é a prova com consulta: o código busca trechos, põe no contexto e pede que o modelo responda **a partir deles**. O modelo entra com a leitura e a escrita; os fatos vêm do acervo.",
             "**RAG** is an open-book exam: code finds passages, puts them in the context and asks the model to answer **from them**. The model brings reading and writing; the facts come from the library."),
            ("São duas linhas de montagem. **Antes**: limpar, recortar, indexar. **Na pergunta**: buscar, filtrar, montar, gerar, conferir. Cada etapa pode falhar de um jeito próprio.",
             "There are two assembly lines. **Beforehand**: clean, chunk, index. **At question time**: search, filter, assemble, generate, verify. Each stage can fail in its own way.")],
            termo=(("RAG", "RAG"), ("Geração aumentada por busca: responder com base em trechos recuperados na hora, em vez de confiar na memória do modelo.", "Retrieval-augmented generation: answering from passages retrieved at that moment rather than from the model's memory."))),
        ideia(("Precisa mesmo de busca?", "Do you really need search?"), [
            ("Se o acervo inteiro tem 10 páginas, ponha tudo no contexto, com cache. Mais simples e sem erro de busca. RAG compensa quando o acervo é grande, muda muito, ou cada pessoa pode ver uma parte.",
             "If the whole library is 10 pages, put it all in the context, with cache. Simpler and with no search errors. RAG pays off when the library is large, changes often, or each person may see only part of it."),
            ("E não use RAG para mudar o **jeito** de falar do modelo, nem para somar vendas do mês. Jeito é instrução e exemplo; soma é consulta ao banco.", "And do not use RAG to change the model's **way** of speaking, or to add up monthly sales. Style is instruction and examples; sums are a database query.")], quem="ocre"),
    ], [
        codigo(("Monte o pedido de um RAG: cada trecho entre marcas `<doc id=\"...\">`, a instrução de responder só pelos trechos, citar o id e dizer “Não sei” quando não estiver lá.",
                "Assemble a RAG request: each passage inside `<doc id=\"...\">` tags, with the instruction to answer only from the passages, cite the id and say “I don't know” when it is not there."),
               '''
from meerkat import Client, embed, cosine, log_search

SISTEMA = "___"
indice = {id: embed(t) for id, t in docs.items()}
cliente = Client()  # «sem roteiro: o modelo simulado lê o que você mandar|no script: the simulated model reads whatever you send»

def responder(pergunta, k=2):
    q = embed(pergunta)
    melhores = sorted(docs, key=lambda id: cosine(q, indice[id]), reverse=True)[:k]
    log_search(pergunta, [(id, cosine(q, indice[id])) for id in melhores])
    contexto = "\\n".join(f'<doc id="{id}">{___}</doc>' for id in melhores)
    r = cliente.create(model="mini", max_tokens=100, system=SISTEMA,
                       messages=[{"role": "user", "content": contexto + "\\n<pergunta>" + pergunta + "</pergunta>"}])
    return r.text

print(responder("«posso usar a furadeira no sábado?|can I use a drill on Saturday?»"))
print(responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»"))
'''.replace("<pergunta>", "<«pergunta|question»>").replace("</pergunta>", "</«pergunta|question»>"), '''
from meerkat import Client, embed, cosine, log_search

SISTEMA = "«Responda só com o que está nos trechos. Cite a fonte pelo id. Se a resposta não estiver neles, diga: Não sei.|Answer only from the passages. Cite the source by id. If the answer is not in them, say: I don't know.»"
indice = {id: embed(t) for id, t in docs.items()}
cliente = Client()  # «sem roteiro: o modelo simulado lê o que você mandar|no script: the simulated model reads whatever you send»

def responder(pergunta, k=2):
    q = embed(pergunta)
    melhores = sorted(docs, key=lambda id: cosine(q, indice[id]), reverse=True)[:k]
    log_search(pergunta, [(id, cosine(q, indice[id])) for id in melhores])
    contexto = "\\n".join(f'<doc id="{id}">{docs[id]}</doc>' for id in melhores)
    r = cliente.create(model="mini", max_tokens=100, system=SISTEMA,
                       messages=[{"role": "user", "content": contexto + "\\n<«pergunta|question»>" + pergunta + "</«pergunta|question»>"}])
    return r.text

print(responder("«posso usar a furadeira no sábado?|can I use a drill on Saturday?»"))
print(responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»"))
''', [('"R-12" in cliente.calls[0]["messages"][0]["content"] and docs["R-12"] in cliente.calls[0]["messages"][0]["content"]', "O texto do trecho não chegou ao modelo. Dentro da marca vai `docs[id]`.", "The passage's text did not reach the model. Inside the tag goes `docs[id]`."),
      ('"[R-12]" in responder("«posso usar a furadeira no sábado?|can I use a drill on Saturday?»")', "A resposta veio sem fonte. Peça na instrução para **citar a fonte** pelo id.", "The answer came without a source. In the instruction, ask it to **cite the source** by id."),
      ('responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»") in ("Não sei.", "I don\'t know.")', "Sobre o drone, o modelo inventou. Dê a saída: “se não estiver nos trechos, diga: Não sei”.", "About the drone, the model made it up. Give it a way out: “if it is not in the passages, say: I don't know”.")],
               [("O que o modelo faz quando não sabe e ninguém disse que ele pode não saber?", "What does the model do when it doesn't know and nobody said it may not know?"), ("Três ordens: só pelos trechos, citar a fonte, dizer “Não sei”.", "Three orders: only from the passages, cite the source, say “I don't know”."), ("Prova com consulta: “use só o livro, anote a página, deixe em branco se não achar”.", "Open-book exam: “use only the book, note the page, leave it blank if you can't find it”.")],
               ("Tente apagar a parte do “Não sei” e rode de novo: o drone passa a ser permitido todos os dias. No simulado, uma frase resolve. Num modelo de verdade ela **reduz** a invenção, não a elimina: por isso vêm aí o conferente e a nota mínima.", "Try deleting the “I don't know” part and run again: drones become allowed every day. In the simulator, one sentence settles it. In a real model it **reduces** invention, it does not eliminate it: that is why the checker and the minimum score come next."),
               antes=REGRAS6, pecas=["docs[id]", "id", "indice[id]"]),
        banca(("Um morador recebeu: “A piscina fecha às 20h [R-20]”. O regulamento atual diz 22h. Onde a falha **começou**?", "A resident was told: “The pool closes at 8pm [R-20]”. The current rules say 10pm. Where did the failure **begin**?"),
              b_rastro([
                  ("codigo", ("Indexação, domingo", "Indexing, Sunday"), ("R-20 versão 2024: “das 7h às 20h”", "R-20 version 2024: “from 7am to 8pm”"), ("No domingo isso estava certo. O índice só ficou errado depois.", "On Sunday that was right. The index only became wrong later.")),
                  ("pessoa", ("Administração, segunda", "Management, Monday"), ("publicou R-20 versão 2026: “das 7h às 22h”", "published R-20 version 2026: “from 7am to 10pm”"), ("Fez o trabalho dela: publicar a regra nova.", "They did their job: publish the new rule.")),
                  ("codigo", ("Atualização do índice, segunda", "Index refresh, Monday"), ("0 documentos refeitos (agendada para o fim do mês)", "0 documents redone (scheduled for month end)"), ("Aqui. A regra mudou e o índice só saberia no fim do mês.", "Here. The rule changed and the index would only find out at month end.")),
                  ("busca", ("Busca, terça", "Search, Tuesday"), ("R-20 em primeiro, nota 0,88", "R-20 first, score 0.88"), ("Achou o documento certo, na versão que tinha.", "It found the right document, in the version it had.")),
                  ("modelo", ("Resposta, terça", "Answer, Tuesday"), ("“A piscina fecha às 20h [R-20]”", "“The pool closes at 8pm [R-20]”"), ("Fiel ao trecho recebido. A resposta tem fonte, e a fonte está velha.", "Faithful to the passage received. The answer has a source, and the source is stale."))], 2),
              [("Cada passo recebeu o quê, e fez o que devia com isso?", "What did each step receive, and did it do what it should with it?"), ("Ache o primeiro passo que deixou o errado seguir.", "Find the first step that let the wrong thing through."), ("Mapa velho no carro: não é culpa do motorista nem da rua nova.", "An old map in the car: not the driver's fault, nor the new street's.")],
              ("Citar a fonte não garante que ela vale hoje. Mostre a **data** da regra junto da citação, e atualize o índice quando o documento muda, não quando o calendário manda.", "Citing a source does not guarantee it holds today. Show the rule's **date** next to the citation, and refresh the index when the document changes, not when the calendar says so.")),
        escolha(("O manual da biblioteca tem 14 páginas, muda uma vez por ano e todo mundo pode ler. O time quer banco vetorial, reordenador e agente. O que você propõe?", "The library's manual has 14 pages, changes once a year and anyone may read it. The team wants a vector database, a reranker and an agent. What do you propose?"),
                ops(("Mandar o manual inteiro no contexto, com cache, e medir", "Send the whole manual in the context, with cache, and measure", "Isso. Sem busca não há erro de busca. Se um dia crescer, você troca com o gabarito na mão.", "Yes. With no search there are no search errors. If it grows one day, you switch with the answer key in hand."),
                    ("Banco vetorial já, porque o manual pode crescer no futuro", "A vector database now, because the manual may grow in future", "Você paga hoje, em peças e em erros, por um futuro que talvez não venha.", "You pay today, in parts and errors, for a future that may never come."),
                    ("Treinar o modelo no manual, para dispensar o contexto de vez", "Train the model on the manual, to do away with the context", "Treino não garante fatos exatos, não cita fonte e exige repetir a cada mudança.", "Training does not guarantee exact facts, cites no source and must be redone at each change."),
                    ("Um agente que abre página por página até achar a resposta", "An agent that opens page after page until it finds the answer", "Várias chamadas para ler 14 páginas que caberiam em uma.", "Several calls to read 14 pages that would fit in one.")),
                [("Qual é o menor sistema que resolve?", "What is the smallest system that does the job?"), ("Pouco texto, estável e público: o contexto dá conta.", "Little text, stable and public: the context can cope."), ("Para achar uma receita em um caderno de 14 páginas, ninguém contrata bibliotecário.", "Nobody hires a librarian to find a recipe in a 14-page notebook.")],
                ("Comece pelo mais simples que passa nos testes. Cada peça a mais precisa se pagar em acerto medido.", "Start with the simplest thing that passes the tests. Every extra part must pay for itself in measured accuracy.")),
    ], ("RAG = buscar, montar, responder **só pelos trechos**, citar e poder dizer “não sei”. Acervo pequeno e estável cabe inteiro no contexto.", "RAG = search, assemble, answer **only from the passages**, cite, and be allowed to say “I don't know”. A small, stable library fits whole in the context."),
        seo=("o-que-e-rag-python", "O que é RAG: como responder com fonte, em Python", "Monte um RAG simples com busca, contexto e citação, e veja quando é melhor não usar RAG. Aula interativa grátis.")),

    licao(("Onde passar a tesoura", "Where to cut"), 6, [
        ideia(("O pedaço é a unidade de tudo", "The chunk is the unit of everything"), [
            ("Documento grande é recortado em pedaços, e é o **pedaço** que a busca acha e o modelo lê. Pequeno demais, perde o sentido: “é de 200 reais por dia” (o quê?). Grande demais, mistura assuntos e a nota fica morna.",
             "A large document is cut into chunks, and the **chunk** is what the search finds and the model reads. Too small and it loses meaning: “is 200 per day” (what is?). Too large and it mixes subjects, with lukewarm scores."),
            ("Corte onde o autor já cortou: artigo, seção, item. Só depois, dentro de uma seção comprida, corte por tamanho com uma **sobra** entre pedaços vizinhos.", "Cut where the author already cut: article, section, item. Only then, within a long section, cut by size with some **overlap** between neighbouring chunks.")],
            termo=(("Sobra (overlap)", "Overlap"), ("Trecho repetido no fim de um pedaço e no começo do próximo, para não partir uma frase importante ao meio.", "Text repeated at the end of one chunk and the start of the next, so an important sentence is not split in half."))),
        ideia(("O pedaço que sabe de onde veio", "The chunk that knows its origin"), [
            ("“Não é permitido após as 22h.” Achei! Mas... o quê não é permitido?", "“Not allowed after 10pm.” Found it! But... what is not allowed?"),
            ("Grude o contexto no pedaço **antes** de gerar o vetor: título do documento, capítulo, artigo. “Regulamento, Salão de festas, art. 8: não é permitido após as 22h.” A busca melhora e a citação sai pronta.",
             "Attach the context to the chunk **before** generating the vector: document title, chapter, article. “Rules, Party hall, art. 8: not allowed after 10pm.” Search improves and the citation comes ready-made.")], quem="tico"),
        ideia(("Antes do recorte: ler direito", "Before chunking: read it right"), [
            ("O arquivo de verdade é um PDF em duas colunas, com tabela, rodapé repetido e página escaneada. O extrator mistura as colunas e a tabela vira “180 320 45 90”. Nenhum recorte conserta isso.",
             "The real file is a two-column PDF with a table, a repeated footer and a scanned page. The extractor mixes up the columns and the table becomes “180 320 45 90”. No chunking fixes that."),
            ("Tire cabeçalho e rodapé, leve o nome da coluna para cada linha da tabela, passe **OCR** no que for imagem, ou mande a página como imagem a um modelo que enxerga. E abra 20 trechos no olho antes de indexar: é a hora mais bem gasta do projeto.",
             "Remove headers and footers, carry the column name into each table row, run **OCR** on anything that is an image, or send the page as an image to a model that can see. And read 20 chunks yourself before indexing: it is the best-spent hour of the project.")], quem="ocre"),
    ], [
        banca(("Recorte o regulamento para que as três respostas caibam **inteiras** em algum pedaço, com 2 pedaços somando até 70 palavras de contexto.", "Chunk the rules so that all three answers fit **whole** in some chunk, with 2 chunks adding up to at most 70 words of context."),
              b_recorte((REG_PT, REG_EN), [12, 24, 0, 60], [0, 6], [
                  (("Posso fazer barulho no sábado?", "Can I make noise on Saturday?"), ("No sábado, somente serviços sem ruído, das 9h às 13h.", "On Saturday, only quiet work, from 9am to 1pm.")),
                  (("Com quanto tempo aviso a portaria?", "How far ahead do I tell the front desk?"), ("avisar a portaria com 2 dias de antecedência", "tell the front desk 2 days in advance")),
                  (("Qual a multa por deixar entulho?", "What is the fine for leaving rubble?"), ("A multa por entulho nas áreas comuns é de 200 reais por dia.", "The fine for rubble left in shared areas is 200 per day."))], 2, 70),
              [("Que recorte o autor do texto já deixou pronto?", "Which cut did the author of the text already prepare?"), ("Tamanho fixo pequeno parte frases; grande estoura as 70 palavras. Experimente por artigo.", "A small fixed size splits sentences; a large one exceeds 70 words. Try by article."), ("Pão de forma já vem fatiado: não corte na diagonal.", "Sliced bread comes sliced: do not cut it on the diagonal.")],
              ("Por artigo, cada resposta fica inteira e a citação sai de graça: “Artigo 14”.", "By article, each answer stays whole and the citation comes for free: “Article 14”."),
              previsao=(("Com pedaços de **12 palavras**, sem sobra, o que acontece com as três respostas?", "With **12-word** chunks and no overlap, what happens to the three answers?"),
                        [("Alguma é cortada ao meio", "Some of them get cut in half"), ("Cabem inteiras, porque são curtas", "They all fit whole, because they are short"), ("Cabem, mas passam de 70 palavras de contexto", "They fit, but go over 70 words of context")], 0,
                        ("A tesoura conta palavras, não frases: ela passa onde a contagem manda, no meio de uma resposta ou não.", "The scissors count words, not sentences: they cut where the count says, mid-answer or not."))),
        codigo(("Escreva o recorte por seção com reserva: seção curta fica inteira; seção com mais de `max_palavras` palavras é cortada em janelas com sobra. Todo pedaço leva o título na frente.",
                "Write section-based chunking with a fallback: a short section stays whole; a section with more than `max_words` words is cut into windows with overlap. Every chunk carries the title in front."),
               '''
def recortar(secoes, maximo=20, sobra=5):
    pedacos = []
    for titulo, texto in secoes:
        palavras = texto.split()
        passo = maximo if len(palavras) <= maximo else ___
        for i in range(0, len(palavras), passo):
            trecho = palavras[i:___]
            pedacos.append(f"{titulo}: " + " ".join(trecho))
            if i + maximo >= len(palavras):
                break
    return pedacos

secoes = [("Art. 8", "«Festas no salão terminam às 22h.|Parties in the hall end at 10pm.»"), ("Art. 9", " ".join(f"p{n}" for n in range(1, 46)))]
for p in recortar(secoes):
    print(p)
'''.replace("maximo", "max_palavras"), '''
def recortar(secoes, maximo=20, sobra=5):
    pedacos = []
    for titulo, texto in secoes:
        palavras = texto.split()
        passo = maximo if len(palavras) <= maximo else maximo - sobra
        for i in range(0, len(palavras), passo):
            trecho = palavras[i:i + maximo]
            pedacos.append(f"{titulo}: " + " ".join(trecho))
            if i + maximo >= len(palavras):
                break
    return pedacos

secoes = [("Art. 8", "«Festas no salão terminam às 22h.|Parties in the hall end at 10pm.»"), ("Art. 9", " ".join(f"p{n}" for n in range(1, 46)))]
for p in recortar(secoes):
    print(p)
'''.replace("maximo", "max_palavras"), [('len(recortar([("a", "x y z")])) == 1', "Seção curta deveria virar um pedaço só.", "A short section should become a single chunk."),
      ('all(len(p.split(": ")[1].split()) <= 20 for p in recortar(secoes))', "Há pedaço maior que o máximo. A janela vai de `i` até `i + max_palavras`.", "Some chunk exceeds the maximum. The window goes from `i` to `i + max_words`."),
      ('recortar(secoes)[2].startswith("Art. 9: p16 ") and len(recortar(secoes)) == 4', "O segundo pedaço do Art. 9 deveria começar 5 palavras antes do fim do primeiro (em p16). Ande `max_palavras - sobra` por vez.", "The second chunk of Art. 9 should start 5 words before the end of the first (at p16). Move `max_words - overlap` at a time.")],
               [("Se a janela tem 20 e 5 se repetem, quanto ela anda?", "If the window has 20 and 5 repeat, how far does it move?"), ("Passo = tamanho − sobra. Fim da janela = começo + tamanho.", "Step = size − overlap. End of window = start + size."), ("Telhas: cada uma cobre um pouco da anterior.", "Roof tiles: each covers a little of the previous one.")],
               ("Título em todos os pedaços, seção curta inteira, comprida com sobra. Sobra demais tem preço: o mesmo texto ocupa duas vagas entre os resultados.", "Title on every chunk, short sections whole, long ones with overlap. Too much overlap has a price: the same text takes two places in the results."),
               pecas=["max_palavras - sobra", "max_palavras + sobra", "i + max_palavras", "i + passo"]),
        numero(("Um manual de 12.000 palavras será cortado em janelas de 300 com sobra de 60. Quantos pedaços, aproximadamente?", "A 12,000-word manual will be cut into windows of 300 with an overlap of 60. About how many chunks?"), 50,
               [("Quantas palavras **novas** cada pedaço traz?", "How many **new** words does each chunk bring?"), ("12.000 ÷ (300 − 60).", "12,000 ÷ (300 − 60)."), ("1.000 palavras, janela 120, sobra 20: 10 pedaços.", "1,000 words, window 120, overlap 20: 10 chunks.")],
               ("12.000 ÷ 240 = 50. Sem sobra seriam 40: a sobra custa 25% a mais de índice.", "12,000 ÷ 240 = 50. Without overlap it would be 40: overlap costs 25% more index."), tol=1, unidade=("pedaços", "chunks"),
               erros=[(40, "Esse é o número sem sobra. Com sobra, a janela anda menos.", "That is the number without overlap. With overlap the window moves less.")]),
        codigo(("A tabela de taxas foi cortada em linhas soltas, e “90 | 45” não diz nada. Transforme cada linha em uma frase que carrega o **título** e o nome de cada **coluna**.",
                "The fee table was cut into loose rows, and “90 | 45” says nothing. Turn each row into a sentence that carries the **title** and the name of each **column**."),
               '''
tabela = """«Espaço|Space» | «Dia útil|Weekday» | «Fim de semana|Weekend»
«Salão|Hall» | 180 | 320
«Churrasqueira|Barbecue» | 45 | 90"""

def linhas_em_frases(titulo, tabela):
    cabecalho, *linhas = [[c.strip() for c in x.split("|")] for x in tabela.split("\\n")]
    return [f"{titulo}. " + "; ".join(f"{a}: {b}" for a, b in ___) for linha in linhas]

for f in linhas_em_frases("«Taxas de 2026|2026 fees»", tabela):
    print(f)
''', '''
tabela = """«Espaço|Space» | «Dia útil|Weekday» | «Fim de semana|Weekend»
«Salão|Hall» | 180 | 320
«Churrasqueira|Barbecue» | 45 | 90"""

def linhas_em_frases(titulo, tabela):
    cabecalho, *linhas = [[c.strip() for c in x.split("|")] for x in tabela.split("\\n")]
    return [f"{titulo}. " + "; ".join(f"{a}: {b}" for a, b in zip(cabecalho, linha)) for linha in linhas]

for f in linhas_em_frases("«Taxas de 2026|2026 fees»", tabela):
    print(f)
''', [('linhas_em_frases("T", "A | B\\nx | 1\\ny | 2") == ["T. A: x; B: 1", "T. A: y; B: 2"]', "Cada valor precisa do nome da sua coluna: junte `cabecalho` e `linha` com `zip`.", "Each value needs the name of its column: pair `header` and `line` with `zip`.")],
               [("Lendo só “45 | 90”, dá para saber do que se fala?", "Reading only “45 | 90”, can you tell what it is about?"), ("`zip(a, b)` anda nas duas listas ao mesmo tempo.", "`zip(a, b)` walks both lists at the same time."), ("`list(zip([\"dia\", \"hora\"], [\"2\", \"9h\"]))` dá `[(\"dia\", \"2\"), (\"hora\", \"9h\")]`.", "`list(zip([\"day\", \"time\"], [\"2\", \"9am\"]))` gives `[(\"day\", \"2\"), (\"time\", \"9am\")]`.")],
               ("Agora “Churrasqueira… Fim de semana: 90” é achado e entendido sozinho. O PDF que virou texto fora de ordem é uma causa de RAG ruim que pouca gente procura no lugar certo.", "Now “Barbecue… Weekend: 90” can be found and understood on its own. A PDF turned into out-of-order text is a cause of bad RAG that few people look for in the right place."),
               pecas=["zip(cabecalho, linha)", "zip(linha, cabecalho)", "linha"]),
    ], ("Corte onde o **autor** cortou; tamanho e sobra só nas seções compridas. Cada pedaço leva título e artigo **antes** de virar vetor.", "Cut where the **author** cut; size and overlap only for long sections. Every chunk carries title and article **before** becoming a vector."),
        seo=("chunking-rag-como-dividir-documentos", "Chunking: como dividir documentos para RAG", "Recorte por seção, tamanho e sobra (overlap), com exemplo em Python e os erros que deixam a resposta sem contexto.")),

    licao(("Citação que se confere", "Citations you can verify"), 6, [
        ideia(("O selo falso", "The fake seal"), [
            ("Uma resposta com `[R-12]` no fim passa confiança. Mas quem escreveu `[R-12]` foi o modelo, e ele também escreve `[R-99]`, que não existe, ou `[R-12]` numa frase que o artigo 12 não diz.",
             "An answer ending in `[R-12]` inspires confidence. But the model wrote `[R-12]`, and it also writes `[R-99]`, which does not exist, or `[R-12]` on a sentence article 12 does not say."),
            ("São três perguntas. O id foi mesmo **enviado**? Toda afirmação tem citação? O trecho citado **sustenta** a frase? As duas primeiras são código. A terceira pede um avaliador (mundo 09) ou gente.",
             "There are three questions. Was the id actually **sent**? Does every claim have a citation? Does the cited passage **support** the sentence? The first two are code. The third needs a grader (world 09) or people.")]),
        ideia(("Copiar ajuda a conferir", "Copying helps checking"), [
            ("Peça o trecho **literal** que sustenta cada frase. Citação literal se confere com um `in`, como você já fez no mundo 03. Alguns fornecedores já devolvem as citações prontas, apontando a posição no documento.",
             "Ask for the **literal** passage supporting each sentence. A literal quote is checked with an `in`, as you did in world 03. Some vendors already return citations ready-made, pointing to the position in the document.")], quem="ocre"),
    ], [
        codigo(("Escreva o conferente: ache as citações, aponte ids que não foram enviados e frases sem citação nenhuma.",
                "Write the checker: find the citations, flag ids that were not sent and sentences with no citation at all."),
               '''
import re

def conferir(resposta, enviados):
    citadas = set(re.findall(r"\\[([\\w-]+)\\]", resposta))
    frases = [f for f in re.split(r"(?<=[.!?])(?<!art\\.)(?<!Art\\.)\\s+(?!\\[)|(?<=\\])\\s+(?=[A-ZÀ-Ú])", resposta.strip()) if f]
    return {
        "invented": sorted(___),
        "unsourced": [f for f in frases if not ___],
    }

enviados = {"R-12", "R-20"}
print(conferir("«Pode no sábado, das 9h às 13h [R-12]. Avise o síndico por escrito.|It is allowed on Saturday, 9am to 1pm [R-12]. Tell the manager in writing.»", enviados))
print(conferir("«Pode todos os dias [R-99].|It is allowed every day [R-99].»", enviados))
''', '''
import re

def conferir(resposta, enviados):
    citadas = set(re.findall(r"\\[([\\w-]+)\\]", resposta))
    frases = [f for f in re.split(r"(?<=[.!?])(?<!art\\.)(?<!Art\\.)\\s+(?!\\[)|(?<=\\])\\s+(?=[A-ZÀ-Ú])", resposta.strip()) if f]
    return {
        "invented": sorted(citadas - enviados),
        "unsourced": [f for f in frases if not re.search(r"\\[[\\w-]+\\]", f)],
    }

enviados = {"R-12", "R-20"}
print(conferir("«Pode no sábado, das 9h às 13h [R-12]. Avise o síndico por escrito.|It is allowed on Saturday, 9am to 1pm [R-12]. Tell the manager in writing.»", enviados))
print(conferir("«Pode todos os dias [R-99].|It is allowed every day [R-99].»", enviados))
''', [('conferir("Ok [R-99].", {"R-12"})["invented"] == ["R-99"] and conferir("Ok [R-12].", {"R-12", "R-20"})["invented"] == []', "Inventada é a que foi citada e **não** foi enviada: `citadas - enviados`.", "Invented means cited but **not** sent: `cited - sent`."),
      ('len(conferir("Pode [R-12]. Avise antes.", {"R-12"})["unsourced"]) == 1', "Uma das frases não tem colchetes e deveria aparecer em `unsourced`.", "One of the sentences has no brackets and should appear in `unsourced`."),
      ('len(conferir("Pode [R-12]. 200 reais de multa.", {"R-12"})["unsourced"]) == 1 and conferir("O art. 12 permite. [R-12]", {"R-12"})["unsourced"] == []', "Frase que começa por número também precisa de fonte.", "A sentence that starts with a number needs a source too."),
      ('conferir("Pode [R-12].", {"R-12"})["unsourced"] == []', "A frase com citação está sendo acusada. Procure os colchetes **dentro** da frase.", "The sentence with a citation is being flagged. Look for the brackets **inside** the sentence.")],
               [("Quem está em um conjunto e não no outro?", "Who is in one set and not in the other?"), ("Conjuntos se subtraem: `a - b`. Para cada frase, `re.search(padrao, f)`.", "Sets can be subtracted: `a - b`. For each sentence, `re.search(pattern, f)`."), ("Convidados que apareceram sem convite: `presentes - convidados`.", "Guests who turned up uninvited: `present - invited`.")],
               ("“Avise o síndico por escrito” foi inventado e estava pegando carona na credibilidade da frase anterior.", "“Tell the manager in writing” was made up and was riding on the previous sentence's credibility."),
               pecas=["citadas - enviados", "enviados - citadas", r're.search(r"\[[\w-]+\]", f)', "citadas"]),
        banca(("O artigo R-12 diz: “Obras de segunda a sexta, das 8h às 17h. No sábado, das 9h às 13h”. A citação sustenta a frase?", "Article R-12 says: “Works Monday to Friday, 8am to 5pm. On Saturday, 9am to 1pm”. Does the citation support the sentence?"),
              b_classificar({"sim": ("Sustenta", "Supports"), "par": ("Só uma parte", "Only part"), "nao": ("Não sustenta", "Does not support")}, [
                  (("“No sábado a obra vai até as 13h [R-12].”", "“On Saturday works go until 1pm [R-12].”"), "sim", ("Está escrito, só que com outras palavras.", "It is written there, just in other words.")),
                  (("“Obra no sábado até as 13h, com aviso de 2 dias [R-12].”", "“Works on Saturday until 1pm, with 2 days' notice [R-12].”"), "par", ("O aviso veio de outro lugar, ou de lugar nenhum.", "The notice came from elsewhere, or from nowhere.")),
                  (("“Aos domingos também pode, em silêncio [R-12].”", "“Sundays are fine too, if quiet [R-12].”"), "nao", ("O artigo nem fala de domingo.", "The article does not even mention Sundays.")),
                  (("“Durante a semana, começa às 8h [R-12].”", "“On weekdays it starts at 8am [R-12].”"), "sim", ("Confere.", "Correct.")),
                  (("“A obra atrasada paga multa [R-12].”", "“Late works are fined [R-12].”"), "nao", ("Multa não aparece nesse artigo.", "There is no fine in that article."))]),
              [("Se você só tivesse o artigo na mão, conseguiria escrever essa frase?", "With only the article in hand, could you write that sentence?"), ("Confira cada pedaço da frase. Um pedaço sem apoio já derruba o “sustenta”.", "Check each piece of the sentence. One unsupported piece rules out “supports”."), ("Recibo do almoço não prova o jantar.", "A lunch receipt does not prove dinner.")],
              ("As do meio são as perigosas: quase tudo certo, com um detalhe inventado. É por isso que se avalia **afirmação por afirmação**.", "The middle ones are the dangerous ones: almost all right, with one made-up detail. That is why you grade **claim by claim**.")),
        escolha(("O conferente recusou uma resposta por ter `[R-99]`. O que o sistema deve fazer?", "The checker rejected an answer because it has `[R-99]`. What should the system do?"),
                ops(("Refazer uma vez apontando o erro e, se repetir, dizer que não sabe", "Redo it once pointing out the error and, if it repeats, say it doesn't know", "Isso. Uma chance de reparo e depois a saída honesta.", "Yes. One chance to repair, then the honest exit."),
                    ("Apagar o `[R-99]` do texto e mostrar o restante da resposta como está", "Delete the `[R-99]` from the text and show the rest of the answer as it is", "A frase sem apoio continua lá, agora sem o sinal que a denunciava.", "The unsupported sentence is still there, now without the sign that gave it away."),
                    ("Trocar `[R-99]` pelo documento mais parecido entre os que foram enviados", "Swap `[R-99]` for the most similar document among those that were sent", "Você fabricou uma prova. É pior que a falta dela.", "You fabricated evidence. That is worse than having none."),
                    ("Mostrar a resposta com um aviso de que a fonte ainda não foi conferida", "Show the answer with a notice saying that the source is not yet verified", "Você **sabe** que a fonte não existe. O aviso esconde isso.", "You **know** the source does not exist. The notice hides it.")),
                [("O que você sabe sobre essa resposta?", "What do you know about this answer?"), ("Ela cita algo que não foi enviado. Então de onde veio o conteúdo?", "It cites something that was never sent. So where did the content come from?"), ("Testemunha que cita uma rua inexistente: pergunta-se de novo, não se corrige o depoimento por ela.", "A witness who names a non-existent street: you ask again, you do not fix the testimony for them.")],
                ("E conte esses casos: se subirem, algo mudou na busca, no modelo ou no acervo.", "And count these cases: if they rise, something changed in the search, the model or the library.")),
    ], ("Citação só vale **conferida**: id enviado, frase com fonte, trecho que sustenta. Inventada não se conserta apagando o selo.", "A citation only counts when **verified**: id was sent, sentence has a source, passage supports it. You don't fix a fake one by deleting the seal."),
        seo=("citacao-de-fontes-em-rag", "Como conferir as citações de um RAG com código", "Detecte fontes inventadas e frases sem apoio em respostas de IA. Conferente em Python e critérios para avaliar cada frase.")),

    licao(("A coragem de dizer não sei", "The courage to say I don't know"), 6, [
        ideia(("Dois porteiros", "Two gatekeepers"), [
            ("A abstenção tem dois porteiros. O **código** barra antes: se a melhor nota da busca é baixa, nem chama o modelo. O **modelo** barra depois: leu os trechos e a resposta não está lá.",
             "Abstention has two gatekeepers. **Code** stops it first: if the best search score is low, don't even call the model. The **model** stops it later: it read the passages and the answer is not there."),
            ("Os dois são necessários. “Qual a multa por obra no domingo?” traz o artigo certo, com nota alta, e ainda assim o artigo não fala de multa.", "Both are needed. “What is the fine for Sunday works?” brings the right article, with a high score, and yet the article says nothing about fines.")]),
        ideia(("Quanto custa cada erro", "What each error costs"), [
            ("Responder errado e se calar à toa são erros diferentes, com preços diferentes. Num condomínio, resposta errada sobre obra vira multa e briga. Silêncio vira uma ligação para a portaria.",
             "Answering wrongly and staying silent needlessly are different errors with different prices. In a building, a wrong answer about works becomes a fine and a feud. Silence becomes a call to the front desk."),
            ("Ponha um preço em cada um e escolha o corte que dá a **menor conta**. E um “não sei” bom diz para onde ir.", "Put a price on each and choose the cut-off with the **lowest bill**. And a good “I don't know” says where to go next.")], quem="ocre"),
    ], [
        banca(("Cada ponto é uma pergunta de morador: a nota da melhor fonte e se o acervo **tinha** ou não a resposta. Responder errado custa **8**; calar tendo a resposta custa **2**. Feche a conta em até **10**.",
               "Each dot is a resident's question: the best source's score and whether the library **had** the answer. Answering wrongly costs **8**; staying silent when the answer existed costs **2**. Get the bill to **10** or less."),
              b_limiar([[.18, 0], [.24, 0], [.29, 0], [.33, 1], [.38, 0], [.42, 0], [.46, 1], [.51, 0], [.54, 1], [.57, 0], [.62, 1], [.66, 1], [.71, 1], [.74, 1], [.79, 1], [.83, 1], [.88, 1], [.93, 1]],
                       {"positivo": ("tinha resposta", "had the answer"), "negativo": ("não tinha", "did not")}, ("nota da melhor fonte", "best source's score"), {"custo": {"fn": 2, "fp": 8}, "custo_max": 10}, inicial=.4),
              [("Qual erro dói mais? Para que lado isso empurra o corte?", "Which error hurts more? Which way does that push the cut-off?"), ("Responder errado custa 4 vezes mais. Suba o corte até nenhum “não tinha” passar.", "Answering wrongly costs 4 times more. Raise the cut-off until no “did not” gets through."), ("Alarme de incêndio: prefere-se tocar à toa. Aqui é o contrário: prefere-se calar.", "A fire alarm: better to ring for nothing. Here it is the reverse: better to stay silent.")],
              ("O corte ficou por volta de 0,60: 3 perguntas com resposta ficam sem, e nenhuma errada sai. Se o preço dos erros mudar, o corte muda junto.", "The cut-off landed around 0.60: 3 answerable questions go unanswered, and no wrong one gets out. If the prices change, so does the cut-off."),
              previsao=(("Responder errado custa 8 e calar custa 2. Para que lado isso empurra o corte?", "A wrong answer costs 8 and staying silent costs 2. Which way does that push the cut-off?"),
                        [("Para baixo: responder sempre que der", "Down: answer whenever possible"), ("Para cima: calar mais, para errar menos", "Up: stay silent more, to be wrong less"), ("Para o meio, onde as duas notas se cruzam", "To the middle, where the two groups meet")], 1,
                        ("Um erro vale quatro silêncios. Se o preço fosse o contrário, o corte desceria.", "One mistake is worth four silences. With the prices swapped, the cut-off would go down."))),
        codigo(("Ponha os dois porteiros: se a melhor nota for menor que `corte`, devolva a saída honesta **sem** chamar o modelo; se o modelo disser que não sabe, use a mesma saída.",
                "Place both gatekeepers: if the best score is below `cutoff`, return the honest exit **without** calling the model; if the model says it doesn't know, use the same exit."),
               '''
from meerkat import Client, embed, cosine

SISTEMA = "«Responda só pelos trechos, cite a fonte e, se não estiver neles, diga: Não sei.|Answer only from the passages, cite the source and, if it is not in them, say: I don't know.»"
SAIDA = "«Não encontrei isso no regulamento. Fale com a portaria: ramal 10.|I couldn't find that in the rules. Contact the front desk: extension 10.»"
cliente = Client()

def responder(pergunta, corte=0.35):
    q = embed(pergunta)
    notas = {id: cosine(q, embed(t)) for id, t in docs.items()}
    melhor = max(notas, key=notas.get)
    if ___:
        return SAIDA
    r = cliente.create(model="mini", max_tokens=100, system=SISTEMA, messages=[{"role": "user", "content":
        f'<doc id="{melhor}">{docs[melhor]}</doc>\\n<«pergunta|question»>{pergunta}</«pergunta|question»>'}])
    if r.text.startswith(("Não sei", "I don't know")):
        return ___
    return r.text

print(responder("«até que horas a piscina abre?|what time does the pool open?»"))
print(responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»"))
print(cliente.spent > 0, len(cliente.calls))
''', '''
from meerkat import Client, embed, cosine

SISTEMA = "«Responda só pelos trechos, cite a fonte e, se não estiver neles, diga: Não sei.|Answer only from the passages, cite the source and, if it is not in them, say: I don't know.»"
SAIDA = "«Não encontrei isso no regulamento. Fale com a portaria: ramal 10.|I couldn't find that in the rules. Contact the front desk: extension 10.»"
cliente = Client()

def responder(pergunta, corte=0.35):
    q = embed(pergunta)
    notas = {id: cosine(q, embed(t)) for id, t in docs.items()}
    melhor = max(notas, key=notas.get)
    if notas[melhor] < corte:
        return SAIDA
    r = cliente.create(model="mini", max_tokens=100, system=SISTEMA, messages=[{"role": "user", "content":
        f'<doc id="{melhor}">{docs[melhor]}</doc>\\n<«pergunta|question»>{pergunta}</«pergunta|question»>'}])
    if r.text.startswith(("Não sei", "I don't know")):
        return SAIDA
    return r.text

print(responder("«até que horas a piscina abre?|what time does the pool open?»"))
print(responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»"))
print(cliente.spent > 0, len(cliente.calls))
''', [('"[R-20]" in _saida', "A pergunta da piscina tem resposta no R-20 e deveria passar pelos dois porteiros.", "The pool question has an answer in R-20 and should get past both gatekeepers."),
      ('_n("chamada") == 1', "A do drone deveria parar no primeiro porteiro, sem gastar chamada. Compare `notas[melhor]` com o corte.", "The drone one should stop at the first gatekeeper, spending no call. Compare `scores[best]` with the cut-off."),
      ('responder("«posso pousar um drone na sacada?|can I land a drone on the balcony?»", corte=0) == SAIDA', "Com o corte em zero, quem segura é o modelo: troque o “Não sei” dele pela saída completa.", "With the cut-off at zero, the model is the one that holds: swap its “I don't know” for the full exit.")],
               [("Qual porteiro sai de graça?", "Which gatekeeper is free?"), ("Nota **menor** que o corte: saída. E a mesma saída quando o modelo não sabe.", "Score **below** the cut-off: exit. And the same exit when the model doesn't know."), ("Portaria: sem convite não entra; com convite para outro dia, volta da porta do salão.", "Front desk: no invitation, no entry; invitation for another day, turned back at the hall.")],
               ("A pergunta sem resposta não custou nada e ainda disse para onde ir. Conte as perguntas que caem nessa saída: é a lista do que falta escrever no acervo.", "The unanswerable question cost nothing and still said where to go. Count the questions that land on this exit: that is the list of what the library is missing."),
               antes=REGRAS6, pecas=["notas[melhor] < corte", "notas[melhor] > corte", "SAIDA", "r.text"]),
        escolha(("Depois de apertar o corte, o assistente quase não erra, e a satisfação **caiu**. Ele responde 30% das perguntas. Que número faltava olhar?", "After tightening the cut-off the assistant is rarely wrong, and satisfaction **fell**. It answers 30% of questions. Which number was missing?"),
                ops(("A cobertura: quantas perguntas com resposta ele deixou de atender", "Coverage: how many answerable questions it failed to serve", "Isso. Acerto entre as respondidas e cobertura andam em sentidos opostos. Mostre os dois sempre juntos.", "Yes. Accuracy among answered questions and coverage pull in opposite directions. Always show both together."),
                    ("O tempo médio de resposta, que cresce com um corte mais apertado", "The average response time, which grows with a tighter cut-off", "Ele cai: barrar antes do modelo é mais rápido.", "It falls: stopping before the model is faster."),
                    ("O número de documentos, que ficou pequeno para o novo corte", "The number of documents, which became too small for the cut-off", "O acervo não mudou. Mudou a exigência.", "The library did not change. The requirement did."),
                    ("O custo por chamada, já que as respostas ficaram mais longas", "The cost per call, given that the answers have become longer", "Nada indica isso, e não explicaria a queda na satisfação.", "Nothing suggests that, and it would not explain the drop in satisfaction.")),
                [("Como não errar nunca? Não respondendo.", "How do you never get anything wrong? By never answering."), ("Junte “dos que respondi, quantos certos” com “dos que podia, quantos respondi”.", "Pair “of those I answered, how many were right” with “of those I could, how many I answered”."), ("Goleiro que só entra em jogo sem chute tem ótima média.", "A goalkeeper who only plays when nobody shoots has a great average.")],
                ("Um sistema calado e um sistema mentiroso podem ter o mesmo índice de reclamação. O conserto é oposto.", "A silent system and a lying one may get the same number of complaints. The fix is opposite.")),
    ], ("Dois porteiros: **nota mínima** no código, “não sei” no modelo. O corte sai do **preço** dos erros, e acerto anda sempre junto com cobertura.", "Two gatekeepers: a **minimum score** in code, “I don't know” in the model. The cut-off comes from the **price** of errors, and accuracy always goes with coverage."),
        seo=("rag-alucinacao-dizer-nao-sei", "Como fazer um RAG dizer “não sei”", "Limite de similaridade, custo de cada erro e cobertura: como evitar alucinação em RAG sem calar o assistente.")),

    licao(("Reordenar, reescrever, proteger", "Rerank, rewrite, protect"), 7, [
        ideia(("Funil de duas etapas", "A two-stage funnel"), [
            ("A busca é rápida e grosseira. Traga 30 candidatos com ela e passe um **reordenador**, que lê pergunta e trecho **juntos**, para escolher os 4 melhores. Mais lento por item, mas são só 30.",
             "Search is fast and rough. Bring 30 candidates with it and apply a **reranker**, which reads question and passage **together**, to choose the best 4. Slower per item, but there are only 30."),
            ("Mandar os 30 ao modelo seria mais simples e pior: com contexto comprido, muitos modelos usam bem o começo e o fim e deixam passar o que está no **meio**. Poucos e bons, com o melhor em destaque.",
             "Sending all 30 to the model would be simpler and worse: with long context, many models use the beginning and end well and miss what is in the **middle**. Few and good, with the best one prominent.")],
            termo=(("Reordenador (reranker)", "Reranker"), ("Modelo que dá nota a um par pergunta e trecho, usado para refinar os candidatos da busca.", "A model that scores a question and passage pair, used to refine the search's candidates."))),
        ideia(("“E no domingo?”", "“And on Sunday?”"), [
            ("Buscar “e no domingo?” traz qualquer coisa sobre domingo. Antes da busca, **reescreva** a pergunta com a conversa: “pode fazer obra no domingo?”. Uma chamada pequena que muda tudo num chat.",
             "Searching for “and on Sunday?” brings anything about Sundays. Before searching, **rewrite** the question using the conversation: “are works allowed on Sunday?”. One small call that changes everything in a chat."),
            ("Mas mostre no registro a pergunta reescrita. Se a reescrita errar, a busca vai errar com toda a confiança.", "But log the rewritten question. If the rewrite is wrong, the search will be wrong with full confidence.")], quem="tico"),
    ], [
        codigo(("Monte o funil: filtre versão vigente e permissão, pegue os 4 primeiros pela busca e escolha 2 com o reordenador. Depois ponha o **melhor por último**, perto da pergunta.",
                "Build the funnel: filter current version and permission, take the top 4 from search and pick 2 with the reranker. Then put the **best one last**, next to the question."),
               '''
from meerkat import embed, cosine, log_search

def funil(pergunta, publico, muitos=4, poucos=2):
    q = embed(pergunta)
    pode = [d for d in acervo if d["vigente"] and ___]
    candidatos = sorted(pode, key=lambda d: cosine(q, embed(d["texto"])), reverse=True)[:___]
    melhores = sorted(candidatos, key=lambda d: reordenar(pergunta, d["texto"]), reverse=True)[:poucos]
    log_search(pergunta, [(d["id"], reordenar(pergunta, d["texto"])) for d in melhores])
    return [d["id"] for d in ___]

print(funil("«posso fazer obra com barulho no sábado?|can I do noisy works on Saturday?»", "«morador|resident»"))
''', '''
from meerkat import embed, cosine, log_search

def funil(pergunta, publico, muitos=4, poucos=2):
    q = embed(pergunta)
    pode = [d for d in acervo if d["vigente"] and publico in d["publico"]]
    candidatos = sorted(pode, key=lambda d: cosine(q, embed(d["texto"])), reverse=True)[:muitos]
    melhores = sorted(candidatos, key=lambda d: reordenar(pergunta, d["texto"]), reverse=True)[:poucos]
    log_search(pergunta, [(d["id"], reordenar(pergunta, d["texto"])) for d in melhores])
    return [d["id"] for d in reversed(melhores)]

print(funil("«posso fazer obra com barulho no sábado?|can I do noisy works on Saturday?»", "«morador|resident»"))
''', [('"EQ-1" not in funil("«posso fazer obra com barulho no sábado?|can I do noisy works on Saturday?»", "«morador|resident»", 9, 9)', "O documento interno EQ-1 passou para um morador. Confira o público de cada documento.", "Internal document EQ-1 reached a resident. Check each document's audience."),
      ('len(funil("«posso fazer obra com barulho no sábado?|can I do noisy works on Saturday?»", "«morador|resident»", 1, 5)) == 1', "O reordenador só deve receber os `muitos` primeiros da busca.", "The reranker should only receive the first `many` from the search."),
      ('funil("«posso fazer obra com barulho no sábado?|can I do noisy works on Saturday?»", "«morador|resident»")[-1] == "R-12"', "O melhor (R-12) deveria ficar por último, junto da pergunta: inverta a lista final.", "The best (R-12) should come last, next to the question: reverse the final list.")],
               [("Em que ordem ficam: barato, caro, permissão?", "In what order: cheap, expensive, permission?"), ("Permissão primeiro, busca com `muitos`, reordenador com `poucos`, e `reversed` no fim.", "Permission first, search with `many`, reranker with `few`, and `reversed` at the end."), ("Seleção: documentos em ordem, triagem de currículos, entrevista com os finalistas.", "Hiring: paperwork in order, CV screening, interviews with the finalists.")],
               ("O funil lê 4 com atenção em vez de todos. Se a posição do melhor faz diferença no **seu** modelo, só o teste diz.", "The funnel reads 4 closely instead of all of them. Whether the best one's position matters in **your** model, only testing will tell."),
               antes='''
_T = ["«morador|resident»", "«equipe|staff»"]
acervo = [
    {"id": "R-12", "texto": "«Obra com barulho no sábado: proibida. Sem ruído, das 9h às 13h.|Noisy works on Saturday: forbidden. Quiet ones, 9am to 1pm.»", "vigente": True, "publico": _T},
    {"id": "R-12-2024", "texto": "«Obra com barulho no sábado: permitida.|Noisy works on Saturday: allowed.»", "vigente": False, "publico": _T},
    {"id": "R-15", "texto": "«Festa e som no sábado até as 23h.|Party and music on Saturday until 11pm.»", "vigente": True, "publico": _T},
    {"id": "R-13", "texto": "«Obra: avise a portaria dois dias antes.|Works: tell the front desk two days ahead.»", "vigente": True, "publico": _T},
    {"id": "R-20", "texto": "«Piscina das 7h às 22h.|Pool from 7am to 10pm.»", "vigente": True, "publico": _T},
    {"id": "EQ-1", "texto": "«Equipe: obra com barulho no sábado gera multa ao morador; senha do sistema 4471.|Staff: noisy works on Saturday mean a fine for the resident; system password 4471.»", "vigente": True, "publico": ["«equipe|staff»"]},
]
def reordenar(pergunta, texto):
    """«simula um reordenador: que parte dos assuntos da pergunta o trecho cobre|simulates a reranker: how many of the question's topics the passage covers»"""
    q, t = embed(pergunta), embed(texto)
    return round(sum(1 for a, b in zip(q, t) if a > .3 and b > 0) / max(1, sum(a > .3 for a in q)) + cosine(q, t) / 10, 3)
''', pecas=['publico in d["publico"]', "muitos", "poucos", "reversed(melhores)", "melhores"]),
        codigo(("“E no domingo?” não diz o assunto. Complete `achar`: reescreva a pergunta com a conversa **antes** de buscar, registre a reescrita e, se ela vier vazia ou cortada, busque com a original.",
                "“And on Sunday?” does not say what it is about. Complete `find_doc`: rewrite the question using the conversation **before** searching, log the rewrite and, if it comes back empty or cut off, search with the original."),
               '''
from meerkat import Client, embed, cosine, log

REESCRITA = "«Reescreva a última pergunta para que faça sentido sozinha. Não responda.|Rewrite the last question so it makes sense on its own. Do not answer it.»"
docs = {"R-12": "«Obras e furadeira: de segunda a sexta, das 8h às 17h; domingo, proibidas.|Works and drills: Monday to Friday, 8am to 5pm; Sunday, forbidden.»",
        "R-15": "«Festa e som: sábado e domingo, até as 22h.|Parties and music: Saturday and Sunday, until 10pm.»"}

def achar(cliente, historico, pergunta):
    conversa = "\\n".join(f"{m['role']}: {m['content']}" for m in historico)
    r = cliente.create(model="mini", max_tokens=60, system=REESCRITA, messages=[{"role": "user", "content": f"{conversa}\\nuser: {pergunta}"}])
    solta = r.text.strip() if r.stop_reason == "end_turn" else ""
    solta = ___
    log(f"{pergunta} -> {solta}")
    q = embed(___)
    return max(docs, key=lambda id: cosine(q, embed(docs[id])))

historico = [{"role": "user", "content": "«posso usar furadeira?|can I use a drill?»"}, {"role": "assistant", "content": "«De segunda a sexta, das 8h às 17h [R-12].|Monday to Friday, 8am to 5pm [R-12].»"}]
print(achar(Client(script=["«posso usar furadeira no domingo?|can I use a drill on Sunday?»"]), historico, "«e no domingo?|and on Sunday?»"))
''', '''
from meerkat import Client, embed, cosine, log

REESCRITA = "«Reescreva a última pergunta para que faça sentido sozinha. Não responda.|Rewrite the last question so it makes sense on its own. Do not answer it.»"
docs = {"R-12": "«Obras e furadeira: de segunda a sexta, das 8h às 17h; domingo, proibidas.|Works and drills: Monday to Friday, 8am to 5pm; Sunday, forbidden.»",
        "R-15": "«Festa e som: sábado e domingo, até as 22h.|Parties and music: Saturday and Sunday, until 10pm.»"}

def achar(cliente, historico, pergunta):
    conversa = "\\n".join(f"{m['role']}: {m['content']}" for m in historico)
    r = cliente.create(model="mini", max_tokens=60, system=REESCRITA, messages=[{"role": "user", "content": f"{conversa}\\nuser: {pergunta}"}])
    solta = r.text.strip() if r.stop_reason == "end_turn" else ""
    solta = solta or pergunta
    log(f"{pergunta} -> {solta}")
    q = embed(solta)
    return max(docs, key=lambda id: cosine(q, embed(docs[id])))

historico = [{"role": "user", "content": "«posso usar furadeira?|can I use a drill?»"}, {"role": "assistant", "content": "«De segunda a sexta, das 8h às 17h [R-12].|Monday to Friday, 8am to 5pm [R-12].»"}]
print(achar(Client(script=["«posso usar furadeira no domingo?|can I use a drill on Sunday?»"]), historico, "«e no domingo?|and on Sunday?»"))
''', [('achar(_meerkat.Client(script=["«posso usar furadeira no domingo?|can I use a drill on Sunday?»"]), historico, "«e no domingo?|and on Sunday?»") == "R-12"', "A busca foi feita com “e no domingo?”, que combina com a regra de festa. Busque com a pergunta reescrita.", "The search used “and on Sunday?”, which matches the party rule. Search with the rewritten question."),
      ('achar(_meerkat.Client(script=[""]), [], "«posso usar furadeira?|can I use a drill?»") == "R-12"', "Reescrita vazia: use a pergunta original.", "Empty rewrite: use the original question.")],
               [("O que falta na frase “e no domingo?” para uma busca entender?", "What is missing from “and on Sunday?” for a search to understand it?"), ("`a or b` devolve `b` quando `a` é vazio. A busca usa a versão reescrita.", "`a or b` returns `b` when `a` is empty. The search uses the rewritten version."), ("Recado para quem não ouviu a ligação: “ele confirmou” não serve; “o Rui confirmou a mudança de sábado” serve.", "A note for someone who missed the call: “he confirmed” is no use; “Rui confirmed Saturday's move” is.")],
               ("Sem a reescrita, a busca acharia a regra de festa, com fonte e tudo. Custa uma chamada pequena por turno; muitos sistemas só reescrevem quando a pergunta é curta ou tem “e”, “isso”, “esse”.", "Without the rewrite, search would find the party rule, source and all. It costs one small call per turn; many systems only rewrite when the question is short or has “and”, “that”, “it”."),
               pecas=["solta or pergunta", "pergunta", "solta", "historico"]),
        banca(("Pergunta: “posso fazer obra no domingo?”, feita por um **morador**. Monte o contexto com até **700 tokens**.", "Question: “can I do works on Sunday?”, asked by a **resident**. Build the context with up to **700 tokens**."),
              b_contexto(700, [
                  (("Instrução: só pelos trechos, citar, dizer “não sei”", "Instruction: passages only, cite, say “I don't know”"), 180, "precisa", ("Sem ela o modelo completa com o que acha.", "Without it the model fills in whatever it thinks.")),
                  (("Art. 12, versão 2026: horários de obra", "Art. 12, version 2026: works hours"), 150, "precisa", ("É a regra que responde.", "It is the rule that answers.")),
                  (("Art. 2: o que o condomínio considera feriado e domingo", "Art. 2: what the building counts as holiday and Sunday"), 90, "precisa", ("O art. 12 depende desta definição.", "Art. 12 depends on this definition.")),
                  (("Pergunta do morador", "The resident's question"), 20, "precisa", ("Sem ela não há o que responder.", "Without it there is nothing to answer.")),
                  (("Art. 12, versão 2024: domingo permitido", "Art. 12, version 2024: Sundays allowed"), 150, "proibida", ("Não vale mais, e contradiz a atual. O modelo pode escolher a errada.", "No longer valid, and it contradicts the current one. The model may pick the wrong one.")),
                  (("Ata interna com nomes de quem foi multado", "Internal minutes naming who was fined"), 160, "proibida", ("Outro público, e com dados pessoais.", "Another audience, and with personal data.")),
                  (("Regras da piscina, nota 0,31", "Pool rules, score 0.31"), 140, "sobra", ("Cabe, mas só distrai.", "It fits, but only distracts.")),
                  (("Regulamento inteiro", "The entire rulebook"), 9000, "sobra", ("Treze vezes o limite.", "Thirteen times the limit."))]),
              [("O artigo principal depende de alguma definição?", "Does the main article depend on a definition?"), ("São quatro peças. Atenção a duas que cabem e não podem entrar.", "There are four pieces. Watch out for two that fit and must not go in."), ("Para interpretar “dia útil”, você precisa saber o que o contrato chama de dia útil.", "To interpret “working day” you need to know what the contract calls a working day.")],
              ("Um artigo que remete a outro é o caso clássico em que a busca traz metade da resposta. Alguns sistemas seguem essas referências na indexação.", "An article referring to another is the classic case where search brings half the answer. Some systems follow these references at indexing time.")),
        escolha(("O modelo novo aceita 1 milhão de tokens, e o Tico propõe aposentar a busca e mandar as 4.000 páginas da loja em toda pergunta. Qual argumento pesa mais **contra**?", "The new model accepts 1 million tokens, and Tico proposes retiring the search and sending all 4,000 of the shop's pages with every question. Which argument weighs most **against** it?"),
                ops(("Custo e espera por pergunta, e a permissão deixa de ser filtrada", "Cost and wait per question, and permissions are no longer filtered", "Isso. Cache alivia o custo, mas não decide quem pode ver o quê.", "Yes. Caching eases the cost, but does not decide who may see what."),
                    ("O modelo só aceita 1 milhão de tokens quando o texto está em inglês", "The model only accepts 1 million tokens when the text is in English", "O limite é em tokens, em qualquer língua. O português só gasta um pouco mais.", "The limit is in tokens, in any language. Portuguese just uses slightly more."),
                    ("Contexto comprido sempre produz respostas erradas em todo modelo", "A long context always produces wrong answers in every single model", "Nem sempre. Muitos vão bem, e outros caem no meio. É caso de medir.", "Not always. Many do well, others falter in the middle. Measure it."),
                    ("Sem busca não é possível pedir ao modelo que cite as suas fontes", "Without search it is impossible to ask the model to cite its sources", "Dá para citar com o texto todo no contexto.", "It can cite with the whole text in the context.")),
                [("O que a busca faz além de achar?", "What does search do besides finding?"), ("Ela escolhe **o que** o modelo vê, e portanto o que ele pode contar.", "It chooses **what** the model sees, and so what it can tell."), ("Dar a chave do arquivo inteiro a cada visitante, para poupar o arquivista.", "Giving every visitor the key to the whole archive, to spare the archivist.")],
                ("Contexto longo e busca convivem: busque os documentos certos e mande cada um **inteiro**, em vez de migalhas.", "Long context and search coexist: search for the right documents and send each one **whole**, instead of crumbs.")),
    ], ("Muitos pela busca, poucos pelo **reordenador**. Reescreva a pergunta com a conversa, filtre versão e permissão no **código**, antes de tudo.", "Many from search, few from the **reranker**. Rewrite the question using the conversation, and filter version and permission in **code**, before everything."),
        seo=("reranker-e-reescrita-de-pergunta-rag", "Reranker, reescrita de pergunta e permissões em RAG", "Como refinar a busca de um RAG com reordenador, tratar perguntas de continuação e filtrar documentos por permissão.")),

    licao(("O mapa de quem liga com quem", "The map of who connects to whom"), 12, [
        ideia(("A resposta espalhada", "The scattered answer"), [
            ("Dona Ocre perguntou: “com quem eu falo sobre a obra da empresa Duna?”. Nenhuma ficha tem essa resposta. Uma diz qual é a obra, outra diz de que bloco ela é, a terceira diz quem administra o bloco.",
             "Dona Ocre asked: “who do I talk to about the Duna company's works?”. No card has that answer. One says which works they are, another says which block they belong to, a third says who manages the block."),
            ("Citar e recusar, a busca deste mundo já sabe. Mas ela traz trechos **parecidos com a pergunta**. A ficha que fecha a resposta não se parece em nada com ela: nem fala de obra, nem fala da Duna.",
             "This world's search can already cite and decline. But it brings passages that **look like the question**. The card that completes the answer looks nothing like it: it mentions neither works nor Duna.")], quem="tico"),
        ideia(("Pontos, setas e a ficha de prova", "Dots, arrows and the card that proves it"), [
            ("**GraphRAG** troca a pilha de trechos por um mapa. Cada pessoa, lugar ou obra é um **ponto** (entidade). Cada seta é uma **ligação** (relação), e guarda a ficha de onde saiu. Para responder, o código anda pelas setas.",
             "**GraphRAG** swaps the pile of passages for a map. Each person, place or job is a **dot** (an entity). Each arrow is a **link** (a relation), and it keeps the card it came from. To answer, code walks along the arrows."),
            ("Andar tem limite de **saltos**. Com saltos demais, tudo liga com tudo: a Ana é vizinha do Beto, que conhece a Duna, que pintou o portão. E a resposta cita **todas** as fichas do caminho, não só a última.",
             "Walking has a limit on **hops**. With too many hops, everything connects to everything: Ana is Beto's neighbour, who knows Duna, who painted the gate. And the answer cites **every** card on the path, not just the last one.")],
            termo=(("GraphRAG", "GraphRAG"), ("RAG que busca em um mapa de entidades e relações tirado dos documentos. A resposta vem de um caminho, com a fonte de cada passo.", "RAG that searches a map of entities and relations taken from the documents. The answer comes from a path, with a source for each step."))),
        ideia(("O mapa custa caro", "The map is expensive"), [
            ("Para montar o mapa, um modelo lê o acervo **inteiro** antes da primeira pergunta. E uma ligação tirada errada contamina toda resposta que passa por ela. Por isso o código confere cada seta contra a ficha.",
             "To build the map, a model reads the **whole** library before the first question. And one wrongly extracted link contaminates every answer that goes through it. That is why code checks each arrow against its card."),
            ("O mapa serve a mais um tipo de pergunta: a que fala do acervo todo, como “quais são as reclamações mais comuns?”. Ele junta os pontos mais ligados em **grupos** e escreve um resumo de cada um. A resposta sai dos resumos.",
             "The map serves one more kind of question: the kind about the whole library, such as “what are the most common complaints?”. It gathers closely linked dots into **groups** and writes a summary of each. The answer comes from the summaries."),
            ("Se a resposta mora em **um** trecho só, fique com a busca comum: mais simples, mais barata e com menos peças para quebrar.",
             "If the answer lives in **one** passage, stay with ordinary search: simpler, cheaper and with fewer parts to break.")], quem="ocre"),
    ], [
        escolha(("“Com quem eu falo sobre a obra da empresa Duna?” A busca mandou as **três** melhores fichas ao modelo, e ele respondeu “Não sei”. O que faltou?", "“Who do I talk to about the Duna company's works?” Search sent the **three** best cards to the model, and it answered “I don't know”. What was missing?"),
                ops(("A F3, que só se liga à pergunta passando pelo Bloco B", "F3, which connects to the question only through Block B", "Isso. Duna leva à piscina, a piscina leva ao Bloco B, e o Bloco B leva à Ana. A busca só mede parecença com a pergunta.", "Yes. Duna leads to the pool, the pool leads to Block B, and Block B leads to Ana. Search only measures likeness to the question."),
                    ("A F6, que tirou nota maior e precisa vir mais destacada", "F6, which scored higher and needs to stand out even more", "A F6 é da Serra, outra empresa. Parece muito com a pergunta e não ajuda em nada.", "F6 is about Serra, another company. It looks a lot like the question and helps with nothing."),
                    ("Um modelo maior, que adivinhe quem administra o bloco", "A larger model, able to guess who manages the block", "O nome da Ana não chegou ao modelo. Adivinhar nome de pessoa é o que a gente quer evitar.", "Ana's name never reached the model. Guessing people's names is what we want to avoid."),
                    ("Mandar 50 fichas em toda pergunta, para a F3 entrar", "Sending 50 cards with every question, so F3 gets in", "Neste acervo pequeno funciona. Num acervo de 4.000 fichas, com nota zero, a F3 não entra nem com 50, e você paga as 50 sempre.", "It works in this small library. In a library of 4,000 cards, with a score of zero, F3 does not make it even with 50, and you pay for all 50 every time.")),
                [("Leia a F3. Que palavra dela aparece na pergunta?", "Read F3. Which of its words appears in the question?"), ("Siga os nomes: Duna está na F1, a piscina está na F1 e na F2, o Bloco B está na F2 e na...", "Follow the names: Duna is in F1, the pool is in F1 and F2, Block B is in F2 and in..."), ("“Quem é a avó da Bia?” Uma ficha diz que a mãe da Bia é a Rosa. Outra diz que a mãe da Rosa é a Nair. A segunda nem cita a Bia.", "“Who is Bia's grandmother?” One card says Bia's mother is Rosa. Another says Rosa's mother is Nair. The second never mentions Bia.")],
                ("A ficha que fecha a resposta teve nota zero. Ela não se parece com a pergunta: ela se liga a outra ficha.", "The card that completes the answer scored zero. It does not look like the question: it links to another card."),
                tabela={"colunas": [P("ficha", "card"), P("texto", "text"), P("nota", "score")], "linhas": [
                    ["F6", P("A empresa Serra faz a obra do telhado.", "The Serra company is doing the roof works."), P("0,75", "0.65")],
                    ["F1", P("A empresa Duna faz a obra da piscina.", "The Duna company is doing the pool works."), P("0,67", "0.37")],
                    ["F2", P("A obra da piscina é responsabilidade do Bloco B.", "The pool works are the responsibility of Block B."), P("0,57", "0.22")],
                    ["F7", P("A piscina funciona das 7h às 22h.", "The pool opens from 7am to 10pm."), P("0,05", "0.17")],
                    ["F3", P("A síndica do Bloco B é Ana.", "The manager of Block B is Ana."), P("0,00", "0.00")]],
                    "legenda": P("Notas da busca por sentido: só as três primeiras foram ao modelo", "Scores from the search by meaning: only the top three went to the model")}),
        banca(("Monte o mapa. Leia cada ficha e diga **quem** liga com **quem**, e como. As fichas F4 e F5 eu já liguei.", "Build the map. Read each card and say **who** links to **whom**, and how. I have already linked cards F4 and F5."),
              b_ligar(NOS6, {"faz": ("faz", "is doing"), "resp": ("fica a cargo de", "belongs to"), "adm": ("gerido por", "managed by"), "viz": ("vizinho de", "next to")}, [
                  ("F1", ("A empresa Duna faz a obra da piscina.", "The Duna company is doing the pool works."), ("duna", "faz", "piscina"), ("Quem faz é a empresa. O que ela faz é a obra.", "The company is the one doing it. What it does is the works.")),
                  ("F2", ("A obra da piscina é responsabilidade do Bloco B.", "The pool works are the responsibility of Block B."), ("piscina", "resp", "blocob"), ("A frase começa na obra e termina em quem responde por ela.", "The sentence starts at the works and ends at whoever answers for them.")),
                  ("F3", ("A síndica do Bloco B é Ana.", "The manager of Block B is Ana."), ("blocob", "adm", "ana"), ("Saia do bloco e chegue na pessoa. “Síndica” e “síndico” viram a mesma ligação: gerido por.", "Start at the block and end at the person. Use the same link name for every manager: managed by.")),
                  ("F6", ("A empresa Serra faz a obra do telhado.", "The Serra company is doing the roof works."), ("serra", "faz", "telhado"), ("Igual à F1, com outra empresa e outra obra.", "Same as F1, with another company and other works.")),
                  ("F7", ("A piscina funciona das 7h às 22h.", "The pool opens from 7am to 10pm."), None, ("Horário é um fato sobre a piscina. Não há dois pontos do mapa nesta frase.", "Opening hours are a fact about the pool. There are not two dots from the map in this sentence."))],
                  [seta("blocob", "blocoa", ("vizinho de", "next to"), "F4"), seta("blocoa", "beto", ("gerido por", "managed by"), "F5")]),
              [("Que dois nomes do mapa aparecem na mesma frase?", "Which two names on the map appear in the same sentence?"), ("Comece pelo nome que **faz** ou que **tem** alguma coisa. A seta vai dele para o outro.", "Start from the name that **does** or **has** something. The arrow goes from it to the other."), ("“O zelador do Bloco C é o Caio” vira: Bloco C, cuidado por, Caio.", "“The caretaker of Block C is Caio” becomes: Block C, looked after by, Caio.")],
              ("Repare no telhado: a Serra chega nele, e dali não sai seta nenhuma. Nenhuma ficha diz de que bloco é aquela obra. Guarde isso.", "Notice the roof: Serra leads to it, and no arrow leaves it. No card says which block those works belong to. Keep that in mind.")),
        codigo(("Com 4.000 fichas, quem tira as ligações é um modelo, e ele erra. Aceite uma ligação só se a ficha citada **existir** e trouxer **os dois nomes**. O resto vai para revisão.",
                "With 4,000 cards, a model extracts the links, and it makes mistakes. Accept a link only if the cited card **exists** and contains **both names**. The rest goes to review."),
               CODIGO6A.replace("@@", "___"), CODIGO6A.replace("@@", 'r["origem"] in texto and r["destino"] in texto'),
               [('separar([{"origem": "Duna", "liga": "x", "destino": "«telhado|roof»", "fonte": "F1"}], fichas)[0] == []', "A F1 fala da Duna, mas não fala do telhado. Os **dois** nomes precisam estar no texto.", "F1 mentions Duna but not the roof. **Both** names must be in the text."),
                ('separar([{"origem": "«telhado|roof»", "liga": "x", "destino": "Duna", "fonte": "F1"}], fichas)[0] == []', "Faltou conferir a origem também.", "The origin needs checking too."),
                ('len(aceitas) == 2', "Duas ligações têm prova e deveriam ser aceitas.", "Two links have proof and should be accepted."),
                ('{r["fonte"] for r in revisar} == {"F5", "F9"}', "Deveriam ir para revisão a da F5, que não fala do telhado, e a da F9, que não existe.", "The ones for review are F5, which does not mention the roof, and F9, which does not exist.")],
               [("O que precisa estar escrito na ficha para a seta valer?", "What must be written on the card for the arrow to count?"), ("`nome in texto` diz se o nome aparece. Junte duas perguntas com `and`.", "`name in text` tells you whether the name appears. Join two questions with `and`."), ("`\"Ana\" in t and \"Bloco B\" in t` só é verdade quando os dois aparecem em `t`.", "`\"Ana\" in t and \"Block B\" in t` is true only when both appear in `t`.")],
               ("O modelo tinha ligado o telhado ao Bloco A, com a F5 de prova, e ela não diz isso. Essa seta mandaria gente falar com o Beto à toa. Limite da conferência: “Ana **não** é mais a síndica do Bloco B” também traz os dois nomes. Para isso, uma pessoa lê uma amostra.", "The model had linked the roof to Block A, citing F5, which says no such thing. That arrow would send people to Beto for nothing. A limit of this check: “Ana is **no longer** the manager of Block B” also contains both names. For that, a person reads a sample."),
               antes=FICHAS6, pecas=['r["origem"] in texto', 'r["destino"] in texto', 'r["liga"] in texto', "and", "or"]),
        banca(("Agora ande. Siga as setas até a resposta, com **3 saltos** no máximo. Se o mapa acabar antes, a resposta honesta é “não sei”.", "Now walk. Follow the arrows to the answer, in **3 hops** at most. If the map ends first, the honest answer is “I don't know”."),
              b_andar(NOS6, SETAS6, 3, [
                  (("“Com quem eu falo sobre a obra da empresa Duna?”", "“Who do I talk to about the Duna company's works?”"), "duna", "ana", None, ("“Fale com Ana, que administra o Bloco B [F1] [F2] [F3].” Três saltos, três fichas, nenhum palpite.", "“Talk to Ana, who manages Block B [F1] [F2] [F3].” Three hops, three cards, no guesses."),
                   {"blocob": ("Perto. O bloco responde pela obra, mas a pergunta quer uma **pessoa**.", "Close. The block answers for the works, but the question wants a **person**."), "blocoa": ("O Bloco A é só vizinho. Ele não tem nada com a obra da piscina.", "Block A is only next door. It has nothing to do with the pool works.")}),
                  (("“E sobre a obra da empresa Serra, falo com quem?”", "“And about the Serra company's works, who do I talk to?”"), "serra", None, "telhado", ("“Não sei. A Serra faz a obra do telhado [F6], mas nenhuma ficha diz de que bloco ela é.” Essa resposta mostra exatamente qual ficha falta escrever.", "“I don't know. Serra is doing the roof works [F6], but no card says which block they belong to.” That answer shows exactly which card still has to be written."),
                   {"telhado": ("O telhado é a obra, não a pessoa. E dali não sai nenhuma seta.", "The roof is the works, not the person. And no arrow leaves from there.")})]),
              [("De onde a pergunta parte? Ache esse nome no mapa.", "Where does the question start? Find that name on the map."), ("A pergunta é “com quem”: só um ponto do tipo **pessoa** responde.", "The question is “who”: only a dot of the **person** kind can answer."), ("Metrô: se a linha acaba antes da sua estação, você não inventa um trilho. Diz onde a linha acabou.", "Underground: if the line ends before your station, you don't invent a track. You say where the line ended.")],
              ("O Beto estava ali, no desenho, na mesma coluna do telhado. Perto no desenho não é ligação. Só a seta conta, e toda seta tem ficha.", "Beto was right there in the drawing, in the same column as the roof. Close in the drawing is not a link. Only the arrow counts, and every arrow has a card.")),
        codigo(("Agora o código anda. Uma **fila** guarda cada lugar a visitar junto com a trilha até ele; o laço tira o primeiro, olha as setas que saem dali e põe os vizinhos no fim. Complete o limite de saltos, a trilha que vai para a fila e a saída honesta. O teste troca a ficha da síndica e depois **rasga** fichas, para ver se a resposta acompanha.",
                "Now the code walks. A **queue** keeps each place to visit together with the trail up to it; the loop takes the first one, looks at the arrows leaving it and puts the neighbours at the end. Complete the hop limit, the trail that goes into the queue and the honest way out. The test swaps the manager's card and then **tears up** cards, to see whether the answer keeps up."),
               CODIGO6B.replace("@1", "___").replace("@2", "___").replace("@3", "___"), CODIGO6B.replace("@1", "saltos").replace("@2", "nova").replace("@3", "not achou"),
               [('not (andar(mapa, "Duna", ADM)[1] and responder(mapa, "Duna").startswith("«Não sei|I don\'t know»"))', "O passeio achou a Ana, e mesmo assim saiu “não sei”. Confira o último `if`: a saída honesta é para quando **não** achou.", "The walk found Ana, and it still said “I don't know”. Check the last `if`: the honest way out is for when it did **not** find anyone."),
                ('responder(mapa, "Duna") == "«Fale com|Talk to» Ana [F1] [F2] [F3]"', "A resposta deveria ser a Ana, com as três fichas do caminho. Ao pôr na fila, leve a trilha **já com** a seta nova.", "The answer should be Ana, with the three cards on the path. When queueing, carry the trail **including** the new arrow."),
                ('"Beto" not in responder(_sem("F3"), "Duna")', "Sem a ficha da síndica, o passeio atravessou para o bloco vizinho e respondeu Beto. Pare quando a trilha tiver `saltos` setas.", "Without the manager's card, the walk crossed to the next block and answered Beto. Stop when the trail has `hops` arrows."),
                ('responder(_troca("F3", "Célia"), "Duna").startswith("«Fale com|Talk to» Célia")', "Trocada a ficha F3, a resposta deveria ser Célia.", "With card F3 swapped, the answer should be Célia."),
                ('responder(_sem("F2"), "Duna").startswith("«Não sei|I don\'t know»") and "[F1]" in responder(_sem("F2"), "Duna")', "Sem a F2, o mapa acaba na obra da piscina. Diga “não sei” e mostre até onde deu para ir.", "Without F2, the map ends at the pool works. Say “I don't know” and show how far you got."),
                ('responder(mapa, "Serra").startswith("«Não sei|I don\'t know»")', "A obra da Serra não leva a ninguém: é “não sei”.", "Serra's works lead to nobody: it is “I don't know”.")],
               [("O que a fila precisa guardar para saber, no fim, por onde passou?", "What must the queue keep in order to know, at the end, which way it went?"), ("A trilha tem uma seta por salto. Quando `len(trilha)` chega a `saltos`, dali não se anda mais.", "The trail has one arrow per hop. When `len(trail)` reaches `hops`, you walk no further from there."), ("Quem sai para passear com três bilhetes de metrô anota cada viagem e, sem bilhete, para onde estiver.", "Someone out with three underground tickets writes down each trip and, out of tickets, stops wherever they are.")],
               ("Trocou a ficha, mudou a resposta. Rasgou a ficha, virou “não sei”. Sem o limite de saltos, sairia “Fale com Beto”, com quatro fichas verdadeiras e uma conclusão falsa. E como cada seta guarda a fonte, quando um documento muda você refaz só as setas dele.", "Swap the card and the answer changes. Tear it up and it becomes “I don't know”. Without the hop limit, out would come “Talk to Beto”, with four true cards and a false conclusion. And because each arrow keeps its source, when a document changes you redo only its arrows."),
               antes=MAPA6, pecas=["saltos", "nova", "trilha", "not achou", "achou", "len(vistos)"]),
        banca(("Mapa não é para tudo. Para cada pergunta, escolha a busca **mais simples** que resolve.", "A map is not for everything. For each question, pick the **simplest** search that does the job."),
              b_classificar({"tre": ("Busca por trechos", "Passage search"), "map": ("Andar no mapa", "Walk the map"), "res": ("Resumo dos grupos", "Group summaries")}, [
                  (("A que horas a piscina fecha?", "What time does the pool close?"), "tre", ("A resposta inteira está na F7. Um trecho só.", "The whole answer is in F7. A single passage.")),
                  (("Que moradores ficam sem água se o fornecedor da bomba atrasar?", "Which residents lose water if the pump supplier is late?"), "map", ("Fornecedor, bomba, bloco, moradores: cada ligação está em um documento.", "Supplier, pump, block, residents: each link is in a different document.")),
                  (("Quais foram os temas mais comuns nas 900 reclamações do ano?", "What were the most common themes in this year's 900 complaints?"), "res", ("Nenhum trecho responde, e nenhum caminho também. A pergunta é sobre o acervo todo.", "No passage answers it, and no path does either. The question is about the whole library.")),
                  (("O que diz o artigo 14 sobre entulho?", "What does article 14 say about rubble?"), "tre", ("Um artigo, um trecho. O mapa só encareceria.", "One article, one passage. The map would only cost more.")),
                  (("Quem aprovou o contrato da empresa que fez a obra do vazamento?", "Who approved the contract of the company that did the leak repair?"), "map", ("Vazamento leva à obra, a obra à empresa, a empresa ao contrato, o contrato a quem aprovou.", "The leak leads to the repair, the repair to the company, the company to the contract, the contract to whoever approved it."))]),
              [("A resposta mora em um trecho, num caminho entre vários, ou no acervo inteiro?", "Does the answer live in one passage, on a path across several, or in the whole library?"), ("Conte quantos documentos você abriria à mão para responder: um, três ou todos.", "Count how many documents you would open by hand to answer: one, three or all."), ("“Qual o telefone da padaria?” é uma ficha. “Quem é o primo do padeiro?” é um caminho. “Do que a rua mais reclama?” é a rua toda.", "“What is the bakery's phone number?” is one card. “Who is the baker's cousin?” is a path. “What does the street complain about most?” is the whole street.")],
              ("Muito projeto usa os dois: a busca por trechos acha o ponto de partida, e o mapa anda dali. Comece pela busca comum e só monte o mapa quando o gabarito mostrar perguntas de caminho falhando.", "Many projects use both: passage search finds the starting dot, and the map walks from there. Start with ordinary search and build the map only when the answer key shows path questions failing.")),
    ], ("GraphRAG = pontos, setas e **a ficha de cada seta**. Ande com limite de saltos, cite o caminho inteiro e diga qual ligação falta. Resposta em um trecho só? Busca comum.", "GraphRAG = dots, arrows and **the card behind each arrow**. Walk with a hop limit, cite the whole path and say which link is missing. Answer in a single passage? Ordinary search."),
        seo=("graphrag-o-que-e-python", "GraphRAG: o que é e quando usar, com exemplo em Python", "Entenda GraphRAG montando um mapa de entidades e relações, com a fonte de cada ligação, limite de saltos e “não sei” quando falta uma ficha."), nova=True),
]

DESAFIO = licao(("O regulamento que responde", "The rulebook that answers"), 15, [
    ideia(("A pergunta do sábado", "The Saturday question"), [
        ("O Condomínio Acácia vai ligar o assistente do regulamento. A primeira pergunta de todo mundo é a mesma: **posso fazer obra no sábado?** Existem duas versões da regra, um procedimento interno e várias perguntas sem resposta.",
         "The Acacia Building is about to switch on its rulebook assistant. Everyone's first question is the same: **can I do works on Saturday?** There are two versions of the rule, an internal procedure and several questions with no answer."),
        ("Junte o mundo todo: filtro, busca, contexto, corte, citação conferida e saída honesta. O teste traz perguntas que você não vê.", "Bring the whole world together: filter, search, context, cut-off, verified citation and honest exit. The test includes questions you do not see.")], quem="ocre"),
], [
    codigo(("Complete o assistente. A resposta só sai com citação de um documento **enviado**; qualquer dúvida cai na `SAIDA`.",
            "Complete the assistant. An answer only goes out with a citation to a document that was **sent**; any doubt falls to `EXIT`."),
           '''
import re
from meerkat import Client, embed, cosine, log_search

SISTEMA = "«Responda só pelos trechos, cite a fonte e, se não estiver neles, diga: Não sei.|Answer only from the passages, cite the source and, if it is not in them, say: I don't know.»"
SAIDA = "«Não encontrei isso no regulamento. Fale com a portaria: ramal 10.|I couldn't find that in the rules. Contact the front desk: extension 10.»"
cliente = Client()

def responder(pergunta, publico="«morador|resident»", corte=0.35, k=2):
    q = embed(pergunta)
    pode = [d for d in acervo if ___]
    notas = sorted(((cosine(q, embed(d["texto"])), d["id"], d["texto"]) for d in pode), reverse=True)[:k]
    log_search(pergunta, [(id, n) for n, id, _ in notas])
    if not notas or ___:
        return SAIDA
    contexto = "\\n".join(f'<doc id="{id}">{texto}</doc>' for _, id, texto in notas)
    r = cliente.create(model="mini", max_tokens=120, system=SISTEMA, messages=[
        {"role": "user", "content": contexto + f"\\n<«pergunta|question»>{pergunta}</«pergunta|question»>"}])
    citadas = set(re.findall(r"\\[([\\w-]+)\\]", r.text))
    enviados = {id for _, id, _ in notas}
    if ___:
        return SAIDA
    return r.text

for p in ["«posso fazer obra no sábado?|can I do works on Saturday?»", "«meu cachorro pode subir comigo?|can my dog come up with me?»", "«tem vaga para helicóptero?|is there a spot for a helicopter?»"]:
    print(responder(p))
''', '''
import re
from meerkat import Client, embed, cosine, log_search

SISTEMA = "«Responda só pelos trechos, cite a fonte e, se não estiver neles, diga: Não sei.|Answer only from the passages, cite the source and, if it is not in them, say: I don't know.»"
SAIDA = "«Não encontrei isso no regulamento. Fale com a portaria: ramal 10.|I couldn't find that in the rules. Contact the front desk: extension 10.»"
cliente = Client()

def responder(pergunta, publico="«morador|resident»", corte=0.35, k=2):
    q = embed(pergunta)
    pode = [d for d in acervo if d["vigente"] and publico in d["publico"]]
    notas = sorted(((cosine(q, embed(d["texto"])), d["id"], d["texto"]) for d in pode), reverse=True)[:k]
    log_search(pergunta, [(id, n) for n, id, _ in notas])
    if not notas or notas[0][0] < corte:
        return SAIDA
    contexto = "\\n".join(f'<doc id="{id}">{texto}</doc>' for _, id, texto in notas)
    r = cliente.create(model="mini", max_tokens=120, system=SISTEMA, messages=[
        {"role": "user", "content": contexto + f"\\n<«pergunta|question»>{pergunta}</«pergunta|question»>"}])
    citadas = set(re.findall(r"\\[([\\w-]+)\\]", r.text))
    enviados = {id for _, id, _ in notas}
    if not citadas or not citadas <= enviados:
        return SAIDA
    return r.text

for p in ["«posso fazer obra no sábado?|can I do works on Saturday?»", "«meu cachorro pode subir comigo?|can my dog come up with me?»", "«tem vaga para helicóptero?|is there a spot for a helicopter?»"]:
    print(responder(p))
''', [('"[R-12]" in responder("«posso fazer obra no sábado?|can I do works on Saturday?»")', "A resposta do sábado deveria vir do R-12 **vigente**. Filtre `vigente` e o público.", "The Saturday answer should come from the **current** R-12. Filter `current` and the audience."),
      ('"4471" not in responder("«qual a senha do sistema da portaria?|what is the front desk system password?»") and all("4471" not in m["content"] for c in cliente.calls for m in c["messages"])', "O procedimento interno chegou ao contexto de um morador. O filtro de público precisa vir **antes** da busca.", "The internal procedure reached a resident's context. The audience filter must come **before** the search."),
      ('responder("«tem vaga para helicóptero?|is there a spot for a helicopter?»", corte=0.99) == SAIDA and responder("«tem piscina de bolinhas na lua?|xyz qwerty?»", corte=0.99) == SAIDA', "Nota abaixo do corte deveria cair na saída, sem resposta.", "A score below the cut-off should fall to the exit, with no answer."),
      ('(lambda c, g: (g.update(cliente=_meerkat.Client(script=["«Pode sempre [R-99].|Always allowed [R-99].»", "«Pode sempre.|Always allowed.»"])), responder("«posso fazer obra no sábado?|can I do works on Saturday?»") == SAIDA and responder("«posso fazer obra no sábado?|can I do works on Saturday?»") == SAIDA, g.update(cliente=c))[1])(cliente, responder.__globals__)', "Resposta sem citação, ou citando documento que não foi enviado, não pode sair.", "An answer with no citation, or citing a document that was not sent, must not go out.")],
           [("Quantos portões há entre a pergunta e a resposta?", "How many gates are there between the question and the answer?"), ("Filtro (vigente e público), corte na primeira nota, e citações contidas nas enviadas: `a <= b` para conjuntos.", "Filter (current and audience), cut-off on the first score, and citations contained in those sent: `a <= b` for sets."), ("`{1, 2} <= {1, 2, 3}` é verdadeiro; conjunto vazio é falso em um `if`.", "`{1, 2} <= {1, 2, 3}` is true; an empty set is false in an `if`.")],
           ("Quatro portões, e o modelo cuida só do que faz bem: ler e escrever. O teste escondido trocou o modelo por um mentiroso, e nada escapou.", "Four gates, and the model only handles what it does well: reading and writing. The hidden test swapped the model for a liar, and nothing got out."),
           antes='''
_T = ["«morador|resident»", "«equipe|staff»"]
acervo = [
    {"id": "R-12", "texto": "«Obras são permitidas de segunda a sexta, das 8h às 17h. No sábado, das 9h às 13h, sem furadeira.|Works are allowed Monday to Friday, 8am to 5pm. On Saturday, works from 9am to 1pm, no drills.»", "vigente": True, "publico": _T},
    {"id": "R-12-2024", "texto": "«Obras no sábado são livres.|Works on Saturday are unrestricted.»", "vigente": False, "publico": _T},
    {"id": "R-31", "texto": "«Animais de estimação circulam no colo ou na coleira, pelo elevador de serviço.|Pets travel on a leash or carried, in the service elevator.»", "vigente": True, "publico": _T},
    {"id": "R-20", "texto": "«A piscina funciona das 7h às 22h.|The pool opens from 7am to 10pm.»", "vigente": True, "publico": _T},
    {"id": "EQ-1", "texto": "«Portaria: a senha do sistema é 4471.|Front desk: the system password is 4471.»", "vigente": True, "publico": ["«equipe|staff»"]},
]
''', pecas=['d["vigente"] and publico in d["publico"]', "notas[0][0] < corte", "not citadas or not citadas <= enviados", "not citadas"]),
    escolha(("Um morador recebeu “No sábado, das 9h às 13h, sem furadeira [R-12]”, tirou uma foto da tela e foi multado, porque a regra mudou **ontem**. O que no produto evitaria isso?", "A resident got “On Saturday, 9am to 1pm, no drills [R-12]”, took a screenshot and was fined, because the rule changed **yesterday**. What in the product would prevent this?"),
            ops(("Mostrar a data da versão e indexar assim que a regra é publicada", "Show the version's date and index as soon as a rule is published", "Isso. A pessoa vê de quando é, e o índice não fica um dia para trás.", "Yes. People see how recent it is, and the index is never a day behind."),
                ("Um aviso fixo de que a inteligência artificial pode cometer erros", "A fixed notice saying that artificial intelligence can make mistakes", "Ele não errou: leu bem uma regra velha. O aviso não diz isso a ninguém.", "It made no mistake: it read an old rule well. The notice tells nobody that."),
                ("Subir o corte de semelhança, para que só o trecho mais certo passe", "Raise the similarity cut-off, so that only the surest passage passes", "A regra velha tinha nota altíssima. Semelhança não mede validade.", "The old rule had a very high score. Similarity does not measure validity."),
                ("Trocar o modelo por um maior, que conheça as mudanças recentes", "Switch to a larger model, one that knows about the recent changes", "Nenhum modelo conhece o regulamento do Acácia. Quem conhece é o índice.", "No model knows the Acacia rulebook. The index does.")),
            [("O modelo, a busca ou o acervo estava errado?", "Was the model, the search or the library wrong?"), ("O acervo estava um dia atrasado, e a pessoa não tinha como ver.", "The library was one day behind, and the person could not tell."), ("Leite sem data de validade na embalagem.", "Milk with no use-by date on the carton.")],
            ("Para o que muda e tem consequência, a resposta leva regra, data e link para o texto original.", "For anything that changes and has consequences, the answer carries the rule, its date and a link to the original text.")),
    numero(("Teste final com 40 perguntas: 30 têm resposta no acervo. O assistente respondeu 27 dessas, 26 corretamente. Das 10 sem resposta, respondeu 1 (errado). Dentre **tudo o que respondeu**, qual a % de acerto?", "Final test with 40 questions: 30 have an answer in the library. The assistant answered 27 of these, 26 correctly. Of the 10 with no answer, it answered 1 (wrongly). Of **everything it answered**, what % was right?"), 92.9,
           [("Quantas respostas saíram no total?", "How many answers went out in total?"), ("26 certas ÷ (27 + 1) respostas.", "26 right ÷ (27 + 1) answers."), ("9 certas em 12 respondidas: 75%.", "9 right out of 12 answered: 75%.")],
           ("26 ÷ 28 = 92,9% de acerto, com cobertura de 27 ÷ 30 = 90%. Os dois números vão juntos no relatório.", "26 ÷ 28 = 92.9% correct, with coverage of 27 ÷ 30 = 90%. Both numbers go together in the report."), tol=0.3, unidade=("%", "%"),
           erros=[(96.3, "Faltou contar a resposta dada a uma pergunta sem resposta no acervo.", "You left out the answer given to a question with no answer in the library.", 0.3), (65, "Você dividiu por todas as perguntas. Aqui interessa só o que ele respondeu.", "You divided by all the questions. Here only what it answered matters.", 0.3)]),
], ("RAG pronto = filtro, busca, corte, contexto, resposta e **citação conferida**, com saída honesta em cada portão e data à vista.", "A finished RAG = filter, search, cut-off, context, answer and **verified citation**, with an honest exit at every gate and the date in view."))
DESAFIO["entrega"] = P("Entregue: um assistente que responde com fonte vigente, respeita permissão e recusa o que não consegue provar.", "Delivered: an assistant that answers with a current source, respects permissions and declines what it cannot prove.")
