"""Mundo 02 · Call: anatomia da chamada, tokens e custo, chaves, erros e novas tentativas, latência."""
from base import P, b_classificar, b_orcamento, b_ordenar, banca, codigo, escolha, glossario, ideia, licao, numero, ops

glossario({"avaliacoes": "reviews", "com_cache": "with_cache", "sem_cache": "no_cache", "em_fila": "queued", "em_grupos": "grouped", "grupos": "groups", "lidos_do_cache": "from_cache", "maximo": "max_attempts", "novos": "fresh", "resumos": "summaries", "tempos": "timings", "teto": "ceiling", "chamada": "call_info", "orcamento": "budget", "gasto": "spent", "robusta": "robust_call", "uso": "usage", "cobranca": "charge", "conversas": "chats", "completa": "complete",
           "segura": "safe", "chamadas": "calls", "resumo": "summary", "partes": "parts", "resumir": "summarise", "pior_caso": "worst_case", "saldo": "balance", "recusados": "refused"})

MUNDO = {"numero": "02", "nome": "Call", "lugar": "m02", "ato": 1,
         "titulo": P("A chamada que não estoura", "The call that doesn't blow up"),
         "abertura": P("Toda conversa com um modelo é uma chamada pela rede: tem formato, preço, limite e hora para falhar. Quem ignora isso descobre na fatura ou às três da manhã.",
                       "Every conversation with a model is a network call: it has a format, a price, a limit and moments when it fails. Those who ignore this find out from the bill, or at three in the morning."),
         "competencia": P("Fazer chamadas de API com limites, estimar custo por tokens, proteger chaves e tratar cada tipo de erro como ele pede",
                          "Make API calls with limits, estimate cost from tokens, protect keys and treat each kind of error the way it needs")}

LICOES = [
    licao(("Anatomia de uma chamada", "Anatomy of a call"), 5, [
        ideia(("O que vai, o que volta", "What goes, what comes back"), [
            ("Vai: o **modelo** escolhido, a **instrução de sistema**, a lista de **mensagens** e um teto de saída, `max_tokens`. Volta: o texto, o **uso** em tokens e o **motivo da parada**.",
             "Going out: the chosen **model**, the **system prompt**, the list of **messages** and an output ceiling, `max_tokens`. Coming back: the text, the **usage** in tokens and the **stop reason**."),
            ("Quase todo iniciante lê só o texto. Quem é do ramo olha o motivo da parada **antes** do texto.", "Almost every beginner reads only the text. Professionals look at the stop reason **before** the text.")],
            tabela={"colunas": ["stop_reason", P("significa", "means"), P("o que fazer", "what to do")], "linhas": [
                ["end_turn", P("terminou de falar", "finished speaking"), P("usar a resposta", "use the answer")],
                ["max_tokens", P("bateu no teto, foi cortada", "hit the ceiling, was cut off"), P("não confiar: está pela metade", "do not trust it: it is half done")],
                ["tool_use", P("pediu uma ferramenta", "asked for a tool"), P("executar e devolver o resultado", "run it and return the result")],
                ["refusal", P("recusou por segurança", "refused for safety reasons"), P("não repetir igual; mostrar uma saída honesta", "do not repeat it unchanged; show an honest exit")],
                [P("janela cheia", "window full"), P("acabou o espaço do contexto", "ran out of context space"), P("encurtar a entrada e refazer", "shorten the input and redo it")]],
                "legenda": P("Por que o modelo parou (os nomes mudam um pouco entre fornecedores)", "Why the model stopped (names vary a little between vendors)")}),
        ideia(("A resposta cortada", "The cut-off answer"), [
            ("Pus `max_tokens=20` para economizar. O assistente respondeu “A obra é permitida no sábado” e parou. O resto era “das 9h às 13h”. A frase cortada **parecia** completa!",
             "I set `max_tokens=20` to save money. The assistant answered “Works are allowed on Saturday” and stopped. The rest was “from 9am to 1pm”. The cut sentence **looked** complete!"),
            ("O teto não ensina o modelo a ser breve. Ele só corta a frase no meio. Quer resposta curta? Peça resposta curta, e deixe o teto como cinto de segurança.",
             "The ceiling does not teach the model to be brief. It just cuts the sentence in the middle. Want a short answer? Ask for one, and keep the ceiling as a seat belt.")], quem="tico"),
    ], [
        escolha(("Uma resposta em JSON chegou com `stop_reason` igual a `max_tokens`. O que o seu código deve fazer?", "A JSON answer arrived with `stop_reason` equal to `max_tokens`. What should your code do?"),
                ops(("Tratar como incompleta e refazer com um teto maior", "Treat it as incomplete and redo it with a higher ceiling", "Isso. O JSON foi cortado; nada nele é confiável, nem os campos que parecem inteiros.", "Yes. The JSON was cut; nothing in it is reliable, not even the fields that look whole."),
                    ("Fechar as chaves que faltam no fim e seguir em frente", "Add the missing closing braces at the end and carry on", "Fica válido na forma e errado no conteúdo: faltam campos que ninguém vai notar.", "It becomes valid in form and wrong in content: missing fields that nobody will notice."),
                    ("Usar os campos que chegaram e deixar os outros vazios", "Use the fields that arrived and leave the others blank", "O último campo pode estar pela metade, como 1 em vez de 150.", "The last field may be half there, like 1 instead of 150."),
                    ("Repetir a mesma chamada até ela terminar normalmente", "Repeat the same call until it finishes normally", "Com o mesmo teto, a resposta tende a ser cortada de novo, e você paga cada vez.", "With the same ceiling the answer will tend to be cut again, and you pay every time.")),
                [("O modelo terminou de falar ou alguém tirou o microfone dele?", "Did the model finish speaking, or did someone take the microphone away?"), ("`max_tokens` quer dizer corte. Repetir igual costuma cortar igual.", "`max_tokens` means it was cut. Repeating it unchanged usually cuts it unchanged."), ("Um fax que parou na página 2 de 3 não se completa com imaginação: pede-se de novo com papel suficiente.", "A fax that stopped at page 2 of 3 is not completed by imagination: you ask again with enough paper.")],
                ("Motivo de parada primeiro, texto depois. É uma linha de código que evita um tipo inteiro de erro silencioso.", "Stop reason first, text second. One line of code prevents a whole class of silent error.")),
        codigo(("Escreva a função que só devolve texto **completo**. Se a resposta veio cortada, dobre o teto e tente de novo, no máximo até 800.",
                "Write the function that only returns **complete** text. If the answer was cut, double the ceiling and try again, up to 800 at most."),
               '''
from meerkat import Client

LONGA = "«Obras: de segunda a sexta, das 8h às 17h; sábado, das 9h às 13h; domingo e feriado, proibidas. Avise a portaria dois dias antes e proteja o elevador.|Works: Monday to Friday, 8am to 5pm; Saturday, 9am to 1pm; Sundays and holidays, forbidden. Tell the front desk two days ahead and protect the lift.»"
cliente = Client(script=[LONGA] * 6)

def completa(pergunta, teto=20):
    while teto <= 800:
        r = cliente.create(model="mini", max_tokens=teto, messages=[{"role": "user", "content": pergunta}])
        if r.stop_reason ___ "max_tokens":
            return r.text
        teto = ___
    raise RuntimeError("«resposta longa demais|answer too long»")

print(completa("«Quais são as regras de obra?|What are the rules for works?»"))
''', '''
from meerkat import Client

LONGA = "«Obras: de segunda a sexta, das 8h às 17h; sábado, das 9h às 13h; domingo e feriado, proibidas. Avise a portaria dois dias antes e proteja o elevador.|Works: Monday to Friday, 8am to 5pm; Saturday, 9am to 1pm; Sundays and holidays, forbidden. Tell the front desk two days ahead, protect the lift.»"
cliente = Client(script=[LONGA] * 6)

def completa(pergunta, teto=20):
    while teto <= 800:
        r = cliente.create(model="mini", max_tokens=teto, messages=[{"role": "user", "content": pergunta}])
        if r.stop_reason != "max_tokens":
            return r.text
        teto = teto * 2
    raise RuntimeError("«resposta longa demais|answer too long»")

print(completa("«Quais são as regras de obra?|What are the rules for works?»"))
''', [('LONGA in _saida', "A resposta mostrada ainda está cortada. Devolva o texto só quando o motivo **não** for `max_tokens`.", "The answer shown is still cut off. Return the text only when the reason is **not** `max_tokens`."),
      ('_n("chamada") == 3', "O esperado são três chamadas: 20, 40 e 80. Dobre o teto a cada volta.", "Three calls are expected: 20, 40 and 80. Double the ceiling on each round.")],
               [("Quando a resposta está boa para devolver?", "When is the answer good to return?"), ("Compare com `!=`. Para dobrar, multiplique por 2.", "Compare with `!=`. To double, multiply by 2."), ("Uma busca que dobra o raio: `raio = raio * 2` até achar alguém.", "A search that doubles its radius: `radius = radius * 2` until someone is found.")],
               ("Olhe o painel: três chamadas pagas para uma resposta. Na próxima, comece com um teto folgado: teto que sobra não é cobrado, só o que foi escrito.", "Look at the panel: three paid calls for one answer. Next time start with a generous ceiling: unused ceiling is not charged, only what was written."),
               pecas=["!=", "==", "teto * 2", "teto + 1"]),
        escolha(("Olhando esse resultado, Tico quer pôr `max_tokens` sempre no valor máximo permitido. Qual é o risco **real** disso?", "Seeing that result, Tico wants to always set `max_tokens` to the highest value allowed. What is the **real** risk?"),
                ops(("Uma resposta que desanda pode ficar longa, lenta e cara", "An answer that goes astray can become long, slow and costly", "Isso. O teto não custa por si, mas limita o tamanho do pior dia.", "Yes. The ceiling costs nothing in itself, but it limits how bad the worst day gets."),
                    ("O fornecedor cobra pelo teto pedido, e não pelo que foi escrito", "The vendor charges for the ceiling requested, not for what was written", "A cobrança é pelos tokens gerados. O teto conta para limites de uso em alguns fornecedores, não para o preço.", "Charges are for generated tokens. The ceiling counts towards rate limits with some vendors, not towards the price."),
                    ("O modelo sempre escreve até encostar no teto que recebeu", "The model always writes until it reaches the ceiling it was given", "Ele nem percebe o teto na maioria das APIs. Para quando acha que terminou.", "In most APIs it is not even aware of the ceiling. It stops when it considers itself done."),
                    ("As respostas ficam menos precisas à medida que o teto aumenta", "Answers become less accurate as the ceiling gets higher", "O teto não muda a qualidade, só o ponto em que a resposta é cortada.", "The ceiling does not change quality, only the point at which the answer is cut.")),
                [("Para que serve um cinto de segurança num dia normal? E num dia ruim?", "What is a seat belt for on a normal day? And on a bad one?"), ("Teto é proteção contra o pior caso, não economia do caso comum.", "The ceiling is protection against the worst case, not savings on the common one."), ("O disjuntor da casa não gasta luz. Ele evita que um curto vire incêndio.", "A circuit breaker uses no power. It keeps a short circuit from becoming a fire.")],
                ("Escolha o teto olhando os tamanhos reais: um pouco acima do percentil 99 das boas respostas.", "Choose the ceiling from real sizes: a little above the 99th percentile of good answers.")),
    ], ("Leia o **stop_reason** antes do texto. `max_tokens` quer dizer resposta cortada; o teto protege do pior caso, não ensina brevidade.", "Read the **stop_reason** before the text. `max_tokens` means a cut-off answer; the ceiling guards the worst case, it does not teach brevity."),
        seo=("anatomia-chamada-api-llm-max-tokens", "Anatomia de uma chamada de API de IA: max_tokens e stop_reason", "O que vai e o que volta em uma chamada a um modelo de linguagem, e como tratar resposta cortada em Python.")),

    licao(("Tokens e a fatura", "Tokens and the bill"), 6, [
        ideia(("O modelo cobra por pedacinho", "The model charges by the scrap"), [
            ("Texto é partido em **tokens**: pedaços de palavra, em média uns 4 caracteres em inglês e um pouco menos em português. Você paga por milhão de tokens de **entrada** e, mais caro, por milhão de tokens de **saída**.",
             "Text is split into **tokens**: pieces of words, about 4 characters on average in English and a little less in Portuguese. You pay per million **input** tokens and, at a higher price, per million **output** tokens."),
            ("Na oficina os preços são em créditos simulados. Preço de verdade muda toda hora: consulte a tabela do fornecedor, nunca a memória de ninguém, nem a do modelo.",
             "In the workshop, prices are in simulated credits. Real prices change all the time: check the vendor's table, never anyone's memory, the model's included.")],
            tabela={"colunas": [P("modelo", "model"), P("entrada", "input"), P("entrada do cache", "cached input"), P("saída", "output")], "linhas": [["mini", 1, 0.1, 5], ["max", 5, 0.5, 25]],
                    "legenda": P("Créditos simulados por milhão de tokens", "Simulated credits per million tokens")}),
        ideia(("A parte que se repete", "The part that repeats"), [
            ("Num assistente, a instrução e os documentos fixos vão de novo **em toda chamada**. Muitos fornecedores guardam esse começo em **cache** e cobram uma fração quando ele se repete idêntico.",
             "In an assistant, the instruction and fixed documents go again **on every call**. Many vendors keep that beginning in a **cache** and charge a fraction when it repeats identically."),
            ("Tem letra miúda. O cache **vence** em minutos ou horas, só vale acima de um tamanho mínimo (de uns 500 a 4.000 tokens, conforme o modelo) e, em alguns fornecedores, **gravar** custa mais que a entrada comum. O que conta é a taxa de acerto, e ela se mede.",
             "There is small print. The cache **expires** after minutes or hours, only applies above a minimum size (about 500 to 4,000 tokens, depending on the model) and, with some vendors, **writing** to it costs more than ordinary input. What counts is the hit rate, and you measure it."),
            ("Idêntico mesmo: uma data com segundos no topo da instrução muda o começo e joga o cache fora. Por isso, o que é fixo vem **primeiro** e o que varia vem **depois**.",
             "Truly identical: a timestamp with seconds at the top of the instruction changes the beginning and throws the cache away. So what is fixed goes **first** and what varies goes **after**.")],
            termo=(("Cache de prompt", "Prompt cache"), ("Desconto na entrada quando o começo do pedido é igual ao de uma chamada recente.", "A discount on input when the start of the request matches a recent call."))),
        ideia(("O que você paga e não vê", "What you pay for and do not see"), [
            ("Muitos modelos **raciocinam** antes de responder. Esses tokens nem sempre aparecem na tela, mas entram na conta como **saída** e gastam o `max_tokens`. O controle costuma ser um **nível de esforço**: baixo para classificar, alto para problema difícil. Teste do mais baixo para cima.",
             "Many models **reason** before answering. Those tokens do not always show on screen, but they are charged as **output** and use up `max_tokens`. The control is usually an **effort level**: low for classifying, high for hard problems. Test from the lowest up."),
            ("E o que não tem pressa pode ir em **lote**: você entrega milhares de pedidos de uma vez, recebe depois (em geral em até 24 horas) e, em vários fornecedores, paga a metade. Serve para avaliação, resumo noturno e reclassificação; não para chat.",
             "And work that is not urgent can go in a **batch**: you hand over thousands of requests at once, get them back later (usually within 24 hours) and, with several vendors, pay half. Good for evaluation, nightly summaries and reclassification; not for chat.")]),
    ], [
        numero(("Uma chamada ao modelo `mini` leva 3.000 tokens de entrada e devolve 400 de saída. Quanto custam **mil** chamadas dessas, em créditos?", "A call to the `mini` model sends 3,000 input tokens and returns 400 output tokens. How much do **one thousand** such calls cost, in credits?"), 5,
               [("Quantos tokens de cada tipo somam as mil chamadas?", "How many tokens of each kind do the thousand calls add up to?"), ("Entrada: 1 por milhão. Saída: 5 por milhão. Some as duas contas.", "Input: 1 per million. Output: 5 per million. Add the two."), ("Com 1.000 de entrada e 100 de saída, mil chamadas são 1 milhão e 0,1 milhão: 1 + 0,5 = 1,5.", "With 1,000 input and 100 output, a thousand calls make 1 million and 0.1 million: 1 + 0.5 = 1.5.")],
               ("3 milhões × 1 = 3, mais 0,4 milhão × 5 = 2. Total 5. A saída é 12% dos tokens e 40% da conta.", "3 million × 1 = 3, plus 0.4 million × 5 = 2. Total 5. Output is 12% of the tokens and 40% of the bill."), unidade=("créditos", "credits"),
               erros=[(3.4, "Você cobrou a saída pelo preço da entrada. A saída custa 5 por milhão.", "You charged output at the input price. Output costs 5 per million."), (0.005, "Esse é o custo de uma chamada. São mil.", "That is the cost of one call. There are a thousand.")]),
        codigo(("O assistente do condomínio manda 6.000 tokens fixos (instrução e regulamento) mais a pergunta. Complete a função de custo contando o **cache**, e compare os dois cenários.",
                "The building assistant sends 6,000 fixed tokens (instruction and rules) plus the question. Complete the cost function counting the **cache**, and compare the two scenarios."),
               '''
PRECO = {"entrada": 1.0, "cache": 0.1, "saida": 5.0}  # «por milhão de tokens|per million tokens»

def custo(novos, lidos_do_cache, saida):
    return (novos * PRECO["entrada"] + ___ * PRECO["cache"] + saida * PRECO["saida"]) / ___

conversas = 20_000
sem_cache = conversas * custo(6_000 + 100, 0, 150)
com_cache = conversas * custo(100, 6_000, 150)

print(f"«sem cache|no cache»: {sem_cache:.1f}")
print(f"«com cache|with cache»: {com_cache:.1f}")
print(f"«economia|saving»: {1 - com_cache / sem_cache:.0%}")
''', '''
PRECO = {"entrada": 1.0, "cache": 0.1, "saida": 5.0}  # «por milhão de tokens|per million tokens»

def custo(novos, lidos_do_cache, saida):
    return (novos * PRECO["entrada"] + lidos_do_cache * PRECO["cache"] + saida * PRECO["saida"]) / 1_000_000

conversas = 20_000
sem_cache = conversas * custo(6_000 + 100, 0, 150)
com_cache = conversas * custo(100, 6_000, 150)

print(f"«sem cache|no cache»: {sem_cache:.1f}")
print(f"«com cache|with cache»: {com_cache:.1f}")
print(f"«economia|saving»: {1 - com_cache / sem_cache:.0%}")
''', [('_perto(custo(1_000_000, 0, 0), 1)', "Um milhão de tokens novos deveria custar 1 crédito: divida por `1_000_000`.", "One million new tokens should cost 1 credit: divide by `1_000_000`."),
      ('_perto(custo(0, 1_000_000, 0), 0.1)', "Os tokens lidos do cache entram com o preço do cache.", "Tokens read from the cache use the cache price.")],
               [("Os preços são por quantos tokens?", "The prices are per how many tokens?"), ("Cada tipo de token vezes o seu preço, tudo dividido por um milhão.", "Each kind of token times its price, all divided by one million."), ("Conta de luz com três faixas: some cada consumo vezes sua tarifa.", "An electricity bill with three bands: add each usage times its rate.")],
               ("De 137 para 29 créditos por mês, sem mexer em uma palavra da resposta. Em assistentes com contexto fixo grande, organizar o cache costuma render mais que trocar de modelo. Fornecedores reais podem cobrar um extra para gravar o cache; confira a tabela.",
                "From 137 to 29 credits a month, without touching a word of the answer. In assistants with a large fixed context, organising the cache often pays more than switching models. Real vendors may charge extra to write the cache; check the table."),
               pecas=["lidos_do_cache", "1_000_000", "1_000", "novos"]),
        banca(("A Loja Duna atende 50 mil conversas por mês. Feche um plano com até **700 créditos**, qualidade de pelo menos **85** e espera de até **4 s**.", "Duna Shop handles 50,000 chats a month. Settle on a plan of up to **700 credits**, quality of at least **85** and a wait of up to **4 s**."),
              b_orcamento(50_000, [
                  (("Modelo", "Model"), [(("max", "max"), {"pin": 5, "pout": 25, "q": 60, "s": 3.2}), (("mini", "mini"), {"pin": 1, "pout": 5, "q": 48, "s": 1.2})]),
                  (("Instrução e catálogo fixos", "Fixed instruction and catalogue"), [(("completo, 6.000 tokens", "full, 6,000 tokens"), {"fixo": 6000, "q": 25, "s": 0.6}), (("resumido, 2.000 tokens", "condensed, 2,000 tokens"), {"fixo": 2000, "q": 14, "s": 0.2})]),
                  (("Cache do trecho fixo", "Cache for the fixed part"), [(("desligado", "off"), {"cache": 0}), (("ligado", "on"), {"cache": 1, "s": -0.3})]),
                  (("Histórico enviado", "History sent"), [(("tudo, 4.000 tokens", "everything, 4,000 tokens"), {"entrada": 4000, "q": 14, "s": 0.5}), (("últimas falas, 1.200 tokens", "latest turns, 1,200 tokens"), {"entrada": 1200, "q": 13, "s": 0.2}), (("nada", "none"), {"q": 0})]),
                  (("Resposta", "Answer"), [(("longa, 500 tokens", "long, 500 tokens"), {"saida": 500, "q": 3, "s": 2.4}), (("direta, 180 tokens", "direct, 180 tokens"), {"saida": 180, "q": 5, "s": 0.9})])],
                  700, 85, 4.0),
              [("Qual escolha corta mais custo sem tirar qualidade?", "Which choice cuts the most cost without hurting quality?"), ("O cache barateia o que é fixo. Histórico inteiro quase não melhora a resposta. Resposta longa custa caro e ainda demora.", "The cache makes fixed text cheap. Full history barely improves the answer. Long answers are costly and slow."), ("Num outro caso: ligar o cache e responder curto baixou a conta de 900 para 210, com a mesma qualidade.", "In another case: turning the cache on and answering briefly cut the bill from 900 to 210, at the same quality.")],
              ("Antes de trocar o modelo, corte o desperdício: o que se repete, o que ninguém lê e o que sobra do histórico. Os pontos de qualidade aqui são de exemplo; na vida real, eles vêm dos seus testes.", "Before switching models, cut waste: what repeats, what nobody reads and what is left over from the history. The quality points here are illustrative; in real life they come from your tests."),
              previsao=(("Do jeito que está, cada conversa manda 10.000 tokens e recebe 500, no `max`: 5 créditos por milhão na entrada, 25 na saída. O que pesa mais na conta?", "As it stands, each conversation sends 10,000 tokens and gets 500, on `max`: 5 credits per million in, 25 out. What weighs most on the bill?"),
                        [("A saída, que custa cinco vezes mais por token", "The output, five times dearer per token"), ("As duas, mais ou menos igual", "Both, about the same"), ("A entrada, mesmo sendo mais barata por token", "The input, even though it is cheaper per token")], 2,
                        ("São 0,050 de entrada contra 0,0125 de saída: quatro vezes mais. Preço por token engana quando o volume é tão diferente.", "That is 0.050 in versus 0.0125 out: four times more. Price per token misleads when volumes differ this much."))),
        numero(("Agora a vida real: gravar no cache custa **1,25 ×** a entrada e nem toda conversa encontra o começo guardado. Se todas acertassem o cache, o mês custaria 29 créditos; se todas errassem (e gravassem), 167. Com **60%** de acerto, quantos créditos?", "Now real life: writing to the cache costs **1.25 ×** the input price and not every conversation finds the beginning stored. If all hit the cache, the month would cost 29 credits; if all missed (and wrote), 167. With a **60%** hit rate, how many credits?"), 84.2,
               [("Que parte das conversas paga cada preço?", "What share of conversations pays each price?"), ("Média ponderada: 0,6 × um preço + 0,4 × o outro.", "Weighted average: 0.6 × one price + 0.4 × the other."), ("Com 90% de acerto: 0,9 × 29 + 0,1 × 167 = 42,8.", "With a 90% hit rate: 0.9 × 29 + 0.1 × 167 = 42.8.")],
               ("0,6 × 29 + 0,4 × 167 = 84,2. Contra os 137 sem cache, a economia real é de 39%, não de 79%. Por isso se mede a **taxa de acerto** nos tokens de cache que a API devolve no uso.", "0.6 × 29 + 0.4 × 167 = 84.2. Against 137 with no cache, the real saving is 39%, not 79%. That is why you measure the **hit rate** from the cached tokens the API returns in the usage."), tol=0.6, unidade=("créditos", "credits"),
               erros=[(98, "Você tirou a média simples dos dois. O acerto é de 60%, não de 50%.", "You took the plain average of the two. The hit rate is 60%, not 50%."), (111.8, "Você trocou os pesos: 60% pagam o preço baixo.", "You swapped the weights: 60% pay the low price.")]),
        numero(("Um modelo que raciocina responde com 200 tokens visíveis, mas gasta **1.800 de raciocínio** antes, cobrados como saída. A entrada é de 1.000 tokens, no `mini`. Quanto custam **mil** chamadas?", "A reasoning model answers with 200 visible tokens, but first spends **1,800 on reasoning**, charged as output. The input is 1,000 tokens, on `mini`. How much do **one thousand** calls cost?"), 11,
               [("O que a pessoa não vê também sai do modelo?", "Does what the person cannot see also come out of the model?"), ("Saída = visível + raciocínio. Entrada a 1, saída a 5 por milhão.", "Output = visible + reasoning. Input at 1, output at 5 per million."), ("Com 500 de entrada, 100 visíveis e 400 de raciocínio: 0,5 + 0,5 × 5 = 3.", "With 500 input, 100 visible and 400 reasoning: 0.5 + 0.5 × 5 = 3.")],
               ("1 + 2 × 5 = 11 créditos. Olhando só o texto na tela, pareceria 2. Leia os tokens de saída no uso, nunca o tamanho do texto.", "1 + 2 × 5 = 11 credits. Judging by the text on screen, it would look like 2. Read the output tokens in the usage, never the length of the text."), unidade=("créditos", "credits"),
               erros=[(2, "Você cobrou só os 200 tokens visíveis. O raciocínio também é saída.", "You only charged the 200 visible tokens. Reasoning is output too."), (3.8, "O raciocínio é cobrado como saída, a 5 por milhão, não como entrada.", "Reasoning is charged as output, at 5 per million, not as input.")]),
    ], ("Custo = tokens de cada tipo × preço ÷ 1 milhão. **Fixo primeiro, variável depois** para aproveitar o cache; saída é a parte cara.", "Cost = tokens of each kind × price ÷ 1 million. **Fixed first, variable after** to use the cache; output is the expensive part."),
        seo=("custo-de-tokens-e-cache-de-prompt", "Quanto custa uma chamada de IA: tokens e cache de prompt", "Aprenda a calcular o custo de uma aplicação com IA por tokens de entrada, cache e saída. Exercício em Python grátis.")),

    licao(("A chave fica na toca", "The key stays in the burrow"), 5, [
        ideia(("Uma chave é dinheiro", "A key is money"), [
            ("A **chave de API** identifica quem paga. Quem tem a chave gasta na sua conta. Ela mora numa variável de ambiente ou num cofre de segredos, nunca no código, nunca no repositório, nunca no app do celular.",
             "The **API key** identifies who pays. Whoever has the key spends on your account. It lives in an environment variable or a secrets vault, never in code, never in the repository, never in the mobile app."),
            ("Tudo o que chega ao navegador ou ao celular pode ser lido por quem usa. Por isso o app fala com o **seu servidor**, e só o servidor fala com o modelo.",
             "Anything that reaches the browser or the phone can be read by its user. So the app talks to **your server**, and only the server talks to the model.")]),
        ideia(("Vazou. E agora?", "It leaked. Now what?"), [
            ("Subi a chave no repositório, vi cinco minutos depois e apaguei o arquivo. Ufa!", "I pushed the key to the repository, noticed five minutes later and deleted the file. Phew!"),
            ("Não resolve: o histórico do Git guarda tudo, e robôs varrem repositórios públicos em segundos. Chave exposta é chave queimada. **Revogue** primeiro, depois investigue.",
             "That does not fix it: Git history keeps everything, and bots scan public repositories within seconds. An exposed key is a burnt key. **Revoke** first, investigate later.")], quem="tico"),
    ], [
        codigo(("Conserte o começo do programa: leia a chave da variável de ambiente `MEERKAT_API_KEY` e, no registro, mostre só os 4 últimos caracteres.",
                "Fix the start of the program: read the key from the `MEERKAT_API_KEY` environment variable and, in the log, show only the last 4 characters."),
               '''
import os
from meerkat import Client

chave = "mk-sim-escrita-no-codigo"  # «conserte|fix this»
cliente = Client(api_key=chave)
print("«chave em uso|key in use»: ..." + chave[___])
''', '''
import os
from meerkat import Client

chave = os.environ["MEERKAT_API_KEY"]
cliente = Client(api_key=chave)
print("«chave em uso|key in use»: ..." + chave[-4:])
''', [('_usa(_codigo, "MEERKAT_API_KEY")', "A chave ainda está escrita no código. Leia com `os.environ[\"MEERKAT_API_KEY\"]`.", "The key is still written in the code. Read it with `os.environ[\"MEERKAT_API_KEY\"]`."),
      ('"mk-sim" not in _codigo', "Apague a chave do código por completo.", "Remove the key from the code completely."),
      ('"...0000" in _saida and "mk-sim" not in _saida', "O registro deve mostrar só os 4 últimos caracteres: `chave[-4:]`.", "The log must show only the last 4 characters: `key[-4:]`.")],
               [("De onde o programa pode ler um valor que não está no arquivo?", "Where can a program read a value that is not in the file?"), ("`os.environ` é um dicionário com as variáveis de ambiente. `texto[-4:]` pega o final.", "`os.environ` is a dictionary of environment variables. `text[-4:]` takes the end."), ("`senha_banco = os.environ[\"DB_PASSWORD\"]`", "`db_password = os.environ[\"DB_PASSWORD\"]`")],
               ("Com `os.environ[...]`, se a variável faltar o programa para na hora, e não na primeira chamada das três da manhã.", "With `os.environ[...]`, if the variable is missing the program stops immediately, not on the first call at 3 am."),
               pecas=['os.environ["MEERKAT_API_KEY"]', "-4:", ":4"]),
        banca(("A chave da Loja Duna apareceu num repositório público. Ponha a resposta ao incidente na ordem.", "Duna Shop's key showed up in a public repository. Put the incident response in order."),
              b_ordenar([
                  (("Revogar a chave exposta no painel do fornecedor", "Revoke the exposed key in the vendor's console"), ("Cada minuto com ela ativa pode custar. Tudo o mais espera.", "Every minute it stays active can cost you. Everything else waits.")),
                  (("Criar uma chave nova e trocar no cofre de segredos", "Create a new key and swap it in the secrets vault"), ("Com a antiga morta, o serviço precisa voltar.", "With the old one dead, the service needs to come back.")),
                  (("Conferir o uso e a fatura desde o vazamento", "Check usage and the bill since the leak"), ("Agora dá para medir o estrago com calma.", "Now you can calmly measure the damage.")),
                  (("Descobrir como a chave foi parar no código", "Find out how the key got into the code"), ("A causa vem depois de estancar.", "The cause comes after stopping the bleeding.")),
                  (("Ligar a varredura de segredos no repositório", "Turn on secret scanning in the repository"), ("Por último, o que impede a próxima vez.", "Finally, what prevents the next time."))]),
              [("O que ainda está causando prejuízo neste minuto?", "What is still causing damage this very minute?"), ("Estancar, restabelecer, medir, entender, prevenir.", "Stop, restore, measure, understand, prevent."), ("Cartão clonado: primeiro bloquear, depois pedir outro, e só então ver a fatura.", "Cloned card: block it first, then order a new one, and only then check the statement.")],
              ("Revogar vem antes de entender. Investigação com a torneira aberta é prejuízo com relatório.", "Revoking comes before understanding. Investigating with the tap open is a loss with a report."),
              previsao=(("Alguém sugere apagar o commit que mostra a chave. Isso resolve?", "Someone suggests deleting the commit that shows the key. Does that fix it?"),
                        [("Sim, se for apagado em poucos minutos", "Yes, if it is deleted within minutes"), ("Não: a chave já pode ter sido copiada e continua valendo", "No: the key may already be copied, and it still works"), ("Sim, desde que o repositório vire privado", "Yes, as long as the repository goes private")], 1,
                        ("Robôs varrem repositórios públicos o tempo todo. O que tira o valor da chave copiada é outra coisa.", "Bots scan public repositories all the time. Something else is what makes the copied key worthless."))),
        escolha(("O servidor protege a chave, mas no domingo um único visitante fez 40 mil chamadas pelo chat e estourou o orçamento do mês. Que proteção faltou?", "The server protects the key, but on Sunday a single visitor made 40,000 calls through the chat and blew the month's budget. What protection was missing?"),
                ops(("Limite por pessoa e um teto de gasto que desliga o serviço", "A limit per person and a spending cap that turns the service off", "Isso. A OWASP chama de consumo sem limite: ninguém roubou a chave, só usaram a porta aberta.", "Yes. OWASP calls it unbounded consumption: nobody stole the key, they just used the open door."),
                    ("Uma chave diferente para cada visitante do chat da loja", "A different key for each visitor of the shop's chat", "Milhares de chaves para gerir, e cada uma ainda poderia gastar sem limite.", "Thousands of keys to manage, and each could still spend without limit."),
                    ("Criptografar a chave de API guardada no servidor da loja", "Encrypting the API key stored on the shop's server", "Bom hábito, mas a chave não vazou. O gasto veio pelo caminho normal.", "Good habit, but the key did not leak. The spending came through the normal path."),
                    ("Um modelo menor, que deixaria as 40 mil chamadas mais baratas", "A smaller model, which would make the 40,000 calls cheaper", "Baixa o prejuízo e deixa a porta aberta: amanhã podem ser 400 mil.", "It lowers the loss and leaves the door open: tomorrow it may be 400,000.")),
                [("A chave foi usada por quem não devia ou do jeito que não devia?", "Was the key used by the wrong person, or in the wrong way?"), ("Pense em quantidade: por pessoa, por minuto e por mês.", "Think of quantity: per person, per minute and per month."), ("Caixa eletrônico tem senha **e** limite de saque.", "A cash machine has a PIN **and** a withdrawal limit.")],
                ("Limite por usuário, teto diário e alerta em 50% do orçamento. É pouca configuração para evitar um domingo ruim.", "Per-user limits, a daily cap and an alert at 50% of budget. It is little configuration to prevent a bad Sunday.")),
    ], ("Chave no **servidor**, em variável de ambiente ou cofre. Vazou? **Revogue primeiro.** E ponha limite de uso por pessoa e teto de gasto.", "The key stays on the **server**, in an environment variable or vault. Leaked? **Revoke first.** And set per-person limits and a spending cap."),
        seo=("proteger-chave-de-api-python", "Como proteger a chave de API do seu app com IA", "Variável de ambiente, servidor no meio, limite por usuário e o que fazer quando a chave vaza. Aula grátis com Python.")),

    licao(("Falhou. Tento de novo?", "It failed. Try again?"), 6, [
        ideia(("Nem todo erro merece insistência", "Not every error deserves persistence"), [
            ("Erro **passageiro** melhora com o tempo: excesso de pedidos (429), serviço sobrecarregado (500, 503), demora demais. Vale esperar e tentar de novo.",
             "A **transient** error improves with time: too many requests (429), overloaded service (500, 503), a timeout. It is worth waiting and trying again."),
            ("Erro **permanente** é culpa do pedido: formato inválido (400), chave errada (401). Repetir dá o mesmo resultado, para sempre.",
             "A **permanent** error is the request's own fault: invalid format (400), wrong key (401). Repeating gives the same result, forever.")]),
        ideia(("Espera que cresce, com sorteio", "Growing waits, with a dice roll"), [
            ("Se o serviço está afogado, insistir de meio em meio segundo empurra a cabeça dele para baixo. Espere 1 s, 2 s, 4 s, 8 s: a **espera exponencial**.",
             "If the service is drowning, retrying every half second pushes its head under. Wait 1 s, 2 s, 4 s, 8 s: **exponential backoff**."),
            ("E some um pedacinho **sorteado**. Sem ele, mil clientes que caíram juntos voltam juntos, no mesmo segundo, e derrubam tudo de novo. Se o erro trouxer `retry_after`, respeite: o servidor está dizendo quando voltar. Exceção: 429 por **saldo ou cota esgotada** não passa com espera; pare e avise.",
             "And add a **random** bit. Without it, a thousand clients that failed together come back together, in the same second, and knock it all down again. If the error carries `retry_after`, respect it: the server is telling you when to return. The exception: a 429 for **exhausted credit or quota** does not go away by waiting; stop and alert.")],
            termo=(("Jitter", "Jitter"), ("Parte aleatória somada à espera, para os clientes não voltarem todos ao mesmo tempo.", "A random part added to the wait so clients do not all come back at once."))),
    ], [
        banca(("Para cada falha, qual é a reação certa?", "For each failure, what is the right reaction?"),
              b_classificar({"ret": ("Esperar e repetir", "Wait and retry"), "cor": ("Corrigir o pedido", "Fix the request"), "par": ("Parar e avisar", "Stop and alert")}, [
                  (("429: limite de pedidos por minuto", "429: requests-per-minute limit"), "ret", ("Passageiro: o minuto vira e o limite volta.", "Transient: the minute turns over and the limit resets.")),
                  (("400: prompt com mais tokens do que cabe", "400: prompt with more tokens than fit"), "cor", ("Repetir igual falha igual. Encurte o contexto.", "Repeating it unchanged fails unchanged. Shorten the context.")),
                  (("401: chave inválida", "401: invalid key"), "par", ("Nenhum código conserta uma chave revogada. Alguém precisa saber agora.", "No code fixes a revoked key. Someone needs to know now.")),
                  (("503: serviço sobrecarregado", "503: overloaded service"), "ret", ("Passageiro. Espere cada vez mais.", "Transient. Wait longer each time.")),
                  (("400: resultado de ferramenta sem o pedido correspondente", "400: tool result without its matching call"), "cor", ("É erro na montagem do histórico, do seu lado.", "It is an error in how you built the history, on your side."))]),
              [("Se eu repetir exatamente igual daqui a um minuto, muda alguma coisa?", "If I repeat it exactly the same in a minute, does anything change?"), ("429 e 5xx passam com o tempo. 400 pede conserto. 401 pede gente.", "429 and 5xx pass with time. 400 needs a fix. 401 needs a person."), ("Linha ocupada: ligue depois. Número errado: confira o número. Telefone cortado: fale com a operadora.", "Line busy: call later. Wrong number: check the number. Line cut off: talk to the phone company.")],
              ("Separar passageiro, corrigível e fatal é metade de um cliente de API bem feito.", "Telling transient, fixable and fatal apart is half of a well-made API client.")),
        codigo(("Escreva `robusta`: no máximo 4 tentativas, espera de `2 ** tentativa` segundos mais um sorteio de até 1 s; se o erro trouxer `retry_after`, espere pelo menos isso. Erro 400 não pode ser repetido. O relógio é simulado: `time.sleep` não prende a tela.",
                "Write `robust_call`: at most 4 attempts, waiting `2 ** attempt` seconds plus a random part of up to 1 s; if the error carries `retry_after`, wait at least that long. A 400 error must not be retried. The clock is simulated: `time.sleep` does not freeze the screen."),
               '''
import random
import time
from meerkat import Client, RateLimitError, ServerError, APITimeoutError, BadRequestError

PASSAGEIROS = (RateLimitError, ServerError, APITimeoutError)

def robusta(cliente, mensagens, maximo=4):
    for tentativa in range(maximo):
        try:
            return cliente.create(model="mini", max_tokens=200, messages=mensagens)
        except ___ as erro:
            if tentativa == maximo - 1:
                raise  # «acabaram as tentativas|out of attempts»
            base = max(___, getattr(erro, "retry_after", 0))
            time.sleep(base + random.uniform(0, 1))

cliente = Client(script=["429", "503", "503", "«Aberto das 9h às 18h.|Open from 9am to 6pm.»"])
print(robusta(cliente, [{"role": "user", "content": "«Que horas abre?|What time do you open?»"}]).text)
''', '''
import random
import time
from meerkat import Client, RateLimitError, ServerError, APITimeoutError, BadRequestError

PASSAGEIROS = (RateLimitError, ServerError, APITimeoutError)

def robusta(cliente, mensagens, maximo=4):
    for tentativa in range(maximo):
        try:
            return cliente.create(model="mini", max_tokens=200, messages=mensagens)
        except PASSAGEIROS as erro:
            if tentativa == maximo - 1:
                raise  # «acabaram as tentativas|out of attempts»
            base = max(2 ** tentativa, getattr(erro, "retry_after", 0))
            time.sleep(base + random.uniform(0, 1))

cliente = Client(script=["429", "503", "503", "«Aberto das 9h às 18h.|Open from 9am to 6pm.»"])
print(robusta(cliente, [{"role": "user", "content": "«Que horas abre?|What time do you open?»"}]).text)
''', [('"18h" in _saida or "6pm" in _saida', "A resposta não chegou. Capture os erros passageiros e tente de novo.", "The answer never arrived. Catch the transient errors and try again."),
      ('len(_esperas) == 3 and 2 <= _esperas[0] <= 3 and 2 <= _esperas[1] <= 3 and 4 <= _esperas[2] <= 5', "Três esperas: a 1ª respeita o `retry_after=2` do 429; as outras seguem `2 ** tentativa`. E some o sorteio.", "Three waits: the 1st respects the 429's `retry_after=2`; the others follow `2 ** attempt`. Then add the random part."),
      ('(lambda c: _levanta(robusta, c, [{"role": "user", "content": "oi"}]) == "BadRequestError" and len(c.calls) == 1)(_meerkat.Client(script=["400", "ok", "ok", "ok"]))', "O erro 400 está sendo repetido. Capture só os tipos em `PASSAGEIROS`.", "The 400 error is being retried. Catch only the types in `TRANSIENT`."),
      ('(lambda c: _levanta(robusta, c, [{"role": "user", "content": "oi"}]) == "ServerError" and len(c.calls) == 4)(_meerkat.Client(script=["503"] * 9))', "Depois de 4 tentativas o erro precisa subir, em vez de sumir.", "After 4 attempts the error must be raised rather than vanish.")],
               [("Quais erros melhoram sozinhos?", "Which errors get better on their own?"), ("`except TUPLA:` captura qualquer tipo que esteja nela. A espera dobra: `2 ** tentativa`.", "`except TUPLE:` catches any type in it. The wait doubles: `2 ** attempt`."), ("`except (ConnectionError, TimeoutError): time.sleep(3 ** n)`", "`except (ConnectionError, TimeoutError): time.sleep(3 ** n)`")],
               ("Veja as esperas crescendo no painel. SDKs de verdade já trazem isso pronto: configure o número de tentativas e **não** embrulhe um laço seu por cima, senão 4 viram 16.", "See the waits growing in the panel. Real SDKs ship with this built in: set the number of attempts and do **not** wrap your own loop around it, or 4 becomes 16."),
               pecas=["PASSAGEIROS", "Exception", "2 ** tentativa", "tentativa"]),
        escolha(("Uma chamada que **cria um pedido de compra** estourou o tempo. Você não sabe se o pedido foi criado. Tentar de novo é seguro?", "A call that **creates a purchase order** timed out. You do not know whether the order was created. Is it safe to try again?"),
                ops(("Só se a operação tiver uma chave que impeça criar em dobro", "Only if the operation carries a key that prevents duplicates", "Isso. Com a chave de idempotência, repetir devolve o mesmo pedido em vez de criar outro.", "Yes. With an idempotency key, repeating returns the same order instead of creating another."),
                    ("Sim, porque tempo esgotado significa que nada foi feito", "Yes, because a timeout means that nothing was done", "Significa só que a resposta não chegou. O pedido pode ter sido criado.", "It only means the reply never arrived. The order may have been created."),
                    ("Sim, desde que a espera entre tentativas seja longa", "Yes, provided that the wait between attempts is long", "Esperar mais não desfaz um pedido já criado: continuam sendo dois.", "Waiting longer does not undo an order already created: there would still be two."),
                    ("Não, compras nunca devem passar por um sistema automático", "No, purchases should never go through an automatic system", "Passam o tempo todo. O que falta é o jeito seguro de repetir.", "They do all the time. What is missing is a safe way to repeat.")),
                [("O que você sabe com certeza depois de um tempo esgotado?", "What do you know for certain after a timeout?"), ("Leitura pode repetir à vontade. Escrita precisa de proteção contra repetição.", "Reads can be repeated freely. Writes need protection against repetition."), ("Apertar duas vezes o botão do elevador não chama dois elevadores. Apertar duas vezes “transferir” pode transferir em dobro.", "Pressing the lift button twice does not call two lifts. Pressing “transfer” twice may transfer twice.")],
                ("Operação **idempotente** é a que dá o mesmo resultado feita uma ou dez vezes. Guarde a palavra: ela volta nos mundos de ferramentas e agentes.", "An **idempotent** operation gives the same result done once or ten times. Remember the word: it returns in the tools and agents worlds.")),
    ], ("Repita só erro **passageiro**, com espera que dobra, sorteio e número máximo. 400 se corrige, 401 se avisa, e escrita só se repete se for **idempotente**.", "Retry only **transient** errors, with doubling waits, a random part and a maximum. Fix 400s, alert on 401s, and repeat writes only if they are **idempotent**."),
        seo=("retry-backoff-exponencial-api-ia-python", "Retry com espera exponencial em chamadas de IA, em Python", "Quais erros de API repetir, como esperar com backoff e jitter e quando parar. Aula grátis com código em Python.")),

    licao(("Rápido, igual ou variado", "Fast, repeatable or varied"), 5, [
        ideia(("O relógio da resposta", "The answer's clock"), [
            ("A espera tem duas partes: o tempo até o **primeiro token** e o tempo para escrever o resto. A primeira cresce com o tamanho da entrada; a segunda, com o tamanho da **saída**.",
             "The wait has two parts: the time to the **first token** and the time to write the rest. The first grows with input size; the second with **output** size."),
            ("Mostrar o texto conforme sai (**streaming**) não acelera nada, mas a pessoa começa a ler em 1 segundo em vez de encarar a tela por 8. Só não faça isso com resposta que ainda precisa ser conferida: depois de mostrada, não dá para retirar.",
             "Showing the text as it comes (**streaming**) speeds nothing up, but the person starts reading in 1 second instead of staring at the screen for 8. Just do not do it with an answer that still needs checking: once shown, it cannot be taken back.")]),
        ideia(("O dado que o modelo joga", "The dice the model rolls"), [
            ("A cada passo o modelo tem uma lista de tokens prováveis e **sorteia** um. A **temperatura** muda esse sorteio: perto de 0, quase sempre o mais provável; mais alta, mais variedade.",
             "At each step the model has a list of likely tokens and **draws** one. **Temperature** changes that draw: near 0, almost always the likeliest; higher, more variety."),
            ("Temperatura 0 não é garantia de resposta igual, nem de resposta certa. Um erro muito provável sai igualzinho todas as vezes. E alguns modelos recentes nem deixam mexer nesse controle.",
             "Temperature 0 guarantees neither the same answer nor the right one. A very likely mistake comes out identical every time. And some recent models do not even let you touch this control.")],
            termo=(("Temperatura", "Temperature"), ("Controle do sorteio de tokens: baixa concentra no mais provável, alta espalha.", "Control over the token draw: low concentrates on the likeliest, high spreads it out."))),
    ], [
        numero(("Um modelo leva 0,6 s até o primeiro token e escreve 50 tokens por segundo. Uma resposta de 400 tokens demora quantos segundos **no total**?", "A model takes 0.6 s to the first token and writes 50 tokens per second. How many seconds does a 400-token answer take **in total**?"), 8.6,
               [("Quanto tempo só para escrever 400 tokens?", "How long just to write 400 tokens?"), ("Total = primeiro token + tokens ÷ velocidade.", "Total = first token + tokens ÷ speed."), ("Com 1 s de início e 100 tokens a 20 por segundo: 1 + 5 = 6 s.", "With a 1 s start and 100 tokens at 20 per second: 1 + 5 = 6 s.")],
               ("0,6 + 400 ÷ 50 = 8,6 s. Pedir uma resposta de 100 tokens derruba para 2,6 s. Encurtar a saída é o jeito mais direto de ficar mais rápido.", "0.6 + 400 ÷ 50 = 8.6 s. Asking for a 100-token answer brings it down to 2.6 s. Shortening the output is the most direct way to be faster."), tol=0.05, unidade=("s", "s"),
               erros=[(8, "Faltou somar o tempo até o primeiro token.", "You forgot the time to the first token.")]),
        escolha(("Tico quer que o assistente **extraia o valor** de uma nota fiscal. Ele pôs temperatura 0 e a mesma nota deu 150,00 nas dez vezes. O valor certo é 1.500,00. O que isso mostra?", "Tico wants the assistant to **extract the amount** from an invoice. He set temperature 0 and the same invoice gave 150.00 all ten times. The right amount is 1,500.00. What does this show?"),
                ops(("Que repetir o mesmo resultado não é o mesmo que acertar", "That repeating the same result is not the same as being right", "Isso. Estabilidade e correção são coisas diferentes; só o gabarito mostra a segunda.", "Yes. Stability and correctness are different things; only an answer key shows the second."),
                    ("Que a temperatura deveria ser alta para tarefas de extração", "That temperature should be high for tasks such as extraction", "Mais sorteio traria valores variados, não o certo.", "More randomness would bring varied amounts, not the right one."),
                    ("Que dez repetições são poucas para o valor certo aparecer", "That ten repetitions are too few for the right amount to appear", "Se o erro é o mais provável, cem repetições dão o mesmo erro cem vezes.", "If the error is the likeliest output, a hundred repetitions give the same error a hundred times."),
                    ("Que a nota fiscal está ilegível e deveria ser descartada", "That the invoice is unreadable and should be thrown away", "Nada indica isso. Ele leu o mesmo número errado de forma consistente.", "Nothing suggests that. It read the same wrong number consistently.")),
                [("Um relógio parado mostra sempre a mesma hora. Ele está certo?", "A stopped clock always shows the same time. Is it right?"), ("Variabilidade se mede repetindo. Acerto se mede comparando com o gabarito.", "Variability is measured by repeating. Correctness is measured against an answer key."), ("Uma balança que marca sempre 2 kg a mais é muito estável, e muito errada.", "A scale that always reads 2 kg over is very stable, and very wrong.")],
                ("Consistência é boa para depurar, mas não substitui teste com gabarito.", "Consistency is good for debugging, but does not replace testing against an answer key.")),
        codigo(("Dez avaliações de clientes para resumir, uma chamada cada. Os relógios simulados mostram a diferença: calcule o tempo **em fila** e o tempo com **5 de cada vez**.",
                "Ten customer reviews to summarise, one call each. The simulated clocks show the difference: work out the time **in a queue** and the time with **5 at once**."),
               '''
tempos = [2.1, 1.8, 2.4, 9.5, 2.0, 1.9, 2.2, 2.3, 1.7, 2.1]  # «segundos de cada chamada|seconds per call»

em_fila = ___(tempos)

# «de 5 em 5: cada grupo termina quando a chamada mais lenta termina|5 at a time: each group ends when its slowest call ends»
grupos = [tempos[i:i + 5] for i in range(0, len(tempos), 5)]
em_grupos = sum(___(g) for g in grupos)

print(f"«em fila|queued»: {em_fila:.1f} s · «de 5 em 5|5 at a time»: {em_grupos:.1f} s")
''', '''
tempos = [2.1, 1.8, 2.4, 9.5, 2.0, 1.9, 2.2, 2.3, 1.7, 2.1]  # «segundos de cada chamada|seconds per call»

em_fila = sum(tempos)

# «de 5 em 5: cada grupo termina quando a chamada mais lenta termina|5 at a time: each group ends when its slowest call ends»
grupos = [tempos[i:i + 5] for i in range(0, len(tempos), 5)]
em_grupos = sum(max(g) for g in grupos)

print(f"«em fila|queued»: {em_fila:.1f} s · «de 5 em 5|5 at a time»: {em_grupos:.1f} s")
''', [('_perto(em_fila, 28.0)', "Em fila, uma começa quando a outra acaba: os tempos se somam.", "In a queue, one starts when the other ends: the times add up."),
      ('_perto(em_grupos, 11.8)', "O grupo só acaba quando a chamada **mais lenta** acaba.", "The group only ends when its **slowest** call ends.")],
               [("Cinco pessoas saem juntas. Quando o grupo chegou?", "Five people leave together. When has the group arrived?"), ("Em fila, soma. Junto, o maior.", "Queued: the sum. Together: the largest."), ("Três panelas no fogo, 5, 8 e 20 minutos: juntas, 20.", "Three pots on the stove, 5, 8 and 20 minutes: together, 20.")],
               ("De 28 para 11,8 segundos, e quase tudo por causa de **uma** chamada de 9,5 s. Por isso se acompanha o percentil 95, e não a média: é a cauda lenta que a pessoa sente. E cuidado: 5 em paralelo gastam o limite por minuto 5 vezes mais rápido. Grupos fixos ainda desperdiçam: com uma fila em que cada vaga pega a próxima chamada assim que termina, os dez acabam em 9,5 s.",
                "From 28 to 11.8 seconds, almost all of it because of **one** 9.5 s call. That is why people track the 95th percentile, not the average: the slow tail is what users feel. And beware: 5 in parallel burn through the per-minute limit 5 times faster. Fixed groups still waste time: with a queue where each slot takes the next call as soon as it is free, all ten finish in 9.5 s."),
               pecas=["sum", "max", "min", "len"]),
    ], ("Tempo = primeiro token + saída ÷ velocidade. **Saída curta é o que mais acelera.** Temperatura baixa dá repetição, não acerto.", "Time = first token + output ÷ speed. **Short output is what speeds things up most.** Low temperature gives repetition, not correctness."),
        seo=("latencia-streaming-temperatura-llm", "Latência, streaming e temperatura em modelos de linguagem", "Entenda o que deixa uma resposta de IA lenta, para que serve o streaming e o que a temperatura faz de verdade.")),
]

DESAFIO = licao(("Resumir a pilha sem estourar", "Summarise the pile without overspending"), 12, [
    ideia(("O pedido da Loja Duna", "Duna Shop's request"), [
        ("São 6 avaliações de clientes para resumir, com saldo de **0,0040 crédito**. O serviço está instável hoje: algumas chamadas vão falhar. E uma das avaliações veio enorme.",
         "There are 6 customer reviews to summarise, with a balance of **0.0040 credits**. The service is unstable today: some calls will fail. And one of the reviews is huge."),
        ("Regra da casa: **estime antes de chamar**. Se o pior caso não cabe no saldo, a chamada nem sai, e a avaliação entra na lista de recusados para alguém ver.", "House rule: **estimate before calling**. If the worst case does not fit the balance, the call never leaves, and the review goes on the refused list for someone to look at.")], quem="ocre",
        termo=(("Pior caso", "Worst case"), ("Custo se a resposta usar todos os tokens do teto. É o número para comparar com o saldo antes de chamar.", "The cost if the answer uses every token of the ceiling. It is the number to compare with the balance before calling."))),
], [
    codigo(("Complete o programa: o **pior caso** de cada chamada (entrada estimada + teto de saída), a recusa quando não cabe no saldo e o desconto do gasto **real** depois.",
            "Complete the program: the **worst case** of each call (estimated input + output ceiling), the refusal when it does not fit the balance and the deduction of the **actual** spend afterwards."),
           '''
import random
import time
from meerkat import Client, count_tokens, cost, PRICES, RateLimitError, ServerError, APITimeoutError

TETO = 60
sistema = "«Resuma a avaliação em uma frase.|Summarise the review in one sentence.»"

def pior_caso(texto):
    entrada = count_tokens(sistema) + count_tokens(texto) + 4  # «4 da mensagem|4 for the message»
    p = PRICES["mini"]
    return (entrada * p["input"] + ___ * p["output"]) / 1_000_000

def robusta(texto):
    for tentativa in range(4):
        try:
            return cliente.create(model="mini", system=sistema, max_tokens=TETO, messages=[{"role": "user", "content": texto}])
        except (RateLimitError, ServerError, APITimeoutError) as erro:
            if tentativa == 3:
                raise
            base = max(2 ** tentativa, getattr(erro, "retry_after", 0))
            time.sleep(base + random.uniform(0, 1))

saldo, resumos, recusados = 0.0040, [], []
for i, texto in enumerate(avaliacoes):
    if ___ > saldo:
        recusados.append(i)
        continue
    r = robusta(texto)
    saldo -= ___
    resumos.append(r.text)

print(len(resumos), "«resumos|summaries»,", "«recusados|refused»:", recusados, f"· «saldo|balance»: {saldo:.6f}")
''', '''
import random
import time
from meerkat import Client, count_tokens, cost, PRICES, RateLimitError, ServerError, APITimeoutError

TETO = 60
sistema = "«Resuma a avaliação em uma frase.|Summarise the review in one sentence.»"

def pior_caso(texto):
    entrada = count_tokens(sistema) + count_tokens(texto) + 4  # «4 da mensagem|4 for the message»
    p = PRICES["mini"]
    return (entrada * p["input"] + TETO * p["output"]) / 1_000_000

def robusta(texto):
    for tentativa in range(4):
        try:
            return cliente.create(model="mini", system=sistema, max_tokens=TETO, messages=[{"role": "user", "content": texto}])
        except (RateLimitError, ServerError, APITimeoutError) as erro:
            if tentativa == 3:
                raise
            base = max(2 ** tentativa, getattr(erro, "retry_after", 0))
            time.sleep(base + random.uniform(0, 1))

saldo, resumos, recusados = 0.0040, [], []
for i, texto in enumerate(avaliacoes):
    if pior_caso(texto) > saldo:
        recusados.append(i)
        continue
    r = robusta(texto)
    saldo -= cost("mini", r.usage)
    resumos.append(r.text)

print(len(resumos), "«resumos|summaries»,", "«recusados|refused»:", recusados, f"· «saldo|balance»: {saldo:.6f}")
''', [('_perto(pior_caso(avaliacoes[0]) * 1e6, _meerkat.count_tokens(sistema) + _meerkat.count_tokens(avaliacoes[0]) + 4 + 60 * 5)', "O pior caso usa o **teto** de saída, não um palpite: `TETO * p[\"output\"]`.", "The worst case uses the output **ceiling**, not a guess: `CEILING * p[\"output\"]`."),
      ('recusados == [2]', "A avaliação gigante (posição 2) não cabe no saldo e deveria ser recusada antes da chamada; as outras cabem.", "The huge review (position 2) does not fit the balance and should be refused before the call; the others fit."),
      ('len(resumos) == 5', "As outras cinco deveriam virar resumo, mesmo com as falhas do serviço.", "The other five should become summaries, despite the service failures."),
      ('_perto(saldo, 0.0040 - cliente.spent, 0.0001)', "Desconte o gasto **real**, com `cost(\"mini\", r.usage)`, e não o pior caso.", "Deduct the **actual** spend, with `cost(\"mini\", r.usage)`, not the worst case.")],
           [("Antes da chamada você conhece a entrada. E a saída, o que dá para saber dela?", "Before the call you know the input. What can you know about the output?"), ("Antes: compare o pior caso com o saldo. Depois: desconte `cost(modelo, r.usage)`.", "Before: compare the worst case with the balance. After: deduct `cost(model, r.usage)`."), ("Hotel bloqueia no cartão o valor máximo da estadia e, na saída, cobra só o que você usou.", "A hotel holds the maximum on your card and, at checkout, charges only what you used.")],
           ("Cinco resumos, uma recusa explicada, falhas passageiras contornadas e saldo positivo. Isso já é código que dá para deixar rodando.", "Five summaries, one explained refusal, transient failures handled and a positive balance. That is code you can leave running."),
           antes='''
from meerkat import Client
avaliacoes = [
    "«A barraca aguentou dois dias de chuva sem molhar por dentro. Montei sozinha em dez minutos.|The tent took two days of rain without getting wet inside. I set it up alone in ten minutes.»",
    "«Lanterna boa, mas a pilha acaba rápido no frio.|Good torch, but the battery runs out fast in the cold.»",
    " ".join(["«Levei a mochila para a trilha e aconteceu muita coisa que vou contar com calma, começando pelo café da manhã.|I took the backpack on the trail and a lot happened, which I will tell slowly, starting with breakfast.»"] * 180),
    "«O cantil vazou na primeira semana. Trocaram sem perguntar nada.|The bottle leaked in the first week. They replaced it with no questions asked.»",
    "«Bota linda e dura como pedra. Precisei de um mês para amaciar.|Beautiful boots, hard as rock. It took me a month to break them in.»",
    "«Entrega demorou, produto excelente.|Slow delivery, excellent product.»",
]
cliente = Client(script=["«Barraca impermeável e fácil de montar.|Waterproof tent, easy to set up.»", "503", "429", "«Lanterna boa, com pilha fraca no frio.|Good torch, weak battery in the cold.»", "timeout",
                         "«Cantil vazou e foi trocado sem burocracia.|The bottle leaked and was replaced without fuss.»", "«Bota bonita que demora a amaciar.|Nice boots that take time to soften.»", "429", "«Produto excelente, entrega lenta.|Excellent product, slow delivery.»"])
''', pecas=["TETO", "pior_caso(texto)", 'cost("mini", r.usage)', "count_tokens(texto)"]),
    numero(("O teste passou. Em produção serão 90 mil avaliações por mês, com média de 0,00018 crédito cada, e 4% precisam de uma segunda chamada paga. Quantos créditos por mês, com **20% de folga**?",
            "The test passed. In production there will be 90,000 reviews a month, averaging 0.00018 credits each, and 4% need a second paid call. How many credits a month, with a **20% margin**?"), 20.2,
           [("Quantas chamadas pagas são no total?", "How many paid calls are there in total?"), ("Chamadas × custo médio × 1,2.", "Calls × average cost × 1.2."), ("1.000 itens, 10% repetidos, a 0,01 cada, com 50% de folga: 1.100 × 0,01 × 1,5 = 16,5.", "1,000 items, 10% repeated, at 0.01 each, with a 50% margin: 1,100 × 0.01 × 1.5 = 16.5.")],
           ("90.000 × 1,04 = 93.600 chamadas; × 0,00018 = 16,85; × 1,2 ≈ 20,2 créditos. A folga é para a semana em que tudo sai mais comprido.", "90,000 × 1.04 = 93,600 calls; × 0.00018 = 16.85; × 1.2 ≈ 20.2 credits. The margin is for the week when everything runs longer."), tol=0.15, unidade=("créditos", "credits"),
           erros=[(16.85, "Certo, só faltou a folga de 20%.", "Right, only the 20% margin is missing.", 0.05), (19.44, "Faltou contar os 4% que chamam duas vezes.", "You left out the 4% that call twice.", 0.05)]),
    escolha(("O fornecedor vai aposentar o modelo que a loja usa. Qual preparo dá menos dor de cabeça **agora**?", "The vendor will retire the model the shop uses. Which preparation causes the fewest headaches **now**?"),
            ops(("Nome do modelo na configuração e um conjunto de testes para o novo", "The model name in the configuration and a test set for the new one", "Isso. Trocar vira uma linha, e os testes dizem se a qualidade se manteve.", "Yes. Switching becomes one line, and the tests say whether quality held."),
                ("Apontar sempre para a versão mais recente, que troca sozinha", "Always point to the latest version, which switches on its own", "Um dia o comportamento muda sem aviso e ninguém liga uma coisa à outra.", "One day behaviour changes without notice and nobody connects the two."),
                ("Guardar todas as respostas antigas para reusar quando ele sair do ar", "Store all the old answers to reuse them when it goes offline", "Avaliação nova é texto novo; resposta velha não serve para ela.", "A new review is new text; an old answer does not fit it."),
                ("Esperar o aviso de desligamento, porque os modelos são equivalentes", "Wait for the shutdown notice, because the models are equivalent", "Eles diferem em formato, tamanho e manias. Sem teste, a troca é um salto no escuro.", "They differ in format, length and quirks. Without tests, switching is a leap in the dark.")),
            [("O que precisa estar pronto para a troca ser tranquila?", "What must be ready for the switch to be calm?"), ("Troca fácil de fazer e fácil de conferir.", "Easy to switch and easy to check."), ("Trocar de fornecedor de farinha: receita anotada e uma fornada de prova.", "Changing flour supplier: a written recipe and a trial batch.")],
            ("Fixe a versão, deixe-a na configuração e tenha testes. Manter isso no ar em grande escala é assunto do Orca.ml.", "Pin the version, keep it in configuration and have tests. Running this at large scale is Orca.ml's subject.")),
], ("**Estime antes de chamar**, desconte o gasto real depois, repita só o passageiro e deixe à vista o que foi recusado.", "**Estimate before calling**, deduct the actual spend afterwards, retry only transient errors and keep refusals visible."))
DESAFIO["entrega"] = P("Entregue: um resumidor que respeita o saldo, aguenta serviço instável e avisa o que recusou.", "Delivered: a summariser that respects the balance, survives an unstable service and reports what it refused.")
