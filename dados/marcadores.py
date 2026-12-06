#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A espinha do mapa: um marcador por estrutura, juntando as tres fontes.

POR QUE ISSO E UM ARQUIVO SEPARADO
----------------------------------
Cada barragem aparece em tres lugares, com chave diferente em cada um:

  SNISB  -> nome, municipio, CRI, DPA, altura, volume, coordenada
  ANM    -> nivel de emergencia (mensal) e status de DCE (semestral)
  KMZ    -> a geometria (mancha, ZAS, rota, ponto de encontro, sirene)

Juntar isso na tela, em JavaScript, seria juntar na hora em que o usuario
espera o mapa. Juntar aqui, uma vez, deixa o site burro e rapido.

A ARMADILHA DO JOIN, QUE E A RAZAO DE EXISTIR O CAMPO `chave_geo`
-----------------------------------------------------------------
Nao existe um PAEBM por barragem. Existe um PAEBM por COMPLEXO.

As Forquilhas I, II, III, IV, V, Grupo, Prata, Mata Porcos e o Dique de Pedra
dividem UM PAEBM, com UMA mancha e UMA ZAS. A ANM, por outro lado, publica
nivel de emergencia e DCE por estrutura individual: a Forquilha I esta em
NE-1 e a Forquilha II em NE-2, no mesmo complexo, na mesma mancha.

Logo: 1 geometria <- N estruturas. Quem assume 1-para-1 desenha a mesma
mancha N vezes por cima de si mesma (e acha que esta tudo certo, porque o
mapa fica igual) ou atribui a uma estrutura a ZAS da vizinha.

Aqui, `chave_geo` aponta para a geometria compartilhada e `escopo` diz se a
estrutura e uma das seis do piloto. A tela mostra o complexo uma vez e lista
o status de cada estrutura dentro dele.

A Agua Fria e o caso contrario: tem estrutura e tem status, e `chave_geo` e
nula, porque nao existe geometria publica. Esse nulo nao e dado faltando por
descuido: e a tela 4.
"""

import json
import os
import unicodedata

RAIZ = os.path.dirname(os.path.abspath(__file__))

# escopo: "piloto"   = uma das seis que o time definiu
#         "contexto" = entra no mapa por carregar ZAS de gente (doc 34)
ESTRUTURAS = [
    # (nome no SNISB, chave_geo, escopo, complexo)
    ("Forquilha I",  "forquilhas",        "piloto",   "Complexo Forquilhas"),
    ("Forquilha II", "forquilhas",        "piloto",   "Complexo Forquilhas"),
    ("Forquilha III", "forquilhas",       "piloto",   "Complexo Forquilhas"),
    ("Água Fria",    None,                "piloto",   None),
    ("Xingu",        "xingu",             "piloto",   None),
    ("Dicão Leste",  "dicao-leste",       "piloto",   None),
    ("Doutor",       "doutor",            "contexto", None),
    ("Timbopeba",    "timbopeba",         "contexto", None),
    ("Forquilha IV", "forquilhas",        "contexto", "Complexo Forquilhas"),
]


def chave(nome):
    """Normaliza nome para join: sem acento, sem caixa, sem espaco duplo.

    A armadilha: o SNISB escreve "Dicao Leste" com til e o nosso JSON
    escreveu sem. Tratar caso por caso ("Agua" -> "Água") faz o bug voltar
    no proximo nome acentuado. Normalizar resolve a classe inteira.
    """
    n = unicodedata.normalize("NFKD", nome or "")
    n = "".join(c for c in n if not unicodedata.combining(c))
    return " ".join(n.lower().split())


def principal():
    with open(os.path.join(RAIZ, "barragens-op-mariana.json"),
              encoding="utf-8") as f:
        snisb = {chave(b["BAR_NM_NOME"]): b for b in json.load(f)}

    with open(os.path.join(RAIZ, "mapa", "anm-estabilidade.json"),
              encoding="utf-8") as f:
        anm_doc = json.load(f)
    dce = {chave(b["nome"]): b for b in anm_doc["barragens"]}

    # O nivel de emergencia vem do BOLETIM, nao do arquivo curado: o boletim
    # e a fonte primaria e tem a edicao mais recente, com data de referencia.
    with open(os.path.join(RAIZ, "mapa", "anm-boletins.json"),
              encoding="utf-8") as f:
        bol = json.load(f)
    ultima = bol["edicoes"][-1]
    data_ref = ultima["data_referencia"]
    nivel = {chave(b["barragem"]): b["nivel"] for b in ultima["barragens"]}

    saida = []
    for nome, chave_geo, escopo, complexo in ESTRUTURAS:
        s = snisb.get(chave(nome))
        if not s:
            raise SystemExit("nao achei no SNISB: %s" % nome)
        a = dce.get(chave(nome), {})
        # O boletim lista SO as barragens em alerta ou emergencia. Nao estar
        # nele quer dizer "sem emergencia" — e isso fica registrado como
        # leitura por ausencia, nao como declaracao positiva da ANM.
        n = nivel.get(chave(nome))
        por_ausencia = n is None
        if n and chave(n) == "sem emergencia":
            n = "Sem emergência"
        saida.append({
            "nome": nome,
            "chave_geo": chave_geo,
            "escopo": escopo,
            "complexo": complexo,
            "municipio": s["ING_NM_MUNICIPIO"].title(),
            "empreendedor": s["NM_EMPREENDEDOR"],
            "lon": round(s["lon"], 5),
            "lat": round(s["lat"], 5),
            "cri": s["CATEGORIA_RISCO"],
            "dpa": s["DANO_POTENCIAL"],
            "possui_pae": s["POSSUI_PAE"],
            "altura_m": s["BAR_NU_ALT_MAX_BASE_FUNDACAO"],
            "volume_hm3": round(float(s["BAR_NU_CAP_TOTAL_RESERV"]), 3),
            "fase": s["FASE_DE_VIDA"],
            # da ANM, com a data que e obrigatoria junto
            "nivel_emergencia": n or "Sem emergência",
            "nivel_por_ausencia_da_lista": por_ausencia,
            "nivel_data": data_ref,
            "nivel_fonte": "ANM, Boletim Mensal %s" % ultima["boletim"],
            "dce_set2026": a.get("status_dce_set2026"),
            "sem_estabilidade_declarada": a.get("sem_estabilidade_declarada"),
            "metodo_construtivo": a.get("metodo_construtivo"),
            # Definicao operacional, e e a que importa para o produto:
            # "conseguimos obter a geometria oficial em fonte publica".
            # Derivar de chave_geo em vez de ler do arquivo curado evita o
            # erro que isso ja cometeu: Doutor e Timbopeba vinham como
            # "PAEBM nao publico" por nao estarem na lista `barragens` do
            # anm-estabilidade.json, quando na verdade a Vale publica os dois
            # e a geometria deles esta no repositorio. Afirmar na tela que o
            # plano de uma empresa nao e publico, sendo falso, e exatamente o
            # tipo de erro que o doc 30 proibe.
            "paebm_publico": chave_geo is not None,
        })

    # Checagens que impedem o mapa de mentir sem avisar.
    for m in saida:
        if m["chave_geo"] is None:
            assert m["paebm_publico"] is False, \
                "%s sem geometria mas marcada como PAEBM publico" % m["nome"]
        else:
            # A que faltava, e a mais perigosa das duas: dizer que o plano
            # nao e publico quando nos mesmos baixamos a geometria dele.
            assert m["paebm_publico"] is True, \
                "%s tem geometria mas marcada como sem PAEBM publico" % m["nome"]
            d = dce.get(chave(m["nome"]), {})
            if d.get("paebm_publico") is not None:
                assert d["paebm_publico"] == m["paebm_publico"], \
                    "conflito de paebm_publico em %s" % m["nome"]
        assert m["nivel_emergencia"], m["nome"]
        # Um nivel de alerta/emergencia NUNCA pode vir por ausencia: se a
        # barragem nao esta na lista, o unico valor possivel e sem emergencia.
        if m["nivel_por_ausencia_da_lista"]:
            assert m["nivel_emergencia"] == "Sem emergência", m["nome"]

    complexos = {}
    for m in saida:
        if m["chave_geo"]:
            complexos.setdefault(m["chave_geo"], []).append(m["nome"])

    doc = {
        "_sobre": ("Um marcador por estrutura. `chave_geo` aponta para a "
                   "geometria compartilhada do complexo: varias estruturas "
                   "podem apontar para a mesma. `chave_geo` nula significa "
                   "que nao existe geometria publica."),
        "_fontes": ["SNISB (coordenada, CRI, DPA, altura, volume)",
                    "ANM Boletim Mensal nov/2026, ref. 02/12/2026 (nivel)",
                    "ANM Campanha DCE 2o/2026 (estabilidade)",
                    "KMZ dos PAEBM (geometria)"],
        "estruturas_por_geometria": complexos,
        "estruturas": saida,
    }
    destino = os.path.join(RAIZ, "mapa", "barragens-marcadores.json")
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)

    print("%-14s %-9s %-11s %-7s %-6s %-8s %-14s %s" % (
        "nome", "escopo", "municipio", "nivel", "CRI", "DCE", "geometria", "PAEBM"))
    for m in saida:
        print("%-14s %-9s %-11s %-7s %-6s %-8s %-14s %s" % (
            m["nome"], m["escopo"], m["municipio"][:11],
            m["nivel_emergencia"] or "-", m["cri"],
            (m["dce_set2026"] or "-")[:8], m["chave_geo"] or "AUSENTE",
            "sim" if m["paebm_publico"] else "NAO"))
    print()
    for k, v in sorted(complexos.items()):
        print("  %-16s <- %s" % (k, ", ".join(v)))
    print("\n-> %s" % destino)


if __name__ == "__main__":
    principal()
