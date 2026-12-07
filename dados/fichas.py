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
import math
import os
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(AQUI, "mapa")
SAIDA = os.path.join(MAPA, "fichas.json")

# -I tira o diretório do script do sys.path. Reposto de propósito e só ele:
# relevo.py é código nosso, no mesmo repositório, não coisa baixada.
sys.path.insert(0, AQUI)
import relevo                                                    # noqa: E402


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
    marc = {}
    for e in le("barragens-marcadores.json")["estruturas"]:
        marc.setdefault(e.get("chave_geo") or "", []).append(e)
    print("   %d setores, %d ZAS, %d manchas, %d sirenes, %d pontos, %d rotas"
          % (len(desliz["features"]), len(zas["features"]),
             len(mancha["features"]), len(sirenes["features"]),
             len(encontro["features"]), len(rotas["features"])))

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
            area = Area(d["nome"], d.get("contorno"), d["centro"],
                        raio_km=4.0 if d.get("sede") else 0.0)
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
                "limite": "polígono oficial" if d.get("contorno")
                          else "ponto da cidade, raio de 4 km",
                "altitude": altitude(area, grade, x0, y0, larg, alt),
                "barragens": barr, "dentro_zas": dentro_zas,
                "km_ate_mancha": dist_mancha,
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
                "vias": "OpenStreetMap (ODbL)",
            },
            "municipios": saida,
        }, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(v) for v in saida.values())
    print("\n-> %s (%d KB)  %d fichas de distrito"
          % (SAIDA, os.path.getsize(SAIDA) // 1024, n))
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
