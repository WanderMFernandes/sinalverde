# -*- coding: utf-8 -*-
"""Monta a aula de uma categoria de risco. A primeira é esquistossomose.

O marco 12 do `docs/42` pede "uma aula, uma categoria", para "provar o
formato de educação antes de vender a secretaria". O formato que a PARTE
D.1 fixou tem três partes e esta ordem:

    o que é  ->  o que a fonte oficial registra de ocorrência AQUI  ->  o que fazer

O que separa isto de qualquer cartilha é a parte do meio. Uma cartilha de
esquistossomose serve para o Brasil inteiro e por isso não responde à
pergunta que a pessoa fez, que é sobre a cachoeira onde ela vai no domingo.

REGRA QUE GOVERNA ESTE ARQUIVO (docs/44): nenhum manual de saúde inventa
procedimento. Cada passo da aula carrega `cita`, um trecho LITERAL da
diretriz do Ministério da Saúde, e o que não tem citação não entra. O teste
`testes/testa_aula.js` falha se um passo aparecer sem ela.

E O NÚMERO NÃO É O QUE PARECE
-----------------------------
A diretriz de 2024, seção 8.3:

    "A esquistossomose é doença de notificação compulsória nas áreas NÃO
     endêmicas [...] Entretanto todas as formas graves, independentemente
     da área, devem ser notificadas."
    "Nas áreas endêmicas, é utilizado o SISPCE para os registros [...]"

Minas Gerais é área endêmica: a diretriz a lista na distribuição das três
espécies de Biomphalaria e registra que o SISPCE foi implantado lá em julho
de 1995. Logo, em Mariana a notificação ao SINAN NÃO é compulsória -- só as
formas graves são.

Isso significa que o número do SINAN num município mineiro é um PISO, e não
um retrato. Dizer "nenhum caso desde 2018" seria repetir o erro que custou
três frases na ficha paga: ausência de registro lida como ausência de fato.
A aula diz o número E diz o que ele não cobre, e é por isso que a tela da
lacuna é a mais importante das nove.
"""

import datetime
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import esquisto                                                   # noqa: E402

RAIZ = os.path.dirname(AQUI)
SAIDA = os.path.join(RAIZ, "site", "dados")

FONTE = {
    "nome": "Vigilância da Esquistossomose Mansoni — Diretrizes Técnicas, 4ª ed.",
    "orgao": "Ministério da Saúde · Secretaria de Vigilância em Saúde e Ambiente",
    "ano": 2024,
    "url": ("https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/e/"
            "esquistossomose/publicacoes/vigilancia-da-esquistossomose-"
            "mansoni-2024.pdf"),
}
FONTE_SINAN = {
    "nome": "SINAN — Sistema de Informação de Agravos de Notificação",
    "orgao": "Ministério da Saúde",
    "url": "http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sinannet/cnv/esquistobr.def",
}

# Os municípios da aula. Código IBGE COMPLETO: é por ele que se casa, nunca
# pelo nome -- "Catas Altas" e "Catas Altas da Noruega" são dois municípios
# a 180 km um do outro, e o TabNet trunca os nomes em 22 caracteres.
LUGARES = [
    ("Mariana", "3140001", "onde fica a Cachoeira do Brumado"),
    ("Ouro Preto", "3146107", None),
    ("Catas Altas", "3115359", None),
]

# OS CINCO ELOS. Cada um sai de um trecho literal da diretriz, e cada um
# traz `quebra`: o que, na prática, impede aquele elo de acontecer. É a
# tela que transforma "caracol = perigo" em "a corrente tem elos".
ELOS = [
    {"id": "ovo", "titulo": "Alguém já infectado",
     "resumo": "elimina ovos nas fezes",
     "cita": "A transmissão de S. mansoni não ocorre por meio do contato "
             "direto, homem doente-homem suscetível. Também não ocorre "
             "“autoinfecção”, como em outras verminoses.",
     "secao": "2.4.2.2 Período de transmissibilidade",
     "quebra": "Quem trata a infecção para de eliminar ovos.",
     "quebra_cita": "O tratamento da esquistossomose poderá ser feito com "
                    "praziquantel.",
     "quebra_secao": "5.1.1 Praziquantel"},
    {"id": "agua", "titulo": "As fezes chegam à água",
     "resumo": "sem esgoto tratado",
     "cita": "Implantar sistemas de eliminação de dejetos e abastecimento "
             "de água.",
     "secao": "8.7 Atividades de controle",
     "quebra": "Com esgoto tratado, o ovo não chega à água.",
     "quebra_cita": "Implantar sistemas de eliminação de dejetos e "
                    "abastecimento de água.",
     "quebra_secao": "8.7 Atividades de controle"},
    {"id": "miracidio", "titulo": "O ovo vira larva",
     "resumo": "e tem horas para achar um caramujo",
     "cita": "O miracídio [...] sobrevive até 24 horas na água, porém ele "
             "está viável por até 8 horas, sendo a penetração no caramujo "
             "mais efetiva nas primeiras 3 horas.",
     "secao": "2.4.1.3 Miracídio",
     "quebra": "Sem caramujo por perto em poucas horas, a larva morre.",
     "quebra_cita": "sendo a penetração no caramujo mais efetiva nas "
                    "primeiras 3 horas",
     "quebra_secao": "2.4.1.3 Miracídio"},
    {"id": "caramujo", "titulo": "O caramujo é infectado",
     "resumo": "e só depois de semanas passa a liberar larvas",
     "cita": "Da quarta à sétima semana da penetração do miracídio, o "
             "caramujo começa a liberar cercárias.",
     "secao": "2.4.1.5 Cercária",
     "quebra": "Caramujo que nunca encontrou o ovo não transmite nada.",
     "quebra_cita": "Schistosoma mansoni, para ser transmitido, necessita, "
                    "obrigatoriamente, sair do hospedeiro definitivo "
                    "(homem), passar por ciclo complementar no interior do "
                    "hospedeiro intermediário (caramujo), para que então se "
                    "torne novamente infectante para o homem.",
     "quebra_secao": "2.4.2.2 Período de transmissibilidade"},
    {"id": "pele", "titulo": "A larva entra pela pele",
     "resumo": "de quem está na água",
     "cita": "A esquistossomose é doença de veiculação hídrica cuja "
             "transmissão ocorre quando o indivíduo suscetível entra em "
             "contato com água doce onde existem cercárias de S. mansoni "
             "livres.",
     "secao": "2.4.2.3 Mecanismo de transmissão",
     "quebra": "Sem contato com a água do foco, não há porta de entrada.",
     "quebra_cita": "Porta de entrada no hospedeiro definitivo: pele e "
                    "mucosa dos hospedeiros definitivos.",
     "quebra_secao": "2.4.2.3 Mecanismo de transmissão"},
]

# A FRASE QUE DESARMA O BOATO. Está aqui sozinha porque é a tela 2 inteira.
SOZINHO = {
    "frase": "Schistosoma mansoni, para ser transmitido, necessita, "
             "obrigatoriamente, sair do hospedeiro definitivo (homem), "
             "passar por ciclo complementar no interior do hospedeiro "
             "intermediário (caramujo), para que então se torne novamente "
             "infectante para o homem.",
    "secao": "2.4.2.2 Período de transmissibilidade",
    "palavra": "obrigatoriamente",
}

# O RELÓGIO. Hora em que a cercária é liberada, pela diretriz de 2024.
RELOGIO = {
    "de": 11, "ate": 15,
    "cita": "Na natureza, essa liberação ocorre geralmente no horário entre "
            "11 e 15 horas, período em que a luminosidade e a temperatura "
            "são as mais adequadas para a ocorrência do fenômeno.",
    "secao": "2.4.1.5 Cercária",
}

# O QUE FAZER. Cada passo com citação -- docs/44: nada é inventado aqui.
PASSOS = [
    {"icone": "agua", "titulo": "Em área de foco, evite água doce parada",
     "detalhe": "principalmente entre 11h e 15h",
     "cita": RELOGIO["cita"], "secao": RELOGIO["secao"]},
    {"icone": "pele", "titulo": "Coceira na pele depois do contato?",
     "detalhe": "dura de 24 a 72 horas e some sozinha — mas conte ao posto",
     "cita": "Essa manifestação clínica, conhecida como dermatite "
             "cercariana, decorre da morte de cercárias que penetraram na "
             "pele e dura, em geral, 24 a 72 horas (podendo estender-se por "
             "até 15 dias).",
     "secao": "3.1.1 Formas agudas"},
    {"icone": "exame", "titulo": "O exame é de fezes, e é de graça no SUS",
     "detalhe": "a técnica que o programa usa chama-se Kato-Katz",
     "cita": "Técnica de Kato-Katz: é a técnica mais utilizada pelos "
             "programas de controle e recomendada pela Organização Mundial "
             "da Saúde.",
     "secao": "4.1.1 Pesquisa de ovos de S. mansoni nas fezes"},
    {"icone": "remedio", "titulo": "Tem tratamento, e é dose única",
     "detalhe": "o remédio se chama praziquantel",
     "cita": "em dose única de 50 mg/kg de peso para adultos e de 60 mg/kg "
             "de peso para crianças",
     "secao": "5.1.1 Praziquantel"},
]

# A LACUNA. O que o número NÃO cobre, dito com a citação que prova.
LACUNA = {
    "titulo": "Este número é um piso, não um retrato",
    "porque": "Em área endêmica — e Minas é — notificar ao SINAN só é "
              "obrigatório para as formas graves.",
    "cita": "A esquistossomose é doença de notificação compulsória nas "
            "áreas não endêmicas, conforme a Portaria n.º 217, de 1º de "
            "março de 2023 [...] Entretanto todas as formas graves, "
            "independentemente da área, devem ser notificadas.",
    "secao": "8.3 Notificação",
    "onde_mora_o_resto": "Nas áreas endêmicas o registro vai para o SISPCE, "
                         "outro sistema — que a gente ainda não leu.",
    "cita2": "Nas áreas endêmicas, é utilizado o SISPCE para os registros "
             "de dados operacionais dos inquéritos coproscópicos, "
             "epidemiológicos e de malacologia.",
    "secao2": "8.3.1 Sistema de informação do PCE para as áreas endêmicas",
}


# AS SEÇÕES, CONFERIDAS UMA A UMA NO PDF EM 23/12/2026.
#
# Existe porque três delas estavam erradas na primeira versão: eu escrevi
# "4.1 Fase aguda", "4.2 Diagnóstico laboratorial" e "8.7 Objetivos do
# programa" de cabeça, pelo assunto do trecho, em vez de ler o sumário. Os
# três números existem na diretriz e apontam para outro conteúdo -- o que é
# pior do que não citar, porque quem for conferir acha a seção e não acha a
# frase, e conclui que a citação foi inventada.
#
# A citação certa com endereço errado é uma citação não verificável, e o
# teste só sabia checar que HAVIA endereço. Agora checa que o endereço é um
# destes, e um nome novo só entra aqui depois de alguém abrir o PDF.
SECOES_CONFERIDAS = {
    "2.4.1.3 Miracídio",
    "2.4.1.5 Cercária",
    "2.4.2.2 Período de transmissibilidade",
    "2.4.2.3 Mecanismo de transmissão",
    "3.1.1 Formas agudas",
    "4.1.1 Pesquisa de ovos de S. mansoni nas fezes",
    "5.1.1 Praziquantel",
    "8.3 Notificação",
    "8.3.1 Sistema de informação do PCE para as áreas endêmicas",
    "8.7 Atividades de controle",
}


def monta():
    serie = esquisto.serie_por_municipio()
    lugares = []
    for nome, codigo, nota in LUGARES:
        e = esquisto.casos_do_municipio(serie, codigo)
        if not e:
            lugares.append({"nome": nome, "codigo": codigo, "nota": nota,
                            "sem_registro": True})
            continue
        anos = {a: v for a, v in sorted(e["anos"].items())}
        com_caso = [a for a, v in anos.items() if v]
        lugares.append({
            "nome": nome, "codigo": codigo, "nota": nota,
            "nome_no_cadastro": e["nome"],
            "anos": anos, "total": e["total"],
            "primeiro": com_caso[0] if com_caso else None,
            "ultimo": com_caso[-1] if com_caso else None,
        })
    return {
        "categoria": "doenca",
        "assunto": "esquistossomose",
        "boato": "Dizem que tem um caracol na Cachoeira do Brumado.",
        "gerado_em": datetime.date.today().isoformat(),
        "fonte": FONTE, "fonte_dado": FONTE_SINAN,
        "municipios_com_registro": len(serie),
        "lugares": lugares,
        "sozinho": SOZINHO, "elos": ELOS, "relogio": RELOGIO,
        "passos": PASSOS, "lacuna": LACUNA,
        "rodape": "Isto não substitui atendimento médico — ligue 192.",
        "secoes_conferidas": sorted(SECOES_CONFERIDAS),
    }


if __name__ == "__main__":
    dados = monta()
    os.makedirs(SAIDA, exist_ok=True)
    base = os.path.join(SAIDA, "aula-esquistossomose")
    texto = json.dumps(dados, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    # .js também: a aula roda de pendrive na escola, e fetch() não funciona
    # em file:// -- a mesma razão da ficha paga.
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.AULA = " + texto + ";\n")
    for a in (".json", ".js"):
        print("gravado: site/dados/aula-esquistossomose%s (%d KB)"
              % (a, os.path.getsize(base + a) // 1024))
    for l in dados["lugares"]:
        print("  %-14s total=%-5s primeiro=%s ultimo=%s"
              % (l["nome"], l.get("total"), l.get("primeiro"), l.get("ultimo")))
