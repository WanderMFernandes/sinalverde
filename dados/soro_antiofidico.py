#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unidades de referencia para acidente com animal peconhento, e QUAL SORO
cada uma tem.

POR QUE ISSO EXISTE
-------------------
Era a lacuna `lacuna_unidade_soro`, aberta desde a primeira ficha de
Antonio Pereira: o banco sabia dizer onde ficava o hospital mais proximo,
e nao sabia dizer se aquele hospital TINHA soro antiofidico. Para quem
acabou de ser picado, essas duas coisas nao sao parecidas: sao a
diferenca entre chegar e ser atendido, e chegar e ser transferido.

A lista existe, e oficial, e nunca esteve escondida -- esta publicada
pelo Ministerio da Saude, um PDF por estado, em

  gov.br/saude -> Saude de A a Z -> Acidentes por animais peconhentos
                -> Hospitais de Referencia para Atendimento -> <estado>

O que nao existe e ela em forma de mapa, ou de resposta a pergunta "eu
estou AQUI, para onde eu vou?". E exatamente a tese do projeto: o dado e
publico, e util, e esta num PDF de 21 paginas que ninguem abre com uma
perna inchando.

O QUE A LISTA TRAZ, e que muda a conversa
-----------------------------------------
Nao e so "tem soro" ou "nao tem". Cada unidade tem a SUA relacao, e as
relacoes sao muito diferentes entre si:

  Botropico    -- jararaca, jararacucu, urutu  (a maioria dos acidentes)
  Crotalico    -- cascavel
  Elapidico    -- coral verdadeira
  Laquetico    -- surucucu
  Escorpionico -- escorpiao
  Loxoscelico  -- aranha-marrom
  Foneutrico   -- armadeira
  Lonomico     -- taturana / lagarta Lonomia

Em Minas, a unidade mais comum tem SO escorpionico. Uma pessoa picada
por jararaca que corre para a mais perto pode estar correndo para um
lugar que nao trata jararaca. A tela precisa dizer isso, e por isso o
campo `soros` e uma lista, e nunca um sim/nao.

ARMADILHAS DESTA FONTE (encontradas na pratica)
-----------------------------------------------
1. O PDF nao se le direto: igual ao boletim da ANM, precisa de
   `pdftotext -layout`. Sem o -layout as colunas se misturam e o
   endereco de uma unidade cola no telefone da outra.

2. UM REGISTRO OCUPA ATE TRES LINHAS. Nome de municipio comprido
   ("Aguas Vermelhas") quebra em duas, nome de unidade tambem, e o
   endereco tambem. A linha que fecha o registro e a que tem o CNES.
   Parser linha-a-linha ingenuo devolve "Aguas" e "Vermelhas" como dois
   municipios, um deles sem unidade nenhuma.

3. FATIAR POR POSICAO FIXA DE COLUNA NAO FUNCIONA, e esse foi o erro
   que custou mais tempo aqui. O cabecalho poe "UNIDADE DE SAUDE" na
   coluna 15, mas um nome mais largo que a coluna comeca ANTES dela:
   "Hospital Nossa Senhora do Brasil", em Bambui, comeca na coluna 12.
   Cortar em 15 parte a palavra e devolve municipio "Hos Bambui Bra" e
   unidade "pital Nossa Senhora do Rua sil Cen" -- lixo que ainda por
   cima parece texto.

   Dez dos 293 registros saiam assim. Aqui a linha e quebrada em
   CELULAS (dois ou mais espacos separam colunas no -layout) e cada
   celula vai para a coluna mais PROXIMA, da esquerda para a direita,
   sempre avancando. Isso aguenta o transbordo.

4. O telefone tambem quebra: "(33) 3534-" numa linha e "1210/(33)
   3534-1089" na seguinte. Juntar com espaco entre as partes criaria
   "(33) 3534- 1210", que e um numero que nao existe. A juncao do
   telefone e feita SEM espaco quando a parte anterior termina em "-".

5. A lista e por MUNICIPIO, nao por coordenada: nao ha latitude nem
   longitude. Quem precisar desenhar no mapa tem de geocodificar, e
   isso e outra fonte -- entao `lat`/`lon` ficam fora deste arquivo de
   proposito, para ninguem confundir dado oficial com dado inferido.

6. NEM TODO REGISTRO SAI LIMPO, e nao da para consertar tudo com mais
   heuristica de coluna: ha linha onde o telefone invade a coluna dos
   soros, e ha CNES repetido entre municipios diferentes. Entao os
   duvidosos nao sao consertados no escuro: sao MARCADOS, com o campo
   `suspeito` dizendo o motivo, e quem usa o arquivo decide.

   Preferir registros marcados a registros que so parecem limpos.

7. O PROPRIO PDF DO MINISTERIO ERRA NOME DE MUNICIPIO. A conferencia
   contra as 853 malhas do IBGE (dados/mapa/base/mg-municipios.geojson)
   achou, entre outros:

     "João Molevade"        -> João Monlevade
     "Martinho Campo"       -> Martinho Campos
     "Ipaiçu"               -> Ipiaçu
     "São José de Safira"   -> São José da Safira
     "Santo Antônio de Jacinto" -> Santo Antônio do Jacinto
     "Joaima"               -> Joaíma
     "Guarda-Mór"           -> Guarda-Mor
     "S. Sebastião do Paraíso" -> São Sebastião do Paraíso

   Nenhum desses e erro de leitura: esta escrito assim na fonte. Isso
   nao e detalhe de revisao -- quem casar esta tabela com qualquer
   outra base por nome de municipio perde essas unidades caladamente,
   e perder uma unidade nesta tabela e mandar alguem para o hospital
   errado.

   Por isso cada registro guarda DUAS grafias: `municipio`, como o
   Ministerio escreveu, e `municipio_ibge`, o nome oficial, quando um
   casamento aproximado acha. A segunda e a que serve para juntar com
   outra base; a primeira e a que permite conferir na fonte. Quando
   nao ha casamento nenhum, o registro e marcado e ninguem adivinha.

USO
---
    pdftotext -layout "Minas Gerais.pdf" mg.txt
    python3 -I dados/soro_antiofidico.py mg.txt --uf MG \\
        --fonte "<url do PDF>" --publicado 2026-07-03 --atualizado 2026-07-24

Grava dados/mapa/soro-<uf>.json.
"""

import difflib
import io
import json
import unicodedata
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

# As colunas do PDF do Ministerio, lidas do cabecalho da primeira pagina.
# Conferidas de novo a cada captura: se o cabecalho mudar, o parser para
# com erro em vez de devolver lixo alinhado errado.
CABECALHO = ("MUNIC", "UNIDADE", "ENDERE", "TELEFONES", "CNES", "ATENDIMENTOS")

# Os soros que a coluna "Atendimentos disponiveis" pode citar. Escritos
# aqui por extenso para que um nome novo (ou com erro de digitacao no
# PDF) apareca em `nao_reconhecido` em vez de sumir calado.
SOROS = ("Botrópico", "Crotálico", "Elapídico", "Laquético",
         "Escorpiônico", "Loxoscélico", "Fonêutrico", "Lonômico",
         "Antirrábico", "Antitetânico", "Antidiftérico", "Botulínico")


def _colunas(linhas):
    """Posicao de cada coluna, lida do cabecalho do PDF."""
    for l in linhas:
        if all(k in l for k in CABECALHO):
            return [l.index(k) for k in CABECALHO]
    raise SystemExit(
        "cabeçalho não encontrado: o PDF mudou de formato, ou o texto não\n"
        "saiu de `pdftotext -layout`. Confira antes de mexer no parser.")


def _limpa(s):
    return re.sub(r"\s+", " ", s).strip()


def _junta_telefone(partes):
    """'(33) 3534-' + '1210/(33)3534-1089' -> '(33) 3534-1210/(33)3534-1089'.

    Com espaco no meio sairia '(33) 3534- 1210', que nao e telefone de
    lugar nenhum. A quebra do PDF e no meio do numero, e nao entre dois
    numeros."""
    saida = ""
    for p in partes:
        p = p.strip()
        if not p:
            continue
        if saida and not saida.endswith("-"):
            saida += " "
        saida += p
    return _limpa(saida)


def _soros(texto):
    """A coluna de atendimentos -> lista de soros, e o que sobrou."""
    t = _limpa(texto)
    achados = [s for s in SOROS if s.lower() in t.lower()]
    sobra = t
    for s in achados:
        sobra = re.sub(re.escape(s), "", sobra, flags=re.I)
    sobra = _limpa(re.sub(r"^[\s,;.e]+|[\s,;.e]+$", "", sobra))
    return achados, sobra


def _celulas(linha, cols):
    """A linha -> {indice de coluna: texto}.

    No texto do -layout, duas ou mais casas de espaco separam colunas --
    mas SO quando sobra espaco. Quando a celula da esquerda ocupa a
    largura inteira dela, o PDF encosta as duas e sai um espaco so:

        Padre Paraíso Igreja          Rua Amazonas n 06  ...
        ^ municipio   ^ comeco do nome da unidade

        ... 1150/(33)999238769 2760975 Botrópico e Escorpiônico
            ^ telefone         ^ CNES  ^ atendimentos

    Sem desgrudar isso, o municipio vira "Padre Paraíso Igreja" e o
    telefone engole o CNES e a lista de soros inteira -- e a unidade sai
    do arquivo como se nao tivesse soro nenhum, que e a pior mentira
    possivel nesta tabela.

    Por isso: cada pedaco vai para a coluna mais proxima do seu inicio,
    sempre avancando (assim um nome que transborda para a ESQUERDA da
    propria coluna ainda cai certo); e um pedaco que invade o inicio da
    coluna seguinte e PARTIDO no espaco mais perto dessa fronteira, e a
    cauda segue para a proxima coluna.
    """
    saida, minimo = {}, 0
    pendentes = [(m.start(), m.group(0))
                 for m in re.finditer(r"\S(?:.*?\S)?(?=\s{2,}|$)", linha)]
    while pendentes:
        inicio, txt = pendentes.pop(0)
        i = min(range(minimo, len(cols)), key=lambda k: abs(cols[k] - inicio))
        # invadiu a coluna seguinte? parte no espaco mais perto da fronteira
        if i + 1 < len(cols) and inicio + len(txt) > cols[i + 1]:
            # So parte se a CAUDA comecar de fato na coluna seguinte (com
            # duas casas de folga). Sem essa exigencia a regra parte
            # "(32) 3554-1919" no meio, porque o telefone termina tres
            # caracteres depois da fronteira -- e o numero vira "(32)".
            espacos = [j for j, ch in enumerate(txt) if ch == " "
                       and inicio + j + 1 >= cols[i + 1] - 3]
            if espacos:
                corte = min(espacos,
                            key=lambda j: abs(inicio + j + 1 - cols[i + 1]))
                cauda = txt[corte + 1:]
                txt = txt[:corte]
                if cauda.strip():
                    pendentes.insert(0, (inicio + corte + 1, cauda))
        if txt.strip():
            saida[i] = (saida.get(i, "") + " " + txt).strip()
        minimo = i
    return saida


def analisa(texto):
    """O texto do `pdftotext -layout` -> lista de registros."""
    linhas = [l.rstrip("\n") for l in texto.split("\n")]
    cols = _colunas(linhas)
    MUN, UNI, END, TEL, CNES, ATE = range(6)

    registros, buf, descartadas = [], [], 0
    # O CNES: sete digitos soltos, na metade direita da linha. E ele que
    # fecha o registro -- a linha que o traz e sempre a ultima.
    re_cnes = re.compile(r"(?<![\d-])(\d{7})(?![\d-])")

    for l in linhas:
        l = l.replace("\f", "")
        if not l.strip():
            continue
        if all(k in l for k in CABECALHO):
            continue
        if _limpa(l).isupper() and len(_limpa(l)) < 40:   # "MINAS GERAIS"
            continue

        achado = next((m for m in re_cnes.finditer(l) if m.start() >= cols[TEL]),
                      None)
        if achado is None:
            buf.append(l)
            if len(buf) > 6:              # nenhum registro tem 6 linhas
                descartadas += len(buf)
                buf = []
            continue

        # O CNES SAI DA LINHA ANTES DE QUALQUER REPARTICAO, trocado por
        # espacos do mesmo tamanho. Ele e o unico campo que da para achar
        # com certeza (sete digitos soltos na metade direita), e tirando
        # ele primeiro as duas celulas que o cercam -- telefone a esquerda,
        # lista de soros a direita -- ficam separadas por espaco de sobra e
        # nao precisam de adivinhacao nenhuma. Trocar por espacos, e nao
        # apagar, porque apagar moveria todas as colunas a direita.
        cnes = achado.group(1)
        l = l[:achado.start()] + " " * len(cnes) + l[achado.end():]

        bloco, buf = buf + [l], []
        campos = [[] for _ in cols]
        for linha in bloco:
            for i, txt in _celulas(linha, cols).items():
                campos[i].append(txt)

        soros, sobra = _soros(" ".join(campos[CNES] + campos[ATE]))
        registros.append({
            "municipio": _limpa(" ".join(campos[MUN])),
            "unidade": _limpa(" ".join(campos[UNI])),
            "endereco": _limpa(" ".join(campos[END])),
            "telefone": _junta_telefone(campos[TEL]),
            "cnes": cnes,
            "soros": soros,
            "nao_reconhecido": sobra or None,
        })
    return registros, descartadas


def _municipios_do_estado(uf):
    """Nomes de municipio do IBGE, para bater contra o que foi lido.

    Conferencia INDEPENDENTE da leitura do PDF: um nome que nao existe
    no estado e erro de parser, nao municipio novo. Sem a malha, a
    conferencia e pulada e os registros ficam sem marca -- o que a
    funcao avisa, para ninguem achar que conferiu.
    """
    caminho = os.path.join(AQUI, "mapa", "base", "%s-municipios.geojson" % uf)
    if not os.path.exists(caminho):
        return None
    g = json.load(io.open(caminho, encoding="utf-8"))
    return {f["properties"]["nome"] for f in g["features"]}


def _chave(nome):
    """Nome de municipio -> chave de comparacao: sem acento, sem
    pontuacao, minusculo, e com as abreviaturas que o PDF usa abertas."""
    t = unicodedata.normalize("NFD", nome.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"\bs\.\s*", "sao ", t)        # "S. Sebastião" -> "sao sebastiao"
    t = re.sub(r"\bsto\.?\s", "santo ", t)
    t = re.sub(r"\bsta\.?\s", "santa ", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def confere(registros, uf):
    """Marca `suspeito` em quem nao passa. Nao conserta nada."""
    oficiais = _municipios_do_estado(uf)
    por_chave = {_chave(n): n for n in (oficiais or ())}
    vistos = {}
    for r in registros:
        for outro in registros:
            if outro is not r and outro["cnes"] == r["cnes"]:
                vistos.setdefault(r["cnes"], 0)
                vistos[r["cnes"]] += 1
                break

    marcados = 0
    for r in registros:
        motivos = []
        r["municipio_ibge"] = None
        if not r["municipio"]:
            motivos.append("sem município: duas linhas da tabela se fundiram")
        elif oficiais is not None:
            k = _chave(r["municipio"])
            if k in por_chave:
                r["municipio_ibge"] = por_chave[k]
            else:
                perto = difflib.get_close_matches(k, por_chave, n=1, cutoff=.86)
                if perto:
                    r["municipio_ibge"] = por_chave[perto[0]]
                    r["grafia_da_fonte"] = (
                        "o Ministério escreve %r; o IBGE, %r"
                        % (r["municipio"], por_chave[perto[0]]))
                else:
                    motivos.append(
                        "município %r não existe em %s nem por aproximação"
                        % (r["municipio"], uf.upper()))
        if r["cnes"] in vistos:
            motivos.append("CNES repetido em mais de um município")
        if r["nao_reconhecido"]:
            motivos.append("sobrou %r na coluna dos soros: o telefone pode "
                           "estar cortado" % r["nao_reconhecido"])
        if not r["soros"]:
            motivos.append("nenhum soro listado")
        r["suspeito"] = "; ".join(motivos) or None
        marcados += 1 if motivos else 0
    return marcados, oficiais is not None


def main():
    arg = sys.argv[1:]
    if not arg:
        raise SystemExit(__doc__)
    caminho = arg[0]
    def opc(n, padrao=None):
        return arg[arg.index(n) + 1] if n in arg else padrao
    uf = (opc("--uf") or "mg").lower()

    texto = io.open(caminho, encoding="utf-8", errors="replace").read()
    registros, descartadas = analisa(texto)
    if not registros:
        raise SystemExit("nenhum registro: confira se o texto saiu com -layout")

    marcados, conferiu = confere(registros, uf)
    sem_soro = [r for r in registros if not r["soros"]]
    saida = {
        "tipo": "unidades-de-referencia-animais-peconhentos",
        "uf": uf.upper(),
        "fonte": opc("--fonte",
                     "Ministério da Saúde — Hospitais de Referência para "
                     "Atendimento, Acidentes por animais peçonhentos"),
        # Obra do Governo Federal publicada em pagina oficial. Nao e
        # licenca aberta declarada: e ato administrativo publicado, que o
        # esquema de `afirmacao` trata como FATO_PUBLICADO.
        "licenca": "FATO_PUBLICADO",
        "publicado_em": opc("--publicado"),
        "atualizado_em": opc("--atualizado"),
        "lido_em": opc("--lido"),
        "aviso": ("Lista oficial por município. NAO traz coordenada: quem "
                  "desenhar no mapa geocodificou por fora, e isso é outra "
                  "fonte. O soro disponível muda sem aviso — confirme pelo "
                  "192 antes de se deslocar."),
        "conferido_contra_ibge": conferiu,
        "suspeitos": marcados,
        "unidades": registros,
    }
    destino = os.path.join(AQUI, "mapa", "soro-%s.json" % uf)
    io.open(destino, "w", encoding="utf-8").write(
        json.dumps(saida, ensure_ascii=False, indent=1))

    import collections
    c = collections.Counter()
    for r in registros:
        for s in r["soros"]:
            c[s] += 1
    print("soro-%s.json: %d unidades em %d municípios"
          % (uf, len(registros), len({r["municipio"] for r in registros})))
    for s, n in c.most_common():
        print("   %-14s %3d unidades" % (s, n))
    if not conferiu:
        print("   SEM CONFERÊNCIA: não achei a malha do IBGE de %s" % uf.upper())
    grafias = [r for r in registros if r.get("grafia_da_fonte")]
    if grafias:
        print("   grafia do Ministério ≠ IBGE: %d" % len(grafias))
        for r in grafias:
            print("      %-26s -> %s" % (r["municipio"][:26], r["municipio_ibge"]))
    print("   marcados `suspeito`: %d de %d" % (marcados, len(registros)))
    for r in registros:
        if r["suspeito"]:
            print("      %-26s %s" % ((r["municipio"] or "(sem município)")[:26],
                                      r["suspeito"][:96]))
    if descartadas:
        print("   linhas descartadas sem CNES: %d" % descartadas)


if __name__ == "__main__":
    main()
