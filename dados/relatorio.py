#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/relatorio.py — o protótipo do relatório de um lugar.

O QUE ELE PROVA
---------------
1. Que "mundial calculado" existe: dá uma coordenada qualquer do planeta e
   sai número -- altitude, altura acima do vale, inclinação, chuva prevista,
   sismos no raio de 100 km, distância ao hospital. Sem ninguém ter ido lá.
2. Que "nacional oficial" e "campo nosso" entram por cima, onde existem:
   nos três municípios do piloto sai a conta da mancha, a ZAS, a sirene, o
   ponto de encontro e as rotas não validadas.
3. Que três idiomas são três moldes, não três redações.
4. Que licença não conferida BARRA a publicação, antes de a gente cobrar.

CADA TRABALHADOR É ISOLADO DE PROPÓSITO
---------------------------------------
Host fora do ar, cota estourada, servidor que reseta a conexão: a falha
entra no relatório como falha, nomeada, e os outros trabalhadores seguem.
Protótipo que só funciona com tudo no ar não é protótipo, é demonstração.

COMO RODAR
----------
  python3 -I dados/relatorio.py --lugar "Mariana" --lon -43.4166 --lat -20.3778
  python3 -I dados/relatorio.py --demo        # grava site/dados/relatorios.json
"""

import argparse
import datetime
import json
import math
import os
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import afirmacao as A                                          # noqa: E402
import emergencia as E
import moldes as M                                             # noqa: E402
import relevo as R                                             # noqa: E402

MAPA = os.path.join(AQUI, "mapa")
UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}

# As licenças que o projeto JÁ carrega nos pacotes de dado, reaproveitadas
# com a mesma redação. "a conferir na origem" é estado de primeira classe:
# barra a publicação e aparece no relatório como pendência, que é
# exatamente o trabalho da tarefa #39.
# Lido na origem em 10/12/2026, página por página. A frase literal de cada
# termo, a URL exata e o que cada um obriga estão no docs/42, PARTE I. Aqui
# fica só o que vai para a tela, junto da afirmação.
#
# Um campo vazio (None) BARRA a publicação. Era o caso de "usgs" até hoje; a
# página de copyrights do USGS foi lida e diz, literalmente, que o dado
# produzido pelo USGS está em domínio público nos EUA, e isso cobre dado, não
# só foto -- então o campo deixou de ser None e as afirmações de sismo saíram
# da seção "o que ainda não podemos mostrar".
LIC = {
    # Base: SRTM e GMTED2010, do USGS, servidas pelo Tilezen. A página de
    # atribuição do Joerd manda pesquisar a licença de cada fonte, e para a
    # GMTED quem modifica o dado "is obligated to describe the types of
    # modifications they perform" -- a nossa modificação (recorte z=13,
    # amostra 41x41 em caixa de 2 km) está escrita no docs/42 e na nota da
    # afirmação. Fica em aberto uma frase da especificação da SRTM sobre
    # produtos distribuídos fora dos EUA; ver pergunta #8b do docs/42.
    "terrarium": "SRTM e GMTED2010 (USGS), domínio público nos EUA, servidas "
                 "pelo Tilezen; crédito ao U.S. Geological Survey e descrição "
                 "da modificação; ver "
                 "https://github.com/tilezen/joerd/blob/master/docs/"
                 "attribution.md",
    # CC BY 4.0 com uma exigência de forma: o link tem de ficar JUNTO do dado
    # na tela, não numa página de créditos. E o plano grátis é só para uso NÃO
    # comercial -- um relatório pago é uso comercial pelos próprios exemplos
    # dos termos. Ver PARTE I do docs/42.
    "open-meteo": "CC BY 4.0; exige link para open-meteo.com junto do dado. O "
                  "plano grátis é só para uso não comercial; ver "
                  "https://open-meteo.com/en/licence",
    # ODbL. Lida na origem, incluindo o texto da licença: vender o RELATÓRIO é
    # permitido (ele é "Produced Work", e a cláusula 4.5 b diz que criar um
    # Produced Work não cria banco derivado). O que pega é a cláusula 4.6: se
    # existir banco derivado por trás, é preciso OFERECER cópia dele em forma
    # legível por máquina a quem recebe o relatório. Ver PARTE I e a resposta
    # da pergunta #8 do docs/42.
    "osm": "ODbL — atribuição obrigatória, link para a licença e "
           "compartilhamento pela mesma licença do banco derivado; ver "
           "https://www.openstreetmap.org/copyright",
    "usgs": "domínio público nos EUA; crédito pedido ao U.S. Geological "
            "Survey; ver https://www.usgs.gov/information-policies-and-"
            "instructions/copyrights-and-credits",
    "paebm": "documento público do PAEBM; uso citado e atribuído",
    # O SNISB não declara licença, termos nem aviso de direitos -- conferido
    # em 22/12/2026 na home e no serviço ArcGIS, cujo `copyrightText` vem
    # vazio. Vale o precedente do CNES e da lista de soro, e aqui com um
    # argumento a mais: o sistema existe POR LEI e a lei o faz público.
    "snisb": "FATO_PUBLICADO — o SNISB é instituído pela Lei nº 12.334/2010 "
             "e o próprio portal declara que \"O cidadão pode navegar "
             "livremente, fazer pesquisas, acompanhar a situação das "
             "barragens\"; publicamos a contagem do município, não o "
             "cadastro",
    # Mesma análise de docs/44 §4.6: o portal do CNES não declara licença, e
    # a lista de estabelecimentos é ato administrativo publicado.
    "cnes": "FATO_PUBLICADO — o portal do CNES não declara licença; a lista "
            "de estabelecimentos é ato administrativo publicado, citado e "
            "atribuído ao Ministério da Saúde",
}


def metro_ou_km(km):
    """Devolve (numero, unidade): metro abaixo de 1 km, km acima.

    "10951 m" é número certo e frase errada, e "0 km" também -- a farmácia a
    30 m saía como "0 km", que lê como "aqui dentro". A regra morava só no
    bloco da sirene; o do equipamento nasceu sem ela. Agora mora aqui, uma
    vez, e quem escrever o terceiro bloco de distância a encontra."""
    if km < 1.0:
        return round(km * 1000), "m"
    return round(km, 1), "km"


def agora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds")


def pega_json(url, tentativas=3, timeout=45, extra=None):
    erro = None
    cab = dict(UA, **(extra or {}))
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=cab)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:                                 # noqa: BLE001
            erro = e
            if n < tentativas - 1:
                time.sleep([1, 3][n])
    raise erro


# ------------------------------------- os dois cadastros nacionais, e o IBGE
SNISB_QUERY = ("https://portal1.snirh.gov.br/server/rest/services"
               "/SNISB/Barragens_SNISB/MapServer/0/query")
# O CNES pede o código IBGE SEM o dígito verificador: 3146107 vira 314610.
CNES_LISTA = ("https://cnes.datasus.gov.br/services/estabelecimentos"
              "?municipio=%s&page=0")
IBGE_MUNICIPIOS = ("https://servicodados.ibge.gov.br/api/v1/localidades"
                   "/estados/%s/municipios")

_IBGE_CACHE = {}


def _semacento(s):
    """Para comparar nome de município entre cadastros que acentuam
    diferente. Ver armadilha 2 de dados/lugares_semente.py."""
    s = unicodedata.normalize("NFKD", str(s or ""))
    return " ".join(s.encode("ascii", "ignore").decode().split())


def _codigo_ibge(nome, uf):
    """Código IBGE do município, pela lista oficial da UF.

    Pela LISTA e não por busca de nome: município homônimo em UF diferente
    existe (há cinco "Bonito"), e pedir por nome solto devolve o errado sem
    erro nenhum. A lista inteira de uma UF tem algumas centenas de linhas e
    fica em cache para a sessão."""
    if uf not in _IBGE_CACHE:
        try:
            d = pega_json(IBGE_MUNICIPIOS % uf)
        except Exception:                                      # noqa: BLE001
            return None
        _IBGE_CACHE[uf] = {_semacento(m["nome"]).upper(): str(m["id"])
                           for m in d}
    return _IBGE_CACHE[uf].get(_semacento(nome).upper())


# =========================================================== NÍVEL 1 · terreno
def grade_local(lon, lat, raio_km=2.0, z=13):
    """Baixa os ladrilhos terrarium que cobrem a caixa e devolve
    (altura_em(lon,lat), lista de alturas da caixa, passo_m).

    z=13 dá cerca de 18 m por pixel nesta latitude -- fino o suficiente para
    achar o fundo de vale, grosso o suficiente para a caixa de 2 km caber em
    poucos ladrilhos."""
    kx, ky = A.km_por_grau(lat)
    dlon, dlat = raio_km / kx, raio_km / ky
    x0, x1 = R.tile_x(lon - dlon, z), R.tile_x(lon + dlon, z)
    y0, y1 = R.tile_y(lat + dlat, z), R.tile_y(lat - dlat, z)
    tx0, tx1 = int(math.floor(x0)), int(math.floor(x1))
    ty0, ty1 = int(math.floor(y0)), int(math.floor(y1))

    ladrilhos = {}
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            larg, alt, canais, px = R.le_png(R.baixa(z, tx, ty))
            ladrilhos[(tx, ty)] = (larg, alt, canais, px)

    def altura(lo, la):
        fx, fy = R.tile_x(lo, z), R.tile_y(la, z)
        tx, ty = int(math.floor(fx)), int(math.floor(fy))
        d = ladrilhos.get((tx, ty))
        if not d:
            return None
        larg, alt, canais, px = d
        i = min(larg - 1, max(0, int((fx - tx) * larg)))
        j = min(alt - 1, max(0, int((fy - ty) * alt)))
        k = (j * larg + i) * canais
        return (px[k] * 256.0 + px[k + 1] + px[k + 2] / 256.0) - 32768.0

    # amostra uma grade de 41x41 na caixa: 1 681 pontos, passo de ~100 m
    n = 41
    alturas = []
    for jj in range(n):
        for ii in range(n):
            lo = lon - dlon + 2 * dlon * ii / (n - 1)
            la = lat - dlat + 2 * dlat * jj / (n - 1)
            h = altura(lo, la)
            if h is not None:
                alturas.append(h)
    passo_m = 2 * raio_km * 1000.0 / (n - 1)
    return altura, alturas, passo_m


def n1_terreno(lugar, lon, lat):
    fonte = A.fonte("ladrilhos de elevação terrarium (SRTM/NASA e outras)",
                    "https://github.com/tilezen/joerd", "contínuo")
    altura, caixa, passo = grade_local(lon, lat)
    h = altura(lon, lat)
    saida = []
    if h is None:
        return saida
    saida.append(A.afirma(lugar, "terreno", "altitude", 1, fonte,
                          LIC["terrarium"], {"lugar": lugar},
                          numero=round(h), unidade="m"))
    if caixa:
        fundo = min(caixa)
        saida.append(A.afirma(lugar, "terreno", "acima_do_vale", 1, fonte,
                              LIC["terrarium"], {"lugar": lugar},
                              numero=round(h - fundo), unidade="m"))
    # inclinação: média do gradiente nas quatro direções, a ~100 m
    kx, ky = A.km_por_grau(lat)
    d = 0.1
    viz = [altura(lon + d / kx, lat), altura(lon - d / kx, lat),
           altura(lon, lat + d / ky), altura(lon, lat - d / ky)]
    gs = [abs(v - h) / 100.0 for v in viz if v is not None]
    if gs:
        graus = math.degrees(math.atan(sum(gs) / len(gs)))
        saida.append(A.afirma(lugar, "terreno", "inclinacao", 1, fonte,
                              LIC["terrarium"], {"lugar": lugar},
                              numero=round(graus, 1), unidade="graus"))
    return saida


# ============================================================= NÍVEL 1 · clima
def n1_clima(lugar, lon, lat, dias=3):
    url = ("https://api.open-meteo.com/v1/forecast"
           f"?latitude={lat:.4f}&longitude={lon:.4f}"
           f"&daily=precipitation_sum&forecast_days={dias}&timezone=auto")
    d = pega_json(url)
    soma = sum(v for v in (d.get("daily", {}).get("precipitation_sum") or [])
               if v is not None)
    fonte = A.fonte("Open-Meteo", "https://open-meteo.com", agora()[:10])
    return [A.afirma(lugar, "clima", "chuva_prevista", 1, fonte,
                     LIC["open-meteo"], {"lugar": lugar, "dias": dias},
                     numero=round(soma, 1), unidade="mm")]


# ============================================================= NÍVEL 1 · sismo
def n1_sismo(lugar, lon, lat, raio=100, mag=4.0, desde="1975-01-01"):
    url = ("https://earthquake.usgs.gov/fdsnws/event/1/query"
           f"?format=geojson&latitude={lat:.4f}&longitude={lon:.4f}"
           f"&maxradiuskm={raio}&minmagnitude={mag}&starttime={desde}"
           "&orderby=magnitude&limit=1000")
    d = pega_json(url)
    fs = d.get("features", [])
    fonte = A.fonte("catálogo de sismos do USGS",
                    "https://earthquake.usgs.gov/fdsnws/event/1/",
                    agora()[:10])
    vals = {"lugar": lugar, "magnitude": mag, "raio": raio,
            "desde": desde[:4]}
    saida = [A.afirma(lugar, "sismo", "sismos_proximos", 1, fonte,
                      LIC["usgs"], vals, numero=len(fs), unidade="sismos")]
    if fs:
        p = fs[0]["properties"]
        g = fs[0]["geometry"]["coordinates"]
        quando = datetime.datetime.fromtimestamp(
            p["time"] / 1000, datetime.timezone.utc).strftime("%m/%Y")
        saida.append(A.afirma(
            lugar, "sismo", "sismo_maior", 1, fonte, LIC["usgs"],
            {"quando": quando,
             "distancia": round(A.distancia_km(lon, lat, g[0], g[1]))},
            numero=round(p.get("mag") or 0, 1), unidade="magnitude"))
    return saida


# =========================================================== NÍVEL 1 · socorro
OVERPASS = ("https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.private.coffee/api/interpreter")

# A locução INTEIRA, com artigo e concordância, porque é ela que entra no
# encaixe do molde (ver regra 5 em moldes.py).
EQUIPAMENTO = {
    "hospital": {"pt": "o hospital mais próximo",
                 "en": "the nearest hospital",
                 "es": "el hospital más cercano"},
    "pharmacy": {"pt": "a farmácia mais próxima",
                 "en": "the nearest pharmacy",
                 "es": "la farmacia más cercana"},
    "police": {"pt": "o posto de polícia mais próximo",
               "en": "the nearest police station",
               "es": "el puesto de policía más cercano"},
    "drinking_water": {"pt": "o ponto de água potável mais próximo",
                       "en": "the nearest drinking water point",
                       "es": "el punto de agua potable más cercano"},
}


def _osm_api(lon, lat, raio_km):
    """Equipamentos pela API crua do OSM. É o host que ruas.py já usa, e em
    10/12/2026 era o único de pé: overpass-api.de resetava a conexão e os dois
    espelhos devolviam erro de servidor (o kumi, com o banco desmontado).

    Custa caro -- a caixa vem inteira, 3,5 MB para 5 km -- então o Overpass
    continua sendo o caminho preferido quando volta. Aqui vale a regra do
    protótipo: funcionar hoje, com o que está no ar."""
    import xml.etree.ElementTree as ET
    kx, ky = A.km_por_grau(lat)
    dlon, dlat = raio_km / kx, raio_km / ky
    url = ("https://api.openstreetmap.org/api/0.6/map?bbox="
           f"{lon - dlon:.5f},{lat - dlat:.5f},"
           f"{lon + dlon:.5f},{lat + dlat:.5f}")
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            arvore = ET.fromstring(r.read())
    except Exception:                                          # noqa: BLE001
        # A API recusa caixa com nós demais (400). Em cidade densa -- Kyoto,
        # Cusco -- 5 km estoura. Encolhe uma vez e tenta de novo, em vez de
        # devolver nada: meio raio com hospital é melhor que raio nenhum.
        if raio_km <= 1.5:
            raise
        return _osm_api(lon, lat, raio_km / 2.5)

    nos = {}
    for n in arvore.iter("node"):
        nos[n.get("id")] = (float(n.get("lon")), float(n.get("lat")))
    achados = []
    for el in list(arvore.iter("node")) + list(arvore.iter("way")):
        am = None
        for t in el.findall("tag"):
            if t.get("k") == "amenity":
                am = t.get("v")
                break
        if am not in EQUIPAMENTO:
            continue
        if el.tag == "node":
            c = nos.get(el.get("id"))
        else:
            pts = [nos[nd.get("ref")] for nd in el.findall("nd")
                   if nd.get("ref") in nos]
            c = (sum(p[0] for p in pts) / len(pts),
                 sum(p[1] for p in pts) / len(pts)) if pts else None
        if c:
            achados.append((am, c[0], c[1]))
    return achados


def _overpass(lon, lat, raio_m):
    chaves = "|".join(EQUIPAMENTO)
    q = (f'[out:json][timeout:40];'
         f'nwr(around:{raio_m},{lat:.5f},{lon:.5f})'
         f'["amenity"~"^({chaves})$"];out center 400;')
    ultimo = None
    for base in OVERPASS:
        try:
            d = pega_json(base + "?data=" + urllib.parse.quote(q),
                          tentativas=1, timeout=60)
            saida = []
            for el in d.get("elements", []):
                t = el.get("tags") or {}
                am = t.get("amenity")
                lo = el.get("lon", (el.get("center") or {}).get("lon"))
                la = el.get("lat", (el.get("center") or {}).get("lat"))
                if am in EQUIPAMENTO and lo is not None and la is not None:
                    saida.append((am, lo, la))
            return saida
        except Exception as e:                                 # noqa: BLE001
            ultimo = e
    raise ultimo


def n1_socorro(lugar, lon, lat, raio_km=5.0):
    try:
        achados = _overpass(lon, lat, int(raio_km * 1000))
    except Exception:                                          # noqa: BLE001
        achados = _osm_api(lon, lat, raio_km)

    perto = {}
    for am, lo, la in achados:
        km = A.distancia_km(lon, lat, lo, la)
        if am not in perto or km < perto[am]:
            perto[am] = km

    fonte = A.fonte("OpenStreetMap", "https://www.openstreetmap.org",
                    agora()[:10])
    saida = []
    if not perto:
        return [A.afirma(lugar, "socorro", "sem_equipamento_mapeado", 1,
                         fonte, LIC["osm"],
                         {"lugar": lugar, "raio": round(raio_km, 1)})]
    for am, km in sorted(perto.items(), key=lambda kv: kv[1]):
        n, u = metro_ou_km(km)
        saida.append(A.afirma(
            lugar, "socorro",
            "equipamento_mais_proximo" if u == "km"
            else "equipamento_mais_proximo_m", 1, fonte,
            LIC["osm"], {"lugar": lugar, "equipamento": EQUIPAMENTO[am]},
            numero=n, unidade=u))
    return saida


# ===================================================== NÍVEL 2 · número de emergência
_PAIS_CACHE = {}


def _pais_de(lon, lat):
    """Código do país pela geocodificação reversa do Nominatim.

    Uma consulta por lugar, com o User-Agent do projeto e abaixo de 1 por
    segundo -- dentro da política de uso lida em 10/12/2026 (docs/42, PARTE
    I.2). O produto não pode usar esta API: a mesma política proíbe consulta
    sistemática e revenda. Aqui é protótipo, um lugar de cada vez, e o
    resultado fica em cache para não repetir a mesma pergunta."""
    chave = (round(lon, 3), round(lat, 3))
    if chave in _PAIS_CACHE:
        return _PAIS_CACHE[chave]
    url = ("https://nominatim.openstreetmap.org/reverse?format=jsonv2"
           f"&lat={lat}&lon={lon}&zoom=3")
    d = pega_json(url)
    pais = ((d or {}).get("address") or {}).get("country_code")
    _PAIS_CACHE[chave] = pais
    time.sleep(1.1)
    return pais


def n2_emergencia(lugar, lon, lat):
    """Número de emergência do país, por serviço.

    Nível 2 e não 1: existe porque aquele país publicou. A mesma conta não
    roda em outro continente -- é o teste do `docs/42`.

    Até 21/12/2026 TODAS voltavam com licença nula e nenhuma ia para a
    tela. Mudou: em 22/12 o 190, o 193 e o 197 foram achados citados por
    extenso numa página do Governo de Minas, e o 192 numa do gov.br/saude.
    Os quatro são FATO_PUBLICADO e saem na tela. A lacuna encolheu mas não
    sumiu -- a fonte dos três primeiros é estadual e o número é nacional,
    e é isso que a tela 24 da maquete diz. Ver `dados/emergencia.py`,
    docs/44 §4.5 e PARTE L."""
    pais = _pais_de(lon, lat)
    if not pais:
        return []
    saida = []
    for servico, tel, citacao, fonte, lic in E.registros(pais):
        saida.append(A.afirma(
            lugar, "socorro", "telefone_emergencia", 2,
            A.fonte(fonte["nome"], fonte["url"], fonte["data"]), lic,
            {"lugar": lugar, "servico": E.SERVICO[servico], "telefone": tel},
            nota=f"citação da fonte: {citacao}"))
    return saida


# =============================================== NÍVEL 2 · barragem, nacional

def _municipio_de(lon, lat):
    """Município e UF pela geocodificação reversa, SÓ NO BRASIL.

    O "só no Brasil" não é limitação a remover depois: é o que torna
    honestas as duas afirmações que dependem desta função. O SNISB e o
    CNES são cadastros brasileiros, e um cadastro que não cobre um país
    não pode dizer nada sobre esse país -- nem que há, nem que não há.

    SEM ESTA TRAVA, O RELATÓRIO MENTIU EM DOIS CONTINENTES. A rodada de
    22/12/2026 saiu afirmando "o cadastro nacional não registra nenhuma
    barragem de dano potencial alto em Kyoto" e o mesmo para Cusco.
    Tecnicamente verdade -- o cadastro brasileiro não registra nada no
    Japão -- e, para quem lê, uma garantia de segurança sobre uma cidade
    que o nosso banco nunca olhou. É a pior frase que este produto pode
    produzir: falsa tranquilidade com cara de dado oficial.

    Fora do Brasil a função devolve (None, None), os dois trabalhadores
    devolvem [], e o relatório declara a lacuna -- que é a verdade.

    Vale a mesma ressalva de `_pais_de`: é o Nominatim, um lugar de cada
    vez, em protótipo. O produto precisa de índice próprio (docs/42, I.2).
    """
    url = ("https://nominatim.openstreetmap.org/reverse?format=jsonv2"
           f"&lat={lat}&lon={lon}&zoom=10")
    d = pega_json(url)
    e = (d or {}).get("address") or {}
    time.sleep(1.1)
    if (e.get("country_code") or "").lower() != "br":
        return None, None
    uf = e.get("ISO3166-2-lvl4", "")
    if not uf.startswith("BR-"):
        return None, None
    nome = (e.get("city") or e.get("town") or e.get("municipality")
            or e.get("village"))
    return nome, uf[3:] or None


def n2_barragem_br(lugar, lon, lat):
    """As barragens de dano potencial alto do município, pelo SNISB.

    POR QUE ISTO É NÍVEL 2 E NÃO NÍVEL 1
    ------------------------------------
    Não funciona em outro continente. O SNISB existe porque o Brasil abriu
    o cadastro; o Peru e o Japão têm os seus, com outro esquema e outra
    cobertura. É o teste do docs/42 aplicado à letra.

    O QUE ELE DIZ, E O QUE ELE NÃO DIZ
    ----------------------------------
    Diz: existem N barragens classificadas como de dano potencial alto
    neste município, e M delas não declararam plano de emergência.

    NÃO diz até onde a água chegaria. Isso é a mancha, vem do PAEBM, é
    campo nosso e só existe em três municípios. A diferença entre as duas
    coisas é exatamente a diferença entre Nível 2 e Nível 3, e o relatório
    tem de deixá-la visível -- por isso este trabalhador NUNCA produz a
    frase "está fora da mancha", que é a única que tranquiliza.

    A ARMADILHA DA PALAVRA "RISCO"
    ------------------------------
    DANO POTENCIAL ALTO não é "risco alto". É a classificação do que
    acontece SE romper -- gente embaixo, patrimônio embaixo. A chance de
    romper é a CATEGORIA DE RISCO, outra coluna do mesmo cadastro. Uma
    barragem novinha, bem mantida, com uma cidade abaixo, é dano potencial
    alto e categoria de risco baixa. Dizer "há 13 barragens de risco alto
    em Belo Horizonte" seria assustar com um dado que diz outra coisa, e é
    por isso que o molde escreve "se romperem" por extenso.
    """
    nome, uf = _municipio_de(lon, lat)
    if not nome or not uf:
        return []
    campos = "BAR_NM_NOME,POSSUI_PAE,BAR_DS_CLASSE,CATEGORIA_RISCO"
    # O ACENTO É OBRIGATÓRIO, E ISSO CUSTOU UMA FRASE FALSA.
    #
    # A primeira versão mandava UPPER(ING_NM_MUNICIPIO)='BAGE', sem acento,
    # porque sem acento é como se comparam nomes em todo o resto do projeto.
    # O banco respondeu `{"count": 0}` -- sem erro, sem aviso -- e o
    # relatório de Bagé saiu dizendo "o cadastro nacional não registra
    # nenhuma barragem de dano potencial alto em Bagé". Bagé tem dezessete.
    #
    # Um cadastro que responde zero para a pergunta errada é pior do que um
    # que recusa: a frase falsa é publicável, soa tranquilizadora, e é
    # exatamente a frase que não se pode errar num produto de risco.
    #
    # Então: pergunta-se COM acento, que é como o cadastro grava. E se vier
    # zero, pergunta-se de novo sem, porque há registro gravado das duas
    # maneiras no mesmo banco. Duas consultas é barato; uma frase falsa não.
    itens = None
    for tentativa in (nome, _semacento(nome)):
        where = ("UPPER(DANO_POTENCIAL)='ALTO' "
                 "AND UPPER(ING_NM_MUNICIPIO)='%s'" % tentativa.upper())
        url = (SNISB_QUERY + "?" + urllib.parse.urlencode({
            "where": where, "outFields": campos, "returnGeometry": "false",
            "resultRecordCount": 2000, "f": "json"}))
        d = pega_json(url)
        if not d or d.get("error"):
            return []
        itens = [f["attributes"] for f in d.get("features", [])]
        if itens:
            break
    fonte = A.fonte("SNISB — Sistema Nacional de Informações sobre "
                    "Segurança de Barragens (ANA)",
                    "https://www.snisb.gov.br/", agora()[:10])
    vals = {"lugar": lugar, "municipio": nome}
    if not itens:
        return [A.afirma(lugar, "barragem", "sem_barragem_no_municipio", 2,
                         fonte, LIC["snisb"], vals)]
    saida = [A.afirma(
        lugar, "barragem", "barragens_no_municipio", 2, fonte, LIC["snisb"],
        dict(vals, unidade="barragens" if len(itens) > 1 else "barragem"),
        numero=len(itens), unidade="barragens")]
    sem_pae = sum(1 for i in itens
                  if (i.get("POSSUI_PAE") or "").strip().upper() != "SIM")
    if sem_pae:
        saida.append(A.afirma(
            lugar, "barragem", "barragens_sem_pae", 2, fonte, LIC["snisb"],
            vals, numero=sem_pae, unidade="barragens"))
    return saida


# ================================================ NÍVEL 2 · socorro, nacional

def n2_socorro_br(lugar, lon, lat):
    """As unidades do SUS do município, pelo CNES.

    O Nível 1 já dá "o hospital mais próximo está a 1,2 km", pelo OSM. Isto
    é outra coisa e responde outra pergunta: o OSM diz que existe um prédio
    com a etiqueta de hospital, posto por quem passou por ali; o CNES diz
    que aquele estabelecimento está cadastrado no Ministério da Saúde e
    atende pelo SUS. Para quem vai precisar, as duas frases não são
    parecidas.

    O que o cadastro não diz nesta consulta, e o relatório declara como
    lacuna: quais ficam abertas de madrugada. Ver a nota no corpo.
    """
    nome, uf = _municipio_de(lon, lat)
    if not nome or not uf:
        return []
    cod = _codigo_ibge(nome, uf)
    if not cod:
        return []
    # O serviço recusa sem Referer -- achado de docs/44 §4.6.
    d = pega_json(CNES_LISTA % cod[:6],
                  extra={"Referer": "https://cnes.datasus.gov.br/pages/"
                                    "estabelecimentos/consulta.jsp"})
    if not isinstance(d, list):
        return []
    # O QUE A LISTA DÁ, E O QUE ELA NÃO DÁ.
    #
    # Este trabalhador queria dizer "há N unidades sempre abertas", que é a
    # frase que importa a quem precisa chegar de madrugada. Não dá: a lista
    # do município traz dez campos, e `tpSempreAberto` não é um deles -- ele
    # só existe na ficha individual. Em Ouro Preto são 286 estabelecimentos,
    # e 286 fichas por relatório é caro demais.
    #
    # A primeira versão não percebeu isso e, procurando um campo que não
    # vinha, concluiu que nenhuma unidade era sempre aberta. O relatório de
    # Ouro Preto saiu dizendo que a cidade não tem unidade aberta de
    # madrugada, com a Santa Casa aberta vinte e quatro horas a dois
    # quilômetros e meio da Praça Tiradentes.
    #
    # Agora o trabalhador afirma só o que a lista sustenta, e declara a
    # lacuna em voz alta. Quem precisa da resposta cheia é a FICHA, e a
    # ficha tem dados/postos_cnes.py, que baixa as fichas individuais.
    sus = [e for e in d if (e.get("atendeSus") or "") == "S"]
    fonte = A.fonte("CNES — Cadastro Nacional de Estabelecimentos de Saúde "
                    "(Ministério da Saúde)",
                    "https://cnes.datasus.gov.br/", agora()[:10])
    vals = {"lugar": lugar}
    if not sus:
        return [A.afirma(lugar, "socorro", "sem_unidade_sus_no_municipio",
                         2, fonte, LIC["cnes"], vals)]
    return [
        A.afirma(lugar, "socorro", "unidades_sus_no_municipio", 2, fonte,
                 LIC["cnes"],
                 dict(vals, unidade="unidades" if len(sus) > 1 else "unidade"),
                 numero=len(sus), unidade="unidades"),
        A.lacuna(lugar, "socorro", "lacuna_unidade_sempre_aberta"),
    ]


# ===================================================== NÍVEL 2 e 3 · o nosso
_CACHE = {}


def geo(arq):
    if arq not in _CACHE:
        with open(os.path.join(MAPA, arq), encoding="utf-8") as f:
            _CACHE[arq] = json.load(f)
    return _CACHE[arq]


def n23_barragem(lugar, lon, lat):
    """O que só nós temos. Devolve [] fora da área do piloto -- e isso é o
    comportamento certo: o relatório então declara a lacuna, em vez de
    inventar."""
    saida = []
    # "PAEBM / Vale S.A." é nome próprio e não se traduz; "consolidado por
    # nós" é frase nossa e saía em português no relatório em inglês. Nome de
    # fonte aceita o mesmo dicionário de idioma que os valores dos moldes.
    f_paebm = A.fonte({"pt": "PAEBM / Vale S.A., consolidado por nós",
                       "en": "PAEBM / Vale S.A., consolidated by us",
                       "es": "PAEBM / Vale S.A., consolidado por nosotros"},
                      None, "2026-12")

    man = geo("mancha-inundacao.geojson")["features"]
    zas = geo("zas.geojson")["features"]
    chaves = sorted({f["properties"].get("chave") for f in man})

    # Cinco barragens numa lista é ruído: para a seção "verdade e boato" o
    # que importa é a que a pessoa teme, e ela é a mais perto. Então: SEMPRE
    # as que contêm o ponto (é o fato mais grave que existe sobre o lugar) e,
    # dessas que não contêm, as duas mais próximas dentro de 15 km.
    perto = []
    for ch in chaves:
        mf = [f for f in man if f["properties"].get("chave") == ch]
        polis = [p for f in mf for p in A.aneis(f["geometry"])]
        d = A.dist_a_borda_km(polis, lon, lat)
        if d is None:
            continue
        perto.append((A.dentro(polis, lon, lat), d, ch,
                      mf[0]["properties"].get("barragem") or ch, polis))
    dentro_de = [x for x in perto if x[0]]
    # Se o lugar está dentro de ALGUMA mancha, as outras não entram. Medido
    # na tela em 10/12/2026: Antônio Pereira mostrava quatro cartões
    # vermelhos de "está DENTRO" e, logo abaixo, um cartão verde dizendo
    # "está a 13,19 km fora da mancha da Xingu". Verde embaixo de vermelho,
    # na mesma seção, é tranquilizar ao lado do alerta -- e estar longe de
    # uma terceira barragem não muda nada para quem já está dentro de duas.
    fora_de = [] if dentro_de else sorted(
        [x for x in perto if not x[0] and x[1] <= 15.0],
        key=lambda x: x[1])[:2]

    for esta_dentro, d, ch, nome, polis in dentro_de + fora_de:
        vals = {"lugar": lugar, "barragem": nome}
        if esta_dentro:
            saida.append(A.afirma(lugar, "barragem", "dentro_da_mancha", 2,
                                  f_paebm, LIC["paebm"], vals))
        else:
            saida.append(A.afirma(lugar, "barragem", "fora_da_mancha", 2,
                                  f_paebm, LIC["paebm"], vals,
                                  numero=round(d, 2), unidade="km"))
        zf = [f for f in zas if f["properties"].get("chave") == ch]
        zpolis = [p for f in zf for p in A.aneis(f["geometry"])]
        if zpolis and A.dentro(zpolis, lon, lat):
            saida.append(A.afirma(lugar, "barragem", "dentro_da_zas", 2,
                                  f_paebm, LIC["paebm"], vals))

    # A MARGEM EM METROS -- E A RAZÃO DE ELA VIR DEPOIS DA MANCHA.
    #
    # As duas afirmações parecem brigar e não brigam: a mancha é PLANTA, a
    # margem é COTA. A planta da simulação cobre o lugar; a cota do terreno
    # ali está acima da cota que a água alcançou no ponto mais próximo. Uma
    # diz que a área foi alcançada, a outra diz a que altura. Quem só lê a
    # planta acha que a água passa por cima; quem só lê a cota acha que o
    # lugar está fora. As duas juntas é que são a informação.
    #
    # Por isso elas saem com `conflito_com` apontando uma para a outra: o
    # esquema tem esse campo justamente para o caso de duas medidas certas
    # que uma tela ingênua mostraria como contradição (docs/42, PARTE B).
    #
    # REGRA DO docs/41, que manda aqui: "+4 m" NUNCA vira "seguro". O molde
    # diz "acima do terreno no ponto mais próximo que a simulação oficial
    # alcançou", e é isso que ele vai dizer. Quatro metros é a altura de uma
    # casa: numa onda de rejeito, não é margem de conforto, é a medida de
    # quão perto passou.
    # O CASAMENTO É PELO NOME, NÃO PELA DISTÂNCIA.
    #
    # A primeira versão procurava a ficha cujo `centro` estivesse a menos de
    # 1,5 km do ponto. Errado duas vezes: `centro` é [lon, lat], uma lista,
    # e o código tratava como dicionário -- o trabalhador inteiro morreu com
    # AttributeError e o relatório saiu sem NENHUM nível 2 ou 3, em cinco
    # lugares, sem que nada além de uma linha no log avisasse.
    #
    # E, mesmo corrigido o tipo, a distância era o critério errado: o
    # `centro` da ficha de Antônio Pereira é o centro da CAIXA do distrito,
    # a cerca de 4 km do povoado. A ficha é de um lugar com nome; o
    # relatório é de um lugar com nome. Casa-se nome com nome.
    try:
        fichas = geo("fichas.json")
    except Exception:                                          # noqa: BLE001
        fichas = None
    alvo = _semacento(str(lugar).split(",")[0]
                      .replace("(sede)", "")).upper()
    if fichas:
        for uf_mun in (fichas.get("municipios") or {}).values():
            for fi in uf_mun:
                if _semacento(fi.get("nome", "")).upper() != alvo:
                    continue
                m = (fi.get("margem") or {}).get("pior") or {}
                if m.get("margem_m") is None:
                    continue
                qual = [x for x in saida
                        if x["molde"] in ("dentro_da_mancha", "fora_da_mancha")
                        and (x["valores"].get("barragem") or "")
                        == (m.get("barragem_nome") or "")]
                saida.append(A.afirma(
                    lugar, "barragem", "margem_acima", 3, f_paebm,
                    LIC["paebm"],
                    # As cotas vão nos valores, e não só na nota, porque a
                    # peça paga DESENHA o corte: terreno aqui, água até ali,
                    # a diferença entre os dois. Número em prosa não vira
                    # desenho; número em campo vira.
                    {"lugar": lugar,
                     "barragem": m.get("barragem_nome") or "",
                     "cota_terreno": m.get("cota_ponto"),
                     "cota_agua": m.get("cota_mancha"),
                     "km_ate_a_agua": m.get("km_ate_mancha"),
                     "classe": m.get("classe"),
                     "efeito_oficial": ((m.get("classe_texto") or {})
                                        .get("efeito_oficial"))},
                    numero=m["margem_m"], unidade="m",
                    conflito_com=(qual[0]["molde"] if qual else None),
                    nota=("A planta da simulação alcança o lugar; a cota do "
                          "terreno ali está %d m acima da cota que a água "
                          "atingiu no ponto mais próximo, a %s. As duas "
                          "medidas são da mesma fonte e não se contradizem: "
                          "uma diz onde, a outra diz a que altura."
                          % (m["margem_m"],
                             # "a 1.06 km" tem ponto decimal de outra língua
                             # e um zero que lê como "aqui mesmo".
                             "%d m" % round((m.get("km_ate_mancha") or 0) * 1000)
                             if (m.get("km_ate_mancha") or 0) < 1 else
                             ("%.1f km" % m["km_ate_mancha"]).replace(".", ",")
                             ))))
                break

    # campo nosso: sirene, ponto de encontro, rotas
    def mais_perto(arq, filtro=None):
        melhor = None
        for f in geo(arq)["features"]:
            if filtro is not None and not filtro(f["properties"]):
                continue
            c = f["geometry"]["coordinates"]
            km = A.distancia_km(lon, lat, c[0], c[1])
            if melhor is None or km < melhor:
                melhor = km
        return melhor

    s = mais_perto("sirenes.geojson")
    if s is not None and s <= 25:
        # metro abaixo de 1 km, km acima (metro_ou_km); o mapa já resolve
        # assim, em rotuloDist, em mapa.html.
        n, u = metro_ou_km(s)
        saida.append(A.afirma(
            lugar, "barragem",
            "sirene_mais_proxima_km" if u == "km" else "sirene_mais_proxima",
            3, f_paebm, LIC["paebm"], {"lugar": lugar},
            numero=n, unidade=u))
    # SO PONTO PUBLICO. Isto nao e preciosismo de dado: e seguranca.
    #
    # Dos 95 pontos de encontro do PAEBM que consolidamos, 71 tem
    # `publico: false` e `zoneamento: "Interno"` -- sao pontos de reuniao
    # DENTRO da mina, para o trabalhador da empresa. O morador nao entra la,
    # e nao tem como entrar correndo com a sirene tocando.
    #
    # Sem este filtro, Antonio Pereira publicava "ponto de encontro a
    # 0,2 km", medido ate o OUPPEI017, que fica entre o canteiro de
    # descaracterizacao do macico e o Dique 1 da Barragem Doutor, dentro da
    # Mina Timbopeba. O ponto publico mais proximo e o OUPPE003, a 0,6 km,
    # na parte superior da Praca principal. Tres vezes mais longe, e a
    # diferenca entre um numero bonito e um numero que serve.
    #
    # Achado ao desenhar a tela 19 da maquete, que ia pintar esse 0,2 km
    # como "da tempo".
    p = mais_perto("pontos-encontro.geojson",
                   lambda d: d.get("publico") is True)
    if p is not None and p <= 25:
        saida.append(A.afirma(lugar, "barragem", "ponto_de_encontro", 3,
                              f_paebm, LIC["paebm"], {"lugar": lugar},
                              numero=round(p, 1), unidade="km"))

    raio = 5.0
    n = 0
    for f in geo("rotas-fuga.geojson")["features"]:
        if any(A.distancia_km(lon, lat, c[0], c[1]) <= raio
               for c in f["geometry"]["coordinates"]):
            n += 1
    if n:
        saida.append(A.afirma(lugar, "barragem", "rotas_nao_validadas", 3,
                              f_paebm, LIC["paebm"],
                              {"lugar": lugar, "raio": raio}, numero=n,
                              unidade="rotas", validada_por=None))
    return saida


# ==================================================================== lacunas
def lacunas(lugar, afirmacoes):
    """A lista do que não se sabe sai da estrutura: categoria sem nenhuma
    afirmação publicável é lacuna. Não precisa de curadoria."""
    # A lacuna diz "NÃO SABEMOS". Então a conta é sobre CONHECIMENTO, não
    # sobre publicação: uma afirmação barrada por licença é coisa que a gente
    # sabe e não pode mostrar -- são estados diferentes, e a seção "o que
    # ainda não podemos mostrar" existe exatamente para o segundo.
    #
    # Antes isto filtrava por publicavel(), e a captação do número de
    # emergência expôs o defeito: o relatório mostraria, na mesma página,
    # "não sabemos qual é o número de emergência" e, logo abaixo, o número
    # barrado por licença. Uma das duas frases seria mentira.
    reais = [a for a in afirmacoes if not a.get("lacuna")]
    tem = {a["categoria"] for a in reais}
    moldes = {a["molde"] for a in reais}

    # Ordem deliberada: lacuna de RESPOSTA antes de lacuna de RISCO. Não
    # saber o risco atrapalha a decisão de ir; não saber a resposta atrapalha
    # o que fazer depois de já estar lá, e quem está lá não pode mais
    # escolher. As duas são verdade, mas uma é mais urgente na tela.
    resposta, risco = [], []

    # --- resposta
    if "telefone_emergencia" not in moldes:
        resposta.append(A.lacuna(lugar, "socorro",
                                 "lacuna_telefone_emergencia"))
    # A resposta a peçonhento é a unidade que TEM SORO, não a mais perto. A
    # lacuna sai enquanto o risco não estiver descartado, que hoje é sempre:
    # não descartamos risco em lugar nenhum.
    if "unidade_com_soro" not in moldes:
        resposta.append(A.lacuna(lugar, "animal_peconhento",
                                 "lacuna_unidade_soro"))
    # Previsão em milímetro não é aviso. Só o aviso oficial é resposta.
    if "aviso_oficial" not in moldes:
        resposta.append(A.lacuna(lugar, "clima", "lacuna_aviso_oficial"))

    # --- risco
    if "barragem" not in tem:
        risco.append(A.lacuna(lugar, "barragem", "lacuna_barragem"))
    if "deslizamento" not in tem:
        risco.append(A.lacuna(lugar, "deslizamento", "lacuna_deslizamento"))
    if "animal_peconhento" not in tem:
        risco.append(A.lacuna(lugar, "animal_peconhento",
                              "lacuna_animal_peconhento"))
    if "doenca" not in tem:
        risco.append(A.lacuna(lugar, "doenca", "lacuna_doenca"))
    if "transito" not in tem:
        risco.append(A.lacuna(lugar, "transito", "lacuna_transito"))
    # Último de propósito: é o convite mais aberto, e fecha a lista com um
    # pedido em vez de mais uma ausência.
    risco.append(A.lacuna(lugar, "socorro", "lacuna_conselho_local"))
    return resposta + risco


TRABALHADORES = (
    ("nível 1 · terreno", n1_terreno),
    ("nível 1 · clima", n1_clima),
    ("nível 1 · sismo", n1_sismo),
    ("nível 1 · socorro", n1_socorro),
    ("nível 2 · emergência", n2_emergencia),
    # Os dois nacionais entram ANTES do de campo, e a ordem importa para
    # quem lê o log: eles respondem em qualquer município do Brasil, e o de
    # campo só nos três do piloto. Ver a lista em dados/lugares_semente.py.
    ("nível 2 · barragem BR", n2_barragem_br),
    ("nível 2 · socorro BR", n2_socorro_br),
    ("nível 2 e 3 · barragem", n23_barragem),
)


def gera(lugar, lon, lat, fala=True):
    afs, falhas = [], []
    for nome, fn in TRABALHADORES:
        t0 = time.time()
        try:
            novas = fn(lugar, lon, lat)
            afs.extend(novas)
            if fala:
                print(f"  {nome:26s} {len(novas):3d} afirmações "
                      f"({time.time() - t0:.1f}s)", file=sys.stderr)
        except Exception as e:                                 # noqa: BLE001
            falhas.append({"trabalhador": nome,
                           "erro": f"{type(e).__name__}: {e}"[:200]})
            if fala:
                print(f"  {nome:26s} FALHOU: {type(e).__name__}",
                      file=sys.stderr)
    afs.extend(lacunas(lugar, afs))
    return {"lugar": lugar, "lon": lon, "lat": lat, "gerado_em": agora(),
            "afirmacoes": afs, "resumo": A.resumo(afs), "falhas": falhas}


def imprime(rel, idioma="pt"):
    print(f"\n=== {rel['lugar']}  ({idioma})  "
          f"{rel['lon']:.4f}, {rel['lat']:.4f} ===")
    for niv in (2, 3, 1):
        ditas = [a for a in rel["afirmacoes"]
                 if a.get("nivel") == niv and A.publicavel(a)[0]]
        if not ditas:
            continue
        print(f"\n-- nível {niv} · {A.NIVEIS[niv]}")
        for a in ditas:
            print("   •", M.texto(a, idioma))
    barradas = [(a, A.publicavel(a)[1]) for a in rel["afirmacoes"]
                if not a.get("lacuna") and not A.publicavel(a)[0]]
    if barradas:
        print("\n-- barrado (não publicável)")
        for a, motivo in barradas:
            print(f"   • [{a['molde']}] {motivo}")
    lac = [a for a in rel["afirmacoes"] if a.get("lacuna")]
    if lac:
        print("\n-- o que não sabemos (e perguntamos)")
        for a in lac:
            print("   •", M.texto(a, idioma))
    if rel["falhas"]:
        print("\n-- falhas de coleta")
        for f in rel["falhas"]:
            print(f"   • {f['trabalhador']}: {f['erro']}")


DEMO = [
    ("Mariana (sede)", -43.4166, -20.3778),
    ("Antônio Pereira", -43.4800, -20.2900),
    ("Catas Altas (sede)", -43.4089, -20.0739),
    ("Kyoto", 135.7681, 35.0116),
    ("Cusco", -71.9675, -13.5319),
]


SEMENTE = os.path.join(MAPA, "lugares-semente.json")

# Segundos entre um lugar e o próximo numa rodada de vários. Ver a nota em
# `principal`: é paliativo de protótipo, não solução.
PAUSA_ENTRE_LUGARES = 20


def alvos_semente():
    """Os 20 lugares de dados/lugares_semente.py, prontos para gerar.

    Lugar sem coordenada não entra: o Nível 1 inteiro depende dela, e um
    relatório sem Nível 1 não mede nada."""
    with open(SEMENTE, encoding="utf-8") as f:
        doc = json.load(f)
    fora = [l["nome"] for l in doc["lugares"] if not l.get("ponto")]
    if fora:
        print("sem coordenada, fora da rodada: %s" % ", ".join(fora),
              file=sys.stderr)
    return [("%s, %s" % (l["nome"], l["uf"]),
             l["ponto"]["lon"], l["ponto"]["lat"])
            for l in doc["lugares"] if l.get("ponto")]


def placar(todos):
    """Quanto de cada nível saiu em cada lugar — a medida da cobertura.

    É esta tabela que responde se a lista dos vinte tem "Nível 2 real" ou
    se tem só Nível 1 com nome bonito."""
    print("\n%-26s %4s %4s %4s %4s %6s %s"
          % ("LUGAR", "N1", "N2", "N3", "LAC", "BARRA", "FALHAS"))
    for r in todos:
        por = {1: 0, 2: 0, 3: 0}
        lac = barra = 0
        for a in r["afirmacoes"]:
            if a.get("lacuna"):
                lac += 1
                continue
            if not A.publicavel(a)[0]:
                barra += 1
                continue
            por[a.get("nivel", 1)] = por.get(a.get("nivel", 1), 0) + 1
        print("%-26s %4d %4d %4d %4d %6d %s"
              % (r["lugar"], por[1], por[2], por[3], lac, barra,
                 len(r["falhas"]) or ""))
    com2 = sum(1 for r in todos
               if any(a.get("nivel") == 2 and A.publicavel(a)[0]
                      for a in r["afirmacoes"]))
    print("\n%d dos %d lugares têm pelo menos uma afirmação de nível 2 "
          "publicável." % (com2, len(todos)))


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lugar")
    ap.add_argument("--lon", type=float)
    ap.add_argument("--lat", type=float)
    ap.add_argument("--idioma", default="pt", choices=M.IDIOMAS)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--semente", action="store_true",
                    help="roda os 20 lugares de lugares-semente.json")
    # REESCREVER A TABELA DE MOLDES SEM RECOLETAR NADA.
    #
    # O arquivo de saída carrega duas coisas de naturezas diferentes: as
    # AFIRMAÇÕES, que custam rede e cota, e as TABELAS do Python (moldes,
    # níveis, resposta), que são código. Quando só o código muda -- um
    # molde ganha um campo, um rótulo é corrigido -- recoletar vinte
    # lugares para atualizar uma tabela é desperdiçar a cota que o
    # docs/42 N.7 mostrou ser escassa. Este modo troca só as tabelas.
    ap.add_argument("--remoldar", action="store_true",
                    help="atualiza as tabelas do Python num arquivo já "
                         "gerado, sem consultar nenhuma fonte")
    ap.add_argument("--saida")
    a = ap.parse_args()

    if a.remoldar:
        if not a.saida or not os.path.exists(a.saida):
            ap.error("--remoldar precisa de --saida apontando para um "
                     "arquivo que já existe")
        with open(a.saida, encoding="utf-8") as f:
            doc = json.load(f)
        doc["moldes"] = M.MOLDES
        doc["idiomas"] = list(M.IDIOMAS)
        doc["niveis"] = {str(k): v for k, v in A.NIVEIS.items()}
        doc["resposta"] = {k: list(v) for k, v in A.RESPOSTA.items()}
        doc["sem_resposta"] = A.SEM_RESPOSTA
        doc["alerta"] = list(A.ALERTA)
        doc["remoldado_em"] = agora()
        with open(a.saida, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
        js = os.path.splitext(a.saida)[0] + ".js"
        with open(a.saida, encoding="utf-8") as f:
            corpo = f.read()
        with open(js, "w", encoding="utf-8") as f:
            f.write("/* Gerado por dados/relatorio.py. Nao edite. */\n"
                    "window.RELATORIOS = " + corpo + ";\n")
        print("remoldado: %s e %s (%d moldes, nenhuma fonte consultada)"
              % (a.saida, js, len(M.MOLDES)), file=sys.stderr)
        return

    if a.semente:
        alvos = alvos_semente()
    elif a.demo:
        alvos = DEMO
    else:
        alvos = [(a.lugar, a.lon, a.lat)]
    if not (a.demo or a.semente) and (a.lugar is None or a.lon is None
                                      or a.lat is None):
        ap.error("dê --lugar, --lon e --lat, ou use --demo ou --semente")

    todos = []
    for i, (nome, lon, lat) in enumerate(alvos):
        # A PAUSA ENTRE LUGARES, E POR QUE ELA NÃO RESOLVE.
        #
        # A primeira rodada dos vinte foi a primeira vez que este projeto
        # consultou as fontes EM ESCALA, e as duas gratuitas disseram não:
        # 14 falhas de clima com 429 (Too Many Requests) do Open-Meteo e 2
        # de emergência com 629 do Nominatim. Dezesseis falhas em vinte
        # lugares, nenhuma por erro de código.
        #
        # Esta pausa foi posta para reduzir a perda, e NÃO REDUZIU: a
        # segunda rodada, com 20 s entre lugares, deu 18 falhas em vez de
        # 16. O número está aqui porque foi medido, não porque convém.
        #
        # A explicação é que o limite do Open-Meteo não é de rajada, é de
        # janela longa -- a cota do dia. Espaçar não devolve cota; só faz a
        # rodada demorar sete minutos a mais. A pausa fica porque não
        # atrapalha e porque poupa o Nominatim, que tem limite por segundo.
        #
        # Isso não é defeito a consertar com sleep: é a PARTE I do docs/42
        # acontecendo. O plano grátis do Open-Meteo é para uso NÃO
        # comercial, e a política do Nominatim proíbe consulta sistemática.
        # Vinte lugares já estouram a cota; um produto não cabe nela. A
        # solução tem nome no plano: índice próprio (I.2) e plano pago ou
        # base local de clima (I.3).
        if i:
            time.sleep(PAUSA_ENTRE_LUGARES)
        print(f"\n{nome}:", file=sys.stderr)
        rel = gera(nome, lon, lat)
        todos.append(rel)
        if not a.semente:          # vinte relatórios inteiros não se leem
            imprime(rel, a.idioma)

    if a.semente:
        placar(todos)

    if a.saida:
        os.makedirs(os.path.dirname(a.saida), exist_ok=True)
        # Os MOLDES vão no arquivo. A tela não recebe frase pronta: recebe a
        # mesma tabela de moldes que o Python usa e monta a frase no idioma
        # escolhido. Se a frase viesse pronta, o JSON triplicaria e a regra
        # "o texto não é guardado, o molde é" morreria na primeira tela.
        with open(a.saida, "w", encoding="utf-8") as f:
            json.dump({"gerado_em": agora(), "relatorios": todos,
                       "moldes": M.MOLDES, "idiomas": list(M.IDIOMAS),
                       "niveis": {str(k): v for k, v in A.NIVEIS.items()},
                       # Mesma razão dos moldes: a tela não decide o que
                       # responde a quê. Ela recebe a tabela e obedece.
                       "resposta": {k: list(v)
                                    for k, v in A.RESPOSTA.items()},
                       "sem_resposta": A.SEM_RESPOSTA,
                       "alerta": list(A.ALERTA)},
                      f, ensure_ascii=False, separators=(",", ":"))
        print(f"\ngravado: {a.saida} "
              f"({os.path.getsize(a.saida) / 1024:.0f} KB)", file=sys.stderr)
        # E O MESMO BANCO COMO .js, PORQUE A PEÇA PAGA VAI NA VIAGEM.
        #
        # `fetch()` não funciona em `file://`: uma página aberta de pendrive
        # ou de pasta baixada fica muda. A maquete já tropeçou nisso
        # (docs/44 §4.7) e a peça paga é onde isso mais importa -- quem
        # pagou leva o arquivo para um lugar que pode não ter sinal, que é
        # metade da razão de pagar. Então o mesmo documento sai duas vezes:
        # .json para quem consome por HTTP, .js para quem abre o arquivo.
        js = os.path.splitext(a.saida)[0] + ".js"
        with open(a.saida, encoding="utf-8") as f:
            corpo = f.read()
        with open(js, "w", encoding="utf-8") as f:
            f.write("/* Gerado por dados/relatorio.py. Nao edite. */\n"
                    "window.RELATORIOS = " + corpo + ";\n")
        print(f"gravado: {js} "
              f"({os.path.getsize(js) / 1024:.0f} KB)", file=sys.stderr)


if __name__ == "__main__":
    principal()
