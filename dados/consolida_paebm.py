#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consolida os KMZ dos PAEBM da Vale (Doutor, Timbopeba, Xingu, Forquilhas)
nas camadas que o mapa do Sinal Verde usa.

Entrada:  diretorios geo_* produzidos por scripts/kml2geojson.py
Saida:    dados/mapa/*.geojson

Somente biblioteca padrao. Rode com -I.

ARMADILHAS DESTE DADO (vistas na mao, nao chute):

 1. Os KML da Vale saem do Google Earth Pro com o prefixo xsi: usado e NAO
    declarado. Todo parser XML quebra em "unbound prefix: line 3".
    E preciso injetar xmlns:xsi na tag <kml> antes de parsear.

 2. A tabela de atributos vem como HTML dentro de <description>, com os
    nomes de campo TRUNCADOS em 10 caracteres pelo shapefile de origem:
    "Referênci" = Referência, "Populaçã" = População, "LOCALIZAÇ" = Localização.
    Nao renomeie achando que esta errado: e assim no documento oficial.

 3. Lat/Long da tabela de atributos NAO sao confiaveis. Casos reais:
      - OUPPE002 tem Long "43,484" (sem o sinal de menos)
      - Cachoeira do Pinguela no KMZ do Timbopeba tem Latitude e Longitude
        TROCADAS entre si
    A geometria <coordinates> esta certa nos dois casos. Use SEMPRE a
    geometria, nunca os campos Lat/Long da tabela.

 4. Numero decimal vem com virgula ("-20,2989") em alguns KMZ e com ponto
    ("-20.40812084") em outros, no MESMO campo, dependendo do arquivo.

 5. Os pontos de encontro repetem o mesmo codigo entre barragens vizinhas
    (Doutor, Timbopeba e Natividade compartilham a ZAS de Antonio Pereira).
    Deduplique por codigo + coordenada, nao so por codigo.
"""

import json, math, os, re, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, "mapa")

# barragem -> (diretorio geo_*, rotulo curto, municipio principal)
FONTES = {
    "doutor":    ("geo_doutor", "Doutor", "Ouro Preto"),
    "timbopeba": ("geo_timbopeba-kmz-geral", "Timbopeba", "Ouro Preto"),
    "xingu":     ("geo_xingu-kmz-1", "Xingu", "Mariana"),
    "forquilhas": ("geo_forquilhas-kmz-unificado",
                   "Forquilha I, II, III, IV, Grupo e Dique de Pedra", "Ouro Preto"),
}

# Prefixo do codigo do ponto de encontro -> municipio.
# O codigo oficial e <MUN><PE|PEI><numero>: OUPPE003, MARPE020, ITOPE509,
# NOLPE037 (Nova Lima, no PAEBM da Mutuca). PE = externo, para o publico;
# PEI = interno, dentro da mina, para empregado e terceiro.
PREFIXO_MUNICIPIO = {
    "OUP": "Ouro Preto",
    "MAR": "Mariana",
    "ITO": "Itabirito",
    "NOL": "Nova Lima",
    "TIM": "Timoteo",
    "BAR": "Barra Longa",
}

def municipio_do_codigo(cod):
    if not cod or len(cod) < 3:
        return None
    return PREFIXO_MUNICIPIO.get(cod[:3].upper())

MIUDAS = {"de","da","do","das","dos","e","d'agua"}

def nome_municipio(s):
    """'OURO PRETO' e 'Ouro Preto' aparecem nos MESMOS dados, vindos de KMZ
    diferentes. Normaliza para uma forma so, sem capitalizar preposicao."""
    if not s:
        return None
    s = re.sub(r"\s+", " ", s.strip())
    if s.upper() != s and s.lower() != s:      # ja esta em caixa mista
        return s
    partes = []
    for i, w in enumerate(s.lower().split(" ")):
        if i and w in MIUDAS:
            partes.append(w)
        else:
            partes.append("-".join(x.capitalize() for x in w.split("-")))
    return " ".join(partes)

def publico(cod):
    """True quando o ponto e externo (para o publico), False quando interno."""
    if not cod:
        return None
    return "PEI" not in cod.upper()

# ---------------------------------------------------------------- geometria

def pldist(p, a, b):
    """Distancia perpendicular de p ao segmento ab, em graus."""
    (x, y), (x1, y1), (x2, y2) = p, a, b
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(x - x1, y - y1)
    t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))

def dp(pts, tol):
    """Douglas-Peucker iterativo (recursao estoura em aneis de 50 mil pontos)."""
    if len(pts) < 3:
        return pts[:]
    manter = [False] * len(pts)
    manter[0] = manter[-1] = True
    pilha = [(0, len(pts) - 1)]
    while pilha:
        i, j = pilha.pop()
        if j <= i + 1:
            continue
        pior, d_pior = -1, 0.0
        for k in range(i + 1, j):
            d = pldist(pts[k], pts[i], pts[j])
            if d > d_pior:
                pior, d_pior = k, d
        if d_pior > tol:
            manter[pior] = True
            pilha.append((i, pior))
            pilha.append((pior, j))
    return [p for p, m in zip(pts, manter) if m]

def anel(pts, tol):
    """Simplifica um anel fechado e garante que continue fechado e valido."""
    if len(pts) < 4:
        return None
    fechado = pts[0] == pts[-1]
    s = dp(pts, tol)
    if fechado and s[0] != s[-1]:
        s.append(s[0])
    return s if len(s) >= 4 else None

def simplifica(geom, tol):
    t, c = geom["type"], geom["coordinates"]
    if t == "Point":
        return geom
    if t == "MultiPoint":
        return geom
    if t == "LineString":
        s = dp(c, tol)
        return {"type": t, "coordinates": s} if len(s) >= 2 else None
    if t == "MultiLineString":
        ls = [dp(l, tol) for l in c]
        ls = [l for l in ls if len(l) >= 2]
        return {"type": t, "coordinates": ls} if ls else None
    if t == "Polygon":
        rs = [anel(r, tol) for r in c]
        rs = [r for r in rs if r]
        return {"type": t, "coordinates": rs} if rs else None
    if t == "MultiPolygon":
        ps = []
        for poly in c:
            rs = [anel(r, tol) for r in poly]
            rs = [r for r in rs if r]
            if rs:
                ps.append(rs)
        return {"type": t, "coordinates": ps} if ps else None
    return geom

def arredonda(geom, casas=5):
    def r(x):
        if isinstance(x, list):
            return [r(i) for i in x]
        return round(x, casas)
    return {"type": geom["type"], "coordinates": r(geom["coordinates"])}

def npontos(geom):
    def n(x):
        if isinstance(x, list):
            if x and isinstance(x[0], (int, float)):
                return 1
            return sum(n(i) for i in x)
        return 0
    return n(geom["coordinates"])

# ---------------------------------------------------------------- atributos

def num(v):
    """'-20,2989' ou '-20.40812' -> float. None se nao der."""
    if v is None:
        return None
    s = str(v).strip().replace(" ", "")
    if not s or s.upper() in ("NA", "N/A", "-", "0"):
        return None
    if "," in s and "." not in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def limpa(props):
    """Tira campos de controle do ArcGIS e normaliza os que interessam."""
    fora = {"camada"}
    out = {}
    for k, v in props.items():
        if k in fora or k.endswith("FID") or k == "FID":
            continue
        if not isinstance(v, str):
            out[k] = v
            continue
        v = v.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")
        v = re.sub(r"\s+", " ", v).strip()
        if v and v.upper() not in ("NA", "N/A"):
            out[k] = v
    return out

def primeiro(props, *chaves):
    for c in chaves:
        if c in props and props[c]:
            return props[c]
    return None

# ---------------------------------------------------------------- carga

# Nomes de arquivo que NUNCA sao a camada pedida, ainda que o fragmento casa:
#   "articulacao" = retangulos de articulacao de folha (grade de impressao)
#   "inventario"  = pontos de edificacao
#   "isolinha"    = curvas
#   "pontos-sensiveis" / "patrim" = outras camadas
# Sem esse filtro, pedir "zas" devolve a grade de impressao com 4 retangulos
# em vez do poligono da ZAS, e o mapa sai vazio sem dar erro.
RUIDO = ("articulacao", "inventario", "isolinha", "pontos-sensiveis",
         "patrim", "status-", "cadastro")

def acha(dirbase, *fragmentos):
    """Acha o .geojson cujo nome contem todos os fragmentos.
    Prefere casamento exato; descarta camadas de RUIDO."""
    if not os.path.isdir(dirbase):
        return None
    arqs = [f for f in sorted(os.listdir(dirbase)) if f.endswith(".geojson")]
    for f in arqs:                                    # 1) nome exato
        if f.lower() == fragmentos[0].lower():
            return os.path.join(dirbase, f)
    cands = []
    for f in arqs:
        n = f.lower()
        if any(r in n for r in RUIDO):
            continue
        if all(fr in n for fr in fragmentos):
            cands.append(f)
    if not cands:
        return None
    cands.sort(key=len)                               # 2) o nome mais curto
    return os.path.join(dirbase, cands[0])

def feats(caminho):
    if not caminho or not os.path.exists(caminho):
        return []
    return json.load(open(caminho, encoding="utf-8"))["features"]

def grava(nome, features, meta=None):
    fc = {"type": "FeatureCollection", "features": features}
    if meta:
        fc["metadata"] = meta
    p = os.path.join(SAIDA, nome)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(fc, fh, ensure_ascii=False, separators=(",", ":"))
    kb = os.path.getsize(p) / 1024
    pts = sum(npontos(f["geometry"]) for f in features)
    print(f"  {nome:34s} {len(features):5d} feicoes {pts:8d} pontos {kb:9.1f} KB")

# ---------------------------------------------------------------- camadas

def camada_mancha(base):
    saida = []
    for chave, (d, rotulo, mun) in FONTES.items():
        p = (acha(os.path.join(base, d), "mancha-de-inundacao.geojson")
             or acha(os.path.join(base, d), "mancha-inundacao")
             or acha(os.path.join(base, d), "mancha"))
        for ft in feats(p):
            g = simplifica(ft["geometry"], 0.00035)   # ~35 m
            if not g:
                continue
            saida.append({"type": "Feature",
                          "properties": {"barragem": rotulo, "chave": chave,
                                         "tipo": "mancha"},
                          "geometry": arredonda(g)})
    return saida

def camada_zona(base, nome_frag, tipo):
    saida = []
    for chave, (d, rotulo, mun) in FONTES.items():
        dd = os.path.join(base, d)
        p = acha(dd, nome_frag)
        if not p and tipo == "ZAS":
            # O KMZ das Forquilhas guarda a ZAS DENTRO da pasta
            # "Mancha de Inundacao (70%)", nao na raiz como os outros.
            p = acha(dd, "zas-zas-forquilha")
        fs = feats(p)
        # ZSS do Doutor tem 259 poligonos (um por municipio/trecho): uniao visual
        for ft in fs:
            g = simplifica(ft["geometry"], 0.00035)
            if not g:
                continue
            pr = limpa(ft["properties"])
            nome = pr.get("nome") or rotulo
            if tipo == "municipio-atingido":
                nome = nome_municipio(nome)
            saida.append({"type": "Feature",
                          "properties": {"barragem": rotulo, "chave": chave,
                                         "tipo": tipo,
                                         "nome": nome},
                          "geometry": arredonda(g)})
    return saida

def camada_pontos_encontro(base):
    vistos, saida = set(), []
    for chave, (d, rotulo, mun) in FONTES.items():
        p = acha(os.path.join(base, d), "ponto-de-encontro") or \
            acha(os.path.join(base, d), "ponto-de-encontro-pto")
        for ft in feats(p):
            pr = limpa(ft["properties"])
            cod = primeiro(pr, "Name", "nome", "Nome", "CODIGO", "Codigo")
            lon, lat = ft["geometry"]["coordinates"][:2]
            k = (cod, round(lon, 5), round(lat, 5))
            if k in vistos:
                continue
            vistos.add(k)
            saida.append({"type": "Feature", "properties": {
                "codigo": cod,
                "barragem": rotulo,
                "chave": chave,
                # MUNICIPIO existe no KMZ das Forquilhas (que cruza
                # Ouro Preto e Itabirito). Nos outros nao existe: cai no
                # municipio da barragem.
                # Ordem importa: o codigo e a fonte mais confiavel, porque
                # a camada do Doutor traz pontos de Mariana sem campo MUNICIPIO.
                "municipio": (municipio_do_codigo(cod)
                              or primeiro(pr, "MUNICIPIO", "Municipio") or mun),
                "publico": publico(cod),
                "referencia": primeiro(pr, "Referênci", "Referencia", "REFERENCI",
                                       "Referência", "DESCR", "LOCALIZAÇ"),
                "populacao": primeiro(pr, "Populaçã", "Populacao", "POPULACAO",
                                      "População"),
                "zoneamento": primeiro(pr, "Zoneamento", "ZONEAMENTO"),
                "isolado": primeiro(pr, "Isolado", "ISOLADO"),
            }, "geometry": {"type": "Point",
                            "coordinates": [round(lon, 6), round(lat, 6)]}})
    return saida

def camada_rotas(base):
    saida = []
    for chave, (d, rotulo, mun) in FONTES.items():
        dd = os.path.join(base, d)
        alvos = [f for f in (os.listdir(dd) if os.path.isdir(dd) else [])
                 if f.endswith(".geojson") and "rota-de-fuga" in f]
        for a in alvos:
            for ft in feats(os.path.join(dd, a)):
                g = simplifica(ft["geometry"], 0.00002)   # ~2 m: rota e fina
                if not g:
                    continue
                pr = limpa(ft["properties"])
                nome = pr.get("nome") or ""
                # a pasta carrega o codigo quando a feicao nao carrega
                m = re.search(r"rota-de-fuga-(.+)\.geojson$", a)
                pasta = m.group(1) if m else ""
                saida.append({"type": "Feature", "properties": {
                    "rota": nome or pasta,
                    "destino": re.sub(r"^RF-", "", nome or pasta).upper() or None,
                    "barragem": rotulo, "chave": chave,
                }, "geometry": arredonda(g, 6)})
    return saida

def camada_pontos(base, frag, tipo, campos):
    saida = []
    for chave, (d, rotulo, mun) in FONTES.items():
        dd = os.path.join(base, d)
        alvos = [f for f in (os.listdir(dd) if os.path.isdir(dd) else [])
                 if f.endswith(".geojson") and frag in f]
        for a in alvos:
            for ft in feats(os.path.join(dd, a)):
                if ft["geometry"]["type"] != "Point":
                    continue
                pr = limpa(ft["properties"])
                props = {"tipo": tipo, "barragem": rotulo, "chave": chave}
                for destino, origens in campos.items():
                    v = primeiro(pr, *origens)
                    if v:
                        props[destino] = v
                lon, lat = ft["geometry"]["coordinates"][:2]
                saida.append({"type": "Feature", "properties": props,
                              "geometry": {"type": "Point",
                                           "coordinates": [round(lon, 6),
                                                           round(lat, 6)]}})
    return saida

def camada_estruturas(base):
    """Inventario de edificacoes na ZAS. Sem nome de morador: o documento
    oficial traz NOME_ESTAB='NA' para residencia. Guardamos uso e status."""
    saida = []
    for chave, (d, rotulo, mun) in FONTES.items():
        dd = os.path.join(base, d)
        alvos = [f for f in (os.listdir(dd) if os.path.isdir(dd) else [])
                 if f.endswith(".geojson") and
                 ("inventario-de-estruturas" in f or "status-evacuacao" in f)]
        vistos = set()
        for a in sorted(alvos):
            for ft in feats(os.path.join(dd, a)):
                if ft["geometry"]["type"] != "Point":
                    continue
                pr = limpa(ft["properties"])
                lon, lat = ft["geometry"]["coordinates"][:2]
                k = (round(lon, 6), round(lat, 6))
                if k in vistos:
                    continue
                vistos.add(k)
                saida.append({"type": "Feature", "properties": {
                    "uso": primeiro(pr, "USO_EDIFIC", "CLASSE MAP", "CLASSES_MA"),
                    "status": primeiro(pr, "STATUS_ENT", "STATUS_OCU", "OBS"),
                    "estabelecimento": primeiro(pr, "NOME_ESTAB"),
                    "municipio": primeiro(pr, "MUNICIPIO") or mun,
                    "barragem": rotulo, "chave": chave,
                }, "geometry": {"type": "Point",
                                "coordinates": [round(lon, 6), round(lat, 6)]}})
    return saida

def camada_risco_hidro(base, dirs):
    """H1..H6: classes de risco hidrodinamico. H1 = mais severo."""
    saida = []
    for chave, d in dirs.items():
        dd = os.path.join(base, d)
        if not os.path.isdir(dd):
            continue
        for a in sorted(os.listdir(dd)):
            if not a.endswith(".geojson") or "risco" not in a:
                continue
            for ft in feats(os.path.join(dd, a)):
                pr = limpa(ft["properties"])
                classe = (pr.get("nome") or "").strip().upper()
                m = re.search(r"\bH([1-6])\b", classe) or re.search(r"H([1-6])", a.upper())
                g = simplifica(ft["geometry"], 0.0004)
                if not g:
                    continue
                saida.append({"type": "Feature", "properties": {
                    "classe": "H" + m.group(1) if m else classe or None,
                    "chave": chave,
                }, "geometry": arredonda(g)})
    return saida

def lista_municipios_atingidos(base):
    """Grava a LISTA de municipios que a mancha atinge, com codigo IBGE.

    Por que lista e nao poligono: o KMZ traz os poligonos, mas em qualidade
    grosseira e com os nomes SEM ACENTO e em caixa inconsistente
    ("OURO PRETO" num arquivo, "Ouro Preto" noutro, "Pingo D'AGUA",
    "Marlieria"). O contorno bom, com nome e codigo certos, ja esta em
    mapa/base/mg-municipios.geojson, vindo do IBGE. Entao o KMZ serve so
    para dizer QUAIS municipios, e o IBGE desenha."""
    import unicodedata

    def chave(s):
        s = unicodedata.normalize("NFKD", s or "")
        s = "".join(c for c in s if not unicodedata.combining(c))
        return re.sub(r"[^A-Z]", "", s.upper())

    ibge = {}
    pb = os.path.join(SAIDA, "base", "mg-municipios.geojson")
    if os.path.exists(pb):
        for ft in json.load(open(pb, encoding="utf-8"))["features"]:
            pr = ft["properties"]
            if pr.get("nome"):
                ibge[chave(pr["nome"])] = (pr["cod"], pr["nome"])

    achados, sem_codigo = {}, []
    for ch, (d, rotulo, mun) in FONTES.items():
        # Singular num KMZ, plural noutro: "Municipio atingido" (Forquilhas,
        # Xingu), "Municipio Atingido" (Doutor), "Municipios Atingidos"
        # (Timbopeba). Tente as duas.
        dd = os.path.join(base, d)
        p = acha(dd, "municipio-atingido") or acha(dd, "municipios-atingidos")
        for ft in feats(p):
            nm = (limpa(ft["properties"]).get("nome") or "").strip()
            if not nm:
                continue
            k = chave(nm)
            if k in ibge:
                cod, nome = ibge[k]
                e = achados.setdefault(cod, {"cod": cod, "nome": nome,
                                             "barragens": []})
                if rotulo not in e["barragens"]:
                    e["barragens"].append(rotulo)
            elif nm not in sem_codigo:
                sem_codigo.append(nm)

    saida = {
        "fonte": "camada 'Municipio Atingido' dos KMZ dos PAEBM da Vale, "
                 "cruzada com a lista de municipios de MG do IBGE",
        "nota": "O nome e o codigo vem do IBGE. O KMZ diz apenas QUAIS. "
                "Desenhe com mapa/base/mg-municipios.geojson.",
        "total": len(achados),
        "municipios": sorted(achados.values(), key=lambda x: x["nome"]),
    }
    if sem_codigo:
        saida["sem_correspondencia_no_ibge"] = sorted(sem_codigo)
    pj = os.path.join(SAIDA, "municipios-atingidos.json")
    with open(pj, "w", encoding="utf-8") as fh:
        json.dump(saida, fh, ensure_ascii=False, indent=1)
    print(f"  {'municipios-atingidos.json':34s} {len(achados):5d} municipios"
          f"{'':15s}{os.path.getsize(pj)/1024:9.1f} KB")

# ---------------------------------------------------------------- principal

def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(SAIDA, exist_ok=True)
    print(f"lendo de {base}\ngravando em {SAIDA}\n")

    grava("mancha-inundacao.geojson", camada_mancha(base))
    grava("zas.geojson", camada_zona(base, "zas.geojson", "ZAS"))
    grava("zss.geojson", camada_zona(base, "zss.geojson", "ZSS"))
    grava("pontos-encontro.geojson", camada_pontos_encontro(base))
    grava("rotas-fuga.geojson", camada_rotas(base))
    grava("sirenes.geojson", camada_pontos(
        base, "sistema-de-alerta", "sirene",
        {"codigo": ("Nome", "nome", "NOME", "Name")}))
    grava("localidades.geojson", camada_pontos(
        base, "localidades", "localidade",
        {"nome": ("name", "nome", "Nome"),
         "classe": ("place",),
         "afetada": ("Afetada",),
         "osm_id": ("osm_id",)}))
    grava("publico-flutuante.geojson", camada_pontos(
        base, "flutuante", "publico-flutuante",
        {"nome": ("label", "EDIFICAÇ", "nome"),
         "localizacao": ("LOCALIZAÇ",)}))
    grava("pontos-sensiveis.geojson", camada_pontos(
        base, "pontos-sensiveis", "ponto-sensivel",
        {"nome": ("Nome", "nome", "name")}))
    grava("barramentos.geojson", camada_pontos(
        base, "barramento", "barramento",
        {"nome": ("Barragem", "nome", "Nome")}))
    grava("pontos-referencia.geojson", camada_pontos(
        base, "ponto-de-referencia", "ponto-referencia",
        {"codigo": ("nome", "Nome", "Name"),
         "tempo_chegada": ("TEMPO_CHEG", "Tempo", "TEMPO"),
         "profundidade": ("PROFUNDIDA", "Profundida"),
         "velocidade": ("VELOCIDADE", "Velocidade")}))
    grava("estruturas-zas.geojson", camada_estruturas(base))
    lista_municipios_atingidos(base)
    grava("risco-hidrodinamico.geojson", camada_risco_hidro(base, {
        "doutor": "geo_doutor-kmz-rh",
        "timbopeba": "geo_timbopeba-kmz-rh",
        "xingu": "geo_xingu-kmz-2",
    }))

main()
