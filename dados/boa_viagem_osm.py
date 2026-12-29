#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Capta a costa, a orla e a areia de Boa Viagem no OpenStreetMap.

POR QUE ESTE ARQUIVO EXISTE

O cartao "se voce for a praia" precisa de um minimapa, e o minimapa
precisa da praia. Desenhar uma curva que "parece" Boa Viagem seria
exatamente o que este projeto acusa os outros de fazer -- e logo no
cartao que fala de tubarao, onde a posicao da agua e o conteudo.

Entao a linha da costa vem do OSM, ponto por ponto, como ja vem a
trilha do Itacolomi e a rua de Antonio Pereira.

O QUE O DADO E, E O QUE ELE NAO E

E o que o OpenStreetMap tem: colaborador mapeia, colaborador erra, e a
linha pode estar desatualizada. Serve para dizer ONDE E O MAR e ONDE E
A AREIA num desenho de 300 px. Nao serve, e nao e usado, para dizer a
que distancia da arrebentacao alguem esta.

NENHUMA ZONA DE ATAQUE E DESENHADA. O banco tem 25 ocorrencias com ano
e atividade; nao tem, e ninguem publica, o ponto de cada uma. Marcar
"aqui e perigoso" num trecho de praia seria inventar o dado mais
delicado da ficha. O simbolo do tubarao fica sobre a agua da praia
inteira, que e o que a serie de fato diz.

Licenca: ODbL 1.0 (c) colaboradores do OpenStreetMap. Guardamos aqui o
recorte do bairro -- uso em produto derivado, atribuido na tela.

Uso:
    python3 -I dados/boa_viagem_osm.py
"""

import io
import json
import os
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from relatorio import pega_json, OVERPASS  # noqa: E402

# A caixa do bairro, com folga para a costa entrar inteira no quadro.
# Boa Viagem vai do Pina (norte) a Piedade (sul, ja em Jaboatao).
CAIXA = (-8.155, -34.915, -8.085, -34.878)

CONSULTA = """[out:json][timeout:90];
(
  way[natural=coastline](%s,%s,%s,%s);
  way[natural=beach](%s,%s,%s,%s);
  relation[natural=beach](%s,%s,%s,%s);
  way[highway~"^(primary|secondary|tertiary|residential)$"](%s,%s,%s,%s);
);
out geom;""" % (CAIXA * 4)

SAIDA = os.path.join(AQUI, "..", "dados-brutos", "boa-viagem-osm.json")


def busca():
    erros = []
    for base in OVERPASS:
        try:
            return pega_json(base + "?data=" + urllib.parse.quote(CONSULTA))
        except Exception as e:                                   # noqa: BLE001
            erros.append("%s: %s" % (base.split("/")[2], e))
    raise SystemExit("nenhum espelho do Overpass respondeu:\n  "
                     + "\n  ".join(erros))


def main():
    d = busca()
    el = d.get("elements", [])
    tipos = {}
    for e in el:
        t = e.get("tags", {})
        k = t.get("natural") or t.get("highway") or "?"
        tipos[k] = tipos.get(k, 0) + 1

    pacote = {
        "fonte": "OpenStreetMap",
        "licenca": "ODbL 1.0 (c) colaboradores do OpenStreetMap",
        "caixa": list(CAIXA),
        "consulta": CONSULTA,
        "limite": ("colaborativo: pode estar desatualizado. Serve para "
                   "situar mar e areia no desenho, nao para medir "
                   "distancia da arrebentacao."),
        "elements": el,
    }
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(pacote, f, ensure_ascii=False, separators=(",", ":"))

    print("   %d feicoes" % len(el))
    for k in sorted(tipos):
        print("     %-12s %d" % (k, tipos[k]))
    print("   %s (%d KB)" % (os.path.relpath(SAIDA, os.path.join(AQUI, "..")),
                             os.path.getsize(SAIDA) // 1024))


if __name__ == "__main__":
    main()
