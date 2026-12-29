#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A trilha do planejamento: a viagem como mapa de fases.

O PEDIDO

    "crie um design que passe a vibe que gameficamos o planejamento de
    viagens e os riscos dos lugares e como lidar com eles, como se a
    vida real fosse um mapa de um jogo"

O QUE E GAMIFICAR AQUI, E O QUE NAO E

Gamificar nao e pôr pontos em cima de uma lista. E dar ao trabalho
chato uma FORMA que a pessoa ja sabe ler. Planejar viagem com risco em
vista e, hoje, seis abas de navegador e nenhuma ordem. Um mapa de
fases diz tres coisas de graca, sem uma linha de texto:

  tem caminho      os passos vem em ordem, e um leva ao outro
  tem onde estou   da para ver o que ja foi e o que falta
  tem fim          a viagem acontece, e o bicho e o carimbo dela

O QUE NAO SE PEGA DO JOGO, e vale repetir porque e tentador:

  SEM PONTUACAO DE RISCO. Nenhuma fase diz "Ouro Preto: 3 de 5". A
  nota de risco por lugar e exatamente o que decidimos nao ter, e um
  mapa de fases e o lugar mais facil do mundo para ela entrar sem
  pedir licenca.

  SEM FASE BLOQUEADA. Ninguem fica sem ver onde tem soro porque "ainda
  nao chegou nessa fase". A forma e de jogo; o acesso nao e.

  SEM PLACAR ENTRE PESSOAS. O preparo de uma viagem nao e competicao.

A FONTE DOS SEIS PASSOS E A MESMA DO DEMO DA CAPA, lida de site/demo.js
como texto. Nao e copia: se o demo mudar de passo e a trilha continuar
a antiga, a pagina passa a contar duas historias.

Uso:
    python3 -I dados/trilha.py
"""

import io
import json
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

SITE = os.path.join(AQUI, "..", "site")

# O que cada passo do demo vira na trilha: o simbolo e o rotulo curto.
# A ordem nao esta aqui -- ela vem do demo.
FASES = {
    "n6-busca":          ("lupa", "O lugar", "Voc\u00ea digita para onde vai"),
    "n50-sua-viagem":    ("calendario", "As datas",
                          "A data decide o que vai na mala"),
    "n2-ouro-preto":     ("montanha", "O que cuidar",
                          "Cada um com a sua resposta"),
    "n15-a-mala":        ("casaco", "A mala",
                          "Com o porqu\u00ea de cada item"),
    "n25-as-barragens":  ("mapa", "O mapa",
                          "Onde fica a cidade, e onde fica o qu\u00ea"),
    "n22-onde-tem-soro": ("cruz", "O socorro",
                          "E onde tem, se precisar"),
}


def passos_do_demo():
    """Os passos do demo, na ordem, lidos de demo.js como texto."""
    with io.open(os.path.join(SITE, "demo.js"), encoding="utf-8") as f:
        fonte = f.read()
    bloco = re.search(r"var PASSOS = \[([\s\S]*?)\];", fonte)
    if not bloco:
        raise SystemExit("demo.js mudou de forma: PASSOS nao foi achado")
    return [m.group(1) for m in
            re.finditer(r'\["([^"]+)",', bloco.group(1))]


def icones():
    saida = subprocess.run(
        ["/opt/node22/bin/node", "-e",
         "global.window={};require(process.argv[1]);"
         "console.log(JSON.stringify(global.window.BICHOS_ICONES))",
         os.path.join(SITE, "maquete", "dados", "bichos.js")],
        capture_output=True, text=True, check=True).stdout
    return json.loads(saida)


def _so_dentro(svg):
    corte = svg.find(">")
    return svg[corte + 1:].rsplit("</svg>", 1)[0] if corte > 0 else svg


def monta():
    """Lista de (n, chave_da_tela, icone_svg, titulo, diz)."""
    ic = icones()
    saida = []
    for n, chave in enumerate(passos_do_demo(), 1):
        if chave not in FASES:
            raise SystemExit(
                "o demo tem o passo %r e a trilha nao sabe desenha-lo. "
                "Acrescente-o a FASES em dados/trilha.py." % chave)
        simbolo, titulo, diz = FASES[chave]
        saida.append((n, chave, _so_dentro(ic[simbolo]), titulo, diz))
    return saida


def main():
    for n, chave, svg, titulo, diz in monta():
        print("   %d. %-14s %-10s %s" % (n, titulo, chave.split("-")[0], diz))
    print("\n   %d fases, na ordem do demo" % len(monta()))


if __name__ == "__main__":
    main()
