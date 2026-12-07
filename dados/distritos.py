#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/distritos.py — os distritos oficiais de Ouro Preto e Mariana, onde
ficam, e o que cada um tem de risco segundo os dados que já estão aqui.

POR QUE EXISTE
--------------
O pedido foi "ficha de Ouro Preto e Mariana, com subdivisão para distritos
incluindo Antônio Pereira". Distrito não é bairro nem é opinião: é divisão
administrativa, tem lista oficial e tem limite desenhado.

E a ficha de um distrito não pode ser texto inventado. Ninguém aqui escreveu
"oito frases sobre Antônio Pereira", e escrever agora, de cabeça, seria
produzir exatamente o tipo de informação que este projeto existe para
combater. O que o distrito tem, e que vale mais, é o que o dado já sabe:
qual barragem está acima, se cai dentro da zona de autossalvamento, quantos
setores de perigo geológico caem dentro dele, quantas sirenes, onde é o
ponto de encontro, que altitude. Isso se calcula, se confere, e onde não há
dado a ficha diz que não há.

DUAS FONTES, DUAS PERGUNTAS DIFERENTES
--------------------------------------
    QUAIS distritos existem  ->  IBGE, /localidades/municipios/{id}/distritos
    ONDE cada um fica        ->  Nominatim (OSM), com polygon_geojson=1

O IBGE é quem define a lista: é a divisão oficial, e o OSM pode ter um nome
a mais (um povoado que virou "distrito" na boca do povo) ou a menos. Mas o
IBGE não serve a malha dos distritos: /malhas/distritos/{id} responde 404 e
/malhas/municipios/{id}?intrarregiao=distrito responde 400 ("quando a malha
for um município, o parâmetro intrarregiao..."). Conferido nos dois, nesta
coleta. Então a geometria vem do OSM.

AS PENEIRAS, PELA MESMA RAZÃO DE pontos_cidade.py
--------------------------------------------------
O Nominatim já devolveu um heliponto em Belo Horizonte quando pedimos
"hospital, Ouro Preto". Aqui o risco é pior: "Santa Rita" existe em Ouro
Preto (Santa Rita de Ouro Preto) e em Mariana (Santa Rita Durão), e há
"Cachoeira do Campo" em Ouro Preto e "Cachoeira do Brumado" em Mariana. Todo
resultado passa por:

    1. cair dentro do polígono do município certo (IBGE, que já temos)
    2. ser lugar, não ponto de interesse (class place/boundary)
    3. ter o nome batendo com o do IBGE, ignorando acento e caixa

O que não passa fica registrado em `sem_lugar` e a ficha daquele distrito
diz que não sabemos onde ele fica — em vez de apontar para o lugar errado.

    python3 -I dados/distritos.py
"""

import io
import json
import math
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(AQUI, "mapa")
SAIDA = os.path.join(MAPA, "distritos.json")

UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}
PAUSA = 1.2                       # o Nominatim pede 1 req/s; damos folga

UF_MG = "31"
LISTA_MUN = ("https://servicodados.ibge.gov.br/api/v1/localidades/estados/"
             "%s/municipios" % UF_MG)
DISTRITOS = ("https://servicodados.ibge.gov.br/api/v1/localidades/municipios/"
             "%s/distritos")
NOMINATIM = ("https://nominatim.openstreetmap.org/search"
             "?format=jsonv2&limit=5&polygon_geojson=1&countrycodes=br&q=")

QUERO = ["Ouro Preto", "Mariana", "Catas Altas"]
CLASSES_OK = {"place", "boundary"}


def pega(url, pausa=0.0):
    if pausa:
        time.sleep(pausa)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def chave(s):
    """Nome comparável: sem acento, sem caixa, sem pontuação."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


# ---------------------------------------------------------------- geometria

def dentro(ponto, anel):
    """Ponto dentro do anel (raycasting). lon/lat, grau. Em 50 km de
    extensão a distorção do paralelo não muda o lado de nenhum ponto."""
    x, y = ponto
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


def aneis(geom):
    """Todos os anéis externos de um Polygon ou MultiPolygon."""
    if not geom:
        return []
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


def dentro_de(ponto, geom):
    return any(dentro(ponto, a) for a in aneis(geom))


def km(a, b):
    """Distância em km entre dois pontos lon/lat."""
    dx = (a[0] - b[0]) * 111.320 * math.cos(math.radians(a[1]))
    dy = (a[1] - b[1]) * 111.320
    return math.hypot(dx, dy)


def centro_e_caixa(geom, fallback):
    """Centro e caixa de um polígono; para um ponto, o próprio ponto."""
    todos = [c for a in aneis(geom) for c in a]
    if not todos:
        return fallback, [fallback[0], fallback[1], fallback[0], fallback[1]]
    lons = [c[0] for c in todos]
    lats = [c[1] for c in todos]
    return ([round(sum(lons) / len(lons), 5), round(sum(lats) / len(lats), 5)],
            [round(min(lons), 5), round(min(lats), 5),
             round(max(lons), 5), round(max(lats), 5)])


# ------------------------------------------------------------------- coleta

def area_caixa(c):
    return abs(c[2] - c[0]) * abs(c[3] - c[1])


# O IBGE e o OpenStreetMap escrevem o mesmo lugar de dois jeitos. A peneira
# de nome e IGUALDADE, nao continencia -- foi assim que "Mariana" parou de
# casar com "Passagem de Mariana" e de dar a elas o mesmo poligono. Afrouxar
# a peneira para resolver um caso de grafia seria reabrir aquele erro.
#
# Entao os casos de grafia ficam aqui, um por um, com a diferenca a vista:
# quem le confere que sao o mesmo lugar, e nao uma peneira generosa demais.
#
#   IBGE "Morro D'Água Quente"  <->  OSM "Morro da Água Quente"
#   Distrito de Catas Altas. E o unico lugar com esse nome no municipio;
#   o Nominatim devolve "place=suburb" na mesma coordenada.
APELIDOS = {
    "morro d agua quente": ["Morro da Água Quente"],
}


def procura(nome_distrito, nome_municipio, poligono_mun, caixa_mun):
    """O distrito no Nominatim, passado pelas peneiras."""
    nomes = [nome_distrito] + APELIDOS.get(chave(nome_distrito), [])
    consultas = []
    for n in nomes:
        consultas.append("%s, %s, Minas Gerais" % (n, nome_municipio))
        consultas.append("%s, Minas Gerais" % n)
    aceitos = {chave(n) for n in nomes}
    for q in consultas:
        try:
            res = pega(NOMINATIM + urllib.parse.quote(q), PAUSA)
        except Exception as e:                                   # noqa: BLE001
            print("      (%s em '%s')" % (type(e).__name__, q))
            continue
        for r in res:
            ponto = [float(r["lon"]), float(r["lat"])]
            # jsonv2 chama de "category" o que o formato antigo chamava de
            # "class". Pedir r["class"] nao da erro: da None, None nao esta
            # em CLASSES_OK, e os 23 distritos sairam como "NAO ACHEI" --
            # peneira que reprova todo mundo parece dado faltando, nao bug.
            categoria = r.get("category") or r.get("class")
            if categoria not in CLASSES_OK:
                continue
            if not dentro_de(ponto, poligono_mun):
                continue
            # Nome IGUAL, nao nome CONTIDO. A versao com "alvo in
            # display_name" casava "Mariana" com "Passagem de Mariana, ..."
            # e os dois distritos saiam com o mesmo poligono: a ficha de
            # Mariana sede desenhava Passagem e ninguem percebia, porque
            # Passagem fica a 4 km da sede e o mapa parecia plausivel.
            if chave(r.get("name", "")) not in aceitos:
                continue
            geom = r.get("geojson")
            centro, caixa = centro_e_caixa(geom, ponto)
            # O municipio inteiro nao e o distrito sede. O distrito que tem
            # o nome do municipio casa com a relacao do MUNICIPIO (Ouro
            # Preto virou um retangulo de 55 x 52 km, o municipio todo), e
            # entao a "ficha do distrito sede" descreveria os 1 245 km2.
            if area_caixa(caixa) > 0.5 * area_caixa(caixa_mun):
                print("      (%s casou com o municipio inteiro, recusado)"
                      % nome_distrito)
                continue
            return {"centro": centro, "caixa": caixa, "ponto": ponto,
                    "osm": "%s/%s" % (r.get("osm_type", "?"), r.get("osm_id")),
                    "classe": "%s=%s" % (categoria, r.get("type")),
                    "tem_poligono": bool(aneis(geom)),
                    "contorno": ([[round(c[0], 5), round(c[1], 5)]
                                  for c in max(aneis(geom), key=len)]
                                 if aneis(geom) else None)}
    return None


def procura_sede(nome_municipio, poligono_mun):
    """A cidade em si: o nó place=city/town com o nome do município."""
    q = "%s, Minas Gerais, Brasil" % nome_municipio
    alvo = chave(nome_municipio)
    try:
        res = pega(NOMINATIM + urllib.parse.quote(q), PAUSA)
    except Exception as e:                                       # noqa: BLE001
        print("      (%s na sede de %s)" % (type(e).__name__, nome_municipio))
        return None
    # O que volta e a relacao do municipio -- nao ha no place=city separado
    # em nenhum dos dois. Mas o PONTO dela nao e o centro geometrico dos
    # 1 245 km2: e o ponto de rotulo do OSM, que fica na cidade. Conferido:
    # Ouro Preto -20,3857/-43,5036 (Praca Tiradentes a 300 m) e Mariana
    # -20,3778/-43,4163 (Praca Gomes Freire a 200 m). Entao usamos o ponto e
    # nao o poligono -- e dizemos no dado que nao ha poligono de sede.
    for r in res:
        categoria = r.get("category") or r.get("class")
        ehMunicipio = (categoria == "boundary"
                       and r.get("addresstype") == "municipality")
        ehCidade = (categoria == "place"
                    and r.get("type") in ("city", "town", "village"))
        if not (ehMunicipio or ehCidade):
            continue
        if chave(r.get("name", "")) != alvo:
            continue
        ponto = [float(r["lon"]), float(r["lat"])]
        if not dentro_de(ponto, poligono_mun):
            continue
        return {"centro": [round(ponto[0], 5), round(ponto[1], 5)],
                "caixa": None, "ponto": ponto,
                "osm": "%s/%s" % (r.get("osm_type", "?"), r.get("osm_id")),
                "classe": ("ponto de rótulo do município" if ehMunicipio
                           else "place=%s" % r.get("type")),
                "tem_poligono": False, "contorno": None}
    return None


def principal():
    print("1. a lista oficial, no IBGE")
    porNome = {m["nome"]: str(m["id"]) for m in pega(LISTA_MUN)}
    faltam = [q for q in QUERO if q not in porNome]
    if faltam:
        raise SystemExit("nao achei em MG: " + ", ".join(faltam))

    # A geometria do municipio vem do piloto quando ele esta la (e a malha
    # mais detalhada que temos) e da malha estadual quando nao esta. Catas
    # Altas entrou na terceira rodada e nao e piloto: sem este segundo
    # caminho o programa morria com KeyError e nenhum dos 25 distritos saia.
    piloto = json.load(io.open(
        os.path.join(MAPA, "base", "municipios-piloto.geojson"),
        encoding="utf-8"))
    geom_mun = {f["properties"].get("nome"): f["geometry"]
                for f in piloto["features"]}
    if any(q not in geom_mun for q in QUERO):
        estado = json.load(io.open(
            os.path.join(MAPA, "base", "mg-municipios.geojson"),
            encoding="utf-8"))
        for f in estado["features"]:
            nome_f = f["properties"].get("nome")
            if nome_f in QUERO and nome_f not in geom_mun:
                geom_mun[nome_f] = f["geometry"]
    faltam_geo = [q for q in QUERO if q not in geom_mun]
    if faltam_geo:
        raise SystemExit("sem geometria para: " + ", ".join(faltam_geo))

    print("\n2. onde cada um fica, no OpenStreetMap")
    saida, sem_lugar, repetidos = {}, [], []
    for nome in QUERO:
        cod = porNome[nome]
        print("  %s (IBGE %s)" % (nome, cod))
        lista = sorted(pega(DISTRITOS % cod), key=lambda d: d["nome"])
        todos = [c for a in aneis(geom_mun[nome]) for c in a]
        caixa_mun = [min(c[0] for c in todos), min(c[1] for c in todos),
                     max(c[0] for c in todos), max(c[1] for c in todos)]
        dists = []
        for d in lista:
            # O distrito SEDE tem o nome do municipio, e no OSM nao existe
            # relacao propria para ele: o unico objeto com esse nome e o
            # municipio inteiro, que a peneira de area recusa (e bem). A
            # area da sede seria "o municipio menos os outros distritos" --
            # da para calcular, mas a ficha nao precisa: a sede ja e a ficha
            # do municipio. Aqui so guardamos ONDE e a cidade, que e o no de
            # place=city/town, e dizemos que nao ha poligono proprio.
            if chave(d["nome"]) == chave(nome):
                achado = procura_sede(nome, geom_mun[nome])
                if achado:
                    print("    %-28s %7.4f, %8.4f  %-18s sede, sem polígono"
                          % (d["nome"], achado["centro"][1],
                             achado["centro"][0], achado["classe"]))
                    achado.update({"nome": d["nome"], "codigo": str(d["id"]),
                                   "municipio": nome, "sede": True})
                    dists.append(achado)
                    continue
            achado = procura(d["nome"], nome, geom_mun[nome], caixa_mun)
            if not achado:
                print("    %-28s NAO ACHEI" % d["nome"])
                sem_lugar.append("%s / %s" % (nome, d["nome"]))
                dists.append({"nome": d["nome"], "codigo": str(d["id"]),
                              "municipio": nome, "centro": None})
                continue
            print("    %-28s %7.4f, %8.4f  %-18s %s"
                  % (d["nome"], achado["centro"][1], achado["centro"][0],
                     achado["classe"],
                     "polígono" if achado["tem_poligono"] else "só o ponto"))
            achado.update({"nome": d["nome"], "codigo": str(d["id"]),
                           "municipio": nome})
            dists.append(achado)
        # Dois distritos com o mesmo objeto do OSM e sempre erro nosso, nao
        # do OSM. Fica registrado em vez de sair calado.
        visto = {}
        for x in dists:
            if not x.get("osm"):
                continue
            if x["osm"] in visto:
                print("    ! %s e %s apontam para o mesmo %s"
                      % (visto[x["osm"]], x["nome"], x["osm"]))
                repetidos.append("%s / %s = %s" % (nome, x["nome"], x["osm"]))
            visto[x["osm"]] = x["nome"]
        saida[nome] = {"codigo": cod, "distritos": dists}

    os.makedirs(MAPA, exist_ok=True)
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({"fonte_lista": "IBGE — divisão territorial",
                   "fonte_lugar": "OpenStreetMap via Nominatim (ODbL)",
                   "sem_lugar": sem_lugar,
                   "repetidos": repetidos,
                   "municipios": saida}, f, ensure_ascii=False)
    total = sum(len(v["distritos"]) for v in saida.values())
    achados = total - len(sem_lugar)
    print("\n-> %s (%d KB)" % (SAIDA, os.path.getsize(SAIDA) // 1024))
    print("   %d distritos oficiais, %d localizados" % (total, achados))
    if sem_lugar:
        print("   sem lugar: " + "; ".join(sem_lugar))
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
