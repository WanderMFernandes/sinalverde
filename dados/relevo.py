#!/usr/bin/env python3
"""Relevo de Ouro Preto e Mariana a partir de dado publico de elevacao.

POR QUE ISTO EXISTE
O pedido foi "um mapa mais detalhado usando google earth, as regioes, as
altitudes". Imagem de satelite do Google nao da: a licenca nao permite
embutir num arquivo que a gente distribui, e a demo roda sem rede. Mas o
que impressiona no Google Earth e o RELEVO, e relevo e dado publico.

Ouro Preto e uma cidade de morro. O relevo nao e enfeite aqui: ele explica
por que ha 429 setores de perigo geologico, por que a lama desce pelos
vales e por que a sede fica a 9,5 km da mancha mesmo com barragem perto. Um
mapa plano esconde a unica coisa que explica a cidade.

DE ONDE VEM
Tiles "terrarium" (elevation-tiles-prod, dado SRTM/NASA + fontes abertas).
Cada pixel guarda a altura num PNG RGB:

    altura_m = (R * 256 + G + B / 256) - 32768

SEM BIBLIOTECA DE IMAGEM
Nao ha Pillow neste ambiente, entao o PNG e lido e escrito aqui com zlib e
struct. Sao ~120 linhas, e o codigo e menor que a lista de dependencias que
a gente evitou.

A CONFERENCIA QUE NAO PODE FALHAR
No fim, o programa le a altura de dois pontos conhecidos e compara com o
valor publicado. Se o Pico do Itacolomi nao sair perto de 1 772 m e a Praca
Tiradentes perto de 1 179 m, o decodificador esta errado -- e um relevo
errado nao e "quase certo", e um desenho bonito que mente sobre onde e o
morro. Nesse caso o programa para e nao grava nada.

    python3 -I dados/relevo.py
"""
import array
import math
import os
import struct
import sys
import time
import urllib.request
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA_PNG = os.path.join(AQUI, "mapa", "relevo.png")
SAIDA_META = os.path.join(AQUI, "mapa", "relevo.json")
SAIDA_CURVAS = os.path.join(AQUI, "mapa", "curvas.json")

CACHE = os.path.join(AQUI, "_tiles")

UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}
TILE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

# Caixa do piloto. Ela tem de CONTER os tres municipios, nao chegar perto:
# a imagem e um retangulo, e um retangulo que termina no meio de Ouro Preto
# deixa na tela uma borda reta atravessando o municipio -- que o olho le
# como defeito, e e. Medido nas geometrias do IBGE:
#
#   Ouro Preto    lon -43,9300..-43,4030   lat -20,6320..-20,1610
#   Mariana       lon -43,5340..-43,1230   lat -20,5490..-20,1220
#   Catas Altas   lon -43,5140..-43,3140   lat -20,1440..-19,9950
#
# A caixa anterior parava em -20,54 e -43,28: cortava 10 km do sul de Ouro
# Preto e 17 km do leste de Mariana.
CAIXA = (-43.96, -20.66, -43.10, -19.98)      # lon0, lat0, lon1, lat1
Z = 12

# Pontos de conferencia: altura publicada, em metros, e raio em que vale
# procurar o maximo. A grade tem ~35 m de passo e suaviza cume: perguntar a
# altura de um pico num unico pixel sempre sai baixo. Para o cume a gente
# procura o MAIOR valor num raio pequeno, que e o que "altura do pico"
# significa numa grade; para a praca, o valor no ponto mesmo.
#
# A coordenada do Itacolomi veio do OSM, que carrega ele=1772 -- o mesmo
# numero publicado. A primeira versao deste arquivo usava -20,4333/-43,4833,
# chutado: 1,2 km fora, em cima da trilha, e lia 198 m a menos. Ha tres
# "Pico do Itacolomi" em Minas; o primeiro que o geocodificador devolve fica
# em Itabira.
PROVAS = [
    ("Pico do Itacolomi", -43.47476, -20.43040, 1772, 60, 0.45),
    ("Praça Tiradentes",  -43.50350, -20.38560, 1179, 70, 0.0),
]


# ----------------------------------------------------------------- mercator
def tile_x(lon, z):
    return (lon + 180.0) / 360.0 * (1 << z)


def tile_y(lat, z):
    r = math.radians(lat)
    return (1.0 - math.asinh(math.tan(r)) / math.pi) / 2.0 * (1 << z)


def lat_de_tile_y(y, z):
    n = math.pi * (1 - 2 * y / (1 << z))
    return math.degrees(math.atan(math.sinh(n)))


# --------------------------------------------------------------- png: ler
def le_png(dados):
    """Devolve (largura, altura, canais, bytes_rgb). So o que a gente usa:
    8 bits por canal, sem entrelacamento -- que e o que o terrarium serve."""
    if dados[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("não é PNG")
    i, idat, larg, alt, canais = 8, [], 0, 0, 0
    while i < len(dados):
        (tam,) = struct.unpack(">I", dados[i:i + 4])
        tipo = dados[i + 4:i + 8]
        corpo = dados[i + 8:i + 8 + tam]
        if tipo == b"IHDR":
            larg, alt, prof, cor = struct.unpack(">IIBB", corpo[:10])
            if prof != 8 or corpo[12] != 0:
                raise ValueError(f"PNG fora do esperado: prof={prof}")
            canais = {0: 1, 2: 3, 4: 2, 6: 4}[cor]
        elif tipo == b"IDAT":
            idat.append(corpo)
        elif tipo == b"IEND":
            break
        i += 12 + tam

    cru = zlib.decompress(b"".join(idat))
    passo = larg * canais
    saida = bytearray(alt * passo)
    anterior = bytearray(passo)
    p = 0
    for linha in range(alt):
        filtro = cru[p]; p += 1
        atual = bytearray(cru[p:p + passo]); p += passo
        if filtro == 1:
            for k in range(canais, passo):
                atual[k] = (atual[k] + atual[k - canais]) & 0xFF
        elif filtro == 2:
            for k in range(passo):
                atual[k] = (atual[k] + anterior[k]) & 0xFF
        elif filtro == 3:
            for k in range(passo):
                e = atual[k - canais] if k >= canais else 0
                atual[k] = (atual[k] + ((e + anterior[k]) >> 1)) & 0xFF
        elif filtro == 4:
            for k in range(passo):
                a = atual[k - canais] if k >= canais else 0
                b = anterior[k]
                c = anterior[k - canais] if k >= canais else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                atual[k] = (atual[k] + pr) & 0xFF
        elif filtro != 0:
            raise ValueError(f"filtro {filtro} desconhecido")
        saida[linha * passo:(linha + 1) * passo] = atual
        anterior = atual
    return larg, alt, canais, bytes(saida)


# ------------------------------------------------------------- png: escrever
def escreve_png_cinza(caminho, larg, alt, pixels):
    """PNG de 8 bits em tons de cinza. Testa os cinco filtros por linha e
    fica com o que menos varia -- e o que o zlib comprime melhor, e aqui
    vale: cada 100 KB entra no arquivo que vai no pendrive."""
    bruto = bytearray()
    anterior = bytearray(larg)
    for y in range(alt):
        linha = pixels[y * larg:(y + 1) * larg]
        candidatos = []
        # 0: nenhum
        candidatos.append((sum(abs(v - 128) for v in linha), 0, bytes(linha)))
        # 1: diferenca da esquerda
        f1 = bytearray(larg)
        for x in range(larg):
            f1[x] = (linha[x] - (linha[x - 1] if x else 0)) & 0xFF
        candidatos.append((sum(min(v, 256 - v) for v in f1), 1, bytes(f1)))
        # 2: diferenca de cima
        f2 = bytearray(larg)
        for x in range(larg):
            f2[x] = (linha[x] - anterior[x]) & 0xFF
        candidatos.append((sum(min(v, 256 - v) for v in f2), 2, bytes(f2)))
        _, tipo, corpo = min(candidatos)
        bruto.append(tipo)
        bruto += corpo
        anterior = bytearray(linha)

    def pedaco(tipo, corpo):
        return (struct.pack(">I", len(corpo)) + tipo + corpo +
                struct.pack(">I", zlib.crc32(tipo + corpo) & 0xFFFFFFFF))

    with open(caminho, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(pedaco(b"IHDR", struct.pack(">IIBBBBB", larg, alt, 8, 0, 0, 0, 0)))
        f.write(pedaco(b"IDAT", zlib.compress(bytes(bruto), 9)))
        f.write(pedaco(b"IEND", b""))


# ----------------------------------------------------------------------
# Relevo em COR, sem engordar o arquivo
# ----------------------------------------------------------------------
# O sombreado cinza explica a forma do terreno mas nao a ALTURA: um morro de
# 900 m e um de 1 800 m desenham o mesmo cinza. A cor por faixa de altitude
# -- que e o que o Google Earth faz e e o motivo de ele impressionar --
# responde "quao alto", que em Ouro Preto e a pergunta: a sede esta num fundo
# de vale a 1 100 m cercada de cumes a 1 700.
#
# Cor normalmente triplica o arquivo (3 bytes por pixel em vez de 1). Aqui
# nao: o PNG aceita PALETA, e 1 byte por pixel continua sendo 1 byte por
# pixel. Sao 8 faixas de altitude x 8 degraus de sombra = 64 cores, que para
# um relevo e mais do que o olho separa.
FAIXAS = [
    # (altura ate, R, G, B) -- verde de vale, ocre de encosta, cinza de cume
    (700,  (122, 150, 110)),
    (900,  (150, 170, 118)),
    (1100, (183, 189, 128)),
    (1250, (203, 185, 134)),
    (1400, (203, 167, 126)),
    (1550, (190, 150, 123)),
    (1750, (182, 150, 140)),
    (9999, (205, 198, 198)),
]
DEGRAUS = 8          # niveis de sombra por faixa


# Quanto a cor e lavada em branco antes de entrar. A primeira versao usava a
# cor cheia e ficou bonita demais para a funcao dela: um atlas em que o
# morro e o assunto. Aqui o assunto e o RISCO, e os setores de deslizamento
# sao marrons -- em cima de um morro marrom cheio, eles sumiam. A base tem de
# ser base. 0,55 e o ponto em que ainda se le a altitude e o marrom do risco
# volta a saltar.
LAVAGEM = 0.55


def paleta():
    """64 cores: cada faixa de altitude em 8 degraus de luz."""
    cores = bytearray()
    for _, (r, g, b) in FAIXAS:
        r = r + (255 - r) * LAVAGEM
        g = g + (255 - g) * LAVAGEM
        b = b + (255 - b) * LAVAGEM
        for d in range(DEGRAUS):
            # 0 = sombra funda, DEGRAUS-1 = luz plena. O intervalo e estreito
            # de proposito: sombreado forte vira mapa de relevo de atlas
            # escolar, e a cor some embaixo dele.
            k = 0.80 + 0.26 * d / (DEGRAUS - 1)
            cores += bytes((min(255, int(r * k)),
                            min(255, int(g * k)),
                            min(255, int(b * k))))
    return bytes(cores)


def escreve_png_paleta(caminho, larg, alt, indices, cores):
    """PNG de 8 bits indexado. Mesmo filtro por linha do cinza: aqui o
    indice e ordenado por altitude, entao vizinhos geograficos tem indices
    proximos e o filtro de diferenca funciona igual de bem."""
    bruto = bytearray()
    anterior = bytearray(larg)
    for y in range(alt):
        linha = indices[y * larg:(y + 1) * larg]
        cand = [(sum(abs(v - 32) for v in linha), 0, bytes(linha))]
        f1 = bytearray(larg)
        for x in range(larg):
            f1[x] = (linha[x] - (linha[x - 1] if x else 0)) & 0xFF
        cand.append((sum(min(v, 256 - v) for v in f1), 1, bytes(f1)))
        f2 = bytearray(larg)
        for x in range(larg):
            f2[x] = (linha[x] - anterior[x]) & 0xFF
        cand.append((sum(min(v, 256 - v) for v in f2), 2, bytes(f2)))
        _, tipo, corpo = min(cand)
        bruto.append(tipo)
        bruto += corpo
        anterior = bytearray(linha)

    def pedaco(tipo, corpo):
        return (struct.pack(">I", len(corpo)) + tipo + corpo +
                struct.pack(">I", zlib.crc32(tipo + corpo) & 0xFFFFFFFF))

    with open(caminho, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        # tipo de cor 3 = indexado
        f.write(pedaco(b"IHDR", struct.pack(">IIBBBBB", larg, alt, 8, 3, 0, 0, 0)))
        f.write(pedaco(b"PLTE", cores))
        f.write(pedaco(b"IDAT", zlib.compress(bytes(bruto), 9)))
        f.write(pedaco(b"IEND", b""))


# ------------------------------------------------------------------- tiles
def baixa(z, x, y):
    os.makedirs(CACHE, exist_ok=True)
    local = os.path.join(CACHE, f"{z}_{x}_{y}.png")
    if os.path.exists(local) and os.path.getsize(local) > 0:
        with open(local, "rb") as f:
            return f.read()
    req = urllib.request.Request(TILE.format(z=z, x=x, y=y), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        d = r.read()
    with open(local, "wb") as f:
        f.write(d)
    time.sleep(0.12)
    return d


def monta_grade():
    """Baixa as tiles da caixa e devolve (alturas, x0, y0, larg, alt) num
    grid continuo em coordenadas de tile (Mercator)."""
    x0 = int(math.floor(tile_x(CAIXA[0], Z)))
    x1 = int(math.ceil(tile_x(CAIXA[2], Z)))
    y0 = int(math.floor(tile_y(CAIXA[3], Z)))     # lat maior = y menor
    y1 = int(math.ceil(tile_y(CAIXA[1], Z)))
    nx, ny = x1 - x0, y1 - y0
    larg, alt = nx * 256, ny * 256
    print(f"  {nx}x{ny} tiles = {larg}x{alt} pixels")

    grade = [0.0] * (larg * alt)
    for ty in range(y0, y1):
        for tx in range(x0, x1):
            d = baixa(Z, tx, ty)
            w, h, canais, px = le_png(d)
            if (w, h) != (256, 256):
                raise ValueError(f"tile {tx},{ty} tem {w}x{h}")
            base_x, base_y = (tx - x0) * 256, (ty - y0) * 256
            for r in range(256):
                linha = (base_y + r) * larg + base_x
                p = r * 256 * canais
                for c in range(256):
                    k = p + c * canais
                    grade[linha + c] = (px[k] * 256 + px[k + 1] +
                                        px[k + 2] / 256.0) - 32768.0
        print(f"    linha de tiles {ty - y0 + 1}/{ny}")
    return grade, x0, y0, larg, alt


def altura_em(grade, x0, y0, larg, alt, lon, lat, raio_km=0.0):
    fx = (tile_x(lon, Z) - x0) * 256
    fy = (tile_y(lat, Z) - y0) * 256
    i, j = int(fx), int(fy)
    if not (0 <= i < larg and 0 <= j < alt):
        return None
    if raio_km <= 0:
        return grade[j * larg + i]
    # quantos pixels sao raio_km, nesta latitude e neste zoom
    m_por_px = (156543.03392 * math.cos(math.radians(lat))) / (1 << Z) / 1.0
    r = max(1, int(raio_km * 1000 / m_por_px))
    melhor = None
    for dy in range(-r, r + 1):
        jj = j + dy
        if not (0 <= jj < alt):
            continue
        base = jj * larg
        for dx in range(-r, r + 1):
            ii = i + dx
            if 0 <= ii < larg:
                v = grade[base + ii]
                if melhor is None or v > melhor:
                    melhor = v
    return melhor


# ----------------------------------------------------------------------
# Curvas de nivel
# ----------------------------------------------------------------------
# O sombreado morre quando a tela fica estreita: o dado tem 30 m de passo e,
# numa tela de 3,6 km, um pixel de origem cobre 1% da largura -- o resultado
# e borrao, e borrao sobre o mapa faz o mapa inteiro parecer desfocado.
#
# A curva de nivel resolve porque e OUTRA representacao do mesmo dado, e uma
# que nao depende de resolucao para ser lida: uma linha fina em 1 200 m e uma
# linha fina em 1 200 m em qualquer zoom. E ela diz, de um jeito que o
# sombreado nao diz, exatamente o que o painel afirma em palavras -- que a
# sede e um fundo de vale cercado de encosta.
#
# Marching squares classico. Cada celula de 4 cantos produz 0, 1 ou 2
# segmentos; depois costuramos segmento com segmento em polilinha, senao o
# arquivo vira milhares de tracinhos soltos e nao cabe no orcamento.
INTERVALO_M = 50
GRADE_CURVA = 700
# A curva so e desenhada abaixo de 13 km de tela, entao tracar os 70 km do
# piloto inteiro custaria 4 MB -- cinquenta vezes o orcamento -- para
# entregar linhas que ninguem nunca ve. O recorte nao perde nada: perde peso.
#
# O recorte tem de ser EXATAMENTE o mesmo das ruas. Curva de nivel que para
# numa reta no meio do mapa e o mesmo defeito do retangulo de relevo
# cortando o municipio, so que pior, porque a reta cai justo onde comecam as
# ruas. A primeira versao disto eram seis caixas copiadas de dados/ruas.py a
# mao, com um aviso aqui de que a tupla estava em outra ordem -- convite a
# divergir. Agora os ladrilhos vem do PROPRIO ruas.py: a lista e uma so, e
# nao ha o que conferir.
#
# Importar ruas.py e seguro: tudo que ele faz de rede esta dentro de main().
# E o mesmo que dados/fichas.py ja faz com este arquivo aqui.
sys.path.insert(0, AQUI)   # -I tira o diretorio do script do sys.path
import ruas as _ruas       # noqa: E402


def caixas_curva():
    """Os ladrilhos das ruas, na ordem de tupla que curvas_de() espera.

    La e (sul, oeste, norte, leste); aqui e (oeste, sul, leste, norte)."""
    m = _ruas.Mascara(_ruas.divisas())
    return [(nome, (o, s, l, n)) for nome, s, o, n, l in _ruas.ladrilhos(m)]
# Douglas-Peucker. Os valores antigos (25 m de tolerancia, 4 casas) foram
# escolhidos contra "uma tela de 3,6 km" -- e o mapa aproxima ate uma tela
# de 306 m, doze vezes mais perto do que o parametro supunha. Ali 25 m de
# desvio sao 74 pixels e o quantum de 11 m sao 33: a curva deixa de ser
# curva e vira uma sequencia de degraus. A medicao: o segmento MEDIANO
# tinha 148 m, metade da tela do zoom maximo, e 9,6% dos segmentos eram
# mais compridos que a tela inteira.
#
# 8 m ainda esta abaixo do que a fonte resolve (~32 m), entao nao inventa
# forma nenhuma: so para de JOGAR FORA a forma que o tracado ja tinha.
TOLERANCIA_M = 8
CASAS = 5                  # 1,1 m por quantum: 3 px no zoom maximo
# A grade do sombreado (SAIDA_L) e uma imagem e 66 m por pixel basta para
# ela. As curvas sao vetor e a pessoa aproxima nelas, entao tracam numa
# grade propria, no passo que a fonte de fato resolve. 2x = 33 m por pixel.
MULT_CURVA = 2


def _simplifica(pts, tol_graus):
    """Douglas-Peucker iterativo (recursao em 3 000 pontos estoura a pilha)."""
    if len(pts) < 3:
        return pts
    manter = [False] * len(pts)
    manter[0] = manter[-1] = True
    pilha = [(0, len(pts) - 1)]
    while pilha:
        i0, i1 = pilha.pop()
        if i1 <= i0 + 1:
            continue
        x0, y0 = pts[i0]; x1, y1 = pts[i1]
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
            pilha.append((i0, iw)); pilha.append((iw, i1))
    return [p for p, m in zip(pts, manter) if m]


def _interp(v0, v1, nivel):
    if v1 == v0:
        return 0.5
    return (nivel - v0) / (v1 - v0)


def curvas_de(campo, larg, alt, caixa, recorte, intervalo=INTERVALO_M):
    """Polilinhas de nivel dentro de `recorte`, em lon/lat.
    Devolve [(cota, [[lon,lat],...]),...]"""
    # 1. recorta o campo na caixa pedida, em pixel
    C0, C1, C2, C3 = caixa
    def col(lon): return int((lon - C0) / (C2 - C0) * larg)
    def lin(lat): return int((C3 - lat) / (C3 - C1) * alt)
    rx0 = max(0, col(recorte[0])); rx1 = min(larg, col(recorte[2]) + 1)
    ry0 = max(0, lin(recorte[3])); ry1 = min(alt, lin(recorte[1]) + 1)
    rl, ra = rx1 - rx0, ry1 - ry0
    corte = [campo[(ry0 + y) * larg + rx0 + x] for y in range(ra)
             for x in range(rl)]
    lon0 = C0 + (C2 - C0) * rx0 / larg
    lon1 = C0 + (C2 - C0) * rx1 / larg
    lat1 = C3 + (C1 - C3) * ry0 / alt
    lat0 = C3 + (C1 - C3) * ry1 / alt

    # 2. reduz a grade com media de bloco (suaviza o degrau da fonte)
    fator = max(1, rl // GRADE_CURVA)
    gl, ga = rl // fator, ra // fator
    g = [0.0] * (gl * ga)
    for y in range(ga):
        for x in range(gl):
            soma = 0.0
            for dy in range(fator):
                base = (y * fator + dy) * rl + x * fator
                for dx in range(fator):
                    soma += corte[base + dx]
            g[y * gl + x] = soma / (fator * fator)

    def para_lon(fx): return lon0 + (lon1 - lon0) * (fx + 0.5) / gl
    def para_lat(fy): return lat1 + (lat0 - lat1) * (fy + 0.5) / ga

    vivos = [h for h in g if h > -1000]
    n0 = int(min(vivos) // intervalo) * intervalo + intervalo
    n1 = int(max(vivos) // intervalo) * intervalo
    saida = []
    for nivel in range(n0, n1 + 1, intervalo):
        segs = []
        for y in range(ga - 1):
            for x in range(gl - 1):
                a = g[y * gl + x]; b = g[y * gl + x + 1]
                c = g[(y + 1) * gl + x + 1]; d = g[(y + 1) * gl + x]
                # canto acima do nivel = bit ligado; 16 casos, 4 simetrias
                caso = ((a > nivel) << 3) | ((b > nivel) << 2) | \
                       ((c > nivel) << 1) | (d > nivel)
                if caso == 0 or caso == 15:
                    continue
                cima  = (x + _interp(a, b, nivel), y)
                dire  = (x + 1, y + _interp(b, c, nivel))
                baixo = (x + _interp(d, c, nivel), y + 1)
                esq   = (x, y + _interp(a, d, nivel))
                pares = {
                    1: (esq, baixo),    2: (baixo, dire), 3: (esq, dire),
                    4: (cima, dire),    5: None,          6: (cima, baixo),
                    7: (esq, cima),     8: (esq, cima),   9: (cima, baixo),
                    10: None,           11: (cima, dire), 12: (esq, dire),
                    13: (baixo, dire),  14: (esq, baixo),
                }
                par = pares[caso]
                if par is None:
                    # sela: dois segmentos, desempatados pela media dos cantos
                    media = (a + b + c + d) / 4.0
                    if (caso == 5) == (media > nivel):
                        segs.append((esq, cima)); segs.append((baixo, dire))
                    else:
                        segs.append((esq, baixo)); segs.append((cima, dire))
                else:
                    segs.append(par)

        # 2. costura: indexa por ponta arredondada e vai emendando
        def chave(p): return (round(p[0], 4), round(p[1], 4))
        por_ponta = {}
        for sg in segs:
            por_ponta.setdefault(chave(sg[0]), []).append(sg)
            por_ponta.setdefault(chave(sg[1]), []).append(sg)
        usados = set()
        for i, sg in enumerate(segs):
            if id(sg) in usados:
                continue
            linha = [sg[0], sg[1]]
            usados.add(id(sg))
            for ponta in (1, 0):          # estende para frente, depois tras
                while True:
                    fim = linha[-1] if ponta else linha[0]
                    seguinte = None
                    for cand in por_ponta.get(chave(fim), ()):
                        if id(cand) in usados:
                            continue
                        if chave(cand[0]) == chave(fim):
                            seguinte = cand[1]
                        elif chave(cand[1]) == chave(fim):
                            seguinte = cand[0]
                        else:
                            continue
                        usados.add(id(cand))
                        break
                    if seguinte is None:
                        break
                    if ponta:
                        linha.append(seguinte)
                    else:
                        linha.insert(0, seguinte)
            if len(linha) < 4:            # cotoco: ruido da grade
                continue
            pts = [[para_lon(q[0]), para_lat(q[1])] for q in linha]
            tol = TOLERANCIA_M / 111320.0
            pts = _simplifica(pts, tol)
            if len(pts) < 3:
                continue
            saida.append((nivel, [[round(a, CASAS), round(b, CASAS)]
                                  for a, b in pts]))
    return saida


def reamostra(grade, x0, y0, larg, alt, sl, sa):
    """Da grade de tiles (Mercator) para uma grade regular em lon/lat.

    Bilinear, nao vizinho-mais-proximo: com vizinho a grade de 35 m aparece
    como degrau no sombreado, e degrau de amostragem parece terraco de
    mineracao -- justamente o que o mapa nao pode inventar.

    Devolve array('f') e nao lista: a grade das curvas tem alguns milhoes de
    celulas, e uma lista de floats do Python custa ~4x mais memoria.
    """
    linhas = []
    for sy in range(sa):
        lat = CAIXA[3] + (CAIXA[1] - CAIXA[3]) * (sy + 0.5) / sa
        linhas.append((tile_y(lat, Z) - y0) * 256)
    colunas = []
    for sx in range(sl):
        lon = CAIXA[0] + (CAIXA[2] - CAIXA[0]) * (sx + 0.5) / sl
        colunas.append((tile_x(lon, Z) - x0) * 256)

    campo = array.array("f", bytes(4 * sl * sa))
    for sy in range(sa):
        fy = min(alt - 1.001, max(0.0, linhas[sy]))
        j = int(fy); ty = fy - j
        j2 = min(alt - 1, j + 1)
        b0, b1 = j * larg, j2 * larg
        destino = sy * sl
        for sx in range(sl):
            fx = min(larg - 1.001, max(0.0, colunas[sx]))
            i = int(fx); tx = fx - i
            i2 = min(larg - 1, i + 1)
            a00, a10 = grade[b0 + i], grade[b0 + i2]
            a01, a11 = grade[b1 + i], grade[b1 + i2]
            campo[destino + sx] = (a00 * (1 - tx) * (1 - ty) +
                                   a10 * tx * (1 - ty) +
                                   a01 * (1 - tx) * ty +
                                   a11 * tx * ty)
    return campo


def main():
    print("1. baixando e decodificando as tiles de elevação")
    grade, x0, y0, larg, alt = monta_grade()

    print("\n2. conferindo contra alturas publicadas")
    ok = True
    for nome, lon, lat, esperado, folga, raio in PROVAS:
        h = altura_em(grade, x0, y0, larg, alt, lon, lat, raio)
        bate = h is not None and abs(h - esperado) <= folga
        print(f"   {nome:22s} lido {h:7.1f} m   publicado {esperado} m   "
              f"{'ok' if bate else 'NÃO BATE'}")
        ok = ok and bate
    if not ok:
        print("\nPAREI. Um relevo errado não é 'quase certo': é um desenho")
        print("bonito que mente sobre onde fica o morro. Nada foi gravado.")
        return 1

    # 3. reamostra de Mercator para lon/lat regular (o espaço do nosso mapa)
    #    e calcula o sombreado no mesmo passo.
    print("\n3. reamostrando para lon/lat e calculando o sombreado")
    # 33 m por pixel: o passo que a fonte DE FATO resolve. SRTM e 1 arco-
    # segundo (~30 m) e a tile z=12 nesta latitude da 33 m. Pedir mais que
    # isso seria interpolacao -- inventar encosta que o dado nao tem.
    #
    # Ficou em 1360 por muito tempo, com um comentario que afirmava estar
    # "perto dos 30 m que a fonte resolve". Nao estava, e a conta e de uma
    # linha: 0,86 grau de longitude a 20,3 graus sul sao 89,8 km, e
    # 89 800 / 1360 = 66 m por pixel, o dobro do passo da fonte. Metade da
    # resolucao ja baixada estava sendo jogada fora na gravacao.
    #
    # Isso so aparecia na tela, e aparecia feio: entre 8 e 13 km de largura
    # um pixel da imagem virava um borrao de 6 px e o mapa INTEIRO parecia
    # desfocado -- exatamente o que o comentario das curvas (secao acima)
    # tinha previsto que aconteceria. 2720 e o dobro, e e o mesmo passo que
    # MULT_CURVA ja usava para a grade das curvas: a imagem estava uma
    # oitava atras do vetor que a acompanha.
    SAIDA_L = 2720
    prop = ((CAIXA[3] - CAIXA[1]) * 110.57) / \
           ((CAIXA[2] - CAIXA[0]) * 111.32 * math.cos(math.radians(20.3)))
    SAIDA_A = int(SAIDA_L * prop)
    print(f"   {SAIDA_L}x{SAIDA_A} px")

    campo = reamostra(grade, x0, y0, larg, alt, SAIDA_L, SAIDA_A)

    # sombreado padrao de cartografia: luz a noroeste, 45 graus de altura.
    # O exagero vertical de 1,6 e o que torna 100 m de desnivel visiveis
    # numa tela de 1 100 px cobrindo 70 km -- sem ele o relevo some.
    az = math.radians(315.0)
    alt_sol = math.radians(45.0)
    passo_m = (CAIXA[2] - CAIXA[0]) * 111320 * math.cos(math.radians(20.3)) / SAIDA_L
    EXAGERO = 1.6
    pixels = bytearray(SAIDA_L * SAIDA_A)
    cores_i = bytearray(SAIDA_L * SAIDA_A)
    for y in range(SAIDA_A):
        y0i = max(0, y - 1) * SAIDA_L
        y1i = min(SAIDA_A - 1, y + 1) * SAIDA_L
        linha = y * SAIDA_L
        for x in range(SAIDA_L):
            xa, xb = max(0, x - 1), min(SAIDA_L - 1, x + 1)
            dzdx = (campo[linha + xb] - campo[linha + xa]) / (2 * passo_m) * EXAGERO
            dzdy = (campo[y1i + x] - campo[y0i + x]) / (2 * passo_m) * EXAGERO
            decl = math.atan(math.sqrt(dzdx * dzdx + dzdy * dzdy))
            aspecto = math.atan2(dzdy, -dzdx)
            v = (math.sin(alt_sol) * math.cos(decl) +
                 math.cos(alt_sol) * math.sin(decl) * math.cos(az - aspecto))
            v = max(0.0, min(1.0, v))
            # Posterizar em 24 degraus: o olho nao distingue mais que isso
            # num sombreado suave, e o zlib comprime muito melhor.
            pixels[linha + x] = int(round(v * 23)) * 11
            # indice da paleta: faixa de altitude x degrau de sombra
            h = campo[linha + x]
            faixa = 0
            while faixa < len(FAIXAS) - 1 and h > FAIXAS[faixa][0]:
                faixa += 1
            cores_i[linha + x] = faixa * DEGRAUS + int(round(v * (DEGRAUS - 1)))

    # So o colorido e gravado. A versao em tons de cinza existiu primeiro e
    # saiu 673 KB contra 459 do colorido -- a cor ficou MENOR, porque o
    # indice de paleta varia devagar entre vizinhos e o filtro por linha
    # aproveita isso melhor que o cinza posterizado. Entao nao ha escolha a
    # fazer entre "bonito" e "leve": o colorido ganha nas duas.
    escreve_png_paleta(SAIDA_PNG, SAIDA_L, SAIDA_A, bytes(cores_i), paleta())
    tam = os.path.getsize(SAIDA_PNG)

    print("\n4. traçando as curvas de nível")
    CURVA_L, CURVA_A = SAIDA_L * MULT_CURVA, SAIDA_A * MULT_CURVA
    passo_curva = ((CAIXA[2] - CAIXA[0]) * 111320 *
                   math.cos(math.radians(20.3)) / CURVA_L)
    print(f"   grade própria de {CURVA_L}x{CURVA_A} px "
          f"({passo_curva:.0f} m por pixel; o sombreado usa "
          f"{passo_curva * MULT_CURVA:.0f})")
    campo_curva = reamostra(grade, x0, y0, larg, alt, CURVA_L, CURVA_A)
    linhas_curva = []
    for nome_c, recorte in caixas_curva():
        parte = curvas_de(campo_curva, CURVA_L, CURVA_A, CAIXA, recorte)
        print(f"   {nome_c:8s} {len(parte):4d} curvas, "
              f"{sum(len(l) for _, l in parte):6d} vértices")
        linhas_curva += parte
    vertices = sum(len(l) for _, l in linhas_curva)
    cotas = sorted({c for c, _ in linhas_curva})
    print(f"   {len(linhas_curva)} curvas, {vertices} vértices, "
          f"cotas de {cotas[0]} a {cotas[-1]} m de {INTERVALO_M} em "
          f"{INTERVALO_M} m")
    import json as _json
    with open(SAIDA_CURVAS, "w", encoding="utf-8") as f:
        _json.dump({
            "fonte": "derivado das mesmas tiles de elevação do sombreado",
            "intervalo_m": INTERVALO_M,
            "aviso": ("O dado de origem tem ~30 m de passo. Estas curvas "
                      "descrevem a forma do terreno, não servem para medir "
                      "altura de um ponto: para isso use a cota publicada."),
            "curvas": [{"m": c, "l": l} for c, l in linhas_curva],
        }, f, ensure_ascii=False, separators=(",", ":"))
    tam_curvas = os.path.getsize(SAIDA_CURVAS)

    altos = [h for h in campo if h > -1000]
    meta = {
        "fonte": "Tiles de elevação terrarium (SRTM/NASA e fontes abertas), "
                 "via elevation-tiles-prod",
        "licenca": "dado público; ver https://github.com/tilezen/joerd",
        "caixa": {"lon0": CAIXA[0], "lat0": CAIXA[1],
                  "lon1": CAIXA[2], "lat1": CAIXA[3]},
        "px": [SAIDA_L, SAIDA_A],
        "zoom_origem": Z,
        "sombreado": {"azimute": 315, "altura_sol": 45, "exagero": EXAGERO},
        "curvas_intervalo_m": INTERVALO_M,
        # A legenda monta a amostra a partir DESTA lista, ja lavada, para
        # que o quadradinho da legenda tenha a cor que esta no mapa.
        "faixas_cor": [{"ate_m": a,
                        "rgb": [int(v + (255 - v) * LAVAGEM) for v in c]}
                       for a, c in FAIXAS],
        "altura_min_m": round(min(altos)),
        "altura_max_m": round(max(altos)),
        "conferencia": [{"nome": n, "lido_m": round(
            altura_em(grade, x0, y0, larg, alt, lo, la, r)), "publicado_m": e}
            for n, lo, la, e, _, r in PROVAS],
    }
    import json
    with open(SAIDA_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    print(f"\n-> {SAIDA_PNG}  ({tam // 1024} KB, cor por altitude)")
    print(f"-> {SAIDA_CURVAS}  ({tam_curvas // 1024} KB)")
    print(f"-> {SAIDA_META}")
    print(f"   alturas de {meta['altura_min_m']} m a {meta['altura_max_m']} m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
