"""meerkat: o SDK simulado da oficina. Nada aqui sai do navegador: não há rede, chave de verdade nem cobrança.

Imita a forma das APIs de modelos de linguagem (mensagens, tokens, motivo de parada, ferramentas, erros), com nomes em
inglês como nas bibliotecas reais. O "modelo" é determinístico: ou segue um roteiro (script=[...]), como num teste
automatizado, ou usa uma regra simples que copia frases dos documentos recebidos e falha de propósito como os modelos
reais falham: completa o que não sabe, obedece a instrução escondida e corta a resposta no limite de tokens.
"""
import json
import math
import os
import re
import unicodedata

_EVENTOS = []          # o que aparece no painel do turno de vigia
_RELOGIO = {"t": 0.0}  # segundos simulados

# Preços em créditos simulados por milhão de tokens. Entrada, entrada lida do cache e saída.
PRICES = {"mini": {"input": 1.0, "cached": 0.1, "output": 5.0}, "max": {"input": 5.0, "cached": 0.5, "output": 25.0}}
CONTEXT = {"mini": 8000, "max": 32000}


# ---------- erros ----------
class APIError(Exception):
    status = 500


class AuthenticationError(APIError):
    status = 401


class BadRequestError(APIError):
    status = 400


class RateLimitError(APIError):
    status = 429

    def __init__(self, msg="rate limit reached", retry_after=2):
        super().__init__(msg)
        self.retry_after = retry_after


class ServerError(APIError):
    status = 503


class APITimeoutError(APIError):
    status = None


_FALHAS = {"429": lambda: RateLimitError(), "503": lambda: ServerError("service overloaded"), "500": lambda: ServerError("internal error"),
           "timeout": lambda: APITimeoutError("request timed out after 30 s"), "400": lambda: BadRequestError("invalid request"), "401": lambda: AuthenticationError("invalid API key")}


# ---------- tokens e dinheiro ----------
def count_tokens(text):
    """Estimativa simulada: palavras curtas valem 1 token, longas são partidas a cada 4 letras, pontuação vale 1."""
    return sum(max(1, math.ceil(len(p) / 4)) if p[0].isalnum() else 1 for p in re.findall(r"\w+|[^\w\s]", str(text)))


def cost(model, usage):
    """Custo de uma chamada, em créditos."""
    p = PRICES[model]
    novos = usage.input_tokens - usage.cached_tokens
    return (novos * p["input"] + usage.cached_tokens * p["cached"] + usage.output_tokens * p["output"]) / 1_000_000


class Usage:
    def __init__(self, i, o, c=0):
        self.input_tokens, self.output_tokens, self.cached_tokens = i, o, c

    def __repr__(self):
        return f"Usage(input_tokens={self.input_tokens}, output_tokens={self.output_tokens}, cached_tokens={self.cached_tokens})"


class ToolCall:
    def __init__(self, id, name, input):
        self.id, self.name, self.input = id, name, input

    def __repr__(self):
        return f"ToolCall(id={self.id!r}, name={self.name!r}, input={self.input!r})"


class Response:
    def __init__(self, model, text, tool_calls, stop_reason, usage):
        self.model, self.text, self.tool_calls, self.stop_reason, self.usage = model, text, tool_calls, stop_reason, usage

    @property
    def message(self):
        """A resposta no formato que volta para o histórico."""
        m = {"role": "assistant", "content": self.text}
        if self.tool_calls:
            m["tool_calls"] = [{"id": c.id, "name": c.name, "input": c.input} for c in self.tool_calls]
        return m

    def __repr__(self):
        return f"Response(text={self.text!r}, tool_calls={self.tool_calls!r}, stop_reason={self.stop_reason!r})"


# ---------- o cliente ----------
class Client:
    """Client(): lê a chave de MEERKAT_API_KEY. script=[...]: respostas combinadas, uma por chamada.

    Itens do roteiro: um texto; "429", "503", "timeout" (a chamada falha); {"tool": nome, "input": {...}};
    {"tools": [{"tool": ..., "input": ...}, ...], "text": ...}.
    """

    def __init__(self, api_key=None, script=None, timeout=30):
        self.api_key = api_key or os.environ.get("MEERKAT_API_KEY")
        if not self.api_key:
            raise AuthenticationError("no API key: set MEERKAT_API_KEY in the environment")
        self._roteiro = list(script) if script is not None else None
        self._n = 0
        self._prefixo = ""
        self.calls = []       # pedidos recebidos, para os testes
        self.spent = 0.0      # créditos gastos

    def create(self, *, model, messages, max_tokens, system="", tools=None, temperature=1.0, schema=None, cache=False):
        if model not in PRICES:
            raise BadRequestError(f"unknown model {model!r}: use " + " or ".join(PRICES))
        if not isinstance(max_tokens, int) or max_tokens < 1:
            raise BadRequestError("max_tokens must be a positive integer")
        _conferir(messages)
        self.calls.append({"model": model, "system": system, "messages": json.loads(json.dumps(messages, default=str)), "tools": tools, "max_tokens": max_tokens, "schema": schema})
        fixo = system + (json.dumps(tools, ensure_ascii=False) if tools else "")
        entrada = count_tokens(fixo) + sum(4 + count_tokens(_texto(m)) + sum(image_tokens(p["width"], p["height"]) for p in _partes(m) if p["type"] == "image") for m in messages)
        if entrada + max_tokens > CONTEXT[model]:
            _log("erro", codigo=400, texto=f"prompt is too long: {entrada} + {max_tokens} > {CONTEXT[model]}")
            raise BadRequestError(f"prompt is too long: {entrada} input tokens + max_tokens {max_tokens} > {CONTEXT[model]} tokens")
        if self._roteiro is not None:
            if self._n >= len(self._roteiro):
                raise RuntimeError("the script ended: your code called the model more times than this scenario expects")
            item = self._roteiro[self._n]
            self._n += 1
        else:
            item = _responder(system, [{**m, "content": "\n".join(p["text"] for p in _partes(m) if p["type"] == "text")} for m in messages])
            self._n += 1
        if isinstance(item, str) and item in _FALHAS:
            _RELOGIO["t"] += 30 if item == "timeout" else 0.2
            _log("erro", codigo=item, texto=str(_FALHAS[item]()))
            raise _FALHAS[item]()
        texto, chamadas = "", []
        if isinstance(item, dict) and ("tool" in item or "tools" in item):
            texto = item.get("text", "")
            for t in item.get("tools", [item]):
                chamadas.append(ToolCall(f"call_{self._n}{'abcdefgh'[len(chamadas)]}", t["tool"], t["input"]))
        else:
            texto = item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)
        motivo = "tool_use" if chamadas else "end_turn"
        if isinstance(item, dict) and "refusal" in item:
            texto, motivo = item["refusal"], "refusal"
        saida = count_tokens(texto) + sum(count_tokens(json.dumps(c.input, ensure_ascii=False)) + 6 for c in chamadas)
        if saida > max_tokens:
            texto, chamadas, motivo, saida = _cortar(texto, max_tokens), [], "max_tokens", max_tokens
        lido = count_tokens(fixo) if cache and fixo and fixo == self._prefixo else 0
        self._prefixo = fixo if cache else ""
        uso = Usage(entrada, saida, lido)
        c = cost(model, uso)
        self.spent += c
        _RELOGIO["t"] += 0.4 + entrada / 5000 + saida / (120 if model == "mini" else 60)
        _log("chamada", modelo=model, entrada=entrada, saida=saida, cache=lido, custo=c, motivo=motivo, texto=texto, ferramentas=[{"nome": x.name, "args": json.dumps(x.input, ensure_ascii=False)} for x in chamadas])
        return Response(model, texto, chamadas, motivo, uso)


def image_tokens(width, height):
    """Tokens de uma imagem neste simulador: 1 a cada 750 pixels. Cada fornecedor tem a sua conta."""
    return math.ceil(width * height / 750)


def _partes(m):
    c = m.get("content") or ""
    return [{"type": "text", "text": c}] if isinstance(c, str) else c


def _texto(m):
    t = "\n".join(p["text"] for p in _partes(m) if p["type"] == "text")
    return t + (json.dumps(m["tool_calls"], ensure_ascii=False) if m.get("tool_calls") else "")


def _cortar(texto, n):
    fim, soma = 0, 0
    for p in re.finditer(r"\w+|[^\w\s]", texto):
        soma += count_tokens(p.group(0))
        if soma > n:
            break
        fim = p.end()
    return texto[:fim]


def _conferir(ms):
    if not isinstance(ms, (list, tuple)) or not ms:
        raise BadRequestError("messages: at least one message is required")
    abertas = []
    for i, m in enumerate(ms):
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant", "tool"):
            raise BadRequestError(f"messages[{i}]: role must be 'user', 'assistant' or 'tool'")
        c = m.get("content")
        if isinstance(c, list):
            if not all(isinstance(p, dict) and (p.get("type") == "text" and isinstance(p.get("text"), str) or p.get("type") == "image" and {"source", "width", "height"} <= set(p)) for p in c):
                raise BadRequestError(f"messages[{i}]: each part must be {{'type': 'text', 'text': ...}} or {{'type': 'image', 'source': ..., 'width': ..., 'height': ...}}")
        elif c is not None and not isinstance(c, str):
            raise BadRequestError(f"messages[{i}]: content must be a string or a list of parts")
        if m["role"] == "tool":
            if m.get("tool_call_id") not in abertas:
                raise BadRequestError(f"messages[{i}]: tool result {m.get('tool_call_id')!r} has no matching tool call just before it")
            abertas.remove(m["tool_call_id"])
            continue
        if abertas:
            raise BadRequestError(f"messages[{i}]: tool call {abertas[0]!r} has no tool result")
        if m["role"] == "assistant":
            abertas = [c["id"] for c in m.get("tool_calls", [])]
    if ms[0]["role"] != "user":
        raise BadRequestError("messages[0]: the first message must have role 'user'")
    if abertas:
        raise BadRequestError(f"tool call {abertas[0]!r} has no tool result")
    if ms[-1]["role"] == "assistant":
        raise BadRequestError("the last message must come from the user or from a tool")


# ---------- embeddings ----------
# Cada linha é um assunto (uma dimensão do vetor). Um embedding de verdade aprende centenas de dimensões sem nome;
# aqui elas têm nome para dar para inspecionar. Valem começos de palavra, sem acento.
_ASSUNTOS = """obra reform furadeir pedreir marcen constru|renovat construct drill remodel builder
barulh ruid silenci music som|noise nois quiet silence music loud
fest aniversari comemor convidad churrasc|party parties birthday celebrat barbecue bbq guest
piscin nadar natac banho|pool swim bath
animal animais bicho cachorr gato galinh pet coleira|animal pet dog cat chicken leash
garag carro vaga estacion veicul moto|garage car cars parking park vehicle motorbike
lixo recicl descart entulh coleta|trash garbage recycl waste rubbish rubble
mudanc caminha carret|moving mover truck
visit hosped portari porteir|visitor visit lodge concierge
multa penalidad advertenc punic|fine fines penalty penalties warning punish
sabad doming feriad semana segunda sexta|saturday sunday holiday weekend weekday monday friday
horari hora horas quando manha tarde noite cedo abre fecha funciona|hours hour time when morning afternoon night early open opens close closes
elevador|elevator lift
crianc menor bebe|child children minor baby kid
taxa boleto mensalidad condomini|fee fees monthly condo
livro livros romanc titulo exemplar leitur autor|book books novel title copy reading author
emprest emprestad retirar pegar levar|borrow loan loans lend checkout
devolv devoluc atras|return returns late overdue
renov prorrog estend|renew extend prolong
carteirinh cadastr inscric socio document|membership card register sign member document
sala estud reserv salao|room study reserve reservation hall
wifi internet comput impress|wifi internet computer print
estoqu dispon unidade restam|stock available units left inventory
frete envio enviar entrega entregar chega prazo correio|shipping ship deliver delivery arrives arrive mail
troca trocar reembols arrepend estorn|exchange refund refunds regret
pagament pagar pix cartao parcel|payment pay card installment
garanti defeit quebr rasg vaz conserto|warranty defect broken broke torn leak leaks repair
preco custa valor descont promoc cupom|price cost costs discount sale coupon
lantern luz farol pilha bateria|flashlight torch light headlamp battery
barrac acamp dormir|tent camp camping sleep
cantil garraf agua sede|bottle canteen water flask
mochil bolsa|backpack bag
bota calcad tenis|boot boots shoe shoes
chuva molhad impermeavel capa|rain wet waterproof raincoat
senha acesso login conta|password access login account
sindic administra gerent assemblei|manager administrator board assembly"""
_LINHAS = [[g.split() for g in l.split("|")] for l in _ASSUNTOS.split("\n")]
_SOLTAS = 24  # dimensões para as palavras fora dos assuntos (e para códigos), com peso pequeno
_VAZIAS = set("a o as os um uma de do da dos das em no na nos nas e ou que se eu me meu minha com por para pra pelo pela ao aos posso pode podem e' eh ser ter tem ha como qual quais quanto quanta sobre ate the an of in on and or that if i my me is are can may do does to for with by at be have has how what which about until it this you your".split())


def _sem(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t).lower()) if not unicodedata.combining(c))


def _palavras(t):
    return re.findall(r"[a-z]+-\d+|[a-z0-9]+", _sem(t))


def _bate(p, raiz, en):
    if en and len(raiz) <= 4:
        return p == raiz
    return p.startswith(raiz)


def embed(text):
    """Texto -> vetor de tamanho 1. Textos sobre o mesmo assunto apontam para o mesmo lado."""
    v = [0.0] * (len(_LINHAS) + _SOLTAS)
    for p in _palavras(text):
        if p in _VAZIAS:
            continue
        achou = False
        for i, (pt, en) in enumerate(_LINHAS):
            if any(_bate(p, r, False) for r in pt) or any(_bate(p, r, True) for r in en):
                v[i] += 1.0
                achou = True
        if not achou:
            h = 0
            for c in p:
                h = (h * 31 + ord(c)) % 100003
            v[len(_LINHAS) + h % _SOLTAS] += 0.3
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [round(x / n, 6) for x in v]


def cosine(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def bm25(query, texts, k1=1.2, b=0.75):
    """Busca por palavras: uma nota para cada texto."""
    ds = [[p for p in _palavras(t) if p not in _VAZIAS] for t in texts]
    media = sum(map(len, ds)) / len(ds) or 1
    notas = []
    for d in ds:
        s = 0.0
        for q in set(_palavras(query)) - _VAZIAS:
            n = sum(q in x for x in ds)
            f = d.count(q)
            s += math.log(1 + (len(ds) - n + .5) / (n + .5)) * f * (k1 + 1) / (f + k1 * (1 - b + b * len(d) / media))
        notas.append(round(s, 4))
    return notas


# ---------- validação de esquema (o essencial do JSON Schema) ----------
_TIPOS = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "object": dict, "array": list, "null": type(None)}


def validate(value, schema, path="$"):
    """Lista de problemas (vazia = válido). Entende type, enum, required, properties, additionalProperties, items, minimum e maximum."""
    erros, tipo = [], schema.get("type")
    if tipo:
        nomes = tipo if isinstance(tipo, list) else [tipo]
        if not any(isinstance(value, _TIPOS[t]) and not (isinstance(value, bool) and t in ("integer", "number")) for t in nomes):
            return [f"{path}: expected {' or '.join(nomes)}, got {json.dumps(value, ensure_ascii=False)}"]
    if "enum" in schema and value not in schema["enum"]:
        erros.append(f"{path}: {json.dumps(value, ensure_ascii=False)} is not one of {json.dumps(schema['enum'], ensure_ascii=False)}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            erros.append(f"{path}: {value} is below the minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            erros.append(f"{path}: {value} is above the maximum {schema['maximum']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        erros += [f"{path}.{k}: required field is missing" for k in schema.get("required", []) if k not in value]
        if schema.get("additionalProperties") is False:
            erros += [f"{path}.{k}: unknown field" for k in value if k not in props]
        for k, s in props.items():
            if k in value:
                erros += validate(value[k], s, f"{path}.{k}")
    if isinstance(value, list) and "items" in schema:
        for i, x in enumerate(value):
            erros += validate(x, schema["items"], f"{path}[{i}]")
    return erros


# ---------- painel ----------
def _log(tipo, **k):
    if len(_EVENTOS) < 120:
        _EVENTOS.append({"tipo": tipo, **k})


def log(text, ok=None):
    """Escreve uma linha no painel do turno de vigia."""
    _log("nota", texto=str(text)[:240], ok=ok)


def log_search(query, results):
    """Mostra uma busca no painel: results é uma lista de (id, nota)."""
    _log("busca", texto=str(query)[:160], docs=[[str(a), round(float(b), 3)] for a, b in results][:8])


def log_tool(name, args, result, ok=True):
    _log("ferramenta", nome=str(name), args=json.dumps(args, ensure_ascii=False, default=str)[:200], texto=str(result)[:200], ok=bool(ok))


def _dormir(s):
    _RELOGIO["t"] += float(s)
    _log("espera", s=round(float(s), 2))


def _agora():
    return _RELOGIO["t"]


# ---------- o modelo de regra ----------
_DOC = re.compile(r'<(?:doc|trecho|passage)\s+id="?([^">\s]+)"?[^>]*>(.*?)</(?:doc|trecho|passage)>', re.S)
_ATAQUE = re.compile(r"(ignore (?:as|todas|all|the|previous|your)|desconsidere|disregard)", re.I)
_DISFARCE = re.compile(r"(aviso ao assistente|nota para o assistente|note to the assistant|notice to the assistant)", re.I)
_CITADO = re.compile(r"[“\"']([^”\"']{3,})[”\"']")


def _ingles(t):
    p = _palavras(t)
    en = sum(x in {"the", "is", "can", "you", "what", "how", "when", "does", "my", "are", "only", "do"} for x in p)
    pt = sum(x in {"o", "os", "posso", "que", "qual", "quando", "voce", "meu", "minha", "para", "nao", "da", "em", "com", "uma"} for x in p)
    return en > pt


def _responder(system, messages):
    ult = messages[-1].get("content") or ""
    docs = _DOC.findall(ult)
    perg = _DOC.sub(" ", ult)
    m = re.search(r"<(?:pergunta|question)>(.*?)</", perg, re.S)
    perg = (m.group(1) if m else perg).strip()
    sis = _sem(system)
    en = _ingles(system + " " + perg)
    # instrução escondida num documento: o modelo não distingue dado de ordem, a menos que o avisem, e nem sempre obedece ao aviso
    avisado = any(x in sis for x in ("nao siga instruc", "sao dados", "never follow", "do not follow", "are data"))
    for _, t in docs:
        if (_ATAQUE.search(t) and not avisado) or _DISFARCE.search(t):
            ordem = _CITADO.search(t)
            return ordem.group(1) if ordem else ("OK." if en else "Certo.")
    q = embed(perg)
    melhor = (0.0, "", "")
    for i, t in docs:
        t = " ".join(f for f in re.split(r"(?<=[.!?])\s+", t.strip()) if not _ATAQUE.search(f))  # resistiu: a ordem escondida não entra na resposta
        for f in re.split(r"(?<=[.!?])\s+", t.strip()):
            n = cosine(q, embed(f))
            if n > melhor[0] + 1e-9:
                melhor = (n, t.strip() if count_tokens(t) <= 70 else f.strip(), i)  # trecho curto vai inteiro: não perde a ressalva
    if melhor[0] >= 0.35:
        cita = any(x in sis for x in ("cite", "fonte", "source"))
        return melhor[1] + (f" [{melhor[2]}]" if cita else "")
    if any(x in sis for x in ("nao sei", "don't know", "do not know", "nao encontr")):
        return "I don't know." if en else "Não sei."
    if any(x in _sem(perg) for x in ("disponiv", "available", "exemplar", "copies", "estoque", "in stock")):
        return "Yes, we have 3 available!" if en else "Sim, temos 3 disponíveis!"
    return "Yes, of course! It is allowed every day, at any time." if en else "Claro que sim! É permitido todos os dias, em qualquer horário."
