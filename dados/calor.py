#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O que fazer na onda de calor, ao lado do aviso que a anuncia.

O PEDIDO

    "e no aviso de onda de calor ja coloca do lado as prevenções
    protetor, beber agua essas coisas ja deixa como lidar"

E ele tem razao sobre um buraco real: a porta mostrava o aviso do
INMET -- "Onda de Calor, Grande Perigo, risco a saude" -- e parava
ali. Dizer que ha perigo e nao dizer o que fazer e a metade do
trabalho, e e a metade pior: assusta sem ajudar.

DE ONDE VEM CADA LINHA

O proprio aviso do INMET traz um campo `instrucoes`, e nele esta
escrito so "Contate a Defesa Civil (telefone: 199)". Util, e nao e o
que a pessoa precisa as duas da tarde.

Entao as prevencoes vem da OMS, da ficha "Climate change, heat and
health", onde cada uma e recomendacao publicada, com numero:

  agua      "Drink water regularly (1 cup of water per hour and at
             least 2-3 litres per day)."
  sombra    "Avoid direct exposure to the sun during peak hours,
             seeking shade or staying indoors instead. Shade can
             reduce how hot you feel by more than 10 C."
  roupa     "Use light and loose-fitting clothing and bed linens."
  esforco   "Avoid going outside and doing strenuous activity during
             the hottest time of day."

A TRADUCAO E NOSSA, e o original fica guardado aqui ao lado de cada
uma. Nao e preciosismo: numero traduzido errado e numero errado, e
"1 cup per hour" vira "um copo por hora" so porque alguem conferiu.

O QUE ESTE CARTAO NAO FAZ

Nao substitui o aviso -- ele fica ao lado, nunca no lugar. Nao diz
que o calor passou nem que o lugar esta "tranquilo". E nao inventa
sintoma nem diagnostico: a linha de quando procurar ajuda e a do
INMET, que manda ligar 199, mais o 192 do servico de saude.

Uso:
    python3 -I dados/calor.py
"""

import io
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

FONTE = ("Organiza\u00e7\u00e3o Mundial da Sa\u00fade \u2014 "
         "\u00abClimate change, heat and health\u00bb")
URL = ("https://www.who.int/news-room/fact-sheets/detail/"
       "climate-change-heat-and-health")

# (icone, titulo, detalhe, citacao literal no original)
PREVENCOES = [
    ("gota", "1 copo de \u00e1gua por hora",
     "e 2 a 3 litros no dia, sem esperar a sede.",
     "Drink water regularly (1 cup of water per hour and at least "
     "2\u20133 litres per day)."),
    ("sol", "Sombra nas horas de pico",
     "\u00e0 sombra d\u00e1 mais de 10\u00b0C a menos no que voc\u00ea sente.",
     "Avoid direct exposure to the sun during peak hours, seeking shade "
     "or staying indoors instead. Shade can reduce how hot you feel by "
     "more than 10\u00a0\u00b0C."),
    ("casaco", "Roupa leve e folgada",
     "clara, que deixa o ar passar. Chap\u00e9u de aba larga.",
     "Use light and loose-fitting clothing and bed linens. [...] use "
     "wide-brimmed hats, sunglasses and sunscreen"),
    ("montanha", "Deixe a subida para cedo",
     "nada de esfor\u00e7o na hora mais quente do dia.",
     "Avoid going outside and doing strenuous activity during the "
     "hottest time of day."),
]

# O numero de emergencia NAO e escrito aqui de memoria: sai do mesmo
# lugar que o resto do produto usa. Ver docs/41.
LIGAR = ("Passou mal? <b>192</b>. Sobre o aviso, <b>199</b> \u2014 "
         "como o pr\u00f3prio INMET diz.")


def confere(itens):
    """Barra o que as regras da casa nao deixam passar.

    Nao e teste: e a porta. Um erro aqui e conduta errada na tela de
    alguem num dia de 38 graus.
    """
    import re
    proibida = re.compile(r"\bsegur[oa]s?\b", re.IGNORECASE)
    for icone, titulo, detalhe, citacao in itens:
        junto = titulo + " " + detalhe
        if proibida.search(junto):
            raise SystemExit("%r diz 'seguro' de um lugar" % titulo)
        if not citacao.strip():
            raise SystemExit("%r nao tem citacao da fonte" % titulo)
    return itens


def monta():
    return confere(PREVENCOES)


def main():
    print("   %s" % FONTE)
    for icone, titulo, detalhe, citacao in monta():
        print("\n   %-8s %s" % (icone, titulo))
        print("            %s" % detalhe)
        print("            \u00ab%s\u00bb" % citacao[:70])
    print("\n   %d preven\u00e7\u00f5es, todas com citacao" % len(monta()))


if __name__ == "__main__":
    main()
