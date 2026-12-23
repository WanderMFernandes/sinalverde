# -*- coding: utf-8 -*-
"""As decisões que não são código.

O docs/42 fecha com uma lista de perguntas abertas. Quando os 14 marcos de
construção se fecharam, eu as agrupei pelo que elas travam -- e agrupei
errado, porque supus um projeto prestes a vender.

**O projeto é um protótipo.** A reunião com o Fábio é em janeiro, e é
pré-MVP. Nesse estágio o CNPJ não trava nada: protótipo não emite nota
porque protótipo não vende. Tratar "abrir o MEI" como urgente era empurrar
o projeto para um estágio em que ele não está.

Então o eixo aqui é QUANDO, não O QUE TRAVA:

  reuniao   as que valem levar ao Fábio em janeiro -- ele é mentor, e
            algumas destas são exatamente o que um mentor responde melhor
            do que nós
  vender    só quando houver venda de verdade. Até lá, decidir é adiantar
            trabalho que pode mudar
  crescer   só quando a lista passar de 25 lugares
  depois    melhoram o que existe; nada quebra sem elas

E a conclusão que o reagrupamento tornou visível: **nenhuma delas trava o
protótipo**. O que existe não é uma lista de pendências atrasadas -- é uma
pauta de reunião, mais uma fila que começa depois dela.

Os NÚMEROS saem do banco, não daqui. A recomendação de cada uma é minha e
está marcada como tal. Decidir é do Wander.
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

# O eixo é QUANDO. Não "o que trava": num protótipo, quase nada trava.
GRUPOS = (
    ("reuniao", "Levar para o Fábio em janeiro",
     "Um mentor responde estas melhor do que nós dois sozinhos."),
    ("vender", "Só quando houver venda de verdade",
     "Protótipo não emite nota porque protótipo não vende. Decidir agora é "
     "adiantar trabalho que ainda pode mudar."),
    ("crescer", "Só quando passar de 25 lugares",
     "Funciona hoje. Não funciona para mil."),
    ("depois", "Melhoram o que existe",
     "Nada quebra sem elas. O produto fica menor, só isso."),
)

DECISOES = [
 # ---- LEVAR AO FÁBIO EM JANEIRO -------------------------------------
 {"id": 14, "grupo": "reuniao", "doc": "pergunta 14 · PARTE M.6 · tarefa #51",
  "pergunta": "O “Hogarfax brasileiro” vale como caminho?",
  "trava": "“Comprar casa em Ouro Preto” reusa barragem, mancha, "
           "declividade e rotas — tudo que já existe. É o único caminho "
           "que eu vi em que o preço do relatório fecha a conta.",
  "opcoes": [
    {"t": "Perguntar ao Fábio antes de decidir", "c": "uma conversa",
     "rec": True,
     "p": "É exatamente o tipo de pergunta que um mentor responde melhor "
          "do que nós: ele conhece o mercado e a responsabilidade "
          "jurídica de informar risco a quem compra imóvel."},
    {"t": "Decidir agora, sozinho", "c": "arrisca fechar a única conta "
     "que fecha, ou abri-la sem saber o risco",
     "p": "Sem nada que force a decisão hoje, perguntar sai mais barato."},
  ],
  "sem_decidir": "Fica anotado no plano, onde já está."},

 {"id": 9, "grupo": "reuniao", "doc": "pergunta 9 · PARTE K.6",
  "pergunta": "Dá para vender um lugar que é {pior}% lacuna?",
  "trava": "A ficha de {pior_lugar} é {pior}% lacuna; a de "
           "{melhor_lugar}, {melhor}%. A peça paga JÁ recusa a venda onde "
           "sabe pouco — falta decidir onde fica o corte.",
  "opcoes": [
    {"t": "Levar o número à reunião e decidir lá", "c": "uma conversa",
     "rec": True,
     "p": "A barra de cobertura mostra a dispersão inteira numa tela. É "
          "material de reunião, e a resposta muda o produto."},
    {"t": "Fixar o piso agora", "c": "fecha o assunto; decide sem a "
     "opinião de quem já vendeu algo",
     "p": "Dá para fixar depois, com o mesmo trabalho."},
  ],
  "sem_decidir": "A ficha continua recusando Kyoto por conta própria, que "
                 "já é o comportamento certo."},

 {"id": 6, "grupo": "reuniao", "doc": "pergunta 6 · PARTE P",
  "pergunta": "Quem compraria a aula — e exige BNCC?",
  "trava": "A aula de esquistossomose está pronta, com {elos} elos e "
           "fonte em cada passo. Alinhar à BNCC é trabalho real, e eu "
           "não sei se é exigido.",
  "opcoes": [
    {"t": "Perguntar ao Fábio quem é o comprador", "c": "uma conversa",
     "rec": True,
     "p": "Saber quem compra responde se a BNCC é exigida. Fazer o "
          "alinhamento antes disso é construir no escuro."},
    {"t": "Alinhar já, preventivamente", "c": "dias de trabalho; pode "
     "não ser exigido",
     "p": "Só vale com uma secretaria já interessada."},
  ],
  "sem_decidir": "A aula segue como está, boa para mostrar e sem comprador "
                 "definido."},

 {"id": 5, "grupo": "reuniao", "doc": "pergunta 5 · PARTE R",
  "pergunta": "Quem sustenta a fila da wikipédia, se ela for parte da tese?",
  "trava": "Estão publicadas {perguntas} perguntas abertas. Elas já "
           "funcionam como demonstração; ligar a caixa de contribuição é "
           "que exige alguém lendo o que chega.",
  "opcoes": [
    {"t": "Deixar como demonstração até a reunião", "c": "nenhum; a "
     "página já admite que não envia", "rec": True,
     "p": "Num protótipo, a lista de perguntas vale pelo que mostra. "
          "Moderação só vira problema quando chega contribuição."},
    {"t": "Ligar a caixa agora, com você moderando", "c": "seu tempo, "
     "sem saber o volume",
     "p": "Faz sentido se alguém da reunião quiser contribuir na hora."},
  ],
  "sem_decidir": "A caixa continua desligada, dizendo que está."},

 # ---- SÓ QUANDO HOUVER VENDA DE VERDADE ------------------------------
 {"id": 1, "grupo": "vender", "doc": "pergunta 1",
  "pergunta": "Quando abre o CNPJ?",
  "trava": "Vender para pessoa física exige nota fiscal. Mas protótipo "
           "não emite nota porque protótipo não vende — e a reunião de "
           "janeiro é pré-MVP.",
  "opcoes": [
    {"t": "Não agora. Quando houver o primeiro comprador real",
     "c": "zero hoje; o MEI abre em um dia quando precisar", "rec": True,
     "p": "O MEI custa ~R$ 80/mês desde o dia em que abre, e abre em 24 "
          "horas. Abrir antes de ter para quem vender é pagar por uma "
          "estrutura que não está em uso."},
    {"t": "Abrir junto com a primeira proposta", "c": "~R$ 80/mês a "
     "partir daí; nada antes",
     "p": "O gatilho certo: alguém disse que compra."},
  ],
  "sem_decidir": "Nada. O protótipo não precisa dele."},

 {"id": 12, "grupo": "vender", "doc": "pergunta 12",
  "pergunta": "Quem assina a conta do Open-Meteo?",
  "trava": "É o primeiro custo fixo do projeto. O plano grátis atende os "
           "25 lugares de hoje sem apertar.",
  "opcoes": [
    {"t": "Ninguém, por enquanto", "c": "zero", "rec": True,
     "p": "A API grátis aguenta o protótipo inteiro. Quando apertar, o "
          "CNPJ provavelmente já existirá — e as duas decisões se "
          "resolvem juntas."},
    {"t": "Cartão pessoal agora", "c": "custo mensal; mistura as contas",
     "p": "Só se algum teste precisar do plano pago antes da hora."},
  ],
  "sem_decidir": "Nada quebra hoje. Quebra quando a lista de lugares "
                 "crescer."},

 {"id": 8, "grupo": "vender", "doc": "pergunta 8 · PARTE I.1",
  "pergunta": "Aceitar a ODbL na camada do OpenStreetMap?",
  "trava": "A obrigação de abrir o banco derivado nasce quando a gente "
           "VENDE a partir dele. Enquanto é protótipo e demonstração, "
           "ela não é acionada.",
  "opcoes": [
    {"t": "Aceitar, e abrir só a camada OSM quando vender", "c": "a "
     "camada OSM fica pública no dia da venda; o resto não", "rec": True,
     "p": "O que nos distingue é o Nível 2 e 3 — cadastro oficial e campo "
          "nosso. A camada OSM não é o produto, e abri-la não custa "
          "vantagem."},
    {"t": "Não usar OSM como fonte de POI", "c": "nada a abrir; perde "
     "hospital, escola e ponto de referência fora do CNES",
     "p": "Empobrece a ficha para guardar o que não é nosso."},
  ],
  "sem_decidir": "A camada fica como está, usada e creditada."},

 # ---- SÓ QUANDO PASSAR DE 25 LUGARES ---------------------------------
 {"id": 10, "grupo": "crescer", "doc": "pergunta 10 · PARTE I.2",
  "pergunta": "A busca de lugar é índice nosso ou provedor pago?",
  "trava": "Hoje a lista de 25 lugares cabe numa tela e o Nominatim está "
           "fora (os termos dele proíbem uso assim). Com mil lugares, "
           "ninguém acha o próprio sem busca.",
  "opcoes": [
    {"t": "Índice nosso, do IBGE + GeoNames", "c": "trabalho uma vez; "
     "zero por mês", "rec": True,
     "p": "Município brasileiro é lista fechada e pública: 5 570 nomes "
          "cabem num arquivo. Combina com site estático e sem servidor."},
    {"t": "Provedor pago (Mapbox, Google)", "c": "custa todo mês, para "
     "sempre, e cresce com o uso",
     "p": "Resolve o mundo de uma vez — mais do que precisamos."},
  ],
  "sem_decidir": "A lista continua escrita à mão, que basta para 25."},

 {"id": 2, "grupo": "crescer", "doc": "pergunta 2",
  "pergunta": "Quem revisa o texto de segurança em inglês e espanhol?",
  "trava": "O molde traduzido já resolve o número ({moldes} moldes em "
           "três idiomas) — Kyoto e Cusco provam que o motor funciona. "
           "O que não tem revisão humana é o texto que orienta o que fazer.",
  "opcoes": [
    {"t": "Vender só em português até haver revisor", "c": "nenhum; "
     "adia o mercado estrangeiro", "rec": True,
     "p": "Os dois lugares de fora ficam como demonstração do motor, que "
          "é o que eles são hoje."},
    {"t": "Revisor pago por peça", "c": "custo por texto; some quando o "
     "conteúdo cresce",
     "p": "Viável para a ficha; caro para a aula."},
  ],
  "sem_decidir": "en/es seguem como demonstração, não produto."},

 # ---- MELHORAM O QUE EXISTE ------------------------------------------
 {"id": 13, "grupo": "depois", "custa": True, "doc": "pergunta 13 · PARTE M.4 · tarefa #50",
  "pergunta": "Criar o estado “verificar no local”?",
  "trava": "Hoje o banco só sabe dizer “sabemos” e “não sabemos”. Falta "
           "“isto é sabível, mas só por você, aí”.",
  "opcoes": [
    {"t": "Campo na lacuna, não estado novo", "c": "pequeno; não "
     "multiplica os testes", "rec": True,
     "p": "Um quarto estado de afirmação obrigaria a revisar as {checagens} "
          "famílias de teste que hoje passam."},
    {"t": "Quarto estado de afirmação", "c": "mais limpo no modelo; "
     "muito mais caro em teste",
     "p": "Só se aparecerem outros usos."},
  ],
  "sem_decidir": "A lacuna continua dizendo que falta, sem dizer a quem."},

 {"id": 7, "grupo": "depois", "custa": True, "doc": "pergunta 7",
  "pergunta": "Conteúdo de Nível 1 sem número entra citado?",
  "trava": "Aviso consular, recomendação de órgão, orientação de viagem: "
           "úteis e sem número. A regra atual exige número.",
  "opcoes": [
    {"t": "Entra, citado e atribuído, com molde próprio", "c": "um molde "
     "novo; nunca vira número", "rec": True,
     "p": "A ficha paga já faz isso com o texto do PAEBM: cita entre "
          "aspas e atribui. O mecanismo existe."},
    {"t": "Fica fora", "c": "nada a fazer; a ficha perde conteúdo real",
     "p": "Simples, e joga fora informação de fonte oficial."},
  ],
  "sem_decidir": "Continua fora, sem decisão registrada."},

 {"id": 4, "grupo": "depois", "doc": "pergunta 4",
  "pergunta": "A IA responde quando o banco está em silêncio?",
  "trava": "Não existe camada de conversa no protótipo, então nada "
           "depende disto hoje. Mas é a regra que a definiria.",
  "opcoes": [
    {"t": "Diz o que não sabe e aponta a fonte oficial — nunca preenche",
     "c": "nenhum; é a regra que todas as peças já seguem", "rec": True,
     "p": "A ficha, a aula e o relatório já funcionam assim. Registrar o "
          "sim agora evita construir a camada errada depois."},
    {"t": "Responde com o que encontrar na hora", "c": "parece melhor e "
     "quebra a tese inteira",
     "p": "Qualquer número sem fonte vira nosso ao sair da nossa tela."},
  ],
  "sem_decidir": "Nada hoje. Vira bloqueio no dia em que houver conversa."},

 {"id": 11, "grupo": "depois", "doc": "pergunta 11 · #8b",
  "pergunta": "Resolver a contradição de copyright da SRTM?",
  "trava": "A especificação da SRTM e a página do USGS dizem coisas "
           "diferentes sobre uso. Só importa para vender altitude fora "
           "do Brasil.",
  "opcoes": [
    {"t": "Trocar a base onde houver melhor", "c": "trabalho de "
     "captação; resolve de vez", "rec": True,
     "p": "GMTED e 3DEP não têm a contradição, e nos EUA o 3DEP é melhor. "
          "Fora deles, a SRTM continua."},
    {"t": "Conciliar por escrito com o USGS", "c": "uma consulta; "
     "resposta incerta",
     "p": "Vale se a troca de base se mostrar cara."},
  ],
  "sem_decidir": "A dúvida fica aberta, e só importa quando vender fora."},
]


def numeros():
    """Os números que sustentam as decisões, medidos do banco."""
    cob = []
    for arq in ("relatorios.json", "relatorios-semente.json"):
        caminho = os.path.join(DADOS, arq)
        if not os.path.exists(caminho):
            continue
        with io.open(caminho, encoding="utf-8") as f:
            d = json.load(f)
        for r in d.get("relatorios", []):
            tot = len(r.get("afirmacoes", []))
            if not tot:
                continue
            lac = sum(1 for a in r["afirmacoes"]
                      if d["moldes"].get(a.get("molde"), {}).get("lacuna"))
            cob.append((round(100.0 * lac / tot), r["lugar"]))
    cob.sort()
    lacunas = _conta("lacunas.json", "total_lacunas")
    placar = _le("placar.json") or {}
    aula = _le("aula-esquistossomose.json") or {}
    checagens = sum(1 for _ in os.listdir(os.path.join(RAIZ, "testes"))
                    if _.startswith("testa_"))
    return {
        "melhor": cob[0][0] if cob else 0,
        "melhor_lugar": cob[0][1] if cob else "",
        "pior": cob[-1][0] if cob else 0,
        "pior_lugar": cob[-1][1] if cob else "",
        "perguntas": lacunas,
        "elos": len(aula.get("elos", [])),
        "moldes": (placar.get("numeros") or {}).get("moldes", 0),
        "checagens": checagens,
        "cobertura": [{"pct": p, "lugar": l} for p, l in cob],
    }


def _le(arq):
    caminho = os.path.join(DADOS, arq)
    if not os.path.exists(caminho):
        return None
    with io.open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _conta(arq, chave):
    d = _le(arq) or {}
    return d.get(chave, 0)


def monta():
    n = numeros()
    fora = []
    for d in DECISOES:
        d = json.loads(json.dumps(d))     # cópia
        # TODOS os campos de texto, não só dois: a primeira versão trocava
        # as chaves em "trava" e em "p", e um "{pior}%" ficou cru no título
        # de uma decisão, na tela, publicado. Trocar em tudo e cobrar isso
        # no teste é mais barato do que lembrar a lista certa de campos.
        for campo in ("pergunta", "trava", "sem_decidir"):
            d[campo] = d[campo].format(**n)
        for o in d["opcoes"]:
            for campo in ("t", "c", "p"):
                o[campo] = o[campo].format(**n)
            o.setdefault("rec", False)
        d.setdefault("custa", False)
        fora.append(d)
    return {
        "gerado_em": datetime.date.today().isoformat(),
        "numeros": n,
        "grupos": [{"id": g, "titulo": t, "sub": s} for g, t, s in GRUPOS],
        "decisoes": fora,
    }


if __name__ == "__main__":
    d = monta()
    base = os.path.join(DADOS, "decisoes")
    texto = json.dumps(d, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.DECISOES = " + texto + ";\n")
    n = d["numeros"]
    print("gravado: site/dados/decisoes.json e .js")
    print("  %d decisões abertas" % len(d["decisoes"]))
    print("  cobertura: %s %d%% (melhor) … %s %d%% (pior)"
          % (n["melhor_lugar"], n["melhor"], n["pior_lugar"], n["pior"]))
    for g in d["grupos"]:
        q = [x for x in d["decisoes"] if x["grupo"] == g["id"]]
        print("  %-10s %d" % (g["id"], len(q)))
