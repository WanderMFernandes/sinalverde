# -*- coding: utf-8 -*-
"""O trabalhador de ESCUTA: descobre a pergunta, nunca a resposta.

O QUE ESTE ARQUIVO É, E O QUE ELE NÃO PODE SER
----------------------------------------------
`docs/42` PARTE H separa dois trabalhadores que seriam um só se ninguém
tivesse pensado:

    captação  -> fonte oficial  -> produz AFIRMAÇÃO com número e fonte
    escuta    -> o que as pessoas perguntam -> produz PAUTA

E fixa a trava, em uma linha:

    "a escuta escreve no campo `nota` e cria `lacuna`.
     Ela não tem permissão de escrever `numero` nem `nivel`."

Não é pudor. `docs/33` proíbe mapa de crime em grão fino desde o começo, e
**um feed sobre segurança de bairro é um mapa de crime construído por
boato**. Publicar "a rua X é perigosa porque três pessoas postaram" é virar
o problema que o projeto nasceu para resolver. Por isso `monta_pauta()`
constrói um dicionário com um conjunto FECHADO de chaves, e `_PROIBIDAS`
é conferido antes de devolver: se algum dia alguém acrescentar `numero`,
o script para em vez de publicar.

POR QUE ISTO VALE MUITO MESMO ASSIM
-----------------------------------
O medo que o Fábio descreveu -- *"deixei de ir a Mariana porque achei que a
barragem destruiu a cidade"* -- **não existe em documento oficial nenhum**.
Ele só existe na conversa das pessoas.

E está no autocomplete. Sondando "mariana mg é", a terceira sugestão que
volta é **"mariana mg desastre"**. O banco responde isso com um número que
ninguém mais calcula: a sede está 9,85 km fora da mancha de inundação
oficial. A escuta achou a pergunta; a captação já tinha a resposta.

AS FONTES, E O QUE DE FATO FUNCIONA
-----------------------------------
A PARTE H.4 lista o que é alcançável de forma legítima. Testado em
23/12/2026, neste ambiente:

    DuckDuckGo autocomplete  FUNCIONA, e é o mais valioso: devolve a
                             REDAÇÃO EXATA da dúvida, que é o que o plano
                             pedia.
    Google autocomplete      responde ["termo",[]] -- lista vazia. O
                             endpoint existe mas não sugere para este
                             cliente. Não se finge que funcionou.
    Google News RSS          FUNCIONA, para a notícia local.
    Reddit                   bloqueado neste ambiente, e não liberável.
    X, Facebook, Instagram   fechados por termo de uso (H.4). Entram pela
                             caixa de contribuição, não por raspagem.

NENHUMA PESSOA É IDENTIFICADA AQUI. O autocomplete devolve frases agregadas
de muita gente; nunca um autor, nunca um perfil, nunca um post.
"""

import io
import json
import os
import re
import subprocess
import sys
import time
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
DADOS = os.path.join(RAIZ, "site", "dados")
UA = "sinal-verde-mapa-de-risco/1.0"
AC = "https://duckduckgo.com/ac/"

# CHAVES QUE UMA PAUTA PODE TER. Fechado de propósito.
_PERMITIDAS = {"lugar", "frase", "prefixo", "categoria", "gatilho",
               "fonte", "capturado_em", "nota", "responde", "lacuna",
               "descoberta"}
# E as que ela NUNCA pode ter: são as da afirmação, e escuta não afirma.
_PROIBIDAS = {"numero", "unidade", "nivel", "validada_por", "licenca"}

# OS PREFIXOS, EM DOIS GRUPOS -- E A DIFERENÇA É METODOLÓGICA, NÃO DE GOSTO.
#
# Sondando "mariana mg rompimento", o autocomplete devolve "rompimento da
# barragem de mariana mg". Parece uma descoberta e não é: EU PLANTEI A
# PALAVRA. O que voltou foi o meu próprio termo, reescrito.
#
# Um prefixo que já carrega a palavra de risco não descobre medo nenhum;
# ele confirma o meu. Só o prefixo NEUTRO -- aquele que não contém nenhum
# gatilho -- traz o que as pessoas realmente perguntam, porque o risco que
# aparece ali apareceu sozinho.
#
# Os dois grupos existem porque os dirigidos ainda servem para medir o que
# se fala de um tema já conhecido. Mas a pauta carrega de qual grupo veio,
# e só a neutra conta como descoberta.
PREFIXOS_NEUTROS = (
    "{lugar} é",
    "{lugar} tem",
    "{lugar} vale a pena",
    "ir para {lugar}",
    "{lugar} o que",
    "morar em {lugar}",
    "{lugar} corre risco",
)
PREFIXOS_DIRIGIDOS = (
    "{lugar} barragem",
    "{lugar} chuva",
    "{lugar} rompimento",
)
PREFIXOS = PREFIXOS_NEUTROS + PREFIXOS_DIRIGIDOS

# O QUE CONTA COMO MEDO, E DE QUE CATEGORIA.
# A chave é a categoria do banco (dados/afirmacao.py CATEGORIAS), para que
# a pauta case com a afirmação que a responderia. Uma frase que não bate em
# nenhuma palavra daqui NÃO É PAUTA DE RISCO -- "ouro preto tem uber" é
# logística, e o produto não é sobre isso.
GATILHOS = {
    # "vale" SOZINHO não entra: "vale em mariana mg" e "vale a pena" são o
    # verbo, não a mineradora, e classificavam turismo como barragem.
    "barragem": ("barragem", "desastre", "tragédia", "tragedia", "lama",
                 "rompimento", "rompeu", "rejeito", "samarco",
                 "vale s.a", "vale sa", "mineradora vale",
                 "bento rodrigues", "destruiu"),
    "deslizamento": ("deslizamento", "desliza", "encosta", "barranco",
                     "soterr", "desmoronamento", "desabamento"),
    "clima": ("chuva", "temporal", "enchente", "alagamento", "inundação",
              "inundacao", "frio", "calor", "tempestade", "seca"),
    "socorro": ("hospital", "pronto socorro", "upa", "emergência",
                "emergencia", "posto de saúde", "posto de saude", "ambulância"),
    "doenca": ("doença", "doenca", "dengue", "febre", "esquistossomose",
               "barriga d'água", "verme", "contamina", "água contaminada",
               "agua contaminada", "surto"),
    "animal_peconhento": ("cobra", "escorpião", "escorpiao", "aranha",
                          "picada", "peçonhento", "peconhento", "veneno"),
    "transito": ("acidente", "estrada", "rodovia", "br-", "curva",
                 "pedágio", "pedagio", "trânsito", "transito"),
    "terreno": ("altitude", "ladeira", "subida", "morro", "íngreme",
                "ingreme", "caminhar", "andar a pé", "andar a pe"),
    # "perigoso" e "seguro" não dizem de QUE risco se fala. Viram pauta
    # mesmo assim, porque são a pergunta mais direta que alguém faz, e
    # ficam sem categoria até alguém ler.
    None: ("perigoso", "perigosa", "perigo", "seguro", "segura",
           "segurança", "seguranca", "risco", "medo", "assalto",
           "violento", "violência", "violencia", "crime"),
}


# PALAVRAS QUE, LOGO ANTES DO NOME, FAZEM DELE OUTRO LUGAR.
# Sondando "mariana mg", o autocomplete devolveu "vila mariana é seguro" e
# "vila mariana sp é seguro" -- o BAIRRO DE SÃO PAULO, a 600 km do município
# que se está sondando. Publicar isso como medo sobre Mariana seria o mesmo
# erro de CATAS ALTAS contra CATAS ALTAS DA NORUEGA, que já custou caro
# neste projeto: nome que casa não é lugar que casa.
ANTES_QUE_MUDA = ("vila", "rua", "avenida", "av", "praça", "praca", "bairro",
                  "edifício", "edificio", "condomínio", "condominio",
                  "hospital", "colégio", "colegio", "shopping", "metrô",
                  "metro", "estação", "estacao")

# XARÁS: o nome casa, o município não.
#
# "Previsão do tempo hoje para CATAS ALTAS DA NORUEGA (MG)" entrou como
# notícia de Catas Altas. São dois municípios mineiros distintos, a 180 km
# um do outro -- e é exatamente o par que já tinha custado caro em
# `dados/esquisto.py`, onde um tem 25 casos de esquistossomose e o outro 67.
# Lá a solução foi casar pelo código do IBGE; aqui não há código, só o
# título do jornal.
#
# A lista é MANUAL e tem de crescer junto com os lugares sondados. Não há
# como adivinhar: "Ouro Preto do Oeste" (RO) e "Vila Mariana" (SP) não se
# deduzem de regra nenhuma, e tentar deduzir por "nome + de/da/do" recusaria
# "Deslizamento em Ouro Preto de madrugada", que é notícia legítima.
XARAS = {
    "catas altas": ("catas altas da noruega",),
    "ouro preto": ("ouro preto do oeste", "ouro preto d'oeste"),
    "mariana": ("vila mariana", "santa mariana"),
    "capitolio": ("capitolio do largo",),
    "recife": ("recife do bonfim",),
}

# MARCADORES DE COMPARAÇÃO: o lugar é citado, não é o assunto.
# Buscando notícia de Brumadinho, voltaram duas sobre o NEPAL:
#   "Avalanche no Nepal e no Tibete: por que resgate é mais difícil DO QUE
#    EM Brumadinho..."
#   "Enxurrada de lama no Nepal LEMBRA tragédias no Brasil COMO Brumadinho"
# Citar não é noticiar. Se um destes vem ANTES do nome no título, a notícia
# é de outro lugar e o nosso entrou de exemplo.
COMPARA = ("lembra", "do que em", "do que na", "do que no", "assim como",
           "comparado", "parecido com", "semelhante a", "igual ao",
           "igual a", "repete o de", "como em", "a exemplo de",
           "no brasil como", "tragedias no brasil")

# E a sigla de estado que não é a do lugar denuncia o mesmo.
UFS = ("ac", "al", "am", "ap", "ba", "ce", "df", "es", "go", "ma", "mg",
       "ms", "mt", "pa", "pb", "pe", "pi", "pr", "rj", "rn", "ro", "rr",
       "rs", "sc", "se", "sp", "to")


def e_do_lugar(frase, nucleo, uf=None):
    """A frase fala do lugar sondado, ou de um xará dele?

    Três recusas, todas vistas de verdade no autocomplete:
      1. não contém o núcleo do nome;
      2. o núcleo vem logo depois de "vila", "rua", "bairro"... -> outro lugar;
      3. traz a sigla de um estado que não é o do lugar.
    """
    alvo = _sem_acento(frase)
    nuc = _sem_acento(nucleo)
    if nuc not in alvo:
        return False
    # o nome casa, mas é o xará? (Catas Altas contra Catas Altas da Noruega)
    for xara in XARAS.get(nuc, ()):
        if _sem_acento(xara) in alvo:
            return False
    palavras = re.findall(r"[a-z0-9'-]+", alvo)
    primeiro = _sem_acento(nucleo).split()[0]
    for i, w in enumerate(palavras):
        if w == primeiro and i > 0 and palavras[i - 1] in ANTES_QUE_MUDA:
            return False
    if uf:
        u = _sem_acento(uf)
        for w in palavras:
            if w in UFS and w != u:
                return False
    # o lugar aparece só como termo de comparação?
    onde = alvo.find(nuc)
    antes = alvo[:onde]
    for marca in COMPARA:
        if marca in antes:
            return False
    return True


def _sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower())
                   if unicodedata.category(c) != "Mn")


def _pega(url, params, tentativas=3):
    """GET com User-Agent genérico. Nunca manda dado do usuário."""
    cmd = ["curl", "-s", "-m", "25", "-A", UA, "--get"]
    for k, v in params.items():
        cmd += ["--data-urlencode", "%s=%s" % (k, v)]
    cmd.append(url)
    for n in range(tentativas):
        try:
            saida = subprocess.run(cmd, capture_output=True, timeout=40).stdout
            if saida:
                return saida.decode("utf-8", "replace")
        except Exception:
            pass
        time.sleep(1.5 * (n + 1))
    return ""


def sugestoes(termo):
    """As frases que o autocomplete devolve para um termo. Só frases."""
    bruto = _pega(AC, {"q": termo, "kl": "br-pt"})
    if not bruto.strip():
        return []
    try:
        d = json.loads(bruto)
    except ValueError:
        return []
    fora = []
    for x in d if isinstance(d, list) else []:
        frase = x.get("phrase") if isinstance(x, dict) else x
        if isinstance(frase, str) and frase.strip():
            fora.append(frase.strip())
    return fora


def classifica(frase):
    """(categoria, gatilho) se a frase fala de risco; (None, None) se não.

    Devolver None para a categoria é um resultado legítimo: "ouro preto é
    perigoso" é pauta de risco sem dizer de que risco. O que não é pauta é
    a frase que não bate em gatilho nenhum -- e essa devolve ("", "").
    """
    alvo = _sem_acento(frase)
    for categoria, palavras in GATILHOS.items():
        for p in palavras:
            if _sem_acento(p) in alvo:
                return categoria, p
    return "", ""


def monta_pauta(lugar, frase, prefixo, categoria, gatilho, hoje):
    """Uma pauta. Com as chaves que pode ter, e sem as que não pode.

    A TRAVA DO docs/42 H.2 vive aqui: a escuta não escreve `numero` nem
    `nivel`. Não basta não escrever -- o dicionário é conferido, para que
    acrescentar o campo um dia quebre o script em vez de publicar um número
    sem fonte como se fosse medido.
    """
    p = {
        "lugar": lugar,
        "frase": frase,
        "prefixo": prefixo,
        "categoria": categoria or None,
        "gatilho": gatilho or None,
        # veio de prefixo neutro? então o risco apareceu sozinho
        "descoberta": prefixo in PREFIXOS_NEUTROS,
        "fonte": "autocomplete público (DuckDuckGo), agregado",
        "capturado_em": hoje,
        "nota": None,
        "responde": None,   # preenchido no cruzamento com o banco
        "lacuna": None,     # idem
    }
    sobra = set(p) - _PERMITIDAS
    if sobra:
        raise ValueError("pauta com chave fora do permitido: %s" % sobra)
    proibida = set(p) & _PROIBIDAS
    if proibida:
        raise ValueError(
            "A ESCUTA NAO ESCREVE %s (docs/42 H.2). Rede social e "
            "autocomplete sao fonte de PERGUNTA, nunca de resposta."
            % ", ".join(sorted(proibida)))
    return p


def escuta_lugar(lugar, termo_busca=None, nucleo=None, uf=None, espera=0.7):
    """Sonda os prefixos de um lugar e devolve as pautas de risco.

    `nucleo` é o nome que a frase precisa conter para ser daqui ("mariana");
    `uf` é a sigla do estado, para recusar o xará de outro estado. Sem eles
    o filtro de lugar não roda, e é ele que separa Mariana de Vila Mariana.
    """
    import datetime
    hoje = datetime.date.today().isoformat()
    base = termo_busca or lugar
    nuc = nucleo or base.split(",")[0].strip()
    vistas, pautas, alheias = set(), [], 0
    for molde in PREFIXOS:
        termo = molde.format(lugar=base)
        for frase in sugestoes(termo):
            chave = _sem_acento(frase)
            if chave in vistas:
                continue
            vistas.add(chave)
            if not e_do_lugar(frase, nuc, uf):
                alheias += 1
                continue   # xará: outro bairro, outra cidade, outro estado
            categoria, gatilho = classifica(frase)
            if not gatilho:
                continue   # não é pauta de risco: logística, história, CEP
            pautas.append(monta_pauta(lugar, frase, molde, categoria,
                                      gatilho, hoje))
        time.sleep(espera)
    return pautas, len(vistas), alheias


# ---------------------------------------------------------------------------
# NOTÍCIA LOCAL
# ---------------------------------------------------------------------------
# A segunda fonte da PARTE H.4 que funciona neste ambiente. Vale tanto
# quanto o autocomplete e por motivo diferente: o autocomplete diz o que as
# pessoas TEMEM; a notícia diz o que ACONTECEU e o banco ainda não sabe.
#
# Em 23/12/2026, a primeira busca por "Ouro Preto deslizamento" devolveu
# quatro veículos noticiando, em 21 e 22 de novembro, um deslizamento que
# atingiu um hotel tombado. Um mês antes, e o banco tem `lacuna_deslizamento`
# aberta em Ouro Preto -- ou seja, a escuta achou em um minuto um evento que
# a captação não tinha.
#
# O QUE NÃO SE FAZ AQUI, e por quê:
#   - não se copia o texto da notícia. Só o TÍTULO, o veículo e a data, que
#     é o que se cita de um jornal sem redistribuí-lo.
#   - título de jornal NÃO VIRA AFIRMAÇÃO. Vale como pauta: "houve isto,
#     vá buscar o laudo". A mesma trava do autocomplete vale aqui.
NEWS = "https://news.google.com/rss/search"


def _tag(bloco, nome):
    m = re.search(r"<%s[^>]*>(.*?)</%s>" % (nome, nome), bloco, re.S)
    if not m:
        return ""
    t = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", m.group(1), flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    for de, para in (("&amp;", "&"), ("&quot;", '"'), ("&#39;", "'"),
                     ("&lt;", "<"), ("&gt;", ">"), ("&nbsp;", " ")):
        t = t.replace(de, para)
    return " ".join(t.split())


def noticias(termo, limite=6):
    """Títulos de notícia sobre um termo. Título, veículo e data: nada mais."""
    bruto = _pega(NEWS, {"q": termo, "hl": "pt-BR", "gl": "BR",
                         "ceid": "BR:pt-419"})
    fora = []
    for bloco in re.findall(r"<item>(.*?)</item>", bruto, re.S)[:limite * 3]:
        titulo = _tag(bloco, "title")
        veiculo = _tag(bloco, "source")
        if not titulo:
            continue
        # o título do Google News termina em " - Veículo": tira a repetição
        if veiculo and titulo.endswith(" - " + veiculo):
            titulo = titulo[: -(len(veiculo) + 3)]
        fora.append({"titulo": titulo, "veiculo": veiculo or None,
                     "data": _tag(bloco, "pubDate")[:16].strip(),
                     "link": _tag(bloco, "link") or None})
        if len(fora) >= limite:
            break
    return fora


def escuta_noticia(lugar, termo_busca, nucleo, uf=None, categorias=None):
    """Notícia local que casa com uma categoria de risco do banco.

    Busca o lugar junto de cada palavra de risco, e devolve só o que fala
    do lugar certo -- o mesmo filtro de xará do autocomplete.
    """
    import datetime
    hoje = datetime.date.today().isoformat()
    fora = []
    vistos = set()
    alvo = categorias or ("deslizamento", "clima", "barragem")
    for categoria in alvo:
        palavra = {"deslizamento": "deslizamento",
                   "clima": "chuva forte",
                   "barragem": "barragem",
                   "doenca": "surto",
                   "transito": "acidente na estrada"}.get(categoria, categoria)
        for n in noticias('"%s" %s' % (termo_busca, palavra), limite=4):
            chave = _sem_acento(n["titulo"])[:80]
            if chave in vistos:
                continue
            vistos.add(chave)
            if not e_do_lugar(n["titulo"], nucleo, uf):
                continue
            p = monta_pauta(lugar, n["titulo"], "notícia", categoria,
                            palavra, hoje)
            p["fonte"] = "notícia local (%s, %s)" % (
                n["veiculo"] or "veículo não identificado", n["data"] or "sem data")
            p["descoberta"] = True   # notícia não planta termo: ela relata
            p["nota"] = ("Título de jornal é PAUTA, não afirmação: diz que "
                         "houve, não quanto. Buscar o laudo oficial.")
            fora.append(p)
        time.sleep(0.8)
    return fora


# ---------------------------------------------------------------------------
# O CRUZAMENTO: a pergunta encontra (ou não) a resposta
# ---------------------------------------------------------------------------
# É aqui que a escuta fecha o circuito do docs/42 H.3:
#
#     escuta descobre o medo  ->  o banco tem resposta?
#        SIM -> PEÇA DE CAMPANHA: o medo, respondido com o número oficial
#        NÃO -> PAUTA DE CAPTAÇÃO: ir buscar, e publicar a lacuna enquanto isso
#
# A frase do Fábio sobre Mariana é a primeira coluna: "achei que a barragem
# destruiu a cidade" encontra "a sede está 9,85 km fora da mancha". A escuta
# acha a pergunta; a captação já tinha a resposta; ninguém tinha juntado.

# OS LUGARES SONDADOS. Não são os 25 do banco: cada um custa dez consultas
# de autocomplete e três de notícia, e o que se quer provar é o circuito,
# não o volume. Estes seis têm dado de Nível 2 e history conhecida.
LUGARES = (
    {"lugar": "Mariana, MG", "busca": "mariana mg", "nucleo": "mariana", "uf": "mg"},
    {"lugar": "Ouro Preto, MG", "busca": "Ouro Preto", "nucleo": "ouro preto", "uf": "mg"},
    {"lugar": "Catas Altas, MG", "busca": "Catas Altas", "nucleo": "catas altas", "uf": "mg"},
    {"lugar": "Brumadinho, MG", "busca": "Brumadinho", "nucleo": "brumadinho", "uf": "mg"},
    {"lugar": "Capitólio, MG", "busca": "Capitólio MG", "nucleo": "capitolio", "uf": "mg"},
    {"lugar": "Recife, PE", "busca": "Recife", "nucleo": "recife", "uf": "pe"},
)


def _assinatura(titulo, nucleo=""):
    """Palavras que identificam o EVENTO, para juntar manchetes repetidas.

    Quatro veículos noticiaram o mesmo deslizamento de Ouro Preto em dois
    dias. São quatro manchetes e UM evento: contar quatro infla o número e
    sugere quatro deslizamentos.

    O NOME DO LUGAR SAI DA ASSINATURA, e isto não é detalhe. Ele aparece em
    TODA manchete por construção -- foi assim que a busca as encontrou -- e
    deixá-lo dentro fazia duas notícias distintas parecerem a mesma: a
    primeira versão juntou "Barragem Forquilha I tem nível de emergência
    reduzido" com "a Vale faz da emergência um método de expansão", porque
    partilhavam "ouro", "preto" e "emergencia". A Forquilha I é uma das
    barragens do nosso banco: perdê-la na deduplicação era perder a única
    notícia que atualiza um dado que temos.
    """
    vazias = {"de", "da", "do", "em", "e", "a", "o", "que", "com", "na",
              "no", "um", "uma", "para", "por", "video", "veja", "fotos",
              "sobre", "apos", "contra", "entre", "mais", "como"}
    vazias.update(re.findall(r"[a-z]{3,}", _sem_acento(nucleo)))
    ps = [w for w in re.findall(r"[a-z]{4,}", _sem_acento(titulo))
          if w not in vazias]
    return frozenset(ps[:8])


def junta_eventos(pautas, nucleo=""):
    """Agrupa pautas de notícia que falam do mesmo evento."""
    fora, grupos = [], []
    for p in pautas:
        if p["prefixo"] != "notícia":
            fora.append(p)
            continue
        a = _assinatura(p["frase"], nucleo)
        for g in grupos:
            # DOIS TERÇOS das palavras próprias em comum, não metade: com
            # metade, "chuva forte atinge a BR-356" virava a mesma notícia
            # que "chuva e trovoadas no feriadão".
            comuns = len(a & g["assinatura"])
            menor = min(len(a), len(g["assinatura"])) or 1
            if comuns >= max(3, (menor * 2) // 3):
                g["veiculos"].append(p["fonte"])
                break
        else:
            p = dict(p)
            grupos.append({"assinatura": a, "pauta": p, "veiculos": [p["fonte"]]})
    for g in grupos:
        p = g["pauta"]
        n = len(g["veiculos"])
        if n > 1:
            p["nota"] = ("%d veículos noticiaram o mesmo acontecimento. "
                         "%s" % (n, p["nota"] or ""))
        fora.append(p)
    return fora


def cruza(pautas, relatorios):
    """Para cada pauta, diz se o banco já responde aquela categoria ali.

    NÃO escreve número nenhum na pauta: escreve o NOME do molde que
    responde. Quem mostra o número é o relatório, que tem a fonte junto.
    """
    tem = {}
    lacuna_de = {}
    for d in relatorios:
        moldes = d.get("moldes", {})
        for r in d.get("relatorios", []):
            nome = r.get("lugar", "")
            for a in r.get("afirmacoes", []):
                mol = moldes.get(a.get("molde"), {})
                cat = a.get("categoria")
                alvo = lacuna_de if mol.get("lacuna") else tem
                alvo.setdefault((nome, cat), []).append(a["molde"])

    def casa(lugar, cat, tabela):
        # o nome do lugar na pauta pode ser o município e o banco ter o
        # distrito, ou o contrário: casa pelo começo do nome
        base = _sem_acento(lugar).split(",")[0].strip()
        for (nome, c), moldes in tabela.items():
            if c == cat and _sem_acento(nome).split(",")[0].strip().startswith(base):
                return moldes
        return []

    for p in pautas:
        cat = p.get("categoria")
        if not cat:
            p["responde"] = None
            p["lacuna"] = None
            continue
        resp = casa(p["lugar"], cat, tem)
        p["responde"] = resp or None
        p["lacuna"] = casa(p["lugar"], cat, lacuna_de) or None
    return pautas


def monta(lugares=None, com_noticia=True):
    """Roda a escuta nos lugares e cruza com o banco."""
    import datetime
    alvo = lugares or LUGARES
    todas, sondadas, alheias = [], 0, 0
    for lg in alvo:
        pautas, n, alh = escuta_lugar(lg["lugar"], lg["busca"],
                                      lg["nucleo"], lg["uf"])
        sondadas += n
        alheias += alh
        if com_noticia:
            pautas += escuta_noticia(lg["lugar"], lg["busca"],
                                     lg["nucleo"], lg["uf"])
        todas += junta_eventos(pautas, lg["nucleo"])

    relatorios = []
    for arq in ("relatorios.json", "relatorios-semente.json"):
        caminho = os.path.join(DADOS, arq)
        if os.path.exists(caminho):
            with io.open(caminho, encoding="utf-8") as f:
                relatorios.append(json.load(f))
    todas = cruza(todas, relatorios)

    # A conferência final da trava. Não basta o monta_pauta ter recusado na
    # criação: o cruzamento mexe nas pautas depois, e uma linha distraída
    # ali poderia acrescentar o campo que o docs/42 H.2 proíbe.
    for p in todas:
        proibida = set(p) & _PROIBIDAS
        if proibida:
            raise SystemExit(
                "ESCUTA ESCREVEU %s, e nao pode (docs/42 H.2): rede social "
                "e autocomplete sao fonte de PERGUNTA, nunca de resposta."
                % ", ".join(sorted(proibida)))

    descobertas = [p for p in todas if p["descoberta"]]
    return {
        "gerado_em": datetime.date.today().isoformat(),
        "pautas": todas,
        "lugares": [l["lugar"] for l in alvo],
        "resumo": {
            "frases_sondadas": sondadas,
            "xaras_recusados": alheias,
            "pautas": len(todas),
            "descobertas": len(descobertas),
            "com_resposta": len([p for p in todas if p["responde"]]),
            "sem_resposta": len([p for p in todas if not p["responde"]]),
            "sobre_lacuna": len([p for p in todas if p["lacuna"]]),
        },
        "fontes": [
            {"nome": "DuckDuckGo autocomplete", "o_que": "a redação exata da "
             "dúvida, agregada de muita gente", "pessoas": False},
            {"nome": "Google Notícias (RSS)", "o_que": "o que aconteceu e os "
             "veículos noticiaram", "pessoas": False},
        ],
        "fechadas": [
            {"canal": "X / Twitter", "porque": "API paga e cara"},
            {"canal": "Facebook e Instagram", "porque": "sem API pública para "
             "conteúdo de grupo; raspar fere os termos de uso"},
            {"canal": "Reddit", "porque": "a rede deste ambiente não o alcança"},
            {"canal": "Google autocomplete", "porque": "o endpoint responde, "
             "mas devolve lista vazia — não se finge que funcionou"},
        ],
    }


if __name__ == "__main__":
    d = monta()
    base = os.path.join(DADOS, "escuta")
    texto = json.dumps(d, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.ESCUTA = " + texto + ";\n")
    r = d["resumo"]
    print("gravado: site/dados/escuta.json e .js")
    print("  %d frases sondadas, %d xarás recusados" %
          (r["frases_sondadas"], r["xaras_recusados"]))
    print("  %d pautas (%d descobertas por prefixo neutro ou notícia)" %
          (r["pautas"], r["descobertas"]))
    print("  %d o banco já responde · %d viram pauta de captação" %
          (r["com_resposta"], r["sem_resposta"]))
    for p in d["pautas"]:
        print("   [%-16s] %-60s %s" % (
            p["categoria"] or "sem categoria", p["frase"][:60],
            "RESPONDE" if p["responde"] else ("lacuna" if p["lacuna"] else "—")))
