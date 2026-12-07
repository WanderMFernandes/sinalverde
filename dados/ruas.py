#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/ruas.py — a malha viaria de Ouro Preto e Mariana, do OpenStreetMap.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O mapa tinha oito eixos nomeados, pescados um a um no Nominatim. Oito ruas
nao sao "as ruas": quem abre o mapa no centro historico ve igrejas flutuando
num fundo de curvas de nivel e nao reconhece a propria cidade. Para "saber se
localizar", que foi o pedido, e preciso a malha.

DE ONDE VEM
-----------
Da API oficial do OpenStreetMap (/api/0.6/map), por CAIXA. Pegamos as vias
por CLASSE (highway=*), nao por nome: nome a nome o Nominatim devolve um
trecho e para por ai. Licenca ODbL, credito obrigatorio e ja esta na pagina.

Nao e a ferramenta mais economica para isso -- o Overpass deixaria pedir so
as vias, enquanto esta devolve a caixa inteira, predio e cerca junto. Foi o
que havia de pe: overpass-api.de derruba o tunel deste ambiente, e na noite
desta coleta os espelhos kumi.systems e private.coffee responderam HTTP 200
com "runtime error: open64: 2 No such file or directory
/opt/osm/db//osm3s_osm_base" -- a base deles fora do ar.

Se uma caixa nao vier inteira ela NAO entra no arquivo, e o mapa nao desenha
rua nenhuma la. Meia malha e pior que nenhuma: a pessoa olha, nao acha a rua
dela, e conclui que a rua dela nao existe.

O QUE ENTRA, E O QUE NAO
------------------------
Entram as classes que servem para se achar e para sair a pe:

    motorway trunk primary secondary tertiary  -> os eixos que ligam
    residential unclassified living_street     -> a rua onde a pessoa mora
    pedestrian footway steps                   -> ladeira e escadaria, que em
                                                  Ouro Preto sao caminho de
                                                  verdade, nao enfeite

Nao entram `service` (acesso de garagem, patio), `track` (estrada de terra de
fazenda) nem `path` sem nome: sao dezenas de milhares de tracinhos que
engordam o arquivo e nao ajudam ninguem a se localizar.

A malha e cortada em DUAS caixas, as mesmas das curvas de nivel: a sede e
Antonio Pereira. Nao e preguica -- e a mesma razao das curvas. Rua so e
desenhada abaixo de 13 km de tela, e abaixo de 13 km a tela so alcanca esses
dois lugares. Baixar os 1 200 km2 do municipio inteiro para nunca desenhar
99% deles seria pedir a um servico publico de graca um trabalho que a gente
joga fora.
"""
import io
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "mapa", "ruas.json")

# Sem dado pessoal: o servidor so precisa saber que programa esta pedindo.
UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}

# A API oficial do OpenStreetMap. Nao era a primeira escolha -- o Overpass
# deixa pedir SO as vias, e esta aqui devolve tudo o que existe na caixa,
# predio e cerca inclusive, que a gente joga fora. Virou a escolha porque o
# Overpass nao esta de pe: overpass-api.de derruba o tunel deste ambiente, e
# os espelhos kumi.systems e private.coffee responderam, na noite desta
# coleta, "runtime error: open64: 2 No such file or directory
# /opt/osm/db//osm3s_osm_base" -- a base deles fora do ar, nao limite nosso.
#
# A API tem dois limites: a caixa nao pode passar de 0,25 grau quadrado e a
# resposta nao pode passar de 50 000 nos. O segundo e o que morde no centro
# historico, onde cada casa esta mapeada. Por isso a coleta e ADAPTATIVA:
# pede a caixa inteira e, se levar 400, parte em quatro e tenta de novo.
API = "https://api.openstreetmap.org/api/0.6/map?bbox=%f,%f,%f,%f"
PROFUNDIDADE = 4             # quantas vezes uma caixa pode ser partida

# (nome, sul, oeste, norte, leste) -- as mesmas caixas das curvas de nivel
# As caixas, do sul para o norte. Cada uma e um retangulo (sul, oeste,
# norte, leste) que vem INTEIRO ou nao vem: ver a regra la em cima.
#
# Na primeira coleta eram duas -- Ouro Preto sede e Antonio Pereira. O
# Wander pediu "as ruas de Mariana tambem, Passagem de Mariana, Mariana
# toda e caminho ate Antonio Pereira, toda essa area com ruas", e isso e
# um corredor, nao dois pontos: quem sai de Ouro Preto para Mariana passa
# por Passagem; quem sai de Mariana para Antonio Pereira sobe pelo norte.
# Malha que para no meio do caminho nao serve para se orientar num
# caminho.
#
# Bento Rodrigues e Santa Rita Durao estao alem do que foi pedido ao pe da
# letra, e entram assim mesmo: Bento e o lugar de que este projeto trata,
# esta na zona de autossalvamento da Doutor, e fica a 8 km de Antonio
# Pereira no mesmo vale. A caixa deles e barata -- e serra, tem pouca via.
#
# O que NAO entra: o leste de Mariana (Paracatu, Barra Longa, Gesteira,
# Paracatu de Baixo). Sao 2 000 km2 de municipio e a rua so e desenhada
# abaixo de 13 km de tela; baixar tudo para nunca desenhar seria pedir a
# um servico publico de graca um trabalho que a gente joga fora. Quando o
# mapa ganhar atalho para la, a caixa entra aqui e o resto funciona
# sozinho.
CAIXAS = [
    # Ouro Preto: centro historico, Morro do Cruzeiro, saida para Mariana.
    # Passagem de Mariana (-20,381 / -43,457) ja cai dentro desta.
    ("sede",     -20.45, -43.57, -20.33, -43.43),
    # Mariana sede e a entrada da cidade pela BR-356.
    ("mariana",  -20.45, -43.43, -20.33, -43.34),
    # Antonio Pereira e Vila Samarco.
    ("antonio",  -20.34, -43.53, -20.26, -43.43),
    # O vao entre Mariana e o norte: Camargos, e a estrada que sobe.
    ("camargos", -20.33, -43.43, -20.26, -43.34),
    # Subida de Antonio Pereira para Santa Rita Durao.
    ("caraca",   -20.26, -43.53, -20.20, -43.43),
    # Bento Rodrigues, Fazenda Santa Luzia e Santa Rita Durao.
    ("bento",    -20.26, -43.43, -20.20, -43.34),
]

CLASSES = {
    "motorway", "trunk", "primary", "secondary", "tertiary",
    "residential", "unclassified", "living_street",
    "pedestrian", "footway", "steps",
    "motorway_link", "trunk_link", "primary_link", "secondary_link",
}

# Hierarquia de desenho. O numero e a ESPESSURA RELATIVA, e sai da funcao da
# via: por onde passa carro de fora (1), por onde se circula na cidade (2),
# onde se mora (3), e o que so da para subir a pe (4).
NIVEL = {
    "motorway": 1, "trunk": 1, "primary": 1,
    "motorway_link": 1, "trunk_link": 1, "primary_link": 1,
    "secondary": 2, "secondary_link": 2, "tertiary": 2,
    "residential": 3, "unclassified": 3, "living_street": 3,
    "pedestrian": 4, "footway": 4, "steps": 4,
}

CASAS = 5                     # 1,1 m por quantum
TOLERANCIA_M = 6              # simplificacao: abaixo disso e ruido de tracado


def baixa_caixa(sul, oeste, norte, leste, nivel=0):
    """XML cru da caixa. Parte em quatro quando a API recusa por tamanho."""
    url = API % (oeste, sul, leste, norte)
    try:
        req = urllib.request.Request(url, headers=UA)
        t = time.time()
        with urllib.request.urlopen(req, timeout=180) as r:
            corpo = r.read()
        print("      %.3f,%.3f..%.3f,%.3f  %d KB  %.1fs"
              % (sul, oeste, norte, leste, len(corpo) // 1024, time.time() - t))
        time.sleep(1.0)                 # cortesia com um servico publico
        return [corpo]
    except urllib.error.HTTPError as e:
        # 400 = caixa grande demais ou nos demais; 509 = passamos do limite.
        if e.code in (400, 509) and nivel < PROFUNDIDADE:
            ms, mo = (sul + norte) / 2, (oeste + leste) / 2
            print("      parte em 4 (HTTP %d)" % e.code)
            fora = []
            for s2, o2, n2, l2 in ((sul, oeste, ms, mo), (sul, mo, ms, leste),
                                   (ms, oeste, norte, mo), (ms, mo, norte, leste)):
                fora += baixa_caixa(s2, o2, n2, l2, nivel + 1)
            return fora
        raise


def vias_do_xml(corpo, vias, vistos):
    """Le o XML em fluxo e guarda so as vias de rua, com a geometria.

    O /map devolve nos, vias e relacoes na ordem em que o banco os tem: os
    nos vem antes das vias. Por isso da para montar a geometria numa passada
    so, sem segunda consulta."""
    import xml.etree.ElementTree as ET
    nos = {}
    novas = 0
    for evento, el in ET.iterparse(io.BytesIO(corpo), events=("end",)):
        if el.tag == "node":
            nos[el.get("id")] = (float(el.get("lon")), float(el.get("lat")))
            el.clear()
        elif el.tag == "way":
            ident = el.get("id")
            if ident in vistos:
                el.clear()
                continue
            classe = None
            nome = None
            area = False
            for t in el.findall("tag"):
                k = t.get("k")
                if k == "highway":
                    classe = t.get("v")
                elif k == "name":
                    nome = t.get("v")
                elif k == "area" and t.get("v") == "yes":
                    area = True
            if classe in CLASSES and not area:
                pts = []
                for nd in el.findall("nd"):
                    q = nos.get(nd.get("ref"))
                    if q:
                        pts.append([q[0], q[1]])
                # Via cortada pela borda da tile fica com um pedaco so; o id
                # do OSM impede que a outra metade entre como via nova.
                if len(pts) >= 2:
                    vistos.add(ident)
                    pts = simplifica(pts, TOLERANCIA_M / 111320.0)
                    via = {"n": NIVEL[classe],
                           "l": [[round(a, CASAS), round(b, CASAS)]
                                 for a, b in pts]}
                    if nome:
                        via["nome"] = nome
                    vias.append(via)
                    novas += 1
            el.clear()
    return novas


def simplifica(pts, tol_graus):
    """Douglas-Peucker iterativo."""
    if len(pts) < 3:
        return pts
    manter = [False] * len(pts)
    manter[0] = manter[-1] = True
    pilha = [(0, len(pts) - 1)]
    while pilha:
        i0, i1 = pilha.pop()
        if i1 <= i0 + 1:
            continue
        x0, y0 = pts[i0]
        x1, y1 = pts[i1]
        dx, dy = x1 - x0, y1 - y0
        norma = math.hypot(dx, dy)
        pior, iw = 0.0, -1
        for k in range(i0 + 1, i1):
            x, y = pts[k]
            if norma == 0:
                d = math.hypot(x - x0, y - y0)
            else:
                d = abs(dy * x - dx * y + x1 * y0 - y1 * x0) / norma
            if d > pior:
                pior, iw = d, k
        if pior > tol_graus:
            manter[iw] = True
            pilha.append((i0, iw))
            pilha.append((iw, i1))
    return [p for p, m in zip(pts, manter) if m]


def main():
    print("baixando a malha viaria do OpenStreetMap (API oficial)")
    vias, vistos, prontas, faltando = [], set(), [], []
    for nome, sul, oeste, norte, leste in CAIXAS:
        print("  %s (%.2f,%.2f)-(%.2f,%.2f)" % (nome, sul, oeste, norte, leste))
        try:
            pedacos = baixa_caixa(sul, oeste, norte, leste)
        except Exception as e:                          # noqa: BLE001
            print("    NAO VEIO: %s: %s" % (type(e).__name__, str(e)[:80]))
            faltando.append(nome)
            continue
        antes = len(vias)
        for corpo in pedacos:
            vias_do_xml(corpo, vias, vistos)
        print("    %d vias novas, de %d pedaco(s)"
              % (len(vias) - antes, len(pedacos)))
        prontas.append(nome)

    if not vias:
        print("\nPAREI. Nenhuma via veio. Nada foi gravado: um mapa com meia")
        print("malha faz a pessoa concluir que a rua dela nao existe.")
        return 1

    por_nivel = {}
    for v in vias:
        por_nivel[v["n"]] = por_nivel.get(v["n"], 0) + 1
    vertices = sum(len(v["l"]) for v in vias)
    com_nome = sum(1 for v in vias if "nome" in v)

    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "fonte": "OpenStreetMap via Overpass",
            "licenca": "ODbL — © colaboradores do OpenStreetMap",
            "aviso": ("Malha de orientação, não de roteamento: as vias foram "
                      "simplificadas em %d m e não carregam sentido, "
                      "restrição nem conversão. Para fugir a pé em "
                      "emergência, siga a sinalização e a Defesa Civil."
                      % TOLERANCIA_M),
            "niveis": {"1": "via de ligação", "2": "via de circulação",
                       "3": "rua", "4": "caminho de pedestre ou escadaria"},
            # SO as caixas que vieram inteiras. O mapa desenha rua apenas
            # dentro delas: assim, onde ha malha ela e completa, e onde nao ha
            # o mapa nao desenha meia rua nem finge cobertura que nao tem.
            "caixas": [{"nome": c[0], "sul": c[1], "oeste": c[2],
                        "norte": c[3], "leste": c[4]}
                       for c in CAIXAS if c[0] in prontas],
            "caixas_faltando": faltando,
            "vias": vias,
        }, f, ensure_ascii=False, separators=(",", ":"))

    tam = os.path.getsize(SAIDA)
    print("\n-> %s  (%d KB)" % (SAIDA, tam // 1024))
    print("   %d vias, %d vértices, %d com nome" % (len(vias), vertices, com_nome))
    print("   por nível: " + ", ".join("%d=%d" % (k, por_nivel[k])
                                       for k in sorted(por_nivel)))
    if faltando:
        print("\n   ATENCAO: nao veio a malha de " + ", ".join(faltando) + ".")
        print("   Essas caixas NAO entraram no arquivo, entao o mapa nao vai")
        print("   desenhar rua nenhuma la -- em vez de desenhar metade. Rode")
        print("   de novo mais tarde para completar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
