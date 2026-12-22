#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/lugares_semente.py — os 20 primeiros lugares do banco, escolhidos
por regra e não por gosto.

O PROBLEMA QUE ISTO RESOLVE
---------------------------
O docs/42 deixou a pergunta aberta, com estas palavras: "Quais 20 lugares
semente? Mesmo 'mundial' precisa de uma lista para o Nível 2." Ela ficou
aberta porque a resposta fácil é ruim: alguém senta, pensa nos destinos de
que gosta, e escreve vinte nomes. Essa lista não se defende numa reunião,
não se audita, e não se refaz no ano que vem sem a mesma pessoa.

Aqui a lista sai de duas fontes oficiais que se cruzam, e o cruzamento é a
tese do produto inteiro:

  CHEGA GENTE?    Categorização dos Municípios Turísticos, Ministério do
                  Turismo -- demanda doméstica por município.
  HÁ O QUE DIZER? SNISB/ANA -- barragens de DANO POTENCIAL ALTO, que é a
                  classificação oficial de "se romper, atinge gente".

Nenhuma das duas sozinha serve, e as duas falham de maneiras opostas:

  só demanda   -> dá dezoito capitais. Prova que capital tem gente, não
                  que o produto tem razão de existir.
  só barragem  -> dá a fronteira do Rio Grande do Sul inteira. Uruguaiana
                  tem 84 barragens de dano alto e 67 mil visitantes/ano:
                  são açudes de arroz, e o turista não está lá.

O NÚMERO QUE JUSTIFICA O PRODUTO, e que saiu desta conta
--------------------------------------------------------
Dos 57 municípios de categoria A (o topo do turismo brasileiro), 25 têm
barragem de dano potencial alto dentro do próprio território. Belo
Horizonte tem treze. São Luís, doze. Nenhum aplicativo de viagem diz isso
a ninguém, e o dado está aberto desde sempre.

AS DUAS PORTAS
--------------
Porta 1 -- O CRUZAMENTO (16 lugares). Demanda doméstica >= 200.000 E
  >= 5 barragens de dano potencial alto. Ordem: número de barragens,
  desempate por demanda. TETO DE 3 POR UF, senão a lista vira um retrato
  do Rio Grande do Sul e de Minas, e "mundial" começa torto.

Porta 2 -- ONDE JÁ FOMOS (4 lugares). Mariana, Catas Altas, Recife e
  Capitólio não passam no corte de demanda (ou, no caso de Recife, não têm
  barragem nenhuma) -- e mesmo assim são os lugares de MAIOR cobertura do
  banco hoje, porque são os únicos com Nível 3: as 606 rotas, os pontos de
  encontro, as sirenes, a série do CEMIT. Deixá-los de fora seria escolher
  a regra contra o dado.

POR QUE OS CORTES SÃO ESSES, E NÃO OUTROS
-----------------------------------------
Foram medidos antes de escolhidos, e estão aqui para poderem ser mudados
com a conta na mão:

  demanda >= 200k, barr >= 5  ->  22 municípios em 13 UFs   <- escolhido
  demanda >= 200k, barr >= 3  ->  33 municípios em 17 UFs
  demanda >= 500k, barr >= 3  ->  11 municípios em 11 UFs
  demanda >= 150k, barr >= 6  ->  20 municípios em 11 UFs

O escolhido é o que dá cerca de vinte com a maior diversidade de estados
sem baixar a barra do risco. Os outros três estão escritos aqui para que a
próxima pessoa veja que houve escolha, e qual.

AS LICENÇAS, CONFERIDAS NA ORIGEM (marco 7 do docs/42)
------------------------------------------------------
Categorização do MTur: ODbL, declarada pelo próprio portal de dados
  abertos (license_id "odc-odbl"). Pela cláusula 4.5 c da ODbL, "Use of a
  Derivative Database internally within an organisation is not to the
  public" -- e é assim que ela é usada aqui: para ESCOLHER. O que sai no
  arquivo é a lista dos vinte e a categoria de cada um, atribuída; a
  tabela dos 3.285 municípios não é redistribuída.

SNISB/ANA: o portal NÃO declara licença, termos de uso nem aviso de
  direitos -- conferido em 22/12/2026 na home e no serviço ArcGIS, que
  devolve `copyrightText` vazio. Vale o mesmo precedente do CNES
  (docs/44 §4.6) e da lista de soro: é FATO_PUBLICADO. Dois motivos, e o
  segundo é mais forte que no caso do CNES:

    1. O próprio SNISB diz, na home: "O cidadão pode navegar livremente,
       fazer pesquisas, acompanhar a situação das barragens e realizar
       capacitações."
    2. O sistema existe POR LEI, e a lei o cria como público: "O Sistema
       Nacional de Informações sobre Segurança de Barragens (SNISB) é um
       dos principais instrumentos da Política Nacional de Segurança de
       Barragens (PNSB), instituída pela Lei nº 12.334/2010."

  A linha que não atravessamos é a mesma de sempre: não guardamos as 3.997
  barragens do país no repositório, não as redistribuímos e não as
  oferecemos como base. Sai daqui a CONTAGEM dos vinte municípios da
  lista, que é o que o SNISB publica para ser sabido.

USO
---
    # a categorização é arquivo de terceiro: baixe fora, passe o caminho
    curl -o /tmp/cat.csv -A "sinal-verde-mapa-de-risco/1.0" \\
      "https://dados.turismo.gov.br/dataset/bc4166b3-a1ae-4d00-9e1a-05e9c4e1068d/resource/07c4f97a-888f-4ab7-ad2e-d5f040d627a0/download/2017-categorizacao-v2.csv"

    python3 -I dados/lugares_semente.py --categorizacao /tmp/cat.csv
    python3 -I dados/lugares_semente.py --categorizacao /tmp/cat.csv --sem-rede

ARMADILHAS DESTA FONTE, aprendidas na marra
-------------------------------------------
1. O CSV é ISO-8859-1 com separador ";" e CRLF. Abrir como UTF-8 estoura,
   abrir com "," devolve uma coluna só.
2. O nome do município vem acentuado dos dois lados do cruzamento, e com
   acentuação inconsistente entre as fontes. Compare SEM acento e em caixa
   alta, nunca a string crua.
3. O SNISB grava a UF por extenso ("Minas Gerais"), a categorização grava
   a sigla ("MG"). Sem a tabela de conversão o cruzamento devolve ZERO sem
   dar erro.
4. Município homônimo em UF diferente existe (há "Bonito" em cinco
   estados). A chave do cruzamento é (nome, UF), nunca o nome sozinho.
5. A demanda vem como "3.327.794" -- ponto de milhar, não decimal.
"""

import argparse
import csv
import io
import json
import os
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

SAIDA = os.path.join(AQUI, "mapa", "lugares-semente.json")

UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}

SNISB = ("https://portal1.snirh.gov.br/server/rest/services"
         "/SNISB/Barragens_SNISB/MapServer/0/query")

# `featureType=settlement` e `limit=5` existem por uma razão medida: a
# busca livre devolve o POLÍGONO DO MUNICÍPIO, e o centróide dele não é a
# cidade. Em Ouro Preto a diferença é de 17 km e de algumas centenas de
# metros de altitude -- o bastante para o Nível 1 responder sobre o lugar
# errado. Com `settlement` vêm os dois, e o `place_rank` os separa:
#   rank 16  municipality  o município inteiro
#   rank 18  district      a cidade, que é onde a pessoa está
NOMINATIM = ("https://nominatim.openstreetmap.org/search"
             "?format=jsonv2&limit=5&countrycodes=br"
             "&featureType=settlement&q=")

# Os cortes. Ver a nota de cabeçalho: foram medidos antes de escolhidos.
DEMANDA_MINIMA = 200000
BARRAGENS_MINIMAS = 5
TETO_POR_UF = 3
VAGAS_PORTA_1 = 16

# A porta 2. Não é exceção à regra: é a outra metade dela. Estes quatro têm
# a cobertura mais funda do banco e nenhum passa no corte de demanda --
# Recife passaria, mas não tem barragem alguma, e o risco dele é outro.
JA_FOMOS = [
    ("Mariana", "MG", "3140001",
     "as 606 rotas de fuga, os pontos de encontro e o PAEBM de Germano"),
    ("Catas Altas", "MG", "3115359",
     "a ZAS da Barragem Santana e as fichas dos distritos"),
    ("Recife", "PE", "2611606",
     "a série do CEMIT de Boa Viagem e as 11 unidades do SUS do bairro"),
    ("Capitólio", "MG", "3112802",
     "o aviso do INMET no cânion e o manual de virada de tempo"),
]

# O SNISB grava por extenso; a categorização grava a sigla. Ver armadilha 3.
POR_EXTENSO = {
    "ACRE": "AC", "ALAGOAS": "AL", "AMAPA": "AP", "AMAZONAS": "AM",
    "BAHIA": "BA", "CEARA": "CE", "DISTRITO FEDERAL": "DF",
    "ESPIRITO SANTO": "ES", "GOIAS": "GO", "MARANHAO": "MA",
    "MATO GROSSO": "MT", "MATO GROSSO DO SUL": "MS", "MINAS GERAIS": "MG",
    "PARA": "PA", "PARAIBA": "PB", "PARANA": "PR", "PERNAMBUCO": "PE",
    "PIAUI": "PI", "RIO DE JANEIRO": "RJ", "RIO GRANDE DO NORTE": "RN",
    "RIO GRANDE DO SUL": "RS", "RONDONIA": "RO", "RORAIMA": "RR",
    "SANTA CATARINA": "SC", "SAO PAULO": "SP", "SERGIPE": "SE",
    "TOCANTINS": "TO",
}


def chave(s):
    """Nome comparável: sem acento, em caixa alta, espaços normalizados.

    Ver armadilha 2. "Poços de Caldas" e "POCOS DE CALDAS" são o mesmo
    município em duas fontes, e um `==` cru diz que não são.
    """
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = s.encode("ascii", "ignore").decode()
    return " ".join(s.upper().split())


def numero_br(s):
    """"3.327.794" -> 3327794.0. Ver armadilha 5."""
    try:
        return float(str(s or "0").replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def pega(url, tentativas=3, espera=2.0):
    """Uma leitura, com repetição. Falha de rede não pode virar lista curta
    em silêncio -- por isso levanta em vez de devolver vazio."""
    erro = None
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:                                 # noqa: BLE001
            erro = e
            if n + 1 < tentativas:
                time.sleep(espera * (n + 1))
    raise RuntimeError("não li %s: %s" % (url[:80], erro))


def barragens_de_dano_alto():
    """Todas as barragens de DANO POTENCIAL ALTO do país, por município.

    DANO POTENCIAL é a classificação oficial do que acontece SE romper --
    perda de vidas, dano ambiental, dano econômico. Não é probabilidade de
    romper (isso é CATEGORIA DE RISCO, outra coluna). "Alto" aqui quer
    dizer que há gente ou patrimônio abaixo, e é por isso que é esta a
    coluna que interessa a um aplicativo de viagem.
    """
    campos = ",".join([
        "BAR_NM_NOME", "ING_NM_MUNICIPIO", "DESCRICAOUF", "DANO_POTENCIAL",
        "CATEGORIA_RISCO", "BAR_DS_CLASSE", "POSSUI_PAE", "FASE_DE_VIDA",
        "USO_PRINCIPAL", "NM_EMPREENDEDOR",
    ])
    por_municipio, pagina, lidas = {}, 0, 0
    while True:
        url = SNISB + "?" + urllib.parse.urlencode({
            "where": "UPPER(DANO_POTENCIAL)='ALTO'",
            "outFields": campos, "returnGeometry": "false",
            "resultOffset": pagina * 1000, "resultRecordCount": 1000,
            "f": "json",
        })
        d = pega(url)
        if d.get("error"):
            raise RuntimeError("SNISB: %s" % d["error"].get("message"))
        feicoes = d.get("features", [])
        for f in feicoes:
            a = f["attributes"]
            k = (chave(a.get("ING_NM_MUNICIPIO")),
                 POR_EXTENSO.get(chave(a.get("DESCRICAOUF"))))
            por_municipio.setdefault(k, []).append(a)
        lidas += len(feicoes)
        # O ArcGIS devolve `exceededTransferLimit` enquanto houver mais. Não
        # dá para confiar só em "veio menos de 1000": a última página cheia
        # existe e pararia a leitura cedo demais.
        if not d.get("exceededTransferLimit") and len(feicoes) < 1000:
            break
        pagina += 1
        if pagina > 40:                       # cinto de segurança
            raise RuntimeError("SNISB paginou demais; veja o filtro")
        time.sleep(0.5)
    return por_municipio, lidas


def le_categorizacao(caminho):
    """O CSV do Ministério do Turismo. Ver armadilhas 1 e 5."""
    with io.open(caminho, encoding="latin-1", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    if not linhas:
        raise SystemExit("categorização vazia: %s" % caminho)

    # As colunas vêm acentuadas; achar pelo pedaço estável do nome evita
    # depender da acentuação exata do arquivo.
    cols = list(linhas[0])
    def col(*pedacos):
        for c in cols:
            k = chave(c)
            if all(p in k for p in pedacos):
                return c
        raise SystemExit("coluna %r não está em %s" % (pedacos, cols))

    c_mun = col("MUNICIPIO")
    c_cod = col("CODIGO", "MUNICIPIO")
    c_dem = col("DEMANDA", "DOMESTICA")
    c_cat = col("CLUSTER")
    return [{
        "nome": (x[c_mun] or "").strip(),
        "uf": (x["UF"] or "").strip(),
        "ibge": (x[c_cod] or "").strip(),
        "demanda": numero_br(x[c_dem]),
        "categoria": (x[c_cat] or "").strip(),
    } for x in linhas if (x[c_mun] or "").strip()]


def escolhe(municipios, barragens):
    """A regra, inteira, em vinte linhas. Ver as duas portas no cabeçalho."""
    passam = []
    for m in municipios:
        b = barragens.get((chave(m["nome"]), m["uf"]), [])
        if m["demanda"] >= DEMANDA_MINIMA and len(b) >= BARRAGENS_MINIMAS:
            passam.append(dict(m, barragens=len(b), _b=b))
    passam.sort(key=lambda m: (-m["barragens"], -m["demanda"]))

    porta1, por_uf, barrados = [], {}, []
    for m in passam:
        if por_uf.get(m["uf"], 0) >= TETO_POR_UF:
            barrados.append(m)
            continue
        if len(porta1) >= VAGAS_PORTA_1:
            barrados.append(m)
            continue
        por_uf[m["uf"]] = por_uf.get(m["uf"], 0) + 1
        porta1.append(m)

    por_ibge = {m["ibge"]: m for m in municipios}
    porta2 = []
    for nome, uf, ibge, porque in JA_FOMOS:
        if any(p["ibge"] == ibge for p in porta1):
            continue                     # Ouro Preto já entrou pela porta 1
        m = por_ibge.get(ibge, {"nome": nome, "uf": uf, "ibge": ibge,
                                "demanda": 0.0, "categoria": None})
        # A TRAVA QUE FALTAVA, E O ERRO QUE ELA PEGOU.
        #
        # A primeira versão desta lista trazia "Carmo da Cachoeira" no lugar
        # de Capitólio, e ninguém teria notado: o código 3113909 existe, abre
        # um município de verdade, e o dicionário devolveu a linha dele sem
        # reclamar. É a armadilha 4 do cabeçalho -- a mesma que eu escrevi --
        # acontecendo três telas abaixo de onde está escrita.
        #
        # Agora o código tem de concordar com o nome. Se um dia o IBGE mudar
        # um código, isto estoura aqui, na hora, em vez de publicar outro
        # município com a nossa cara.
        if chave(m["nome"]) != chave(nome):
            raise SystemExit(
                "o código %s é de %r, não de %r -- confira em "
                "servicodados.ibge.gov.br/api/v1/localidades/municipios/%s"
                % (ibge, m["nome"], nome, ibge))
        b = barragens.get((chave(nome), uf), [])
        porta2.append(dict(m, barragens=len(b), _b=b, nivel_3=porque))
    return porta1, porta2, passam, barrados


def geocodifica(nome, uf):
    """A coordenada do lugar, pelo Nominatim, com o seu próprio diagnóstico.

    Serve para o Nível 1 (altitude, clima, sismo) saber onde procurar, não
    para desenhar mapa: a coordenada fina vem depois, quando o lugar virar
    ficha. Por isso o que sai daqui carrega `tipo` -- "a cidade" ou "o
    município inteiro" --, e a tela nunca precisa adivinhar qual dos dois
    recebeu.

    O Nominatim devolve 629 quando está limitando o tráfego, e devolve com
    frequência. `pega` repete; a espera entre chamadas é de quem chama.
    """
    d = pega(NOMINATIM + urllib.parse.quote("%s, %s, Brasil" % (nome, uf)))
    if not d:
        return None
    # O mais específico ganha: rank 18 (a cidade) sobre rank 16 (o município).
    melhor = max(d, key=lambda x: x.get("place_rank") or 0)
    return {"lon": round(float(melhor["lon"]), 5),
            "lat": round(float(melhor["lat"]), 5),
            "osm": "%s/%s" % (melhor.get("osm_type"), melhor.get("osm_id")),
            "place_rank": melhor.get("place_rank"),
            "tipo": ("a cidade" if (melhor.get("place_rank") or 0) >= 17
                     else "o município inteiro, não a cidade")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--categorizacao", required=True,
                    help="o CSV 2017/2018 do MTur, já baixado")
    ap.add_argument("--sem-rede", action="store_true",
                    help="não geocodifica; usa o que já está no arquivo")
    ap.add_argument("--saida", default=SAIDA)
    ap.add_argument("--lido", default="2026-12-22")
    a = ap.parse_args(argv)

    municipios = le_categorizacao(a.categorizacao)
    print("categorização: %d municípios" % len(municipios), file=sys.stderr)

    barragens, total_dpa = barragens_de_dano_alto()
    print("SNISB: %d barragens de dano potencial alto, em %d municípios"
          % (total_dpa, len(barragens)), file=sys.stderr)

    porta1, porta2, passam, barrados = escolhe(municipios, barragens)

    # O número que vende o produto, e que não é opinião nenhuma.
    cat_a = [m for m in municipios if m["categoria"] == "A"]
    cat_a_com = [m for m in cat_a
                 if barragens.get((chave(m["nome"]), m["uf"]))]

    antes = {}
    if a.sem_rede and os.path.exists(a.saida):
        with io.open(a.saida, encoding="utf-8") as f:
            antes = {l["ibge"]: l.get("ponto") for l in json.load(f)["lugares"]}

    lugares = []
    for porta, itens in (("cruzamento", porta1), ("ja_fomos", porta2)):
        for m in itens:
            ponto = antes.get(m["ibge"])
            if ponto is None and not a.sem_rede:
                ponto = geocodifica(m["nome"], m["uf"])
                time.sleep(3.0)          # a política de uso do Nominatim
            classes = {}
            for b in m["_b"]:
                c = (b.get("BAR_DS_CLASSE") or "não declarada").strip()
                classes[c] = classes.get(c, 0) + 1
            com_pae = sum(1 for b in m["_b"]
                          if (b.get("POSSUI_PAE") or "").strip().upper() == "SIM")
            lugares.append({
                "nome": m["nome"], "uf": m["uf"], "ibge": m["ibge"],
                "porta": porta,
                "categoria_mtur": m.get("categoria"),
                "demanda_domestica": int(m["demanda"]) or None,
                "barragens_dano_alto": m["barragens"],
                "barragens_por_classe": classes,
                "barragens_com_pae_declarado": com_pae,
                "ponto": ponto,
                "nivel_3": m.get("nivel_3"),
            })

    doc = {
        "tipo": "lugares-semente",
        "quantos": len(lugares),
        "lido_em": a.lido,
        "regra": {
            "porta_1_cruzamento": (
                "no Mapa do Turismo com demanda doméstica >= %d E >= %d "
                "barragens de dano potencial alto no SNISB; ordena por "
                "barragens, teto de %d por UF, %d vagas"
                % (DEMANDA_MINIMA, BARRAGENS_MINIMAS, TETO_POR_UF,
                   VAGAS_PORTA_1)),
            "porta_2_ja_fomos": (
                "os lugares com Nível 3 nosso, que não passam no corte de "
                "demanda e ficariam de fora de uma regra só de número"),
            "cortes_considerados": {
                "demanda>=200000 e barragens>=5": "22 municípios, 13 UFs — escolhido",
                "demanda>=200000 e barragens>=3": "33 municípios, 17 UFs",
                "demanda>=500000 e barragens>=3": "11 municípios, 11 UFs",
                "demanda>=150000 e barragens>=6": "20 municípios, 11 UFs",
            },
        },
        "o_que_a_conta_mostrou": {
            "categoria_a_no_mtur": len(cat_a),
            "categoria_a_com_barragem_de_dano_alto": len(cat_a_com),
            "frase": ("%d dos %d municípios de maior fluxo turístico do "
                      "Brasil têm barragem de dano potencial alto dentro "
                      "do próprio território."
                      % (len(cat_a_com), len(cat_a))),
            "barragens_de_dano_alto_no_pais": total_dpa,
            "municipios_do_pais_com_pelo_menos_uma": len(barragens),
            "passaram_no_corte": len(passam),
            "cortados_pelo_teto_por_uf": [
                {"nome": m["nome"], "uf": m["uf"],
                 "barragens_dano_alto": m["barragens"]} for m in barrados],
        },
        "fontes": [
            {"nome": "Ministério do Turismo — Categorização dos Municípios "
                     "Turísticos",
             "url": "https://dados.turismo.gov.br/dataset/categorizacao",
             "recorte": "2017/2018, o CSV mais recente publicado em dado "
                        "aberto; o de 2019 existe só em XLS binário",
             "licenca": "ODbL (odc-odbl), declarada pelo portal",
             "uso": "critério de seleção; a tabela dos 3.285 municípios não "
                    "é redistribuída (ODbL 4.5 c, uso interno)"},
            {"nome": "SNISB — Sistema Nacional de Informações sobre "
                     "Segurança de Barragens, ANA",
             "url": "https://www.snisb.gov.br/",
             "licenca": "FATO_PUBLICADO",
             "porque": "o portal não declara licença nem termos; o sistema "
                       "é instituído pela Lei nº 12.334/2010 e o próprio "
                       "SNISB diz que \"O cidadão pode navegar livremente, "
                       "fazer pesquisas, acompanhar a situação das "
                       "barragens\"",
             "uso": "sai a contagem por município dos lugares da lista, não "
                    "as 3.997 fichas do país"},
            {"nome": "OpenStreetMap via Nominatim",
             "url": "https://nominatim.openstreetmap.org/",
             "licenca": "ODbL — © colaboradores do OpenStreetMap",
             "uso": "a coordenada aproximada da sede"},
        ],
        "aviso": ("A demanda doméstica é de 2017/2018: é o dado mais novo "
                  "que o Ministério do Turismo publicou em formato aberto. "
                  "A ordem dos destinos muda devagar, mas a lista deve ser "
                  "refeita quando sair categorização nova."),
        "lacuna": ("A regra mede risco por BARRAGEM, porque é o único risco "
                   "com cadastro nacional, por município, com classificação "
                   "oficial de dano. Deslizamento tem carta do SGB só em "
                   "parte dos municípios; mar, trilha e doença não têm "
                   "cadastro equivalente. Um destino de praia entra por "
                   "fluxo, não por risco medido — e isso é lacuna da regra, "
                   "não do lugar."),
        "lugares": lugares,
    }

    os.makedirs(os.path.dirname(a.saida), exist_ok=True)
    with io.open(a.saida, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")

    print("\n-> %s" % a.saida)
    print("   %s" % doc["o_que_a_conta_mostrou"]["frase"])
    print()
    print("   %-24s %-3s %-4s %5s %10s  %s"
          % ("LUGAR", "UF", "CAT", "BARR", "DEMANDA", "PORTA"))
    for l in lugares:
        print("   %-24s %-3s %-4s %5d %10s  %s"
              % (l["nome"], l["uf"], l["categoria_mtur"] or "—",
                 l["barragens_dano_alto"],
                 format(l["demanda_domestica"] or 0, ",d").replace(",", "."),
                 l["porta"]))
    sem_ponto = [l["nome"] for l in lugares if not l["ponto"]]
    if sem_ponto:
        print("\n   sem coordenada: %s" % ", ".join(sem_ponto))
    grosso = [l["nome"] for l in lugares
              if l["ponto"] and (l["ponto"].get("place_rank") or 0) < 17]
    if grosso:
        print("   ponto do município, não da cidade: %s" % ", ".join(grosso))
    return 0


if __name__ == "__main__":
    sys.exit(main())
