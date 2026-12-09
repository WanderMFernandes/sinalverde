#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/relevo3d.py — a grade de elevação fina que o modo 3D lê.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O modo 3D inclina o mapa: cada ponto deixa de ser (lon, lat) e passa a ser
(lon, lat, ALTURA). A altura tem de vir de algum lugar, e nenhuma das duas
grades que já existem serve:

  dados/mapa/altimetria.json   500 m de passo. Serve para a HUD dizer "nesta
                               tela o chão vai de 720 a 1 460 m". Numa tela
                               de 13 km são 26 células: o vale de Antônio
                               Pereira cabe em duas, e o morro que separa
                               ele da mancha, em nenhuma.

  dados/mapa/relevo.png        é SOMBREADO, não altura. A imagem já passou
                               pelo cálculo de iluminação; a altura original
                               não está mais lá.

Então: uma grade própria, de 50 m, com a altura em metros.

O QUE CUSTOU, DE VERDADE
------------------------
O plano (docs/41, A.4) estimou "120–300 KB". A estimativa estava errada por
mais de dez vezes, e descobrir isso é exatamente a razão de este item vir
ANTES do desenho. Medido em 09/12/2026, com o dado real:

  caixa inteira, 50 m, um byte por célula .............. 2 633 KB crus
  o mesmo em varint de polilinha (o codec das camadas) . 2 633 KB  (zero
      ganho: o delta é minúsculo, mas o varint tem piso de 1 byte)
  o mesmo em PNG de 8 bits com filtro por linha .........  633 KB
  PNG, com o lado de fora do recorte marcado
      como SEM DADO ....................................  313 KB  <- é esta

O recorte é o que torna os 50 m pagáveis: 60% da caixa fica fora dele, e
uma região de valor constante some no zlib. O número final, 313 KB (417 KB
depois do base64), fica na mesma ordem dos pacotes que o projeto já carrega
sob demanda (curvas 725 KB, relevo 629 KB, ruas 490 KB) -- e, como eles, só
desce quando a pessoa liga a camada.

QUAL RECORTE, E POR QUE NÃO O MUNICÍPIO
---------------------------------------
A primeira versão recortou pelos três municípios do piloto. Medido, isso
apagava o terreno de lugares para os quais o site JÁ MOSTRA RISCO e que
ficam fora deles -- porque o risco de uma barragem não respeita divisa:

  9 sirenes e 3 pontos de encontro da Forquilha, em São Gonçalo do Bação e
  Ribeirão do Eixo, que são de Itabirito;
  Gesteira e Barreto, de Barra Longa, e 68 vértices da mancha da Doutor
  rio abaixo de Mariana -- o corredor que 2015 destruiu.

Ligar o 3D ali deixaria a mancha flutuando sobre nada. Então a regra é:

  TERRENO ONDE O SITE MOSTRA RISCO.

O recorte é a união dos três municípios com a mancha de inundação e as
ZAS, mais 1 km em volta destas (para o terreno sob a mancha ter margem, e
não virar uma fita com parede vertical). Medido: isso acrescenta 7 976
células, 1% do que o recorte municipal já cobria, e 2 KB ao PNG. Era
barato; o que faltava era a pergunta certa.

O QUE CONTINUA FORA, E ISSO É A CAIXA
-------------------------------------
A mancha da Doutor segue mais de 60 km pelo rio Doce, muito além da caixa
de relevo.py (lon -43,96 a -43,10). 565 vértices de mancha e 79 pontos de
referência estão fora da CAIXA, não do recorte -- nenhum recorte os
alcança, só uma caixa maior. Quem desenha tem de dizer isso na tela: o
modo 3D acaba onde o nosso terreno acaba.

POR QUE "SEM DADO" E NÃO O VIZINHO REPETIDO
-------------------------------------------
Repetir o último valor conhecido comprime igual (314 KB contra 311 KB) e
desenha um terreno liso, plausível e FALSO vale abaixo, onde a mancha da
Doutor continua e a nossa grade não. Terreno inventado com cara de dado é
o defeito que este projeto mais evita. Fora do recorte a célula vale 255, e
quem desenha sabe que ali não há terreno para desenhar.

POR QUE PNG, E NÃO UM CODEC NOSSO
---------------------------------
O PNG é um filtro por linha mais zlib -- exatamente o que eu escreveria à
mão -- e o navegador já tem o decodificador. A imagem entra como data: URI
dentro do .js, igual ao sombreado, então continua sem requisição externa e
continua abrindo de pendrive.

A LEITURA, DO OUTRO LADO
------------------------
    h = (px - 0) * PASSO_M + BASE_M     para px < 255
    px == 255                            não há dado aqui

O degrau de 10 m não é economia cega: na escala de distrito (13 km de tela)
10 m de altura valem ~1,1 px depois do exagero de 2,2x. Terraço de um pixel
não se vê. Um degrau de 7 m caberia nos 8 bits (239 níveis) e custaria
+38 KB -- não se paga.

    python3 -I dados/relevo3d.py
"""
import io
import json
import math
import os
import struct
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(AQUI, "mapa")
SAIDA_PNG = os.path.join(MAPA, "relevo3d.png")
SAIDA_META = os.path.join(MAPA, "relevo3d.json")
CONTORNOS = os.path.join(MAPA, "contornos.json")

sys.path.insert(0, AQUI)   # -I tira o diretorio do script do sys.path
import relevo              # noqa: E402

PASSO_M = 50               # tamanho da celula, no chao
DEGRAU_M = 10              # resolucao vertical, em metros por nivel
SEM_DADO = 255             # fora do recorte
FOLGA_KM = 1.0             # terreno em volta da mancha e das ZAS
MAX_NIVEL = 254            # 255 esta reservado


# ----------------------------------------------------------------------
# dentro ou fora do recorte
# ----------------------------------------------------------------------
def carrega_aneis():
    """Os contornos municipais que dados/fichas.py ja publica."""
    with io.open(CONTORNOS, encoding="utf-8") as f:
        c = json.load(f)
    aneis = []
    for m in c["municipios"]:
        a = m["l"]
        aneis.append(json.loads(a) if isinstance(a, str) else a)
    return [m["nome"] for m in c["municipios"]], aneis


def aneis_de_poligonos(arq):
    """Os aneis externos de um GeoJSON de poligonos. So o externo: um buraco
    dentro da mancha nao e lugar sem terreno, e a mancha oficial nao tem
    buraco que valha 50 m."""
    with io.open(os.path.join(MAPA, arq), encoding="utf-8") as f:
        g = json.load(f)
    saida = []
    for ft in g.get("features", []):
        geo = ft.get("geometry") or {}
        cs = geo.get("coordinates") or []
        if geo.get("type") == "Polygon":
            saida.append([p[:2] for p in cs[0]])
        elif geo.get("type") == "MultiPolygon":
            for m in cs:
                saida.append([p[:2] for p in m[0]])
    return saida


def dilata(mascara, nx, ny, raio):
    """Dilata uma mascara 0/1 por `raio` celulas, em duas passadas de soma
    acumulada (o elemento fica um quadrado de lado 2*raio+1, generoso de
    proposito: a folga existe para dar margem, nao para medir)."""
    if raio <= 0:
        return mascara
    for eixo in (0, 1):
        saida = bytearray(nx * ny)
        n, m = (nx, ny) if eixo == 0 else (ny, nx)
        for linha in range(m):
            acum = [0] * (n + 1)
            for k in range(n):
                i, j = (k, linha) if eixo == 0 else (linha, k)
                acum[k + 1] = acum[k] + mascara[j * nx + i]
            for k in range(n):
                a = max(0, k - raio)
                b = min(n, k + raio + 1)
                if acum[b] - acum[a]:
                    i, j = (k, linha) if eixo == 0 else (linha, k)
                    saida[j * nx + i] = 1
        mascara = saida
    return mascara


def caixas_dos_aneis(aneis):
    """Caixa de cada anel, para descartar o teste caro quase sempre."""
    saida = []
    for a in aneis:
        xs = [p[0] for p in a]
        ys = [p[1] for p in a]
        saida.append((min(xs), min(ys), max(xs), max(ys)))
    return saida


def dentro(lon, lat, aneis, caixas):
    for anel, (x0, y0, x1, y1) in zip(aneis, caixas):
        if lon < x0 or lon > x1 or lat < y0 or lat > y1:
            continue
        d = False
        n = len(anel)
        j = n - 1
        for i in range(n):
            xi, yi = anel[i]
            xj, yj = anel[j]
            if (yi > lat) != (yj > lat) and \
               lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                d = not d
            j = i
        if d:
            return True
    return False


# ----------------------------------------------------------------------
# PNG de 8 bits em tons de cinza, com filtro por linha
# ----------------------------------------------------------------------
def escreve_png_cinza(caminho, larg, alt, pixels):
    """Igual ao de relevo.py, mais o filtro 3 (media), que aqui ganha: num
    campo de altura o vizinho de cima e o da esquerda erram para o mesmo
    lado, e a media dos dois erra menos que qualquer um deles."""
    bruto = bytearray()
    anterior = bytearray(larg)
    for y in range(alt):
        linha = pixels[y * larg:(y + 1) * larg]
        cands = []
        cands.append((sum(abs(v - 128) for v in linha), 0, bytes(linha)))
        f1 = bytearray(larg)
        for x in range(larg):
            f1[x] = (linha[x] - (linha[x - 1] if x else 0)) & 0xFF
        cands.append((sum(min(v, 256 - v) for v in f1), 1, bytes(f1)))
        f2 = bytearray(larg)
        for x in range(larg):
            f2[x] = (linha[x] - anterior[x]) & 0xFF
        cands.append((sum(min(v, 256 - v) for v in f2), 2, bytes(f2)))
        f3 = bytearray(larg)
        for x in range(larg):
            f3[x] = (linha[x] -
                     (((linha[x - 1] if x else 0) + anterior[x]) >> 1)) & 0xFF
        cands.append((sum(min(v, 256 - v) for v in f3), 3, bytes(f3)))
        _, tipo, corpo = min(cands)
        bruto.append(tipo)
        bruto += corpo
        anterior = bytearray(linha)

    def pedaco(tipo, corpo):
        return (struct.pack(">I", len(corpo)) + tipo + corpo +
                struct.pack(">I", zlib.crc32(tipo + corpo) & 0xFFFFFFFF))

    with open(caminho, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(pedaco(b"IHDR",
                       struct.pack(">IIBBBBB", larg, alt, 8, 0, 0, 0, 0)))
        f.write(pedaco(b"IDAT", zlib.compress(bytes(bruto), 9)))
        f.write(pedaco(b"IEND", b""))


def principal():
    lon0, lat0, lon1, lat1 = relevo.CAIXA
    kmx = (lon1 - lon0) * 111.32 * math.cos(math.radians(20.4))
    kmy = (lat1 - lat0) * 110.57
    NX = int(kmx * 1000 / PASSO_M)
    NY = int(kmy * 1000 / PASSO_M)

    print("1. montando a grade fina (mesmas tiles do sombreado)")
    campo, tx0, ty0, larg, alt = relevo.monta_grade()
    print("   %d x %d = %.1f M amostras, caixa %.1f x %.1f km"
          % (larg, alt, larg * alt / 1e6, kmx, kmy))

    print("2. reduzindo para %d x %d células de %d m" % (NX, NY, PASSO_M))
    # A grade de origem vive em coordenadas de TILE (Mercator), nao em
    # lon/lat. Converter coluna por coluna e linha por linha e o unico
    # jeito de a celula de saida conter as amostras certas -- tratar a
    # imagem como se fosse lon/lat desloca o relevo alguns quilometros
    # para o norte, sem erro nenhum na tela.
    col_de_x = [-1] * larg
    for x in range(larg):
        lon = ((tx0 + (x + 0.5) / 256.0) / (1 << relevo.Z)) * 360.0 - 180.0
        i = int((lon - lon0) / (lon1 - lon0) * NX)
        col_de_x[x] = i if 0 <= i < NX else -1

    soma = [0.0] * (NX * NY)
    n = [0] * (NX * NY)
    for y in range(alt):
        lat = relevo.lat_de_tile_y(ty0 + (y + 0.5) / 256.0, relevo.Z)
        j = int((lat1 - lat) / (lat1 - lat0) * NY)
        if j < 0 or j >= NY:
            continue
        base_src, base_dst = y * larg, j * NX
        for x in range(larg):
            i = col_de_x[x]
            if i < 0:
                continue
            h = campo[base_src + x]
            if h is None or h < -1000:
                continue
            soma[base_dst + i] += h
            n[base_dst + i] += 1

    # Media, e nao min/max como em altimetria.py: la a pergunta e "ate onde
    # vai o chao nesta tela", aqui e "qual e a altura DESTE ponto". Media de
    # ~2 amostras finas (38 m) por celula de 50 m.
    sem_amostra = sum(1 for k in range(NX * NY) if not n[k])
    altura = [None] * (NX * NY)
    for k in range(NX * NY):
        if n[k]:
            altura[k] = soma[k] / n[k]
    reais = [h for h in altura if h is not None]
    hmin, hmax = min(reais), max(reais)
    BASE_M = int(hmin // 100 * 100)
    niveis = int((hmax - BASE_M) / DEGRAU_M)
    print("   chão de %d m a %d m -> base %d m, %d níveis de %d m"
          % (round(hmin), round(hmax), BASE_M, niveis, DEGRAU_M))
    if niveis > MAX_NIVEL:
        raise SystemExit(
            "a faixa de altura nao cabe em 8 bits: %d niveis de %d m. "
            "Aumente DEGRAU_M." % (niveis, DEGRAU_M))

    print("3. recortando por onde o site mostra risco")
    # A regra: terreno onde ha risco desenhado, e nao onde a divisa acaba.
    # Ver o cabecalho -- recortar so pelos tres municipios apagava o chao
    # sob as sirenes da Forquilha em Itabirito e sob a mancha da Doutor em
    # Barra Longa, que o site mostra.
    nomes, aneis = carrega_aneis()
    caixas = caixas_dos_aneis(aneis)
    print("   municípios: %s" % ", ".join(nomes))

    def marca(aneis_alvo, mascara):
        cx = caixas_dos_aneis(aneis_alvo)
        for anel, (x0, y0, x1, y1) in zip(aneis_alvo, cx):
            i0 = max(0, int((x0 - lon0) / (lon1 - lon0) * NX))
            i1 = min(NX - 1, int((x1 - lon0) / (lon1 - lon0) * NX))
            j0 = max(0, int((lat1 - y1) / (lat1 - lat0) * NY))
            j1 = min(NY - 1, int((lat1 - y0) / (lat1 - lat0) * NY))
            if i1 < i0 or j1 < j0:
                continue
            for j in range(j0, j1 + 1):
                lat = lat1 - (j + 0.5) / NY * (lat1 - lat0)
                base = j * NX
                for i in range(i0, i1 + 1):
                    if mascara[base + i]:
                        continue
                    lon = lon0 + (i + 0.5) / NX * (lon1 - lon0)
                    if dentro(lon, lat, [anel], [(x0, y0, x1, y1)]):
                        mascara[base + i] = 1

    m_mun = bytearray(NX * NY)
    marca(aneis, m_mun)
    n_mun = sum(m_mun)

    m_risco = bytearray(NX * NY)
    risco = aneis_de_poligonos("mancha-inundacao.geojson")
    n_mancha = len(risco)
    risco += aneis_de_poligonos("zas.geojson")
    marca(risco, m_risco)
    raio = int(round(FOLGA_KM * 1000 / PASSO_M))
    m_risco = dilata(m_risco, NX, NY, raio)
    print("   risco: %d anéis de mancha e %d de ZAS, mais %.1f km em volta "
          "(%d células de raio)" % (n_mancha, len(risco) - n_mancha,
                                    FOLGA_KM, raio))

    recorte = bytearray(NX * NY)
    for k in range(NX * NY):
        recorte[k] = 1 if (m_mun[k] or m_risco[k]) else 0
    n_dentro = sum(recorte)
    n_so_risco = n_dentro - n_mun
    print("   %d de %d células no recorte (%.0f%%): %d dos municípios e "
          "%d que só o risco alcança"
          % (n_dentro, NX * NY, 100.0 * n_dentro / (NX * NY), n_mun,
             n_so_risco))

    px = bytearray([SEM_DADO] * (NX * NY))
    n_dentro_sem_amostra = 0
    for k in range(NX * NY):
        if not recorte[k]:
            continue
        h = altura[k]
        if h is None:
            # Dentro do recorte e sem amostra fina: buraco de tile. Fica
            # SEM DADO -- herdar o vizinho seria inventar terreno, que e
            # justamente o que o recorte existe para nao fazer.
            n_dentro_sem_amostra += 1
            continue
        v = int(round((h - BASE_M) / DEGRAU_M))
        px[k] = 0 if v < 0 else (MAX_NIVEL if v > MAX_NIVEL else v)
    if n_dentro_sem_amostra:
        print("   %d células do recorte sem amostra fina (buraco de tile)"
              % n_dentro_sem_amostra)
    elif sem_amostra:
        print("   (as %d células sem amostra estão todas fora do recorte)"
              % sem_amostra)

    print("4. conferindo contra a grade fina")
    # A pergunta certa NAO e "a celula bate com a cota publicada?" -- o
    # modelo de elevacao le o Itacolomi 17 m mais baixo, e relevo.py ja
    # declara essa folga. A pergunta e se a REDUCAO de 6,5 M amostras para
    # 2,7 M celulas perdeu o terreno. Tolerancia: meio degrau de
    # quantizacao mais a variacao real dentro de uma celula de 50 m.
    TOL_M = DEGRAU_M / 2.0 + 15.0
    ok = True
    conferencia = []
    for nome, lon, lat, cota, tol, raio in relevo.PROVAS:
        i = int((lon - lon0) / (lon1 - lon0) * NX)
        j = int((lat1 - lat) / (lat1 - lat0) * NY)
        if not (0 <= i < NX and 0 <= j < NY):
            print("   %-22s FORA DA CAIXA" % nome)
            ok = False
            continue
        v = px[j * NX + i]
        fina = relevo.altura_em(campo, tx0, ty0, larg, alt, lon, lat, raio)
        if v == SEM_DADO:
            print("   %-22s sem dado (fora dos três municípios)" % nome)
            continue
        nossa = v * DEGRAU_M + BASE_M
        erro = nossa - (fina or 0)
        bom = fina is not None and abs(erro) <= TOL_M
        conferencia.append({"nome": nome, "lon": lon, "lat": lat,
                            "grade_3d_m": nossa,
                            "grade_fina_m": round(fina or 0),
                            "publicado_m": cota})
        print("   %-22s grade 3D %4d m, grade fina %4d m, %+5.1f m  %s"
              % (nome, nossa, round(fina or 0), erro,
                 "ok" if bom else "FORA (tolerância %.0f m)" % TOL_M))
        if not bom:
            ok = False
    if not ok:
        raise SystemExit("a grade de 50 m perdeu o terreno em algum ponto.")

    print("5. escrevendo")
    escreve_png_cinza(SAIDA_PNG, NX, NY, px)
    with io.open(SAIDA_META, "w", encoding="utf-8") as f:
        json.dump({
            "_sobre": ("Grade de elevação de %d m para o modo 3D. Um byte "
                       "por célula: altura = valor * %d + %d metros. O valor "
                       "%d quer dizer SEM DADO -- fora dos três municípios "
                       "do piloto, onde não há terreno medido para desenhar."
                       % (PASSO_M, DEGRAU_M, BASE_M, SEM_DADO)),
            "fonte": "tiles de elevação terrarium (SRTM/NASA e fontes "
                     "abertas), as mesmas do sombreado",
            "licenca": "dado público; ver https://github.com/tilezen/joerd",
            "aviso": ("Modelo de elevação, não levantamento topográfico. "
                      "Erra dezenas de metros em ponto isolado (o Itacolomi "
                      "sai 17 m mais baixo que a cota publicada). Serve para "
                      "a FORMA do terreno, não para a cota de um endereço."),
            "caixa": {"lon0": lon0, "lat0": lat0, "lon1": lon1, "lat1": lat1},
            "grade": [NX, NY],
            "passo_m": PASSO_M,
            "degrau_m": DEGRAU_M,
            "base_m": BASE_M,
            "sem_dado": SEM_DADO,
            "recorte": nomes,
            "recorte_regra": ("união dos três municípios com a mancha de "
                              "inundação e as ZAS, mais %.1f km em volta "
                              "destas: há terreno onde o site mostra risco"
                              % FOLGA_KM),
            "folga_risco_km": FOLGA_KM,
            "celulas_so_do_risco": n_so_risco,
            # Quanto da caixa tem terreno desenhavel. E o numero que paga
            # os 50 m: fora do recorte nao ha o que mostrar, e por isso o
            # PNG cabe em 311 KB em vez de 633 KB.
            "fracao_com_dado": round(n_dentro / float(NX * NY), 4),
            # A caixa, nao o recorte, e o que deixa de fora o rio Doce: a
            # mancha da Doutor segue 60 km alem de lon -43,10. Quem desenha
            # tem de dizer na tela que o terreno acaba ali.
            "aviso_borda": ("O terreno acaba na borda desta caixa. A mancha "
                            "da Doutor continua rio Doce abaixo, fora dela."),
            "tolerancia_conferencia_m": TOL_M,
            "conferencia": conferencia,
        }, f, ensure_ascii=False, separators=(",", ":"))

    kb = os.path.getsize(SAIDA_PNG) / 1024.0
    print("\n-> %s  (%.0f KB, %.0f KB depois do base64)"
          % (SAIDA_PNG, kb, kb * 4 / 3))
    print("-> %s  (%d B)" % (SAIDA_META, os.path.getsize(SAIDA_META)))
    print("   %d x %d células de %d m, %.1f bits por célula"
          % (NX, NY, PASSO_M, os.path.getsize(SAIDA_PNG) * 8.0 / (NX * NY)))
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
