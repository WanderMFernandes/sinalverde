#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Checagens de qualidade do mapa. Roda antes de publicar.

Cada checagem aqui existe porque o erro correspondente JA ACONTECEU neste
projeto e nao deu erro nenhum na hora: o mapa continuou abrindo, com o dado
errado. Sao as checagens que transformam "o mapa abriu" em "o mapa esta certo".

    python3 -I dados/qa_mapa.py
"""

import json
import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(RAIZ, "mapa")
falhas = []


def carrega(nome):
    with open(os.path.join(MAPA, nome), encoding="utf-8") as f:
        return json.load(f)


def ok(cond, msg):
    print(("  ok   " if cond else "  FALHA ") + msg)
    if not cond:
        falhas.append(msg)


# ---------------------------------------------------------------- grade RLE
def expande(g, idx):
    pos = 0
    for v, n in g["rle"]:
        if pos <= idx < pos + n:
            return v
        pos += n
    return 0


def classe_em(grades, lon, lat):
    """Classe mais severa entre todas as grades. 0 = fora de tudo."""
    pior, onde = 0, None
    for nome, g in grades.items():
        ix = int((lon - g["lon0"]) / g["celula_grau"])
        iy = int((lat - g["lat0"]) / g["celula_grau"])
        if 0 <= ix < g["nx"] and 0 <= iy < g["ny"]:
            v = expande(g, iy * g["nx"] + ix)
            if v > pior:
                pior, onde = v, nome
    return pior, onde


print("== grade de risco hidrodinamico ==")
rh = carrega("risco-hidrodinamico.json")
grades = rh["grades"]
# O RLE e [valor, comprimento]. Ja foi lido como [comprimento, valor] por
# engano, o que faz a leitura cair na celula errada sem nunca estourar indice.
for nome, g in grades.items():
    ok(sum(n for _, n in g["rle"]) == g["nx"] * g["ny"],
       "%s: soma dos comprimentos do RLE = nx*ny" % nome)

print("\n== pontos conhecidos caem onde devem ==")
# A Pinguela e ponto turistico dentro da mancha: se der 0, a projecao, o
# sinal da longitude ou a origem da grade esta errada.
v, onde = classe_em(grades, -43.467415, -20.277464)
ok(v == 6, "Cachoeira do Pinguela = H6 (deu H%d, %s)" % (v, onde))
# Estes tem de dar FORA. Se derem dentro, a grade cresceu demais.
for nome, lon, lat in [
    ("Antonio Pereira centro", -43.48292, -20.300601),
    ("Ouro Preto centro", -43.5035, -20.3856),
]:
    v, _ = classe_em(grades, lon, lat)
    ok(v == 0, "%s fora de toda mancha (deu H%d)" % (nome, v))

print("\n== pontos de encontro ==")
pe = carrega("pontos-encontro.geojson")["features"]
pub = [f for f in pe if f["properties"].get("publico")]
dentro_pub = [f for f in pub
              if classe_em(grades, *f["geometry"]["coordinates"][:2])[0]]
print("  %d pontos: %d publicos, %d internos" % (len(pe), len(pub), len(pe) - len(pub)))
# A checagem que vale: nenhum ponto de encontro DE POPULACAO dentro da
# mancha. Se um aparecer, ou o plano tem problema ou nosso pipeline tem —
# e nos dois casos ninguem publica nada antes de olhar.
ok(len(dentro_pub) == 0,
   "nenhum ponto de encontro publico dentro de mancha (%d dentro)" % len(dentro_pub))
for f in dentro_pub:
    print("      ATENCAO: %s %s" % (f["properties"]["codigo"],
                                    f["properties"].get("referencia", "")[:70]))

print("\n== marcadores de barragem ==")
mk = carrega("barragens-marcadores.json")["estruturas"]
geos = set()
for arq, campo in [("zas.geojson", "chave"), ("mancha-inundacao.geojson", "chave")]:
    for f in carrega(arq)["features"]:
        geos.add(f["properties"].get(campo))
for m in mk:
    # Dizer na tela que o plano de uma empresa nao e publico, sendo falso, e
    # o erro que o doc 30 proibe. Esta checagem e o que impede isso.
    if m["chave_geo"]:
        ok(m["paebm_publico"] is True,
           "%s tem geometria -> PAEBM publico" % m["nome"])
        ok(m["chave_geo"] in geos or m["chave_geo"].startswith("dicao"),
           "%s: chave_geo '%s' existe nas camadas" % (m["nome"], m["chave_geo"]))
    else:
        ok(m["paebm_publico"] is False,
           "%s sem geometria -> PAEBM nao publico" % m["nome"])
    ok(bool(m["nivel_emergencia"]) and bool(m["nivel_data"]),
       "%s: nivel com data de referencia" % m["nome"])

print("\n== coordenadas dentro de Minas Gerais ==")
# O bug do OUPPE002 com longitude 43,484 sem o menos (cai na Australia).
for arq in ("pontos-encontro.geojson", "sirenes.geojson", "barramentos.geojson",
            "localidades.geojson", "pontos-sensiveis.geojson"):
    ruim = []
    for f in carrega(arq)["features"]:
        c = f["geometry"]["coordinates"]
        if not (-51 < c[0] < -39 and -23 < c[1] < -14):
            ruim.append((f["properties"].get("codigo") or
                         f["properties"].get("nome"), c[:2]))
    ok(not ruim, "%s: toda coordenada dentro de MG%s"
       % (arq, "" if not ruim else " -> %s" % ruim[:3]))

print()
if falhas:
    print("%d FALHA(S):" % len(falhas))
    for f in falhas:
        print("  - %s" % f)
    sys.exit(1)
print("todas as checagens passaram")
