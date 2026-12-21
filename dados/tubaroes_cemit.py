#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O registro oficial de incidentes com tubarao em Pernambuco, incidente a
incidente, desde 1992 -- do Cemit.

POR QUE ISSO EXISTE
-------------------
Boa Viagem e a praia que deu origem a este projeto: ha placa de aviso de
tubarao ao longo de toda a orla, e a placa esta na areia, onde quem a le
ja viajou mil quilometros e ja esta de roupa de banho.

Ate aqui o projeto repetia um numero de segunda mao -- "25 incidentes
desde 1992" -- colhido de reportagem. Numero de reportagem envelhece,
diverge entre veiculos (achamos 64, 65, 82 e 84 para a mesma coisa) e
nao responde a unica pergunta que muda o dia de quem esta decidindo a
praia: QUANDO foi o ultimo, e onde.

O Estado publica o registro inteiro. Nao como API, nao como dado aberto
catalogado: como tres planilhas numa pasta do Google Drive, linkadas no
rodape da pagina do Cemit, em

  semas.pe.gov.br/cemit/  ->  "Dados de Incidentes"

E esse e o padrao que este projeto encontra em toda fonte boa: o dado
existe, e oficial, e publico, e esta a tres cliques de distancia num
formato que ninguem abre com o pe na areia.

O QUE A PLANILHA TRAZ
---------------------
Uma linha por incidente, com municipio, praia, local exato, data, se a
vitima morreu, se era banhista ou surfista, fase da lua, dia da semana,
idade, sexo, se era residente ou turista -- e o nome (iniciais) e a
descricao da lesao.

DUAS COLUNAS QUE ESTE SCRIPT APAGA DE PROPOSITO
-----------------------------------------------
`NOME` e `LOCAL DA LESAO` nao entram no JSON, e isso e decisao, nao
esquecimento.

O nome vem abreviado em iniciais na fonte, mas iniciais mais data mais
praia mais idade identificam uma pessoa real para quem a conhece, e o
produto nao precisa disso para nada: nenhuma tela pergunta QUEM.

A descricao da lesao e literal e grafica -- "pe decepado", "mao direita
arrancada". Repassar isso quebraria a regra numero um da interface
(informar para acalmar, nunca para assustar) sem acrescentar um grama de
informacao acionavel. O que importa para quem decide entrar na agua e se
a pessoa sobreviveu, nao o que o tubarao arrancou.

O que o projeto GUARDA, portanto, e o que responde pergunta de quem vai
viajar: quando, onde, em que atividade, e se morreu.

O QUE A SERIE DIZ, EM BOA VIAGEM (lido em 21/12/2026)
-----------------------------------------------------
    decada de 1990 ....... 17 incidentes
    decada de 2000 ........ 5
    decada de 2010 ........ 2
    decada de 2020 ........ 1

E 20 dos 35 anos nao tiveram incidente nenhum ali. Entre 2013 e 2026
foram treze anos seguidos sem nenhum -- e entao houve um, em 1 de junho
de 2026, e a vitima sobreviveu.

As duas metades dessa frase tem que aparecer na tela. So a primeira seria
propaganda; so a segunda seria panico.

COMO RODAR
----------
O download fica FORA do script, pela mesma razao que o `pdftotext` do
anm_boletins.py fica fora: baixar nao e analisar, e o arquivo baixado e
dado de terceiro que entra em diretorio proprio.

  mkdir -p /tmp/cemit && cd /tmp/cemit
  curl -L -o rmr.xlsx \\
    'https://drive.usercontent.google.com/download?id=1KxThozxDWTOHWJhcGm9t5Ti70WaVdwJk&export=download'
  curl -L -o pe.xlsx \\
    'https://drive.usercontent.google.com/download?id=1-UKCMXg4EzCnBXTAnDW39iuP_jOwvc17&export=download'

  python3 -I dados/tubaroes_cemit.py /tmp/cemit/pe.xlsx /tmp/cemit/rmr.xlsx \\
      --atualizado 2026-06-01 --lido 2026-12-21

Os ids do Drive saem da propria pagina do Cemit, e podem mudar quando o
Estado republicar. Se o download vier em HTML em vez de xlsx, e porque o
id mudou: volte a pagina e pegue o link de novo.

LER XLSX COM A BIBLIOTECA PADRAO
--------------------------------
Um .xlsx e um zip de XML. `zipfile` + `xml.etree` leem os dois arquivos
que importam -- `xl/sharedStrings.xml`, onde ficam os textos, e
`xl/worksheets/sheet1.xml`, onde ficam as celulas. Nenhuma dependencia
externa, que e a regra deste repositorio.
"""

import collections
import io
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# A ordem exata das colunas da planilha do Cemit. O indice e a posicao na
# linha, contada do zero. Se o Estado reordenar, `confere_cabecalho` grita.
COLUNAS = {
    0: "numero", 1: "municipio", 2: "praia", 3: "local",
    4: "dia", 5: "mes", 6: "ano", 7: "status", 8: "atividade",
    9: "tipo", 10: "lua", 11: "dia_da_semana",
    12: "NOME_NAO_GUARDADO", 13: "idade", 14: "sexo", 15: "origem",
    16: "LESAO_NAO_GUARDADA",
}

# As duas que o JSON nao recebe. Ver o cabecalho deste arquivo.
APAGADAS = ("NOME_NAO_GUARDADO", "LESAO_NAO_GUARDADA")

MESES = {"JAN": 1, "FEV": 2, "MAR": 3, "ABR": 4, "MAI": 5, "JUN": 6,
         "JUL": 7, "AGO": 8, "SET": 9, "OUT": 10, "NOV": 11, "DEZ": 12}


def _coluna(ref):
    """'AB12' -> 27. A letra da celula vira o indice da coluna."""
    letras = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for c in letras:
        n = n * 26 + (ord(c) - 64)
    return n - 1


def le_planilha(caminho):
    """Devolve (cabecalho, linhas). Cada linha e um dict indice -> texto."""
    z = zipfile.ZipFile(caminho)
    nomes = z.namelist()
    if "xl/worksheets/sheet1.xml" not in nomes:
        raise SystemExit("%s nao parece um .xlsx (veio HTML?)" % caminho)

    textos = []
    if "xl/sharedStrings.xml" in nomes:
        raiz = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in raiz.findall(NS + "si"):
            textos.append("".join(t.text or "" for t in si.iter(NS + "t")))

    cabecalho, linhas = {}, []
    raiz = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    for linha in raiz.iter(NS + "row"):
        n = int(linha.get("r"))
        celulas = {}
        for c in linha.findall(NS + "c"):
            v = c.find(NS + "v")
            t = c.get("t")
            if t == "s" and v is not None:
                val = textos[int(v.text)]
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(NS + "t"))
            elif v is not None:
                val = v.text
            else:
                continue
            val = (val or "").strip()
            if val:
                celulas[_coluna(c.get("r"))] = val
        if n == 4:
            cabecalho = celulas
        elif n > 4 and 0 in celulas:
            linhas.append(celulas)
    return cabecalho, linhas


def confere_cabecalho(cabecalho, caminho):
    """Erra alto se o Cemit reordenar as colunas.

    Fatiar por posicao so e honesto enquanto a posicao for conferida. Sem
    esta checagem, uma coluna a mais na fonte faria o script gravar
    'Surfista' no campo `status` sem reclamar de nada.
    """
    esperado = {0: "Nº DO INCIDENTE", 1: "MUNICÍPIO", 2: "PRAIA", 6: "ANO",
                7: "STATUS", 8: "ATIVIDADE", 15: "ORIGEM"}
    for i, inicio in esperado.items():
        visto = cabecalho.get(i, "")
        if not visto.upper().startswith(inicio.upper()):
            raise SystemExit(
                "cabecalho mudou em %s: coluna %d deveria comecar com %r, "
                "veio %r. Confira a planilha antes de confiar no resto."
                % (os.path.basename(caminho), i, inicio, visto))


def registro(celulas):
    """Uma linha da planilha vira um registro, sem as duas colunas apagadas."""
    r = {}
    for i, nome in COLUNAS.items():
        if nome in APAGADAS:
            continue
        v = celulas.get(i)
        if v:
            r[nome] = v
    for campo in ("numero", "ano", "dia", "idade"):
        if campo in r and r[campo].isdigit():
            r[campo] = int(r[campo])
    if r.get("mes") in MESES:
        r["mes_n"] = MESES[r["mes"]]
    return r


def resume(registros, primeiro_ano):
    """Os numeros que uma tela precisa, todos contados aqui e nao na tela."""
    anos = collections.Counter(r["ano"] for r in registros if "ano" in r)
    ultimo = max(anos) if anos else None
    vazios = [a for a in range(primeiro_ano, ultimo + 1) if a not in anos] \
        if ultimo else []
    decadas = collections.Counter((r["ano"] // 10) * 10 for r in registros)
    return {
        "total": len(registros),
        "mortes": sum(1 for r in registros if r.get("status") == "Morto"),
        "primeiro_ano": min(anos) if anos else None,
        "ultimo_ano": ultimo,
        "por_ano": {str(a): anos[a] for a in sorted(anos)},
        "por_decada": {str(d): decadas[d] for d in sorted(decadas)},
        "anos_sem_incidente": vazios,
        "por_atividade": dict(collections.Counter(
            r.get("atividade", "—") for r in registros).most_common()),
        "por_origem": dict(collections.Counter(
            r.get("origem", "—") for r in registros).most_common()),
        "por_praia": dict(collections.Counter(
            r.get("praia", "—") for r in registros).most_common()),
    }


def ultimo_incidente(registros):
    """O mais recente, por data. E a resposta a pergunta que as pessoas fazem."""
    com_data = [r for r in registros if "ano" in r and "mes_n" in r]
    if not com_data:
        return None
    r = max(com_data, key=lambda x: (x["ano"], x["mes_n"], x.get("dia", 0)))
    return {k: r[k] for k in ("dia", "mes", "ano", "praia", "municipio",
                              "status", "atividade", "origem") if k in r}


def main():
    arg = sys.argv[1:]
    caminhos = [a for a in arg if not a.startswith("--")
                and (not arg or arg[arg.index(a) - 1] not in OPCOES)]
    if not caminhos:
        raise SystemExit(__doc__)

    def opc(n, padrao=None):
        return arg[arg.index(n) + 1] if n in arg else padrao

    recortes, todos = {}, []
    for caminho in caminhos:
        cabecalho, linhas = le_planilha(caminho)
        confere_cabecalho(cabecalho, caminho)
        regs = [registro(c) for c in linhas]
        chave = os.path.splitext(os.path.basename(caminho))[0].lower()
        recortes[chave] = resume(regs, 1992)
        recortes[chave]["ultimo_incidente"] = ultimo_incidente(regs)
        if len(regs) > len(todos):
            todos = regs          # o recorte maior e o que vira registro

    # A serie de cada praia que tem tela no produto. O resto fica so no
    # agregado: nao ha por que publicar a serie de uma praia que nenhuma
    # tela mostra.
    praias = {}
    for nome in ("Boa Viagem", "Piedade"):
        regs = [r for r in todos if r.get("praia") == nome]
        if regs:
            praias[nome] = resume(regs, 1992)
            praias[nome]["ultimo_incidente"] = ultimo_incidente(regs)

    saida = {
        "tipo": "incidentes-com-tubarao",
        "uf": "PE",
        "fonte": opc("--fonte", "Cemit — Comitê Estadual de Monitoramento de "
                                "Incidentes com Tubarões, Semas-PE"),
        "fonte_url": opc("--url", "https://semas.pe.gov.br/cemit/"),
        # Registro administrativo publicado pelo Estado em pagina oficial.
        # Nao declara licenca aberta: o esquema de `afirmacao` trata isso
        # como FATO_PUBLICADO.
        "licenca": "FATO_PUBLICADO",
        "atualizado_em": opc("--atualizado"),
        "lido_em": opc("--lido"),
        "aviso": ("Registro oficial, incidente a incidente. O nome da vítima "
                  "e a descrição da lesão existem na planilha do Cemit e NÃO "
                  "são guardados aqui: o produto não pergunta quem, e lesão "
                  "descrita não ajuda ninguém a decidir. Incidente registrado "
                  "não é risco medido — a série diz o que aconteceu, não o "
                  "que vai acontecer."),
        "colunas_descartadas": ["NOME", "LOCAL DA LESÃO"],
        "recortes": recortes,
        "praias": praias,
        "registros": todos,
    }

    destino = os.path.join(AQUI, "mapa", "tubaroes-pe.json")
    io.open(destino, "w", encoding="utf-8").write(
        json.dumps(saida, ensure_ascii=False, indent=1))

    print("tubaroes-pe.json: %d registros" % len(todos))
    for chave, r in sorted(recortes.items()):
        print("  %-10s %3d incidentes, %2d mortes, %s a %s, %d anos sem nenhum"
              % (chave, r["total"], r["mortes"], r["primeiro_ano"],
                 r["ultimo_ano"], len(r["anos_sem_incidente"])))
    for nome, r in sorted(praias.items()):
        d = r["por_decada"]
        print("  %-12s %d incidentes, %d mortes · por década: %s"
              % (nome, r["total"], r["mortes"],
                 ", ".join("%ss %d" % (k, v) for k, v in sorted(d.items()))))


OPCOES = ("--fonte", "--url", "--atualizado", "--lido")

if __name__ == "__main__":
    main()
