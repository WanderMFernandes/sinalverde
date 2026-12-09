#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/fichas.py — a ficha de cada lugar, calculada do dado que já temos.

POR QUE NÃO É TEXTO ESCRITO À MÃO
----------------------------------
A ficha de Ouro Preto tem oito frases escritas por nós, com fonte para cada
uma. Escrever outras oito para Mariana e mais oito para cada um dos 23
distritos, de cabeça, numa noite, seria produzir exatamente o que este
projeto existe para combater: informação de risco sobre um lugar, dita com
confiança, sem ninguém ter verificado.

Então a ficha de distrito não é prosa: é o cruzamento. Para cada distrito,
com o polígono oficial na mão, este programa pergunta aos dados que já estão
no repositório:

    qual barragem tem mancha ou ZAS que entra aqui dentro
    este distrito está DENTRO de uma zona de autossalvamento
    quantos setores de perigo geológico caem aqui, e de que tipo
    quantas sirenes, quantos pontos de encontro, quantas rotas
    que altitude (mínima, mediana, máxima) tem o terreno daqui
    temos malha viária desenhada aqui, ou não

Cada resposta é verificável e cada ausência é dita. "Não temos dado de
deslizamento para Mariana" é uma frase honesta e útil; inventar que Mariana
tem risco baixo seria nem uma coisa nem outra.

O QUE ENTRA E O QUE NÃO ENTRA
-----------------------------
NÃO entra nada que o projeto já decidiu não publicar: nada de crime, nada de
`alcance` virando desenho, nada de dificuldade de locomoção, nada de rota
com `validada_por: null` apresentada como oficial. O aviso de não-validação
acompanha toda ficha que cite rota, sirene ou ponto de encontro.

    python3 -I dados/fichas.py
"""

import io
import json
import re
import unicodedata
import math
import os
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(AQUI, "mapa")
SAIDA = os.path.join(MAPA, "fichas.json")
# O contorno de cada lugar, simplificado, num arquivo separado. Quem abre a
# FICHA nao precisa dele -- a ficha e texto. Quem abre o MAPA precisa, e por
# uma razao so: a HUD tem de responder "que lugar e este que estou vendo?",
# e a unica resposta honesta a essa pergunta e ponto-dentro-de-poligono. O
# centro mais proximo erraria perto da divisa, que e justamente onde a
# pergunta importa.
SAIDA_CONTORNO = os.path.join(MAPA, "contornos.json")
# A porta de entrada do mapa: o fato que abre a primeira tela, mais
# a contagem do que existe. Fica num arquivo proprio e entra em
# tabelas.js, que e primeira carga, porque e a PRIMEIRA coisa que a
# pessoa le -- esperar o pacote das fichas (30 KB) para saber do que
# o site trata seria a mesma falha que a porta esta corrigindo.
SAIDA_PORTA = os.path.join(MAPA, "porta.json")
# ~150 m. O contorno aqui nao e desenhado: e so usado para dizer de que lado
# da divisa esta o centro da tela. Guardar vertice de 10 m para isso seria
# guardar precisao que a resposta nao usa.
TOLERANCIA_CONTORNO_M = 150

# -I tira o diretório do script do sys.path. Reposto de propósito e só ele:
# relevo.py é código nosso, no mesmo repositório, não coisa baixada.
sys.path.insert(0, AQUI)
import relevo                                                    # noqa: E402


def chave(s):
    """A MESMA chave que site/lugares.js e dados/clima.py usam. Se as tres
    divergirem, a HUD mostra o clima de um lugar com o nome de outro."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def le(nome):
    with io.open(os.path.join(MAPA, nome), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ geometria

def aneis(geom):
    if not geom:
        return []
    t = geom.get("type")
    if t == "Polygon":
        return [geom["coordinates"][0]]
    if t == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


def pontos_de(geom):
    """Todos os vértices de qualquer geometria, achatados."""
    saida = []

    def anda(c):
        if not c:
            return
        if isinstance(c[0], (int, float)):
            saida.append(c)
        else:
            for k in c:
                anda(k)
    anda(geom.get("coordinates"))
    return saida


def dentro(p, anel):
    x, y = p[0], p[1]
    d = False
    j = len(anel) - 1
    for i in range(len(anel)):
        xi, yi = anel[i][0], anel[i][1]
        xj, yj = anel[j][0], anel[j][1]
        if (yi > y) != (yj > y) and \
           x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            d = not d
        j = i
    return d


def km(a, b):
    dx = (a[0] - b[0]) * 111.320 * math.cos(math.radians(a[1]))
    dy = (a[1] - b[1]) * 111.320
    return math.hypot(dx, dy)


class Area(object):
    """Um distrito: um anel, ou (na sede, que não tem anel no OSM) um ponto
    com raio. O raio não é invenção de limite — é um alcance declarado, e a
    ficha diz que é isso."""

    def __init__(self, nome, anel, centro, raio_km=0.0):
        self.nome = nome
        self.anel = anel or []
        self.centro = centro
        self.raio_km = raio_km
        if self.anel:
            xs = [c[0] for c in self.anel]
            ys = [c[1] for c in self.anel]
            self.caixa = (min(xs), min(ys), max(xs), max(ys))
        else:
            g = raio_km / 111.320
            self.caixa = (centro[0] - g, centro[1] - g,
                          centro[0] + g, centro[1] + g)

    def contem(self, p):
        if not (self.caixa[0] <= p[0] <= self.caixa[2] and
                self.caixa[1] <= p[1] <= self.caixa[3]):
            return False
        if self.anel:
            return dentro(p, self.anel)
        return km(p, self.centro) <= self.raio_km

    def toca(self, geom):
        """A geometria encosta na área? Um vértice dentro basta; para
        polígonos grandes (uma mancha de 40 km) também vale o contrário:
        o centro da área dentro do polígono."""
        pts = pontos_de(geom)
        if any(self.contem(p) for p in pts):
            return True
        for a in aneis(geom):
            if dentro(self.centro, a):
                return True
        return False

    def distancia_km(self, geom):
        pts = pontos_de(geom)
        return min((km(p, self.centro) for p in pts), default=None)


# ------------------------------------------------------------------- cálculo

def conta_deslizamento(area, desliz):
    """Setores e áreas, que NAO sao a mesma coisa.

    O arquivo do Serviço Geológico tem 429 polígonos em 168 setores: 156
    dos 168 estao partidos em mais de um nivel de perigo, e cada pedaço e
    um polígono. Dizer "429 setores", como o mapa dizia, infla o numero em
    2,5 vezes -- e e um numero que o Fabio pode conferir em um minuto na
    fonte. Aqui saem os dois, com nome diferente.

    `processo` e o tipo de movimento (deslizamento planar, queda de blocos,
    fluxo de detritos); `classe`/`nivel` e o grau de perigo (Baixo a Muito
    alto). Sao eixos diferentes e o mapa ja confundiu os dois uma vez."""
    setores, por_nivel, por_processo, areas = set(), {}, {}, 0
    for f in desliz["features"]:
        pts = pontos_de(f["geometry"])
        if not pts:
            continue
        c = [sum(p[0] for p in pts) / len(pts),
             sum(p[1] for p in pts) / len(pts)]
        if not area.contem(c):
            continue
        areas += 1
        pr = f["properties"]
        setores.add(pr.get("setor"))
        n = pr.get("classe") or "sem classe"
        por_nivel[n] = por_nivel.get(n, 0) + 1
        pc = pr.get("processo") or "sem processo"
        por_processo[pc] = por_processo.get(pc, 0) + 1
    return len(setores), areas, por_nivel, por_processo


def barragens_sobre(area, zas, mancha, por_chave):
    """Barragens cuja ZAS ou mancha entra no distrito.

    A junção é pela CHAVE, não pelo nome: a geometria publicada vem por
    complexo ("Forquilha I, II, III, IV, Grupo e Dique de Pedra" é uma
    mancha só) e a tabela da ANM vem por estrutura. Casar por nome daria
    zero em metade dos casos, calado."""
    achadas = {}
    for g, campo in ((zas, "zas"), (mancha, "mancha")):
        for f in g["features"]:
            ch = f["properties"].get("chave")
            nome = f["properties"].get("barragem")
            if not ch:
                continue
            if area.toca(f["geometry"]):
                achadas.setdefault(ch, {"nome": nome, "zas": False,
                                        "mancha": False})
                achadas[ch][campo] = True
    saida = []
    for ch, v in sorted(achadas.items(), key=lambda kv: kv[1]["nome"]):
        # "dicao-leste-dique" é geometria do mesmo complexo "dicao-leste".
        ests = por_chave.get(ch) or por_chave.get(ch.rsplit("-", 1)[0]) or []
        saida.append({
            "nome": v["nome"], "chave": ch,
            "zas": v["zas"], "mancha": v["mancha"],
            "estruturas": [{"nome": e["nome"],
                            "cri": e.get("cri"),
                            "dpa": e.get("dpa"),
                            "nivel": e.get("nivel_emergencia"),
                            "estabilidade": e.get("dce_set2026"),
                            "alteamento": e.get("metodo_construtivo")}
                           for e in ests],
        })
    return saida


def altitude(area, grade, x0, y0, larg, alt):
    """Mínima, mediana e máxima dentro da área, por amostragem regular."""
    x_0, y_0, x_1, y_1 = area.caixa
    n = 40
    vs = []
    for i in range(n + 1):
        for j in range(n + 1):
            lon = x_0 + (x_1 - x_0) * i / n
            lat = y_0 + (y_1 - y_0) * j / n
            if not area.contem([lon, lat]):
                continue
            h = relevo.altura_em(grade, x0, y0, larg, alt, lon, lat)
            if h is not None:
                vs.append(h)
    if len(vs) < 3:
        return None
    return {"min": int(round(min(vs))), "mediana": int(round(statistics.median(vs))),
            "max": int(round(max(vs))), "amostras": len(vs)}


# --------------------------------------------------------------------------
# A MARGEM VERTICAL -- "quanto você está acima da lama"
#
# POR QUE ESTE CÁLCULO EXISTE
# A ficha já dizia a que distância a mancha passa. Distância não decide nada:
# numa cidade de morro, 150 m na horizontal pode ser 7 m ou 80 m na vertical,
# e quem mora 80 m acima não corre para o mesmo lugar que quem mora na margem.
# A pergunta que decide é VERTICAL.
#
# O MÉTODO, EM UMA FRASE
# No ponto da mancha oficial MAIS PRÓXIMO do lugar habitado, qual é a cota do
# terreno -- e quanto o lugar está acima dela.
#
# POR QUE O MAIS PRÓXIMO, E NÃO O MAIS ALTO DA VIZINHANÇA
# Foi a primeira tentativa, e ela deu margem NEGATIVA em Antônio Pereira
# (-65 m), Engenheiro Correia (-56 m) e Morro D'Água Quente (-48 m). O erro
# é óbvio depois de ver: num raio de 2 km a mancha sobe o vale em direção à
# barragem, e a barragem está acima de todo mundo. O número media a altura da
# ORIGEM da lama, não até onde ela chega perto de você. Media o óbvio.
# O ponto mais próximo é local por construção, e é medição pura: sem modelo,
# sem raio escolhido a dedo, sem suposição.
#
# A ÚNICA TOLERÂNCIA
# A cota é o MÁXIMO entre as células a até 100 m além da mais próxima. Uma
# célula só é um pixel de modelo de elevação de 38 m: um ruído vira 10 m de
# erro. Com a folga, o número é o do trecho da margem, não o de um pixel.
#
# O QUE ESTE NÚMERO NÃO É
# Não é "você está seguro". A classe H6 -- 92% da mancha do Doutor -- é
# definida só por energia (HxV > 4 m²/s) e NÃO tem teto de altura. Estar
# acima do terreno que a mancha alcançou não diz nada sobre a lâmina ali.
# A ficha tem de escrever "acima do terreno no ponto mais próximo que a
# simulação oficial alcançou", nunca "seguro". Ver docs/41, Parte C.
# --------------------------------------------------------------------------

# QUANDO A COMPARAÇÃO VERTICAL SIGNIFICA ALGUMA COISA
# Com o ponto mais próximo os números ficaram sensatos PERTO e absurdos LONGE:
# "Lavras Novas, +658 m, mancha a 19,4 km" não informa nada, e
# "Paracatu de Baixo, -204 m, mancha a 20,6 km" é assustador e FALSO -- há uma
# bacia inteira entre os dois pontos, e lama não sobe divisor de águas.
#
# A primeira correção foi um limite de distância. Mas 1 km é número escolhido
# a dedo, e ele deixou Catas Altas de fora por 60 m -- o que mostra que o
# critério era o errado, não o valor. O critério certo não é distância:
#
#   É SE EXISTE DIVISOR DE ÁGUAS ENTRE OS DOIS PONTOS.
#
# Caminhando em linha reta do lugar até o ponto mais próximo da mancha, se o
# terreno SOBE acima dos dois e volta a descer, há um espigão no meio: os dois
# pontos estão em encostas diferentes e comparar as cotas deles não diz nada,
# a 300 m ou a 30 km. Se não há espigão, estão na mesma encosta e a comparação
# é legítima -- e é a mesma linha que a lama teria de vencer.
DEGRAU_DIVISOR_M = 10.0       # tolerância: um pixel de relevo de 38 m erra menos
IGNORA_PONTAS = 0.12          # 12% de cada ponta é o morro do próprio ponto

FOLGA_KM = 0.1                # tolerância contra ruído de um pixel do relevo
ALCANCE_KM = 40.0             # além disso a pergunta não se aplica
PASSO_CELULA = 2              # mancha tem célula de 20 m; terreno, 38 m.
                              # Amostrar de 2 em 2 (40 m) não perde nada.


def _nomes_mancha(mancha):
    """chave -> nome publicado da barragem, como está no PAEBM."""
    fora = {}
    for f in mancha["features"]:
        pr = f.get("properties") or {}
        if pr.get("chave") and pr.get("barragem"):
            fora[pr["chave"]] = pr["barragem"]
    return fora


def _classes_h(caminho):
    """H1..H6 -> o que o documento oficial diz que acontece ali."""
    bruto = json.load(io.open(caminho, encoding="utf-8"))
    return {c["classe"]: {"criterio": c["criterio"],
                          "efeito_oficial": c["efeito_oficial"],
                          "em_palavra_de_gente": c["em_palavra_de_gente"]}
            for c in bruto["classes"]}


def _grades_mancha(caminho):
    """Decodifica as grades H1..H6 do RLE uma vez só."""
    bruto = json.load(io.open(caminho, encoding="utf-8"))
    saida = {}
    for ch, g in bruto["grades"].items():
        v = []
        for valor, n in g["rle"]:
            v.extend([valor] * n)
        if len(v) != g["nx"] * g["ny"]:
            raise SystemExit("grade %s inconsistente: %d != %d"
                             % (ch, len(v), g["nx"] * g["ny"]))
        saida[ch] = (g, v)
    return saida


def ha_divisor(a, b, ha, hb, grade, x0, y0, larg, alt):
    """Existe espigão entre a e b? Anda a reta e olha se o terreno sobe
    acima dos dois extremos e volta a descer.

    Devolve (tem_divisor, cota_do_pico) -- a cota serve para a ficha poder
    dizer POR QUE não há número, se alguém perguntar.
    """
    d_km = km(a, b)
    n = max(8, min(400, int(d_km * 1000 / 40)))
    teto = max(ha, hb) + DEGRAU_DIVISOR_M
    pico = None
    for i in range(1, n):
        t = i / float(n)
        if t < IGNORA_PONTAS or t > 1.0 - IGNORA_PONTAS:
            continue
        h = relevo.altura_em(grade, x0, y0, larg, alt,
                             a[0] + (b[0] - a[0]) * t,
                             a[1] + (b[1] - a[1]) * t)
        if h is not None and (pico is None or h > pico):
            pico = h
    if pico is None:
        return False, None
    return pico > teto, int(round(pico))


def margem_de(ponto, grades, grade, x0, y0, larg, alt,
              nomes=None, classes=None):
    """Distância até a mancha mais próxima e quanto o ponto está acima dela.

    Devolve None se não houver mancha num raio de ALCANCE_KM -- aí a
    pergunta não se aplica e a ficha não inventa número nenhum.
    """
    lon_r, lat_r = ponto
    h_ref = relevo.altura_em(grade, x0, y0, larg, alt, lon_r, lat_r)
    if h_ref is None:
        return None
    cos_lat = math.cos(math.radians(lat_r))

    perto = []        # (distancia_km, chave, classe, lon, lat)
    melhor = None
    dentro = None     # classe da célula que contém o ponto, se contiver

    for ch, (g, v) in grades.items():
        c = g["celula_grau"]
        nx, ny = g["nx"], g["ny"]
        # a célula sob o ponto: estar DENTRO da mancha é a manchete do lugar
        ci = int((lon_r - g["lon0"]) / c)
        cj = int((lat_r - g["lat0"]) / c)
        if 0 <= ci < nx and 0 <= cj < ny and v[cj * nx + ci]:
            dentro = (ch, v[cj * nx + ci])
        # linhas em ordem de proximidade em latitude: a poda pega cedo
        ordem = sorted(range(ny),
                       key=lambda j: abs(g["lat0"] + (j + .5) * c - lat_r))
        for j in ordem:
            lat = g["lat0"] + (j + .5) * c
            dy = abs(lat - lat_r) * 111.32
            if melhor is not None and dy > melhor + FOLGA_KM:
                break          # nada nesta grade entra mais na janela
            base = j * nx
            for i in range(0, nx, PASSO_CELULA):
                classe = v[base + i]
                if not classe:
                    continue
                lon = g["lon0"] + (i + .5) * c
                dx = (lon - lon_r) * 111.32 * cos_lat
                d = math.hypot(dx, dy)
                if melhor is None or d < melhor:
                    melhor = d
                if d <= (melhor or d) + FOLGA_KM:
                    perto.append((d, ch, classe, lon, lat))

    if melhor is None or melhor > ALCANCE_KM:
        return None

    # só o que de fato ficou na janela do mais próximo
    janela = [t for t in perto if t[0] <= melhor + FOLGA_KM]
    cota, info = None, None
    for d, ch, classe, lon, lat in janela:
        h = relevo.altura_em(grade, x0, y0, larg, alt, lon, lat)
        if h is not None and (cota is None or h > cota):
            cota, info = h, (ch, classe, d, lon, lat)
    if cota is None:
        return None

    divisor, pico = ha_divisor(ponto, [info[3], info[4]], h_ref, cota,
                               grade, x0, y0, larg, alt)
    vale = not divisor
    return {
        "cota_ponto": int(round(h_ref)),
        "km_ate_mancha": round(melhor, 2),
        "cota_mancha": int(round(cota)) if vale else None,
        "margem_m": int(round(h_ref - cota)) if vale else None,
        "ha_divisor": divisor,
        "cota_do_divisor": pico if divisor else None,
        "barragem": info[0],
        "barragem_nome": (nomes or {}).get(info[0]),
        "classe": "H%d" % info[1],
        "classe_texto": (classes or {}).get("H%d" % info[1]),
        "dentro_da_mancha": bool(dentro),
        "classe_sob_o_ponto": ("H%d" % dentro[1]) if dentro else None,
        "celulas_na_janela": len(janela),
    }


def margem_do_distrito(area, nomes_loc, locs, grades, grade, x0, y0, larg,
                       alt, nomes=None, classes=None):
    """A margem do distrito é a do ponto habitado MAIS EXPOSTO.

    Quando o distrito tem localidades mapeadas, mede cada uma. Quando não
    tem, mede o centro -- e a ficha diz que foi o centro.
    """
    alvos = []
    for f in locs["features"]:
        p = f["geometry"]["coordinates"]
        if f["properties"].get("nome") in nomes_loc and area.contem(p):
            alvos.append((f["properties"]["nome"], p))
    vistos, unicos = set(), []
    for nome, p in alvos:
        if nome in vistos:
            continue
        vistos.add(nome)
        unicos.append((nome, p))
    if not unicos:
        unicos = [(None, area.centro)]

    medidos = []
    for nome, p in unicos:
        m = margem_de(p, grades, grade, x0, y0, larg, alt, nomes, classes)
        if m:
            m["ponto"] = nome
            m["origem"] = "localidade" if nome else (
                "ponto da cidade" if area.raio_km else "centro do distrito")
            medidos.append(m)
    if not medidos:
        return None

    # O distrito é representado pelo ponto MAIS EXPOSTO, nesta ordem:
    # 1. algum ponto dentro da mancha oficial -- é a manchete do lugar;
    # 2. senão, a menor margem vertical entre os que têm margem;
    # 3. senão, o mais perto da mancha.
    dentro = [m for m in medidos if m.get("dentro_da_mancha")]
    com_margem = [m for m in medidos if m.get("margem_m") is not None]
    if dentro:
        pior = min(dentro, key=lambda m: m["km_ate_mancha"])
    elif com_margem:
        pior = min(com_margem, key=lambda m: m["margem_m"])
    else:
        pior = min(medidos, key=lambda m: m["km_ate_mancha"])
    return {"pior": pior,
            "por_ponto": medidos if len(medidos) > 1 else None}


def principal():
    print("1. lendo o que já está no repositório")
    dist = le("distritos.json")
    desliz = le("perigo-deslizamento-ouro-preto.geojson")
    zas = le("zas.geojson")
    mancha = le("mancha-inundacao.geojson")
    sirenes = le("sirenes.geojson")
    encontro = le("pontos-encontro.geojson")
    rotas = le("rotas-fuga.geojson")
    locs = le("localidades.geojson")
    ruas = le("ruas.json")
    grades_h = _grades_mancha(os.path.join(MAPA, "risco-hidrodinamico.json"))
    nomes_barragem = _nomes_mancha(mancha)
    classes_h = _classes_h(os.path.join(AQUI, "riscos",
                                        "classes-risco-hidrodinamico.json"))
    marc = {}
    for e in le("barragens-marcadores.json")["estruturas"]:
        marc.setdefault(e.get("chave_geo") or "", []).append(e)
    print("   %d setores, %d ZAS, %d manchas, %d sirenes, %d pontos, %d rotas"
          % (len(desliz["features"]), len(zas["features"]),
             len(mancha["features"]), len(sirenes["features"]),
             len(encontro["features"]), len(rotas["features"])))
    print("   %d grades de classe H (célula de 20 m)" % len(grades_h))

    print("\n2. montando o campo de altitude (tiles já baixadas)")
    grade, x0, y0, larg, alt = relevo.monta_grade()

    caixas_rua = [(c["oeste"], c["sul"], c["leste"], c["norte"])
                  for c in ruas["caixas"]]

    print("\n3. cruzando distrito por distrito")
    saida = {}
    for mun, v in dist["municipios"].items():
        fichas = []
        for d in v["distritos"]:
            if not d.get("centro"):
                continue
            # A sede não tem polígono no OSM (ver distritos.py). Usamos o
            # ponto da cidade com 4 km de raio, e a ficha DIZ que é isso.
            #
            # DISTRITO SEM POLÍGONO: antes caía em raio 0.0, o que faz da
            # "área" um ponto. O efeito era silencioso e errado -- Morro
            # D'Água Quente saía com altitude "763-763 m, 1 681 amostras",
            # que é o MESMO pixel medido 1 681 vezes, e com zero sirene,
            # zero setor e zero localidade porque nada cabe num ponto.
            # A ficha ainda dizia "raio de 4 km", que não era o usado.
            # Agora recebe raio próprio, menor que o da sede, e o rótulo
            # diz o raio que de fato foi medido.
            raio = 4.0 if d.get("sede") else (0.0 if d.get("contorno") else 2.0)
            area = Area(d["nome"], d.get("contorno"), d["centro"],
                        raio_km=raio)
            n_set, n_areas, por_nivel, por_processo = \
                conta_deslizamento(area, desliz)
            barr = barragens_sobre(area, zas, mancha, marc)
            dentro_zas = any(b["zas"] for b in barr)
            n_sir = sum(1 for f in sirenes["features"]
                        if area.contem(f["geometry"]["coordinates"]))
            pontos = [f["properties"] for f in encontro["features"]
                      if area.contem(f["geometry"]["coordinates"])]
            n_rot = sum(1 for f in rotas["features"] if area.toca(f["geometry"]))
            nomes_loc = sorted({f["properties"]["nome"] for f in locs["features"]
                                if area.contem(f["geometry"]["coordinates"])})
            tem_rua = any(c[0] <= area.centro[0] <= c[2] and
                          c[1] <= area.centro[1] <= c[3] for c in caixas_rua)
            dist_mancha = None
            if not any(b["mancha"] for b in barr):
                ds = [area.distancia_km(f["geometry"])
                      for f in mancha["features"]]
                ds = [x for x in ds if x is not None]
                if ds:
                    dist_mancha = round(min(ds), 1)

            fichas.append({
                "nome": d["nome"], "municipio": mun, "codigo": d["codigo"],
                "sede": bool(d.get("sede")),
                "centro": d["centro"], "caixa": d.get("caixa"),
                "limite": ("polígono oficial" if d.get("contorno") else
                           "ponto da %s, raio de %g km"
                           % ("cidade" if d.get("sede") else "localidade", raio)),
                "altitude": altitude(area, grade, x0, y0, larg, alt),
                "barragens": barr, "dentro_zas": dentro_zas,
                "km_ate_mancha": dist_mancha,
                "margem": margem_do_distrito(area, nomes_loc, locs,
                                             grades_h, grade, x0, y0,
                                             larg, alt, nomes_barragem,
                                             classes_h),
                "deslizamento": {"setores": n_set, "areas": n_areas,
                                 "por_nivel": por_nivel,
                                 "por_processo": por_processo},
                "sirenes": n_sir,
                "pontos_encontro": [
                    {"referencia": p.get("referencia"),
                     "publico": p.get("publico"),
                     "populacao": p.get("populacao"),
                     "isolado": p.get("isolado")} for p in pontos],
                "rotas": n_rot,
                "localidades": nomes_loc,
                "tem_malha_viaria": tem_rua,
            })
            a = fichas[-1]["altitude"]
            print("   %-26s %-10s alt %s  barr %d%s  setores %3d "
                  "(%3d áreas)  sir %2d  pts %2d  rotas %3d%s"
                  % (d["nome"], mun[:10],
                     ("%4d–%4d m" % (a["min"], a["max"])) if a else "   —    ",
                     len(barr), " ZAS" if dentro_zas else "    ",
                     n_set, n_areas, n_sir, len(pontos), n_rot,
                     "  rua" if tem_rua else ""))
        saida[mun] = fichas

    # --------------------------------------------------- os contornos
    contornos = []
    for mun, v in dist["municipios"].items():
        for d in v["distritos"]:
            if not d.get("centro"):
                continue
            anel = d.get("contorno")
            if anel:
                anel = relevo._simplifica(
                    [[round(a, 4), round(b, 4)] for a, b in anel],
                    TOLERANCIA_CONTORNO_M / 111320.0)
            contornos.append({
                "chave": chave(d["nome"]), "nome": d["nome"],
                "municipio": mun, "sede": bool(d.get("sede")),
                "centro": [round(d["centro"][0], 5), round(d["centro"][1], 5)],
                # O ponto do rótulo, que NÃO é o `centro`. `centro` é o
                # centroide do território, e num distrito côncavo ele cai
                # fora do próprio distrito: medido, acontece em Furquim e em
                # Santa Rita Durão — que é o distrito de Bento Rodrigues, o
                # nome mais importante deste mapa. `ponto` é o ponto que o
                # OSM dá como representativo da relação, e está dentro do
                # polígono nos 21 distritos que têm polígono, sem exceção.
                #
                # Dito o que ele não é: na maioria dos distritos a relação é
                # `boundary=administrative`, então este ponto está dentro do
                # distrito mas não é necessariamente o largo da vila.
                "ponto": [round(d["ponto"][0], 5), round(d["ponto"][1], 5)]
                         if d.get("ponto") else None,
                "caixa": ([round(x, 4) for x in d["caixa"]]
                          if d.get("caixa") else None),
                # Sem anel, o lugar responde por um raio de 4 km em volta do
                # ponto da cidade -- a mesma regra da ficha, dita do mesmo
                # jeito, para as duas nunca discordarem.
                "raio_km": None if anel else 4.0,
                "l": anel or [],
            })
    # E as divisas dos proprios municipios, da mesma malha que o mapa
    # desenha. Sem elas a HUD so sabe responder quando o centro da tela cai
    # dentro de um distrito -- e entre dois distritos, ou dentro da sede
    # que nao tem poligono, ela ficaria muda bem no meio da cidade.
    with io.open(os.path.join(MAPA, "base", "mg-municipios.geojson"),
                 encoding="utf-8") as f:
        malha = json.load(f)
    quero = set(dist["municipios"])
    divisas = []
    for ft in malha["features"]:
        nome_m = ft["properties"].get("nome")
        if nome_m not in quero:
            continue
        g = ft["geometry"]
        aneis = ([g["coordinates"][0]] if g["type"] == "Polygon"
                 else [a[0] for a in g["coordinates"]])
        for anel in aneis:
            divisas.append({
                "nome": nome_m, "chave": chave(nome_m),
                "l": relevo._simplifica(
                    [[round(a, 4), round(b, 4)] for a, b in anel],
                    TOLERANCIA_CONTORNO_M / 111320.0)})
    faltam_div = quero - {d["nome"] for d in divisas}
    if faltam_div:
        raise SystemExit("sem divisa para: " + ", ".join(sorted(faltam_div)))

    com_anel = sum(1 for c in contornos if c["l"])
    with io.open(SAIDA_CONTORNO, "w", encoding="utf-8") as f:
        json.dump({
            "fonte": "IBGE (lista) e OpenStreetMap/Nominatim (polígono)",
            "aviso": ("Contorno simplificado em %d m, para dizer em que "
                      "lugar está o centro da tela. Não é limite "
                      "cartográfico e não serve para medir área."
                      % TOLERANCIA_CONTORNO_M),
            "tolerancia_m": TOLERANCIA_CONTORNO_M,
            "municipios": divisas,
            "lugares": contornos,
        }, f, ensure_ascii=False, separators=(",", ":"))
    print("\n-> %s  (%d KB, %d municípios, %d lugares, %d com polígono, "
          "%d por raio)"
          % (SAIDA_CONTORNO, os.path.getsize(SAIDA_CONTORNO) // 1024,
             len(divisas), len(contornos), com_anel,
             len(contornos) - com_anel))

    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "aviso": ("Cálculo sobre dados públicos, não validado pela Defesa "
                      "Civil. Rotas, sirenes e pontos de encontro são "
                      "reprodução do que os planos de emergência publicam."),
            "fontes": {
                "limites": "IBGE (lista) e OpenStreetMap/Nominatim (polígono)",
                "deslizamento": "Serviço Geológico do Brasil — setores de risco",
                "barragens": "ANM/SIGBM e PAEBM das barragens",
                "altitude": "modelo digital de elevação público (terrarium)",
                "margem": "cota do terreno (terrarium) no ponto contra a cota sob a célula de mancha mais próxima, conferindo antes que não há divisor de águas entre as duas; classes H1–H6 do PAEBM",
                "vias": "OpenStreetMap (ODbL)",
            },
            "municipios": saida,
        }, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(v) for v in saida.values())
    print("\n-> %s (%d KB)  %d fichas de distrito"
          % (SAIDA, os.path.getsize(SAIDA) // 1024, n))

    escreve_porta(saida, marc, desliz)
    return 0


# ---------------------------------------------------------------------------
# A PORTA DE ENTRADA
# ---------------------------------------------------------------------------
# Quem abre o mapa pela primeira vez ve um estado inteiro de Minas e nenhuma
# frase dizendo do que o site trata. O que falta nao e enfeite: e UM FATO que
# explique o projeto em dois segundos. Temos esse fato desde a tarefa 25.
#
# Ele nao pode ser escrito a mao no HTML. O dia em que o plano de emergencia
# de uma barragem mudar, a primeira tela do site passa a mentir -- e a
# primeira tela e justamente a que ninguem relé. Entao o numero sai daqui,
# do mesmo calculo que alimenta as fichas, e a pagina so o imprime.

def escreve_porta(saida, marc, desliz):
    """O menor numero medido e a contagem do que existe, para a 1a tela."""
    fichas = [f for lista in saida.values() for f in lista]

    # O menor "acima da lama" entre os que TEM numero. Quem tem espigao no
    # meio nao entra: ali a comparacao nao diz nada, e por isso a ficha dele
    # tambem nao traz numero.
    com_numero = [f for f in fichas
                  if (f["margem"]["pior"] or {}).get("margem_m") is not None]
    menor = min(com_numero, key=lambda f: f["margem"]["pior"]["margem_m"]) \
        if com_numero else None

    def conta(campo):
        total = 0
        for f in fichas:
            v = f.get(campo)
            total += v if isinstance(v, int) else len(v or [])
        return total

    porta = {
        "_sobre": ("O fato e os numeros da primeira tela do mapa. Gerado por "
                   "dados/fichas.py; a pagina nao escreve nenhum destes "
                   "numeros a mao."),
        "_fontes": ["PAEBM (mancha e classes H1-H6, grade de 20 m)",
                    "modelo digital de elevacao publico (cota do terreno)",
                    "ANM/SIGBM e SNISB (barragens)", "IBGE (distritos)"],
        "menor_margem": None,
        "contagem": {
            "lugares": len(fichas),
            "municipios": len(saida),
            "barragens": sum(len(v) for v in marc.values()),
            "com_numero": len(com_numero),
            "com_divisor": sum(1 for f in fichas
                               if (f["margem"]["pior"] or {}).get("ha_divisor")),
            "dentro_da_mancha": sum(1 for f in fichas
                                    if (f["margem"]["pior"] or {})
                                    .get("dentro_da_mancha")),
            "em_zas": sum(1 for f in fichas if f.get("dentro_zas")),
            "sirenes": conta("sirenes"),
            "pontos_encontro": conta("pontos_encontro"),
            "rotas": conta("rotas"),
            # 168 setores em 429 areas desenhadas: um setor do Servico
            # Geologico costuma ser recortado em varios poligonos. Guardar
            # os dois evita a confusao que ja houve na documentacao, que
            # chamou de "429 setores" o que sao 429 AREAS.
            "setores_deslizamento": len({
                f["properties"].get("setor")
                for f in desliz["features"]
                if (f.get("properties") or {}).get("setor")}),
            "areas_deslizamento": len(desliz["features"]),
        },
    }
    # O balanco de cobertura mora noutro arquivo (dados/cobertura.py). Aqui
    # entra so o resumo, porque a primeira tela promete "dizemos o que FALTA"
    # e essa promessa precisa do numero junto para nao ser conversa.
    cob = os.path.join(MAPA, "cobertura-riscos.json")
    if os.path.exists(cob):
        with io.open(cob, encoding="utf-8") as f:
            r = json.load(f).get("resumo") or {}
        porta["contagem"]["riscos_catalogados"] = r.get("total")
        porta["contagem"]["riscos_no_mapa"] = r.get("desenhado")
    if menor:
        m = menor["margem"]["pior"]
        porta["menor_margem"] = {
            "lugar": m.get("ponto") or menor["nome"],
            "distrito": menor["nome"],
            "chave": chave(menor["nome"]),
            "municipio": menor["municipio"],
            "metros": m["margem_m"],
            "cota_ponto": m["cota_ponto"],
            "cota_mancha": m["cota_mancha"],
            "km_ate_mancha": m["km_ate_mancha"],
            "barragem": m["barragem_nome"],
            "classe": m["classe"],
        }
    with io.open(SAIDA_PORTA, "w", encoding="utf-8") as f:
        json.dump(porta, f, ensure_ascii=False, separators=(",", ":"))
    c = porta["contagem"]
    print("-> %s (%d B)  menor margem: %s, %s m"
          % (SAIDA_PORTA, os.path.getsize(SAIDA_PORTA),
             (porta["menor_margem"] or {}).get("lugar", "—"),
             (porta["menor_margem"] or {}).get("metros", "—")))
    print("   %d lugares, %d municipios, %d barragens, %d em ZAS, "
          "%d sirenes, %d rotas, %d setores, %s riscos catalogados"
          % (c["lugares"], c["municipios"], c["barragens"], c["em_zas"],
             c["sirenes"], c["rotas"], c["setores_deslizamento"],
             c.get("riscos_catalogados", "?")))
    return porta


if __name__ == "__main__":
    raise SystemExit(principal())
