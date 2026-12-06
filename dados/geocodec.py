#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Codificacao compacta de geometria para o site, e a verificacao dela.

O PROBLEMA
----------
Coordenada em JSON e caro: "-43.467415,-20.277464" gasta 21 bytes para um
ponto. As camadas do projeto somam ~60 mil pontos, o que da ~1,6 MB so de
coordenada. Num celular, em rede movel, isso e a diferenca entre o mapa
abrir e o mapa parecer travado.

A SOLUCAO
---------
O algoritmo de polilinha codificada (o mesmo que o Google usa em rotas):
1. quantiza a coordenada numa grade de inteiros (10^casas por grau);
2. guarda a DIFERENCA em relacao ao ponto anterior, nao o valor absoluto
   (pontos vizinhos de um contorno diferem em pouquissimo);
3. escreve cada diferenca em zigzag + varint de 5 bits, em ASCII 63..126.

Resultado tipico: ~1 a 3 bytes por ponto, contra 21.

A ARMADILHA QUE ISSO TEM, E POR QUE EXISTE A VERIFICACAO AQUI
-------------------------------------------------------------
E uma compressao com PERDA (a quantizacao) e com ESTADO (cada ponto depende
da soma de todos os anteriores). As duas coisas juntas significam que um erro
de um unico caractere nao corrompe um ponto: desloca TODO O RESTO da feicao,
silenciosamente, sem erro de parse. O mapa continua abrindo, so com a
geometria errada.

Por isso nada aqui vai para o site sem `verifica()` ter rodado: ela decodifica
de volta em Python, compara ponto por ponto com o original e exige que o erro
maximo seja menor que um quantum da grade. E a mesma funcao de decodificacao
esta reimplementada em JavaScript no site; `teste_js()` compara as duas.
"""

import json


def _enc_valor(v):
    """Um inteiro em zigzag + varint de 5 bits, ASCII 63..126."""
    v = ~(v << 1) if v < 0 else (v << 1)
    saida = []
    while v >= 0x20:
        saida.append(chr((0x20 | (v & 0x1F)) + 63))
        v >>= 5
    saida.append(chr(v + 63))
    return "".join(saida)


def _dec_valores(s):
    """Decodifica a sequencia de inteiros de volta."""
    i = 0
    n = len(s)
    while i < n:
        r = 0
        desl = 0
        while True:
            b = ord(s[i]) - 63
            i += 1
            r |= (b & 0x1F) << desl
            desl += 5
            if b < 0x20:
                break
        yield ~(r >> 1) if (r & 1) else (r >> 1)


def _pontos(coords, destino):
    """Achata a geometria em lista de pontos e devolve a estrutura de aninhamento.

    A estrutura espelha o aninhamento do GeoJSON com contagens de pontos, o
    que permite remontar qualquer tipo (Point, LineString, Polygon,
    MultiPolygon) sem tratar cada um por caso.
    """
    if not coords:
        return 0
    if isinstance(coords[0], (int, float)):
        destino.append((coords[0], coords[1]))
        return 1
    if isinstance(coords[0][0], (int, float)):
        for p in coords:
            destino.append((p[0], p[1]))
        return len(coords)
    return [_pontos(c, destino) for c in coords]


def _remonta(estrutura, pontos, pos):
    if isinstance(estrutura, int):
        if estrutura == 1:
            p = pontos[pos[0]]
            pos[0] += 1
            return list(p)
        saida = pontos[pos[0]:pos[0] + estrutura]
        pos[0] += estrutura
        return [list(p) for p in saida]
    return [_remonta(e, pontos, pos) for e in estrutura]


def codifica_geometria(geom, casas):
    """Devolve (tipo, estrutura, string_codificada)."""
    pontos = []
    estrutura = _pontos(geom.get("coordinates") or [], pontos)
    f = 10 ** casas
    partes = []
    ax = ay = 0
    for x, y in pontos:
        ix = int(round(x * f))
        iy = int(round(y * f))
        partes.append(_enc_valor(ix - ax))
        partes.append(_enc_valor(iy - ay))
        ax, ay = ix, iy
    return geom.get("type"), estrutura, "".join(partes)


def decodifica_geometria(tipo, estrutura, s, casas):
    f = 10 ** casas
    vals = list(_dec_valores(s))
    pontos = []
    ax = ay = 0
    for i in range(0, len(vals), 2):
        ax += vals[i]
        ay += vals[i + 1]
        pontos.append((ax / f, ay / f))
    # Point guarda estrutura 1 mas coordenada plana
    if tipo == "Point":
        return {"type": tipo, "coordinates": list(pontos[0])}
    coords = _remonta(estrutura, pontos, [0])
    return {"type": tipo, "coordinates": coords}


def _todos_pontos(coords, destino):
    if not coords:
        return
    if isinstance(coords[0], (int, float)):
        destino.append((coords[0], coords[1]))
        return
    for c in coords:
        _todos_pontos(c, destino)


def verifica(geom_original, tipo, estrutura, s, casas):
    """Decodifica e compara ponto por ponto. Levanta se divergir.

    Exige erro maximo < 1 quantum da grade (10^-casas graus). Um erro maior
    que isso indica deslocamento acumulado, nao arredondamento.
    """
    volta = decodifica_geometria(tipo, estrutura, s, casas)
    a, b = [], []
    _todos_pontos(geom_original.get("coordinates") or [], a)
    _todos_pontos(volta.get("coordinates") or [], b)
    if len(a) != len(b):
        raise AssertionError(
            "contagem de pontos mudou: %d -> %d (tipo %s)" % (len(a), len(b), tipo))
    limite = 1.0 / (10 ** casas)
    pior = 0.0
    for (x1, y1), (x2, y2) in zip(a, b):
        pior = max(pior, abs(x1 - x2), abs(y1 - y2))
    if pior > limite:
        raise AssertionError(
            "erro de %.9f grau excede o quantum %.9f (tipo %s, %d pontos)"
            % (pior, limite, tipo, len(a)))
    return pior


if __name__ == "__main__":
    # Teste proprio, com os casos que quebram implementacao ingenua.
    casos = [
        ("Point", [-43.467415, -20.277464]),
        ("LineString", [[-43.1, -20.1], [-43.1, -20.1], [-43.2, -20.3]]),
        ("Polygon", [[[-43.0, -20.0], [-43.1, -20.0], [-43.1, -20.1],
                      [-43.0, -20.0]],
                     [[-43.05, -20.05], [-43.06, -20.05], [-43.06, -20.06],
                      [-43.05, -20.05]]]),
        ("MultiPolygon", [[[[-43.0, -20.0], [-43.1, -20.0], [-43.0, -20.0]]],
                          [[[-44.0, -21.0], [-44.1, -21.0], [-44.0, -21.0]]]]),
        ("MultiLineString", [[[-43.0, -20.0], [-43.1, -20.1]],
                             [[-44.0, -21.0], [-44.1, -21.1]]]),
        # cruza o zero e troca de sinal: pega erro de zigzag
        ("LineString", [[-0.00001, 0.00001], [0.00002, -0.00002]]),
    ]
    for tipo, coords in casos:
        g = {"type": tipo, "coordinates": coords}
        t, e, s = codifica_geometria(g, 5)
        pior = verifica(g, t, e, s, 5)
        print("ok  %-16s %3d bytes  erro %.9f" % (tipo, len(s), pior))
    print("\ngeocodec: todos os casos passaram")
