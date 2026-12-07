#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/ruas.py — a malha viaria de Ouro Preto, Mariana e Catas Altas.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O mapa tinha oito eixos nomeados, pescados um a um no Nominatim. Oito ruas
nao sao "as ruas": quem abre o mapa no centro historico ve igrejas flutuando
num fundo de curvas de nivel e nao reconhece a propria cidade. Para "saber se
localizar", que foi o pedido, e preciso a malha.

DE ONDE VEM
-----------
Da API oficial do OpenStreetMap (/api/0.6/map), por LADRILHO. Pegamos as vias
por CLASSE (highway=*), nao por nome: nome a nome o Nominatim devolve um
trecho e para por ai. Licenca ODbL, credito obrigatorio e ja esta na pagina.

Nao e a ferramenta mais economica para isso -- o Overpass deixaria pedir so
as vias, enquanto esta devolve a caixa inteira, predio e cerca junto. Foi o
que havia de pe: overpass-api.de derruba o tunel deste ambiente, e na noite
desta coleta os espelhos kumi.systems e private.coffee responderam HTTP 200
com "runtime error: open64: 2 No such file or directory
/opt/osm/db//osm3s_osm_base" -- a base deles fora do ar.

Se um ladrilho nao vier inteiro ele NAO entra no arquivo, e o mapa nao
desenha rua nenhuma la. Meia malha e pior que nenhuma: a pessoa olha, nao
acha a rua dela, e conclui que a rua dela nao existe.

QUE AREA
--------
A primeira coleta foram duas caixas, Ouro Preto sede e Antonio Pereira.
A segunda foram seis, o corredor ate Mariana e Santa Rita Durao. Nessa
segunda eu deixei o leste de Mariana de fora e escrevi aqui a razao: rua so
e desenhada abaixo de 13 km de tela, e baixar 2 000 km2 para nunca desenhar
99% deles seria pedir a um servico publico de graca um trabalho que a gente
joga fora.

O Wander olhou o mapa das tres divisas -- Ouro Preto, Mariana, Catas Altas --
e pediu "todas as ruas e cidades e distritos que cobrem essas 3 divisoes
verdes, pra essa area estar bem detalhada". E o pedido dele vale mais que a
minha economia: o mapa desenha as tres divisas desde a primeira tela, e uma
divisa desenhada e uma promessa de que ali dentro o mapa sabe de alguma
coisa. Paracatu de Baixo e Gesteira, que a lama de 2015 levou, estavam
dentro da divisa e fora da malha.

O que mudou para a conta fechar: em vez de retangulos escolhidos a mao, a
area agora e LADRILHADA e cada ladrilho so e pedido se tocar um dos tres
municipios -- a caixa-uniao tem 5 900 km2 e os tres municipios somam 2 700,
entao quase metade dos ladrilhos nem chega a virar requisicao. E a via so
entra no arquivo se passar DENTRO de um dos tres (com 500 m de folga, que
estrada de acesso costuma correr colada na divisa). Assim nao baixamos nem
guardamos a malha de Itabirito, Santa Barbara e Acaiaca de brinde.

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
MALHA = os.path.join(AQUI, "mapa", "base", "mg-municipios.geojson")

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

# Os tres municipios do mapa. O nome e o do IBGE, como esta na malha.
MUNICIPIOS = ["Ouro Preto", "Mariana", "Catas Altas"]

# Tamanho do ladrilho, em graus. 0,10 x 0,11 da 0,011 grau quadrado, bem
# abaixo do teto de 0,25 da API, e e MENOR que a maior caixa da coleta
# anterior (0,12 x 0,14), que veio inteira em 10,9 MB sem precisar partir.
PASSO_LAT = 0.10
PASSO_LON = 0.11

# A mascara das divisas: celula de 0,002 grau (~220 m) e 500 m de folga para
# fora. A folga nao e descuido -- a estrada que leva a um distrito costuma
# correr colada na divisa, as vezes do lado de fora dela por algumas
# centenas de metros, e cortar essa estrada deixaria o distrito sem acesso
# desenhado. Melhor um pedaco de Santa Barbara do que um Santa Rita Durao
# que ninguem alcanca no mapa.
CELULA = 0.002
FOLGA_CELULAS = 2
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
# Simplificacao Douglas-Peucker. Era 6 m, escolhido quando o mapa parava na
# escala do bairro. Com o zoom indo ate uma tela de 306 m de largura, 6 m de
# desvio sao 18 pixels, e o efeito nao e "um pouco menos detalhe": a rua
# vira um poligono de segmentos retos com os cantos cortados. A medicao que
# levou a isto: com 6 m, o segmento MEDIANO das vias tinha 63 m, um quinto
# da tela do zoom maximo numa reta so.
#
# 2 m e o maior valor que ainda some debaixo do quantum de armazenamento
# (1,1 m) somado a largura do traco. Abaixo disso so entraria o ruido de
# tracado de quem mapeou, que nao e forma da rua.
TOLERANCIA_M = 2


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


def vias_do_xml(corpo, vias, vistos, mascara, descartadas):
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
                    # A via so entra se passar dentro de um dos tres
                    # municipios (com a folga da mascara). O /map devolve a
                    # via INTEIRA quando um no dela cai na caixa pedida, e
                    # sem esta peneira a coleta guardaria a malha de
                    # Itabirito e de Santa Barbara de brinde.
                    if not any(mascara.tem(a, b) for a, b in pts):
                        descartadas[0] += 1
                        el.clear()
                        continue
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




# ---------------------------------------------------------------- divisas
def divisas():
    """Os aneis dos tres municipios, da malha do IBGE que o mapa ja desenha.

    Usar a MESMA malha que a tela desenha nao e detalhe: se a divisa da
    coleta fosse outra, haveria rua fora da linha verde e linha verde sem
    rua, e as duas coisas parecem defeito para quem olha."""
    with io.open(MALHA, encoding="utf-8") as f:
        col = json.load(f)
    achados = {}
    for ft in col["features"]:
        nome = ft["properties"].get("nome")
        if nome not in MUNICIPIOS:
            continue
        g = ft["geometry"]
        aneis = [g["coordinates"][0]] if g["type"] == "Polygon" \
            else [p[0] for p in g["coordinates"]]
        achados.setdefault(nome, []).extend(aneis)
    faltam = [m for m in MUNICIPIOS if m not in achados]
    if faltam:
        raise SystemExit("nao achei na malha: " + ", ".join(faltam))
    return achados


def dentro_do_anel(anel, lon, lat):
    """Raycasting. O anel vem fechado do IBGE; o algoritmo nao se importa."""
    dentro = False
    n = len(anel)
    j = n - 1
    for i in range(n):
        xi, yi = anel[i][0], anel[i][1]
        xj, yj = anel[j][0], anel[j][1]
        if (yi > lat) != (yj > lat):
            if lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                dentro = not dentro
        j = i
    return dentro


class Mascara(object):
    """Os tres municipios rasterizados, com folga, para perguntar rapido.

    Perguntar "este vertice esta dentro de um dos tres?" por raycasting
    custa ~3 000 comparacoes por vertice; sao milhoes de vertices. A grade
    responde em tempo constante, e a folga de 500 m sai de graca: e dilatar
    a grade, nao inflar o poligono."""

    def __init__(self, aneis_por_municipio):
        todos = [a for v in aneis_por_municipio.values() for a in v]
        xs = [p[0] for a in todos for p in a]
        ys = [p[1] for a in todos for p in a]
        self.lon0, self.lon1 = min(xs), max(xs)
        self.lat0, self.lat1 = min(ys), max(ys)
        folga = CELULA * FOLGA_CELULAS
        self.lon0 -= folga; self.lat0 -= folga
        self.lon1 += folga; self.lat1 += folga
        self.nx = int(math.ceil((self.lon1 - self.lon0) / CELULA)) + 1
        self.ny = int(math.ceil((self.lat1 - self.lat0) / CELULA)) + 1
        bruta = bytearray(self.nx * self.ny)
        for nome, aneis in aneis_por_municipio.items():
            for anel in aneis:
                self._pinta(bruta, anel)
        self.bits = self._dilata(bruta, FOLGA_CELULAS)

    def _pinta(self, grade, anel):
        """Varredura por linha: para cada fileira de celulas, os cruzamentos
        do anel com aquela latitude, ordenados, dois a dois."""
        ys = [p[1] for p in anel]
        j0 = max(0, int((min(ys) - self.lat0) / CELULA))
        j1 = min(self.ny - 1, int((max(ys) - self.lat0) / CELULA) + 1)
        n = len(anel)
        for j in range(j0, j1 + 1):
            lat = self.lat0 + j * CELULA
            cortes = []
            k = n - 1
            for i in range(n):
                xi, yi = anel[i][0], anel[i][1]
                xk, yk = anel[k][0], anel[k][1]
                if (yi > lat) != (yk > lat):
                    cortes.append((xk - xi) * (lat - yi) / (yk - yi) + xi)
                k = i
            cortes.sort()
            for p in range(0, len(cortes) - 1, 2):
                i0 = max(0, int(math.floor((cortes[p] - self.lon0) / CELULA)))
                i1 = min(self.nx - 1,
                         int(math.ceil((cortes[p + 1] - self.lon0) / CELULA)))
                base = j * self.nx
                for i in range(i0, i1 + 1):
                    grade[base + i] = 1

    def _dilata(self, grade, raio):
        """Dilatacao por dois passes de 1D, que e o que separa 500 m de
        folga de um laco quadratico."""
        nx, ny = self.nx, self.ny
        a = bytearray(grade)
        b = bytearray(nx * ny)
        for j in range(ny):
            base = j * nx
            # prefixo: quantas celulas acesas ate aqui
            soma = [0] * (nx + 1)
            for i in range(nx):
                soma[i + 1] = soma[i] + a[base + i]
            for i in range(nx):
                i0 = max(0, i - raio); i1 = min(nx, i + raio + 1)
                if soma[i1] - soma[i0]:
                    b[base + i] = 1
        c = bytearray(nx * ny)
        for i in range(nx):
            soma = [0] * (ny + 1)
            for j in range(ny):
                soma[j + 1] = soma[j] + b[j * nx + i]
            for j in range(ny):
                j0 = max(0, j - raio); j1 = min(ny, j + raio + 1)
                if soma[j1] - soma[j0]:
                    c[j * nx + i] = 1
        return c

    def tem(self, lon, lat):
        if lon < self.lon0 or lon > self.lon1 or lat < self.lat0 or lat > self.lat1:
            return False
        i = int((lon - self.lon0) / CELULA)
        j = int((lat - self.lat0) / CELULA)
        if i < 0 or j < 0 or i >= self.nx or j >= self.ny:
            return False
        return self.bits[j * self.nx + i] == 1

    def alguma_em(self, sul, oeste, norte, leste):
        """Vale a pena pedir este ladrilho a API?"""
        i0 = max(0, int((oeste - self.lon0) / CELULA))
        i1 = min(self.nx - 1, int((leste - self.lon0) / CELULA))
        j0 = max(0, int((sul - self.lat0) / CELULA))
        j1 = min(self.ny - 1, int((norte - self.lat0) / CELULA))
        for j in range(j0, j1 + 1):
            base = j * self.nx
            if 1 in self.bits[base + i0:base + i1 + 1]:
                return True
        return False


def ladrilhos(m):
    """A caixa-uniao cortada em pedacos pedíveis, do sul para o norte.

    Ladrilho que nao toca nenhum dos tres municipios nao vira requisicao:
    e o que impede a coleta de baixar Itabirito e Santa Barbara inteiras
    so porque elas caem dentro do retangulo que contem os tres."""
    fora = []
    lat = m.lat0
    linha = 0
    while lat < m.lat1:
        lon = m.lon0
        coluna = 0
        while lon < m.lon1:
            s, o = lat, lon
            n, l = min(lat + PASSO_LAT, m.lat1), min(lon + PASSO_LON, m.lon1)
            if m.alguma_em(s, o, n, l):
                fora.append(("l%02d-c%02d" % (linha, coluna), s, o, n, l))
            lon += PASSO_LON
            coluna += 1
        lat += PASSO_LAT
        linha += 1
    return fora


def main():
    print("malha viaria do OpenStreetMap (API oficial), tres municipios")
    aneis = divisas()
    for nome in MUNICIPIOS:
        print("  %-12s %d anel(eis)" % (nome, len(aneis[nome])))
    m = Mascara(aneis)
    acesas = sum(m.bits)
    print("  mascara %dx%d celulas de %.0f m, %d acesas (~%.0f km2 com folga)"
          % (m.nx, m.ny, CELULA * 111320, acesas,
             acesas * (CELULA * 111.320) ** 2))
    lads = ladrilhos(m)
    todos = int(math.ceil((m.lat1 - m.lat0) / PASSO_LAT)) * \
        int(math.ceil((m.lon1 - m.lon0) / PASSO_LON))
    print("  %d ladrilhos de %d tocam as divisas; %d nem viram requisicao"
          % (len(lads), todos, todos - len(lads)))

    vias, vistos, prontas, faltando = [], set(), [], []
    fora_da_divisa = [0]
    for i, (nome, sul, oeste, norte, leste) in enumerate(lads, 1):
        print("  [%d/%d] %s (%.3f,%.3f)-(%.3f,%.3f)"
              % (i, len(lads), nome, sul, oeste, norte, leste))
        try:
            pedacos = baixa_caixa(sul, oeste, norte, leste)
        except Exception as e:                          # noqa: BLE001
            print("    NAO VEIO: %s: %s" % (type(e).__name__, str(e)[:80]))
            faltando.append(nome)
            continue
        antes = len(vias)
        for corpo in pedacos:
            vias_do_xml(corpo, vias, vistos, m, fora_da_divisa)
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

    # Quantas vias por municipio -- so para conferir que nenhum dos tres
    # ficou de fora por engano. O primeiro vertice basta: a pergunta aqui e
    # "chegou malha neste municipio?", nao "a qual deles esta via pertence".
    conta_mun = {}
    for nome_mun, lista in aneis.items():
        n = 0
        for v in vias:
            x, y = v["l"][0]
            if any(dentro_do_anel(a, x, y) for a in lista):
                n += 1
        conta_mun[nome_mun] = n

    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "fonte": "OpenStreetMap, API oficial /api/0.6/map",
            "licenca": "ODbL — © colaboradores do OpenStreetMap",
            "aviso": ("Malha de orientação, não de roteamento: as vias foram "
                      "simplificadas em %d m e não carregam sentido, "
                      "restrição nem conversão. Para fugir a pé em "
                      "emergência, siga a sinalização e a Defesa Civil."
                      % TOLERANCIA_M),
            "niveis": {"1": "via de ligação", "2": "via de circulação",
                       "3": "rua", "4": "caminho de pedestre ou escadaria"},
            "municipios": MUNICIPIOS,
            "vias_por_municipio": conta_mun,
            # SO os ladrilhos que vieram inteiros. O mapa desenha rua apenas
            # dentro deles: assim, onde ha malha ela e completa, e onde nao
            # ha o mapa nao desenha meia rua nem finge cobertura que nao tem.
            "caixas": [{"nome": c[0], "sul": round(c[1], 4),
                        "oeste": round(c[2], 4), "norte": round(c[3], 4),
                        "leste": round(c[4], 4)}
                       for c in lads if c[0] in prontas],
            "caixas_faltando": faltando,
            "vias": vias,
        }, f, ensure_ascii=False, separators=(",", ":"))

    kb = os.path.getsize(SAIDA) // 1024
    print("\n-> %s  (%d KB)" % (SAIDA, kb))
    print("   %d vias, %d vértices, %d com nome" % (len(vias), vertices, com_nome))
    print("   por nível: " + ", ".join("%s=%d" % (k, por_nivel[k])
                                       for k in sorted(por_nivel)))
    print("   por município (1o vértice): " +
          ", ".join("%s=%d" % (k, conta_mun[k]) for k in MUNICIPIOS))
    print("   %d vias descartadas por cair fora das três divisas" % fora_da_divisa[0])
    if faltando:
        print("   LADRILHOS QUE NAO VIERAM: " + ", ".join(faltando))
        print("   o mapa nao desenha rua la, e isso esta dito no arquivo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
