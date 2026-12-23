# -*- coding: utf-8 -*-
"""A pauta da reunião de janeiro com o Fábio.

O projeto nasceu no Hackathon de Mineração do II SIMPEI, e o Fábio é o
mentor. A reunião de janeiro é pré-MVP: não é uma entrega, é a conversa em
que quatro perguntas que nós dois não resolvemos sozinhos ganham resposta.

TRÊS DECISÕES DE FORMATO, e o motivo de cada uma:

1. MOSTRAR ANTES DE EXPLICAR. A primeira metade não tem slide: tem tela.
   Quem explica primeiro pede confiança; quem mostra primeiro a dispensa.

2. COMEÇAR PELA FRASE DELE. O Fábio disse que deixou de ir a Mariana
   porque achou que a barragem destruiu a cidade. A escuta provou que esse
   medo não é só dele -- está no autocomplete -- e o banco responde com
   fonte. É a demonstração mais curta possível do produto inteiro, e usa o
   que o próprio interlocutor trouxe.

3. DIZER O QUE NÃO ENTRA. Nove das treze decisões esperam venda ou escala.
   Listá-las como fora da pauta protege o tempo das quatro que importam.

Os números e os links saem do banco e do próprio site, conferidos aqui: uma
pauta que cita um número errado na frente do mentor custa mais do que o
trabalho de gerá-la.
"""

import datetime
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
DADOS = os.path.join(RAIZ, "site", "dados")
SITE = os.path.join(RAIZ, "site")

# Os blocos, em minutos. 60 no total, com folga de 5 no fim.
BLOCOS = (
    ("mostrar", "Mostrar", 18,
     "Sem slide e sem introdução. Abrir a tela e deixar ela falar."),
    ("perguntar", "As quatro perguntas", 30,
     "Uma de cada vez, com o material aberto na frente."),
    ("combinar", "Combinar", 7,
     "O que sai daqui, e quem faz o quê."),
)

MOMENTOS = [
 {"bloco": "mostrar", "min": 3, "abre": "escuta.html",
  "titulo": "A frase que ele mesmo disse",
  "fala": "“Fábio, você me disse que deixou de ir a Mariana porque achou "
          "que a barragem destruiu a cidade. Eu fui procurar se era só "
          "você.”",
  "mostra": "No autocomplete, quem digita “mariana mg é” recebe "
            "“mariana mg desastre” como sugestão. O medo é de muita gente, "
            "e está escrito.",
  "porque": "Começa pelo que ele trouxe. Ninguém precisa acreditar em nós "
            "para acreditar na própria frase."},

 {"bloco": "mostrar", "min": 4, "abre": "relatorio.html",
  "titulo": "O que o banco responde",
  "fala": "“E esta é a resposta que a gente dá, com a fonte do lado.”",
  "mostra": "{barragens} barragens de dano potencial alto em Mariana, "
            "cadastro do SNISB/ANA, consultado em {data_snisb}. "
            "A sede está fora da mancha de inundação simulada.",
  "porque": "Mostra o produto inteiro em dez segundos: um número, uma "
            "fonte, uma data. É o que nenhum post de rede social tem."},

 {"bloco": "mostrar", "min": 4, "abre": "relatorio-pago.html",
  "titulo": "O que o turista leva no bolso",
  "fala": "“Isto imprime em quatro folhas e funciona sem internet.”",
  "mostra": "A ficha de viagem de R$ 9,90, com o mapa, os telefones e o "
            "que fazer — e a página que recusa a venda onde a gente sabe "
            "pouco demais.",
  "porque": "A recusa impressiona mais que a venda: é a prova de que o "
            "produto não enche linguiça."},

 {"bloco": "mostrar", "min": 4, "abre": "aula/esquistossomose.html",
  "titulo": "O que a escola usa",
  "fala": "“E a mesma informação vira aula.”",
  "mostra": "Uma aula que desmonta um boato real passo a passo, com a "
            "norma do Ministério da Saúde em cada elo.",
  "porque": "Abre a porta de um comprador institucional sem precisar de "
            "um aplicativo de loja."},

 {"bloco": "mostrar", "min": 3, "abre": "lacunas.html",
  "titulo": "O que a gente NÃO sabe",
  "fala": "“E esta é a parte que ninguém mostra numa reunião.”",
  "mostra": "{perguntas} perguntas abertas em {lugares} lugares. "
            "{universais} delas ninguém no país responde — nem o governo.",
  "porque": "Declarar a lacuna é o diferencial do produto, e é a ponte "
            "natural para a primeira pergunta."},

 # ---- as quatro perguntas -------------------------------------------
 {"bloco": "perguntar", "min": 8, "abre": "decisoes.html",
  "titulo": "Vale perseguir o “Hogarfax brasileiro”?",
  "fala": "“Comprar casa em Ouro Preto reusa tudo isto: barragem, mancha, "
          "declividade, rotas. E quem compra uma casa de R$ 400 mil paga "
          "R$ 180 por um laudo sem pestanejar. É o único caminho que eu vi "
          "em que a conta fecha.”",
  "mostra": "O que eu quero dele: se o mercado aceita, e qual é o risco "
            "jurídico de informar risco a quem compra imóvel.",
  "porque": "É a pergunta de maior consequência da reunião, e a que um "
            "mentor responde muito melhor do que nós dois."},

 {"bloco": "perguntar", "min": 8, "abre": "decisoes.html",
  "titulo": "Dá para cobrar por um lugar que é {pior}% lacuna?",
  "fala": "“A ficha de {pior_lugar} é {pior}% lacuna. A de {melhor_lugar}, "
          "{melhor}%. Hoje as duas custariam os mesmos R$ 9,90.”",
  "mostra": "A barra com os {total_lugares} lugares lado a lado. A peça "
            "paga já recusa a venda onde sabe pouco; falta saber onde "
            "fica o corte.",
  "porque": "Uma tela responde sozinha. Não precisa de defesa, precisa de "
            "opinião de quem já vendeu alguma coisa."},

 {"bloco": "perguntar", "min": 7, "abre": "aula/esquistossomose.html",
  "titulo": "Quem compra a aula — e exige BNCC?",
  "fala": "“A aula está pronta. Alinhar à BNCC é trabalho de dias, e eu "
          "não sei se alguém exige isso de verdade.”",
  "mostra": "O que eu quero dele: um nome. Secretaria, escola, instituto — "
            "alguém para quem perguntar.",
  "porque": "Saber quem compra responde a pergunta da BNCC de graça. "
            "Fazer o alinhamento antes é construir no escuro."},

 {"bloco": "perguntar", "min": 7, "abre": "lacunas.html",
  "titulo": "A wikipédia das lacunas faz parte da tese?",
  "fala": "“Se a resposta for sim, alguém tem que ler o que chega. Fila "
          "sem moderador vira feed, e feed sobre risco é o problema que a "
          "gente nasceu para resolver.”",
  "mostra": "Hoje a caixa está desligada e a página diz que está. "
            "Ligá-la é uma decisão, não um botão.",
  "porque": "Define se a parte colaborativa é produto ou é demonstração."},

 # ---- combinar -------------------------------------------------------
 {"bloco": "combinar", "min": 4, "abre": "",
  "titulo": "O que sai daqui",
  "fala": "“Das quatro, quais a gente fecha hoje?”",
  "mostra": "Anotar a resposta de cada uma e quem faz o quê. As que não "
            "fecharem viram pergunta para a próxima.",
  "porque": "Reunião sem registro vira reunião repetida."},

 {"bloco": "combinar", "min": 3, "abre": "apresentacao.html",
  "titulo": "O que a gente pede",
  "fala": "“Precisamos de um nome: alguém para quem mostrar isto.”",
  "mostra": "Um contato vale mais do que um elogio, e é a coisa mais "
            "barata que um mentor pode dar.",
  "porque": "Sair com um contato transforma a reunião seguinte."},
]

# O que o Fábio provavelmente pergunta, e a resposta curta.
DIFICEIS = [
 {"p": "“Quem paga por isso?”",
  "r": "Ainda não sabemos, e é a pergunta 1 da pauta. O que sabemos: "
       "turista paga pouco e uma vez; quem tem obrigação legal de informar "
       "paga mais e todo mês.",
  "cuidado": "Não inventar um comprador. Dizer que está em aberto é mais "
             "forte do que chutar."},
 {"p": "“Isso já não existe?”",
  "r": "Existe para imóvel nos EUA e na Espanha (Hogarfax) e para "
       "empresa com funcionário viajando (Safeture, International SOS). "
       "Risco natural por lugar, em português, com a lacuna declarada: "
       "não achamos.",
  "cuidado": "Nunca dizer “não existe concorrente”. Dizer o que existe, e "
             "onde a diferença está."},
 {"p": "“E se o dado estiver errado?”",
  "r": "Todo número tem fonte nomeada e data. O que não temos aparece "
       "como lacuna em vez de ser preenchido com estimativa. Um erro "
       "nosso é rastreável até a origem.",
  "cuidado": "Mostrar a tela da lacuna aqui, não explicar."},
 {"p": "“Vocês não assumem responsabilidade legal?”",
  "r": "Não emitimos alerta, não substituímos sirene, Defesa Civil nem "
       "o plano de emergência da barragem — e isso está escrito em cada "
       "peça, não no rodapé.",
  "cuidado": "É o ponto que mais gente erra. A frase tem que sair pronta."},
]

FORA = ("CNPJ e Open-Meteo (só quando houver venda)",
        "o “sim” da ODbL (só quando vender a partir do OSM)",
        "a busca de lugar e o revisor de inglês/espanhol (só passando de "
        "{total_lugares} lugares)",
        "as quatro melhorias de banco (nada quebra sem elas)",
        "a marca e o nome (recusados em dezembro, reabertos sem pressa)")


def numeros():
    d = _le("decisoes.json") or {}
    n = dict(d.get("numeros") or {})
    lac = _le("lacunas.json") or {}
    n["perguntas"] = lac.get("total_lacunas", 0)
    n["lugares"] = lac.get("total_lugares", 0)
    n["total_lugares"] = len(n.get("cobertura") or [])
    # o campo é "em_todos"; a primeira versão inventou um nome de campo e
    # a conta deu zero calado -- o número verdadeiro é 7. Daí a trava
    # abaixo: um zero aqui é quase sempre o campo errado, não a verdade.
    n["universais"] = sum(1 for t in (lac.get("tipos") or [])
                          if t.get("em_todos"))
    n["barragens"], n["data_snisb"] = _barragens()
    return n


def _le(arq):
    caminho = os.path.join(DADOS, arq)
    if not os.path.exists(caminho):
        return None
    with io.open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _barragens():
    """O número de Mariana, lido do banco -- nunca digitado na pauta."""
    for arq in ("relatorios.json", "relatorios-semente.json"):
        d = _le(arq)
        if not d:
            continue
        for r in d.get("relatorios", []):
            if not r["lugar"].startswith("Mariana"):
                continue
            for a in r.get("afirmacoes", []):
                if a.get("molde") == "barragens_no_municipio":
                    return a.get("numero"), _data_br(
                        (a.get("fonte") or {}).get("data"))
    return None, None


def _data_br(iso):
    """2026-12-22 -> 22/12/2026. A pauta é lida em voz alta."""
    if not iso or len(iso) < 10:
        return iso
    a, m, d = iso[:10].split("-")
    return "%s/%s/%s" % (d, m, a)


def monta():
    n = numeros()
    faltando = [c for c in ("barragens", "data_snisb", "perguntas",
                            "lugares", "universais", "pior", "melhor")
                if not n.get(c)]
    if faltando:
        raise SystemExit(
            "a pauta cita %s e o banco não tem: conferir antes de gerar"
            % ", ".join(faltando))
    fora = []
    for m in MOMENTOS:
        m = dict(m)
        for campo in ("titulo", "fala", "mostra", "porque"):
            m[campo] = m[campo].format(**n)
        if m["abre"] and not os.path.exists(os.path.join(SITE, m["abre"])):
            raise SystemExit("a pauta manda abrir %s, que não existe"
                             % m["abre"])
        fora.append(m)
    return {
        "gerado_em": datetime.date.today().isoformat(),
        "numeros": n,
        "blocos": [{"id": i, "titulo": t, "min": mm, "sub": s}
                   for i, t, mm, s in BLOCOS],
        "momentos": fora,
        "dificeis": DIFICEIS,
        "fora": [f.format(**n) for f in FORA],
        "minutos": sum(m["min"] for m in fora),
    }


if __name__ == "__main__":
    d = monta()
    base = os.path.join(DADOS, "pauta")
    texto = json.dumps(d, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.PAUTA = " + texto + ";\n")
    n = d["numeros"]
    print("gravado: site/dados/pauta.json e .js")
    print("  %d momentos, %d minutos" % (len(d["momentos"]), d["minutos"]))
    print("  Mariana: %s barragens (SNISB %s)"
          % (n["barragens"], n["data_snisb"]))
    print("  lacunas: %d perguntas, %d universais"
          % (n["perguntas"], n["universais"]))
    for b in d["blocos"]:
        q = [m for m in d["momentos"] if m["bloco"] == b["id"]]
        print("  %-10s %2d min previstos, %2d nos momentos"
              % (b["id"], b["min"], sum(m["min"] for m in q)))
