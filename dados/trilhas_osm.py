#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Coleta as trilhas do Parque Estadual do Itacolomi no OpenStreetMap.

Por que um arquivo separado e nao mais uma camada do empacota_site: a
trilha nao entra no mapa do site -- ela existe para a maquete, para a tela
12, e para a conta de subida que a tela 14 vai precisar. Guardar o geojson
no repositorio deixa o desenho reproduzivel sem depender de o Overpass
estar de pe no dia.

LIMITE QUE A TELA TEM DE DIZER: isto e o que o OpenStreetMap tem, nao o
que o parque publica. Trilha mapeada por colaborador pode estar
desatualizada, pode estar fechada, e pode faltar. Nenhuma tela da maquete
apresenta este tracado como trilha oficial do parque.

Uso:
    python3 -I dados/trilhas_osm.py
"""

import io
import json
import os
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from relatorio import pega_json, OVERPASS  # noqa: E402

DESTINO = os.path.join(AQUI, "mapa", "trilhas-itacolomi.geojson")

# caixa do parque, com folga para pegar os acessos
SUL, OESTE, NORTE, LESTE = -20.4750, -43.5150, -20.4000, -43.4200


def _cx(sul, oeste, norte, leste):
    """Caixa formatada com 4 casas.

    Sem o arredondamento, `-20.4750 - 0.015` vira `-20.490000000000002` na
    consulta, e o Overpass devolve pagina de erro em HTML em vez de JSON --
    o que aparece aqui como JSONDecodeError, que nao diz nada sobre a causa.
    """
    return "%.4f,%.4f,%.4f,%.4f" % (sul, oeste, norte, leste)


CAIXA = _cx(SUL, OESTE, NORTE, LESTE)
CAIXA_FOLGA = _cx(SUL - .015, OESTE - .015, NORTE + .01, LESTE + .01)

CONSULTA = (
    "[out:json][timeout:90];("
    f'way["highway"~"^(path|footway|track|bridleway|steps)$"]({SUL},{OESTE},{NORTE},{LESTE});'
    f'way["leisure"="nature_reserve"]({SUL - .015},{OESTE - .015},{NORTE + .01},{LESTE + .01});'
    f'node["natural"="peak"]({SUL},{OESTE},{NORTE},{LESTE});'
    f'node["amenity"~"^(drinking_water|ranger_station|shelter|toilets)$"]({SUL},{OESTE},{NORTE},{LESTE});'
    f'node["tourism"~"^(information|viewpoint)$"]({SUL},{OESTE},{NORTE},{LESTE});'
    ");out body geom;"
)


def coleta():
    """Tenta os espelhos do Overpass, na ordem, e devolve o JSON cru.

    Os espelhos caem com frequencia, e caem de formas diferentes: um
    derruba o tunel no meio da troca, outro devolve pagina de erro em HTML
    dizendo que a propria base dele sumiu ("open64: 2 No such file or
    directory /opt/osm/db/"). Nos dois casos o json.load estoura com
    JSONDecodeError, que nao conta nada -- entao a mensagem de erro aqui
    mostra o que o servidor de fato respondeu.
    """
    ultimo = None
    for base in OVERPASS:
        try:
            return pega_json(base + "?data=" + urllib.parse.quote(CONSULTA),
                             tentativas=2, timeout=150)
        except Exception as e:                                 # noqa: BLE001
            print("  falhou %s: %s %s"
                  % (base, type(e).__name__, str(e)[:90]), file=sys.stderr)
            ultimo = e
    raise ultimo


def para_geojson(bruto):
    feicoes = []
    for el in bruto.get("elements", []):
        t = el.get("tags") or {}
        if el["type"] == "node":
            geom = {"type": "Point", "coordinates": [el["lon"], el["lat"]]}
        elif el.get("geometry"):
            pts = [[p["lon"], p["lat"]] for p in el["geometry"]]
            if len(pts) < 2:
                continue
            fechado = pts[0] == pts[-1] and len(pts) > 3
            geom = ({"type": "Polygon", "coordinates": [pts]} if fechado
                    else {"type": "LineString", "coordinates": pts})
        else:
            continue
        feicoes.append({
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "osm": "%s/%s" % (el["type"], el["id"]),
                "nome": t.get("name"),
                "highway": t.get("highway"),
                "leisure": t.get("leisure"),
                "natural": t.get("natural"),
                "amenity": t.get("amenity"),
                "tourism": t.get("tourism"),
                "sac_scale": t.get("sac_scale"),
                "trail_visibility": t.get("trail_visibility"),
                "surface": t.get("surface"),
                "ele": t.get("ele"),
            },
        })
    return {
        "type": "FeatureCollection",
        "fonte": "OpenStreetMap, Overpass API",
        "licenca": "ODbL — © colaboradores do OpenStreetMap",
        "aviso": ("Tracado colaborativo do OpenStreetMap, nao a trilha "
                  "oficial publicada pelo Parque Estadual do Itacolomi. "
                  "Pode estar desatualizado, fechado, ou faltar."),
        "features": feicoes,
    }


def main():
    # `--de` aceita uma resposta crua ja salva. Serve quando os espelhos
    # estao fora do ar e a resposta boa ja foi obtida antes: o dado continua
    # sendo o do Overpass, so nao foi buscado agora.
    bruto = None
    if len(sys.argv) > 2 and sys.argv[1] == "--de":
        print("lendo resposta salva: " + sys.argv[2], file=sys.stderr)
        bruto = json.load(io.open(sys.argv[2], encoding="utf-8"))
    else:
        print("consultando o Overpass...", file=sys.stderr)
        bruto = coleta()
    g = para_geojson(bruto)
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    io.open(DESTINO, "w", encoding="utf-8").write(
        json.dumps(g, ensure_ascii=False, separators=(",", ":")))
    nomeadas = sorted({f["properties"]["nome"] for f in g["features"]
                       if f["properties"]["nome"]})
    print("%d feicoes, %d com nome (%d KB)"
          % (len(g["features"]), len(nomeadas),
             os.path.getsize(DESTINO) // 1024), file=sys.stderr)
    for n in nomeadas:
        print("   ·", n, file=sys.stderr)


if __name__ == "__main__":
    main()
