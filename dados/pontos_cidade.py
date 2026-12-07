#!/usr/bin/env python3
"""Pontos de orientacao de Ouro Preto: igrejas, UFOP, pracas, eixos.

POR QUE ISTO EXISTE
O mapa desenhava risco sobre um fundo vazio. Quem abria nao sabia onde
estava, e um mapa em que a pessoa nao se acha nao serve para emergencia
nenhuma -- "corra para o ponto de encontro" so e instrucao se a pessoa
souber de onde esta correndo.

POR QUE NOMINATIM E NAO OVERPASS
O jeito normal seria o Overpass (dump de area do OSM). Deste ambiente ele
esta morto: POST e GET, duas tentativas cada, todas `Connection reset by
peer`. O host esta liberado; o tunel e que cai. O Nominatim responde, e
devolve GEOMETRIA (`polygon_geojson=1`), nao so o ponto.

A LIMITACAO, DITA AQUI E NAO DESCOBERTA DEPOIS
O Nominatim devolve UM resultado por nome. Uma rua no OSM e partida em
varios trechos, entao as linhas aqui sao PEDACOS de rua, nao a rua inteira.
Serve para orientacao (a pessoa reconhece o eixo), nao serve para rotear.
Quem for usar isto para calcular caminho esta usando errado.

AS TRES PENEIRAS
Este geocodificador ja nos devolveu um heliponto em Belo Horizonte quando
pedimos "hospital, Ouro Preto". Entao todo resultado passa por:
  1. a coordenada cai dentro da caixa do municipio;
  2. a categoria do OSM bate com o que a gente pediu;
  3. cai a menos de N km de ONDE A COISA DEVERIA ESTAR.

A terceira peneira nasceu da primeira colheita e e a mais importante. O
municipio de Ouro Preto tem 1 245 km2 e 13 distritos, varios com igreja de
mesma invocacao e rua de mesmo nome. Sem ela, "Igreja de Nossa Senhora da
Conceicao" voltou a 8 km da sede e "Rua Sao Jose" voltou em Cachoeira do
Campo: categoria certa, caixa certa, lugar errado. Num mapa de orientacao
isso e pior que faltar -- a pessoa confia e vai para o lugar errado.

O que nao passa NAO entra, e fica listado como nao encontrado -- a mesma
regra da Barragem Agua Fria: a ausencia e conteudo, nao silencio.

    python3 -I dados/pontos_cidade.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "mapa", "pontos-cidade.json")

BASE = ("https://nominatim.openstreetmap.org/search"
        "?format=jsonv2&limit=3&polygon_geojson=1&countrycodes=br&q=")
# Sem identificacao de pessoa: o servico pede um User-Agent proprio, nao o
# e-mail de ninguem.
UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}

# Caixa generosa do municipio de Ouro Preto + Mariana, em graus.
CAIXA = (-43.95, -20.52, -43.30, -20.02)        # lon0, lat0, lon1, lat1

# Ancoras: de onde cada coisa tem de estar perto. Conferidas no mapa, nao
# chutadas -- a sede e a Praca Tiradentes, o Morro do Cruzeiro e o campus.
SEDE      = (-43.5035, -20.3856)
CRUZEIRO  = (-43.5088, -20.3965)
ANTONIO_P = (-43.4829, -20.3006)
ITACOLOMI = (-43.4668, -20.4406)

# (chave, consulta, tipo, categorias aceitas do OSM, (ancora, raio_km))
# As categorias sao a segunda peneira: uma igreja tem de voltar como lugar
# de culto, nao como um restaurante com o nome da santa. A ancora e a
# terceira: a coisa certa, no lugar certo.
ALVOS = [
    # --- a referencia de todo mundo
    ("tiradentes", "Praça Tiradentes, Ouro Preto, Minas Gerais", "praca",
     {"place", "highway", "leisure", "tourism"}, (SEDE, 1.5)),
    # --- igrejas: e por elas que a cidade se orienta ha 300 anos
    ("sao_francisco", "Igreja de São Francisco de Assis, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (SEDE, 2.0)),
    ("pilar", "Basílica de Nossa Senhora do Pilar, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (SEDE, 2.0)),
    ("carmo", "Igreja de Nossa Senhora do Carmo, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (SEDE, 2.0)),
    ("conceicao", "Igreja de Nossa Senhora da Conceição de Antônio Dias, Ouro Preto",
     "igreja", {"amenity", "tourism", "historic", "building"}, (SEDE, 2.0)),
    ("efigenia", "Igreja de Santa Efigênia, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (SEDE, 2.5)),
    ("merces", "Igreja de Nossa Senhora das Mercês e Perdões, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (SEDE, 2.5)),
    ("rosario", "Igreja de Nossa Senhora do Rosário dos Pretos, Ouro Preto",
     "igreja", {"amenity", "tourism", "historic", "building"}, (SEDE, 2.0)),
    # --- ensino: a UFOP e metade da populacao jovem da cidade
    ("ufop_cruzeiro", "Universidade Federal de Ouro Preto", "ensino",
     {"amenity", "building", "landuse"}, (CRUZEIRO, 2.5)),
    ("escola_minas", "Escola de Minas, Ouro Preto", "ensino",
     {"amenity", "building", "tourism", "historic"}, (SEDE, 2.5)),
    ("ifmg", "Instituto Federal Minas Gerais Campus Ouro Preto", "ensino",
     {"amenity", "building", "landuse"}, (SEDE, 3.0)),
    # --- servico: para onde a pessoa vai quando acontece
    ("rodoviaria", "Rodoviária de Ouro Preto", "servico",
     {"amenity", "building", "public_transport"}, (SEDE, 2.0)),
    ("santa_casa", "Santa Casa de Misericórdia de Ouro Preto", "servico",
     {"amenity", "building", "healthcare"}, (SEDE, 3.5)),
    ("mercado", "Mercado Municipal, Ouro Preto, Minas Gerais", "servico",
     {"amenity", "shop", "building"}, (SEDE, 2.0)),
    # --- turismo: quem chega de fora so conhece estes
    ("inconfidencia", "Museu da Inconfidência, Ouro Preto", "turismo",
     {"tourism", "amenity", "historic", "building"}, (SEDE, 1.5)),
    ("chico_rei", "Mina Chico Rei, Ouro Preto", "turismo",
     {"tourism", "historic", "amenity", "man_made"}, (SEDE, 2.5)),
    ("itacolomi", "Parque Estadual do Itacolomi", "turismo",
     {"leisure", "boundary", "natural", "tourism"}, (ITACOLOMI, 12.0)),
    # --- eixos: pedacos, nao ruas inteiras (ver cabecalho)
    ("r_bobadela", "Rua Conde de Bobadela, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 1.5)),
    ("r_sao_jose", "Rua São José, Centro, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 1.5)),
    ("r_padre_rolim", "Rua Padre Rolim, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 2.5)),
    ("r_xavier_veiga", "Rua Xavier da Veiga, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 2.0)),
    ("r_barao_camargos", "Rua Barão de Camargos, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 2.0)),
    ("r_getulio", "Rua Getúlio Vargas, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 2.0)),
    ("av_jk", "Avenida Juscelino Kubitschek, Ouro Preto", "eixo",
     {"highway"}, (SEDE, 3.5)),
    ("br356", "BR-356, Ouro Preto", "eixo", {"highway"}, (SEDE, 12.0)),
    # --- o distrito da tela que fecha a apresentacao
    ("ap_igreja", "Igreja Matriz Antônio Pereira, Ouro Preto", "igreja",
     {"amenity", "tourism", "historic", "building"}, (ANTONIO_P, 2.5)),
    ("ap_praca", "Praça de Antônio Pereira, Ouro Preto", "praca",
     {"place", "highway", "leisure", "tourism"}, (ANTONIO_P, 2.5)),
]



def pega(consulta):
    req = urllib.request.Request(BASE + urllib.parse.quote(consulta), headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read())


def dentro(lon, lat):
    return CAIXA[0] <= lon <= CAIXA[2] and CAIXA[1] <= lat <= CAIXA[3]


def km_entre(lon1, lat1, lon2, lat2):
    """Distancia plana, boa o bastante nesta escala: a 20 graus de latitude
    o erro de ignorar a curvatura em 10 km e de centimetros."""
    import math
    dx = (lon2 - lon1) * 111.320 * math.cos(math.radians(20.4))
    dy = (lat2 - lat1) * 110.57
    return math.sqrt(dx * dx + dy * dy)


# ----------------------------------------------------------------------
# O nome do mapa nao e o nome do cartorio
# ----------------------------------------------------------------------
# O OSM guarda "Igreja de Nossa Senhora do Rosario dos Pretos". Esse nome
# esta certo e fica guardado -- aparece quando a pessoa toca no ponto. Mas
# como RoTULO ele atropela os vizinhos: no centro historico sao oito igrejas
# num quadrado de 700 m, e duas legendas sobrepostas informam zero.
#
# A reducao e por REGRA, nao escolhida a dedo ponto a ponto, para que
# continue valendo quando a coleta rodar de novo com nomes novos. Siglas sao
# a unica excecao, e sao quatro, porque "UFOP" nao se deriva de nada.
SIGLAS = {
    "Universidade Federal de Ouro Preto": "UFOP",
    "Instituto Federal Minas Gerais Campus Ouro Preto": "IFMG",
    "Santa Casa de Misericórdia de Ouro Preto": "Santa Casa",
    "Rodoviária de Ouro Preto": "Rodoviária",
}
# Depois de encurtar, se ainda for longo, corta no primeiro conectivo que
# venha depois do miolo: "N. S. da Conceição de Antônio Dias" -> a invocação
# basta, que e como as pessoas chamam.
CONECTIVOS = (" de ", " dos ", " das ", " do ", " da ", " e ")
LIMITE = 20


def encurta(nome, tipo=None):
    """Nome de rotulo a partir do nome oficial. Determinístico.

    O tipo importa: numa igreja o que distingue vem na frente ("N. S. do
    Rosário dos Pretos" -> a invocação basta), numa rua vem no fim ("Rua
    Conde de Bobadela" -> cortar no "de" devolve "Rua Conde", que nao e
    lugar nenhum). Entao rua so perde o titulo, nunca o nome."""
    if nome in SIGLAS:
        return SIGLAS[nome]
    if tipo == "eixo":
        for titulo, abrev in (("Avenida ", "Av. "), ("Rodovia ", "Rod. ")):
            if nome.startswith(titulo):
                return abrev + nome[len(titulo):]
        return nome
    curto = nome
    for artigo in ("do", "da", "das", "dos"):
        alvo = f"Nossa Senhora {artigo} "
        if alvo in curto:
            curto = curto.replace(alvo, f"N. S. {artigo} ")
    for prefixo in ("Igreja de ", "Igreja ", "Basílica de ", "Capela de ",
                    "Parque Estadual do ", "Parque Estadual da "):
        if curto.startswith(prefixo):
            curto = ("Parque do " if "Parque" in prefixo else "") + \
                    curto[len(prefixo):]
            break
    if len(curto) > LIMITE:
        for c in CONECTIVOS:
            i = curto.find(c, 8)
            if i > 0:
                curto = curto[:i]
                break
    return curto


def reduz(geom, casas=5):
    """Arredonda coordenadas. 5 casas = ~1 m, que e fino demais para erro e
    grosso o bastante para o arquivo nao inchar."""
    if isinstance(geom, (int, float)):
        return round(geom, casas)
    return [reduz(x, casas) for x in geom]


def main():
    achados, perdidos = [], []
    for chave, consulta, tipo, categorias, (ancora, raio) in ALVOS:
        try:
            resultados = pega(consulta)
        except Exception as e:
            perdidos.append({"chave": chave, "consulta": consulta,
                             "porque": f"a consulta falhou: {type(e).__name__}"})
            print(f"  [rede ] {chave}")
            time.sleep(1.2)
            continue

        escolhido, recusas = None, []
        for d in resultados:
            lon, lat = float(d["lon"]), float(d["lat"])
            if not dentro(lon, lat):
                recusas.append("fora do município")
                continue
            if d.get("category") not in categorias:
                recusas.append(f"categoria {d.get('category')}")
                continue
            d_km = km_entre(ancora[0], ancora[1], lon, lat)
            if d_km > raio:
                recusas.append(f"a {d_km:.1f} km da âncora (limite {raio} km)")
                continue
            d["_km"] = d_km
            escolhido = d
            break

        if not escolhido:
            porque = ("o geocodificador não conhece este nome" if not resultados
                      else "nenhum resultado serviu: " + "; ".join(recusas[:3]))
            perdidos.append({"chave": chave, "consulta": consulta, "porque": porque})
            print(f"  [fora ] {chave}: {porque}")
            time.sleep(1.2)
            continue

        g = escolhido.get("geojson") or {}
        item = {
            "chave": chave,
            "nome": consulta.split(",")[0],
            "curto": encurta(consulta.split(",")[0], tipo),
            "tipo": tipo,
            "lon": round(float(escolhido["lon"]), 5),
            "lat": round(float(escolhido["lat"]), 5),
            "osm": f"{escolhido.get('category')}/{escolhido.get('type')}",
            "km_da_ancora": round(escolhido["_km"], 2),
        }
        # So guardamos linha. Poligono de predio, nesta escala, e um borrao de
        # 4 px -- o ponto diz a mesma coisa e pesa 2% do tamanho.
        if g.get("type") in ("LineString", "MultiLineString"):
            item["linha"] = reduz(g["coordinates"])
            item["linha_tipo"] = g["type"]
        achados.append(item)
        print(f"  [ok   ] {chave}: {item['lat']},{item['lon']}  {item['osm']}"
              f"  {item['km_da_ancora']}km"
              + ("  +linha" if "linha" in item else ""))
        time.sleep(1.2)

    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    saida = {
        "fonte": "OpenStreetMap via Nominatim",
        "licenca": "ODbL — © colaboradores do OpenStreetMap",
        "aviso": ("Um resultado por nome. As linhas são TRECHOS de rua, não a "
                  "rua inteira: servem para orientação, não para rotear. Cada "
                  "ponto passou por três peneiras: caixa do município, "
                  "categoria do OSM e distância de uma âncora conferida."),
        "pontos": achados,
        "nao_encontrados": perdidos,
    }
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=1)

    print(f"\n{len(achados)} pontos, {len(perdidos)} não encontrados")
    print(f"-> {SAIDA}")
    por_tipo = {}
    for a in achados:
        por_tipo[a["tipo"]] = por_tipo.get(a["tipo"], 0) + 1
    print("   por tipo:", ", ".join(f"{k}={v}" for k, v in sorted(por_tipo.items())))
    return 0


def so_curtos():
    """Re-deriva o campo `curto` do arquivo ja coletado, sem tocar na rede.
    Serve para quando a REGRA muda e os pontos nao: refazer a coleta inteira
    por causa de rotulo seria 24 pedidos a um servico publico por nada."""
    with open(SAIDA, encoding="utf-8") as f:
        d = json.load(f)
    for ponto in d["pontos"]:
        ponto["curto"] = encurta(ponto["nome"], ponto.get("tipo"))
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    for ponto in d["pontos"]:
        print(f"  {ponto['curto']:<22} <- {ponto['nome']}")
    print(f"\n{len(d['pontos'])} nomes curtos -> {SAIDA}")
    return 0


if __name__ == "__main__":
    if "--so-curtos" in sys.argv:
        sys.exit(so_curtos())
    sys.exit(main())
