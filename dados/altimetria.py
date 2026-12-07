#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/altimetria.py — a grade grossa de altitude que a HUD do mapa lê.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O Wander pediu "uma informação da altitude da cidade dependendo da área,
porque Ouro Preto tem área de diferença de uns 400 m de altura". Ele está
certo e o número é ainda maior: a sede está a 1 139 m, Antônio Pereira a
735 m e o Itacolomi a 1 755 m, tudo dentro do mesmo município. Uma ficha
que diz "Ouro Preto: 1 139 m" descreve uma praça, não um lugar.

Então a altitude tem de responder À TELA, não ao município: o que a pessoa
está vendo agora vai de tanto a tanto. Para isso o mapa precisa de uma
grade de altitude do lado do navegador.

O QUE SAI, E POR QUE ASSIM
--------------------------
A grade de origem (dados/relevo.py, tiles terrarium no zoom 12) tem uns
38 m de passo: são 5,7 milhões de amostras na caixa do mapa. Mandar isso
para o navegador está fora de questão.

Aqui ela vira uma grade de 160 x 128 células de meio quilômetro, e cada
célula guarda DUAS alturas: a MENOR e a MAIOR das amostras que caem dentro
dela. Não é uma amostra do centro da célula -- isso perderia o cume e o
fundo do vale, que são justamente os dois números que a HUD mostra. Com
mínimo e máximo por célula, a faixa que a tela anuncia é a faixa real do
terreno ali, e não uma média que não existe em lugar nenhum.

Cada altura entra como um byte, em degraus de 10 m (0 a 2 550 m cobre o
Brasil inteiro com folga; o ponto mais alto desta caixa tem 2 076 m). O
mínimo é arredondado para BAIXO e o máximo para CIMA, de modo que a faixa
anunciada sempre contém a verdade -- errar para dentro seria dizer que o
morro é mais baixo do que é.

São 40 KB de bytes, 55 KB depois do base64. Cabe num pacote preguiçoso.
"""
import base64
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "mapa", "altimetria.json")

sys.path.insert(0, AQUI)   # -I tira o diretorio do script do sys.path
import relevo              # noqa: E402

NX = 160
NY = 128
PASSO_M = 10               # um byte por altura, em degraus de 10 m
SEM_DADO = 255             # mar, buraco de tile: 2 550 m nao existe aqui


def principal():
    print("1. montando a grade de elevação (mesmas tiles do sombreado)")
    campo, tx0, ty0, larg, alt = relevo.monta_grade()
    lon0, lat0, lon1, lat1 = relevo.CAIXA
    print("   %d x %d amostras, caixa %.3f,%.3f..%.3f,%.3f"
          % (larg, alt, lon0, lat0, lon1, lat1))

    print("2. reduzindo para %d x %d células de ~%.0f m"
          % (NX, NY, (lon1 - lon0) / NX * 104600))
    menor = bytearray([SEM_DADO] * (NX * NY))
    maior = bytearray([0] * (NX * NY))
    vistos = bytearray(NX * NY)

    # A grade de origem NAO e linear em lon/lat: ela vive em coordenadas de
    # tile (Mercator), que e por onde relevo.py a monta. Converter pixel por
    # pixel e o unico jeito de a celula de saida conter as amostras certas;
    # tratar a imagem como se fosse lon/lat deslocaria o relevo para o norte
    # alguns quilometros, sem erro nenhum na tela.
    #
    # A grade de saida tem a linha 0 no NORTE, como a de origem, para que o
    # JS leia j = (lat1 - lat)/(lat1 - lat0)*NY sem inverter nada.
    lon_de_x = [lon0] * larg
    for x in range(larg):
        lon_de_x[x] = ((tx0 + (x + 0.5) / 256.0) / (1 << relevo.Z)) * 360.0 - 180.0
    col_de_x = [-1] * larg
    for x in range(larg):
        i = int((lon_de_x[x] - lon0) / (lon1 - lon0) * NX)
        col_de_x[x] = i if 0 <= i < NX else -1

    for y in range(alt):
        lat = relevo.lat_de_tile_y(ty0 + (y + 0.5) / 256.0, relevo.Z)
        j = int((lat1 - lat) / (lat1 - lat0) * NY)
        if j < 0 or j >= NY:
            continue
        base_src = y * larg
        base_dst = j * NX
        for x in range(larg):
            i = col_de_x[x]
            if i < 0:
                continue
            h = campo[base_src + x]
            if h is None or h < -1000:
                continue
            k = base_dst + i
            lo = int(h // PASSO_M)                       # arredonda para baixo
            hi = int(-(-h // PASSO_M))                   # e para cima
            if lo < 0:
                lo = 0
            if hi > 254:
                hi = 254
            if not vistos[k]:
                vistos[k] = 1
                menor[k] = lo
                maior[k] = hi
            else:
                if lo < menor[k]:
                    menor[k] = lo
                if hi > maior[k]:
                    maior[k] = hi

    vazias = NX * NY - sum(vistos)
    hs = [menor[k] for k in range(NX * NY) if vistos[k]]
    hx = [maior[k] for k in range(NX * NY) if vistos[k]]
    print("   %d células, %d sem dado" % (NX * NY, vazias))
    print("   do fundo de vale mais baixo (%d m) ao cume mais alto (%d m)"
          % (min(hs) * PASSO_M, max(hx) * PASSO_M))

    # Conferencia.
    #
    # A pergunta certa NAO e "a celula contem a cota publicada?". A cota
    # publicada vem de levantamento; o modelo de elevacao le o Itacolomi
    # 17 m mais baixo e a Praca Tiradentes 40 m mais baixa, e e por isso que
    # relevo.py aceita 60 e 70 m de folga nas provas dele. Pedir a celula
    # que contenha a cota publicada seria cobrar deste arquivo um erro que
    # ele nao cometeu -- e foi exatamente o que a primeira versao fez, com
    # "FORA" nos dois pontos e nada de errado no codigo.
    #
    # A pergunta certa e: a celula grossa contem o que a grade FINA diz
    # naquele ponto? Se contem, a reducao de 5,7 milhoes de amostras para
    # 20 mil celulas nao perdeu o terreno. A distancia ate a cota publicada
    # entra ao lado, como informacao, com a folga que relevo.py ja declarou.
    print("3. conferindo a grade grossa contra a fina")
    ok = True
    for nome, lon, lat, cota, tol, raio in relevo.PROVAS:
        i = int((lon - lon0) / (lon1 - lon0) * NX)
        j = int((lat1 - lat) / (lat1 - lat0) * NY)
        if not (0 <= i < NX and 0 <= j < NY and vistos[j * NX + i]):
            print("   %-22s FORA DA GRADE" % nome)
            ok = False
            continue
        fina = relevo.altura_em(campo, tx0, ty0, larg, alt, lon, lat, raio)
        a = menor[j * NX + i] * PASSO_M
        b = maior[j * NX + i] * PASSO_M
        dentro = fina is not None and a <= fina <= b
        print("   %-22s célula %4d..%4d m, grade fina %4d m  %s"
              % (nome, a, b, round(fina or 0), "ok" if dentro else "FORA"))
        print("   %-22s (cota publicada %d m; o modelo lê %+d m, folga "
              "declarada de %d m)" % ("", cota, round((fina or 0) - cota), tol))
        if not dentro:
            ok = False
    if not ok:
        print("   AVISO: a grade grossa perdeu o terreno em algum ponto.")

    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "fonte": "derivado das mesmas tiles de elevação do sombreado "
                     "(terrarium, SRTM/NASA e fontes abertas)",
            "licenca": "dado público; ver https://github.com/tilezen/joerd",
            "aviso": ("Cada célula guarda a MENOR e a MAIOR altura medida "
                      "dentro dela, em degraus de 10 m, com o mínimo "
                      "arredondado para baixo e o máximo para cima. A faixa "
                      "que a tela anuncia contém o terreno real; não serve "
                      "para ler a cota de um ponto."),
            "caixa": {"lon0": lon0, "lat0": lat0, "lon1": lon1, "lat1": lat1},
            "grade": [NX, NY],
            "passo_m": PASSO_M,
            "sem_dado": SEM_DADO,
            "min": base64.b64encode(bytes(menor)).decode("ascii"),
            "max": base64.b64encode(bytes(maior)).decode("ascii"),
        }, f, ensure_ascii=False, separators=(",", ":"))
    print("\n-> %s  (%d KB)" % (SAIDA, os.path.getsize(SAIDA) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(principal())
