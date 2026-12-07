#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Baixa a base cartografica do mapa: contorno de Minas Gerais, dos 853
municipios do estado e, em alta qualidade, dos municipios do piloto.

Fonte: API de malhas territoriais do IBGE (servicodados.ibge.gov.br/api/v3).
Dado publico, sem chave, sem cadastro. CRS EPSG:4674 (SIRGAS 2000),
compativel com os KMZ dos PAEBM (que vem em WGS84; a diferenca entre os
dois e de centimetros, irrelevante para um mapa de cidade).

Somente biblioteca padrao. Rode com -I.

ARMADILHAS DA API (as quatro custaram tempo):

 1. O parametro chama-se `qualidade` e aceita APENAS "minima",
    "intermediaria" ou "maxima". Passar um numero (qualidade=4, como manda
    a documentacao antiga da v2) devolve HTTP 400 com um JSON de erro, e
    o arquivo gravado fica com 125 bytes de mensagem de erro em vez de
    GeoJSON. `curl` nao reclama: o -o grava o corpo do 400.

 2. Para um estado, `intrarregiao` aceita apenas "mesorregiao",
    "microrregiao" ou "municipio". NAO aceita "UF". Para ter so o contorno
    do estado, OMITA intrarregiao.

 3. O `formato` tem barra e sinal de mais: "application/vnd.geo+json".
    Em shell, mantenha entre aspas.

 4. As feicoes vem com UMA propriedade, `codarea` (o codigo IBGE de 7
    digitos). Nome de municipio NAO vem. Quem quiser nome cruza com
    /api/v1/localidades/municipios.

Codigos usados:
  31      Minas Gerais
  3146107 Ouro Preto
  3140001 Mariana
  3115359 Catas Altas

ATENCAO AO CODIGO. Errar aqui nao da erro em lugar nenhum: a API devolve
200 e um poligono valido, do municipio errado. Dois tropecos reais:

  - Catas Altas e 3115359. 3115409 e CATAS ALTAS DA NORUEGA, outro
    municipio, a 100 km dali, perto de Conselheiro Lafaiete.
  - Itabirito e 3131901, e esteve nesta lista enquanto o terceiro
    municipio do piloto era ele (a ZAS das Forquilhas entra em
    Itabirito). Quando o piloto passou a ser Catas Altas, ruas.py,
    anm_boletins.py, as fichas e o painel seguiram; ESTE arquivo nao. O
    resultado ficou meses no ar sem quebrar nada: o destaque verde dos
    "tres municipios do piloto" desenhava Itabirito, a oeste, enquanto
    todo o resto da tela falava de Catas Altas, ao norte. Nenhum teste
    pegou porque nenhum teste perguntava ONDE o poligono estava.

Confira sempre em /api/v1/localidades/municipios/<cod>.

Itabirito continua no projeto, em municipios-atingidos.json: ele esta na
mancha das Forquilhas. Estar na mancha e ser municipio do piloto sao
coisas diferentes, e esta lista e a segunda.
"""

import json, os, subprocess, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, "mapa", "base")
API = "https://servicodados.ibge.gov.br/api/v3/malhas"
FORMATO = "formato=application/vnd.geo+json"

PILOTO = {
    "3146107": "Ouro Preto",
    "3140001": "Mariana",
    "3115359": "Catas Altas",
}

def baixa(url):
    p = subprocess.run(["curl", "-sS", "--max-time", "120", url],
                       capture_output=True)
    if p.returncode != 0:
        raise SystemExit("curl: " + p.stderr.decode()[:300])
    d = json.loads(p.stdout)
    # Armadilha 1: o corpo de um 400 tambem e JSON. Detecte.
    if "statusCode" in d:
        raise SystemExit(f"IBGE recusou: {d.get('message')}\n  url: {url}")
    return d

def arredonda(fc, casas):
    def r(x):
        if isinstance(x, list):
            return [r(i) for i in x]
        return round(x, casas)
    for ft in fc["features"]:
        ft["geometry"]["coordinates"] = r(ft["geometry"]["coordinates"])
    return fc

def npontos(fc):
    def n(c):
        if c and isinstance(c[0], (int, float)):
            return 1
        return sum(n(i) for i in c)
    return sum(n(f["geometry"]["coordinates"]) for f in fc["features"])

def grava(nome, fc, extra=None):
    if extra:
        fc["metadata"] = extra
    p = os.path.join(SAIDA, nome)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(fc, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"  {nome:28s} {len(fc['features']):4d} feicoes "
          f"{npontos(fc):7d} pontos {os.path.getsize(p)/1024:8.1f} KB")

def nomes_municipios():
    """codarea -> nome. A malha nao traz nome; esta rota traz."""
    p = subprocess.run(
        ["curl", "-sS", "--max-time", "90",
         "https://servicodados.ibge.gov.br/api/v1/localidades/estados/31/municipios"],
        capture_output=True)
    if p.returncode != 0:
        return {}
    return {str(m["id"]): m["nome"] for m in json.loads(p.stdout)}

def main():
    os.makedirs(SAIDA, exist_ok=True)
    print(f"gravando em {SAIDA}\n")
    nomes = nomes_municipios()
    print(f"  (nomes de municipio: {len(nomes)} carregados)\n")

    # Contorno do estado. Armadilha 2: sem intrarregiao.
    mg = baixa(f"{API}/estados/31?{FORMATO}&qualidade=intermediaria")
    for ft in mg["features"]:
        ft["properties"] = {"uf": "MG", "nome": "Minas Gerais"}
    grava("mg-contorno.geojson", arredonda(mg, 4),
          {"fonte": "IBGE malhas v3, estados/31, qualidade intermediaria"})

    # Os 853 municipios, para as linhas de fundo do mapa do estado.
    mun = baixa(f"{API}/estados/31?{FORMATO}&qualidade=minima"
                f"&intrarregiao=municipio")
    for ft in mun["features"]:
        cod = str(ft["properties"].get("codarea", "")).strip()
        ft["properties"] = {"cod": cod, "nome": nomes.get(cod)}
    grava("mg-municipios.geojson", arredonda(mun, 3),
          {"fonte": "IBGE malhas v3, estados/31, intrarregiao=municipio, "
                    "qualidade minima",
           "nota": "3 casas decimais (~100 m): e linha de fundo, nao limite legal"})

    # Os municipios do piloto, em alta qualidade.
    piloto = {"type": "FeatureCollection", "features": []}
    for cod, nome in PILOTO.items():
        d = baixa(f"{API}/municipios/{cod}?{FORMATO}&qualidade=maxima")
        for ft in d["features"]:
            ft["properties"] = {"cod": cod, "nome": nome}
            piloto["features"].append(ft)
    grava("municipios-piloto.geojson", arredonda(piloto, 5),
          {"fonte": "IBGE malhas v3, municipios/{cod}, qualidade maxima",
           "municipios": PILOTO})

main()
