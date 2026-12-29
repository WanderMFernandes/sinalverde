#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tira do banco a geometria real e devolve caminho SVG para a maquete.

A maquete e um app falso: as telas sao imagem, nao produto. Mas o DESENHO
nao precisa ser inventado -- e nao deve ser. Tudo que ja esta no banco
(mancha de barragem por barragem, rua do OpenStreetMap, ponto de encontro e
sirene do PAEBM) entra nas telas como geometria de verdade, na posicao de
verdade. O que a maquete acrescenta e so a linguagem visual.

Isso importa por dois motivos. Primeiro, honestidade: um mapa desenhado a
mao que "parece" Antonio Pereira seria exatamente o tipo de coisa que este
projeto acusa os outros de fazer. Segundo, e o argumento de venda mais forte
que temos -- quando alguem perguntar "isso e so um desenho?", a resposta e
que a mancha ali e a do PAEBM, ponto por ponto.

Saida: site/maquete/geo/<cena>.json, com caminho SVG ja projetado no
tamanho da tela. Nenhuma coordenada geografica chega ao HTML da maquete.

Projecao: equirretangular local, com a correcao do cosseno da latitude do
centro. Em alguns quilometros a distorcao e menor que a espessura do traco,
e nao vale carregar Mercator para isso.

Uso:
    python3 -I dados/maquete_geo.py            # gera todas as cenas
    python3 -I dados/maquete_geo.py <cena>     # gera uma
"""

import io
import json
import math
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from geocodec import decodifica_geometria, _dec_valores  # noqa: E402
# A MESMA conta de distancia do relatorio, de proposito. Com formula propria
# a maquete escrevia "295 m" onde a ficha publica "293 m" -- dois metros que
# nao mudam nada no mundo, e mudam tudo na confianca de quem confere.
from afirmacao import distancia_km  # noqa: E402
import relatorio as REL  # noqa: E402
# O MESMO marching squares das curvas de nivel do site, e nao outro: duas
# implementacoes da mesma conta divergem em algum ponto, e a que diverge
# sempre e a que ninguem testou.
import relevo as RLV  # noqa: E402

RAIZ = os.path.dirname(AQUI)
DADOS_SITE = os.path.join(RAIZ, "site", "dados")
SAIDA = os.path.join(RAIZ, "site", "maquete", "geo")

R_TERRA = 6378137.0


# --------------------------------------------------------------------------
# leitura das camadas empacotadas
# --------------------------------------------------------------------------

def _le_camadas(arquivo):
    """Le site/dados/<arquivo>.js e devolve {nome_da_camada: objeto}.

    O arquivo e JavaScript, nao JSON: cada camada vem como
    `SV.camadas["x"]={...};`. Em vez de puxar um interpretador, acha o
    objeto equilibrando chaves, pulando o conteudo de string -- que e onde
    moram as chaves falsas, porque a geometria codificada usa { e }.
    """
    caminho = os.path.join(DADOS_SITE, arquivo + ".js")
    texto = io.open(caminho, encoding="utf-8").read()
    saida = {}
    for m in re.finditer(r'SV\.camadas\["([^"]+)"\]=', texto):
        nome = m.group(1)
        i = texto.index("=", m.end() - 1) + 1
        nivel = 0
        j = i
        while True:
            c = texto[j]
            if c == '"':
                j += 1
                while texto[j] != '"':
                    j += 2 if texto[j] == "\\" else 1
            elif c == "{":
                nivel += 1
            elif c == "}":
                nivel -= 1
                if nivel == 0:
                    break
            j += 1
        saida[nome] = json.loads(texto[i:j + 1])
    return saida


def _polilinha(s, casas):
    """Uma linha simples: a mesma codificacao, sem estrutura de aninhamento.

    As vias de `ruas.js` nao guardam `t` nem `e` -- sao sempre linha, e o
    site as decodifica assim. Chamar decodifica_geometria com estrutura 1
    devolveria so o primeiro ponto.
    """
    f = 10 ** casas
    vals = list(_dec_valores(s))
    pontos = []
    ax = ay = 0
    for i in range(0, len(vals) - 1, 2):
        ax += vals[i]
        ay += vals[i + 1]
        pontos.append((ax / f, ay / f))
    return pontos


def _feicoes(camada):
    """Decodifica a camada inteira: devolve [(geometria, atributos), ...]."""
    casas = camada.get("p", 5)
    for f in camada.get("f", []):
        g = decodifica_geometria(f["t"], f.get("s", 1), f["c"], casas)
        yield g, f.get("d") or {}


# --------------------------------------------------------------------------
# projecao
# --------------------------------------------------------------------------

class Tela:
    """Converte (lon, lat) em (x, y) de SVG, centrado e recortado."""

    def __init__(self, lon0, lat0, largura_m, larg_px, alt_px):
        self.lon0, self.lat0 = lon0, lat0
        self.larg_px, self.alt_px = larg_px, alt_px
        self.escala = larg_px / largura_m          # px por metro
        self.alt_m = alt_px / self.escala
        self.cos = math.cos(math.radians(lat0))

    def __call__(self, lon, lat):
        x = math.radians(lon - self.lon0) * R_TERRA * self.cos
        y = math.radians(lat - self.lat0) * R_TERRA
        return (self.larg_px / 2 + x * self.escala,
                self.alt_px / 2 - y * self.escala)

    def dentro(self, p, folga=40):
        return (-folga <= p[0] <= self.larg_px + folga
                and -folga <= p[1] <= self.alt_px + folga)

    def metros(self, px):
        return px / self.escala

    def distancia_m(self, a, b):
        """Distancia em metros, pela mesma funcao que o relatorio usa."""
        return distancia_km(a[0], a[1], b[0], b[1]) * 1000.0


def _d(pontos, tela, fechar, casas=1):
    """Lista de (lon, lat) -> um 'd' de <path>, ou '' se nada aparece."""
    pts = [tela(c[0], c[1]) for c in pontos]
    if not any(tela.dentro(p, 200) for p in pts):
        return ""
    # ralo: ponto que nao move mais que meio pixel nao muda o desenho
    saida = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - saida[-1][0]) + abs(p[1] - saida[-1][1]) > 0.5:
            saida.append(p)
    if len(saida) < 2:
        return ""
    f = "{:." + str(casas) + "f}"
    partes = ["M" + f.format(saida[0][0]) + " " + f.format(saida[0][1])]
    for p in saida[1:]:
        partes.append("L" + f.format(p[0]) + " " + f.format(p[1]))
    if fechar:
        partes.append("Z")
    return "".join(partes)


def _aneis(geom):
    """Qualquer geometria -> lista de listas de (lon, lat).

    Uma funcao so para isto, e nao a mesma conta repetida em cada lugar
    que precisa percorrer vertice: quem quiser o contorno e quem quiser o
    centro tem de estar olhando EXATAMENTE a mesma geometria.
    """
    t = geom["type"]
    c = geom["coordinates"]
    if t == "Point":
        return []
    if t == "LineString":
        return [c]
    if t in ("MultiLineString", "Polygon"):
        return list(c)
    if t == "MultiPolygon":
        return [anel for poli in c for anel in poli]
    return []


def _caminhos(geom, tela):
    """Qualquer geometria -> lista de 'd'. Poligono vira caminho fechado."""
    fechar = "Polygon" in geom["type"]
    return [d for d in (_d(a, tela, fechar) for a in _aneis(geom)) if d]


# --------------------------------------------------------------------------
# as cenas
# --------------------------------------------------------------------------

# Antonio Pereira, Ouro Preto. ESTE ponto, e nao outro: e exatamente o que
# dados/relatorio.py usa em DEMO para o distrito. Todo numero que a maquete
# escreve (sirene a 293 m, ponto publico a 0,6 km) foi medido dali. Centrar
# a cena em outro lugar faria o desenho brigar com o texto.
AP = (-43.4800, -20.2900)

# Para a tela do ponto de encontro: meio do caminho entre a casa e o
# OUPPE003, a praca -- que e o ponto PUBLICO mais proximo. Os pontos a
# menos de 0,6 km sao internos da mina, e o morador nao entra la.
AP_PRACA = (-43.47729, -20.28955)

# Praca Tiradentes, o centro do conjunto tombado de Ouro Preto.
OP_CENTRO = (-43.5035, -20.3856)
# Nao e lugar nenhum: e so onde a camera fica para o centro historico caber
# acima do cartao da tela 7. Ver a nota da cena "op-ladeiras".
OP_QUADRO = (-43.5035, -20.3891)

# Portaria do Parque Estadual do Itacolomi, pelo ponto do OSM que o
# dados/pontos_cidade.py ja guarda como "itacolomi".
ITACOLOMI = (-43.46682, -20.44061)

# Os canions de Furnas, no encontro dos tres municipios da Rede
# Integrada de Protecao ao Turismo -- Capitolio, Sao Jose da Barra e
# Sao Joao Batista do Gloria.
CANIONS = (-46.3000, -20.6350)

# A margem do reservatorio de Furnas, pela GRADE DE ELEVACAO -- nao pela
# cota de operacao publicada pelo operador.
#
# A lamina nao e uma cota so nesta grade: a agua le entre 759 e 762 m,
# oscilando de celula em celula. Isso e ruido de quantizacao da fonte, e
# nao ondulacao do lago.
#
# A primeira tentativa foi tracar em 761 m, o valor mais comum. Deu
# errado de um jeito que so apareceu na tela: a curva de 761 passa NO
# MEIO da agua, contornando cada celula que leu 760 e cada uma que leu
# 762, e o resultado foi um rabisco retilineo denso no braco leste --
# que le como defeito de desenho, nao como lago.
#
# 763 m e a primeira cota ACIMA de toda a faixa de ruido (759-762) e
# abaixo da margem de verdade (a terra sobe para 764+ nas celulas
# seguintes). Dai a curva so fecha onde o terreno realmente sobe, e e a
# margem.
NIVEL_FURNAS = 763.0

CENAS = {
    # tela 16 -- onde estao as barragens, e voce
    "ap-barragens": {
        "centro": AP, "largura_m": 5200, "px": (390, 642),
        "camadas": ["mancha", "ruas", "sirenes", "pontos_encontro"],
        "voce": AP,
    },
    # tela 19 -- o ponto de encontro, de perto
    "ap-ponto": {
        "centro": AP_PRACA, "largura_m": 1300, "px": (390, 642),
        "camadas": ["mancha", "ruas", "sirenes", "pontos_encontro", "rotas"],
        "voce": AP,
    },
    # tela 7 -- o mapa das ladeiras. A inclinacao de cada rua e CALCULADA,
    # nao estimada no olho: ver _ladeiras.
    #
    # O ENQUADRAMENTO nao e centrado em "voce", e isso e de proposito. A
    # tela tem um cartao flutuante que cobre o terco de baixo do quadro.
    # Centrar a Praca Tiradentes no quadro joga ela, e as sete igrejas e
    # museus em volta, para TRAS do cartao -- o mapa fica mostrando o mato
    # do alto do morro e escondendo a cidade. Por isso o centro do quadro
    # desce 390 m ao sul da praca: o centro historico inteiro passa a
    # cair na faixa que a pessoa ve de fato.
    #
    # `pontos_recorte` e essa faixa, em pixel do quadro, MEDIDA no
    # navegador (368x706 de area util, viewBox 390x642 em "slice", o
    # cartao comecando em y=297). Simbolo desenhado fora dela e simbolo
    # que ninguem ve -- e meio simbolo saindo da borda do cartao parece
    # defeito, nao mapa.
    # O DESLIZAMENTO, que estava no banco e não estava em tela nenhuma.
    #
    # 429 setores mapeados em campo pelo SGB-CPRM, e o risco que mais mata
    # no Brasil.
    #
    # A PRIMEIRA VERSÃO DESTA CENA usava o quadro do mapa das ladeiras --
    # 1250 m em volta da Praça Tiradentes -- e saiu VAZIA, com a legenda
    # anunciando 429 setores e o mapa mostrando nenhum. Não era bug de
    # desenho: os setores de perigo não estão no centro histórico, estão
    # nas encostas, espalhados por 20 km de município. O centro de massa
    # dos 176 setores de classe Alta e Muito alta fica 14 km a OESTE da
    # praça.
    #
    # Isso é o próprio dado dizendo uma coisa que vale a tela: em Ouro
    # Preto, a ladeira que cansa o turista e a encosta que mata o morador
    # não são o mesmo lugar. Daí o quadro passa a ser o município, e o
    # marcador do "você" aparece lá na borda leste, onde a praça está.
    # O MINIMAPA DO CARTAO "se voce for a praia", na porta de entrada.
    #
    # Quadro de 3,4 km: a orla inteira de Boa Viagem cabe, e a linha da
    # costa ainda lê como costa e nao como risco reto. O centro e o meio
    # da praia, nao um ponto de ocorrencia -- a serie do CEMIT nao tem
    # ponto, e inventar um seria o pior erro possivel neste cartao.
    "bv-praia": {
        "centro": (-34.8975, -8.1245), "largura_m": 3400, "px": (360, 120),
        "camadas": ["bv"],
    },
    "op-deslizamento": {
        "centro": (-43.5867, -20.3702), "largura_m": 22000, "px": (390, 460),
        "camadas": ["ruas", "deslizamento"],
        "voce": OP_CENTRO,
    },
    "op-ladeiras": {
        "centro": OP_QUADRO, "largura_m": 1250, "px": (390, 642),
        "camadas": ["ruas", "ladeiras", "pontos-cidade"],
        "voce": OP_CENTRO,
        "pontos_recorte": (30, 14, 360, 286),
    },
    # tela 12 -- o mapa da trilha
    # A unica cena em FAIXA, e nao em quadro cheio de celular, porque o
    # dado tem essa forma: as trilhas do Itacolomi ocupam uma banda de
    # 4,3 km de largura por 1,4 km de altura. Enfiada num quadro 390x642,
    # essa banda ficaria numa tira de 18% da tela e o resto seria mata
    # vazia. O desenho segue a forma do dado, e nao o contrario.
    #
    # A largura de 5200 m e o minimo que ainda traz a portaria da BR-356
    # para dentro do quadro -- sem ela a pessoa nao se localiza, porque e
    # exatamente de la que ela esta olhando.
    # O ESTADO INTEIRO, e nao a regiao. Esta cena foi desenhada primeiro
    # com 86 km de largura, em volta de Ouro Preto, e o quadro MENTIA:
    # Ouro Preto e Mariana sao municipios enormes e os dois sao verdes,
    # entao a tela parecia dizer "esta tudo coberto" enquanto a legenda
    # ao lado contava 105 municipios sem unidade nenhuma. Area e
    # contagem discordavam, e quem olha rapido le a area.
    #
    # Em Minas inteira a imagem e a conta passam a dizer a mesma coisa:
    # 570 dos 853 ficam cinza, e o cinza domina a tela porque domina o
    # estado. A resposta local (a Santa Casa, a 5,8 km) nao precisa de
    # mapa: cabe numa frase, e esta no cartao.
    "soro-minas": {
        "centro": (-45.45, -18.58), "largura_m": 1250000, "px": (390, 352),
        "camadas": ["soro"],
        "voce": ITACOLOMI,
    },
    "capitolio-canion": {
        "centro": CANIONS, "largura_m": 34000, "px": (390, 352),
        "camadas": ["agua", "curvas-largas", "municipios-rede"],
        "voce": CANIONS,
    },
    "itacolomi-trilha": {
        "centro": (-43.48750, -20.43337), "largura_m": 5600, "px": (390, 230),
        "camadas": ["trilhas", "curvas"],
        "voce": ITACOLOMI,
    },

    # OS MINIMAPAS DA PORTA DE ENTRADA, 300x190.
    #
    # Sao as mesmas cenas de cima em outro quadro, nao desenhos novos:
    # mesma geometria, mesma projecao, mesmo motor. O que muda e o
    # tamanho, porque o cartao da porta nao e a tela do celular, e um
    # mapa recortado por viewBox corta justamente o que importa.
    #
    # O enquadramento e mais fechado que o da tela: num retangulo de 300
    # px, o quadro de 5,2 km de Antonio Pereira vira mancha sem forma. O
    # minimapa nao e para estudar -- e para a pessoa reconhecer o lugar
    # em meio segundo e ver onde esta o simbolo.
    "mini-barragem": {
        "centro": (-43.4782, -20.2818), "largura_m": 4400, "px": (360, 120),
        "camadas": ["mancha", "ruas", "sirenes"],
        "voce": AP,
    },
    "mini-trilha": {
        "centro": (-43.4800, -20.4280), "largura_m": 5000, "px": (360, 120),
        "camadas": ["trilhas", "curvas"],
        "voce": ITACOLOMI,
    },
    "mini-soro": {
        "centro": (-45.0, -18.9), "largura_m": 900000, "px": (360, 120),
        "camadas": ["soro"],
        "voce": ITACOLOMI,
    },
}


def _trilhas(cena, tela):
    """As trilhas do Itacolomi, com a subida de cada uma CALCULADA.

    Tracado: OpenStreetMap, pelo dados/trilhas_osm.py. Altura: os mesmos
    ladrilhos terrarium do relatorio. Para cada trilha nomeada a tela
    precisa de tres numeros que ninguem publica junto -- extensao, subida
    acumulada e ponto mais alto -- e todos saem daqui.

    A subida acumulada so soma as diferencas POSITIVAS, reamostradas a
    cada 60 m: e isso que cansa a perna, e e o numero que falta em toda
    pagina de turismo que diz so "trilha de 3 km".
    """
    caminho = os.path.join(AQUI, "mapa", "trilhas-itacolomi.geojson")
    if not os.path.exists(caminho):
        raise SystemExit("falta " + caminho
                         + " -- rode antes: python3 -I dados/trilhas_osm.py")
    g = json.load(io.open(caminho, encoding="utf-8"))
    # o raio cobre a DIAGONAL do quadro, nao a largura: com 3 km a Trilha
    # Cachoeira dos Namorados caia fora da grade e voltava sem altura
    # nenhuma -- um "None" silencioso onde devia haver o ponto mais alto.
    larg_px, alt_px = cena["px"]
    alt_m = cena["largura_m"] * alt_px / larg_px
    meia = (cena["largura_m"] ** 2 + alt_m ** 2) ** 0.5 / 2
    altura, _, _ = REL.grade_local(cena["centro"][0], cena["centro"][1],
                                   raio_km=meia / 1000.0 + 0.3, z=13)

    trilhas, pontos, limite = [], [], []
    for f in g["features"]:
        pr = f["properties"]
        geom = f["geometry"]
        if geom["type"] == "Point":
            if pr.get("natural") == "peak" or pr.get("tourism") or pr.get("amenity"):
                px = tela(*geom["coordinates"])
                if tela.dentro(px, 6):
                    h = altura(*geom["coordinates"])
                    pontos.append({"x": round(px[0], 1), "y": round(px[1], 1),
                                   "nome": pr.get("nome"),
                                   "tipo": (pr.get("natural") or pr.get("tourism")
                                            or pr.get("amenity")),
                                   "ele": pr.get("ele"),
                                   "h": None if h is None else round(h)})
            continue
        if pr.get("leisure") == "nature_reserve":
            limite += _caminhos(geom, tela)
            continue
        if not pr.get("highway"):
            continue
        d = _caminhos(geom, tela)
        if not d:
            continue
        # trilha em circuito vira Polygon no geojson: os pontos estao um
        # nivel mais fundo, e sem isso a conta de altura recebe uma lista
        pts = (geom["coordinates"][0] if geom["type"] == "Polygon"
               else geom["coordinates"])
        if len(pts) < 2:
            continue
        # extensao e subida, reamostradas a cada 60 m
        passo, acum, amostra = 60.0, 0.0, [pts[0]]
        extensao = 0.0
        for i in range(1, len(pts)):
            m = distancia_km(pts[i - 1][0], pts[i - 1][1],
                             pts[i][0], pts[i][1]) * 1000.0
            extensao += m
            acum += m
            if acum >= passo:
                amostra.append(pts[i])
                acum = 0.0
        if amostra[-1] != pts[-1]:
            amostra.append(pts[-1])
        alturas = [altura(c[0], c[1]) for c in amostra]
        alturas = [h for h in alturas if h is not None]
        subida = sum(max(0.0, alturas[i] - alturas[i - 1])
                     for i in range(1, len(alturas))) if len(alturas) > 1 else 0.0
        trilhas.append({
            "d": d, "nome": pr.get("nome"), "highway": pr.get("highway"),
            # as duas pontas do trecho, em pixel: uma delas e o fim do
            # DADO, nao o fim do caminho, e a tela precisa poder marcar isso
            "pontas": [[round(v, 1) for v in tela(*pts[0])],
                       [round(v, 1) for v in tela(*pts[-1])]],
            "m": round(extensao), "subida": round(subida),
            "alto": round(max(alturas)) if alturas else None,
            "baixo": round(min(alturas)) if alturas else None,
            "sac": pr.get("sac_scale"), "visib": pr.get("trail_visibility"),
        })

    # junta os trechos que compartilham nome: no OSM uma trilha vem
    # partida em varios `way`, e "3 trechos de 900 m" nao e um numero util
    por_nome = {}
    for t in trilhas:
        if not t["nome"]:
            continue
        a = por_nome.setdefault(t["nome"], {"nome": t["nome"], "d": [], "m": 0,
                                            "subida": 0, "alto": None, "baixo": None,
                                            "pontas": []})
        a["pontas"] += t["pontas"]
        a["d"] += t["d"]
        a["m"] += t["m"]
        a["subida"] += t["subida"]
        for k, f in (("alto", max), ("baixo", min)):
            if t[k] is not None:
                a[k] = t[k] if a[k] is None else f(a[k], t[k])
    nomeadas = sorted(por_nome.values(), key=lambda a: -a["m"])

    # ONDE O DADO ACABA, e nao onde o caminho acaba.
    #
    # O tracado colaborativo da Trilha do Pico cobre 3,8 km; o parque
    # publica 6 km a partir do Centro de Visitantes. Os 2,2 km que faltam
    # nao existem no OSM, e a linha simplesmente para no meio da mata.
    #
    # Desenhada sem aviso, essa ponta solta mente duas vezes: parece
    # defeito de desenho para quem olha rapido, e parece "a trilha comeca
    # aqui" para quem olha devagar. Entao a tela MARCA a ponta: e a lacuna
    # declarada aparecendo no mapa, e nao so no texto ao lado.
    #
    # Qual das duas pontas: a mais longe de um cume. A outra chega no topo.
    cumes = [(q["x"], q["y"]) for q in pontos if q["tipo"] == "peak"]
    for a in nomeadas:
        if not a["pontas"] or not cumes:
            a["fim_do_dado"] = None
            continue
        def longe(q):
            return min((q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 for c in cumes)
        a["fim_do_dado"] = max(a["pontas"], key=longe)
        del a["pontas"]

    return {"limite": limite,
            "sem_nome": [t["d"] for t in trilhas if not t["nome"]],
            "nomeadas": nomeadas,
            "pontos": pontos,
            "fonte": g.get("fonte"), "licenca": g.get("licenca"),
            "aviso": g.get("aviso")}



def _grade(cena, tela, metros_por_celula=20.0, z=13):
    """Grade de elevacao do quadro, em lon/lat, pronta para o marching
    squares do relevo.py. Serve as curvas de nivel e a lamina d'agua.

    A grade e um pouco MAIOR que a tela (8%): curva cortada rente a borda
    fecha com um traco reto que nao existe no terreno, e esse traco some
    no recorte do SVG.

    `metros_por_celula` defaults a 20 m, que e o passo do proprio ladrilho
    em z=13 nesta latitude. Grade mais fina que a fonte nao traz detalhe:
    inventa degrau.
    """
    larg_px, alt_px = cena["px"]
    lon0, lat0 = cena["centro"]
    m = 1.08
    meia_lon = math.degrees(cena["largura_m"] / 2.0 * m / (R_TERRA * tela.cos))
    meia_lat = math.degrees(tela.alt_m / 2.0 * m / R_TERRA)
    caixa = (lon0 - meia_lon, lat0 - meia_lat,
             lon0 + meia_lon, lat0 + meia_lat)

    raio_km = max(cena["largura_m"], tela.alt_m) / 2000.0 * m + 0.3
    altura, _, _ = REL.grade_local(lon0, lat0, raio_km=raio_km, z=z)
    gl = max(40, int(cena["largura_m"] * m / metros_por_celula))
    ga = max(40, int(tela.alt_m * m / metros_por_celula))
    campo = []
    for j in range(ga):
        la = caixa[3] - (caixa[3] - caixa[1]) * j / (ga - 1)
        for i in range(gl):
            lo = caixa[0] + (caixa[2] - caixa[0]) * i / (gl - 1)
            h = altura(lo, la)
            campo.append(0.0 if h is None else h)
    return campo, gl, ga, caixa


def _curvas(cena, tela, intervalo=20):
    """Curvas de nivel do quadro, pelo MESMO marching squares do relevo.py.

    Por que a tela da trilha precisa disto:

    Sem relevo, o mapa de uma trilha e uma linha sobre um fundo liso --
    bonito e mudo. A pergunta da tela e "da tempo de subir?", e e o
    adensamento das curvas que RESPONDE essa pergunta no olho: onde elas
    se apertam, a perna cansa. O numero "+357 m de subida" e a mesma
    informacao em algarismo; a curva e a mesma informacao em desenho, e
    as duas saem da mesma grade de elevacao.

    Nao e enfeite de fundo: e o unico jeito de a subida ser VISIVEL.

    Reaproveita relevo.curvas_de em vez de escrever outro contorno: o do
    projeto ja tem simplificacao, costura de segmento e descarte de
    cotoco, e ja passa nos testes. Duas implementacoes da mesma conta
    divergem em algum ponto, e a que diverge sempre e a que ninguem
    testou.
    """
    campo, gl, ga, caixa = _grade(cena, tela)

    # 20 m, e nao os 50 m do mapa do site: aqui o quadro tem 5 km de
    # largura, nao 50. Com 50 m sairiam quatro linhas no quadro inteiro.
    linhas = RLV.curvas_de(campo, gl, ga, caixa, caixa, intervalo=intervalo)

    mestras, finas = [], []
    for cota, pts in linhas:
        d = _d(pts, tela, False)
        if not d:
            continue
        (mestras if cota % (intervalo * 5) == 0 else finas).append(d)
    return {"mestras": mestras, "finas": finas, "intervalo": intervalo}


def _soro(cena, tela):
    """Cada municipio do quadro, pintado pelo que a lista oficial diz.

    Cruza duas fontes que nunca foram publicadas juntas:

      dados/mapa/soro-mg.json            -- Ministerio da Saude: qual
                                            unidade de referencia cada
                                            municipio tem, e QUAIS soros
      dados/mapa/base/mg-municipios.geojson -- IBGE: onde cada um fica

    Tres estados, e a escolha de cor nao e enfeite:

      trata    (verde)  tem unidade COM soro botropico -- jararaca,
                        jararacucu e urutu, que sao a esmagadora maioria
                        das picadas de cobra no Brasil
      parcial  (ambar)  tem unidade, mas SEM botropico. Quase sempre so
                        escorpionico. Chegar ali picado de jararaca e
                        chegar e ser transferido.
      nenhuma  (cinza)  nao tem unidade de referencia nenhuma

    O ambar e o ponto da tela. "Tem hospital" e "trata picada de cobra"
    nao sao a mesma coisa, e a lista oficial e o unico lugar onde essa
    diferenca esta escrita -- num PDF de 21 paginas, por estado.

    Vermelho fica de fora de proposito: municipio sem unidade nao e
    emergencia, e distancia a percorrer. Quem decide o que fazer com
    isso e o 192, nao o mapa.
    """
    import unicodedata

    def chave(n):
        t = unicodedata.normalize("NFD", n.lower())
        t = "".join(c for c in t if unicodedata.category(c) != "Mn")
        return re.sub(r"[^a-z0-9]+", " ", t).strip()

    base = os.path.join(AQUI, "mapa")
    lista = json.load(io.open(os.path.join(base, "soro-mg.json"),
                              encoding="utf-8"))
    malha = json.load(io.open(os.path.join(base, "mg-municipios.geojson"
                                           .replace("mg-", "base/mg-")),
                              encoding="utf-8"))

    por_mun = {}
    for r in lista["unidades"]:
        nome = r.get("municipio_ibge") or r["municipio"]
        if nome:
            por_mun.setdefault(chave(nome), []).append(r)

    grupos = {"trata": [], "parcial": [], "nenhuma": []}
    # contados por MUNICIPIO, e nao por caminho: municipio com ilha ou
    # com parte separada rende mais de um <path>, e contar caminho
    # inflaria o numero que a tela publica
    quantos = {"trata": 0, "parcial": 0, "nenhuma": 0}
    for f in malha["features"]:
        nome = f["properties"]["nome"]
        d = _caminhos(f["geometry"], tela)
        if not d:
            continue
        us = por_mun.get(chave(nome), [])
        if not us:
            estado = "nenhuma"
        elif any("Botrópico" in u["soros"] for u in us):
            estado = "trata"
        else:
            estado = "parcial"
        grupos[estado] += d
        quantos[estado] += 1

    # o numero do estado inteiro, que e o que ninguem publica
    nomes_malha = {chave(f["properties"]["nome"]) for f in malha["features"]}
    com = nomes_malha & set(por_mun)
    com_botro = {k for k in com
                 if any("Botrópico" in u["soros"] for u in por_mun[k])}

    sc = json.load(io.open(os.path.join(base, "soro-geocodificado.json"),
                           encoding="utf-8"))["unidades"][0]
    px = tela(sc["lon"], sc["lat"])
    return {
        "municipios": grupos,
        "no_quadro": quantos,
        "no_quadro_total": sum(quantos.values()),
        "minas": {
            "municipios": len(nomes_malha),
            "com_unidade": len(com),
            "sem_unidade": len(nomes_malha) - len(com),
            "com_botropico": len(com_botro),
            "com_unidade_sem_botropico": len(com) - len(com_botro),
            "unidades": len(lista["unidades"]),
            "unidades_sem_botropico": len([u for u in lista["unidades"]
                                           if "Botrópico" not in u["soros"]]),
        },
        "a_sua": {
            "x": round(px[0], 1), "y": round(px[1], 1),
            "municipio": sc["municipio"], "unidade": sc["unidade"],
            "soros": (por_mun.get(chave(sc["municipio"]), [{}])[0]
                      .get("soros", [])),
            "telefone": (por_mun.get(chave(sc["municipio"]), [{}])[0]
                         .get("telefone")),
            "endereco": (por_mun.get(chave(sc["municipio"]), [{}])[0]
                         .get("endereco")),
            "km_da_portaria": round(
                tela.distancia_m((sc["lon"], sc["lat"]), ITACOLOMI) / 1000.0, 1),
        },
        "fonte": lista["fonte"],
        "atualizado_em": lista["atualizado_em"],
        "aviso": lista["aviso"],
    }


def _agua(cena, tela, nivel=NIVEL_FURNAS):
    """A margem do reservatorio, tracada na grade de elevacao.

    POR QUE ASSIM, E O QUE ISSO NAO E

    Nao e o contorno oficial do reservatorio. E a curva de nivel de
    %g m na mesma grade de elevacao que o resto do projeto usa -- ou
    seja, a linha onde ESTE dado poe a agua. Esta escrito na tela.

    Por que ainda assim serve: a forma do lago de Furnas nos canions e a
    informacao da tela. Os bracos estreitos entre paredoes sao o lugar de
    que a tela fala, e eles so existem no desenho se a margem estiver la.
    Um mapa de Capitolio sem o lago e um retangulo verde mudo.

    O nivel vem do histograma da propria area (o planalto de agua cai em
    760-761 m), e nao da cota de operacao publicada: misturar as duas
    daria uma margem deslocada do desenho que a acompanha.

    Um reservatorio sobe e desce. Esta margem e de uma leitura, nao de
    hoje, e a tela diz isso tambem.
    """
    # GRADE GROSSA DE PROPOSITO, 60 m. Com 30 m a margem saia com um
    # rabisco denso a leste: onde o terreno e quase plano exatamente na
    # cota da agua, a curva fica indecisa e serpenteia celula a celula.
    # Na tela isso le como defeito de desenho, nao como vargem alagada.
    # O ladrilho da fonte tem ~18 m, entao 60 m ainda e tres vezes o
    # passo do dado -- grosso o bastante para firmar a linha, fino o
    # bastante para os bracos estreitos entre paredoes continuarem la,
    # que e o que a tela trata.
    campo, gl, ga, caixa = _grade(cena, tela, metros_por_celula=60.0)
    # UM NIVEL SO, e o relevo.curvas_de so sabe trabalhar por intervalo
    # inteiro a partir do minimo do campo. O jeito de pedir uma curva
    # unica, sem tocar nele: abaixar o campo inteiro em `nivel` e pedir a
    # curva de zero, com intervalo largo o bastante para que nenhum outro
    # nivel caiba na faixa. Sai exatamente uma cota.
    rebaixado = [h - nivel for h in campo]
    linhas = RLV.curvas_de(rebaixado, gl, ga, caixa, caixa, intervalo=100000)
    paths = []
    for _, pts in linhas:
        d = _d(pts, tela, True)
        if d:
            paths.append(d)
    return {"d": paths, "nivel_m": nivel,
            "como": ("curva de nível de %g m na grade de elevação (terrarium, "
                     "z=13), calculada por nós — a lâmina lê entre 759 e "
                     "762 m nessa grade, e %g m é a primeira cota acima do "
                     "ruído. Não é o contorno oficial do reservatório, e o "
                     "nível de um reservatório sobe e desce"
                     % (nivel, nivel))}


def _municipios_rede(cena, tela, nomes):
    """Contorno dos municipios pedidos, pela malha do IBGE."""
    caminho = os.path.join(AQUI, "mapa", "base", "mg-municipios.geojson")
    g = json.load(io.open(caminho, encoding="utf-8"))
    saida = []
    for f in g["features"]:
        if f["properties"]["nome"] not in nomes:
            continue
        d = _caminhos(f["geometry"], tela)
        if not d:
            continue
        # Onde escrever o nome do municipio. Um mapa de 34 km de largura
        # sem um nome escrito nao e mapa de lugar nenhum: a pessoa ve um
        # lago bonito e nao sabe se esta olhando Capitolio ou a Noruega.
        # O ponto e o centro das bordas projetadas que caem DENTRO do
        # quadro -- centroide do municipio inteiro poria o nome fora da
        # tela nos tres casos, porque a tela corta os tres pela metade.
        xs, ys = [], []
        for anel in _aneis(f["geometry"]):
            for lon, lat in anel:
                q = tela(lon, lat)
                if tela.dentro(q, 0):
                    xs.append(q[0])
                    ys.append(q[1])
        rot = None
        if len(xs) >= 3:
            rot = {"x": round(sum(xs) / len(xs), 1),
                   "y": round(sum(ys) / len(ys), 1)}
        saida.append({"nome": f["properties"]["nome"], "d": d, "rotulo": rot})
    return saida


def _ladeiras(cena, tela):
    """Inclinacao de cada trecho de rua, pela grade de elevacao.

    COMO E FEITO, e por que assim:

    A altura vem dos mesmos ladrilhos terrarium que o relatorio usa, em
    z=13 -- cerca de 18 m por pixel nesta latitude. Medir desnivel entre
    dois pontos a 2 m de distancia (que e a simplificacao da malha do OSM)
    daria ruido puro: os dois cairiam no MESMO pixel e a conta seria
    0 ou um degrau inteiro. Por isso o trecho e reamostrado a cada 45 m,
    que e mais que o dobro do pixel, e a inclinacao sai da media do modulo
    da rampa dos trechos reamostrados.

    O que isso NAO e: a inclinacao da calcada onde a pessoa pisa. E a
    rampa media do terreno ao longo da rua, e a tela diz isso. Ladeira de
    pedra tem trecho curto muito mais ingreme que a media -- e a maquete
    nao pode sugerir que mediu o que nao mediu.
    """
    passo = 45.0
    altura, _, _ = REL.grade_local(cena["centro"][0], cena["centro"][1],
                                   raio_km=1.4, z=13)
    r = _le_camadas("ruas")["ruas"]
    casas = r.get("p", 5)
    saida = []
    for via in r["vias"]:
        pts = _polilinha(via["c"], casas)
        if len(pts) < 2:
            continue
        d = _d(pts, tela, False)
        if not d:
            continue
        # reamostra o tracado a cada `passo` metros
        amostra, acumulado = [pts[0]], 0.0
        for i in range(1, len(pts)):
            m = distancia_km(pts[i - 1][0], pts[i - 1][1],
                             pts[i][0], pts[i][1]) * 1000.0
            acumulado += m
            if acumulado >= passo:
                amostra.append(pts[i])
                acumulado = 0.0
        if len(amostra) < 2:
            amostra = [pts[0], pts[-1]]
        rampas = []
        for i in range(1, len(amostra)):
            a, c = amostra[i - 1], amostra[i]
            ha, hc = altura(a[0], a[1]), altura(c[0], c[1])
            if ha is None or hc is None:
                continue
            m = distancia_km(a[0], a[1], c[0], c[1]) * 1000.0
            if m < 15:
                continue
            rampas.append(abs(hc - ha) / m * 100.0)
        if not rampas:
            continue
        saida.append({"d": d, "n": via.get("n", 3),
                      "i": round(sum(rampas) / len(rampas), 1)})
    return saida


def _pontos_cidade(cena, tela):
    """Os pontos de orientacao, em simbolo -- igreja, ensino, servico,
    turismo, praca.

    POR QUE ISTO EXISTE, e nao e enfeite:

    Uma malha de ruas coloridas por rampa e um mapa de ninguem. Quem
    conhece Ouro Preto nao reconhece a propria cidade nela, e quem nao
    conhece nao tem de onde comecar a contar a distancia. Cruz, chapeu de
    formatura e alfinete sao tres formas que qualquer pessoa le SEM
    LEGENDA -- e ler sem legenda e exatamente o que a maquete persegue:
    desenho no lugar de texto.

    O que NAO entra: nada daqui e risco. Sao referencias. A tela tem de
    dizer isso, porque igreja no mapa de risco, sem aviso, le como abrigo
    -- e nao foi ninguem oficial que disse que e.

    Os pontos ja vieram peneirados tres vezes (caixa do municipio,
    categoria do OSM, distancia de uma ancora conferida) na captacao; aqui
    so se projeta e se recorta pelo quadro. Fica de fora quem cai em cima
    do rotulo de "voce", que ja ocupa aquele lugar.
    """
    caminho = os.path.join(AQUI, "mapa", "pontos-cidade.json")
    base = json.load(io.open(caminho, encoding="utf-8"))
    rec = cena.get("pontos_recorte") or (0, 0, cena["px"][0], cena["px"][1])
    vx = vy = None
    if cena.get("voce"):
        vx, vy = tela(cena["voce"][0], cena["voce"][1])
    itens = []
    for pt in base["pontos"]:
        if pt["tipo"] == "eixo":
            continue  # trecho de rua, nao ponto: nao tem simbolo
        p = tela(pt["lon"], pt["lat"])
        if not (rec[0] <= p[0] <= rec[2] and rec[1] <= p[1] <= rec[3]):
            continue
        # a praca que serve de ancora NAO e excluida: ela ganha o simbolo
        # como qualquer outro ponto, e o nome embaixo. Marcar "voce" com
        # um retangulo de texto solto e marcar com desenho sao a mesma
        # informacao -- so que a segunda cabe no mesmo sistema do resto.
        _ = (vx, vy)
        itens.append({"x": round(p[0], 1), "y": round(p[1], 1),
                      "tipo": pt["tipo"], "nome": pt["nome"],
                      "curto": pt.get("curto") or pt["nome"],
                      "km_da_ancora": pt.get("km_da_ancora")})
    itens.sort(key=lambda i: (i["y"], i["x"]))
    return {"itens": itens, "fonte": base.get("fonte"),
            "licenca": base.get("licenca")}


def _deslizamento(cena, tela):
    """Os setores de perigo a movimento de massa do SGB-CPRM.

    O dado e um poligono por setor, com a classe de perigo ja atribuida
    por quem foi a campo -- nao e calculo nosso, nem estimativa nossa, e
    por isso vale como Nivel 2: orgao oficial, levantamento publicado.

    DUAS DECISOES DE DESENHO que mudam o que a tela diz:

    1. So "Alto" e "Muito alto" sao pintados fortes. Os 114 setores de
       classe Baixa existem e estao no dado, mas pintar 429 poligonos
       com a mesma forca transforma a cidade inteira numa mancha e a
       tela passa a dizer "tudo perigoso", que e o contrario de
       informar. Baixo e Medio ficam, so que recessivos.

    2. A classe e do SETOR, nao do lote nem da casa. O mapa do CPRM
       delimita areas; quem diz se a SUA casa esta dentro e a Defesa
       Civil do municipio, em visita. A tela nao pode sugerir o
       contrario, e o texto que a acompanha diz isso.
    """
    caminho = os.path.join(AQUI, "mapa",
                           "perigo-deslizamento-ouro-preto.geojson")
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as f:
        bruto = json.load(f)
    por_classe, contagem = {}, {}
    for feicao in bruto.get("features", []):
        prop = feicao.get("properties") or {}
        # "Muito alto" e "Muito Alto" vem do MESMO arquivo: normalize
        classe = (prop.get("classe") or "").strip().capitalize()
        contagem[classe] = contagem.get(classe, 0) + 1
        caminhos = _caminhos(feicao.get("geometry") or {}, tela)
        if caminhos:
            por_classe.setdefault(classe, []).extend(caminhos)
    return {
        "setores": por_classe,
        "no_quadro": {k: len(v) for k, v in por_classe.items()},
        "no_municipio": contagem,
        "fonte": "SGB-CPRM — Carta de perigo a movimentos gravitacionais "
                 "de massa, Ouro Preto (MG), levantamento 2021",
        "ressalva": "A classe é do setor, não do lote. Quem confirma a sua "
                    "casa é a Defesa Civil do município, em visita.",
    }


# A costa de Boa Viagem vem do OSM: ver dados/boa_viagem_osm.py para o
# que o dado e e o que ele nao e. Resumo da regra que importa aqui:
# NENHUMA ZONA DE ATAQUE E DESENHADA. A serie do CEMIT tem ano e
# atividade, nao ponto. O simbolo fica sobre a agua da praia inteira.
BV_BRUTO = os.path.join(AQUI, "..", "dados-brutos", "boa-viagem-osm.json")


def _bv(cena, tela):
    """A costa, a areia e as ruas da orla, em caminho de SVG.

    O mar nao e uma feicao do OSM: o que existe e a LINHA da costa. Para
    pintar agua eu fecho a linha pela borda do quadro -- do primeiro
    ponto para fora e de volta -- e o lado que fica cheio e o lado do
    mar. Em Boa Viagem a costa corre norte-sul e o mar fica a leste, que
    e a direita do quadro.
    """
    if not os.path.exists(BV_BRUTO):
        return None
    with io.open(BV_BRUTO, encoding="utf-8") as f:
        bruto = json.load(f)

    costa, areia, vias = [], [], {}
    for e in bruto.get("elements", []):
        g = e.get("geometry") or []
        if len(g) < 2:
            continue
        pontos = [(p["lon"], p["lat"]) for p in g]
        tags = e.get("tags", {})
        if tags.get("natural") == "coastline":
            costa.append(pontos)
        elif tags.get("natural") == "beach":
            d = _d(pontos, tela, True)
            if d:
                areia.append(d)
        else:
            via = tags.get("highway")
            nivel = {"primary": "1", "secondary": "2",
                     "tertiary": "3"}.get(via, "4")
            d = _d(pontos, tela, False)
            if d:
                vias.setdefault(nivel, []).append(d)

    # As 25 linhas de costa vem em pedacos e fora de ordem. Emendo pela
    # ponta: a saida de um pedaco e a entrada do proximo.
    emendadas, resto = [], list(costa)
    while resto:
        atual = resto.pop(0)
        mudou = True
        while mudou:
            mudou = False
            for i, outro in enumerate(resto):
                if _perto(atual[-1], outro[0]):
                    atual = atual + outro[1:]; resto.pop(i); mudou = True; break
                if _perto(atual[-1], outro[-1]):
                    atual = atual + outro[::-1][1:]; resto.pop(i); mudou = True; break
                if _perto(atual[0], outro[-1]):
                    atual = outro[:-1] + atual; resto.pop(i); mudou = True; break
                if _perto(atual[0], outro[0]):
                    atual = outro[::-1][:-1] + atual; resto.pop(i); mudou = True; break
        emendadas.append(atual)

    # A ESCOLHA E PELO QUE APARECE, NAO PELO QUE E MAIOR.
    #
    # A primeira versao pegava a linha mais LONGA, e saiu um quadro sem
    # mar nenhum: a costa mais longa do recorte corre ao norte do quadro,
    # em y negativo, fora da tela. O desenho existia e ninguem via.
    #
    # Agora conta quantos pontos de cada linha caem dentro do quadro, e
    # fica com a que mais aparece.
    def _visiveis(linha):
        return sum(1 for c in linha if tela.dentro(tela(c[0], c[1]), 20))
    emendadas.sort(key=_visiveis, reverse=True)

    linha = _d(emendadas[0], tela, False) if emendadas else ""
    mar = ""
    if emendadas:
        pts = [tela(c[0], c[1]) for c in emendadas[0]]
        dentro = [p for p in pts if tela.dentro(p, 30)]
        if len(dentro) > 1:
            larg = tela.larg_px + 160
            corpo = " ".join("L%.1f %.1f" % p for p in dentro[1:])
            mar = ("M%.1f %.1f %s L%.1f %.1f L%.1f %.1f Z"
                   % (dentro[0][0], dentro[0][1], corpo,
                      larg, dentro[-1][1], larg, dentro[0][1]))

    saida = {"mar": mar, "costa": linha, "areia": areia,
             "fonte": bruto.get("fonte"), "licenca": bruto.get("licenca")}
    if vias:
        saida["ruas"] = {"niveis": vias}
    return saida


def _perto(a, b, tol=1e-6):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def _monta(nome, cena):
    larg, alt = cena["px"]
    tela = Tela(cena["centro"][0], cena["centro"][1], cena["largura_m"], larg, alt)
    quer = set(cena["camadas"])
    saida = {
        "cena": nome,
        "px": [larg, alt],
        "metros_por_px": round(1 / tela.escala, 3),
        "camadas": {},
    }

    if "ruas" in quer:
        r = _le_camadas("ruas")["ruas"]
        casas = r.get("p", 5)
        por_nivel = {}
        for via in r["vias"]:
            d = _d(_polilinha(via["c"], casas), tela, False)
            if d:
                por_nivel.setdefault(str(via.get("n", 3)), []).append(d)
        saida["camadas"]["ruas"] = {
            "niveis": por_nivel,
            "fonte": r.get("fonte"),
            "licenca": r.get("licenca"),
        }

    if "bv" in quer:
        bv = _bv(cena, tela)
        if bv:
            if "ruas" in bv:
                saida["camadas"]["ruas"] = bv.pop("ruas")
            saida["camadas"]["bv"] = bv

    if "deslizamento" in quer:
        d = _deslizamento(cena, tela)
        if d:
            saida["camadas"]["deslizamento"] = d

    b = _le_camadas("barragens")

    if "mancha" in quer:
        manchas = []
        for g, d in _feicoes(b["mancha"]):
            caminhos = _caminhos(g, tela)
            if caminhos:
                manchas.append({"barragem": d.get("barragem"),
                                "chave": d.get("chave"),
                                "d": caminhos})
        saida["camadas"]["mancha"] = manchas

    for ponto in ("sirenes", "pontos_encontro"):
        if ponto in quer:
            itens = []
            for g, d in _feicoes(b[ponto]):
                if g["type"] != "Point":
                    continue
                p = tela(g["coordinates"][0], g["coordinates"][1])
                if tela.dentro(p, 10):
                    itens.append({"x": round(p[0], 1), "y": round(p[1], 1), **d})
            saida["camadas"][ponto] = itens

    # O ponto de onde os numeros da tela sao medidos, ja em pixel, e a
    # distancia ate o que interessa. A maquete NAO escreve numero a mao:
    # o 293 m da sirene e o 0,6 km da praca saem daqui, da mesma conta que
    # o relatorio faz. Se a cena mudar de centro, o texto muda junto.
    if cena.get("voce"):
        v = cena["voce"]
        px = tela(v[0], v[1])
        perto = {}
        usa_paebm = bool(quer & {"sirenes", "pontos_encontro"})
        for nome, filtro in (("sirene", None),
                             ("ponto_publico", lambda d: d.get("publico") is True),
                             ("ponto_interno", lambda d: d.get("publico") is False)):
            if not usa_paebm:
                break
            fonte = b["sirenes"] if nome == "sirene" else b["pontos_encontro"]
            melhor = None
            for g, d in _feicoes(fonte):
                if g["type"] != "Point":
                    continue
                if filtro is not None and not filtro(d):
                    continue
                m = tela.distancia_m(v, g["coordinates"])
                if melhor is None or m < melhor[0]:
                    melhor = (m, d)
            if melhor:
                perto[nome] = {"m": round(melhor[0]),
                               "km": round(melhor[0] / 1000, 1),
                               **{k: melhor[1].get(k)
                                  for k in ("codigo", "populacao", "referencia")}}
        saida["voce"] = {"x": round(px[0], 1), "y": round(px[1], 1),
                         "perto": perto}

    if "trilhas" in quer:
        saida["camadas"]["trilhas"] = _trilhas(cena, tela)
    if "curvas" in quer:
        saida["camadas"]["curvas"] = _curvas(cena, tela)
    if "soro" in quer:
        saida["camadas"]["soro"] = _soro(cena, tela)
    if "agua" in quer:
        saida["camadas"]["agua"] = _agua(cena, tela)
    if "curvas-largas" in quer:
        saida["camadas"]["curvas"] = _curvas(cena, tela, intervalo=100)
    if "municipios-rede" in quer:
        saida["camadas"]["municipios"] = _municipios_rede(
            cena, tela, ("Capitólio", "São José da Barra",
                         "São João Batista do Glória"))

    if "ladeiras" in quer:
        saida["camadas"]["ladeiras"] = _ladeiras(cena, tela)
    if "pontos-cidade" in quer:
        saida["camadas"]["pontos_cidade"] = _pontos_cidade(cena, tela)

    lad = saida["camadas"].get("ladeiras")
    if lad:
        inc = sorted(x["i"] for x in lad)
        n = len(inc)
        saida["ladeiras_resumo"] = {
            "trechos": n,
            "mediana": inc[n // 2],
            "acima_de_10": round(100.0 * sum(1 for x in inc if x >= 10) / n),
            "acima_de_20": round(100.0 * sum(1 for x in inc if x >= 20) / n),
            "maior": inc[-1],
        }

    if "rotas" in quer:
        rotas = []
        for g, d in _feicoes(b["rotas"]):
            caminhos = _caminhos(g, tela)
            if caminhos:
                rotas.append({"d": caminhos, **d})
        saida["camadas"]["rotas"] = rotas

    return saida


def main(argv):
    os.makedirs(SAIDA, exist_ok=True)
    nomes = argv[1:] or sorted(CENAS)
    for nome in nomes:
        if nome not in CENAS:
            raise SystemExit("cena desconhecida: " + nome
                             + " (tenho: " + ", ".join(sorted(CENAS)) + ")")
        dados = _monta(nome, CENAS[nome])
        destino = os.path.join(SAIDA, nome + ".json")
        io.open(destino, "w", encoding="utf-8").write(
            json.dumps(dados, ensure_ascii=False, separators=(",", ":")))
        resumo = []
        for k, v in dados["camadas"].items():
            if k == "ruas":
                n = sum(len(x) for x in v["niveis"].values())
            elif isinstance(v, dict) and "itens" in v:
                n = len(v["itens"])  # senao o log contaria as CHAVES do dict
            else:
                n = len(v)
            resumo.append(k + "=" + str(n))
        print(nome + ": " + ", ".join(resumo)
              + "  (" + str(os.path.getsize(destino) // 1024) + " KB)")


if __name__ == "__main__":
    main(sys.argv)
