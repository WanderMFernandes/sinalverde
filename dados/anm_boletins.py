#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Serie historica dos Boletins Mensais de Barragens de Mineracao da ANM,
restrita aos municipios do piloto (Ouro Preto, Mariana, Catas Altas).

POR QUE ISSO EXISTE
-------------------
O nivel de emergencia de uma barragem MUDA DE MES PARA MES. Entre junho e
dezembro de 2026, na nossa area:

  - Forquilha I saiu de Emergencia 2 para Emergencia 1 (boletim de agosto)
  - Dique Santa Cruz saiu de Emergencia 1 para "sem emergencia" (setembro)
  - Forquilha IV saiu de Alerta para "sem emergencia" (novembro)

Nenhum folheto impresso, nenhum PDF de PAEBM e nenhuma placa na estrada
acompanha isso. E exatamente o argumento do Sinal Verde: o dado existe,
e publico, e mensal, e ninguem entrega ele pronto para a pessoa que mora
ou passa ali. Esta e a camada "viva" do app.

ARMADILHAS DESTA FONTE (todas encontradas na pratica)
-----------------------------------------------------
1. O PDF nao tem texto extraivel por leitura simples de stream: os content
   streams vem FlateDecode. Precisa de `pdftotext -layout`. Um agente que
   so "le o PDF" devolve lixo binario e conclui, errado, que a barragem
   nao esta citada.

2. O nome do empreendedor QUEBRA EM DUAS OU TRES LINHAS quando e comprido.
   "Topazio Imperial Mineração Comercio e Industria Ltda" fica na linha
   ANTERIOR e na SEGUINTE a linha da barragem. Um parser linha-a-linha
   ingenuo atribui empreendedor vazio a Agua Fria.

3. A data de referencia NAO e o mes do nome do arquivo. O boletim
   "novembro-2026" tem data de referencia 02/12/2026. Usar o nome do
   arquivo como data erra o mes inteiro.

4. O boletim NAO traz PAEBM nem atestado de estabilidade (DCE). So traz
   CRI, DPA e nivel de alerta/emergencia. Qualquer afirmacao sobre
   estabilidade nao atestada ou embargo vem de OUTRA fonte e precisa ser
   marcada como tal.

5. As tabelas mudam de numero entre edicoes (a Tabela 2 de junho e a
   Tabela 1 de novembro). Nunca indexar por numero de tabela: indexar
   pelo texto do nivel, que e estavel.

USO
---
    python3 -I dados/anm_boletins.py <dir-com-os-txt>

Espera arquivos <qualquer>-<mes>.txt gerados por:
    pdftotext -layout boletim-mensal-<mes>-2026.pdf t-<mes>.txt
"""

import json
import os
import re
import sys

MUNICIPIOS = ("OURO PRETO", "MARIANA", "CATAS ALTAS")

# O nivel vem no fim da linha. Esses sao os unicos valores possiveis.
NIVEL = re.compile(
    r"(N[ií]vel de Emerg[eê]ncia [123]|N[ií]vel de Alerta|Sem emerg[eê]ncia)",
    re.IGNORECASE,
)

# Siglas das 27 unidades federativas, para nao confundir a coluna UF com
# um empreendedor de nome curto.
UF = re.compile(
    r"AC|AL|AP|AM|BA|CE|DF|ES|GO|MA|MT|MS|MG|PA|PB|PR|PE|PI|RJ|RN|RS|RO|RR"
    r"|SC|SP|SE|TO"
)

MESES = {
    "janeiro": 1, "fevereiro": 2, "marco": 3, "março": 3, "abril": 4,
    "maio": 5, "junho": 6, "julho": 7, "agosto": 8, "setembro": 9,
    "outubro": 10, "novembro": 11, "dezembro": 12,
}


def normaliza_nivel(s):
    s = re.sub(r"\s+", " ", s.strip())
    s = s.replace("Nível", "Nivel").replace("Emergência", "Emergencia")
    s = s.replace("emergência", "emergencia")
    low = s.lower()
    if "emergencia 3" in low:
        return "NE-3"
    if "emergencia 2" in low:
        return "NE-2"
    if "emergencia 1" in low:
        return "NE-1"
    if "alerta" in low:
        return "Alerta"
    if "sem emergencia" in low:
        return "Sem emergencia"
    return s


def data_referencia(texto):
    """A data de referencia declarada no corpo, nao o nome do arquivo."""
    m = re.search(r"em (\d{2})/(\d{2})/(\d{4})", texto)
    if m:
        d, mes, a = m.groups()
        return "%s-%s-%s" % (a, mes, d)
    return None


def linhas_de_interesse(texto):
    """Linhas de tabela que citam um dos nossos municipios e um nivel.

    Trata a armadilha 2: o empreendedor pode estar na linha anterior e/ou
    na seguinte. Reconstroi olhando a vizinhanca.
    """
    linhas = texto.split("\n")
    saida = []
    for i, ln in enumerate(linhas):
        up = ln.upper()
        mun = next((m for m in MUNICIPIOS if m in up), None)
        if not mun:
            continue
        niveis = NIVEL.findall(ln)
        if not niveis:
            continue

        # Tabela 4 (mudanca no mes) tem DOIS niveis na mesma linha:
        # nivel anterior e nivel atual. As tabelas 5-8 tem um so.
        anterior = normaliza_nivel(niveis[0]) if len(niveis) > 1 else None
        atual = normaliza_nivel(niveis[-1])

        # Nome da barragem: o que vem antes do empreendedor, no inicio.
        # Corta no primeiro bloco de 2+ espacos.
        cabeca = ln[: up.index(mun)]
        partes = [p for p in re.split(r"\s{2,}", cabeca.strip()) if p]
        # Armadilha: a coluna UF ("MG") fica ENTRE empreendedor e municipio e
        # vaza para o empreendedor. Pior: deixa o empreendedor "nao vazio", o
        # que desliga a recuperacao de quebra de linha da armadilha 2 e faz a
        # Agua Fria sair com empreendedor "MG". Tirar as siglas de UF aqui.
        partes = [p for p in partes if not UF.fullmatch(p.strip())]
        nome = partes[0] if partes else ""
        empreendedor = " ".join(partes[1:]).strip()

        # Armadilha 2: empreendedor comprido quebrou de linha.
        if not empreendedor:
            viz = []
            for j in (i - 1, i + 1):
                if 0 <= j < len(linhas):
                    cand = linhas[j].strip()
                    # so aceita se a linha vizinha NAO e outra linha de tabela
                    if cand and not NIVEL.search(cand) and not any(
                        m in cand.upper() for m in MUNICIPIOS
                    ):
                        viz.append(cand)
            empreendedor = " ".join(viz).strip()

        if not nome:
            continue
        saida.append(
            {
                "barragem": nome,
                "empreendedor": re.sub(r"\s+", " ", empreendedor),
                "municipio": mun.title().replace("Ouro Preto", "Ouro Preto"),
                "nivel_anterior": anterior,
                "nivel": atual,
                "mudou_no_mes": anterior is not None,
            }
        )
    return saida


def principal(diretorio):
    edicoes = []
    for nome in sorted(os.listdir(diretorio)):
        if not nome.endswith(".txt"):
            continue
        mes = None
        for k in MESES:
            if k in nome.lower():
                mes = k
                break
        caminho = os.path.join(diretorio, nome)
        with open(caminho, encoding="utf-8", errors="replace") as f:
            texto = f.read()
        ref = data_referencia(texto)
        if not ref:
            sys.stderr.write("AVISO: sem data de referencia em %s\n" % nome)
            continue
        registros = linhas_de_interesse(texto)
        # dedup: a mesma barragem pode aparecer na tabela de mudanca E na
        # tabela do nivel. A de mudanca e mais informativa, fica com ela.
        por_barragem = {}
        for r in registros:
            chave = (r["barragem"].lower(), r["municipio"])
            if chave not in por_barragem or r["mudou_no_mes"]:
                por_barragem[chave] = r
        edicoes.append(
            {
                "boletim": "%s/2026" % (mes or "?"),
                "mes_numero": MESES.get(mes or "", 0),
                "data_referencia": ref,
                "arquivo": nome,
                "barragens": sorted(
                    por_barragem.values(), key=lambda r: r["barragem"].lower()
                ),
            }
        )

    edicoes.sort(key=lambda e: e["data_referencia"])

    # Serie por barragem, para o app desenhar a linha do tempo.
    serie = {}
    for ed in edicoes:
        for b in ed["barragens"]:
            serie.setdefault(b["barragem"], {
                "barragem": b["barragem"],
                "empreendedor": b["empreendedor"],
                "municipio": b["municipio"],
                "historico": [],
            })
            if b["empreendedor"] and not serie[b["barragem"]]["empreendedor"]:
                serie[b["barragem"]]["empreendedor"] = b["empreendedor"]
            serie[b["barragem"]]["historico"].append(
                {"data": ed["data_referencia"], "nivel": b["nivel"]}
            )

    # Mudancas, para a tela "o que mudou"
    mudancas = []
    for ed in edicoes:
        for b in ed["barragens"]:
            if b["mudou_no_mes"]:
                mudancas.append(
                    {
                        "data": ed["data_referencia"],
                        "boletim": ed["boletim"],
                        "barragem": b["barragem"],
                        "municipio": b["municipio"],
                        "de": b["nivel_anterior"],
                        "para": b["nivel"],
                    }
                )

    return {
        "fonte": "ANM - Boletim Mensal de Barragens de Mineracao",
        "url_base": (
            "https://www.gov.br/anm/pt-br/assuntos/barragens/"
            "boletim-de-barragens-de-mineracao"
        ),
        "escopo": list(MUNICIPIOS),
        "aviso": (
            "O boletim traz CRI, DPA e nivel de alerta/emergencia. NAO traz "
            "PAEBM nem atestado de estabilidade. Afirmacoes sobre estabilidade "
            "nao atestada ou embargo vem de outra fonte."
        ),
        "edicoes": edicoes,
        "serie_por_barragem": sorted(
            serie.values(), key=lambda s: (s["municipio"], s["barragem"].lower())
        ),
        "mudancas": mudancas,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("uso: anm_boletins.py <dir-com-os-txt>")
    dados = principal(sys.argv[1])
    saida = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "mapa", "anm-boletins.json"
    )
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)

    print("edicoes: %d" % len(dados["edicoes"]))
    for ed in dados["edicoes"]:
        print("\n%s  (ref. %s)" % (ed["boletim"], ed["data_referencia"]))
        for b in ed["barragens"]:
            seta = ""
            if b["mudou_no_mes"]:
                seta = "   [%s -> %s]" % (b["nivel_anterior"], b["nivel"])
            print("   %-22s %-12s %-16s %s%s" % (
                b["barragem"][:22], b["municipio"], b["nivel"],
                b["empreendedor"][:34], seta))
    print("\n=== MUDANCAS NO PERIODO ===")
    for m in dados["mudancas"]:
        print("  %s  %-18s %-11s  %s -> %s" % (
            m["data"], m["barragem"][:18], m["municipio"], m["de"], m["para"]))
    print("\n-> %s" % saida)
