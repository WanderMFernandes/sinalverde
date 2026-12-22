"""Números de emergência por país, lidos na fonte oficial.

Captado em 10/12/2026 com a skill `captacao-de-afirmacao`, para os países dos
cinco lugares do protótipo. Nível 2 (nacional oficial) pela regra do
`docs/42`: existe porque aquele país publicou, e em outro país não existiria.

CADA ENTRADA GUARDA A CITAÇÃO LITERAL. Sem ela não há número -- há lembrança.

Sobre `licenca`: nenhuma das três páginas oficiais concede licença de reuso
para banco derivado, e o gov.br chega a dizer as duas coisas na mesma página.
Por isso tudo aqui ficou barrado até 10/12/2026, quando o Wander decidiu criar
`afirmacao.FATO_PUBLICADO` -- o estado para o número que um órgão oficial
divulga justamente para que as pessoas saibam. A frase que vai para a tela é
nossa, montada do nosso molde; o número é deles.

Não é passe livre, e a diferença está em COMPILAÇÃO contra FATO: a base do
OpenStreetMap continua sob ODbL, porque ali copiaríamos o banco deles. Aqui
dizemos um telefone. `publicavel()` ainda exige URL da fonte, citação literal
na nota, e que O NÚMERO APAREÇA DENTRO DA CITAÇÃO.

O raciocínio por fonte está em cada entrada abaixo, e não é o mesmo nas três.
"""

# Locuções de serviço nos três idiomas. A concordância mora DENTRO do valor,
# que por isso é a locução inteira com artigo -- a regra 5 de `moldes.py`.
SERVICO = {
    "medico": {"pt": "o socorro médico",
               "en": "medical emergencies",
               "es": "la emergencia médica"},
    "policia": {"pt": "a polícia",
                "en": "the police",
                "es": "la policía"},
    "bombeiros": {"pt": "os bombeiros",
                  "en": "the fire service",
                  "es": "los bomberos"},
    "bombeiros_medico": {"pt": "os bombeiros e o socorro médico",
                         "en": "the fire and ambulance service",
                         "es": "los bomberos y la emergencia médica"},
    "defesa_civil": {"pt": "a defesa civil",
                     "en": "civil defence",
                     "es": "la defensa civil"},
    "policia_rodoviaria": {"pt": "a polícia rodoviária",
                           "en": "the highway police",
                           "es": "la policía de carreteras"},
    "policia_civil": {"pt": "a polícia civil",
                      "en": "the civil police",
                      "es": "la policía civil"},
}

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)   # -I tira o diretório do script do sys.path

from afirmacao import FATO_PUBLICADO as _FATO   # noqa: E402

# país ISO-3166 alfa-2 -> lista de (serviço, telefone, fonte, citação literal)
PAIS = {
    "br": {
        "fonte": {
            "nome": {"pt": "Ministério da Saúde — SAMU 192",
                     "en": "Ministry of Health (Brazil) — SAMU 192",
                     "es": "Ministerio de Salud (Brasil) — SAMU 192"},
            "url": "https://www.gov.br/saude/pt-br/composicao/saes/samu-192",
            "data": "2026-12-10",
        },
        # A página traz DUAS declarações que se contradizem: um selo de
        # Creative Commons Atribuição-SemDerivações 3.0 e, no rodapé,
        # "Todos os direitos reservados". SemDerivações (ND) morderia o que
        # fazemos SE estivéssemos reusando o texto deles -- e não estamos: a
        # frase é do nosso molde, em três idiomas que a página não tem. O que
        # tomamos é o número, que o Ministério da Saúde publica para que as
        # pessoas liguem. Por isso FATO_PUBLICADO, e não a licença da página:
        # a contradição dela continua sem ser resolvida por nós, e deixou de
        # ser a pergunta.
        "licenca": _FATO,
        "numeros": [
            ("medico", "192",
             "O serviço é gratuito , acessado pelo número 192 , funciona 24 "
             "horas por dia e 07 dias por semana"),
        ],
        # 190 e 193 continuam FORA desta entrada, e por um motivo que não é
        # o de 10/12/2026. Naquela data eles não tinham sido achados em lugar
        # nenhum; em 22/12/2026 foram achados -- mas numa página ESTADUAL, e
        # esta entrada é a federal. Misturar as duas faria a citação não bater
        # com a URL, que é justamente o que `PAIS_EXTRA` existe para evitar.
        # Eles estão lá embaixo, com a fonte que de fato os publica.
        "nota_lacuna": ("190, 193 e 197 não estão nesta página do gov.br: "
                        "vêm do portal do Governo de Minas"),
    },
    "jp": {
        "fonte": {
            "nome": {"pt": "Japan National Tourism Organization (JNTO)",
                     "en": "Japan National Tourism Organization (JNTO)",
                     "es": "Japan National Tourism Organization (JNTO)"},
            "url": "https://www.jnto.go.jp/emergency/eng/mi_guide.html",
            "data": "2026-12-10",
        },
        # Rodapé: "Copyright © Japan Tourism Agency. All Rights Reserved."
        # Nenhuma concessão de reuso -- e nenhuma é necessária para dizer que
        # o telefone dos bombeiros no Japão é 119. A agência oficial de
        # turismo publica isso em inglês para o visitante estrangeiro: é o
        # caso mais puro de fato divulgado para ser sabido.
        "licenca": _FATO,
        "numeros": [
            ("bombeiros_medico", "119",
             "Fire Department — When there is a fire or traffic accident. "
             "When someone is seriously sick or injured. 119"),
            ("policia", "110",
             "Police Department — When there is a traffic accident. When a "
             "crime (robbery, assault, etc.) has been committed. 110"),
        ],
    },
    "pe": {
        "fonte": {
            "nome": {"pt": "Policía Nacional del Perú (gob.pe)",
                     "en": "National Police of Peru (gob.pe)",
                     "es": "Policía Nacional del Perú (gob.pe)"},
            "url": "https://www.gob.pe/pnp",
            "data": "2026-12-10",
        },
        # Não há página de termos: https://www.gob.pe/terminos-de-uso
        # devolve 404. Ausência de termos não é concessão, e continua não
        # sendo: não declaramos licença da página. O que publicamos é o
        # número do bloco "Números de emergencia" do portal do Estado,
        # publicado para que a população ligue.
        "licenca": _FATO,
        "numeros": [
            ("policia", "105", "Números de emergencia — Policía Nacional "
                               "del Perú: 105"),
            ("bombeiros", "116", "Números de emergencia — Bomberos: 116"),
            ("policia_rodoviaria", "110",
             "Números de emergencia — Emergencia Policía Carreteras: 110"),
            ("defesa_civil", "115",
             "Números de emergencia — Defensa Civil: 115"),
        ],
    },
}

# O SAMU peruano está noutra página oficial do mesmo portal, e por isso tem
# fonte própria em vez de entrar na lista acima: misturar duas URLs numa
# fonte só faria a citação não bater com o endereço.
#
# 190, 193 E 197: A CAPTAÇÃO QUE FALTAVA, E O QUE ELA TEM DE TORTO
#
# Em 10/12/2026 estes três números ficaram de fora porque nenhuma página do
# gov.br os trazia escritos, e número de emergência de memória nós não
# publicamos -- por mais que todo brasileiro os saiba de cor. A tela 24 da
# maquete publicava essa falta, em azul, como lacuna declarada.
#
# Em 22/12/2026 a rede desta sessão foi liberada para os sites estaduais de
# Polícia Militar e Bombeiros, e a frase apareceu. Três páginas dizem:
#
#   - PMPE:  "EMERGÊNCIA POLICIAL LIGUE 190"
#   - CBMMG: "Em caso de emergência ligue 193. O CBMMG atua 24h em todo o
#             estado de Minas Gerais."
#   - Governo de MG: a frase abaixo, que liga CADA número ao SEU serviço.
#
# Escolhemos a terceira, e não as duas primeiras, por duas razões. A primeira
# é que ela atribui os três de uma vez, numa citação só, e portanto não há
# como um número sair da tela sem o serviço junto. A segunda é a honesta: as
# duas primeiras dizem "ligue", que é o verbo que a tela usa, mas uma é de
# Pernambuco e a outra de Minas -- publicar o 190 de Ouro Preto citando a PM
# de Pernambuco seria estranho na cara de quem lê.
#
# O QUE CONTINUA TORTO, E FICA ESCRITO: a fonte é ESTADUAL. 190, 193 e 197
# são números nacionais, e o que temos é o portal de um estado dizendo quem
# atende em cada um. Isso basta para publicar -- a página é oficial, a
# citação é literal e o número está dentro dela --, mas não é a mesma coisa
# que uma página federal. O nome da fonte na tela diz "Governo de Minas
# Gerais" justamente para que quem lê saiba de onde veio.
#
# A frase também descreve o acionamento PELA INTERNET (o serviço Emergência
# MG). O que tomamos dela não é o serviço de internet: é a atribuição de cada
# número, que ela declara entre parênteses.
_MG = {"nome": {"pt": "Governo de Minas Gerais — Acionar Emergência MG",
                "en": "Government of Minas Gerais — Acionar Emergência MG",
                "es": "Gobierno de Minas Gerais — Acionar Emergência MG"},
       "url": "https://www.mg.gov.br/servico/acionar-emergencia-mg",
       "data": "2026-12-22"}
_CIT_MG = ("Acionamento central do 190 ( Polícia Militar ), 197 ( Polícia "
           "Civil ) e 193 ( Corpo de Bombeiros Militar ) pela internet.")

PAIS_EXTRA = [
    ("br", "policia", "190", _CIT_MG, _MG, _FATO),
    ("br", "bombeiros", "193", _CIT_MG, _MG, _FATO),
    ("br", "policia_civil", "197", _CIT_MG, _MG, _FATO),
    ("pe", "medico", "106", "Números de emergencia — SAMU: 106",
     {"nome": {"pt": "Ministerio de Salud del Perú (gob.pe)",
               "en": "Ministry of Health of Peru (gob.pe)",
               "es": "Ministerio de Salud del Perú (gob.pe)"},
      "url": "https://www.gob.pe/minsa", "data": "2026-12-10"}, _FATO),
]


def registros(pais):
    """Devolve (servico, telefone, citacao, fonte, licenca) do país, ou []."""
    saida = []
    p = PAIS.get(pais)
    if p:
        for servico, tel, cit in p["numeros"]:
            saida.append((servico, tel, cit, p["fonte"], p["licenca"]))
    for cp, servico, tel, cit, fonte, lic in PAIS_EXTRA:
        if cp == pais:
            saida.append((servico, tel, cit, fonte, lic))
    return saida


if __name__ == "__main__":
    for pais in sorted(set(PAIS) | {p[0] for p in PAIS_EXTRA}):
        rs = registros(pais)
        lic = sum(1 for r in rs if r[4])
        print(f"{pais}: {len(rs)} números, {lic} com licença declarada")
        for servico, tel, _, f, _ in rs:
            print(f"   {servico:<20} {tel:<5} {f['url']}")
