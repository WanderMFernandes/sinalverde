#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setores de perigo a movimento de massa de Ouro Preto, do SGB-CPRM.

Fonte: "Cartas de perigo a movimentos gravitacionais de massa: Ouro Preto,
Minas Gerais", SGB-CPRM, levantamento 2021, publicacao 2022/2023.
RIGEO handle doc/23423. Dado publico.

O registro traz dois ZIP: produtos (564,8 MB, mapas em PDF) e SIG
(111,1 MB). Dentro do SIG, o que interessa e UM arquivo de 1,4 MB:
  SIG/Setores de perigo/kml/MG_OUROPRE_SP_CPRM.kml
Pegamos so ele, por HTTP Range, como fizemos com os PAEBM:
  python3 -I dados/scripts/zipdir.py <url>     -> indice
  python3 -I dados/scripts/zipget.py <url> ... -> o arquivo
111 MB viraram 283 KB de download.

Entrada: o KML ja convertido por dados/scripts/kml2geojson.py
Saida:   dados/mapa/perigo-deslizamento-ouro-preto.geojson

ARMADILHAS:

 1. Buscar "Ouro Preto" no RIGEO devolve primeiro OURO PRETO DO OESTE,
    em RONDONIA (handle doc/23824). Municipio errado, estado errado,
    2.000 km de distancia, e o registro abre normalmente. Confira o campo
    `uf` do dado, nao o titulo da busca.

 2. A classe vem com caixa inconsistente no MESMO arquivo: "Muito alto"
    em 41 setores e "Muito Alto" em 1. Normalize.

 3. `area_m2` vem como string com ponto decimal e 14 casas.
"""

import json, os, re, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, "mapa")

ORDEM = {"muito alto": 4, "alto": 3, "medio": 2, "baixo": 1}

def classe(s):
    """'Muito Alto' e 'Muito alto' -> 'Muito alto'. Devolve (rotulo, nivel)."""
    s = (s or "").strip()
    k = re.sub(r"[^a-z ]", "", s.lower().replace("é", "e"))
    nivel = ORDEM.get(k, 0)
    rotulo = {4: "Muito alto", 3: "Alto", 2: "Médio", 1: "Baixo"}.get(nivel, s)
    return rotulo, nivel

def main():
    origem = sys.argv[1]
    fs = json.load(open(origem, encoding="utf-8"))["features"]

    saida, fora = [], []
    for ft in fs:
        p = ft["properties"]
        if (p.get("uf") or "").strip().upper() != "MG":
            fora.append(p.get("municipio"))          # armadilha 1
            continue
        rot, niv = classe(p.get("classe"))
        try:
            area = round(float(p.get("area_m2", 0)))
        except (TypeError, ValueError):
            area = None
        saida.append({"type": "Feature", "properties": {
            "tipo": "perigo-movimento-de-massa",
            "processo": (p.get("processo") or "").strip() or None,
            "classe": rot,
            "nivel": niv,
            "area_m2": area,
            "municipio": "Ouro Preto",
            "setor": (p.get("cod_set") or "").strip() or None,
            "observacao": (p.get("obs") or "").strip() or None,
            "levantamento": (p.get("execucao") or "").strip() or None,
        }, "geometry": ft["geometry"]})

    if fora:
        print(f"  ATENCAO: {len(fora)} feicoes de outra UF descartadas: "
              f"{sorted(set(fora))}")

    fc = {"type": "FeatureCollection",
          "metadata": {
              "fonte": "SGB-CPRM, Cartas de perigo a movimentos gravitacionais "
                       "de massa: Ouro Preto, Minas Gerais",
              "rigeo": "https://rigeo.sgb.gov.br/handle/doc/23423",
              "arquivo": "SIG/Setores de perigo/kml/MG_OUROPRE_SP_CPRM.kml",
              "levantamento": "SGB-CPRM, 2021",
              "aviso": "Zoneamento de perigo. NAO e previsao: diz onde o "
                       "processo pode ocorrer, nao quando. Nao substitui "
                       "vistoria da Defesa Civil municipal.",
          },
          "features": saida}
    p = os.path.join(SAIDA, "perigo-deslizamento-ouro-preto.geojson")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(fc, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"  perigo-deslizamento-ouro-preto.geojson  {len(saida)} setores  "
          f"{os.path.getsize(p)/1024:.1f} KB")

    # resumo
    import collections
    por = collections.Counter(f["properties"]["classe"] for f in saida)
    proc = collections.Counter(f["properties"]["processo"] for f in saida)
    km2 = collections.defaultdict(float)
    for f in saida:
        if f["properties"]["area_m2"]:
            km2[f["properties"]["classe"]] += f["properties"]["area_m2"] / 1e6
    print("\n  classe        setores     area")
    for k in ("Muito alto", "Alto", "Médio", "Baixo"):
        if por.get(k):
            print(f"  {k:12s} {por[k]:7d}  {km2[k]:7.3f} km2")
    print("\n  processo:", dict(proc))

main()
