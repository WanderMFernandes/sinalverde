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
CACHE = os.path.join(AQUI, "_tiles")

UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}
TILE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

# Caixa do piloto, com folga. Relevo so importa da escala do municipio para
# baixo; acima disso ele vira textura cinza sem informacao.
CAIXA = (-43.98, -20.54, -43.28, -20.00)      # lon0, lat0, lon1, lat1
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
    SAIDA_L = 1100
    prop = ((CAIXA[3] - CAIXA[1]) * 110.57) / \
           ((CAIXA[2] - CAIXA[0]) * 111.32 * math.cos(math.radians(20.3)))
    SAIDA_A = int(SAIDA_L * prop)
    print(f"   {SAIDA_L}x{SAIDA_A} px")

    # tabela de linhas de origem: uma por linha de saída
    linhas = []
    for sy in range(SAIDA_A):
        lat = CAIXA[3] + (CAIXA[1] - CAIXA[3]) * (sy + 0.5) / SAIDA_A
        linhas.append((tile_y(lat, Z) - y0) * 256)
    colunas = []
    for sx in range(SAIDA_L):
        lon = CAIXA[0] + (CAIXA[2] - CAIXA[0]) * (sx + 0.5) / SAIDA_L
        colunas.append((tile_x(lon, Z) - x0) * 256)

    # Bilinear, nao vizinho-mais-proximo: com vizinho a grade de 35 m
    # aparece como degrau no sombreado, e degrau de amostragem parece
    # terraco de mineracao -- justamente o que o mapa nao pode inventar.
    campo = [0.0] * (SAIDA_L * SAIDA_A)
    for sy in range(SAIDA_A):
        fy = min(alt - 1.001, max(0.0, linhas[sy]))
        j = int(fy); ty = fy - j
        j2 = min(alt - 1, j + 1)
        b0, b1 = j * larg, j2 * larg
        destino = sy * SAIDA_L
        for sx in range(SAIDA_L):
            fx = min(larg - 1.001, max(0.0, colunas[sx]))
            i = int(fx); tx = fx - i
            i2 = min(larg - 1, i + 1)
            a00, a10 = grade[b0 + i], grade[b0 + i2]
            a01, a11 = grade[b1 + i], grade[b1 + i2]
            campo[destino + sx] = (a00 * (1 - tx) * (1 - ty) +
                                   a10 * tx * (1 - ty) +
                                   a01 * (1 - tx) * ty +
                                   a11 * tx * ty)

    # sombreado padrao de cartografia: luz a noroeste, 45 graus de altura.
    # O exagero vertical de 1,6 e o que torna 100 m de desnivel visiveis
    # numa tela de 1 100 px cobrindo 70 km -- sem ele o relevo some.
    az = math.radians(315.0)
    alt_sol = math.radians(45.0)
    passo_m = (CAIXA[2] - CAIXA[0]) * 111320 * math.cos(math.radians(20.3)) / SAIDA_L
    EXAGERO = 1.6
    pixels = bytearray(SAIDA_L * SAIDA_A)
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

    escreve_png_cinza(SAIDA_PNG, SAIDA_L, SAIDA_A, bytes(pixels))
    tam = os.path.getsize(SAIDA_PNG)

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
        "altura_min_m": round(min(altos)),
        "altura_max_m": round(max(altos)),
        "conferencia": [{"nome": n, "lido_m": round(
            altura_em(grade, x0, y0, larg, alt, lo, la, r)), "publicado_m": e}
            for n, lo, la, e, _, r in PROVAS],
    }
    import json
    with open(SAIDA_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    print(f"\n-> {SAIDA_PNG}  ({tam // 1024} KB)")
    print(f"-> {SAIDA_META}")
    print(f"   alturas de {meta['altura_min_m']} m a {meta['altura_max_m']} m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
