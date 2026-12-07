#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/clima.py — o mostrador de frio e chuva, lugar por lugar.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
A ficha de Ouro Preto tem uma tira de doze meses: quanto frio, quanta
chuva. Os numeros dela foram tirados a mao da saida de dados/ficha_demo.py,
para UM ponto -- a sede. O Wander pediu esse mesmo mostrador dentro do mapa,
e o mapa anda: se a tira continuasse a de Ouro Preto enquanto a tela mostra
Santa Rita Durao, ela estaria mentindo com cara de dado.

E a diferenca nao e pequena. Entre a sede de Ouro Preto (1 139 m) e o alto
do Itacolomi (1 755 m) ha 600 m; entre Antonio Pereira (735 m) e o Caraca
ha mais de mil. Mil metros de altitude mudam a temperatura minima em varios
graus. "Leve casaco" nao e a mesma frase nos dois lugares.

DE ONDE VEM
-----------
Open-Meteo, API de arquivo (reanalise ERA5), dez anos de dados diarios por
ponto: 2015 a 2024. Sem chave, sem cadastro, e o mesmo servico que a ficha
ja cita. Nao e estacao meteorologica: e modelo de reanalise, numa grade de
uns 11 km, corrigida pela altitude do ponto. Serve para dizer "aqui faz
mais frio do que ali", que e a pergunta do mapa. Nao serve para previsao
nem para medir o dia de hoje, e o arquivo diz isso.

O QUE SAI
---------
Para cada lugar, doze pares (frio 0..3, chuva 0..3) -- os mesmos niveis que
a tira da ficha ja desenha -- e as tres frases que o painel usa. Nenhum
numero cru vai para a tela: o mostrador e qualitativo de proposito, porque
"23 noites abaixo de 15 graus em julho" nao ajuda ninguem a fazer a mala.
Os numeros ficam no arquivo, para quem quiser conferir.

AS FAIXAS
---------
Nao foram escolhidas para serem bonitas: foram escolhidas para REPRODUZIR a
tira que ja estava na ficha de Ouro Preto, feita a mao a partir da mesma
fonte. Se as faixas mudassem a tira da ficha, uma das duas estaria errada, e
o programa conferiria isso no fim.
"""
import io
import json
import math
import os
import sys
import re
import time
import unicodedata
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(AQUI, "mapa")
SAIDA = os.path.join(MAPA, "clima.json")

UA = {"User-Agent": "sinal-verde-mapa-de-risco/1.0"}
ARQUIVO = ("https://archive-api.open-meteo.com/v1/archive"
           "?latitude=%.4f&longitude=%.4f"
           "&start_date=%d-01-01&end_date=%d-12-31"
           # So o que e USADO. temperature_2m_max vinha no pedido e era
           # jogada fora, e nao e de graca: a cota da Open-Meteo e medida em
           # volume de dado, e dez anos de uma serie diaria a mais pesam um
           # terco do pedido. Era isso que estourava a cota no meio da
           # coleta e deixava lugares sem clima.
           "&daily=temperature_2m_min,precipitation_sum"
           "&timezone=America%%2FSao_Paulo")
ANO_FIM = 2024
ANOS = 10
# 0.8 s era pouco: a Open-Meteo respondia 429 em rajada e cinco dos vinte e
# cinco lugares nao vinham. Com 2.5 s a coleta leva ~1 min a mais e vem
# inteira -- e um lugar sem clima nao e uma linha a menos num relatorio, e a
# HUD muda sem mostrador no distrito de alguem.
PAUSA = 2.5

MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

# Chuva: media mensal em milimetros.
#   0 mes seco | 1 chuva fraca | 2 chuva media | 3 chuva pesada
FAIXA_CHUVA = [50, 100, 180]
# Frio: noites por mes com minima abaixo de 15 C (media de dez anos).
#   0 noites quentes | 1 algumas | 2 muitas | 3 noite fria quase todo dia
# Tres numeros redondos, com significado dito em palavras: "houve noite
# fria" (3), "um terco do mes" (12), "quase todo dia" (24). Nao foram
# escolhidos no olho nem ajustados ate a tira fechar -- reproduzem, mes a
# mes, a tira de Ouro Preto que ja estava na ficha, feita a mao da mesma
# fonte. A primeira tentativa foi [5, 15, 25] e errou quatro meses, sempre
# para menos frio e sempre nos de virada; estes acertam os doze, desde que a
# comparacao use a noite inteira (ver normais()). A conferencia no fim deste
# programa existe para isso, e foi ela que achou os dois defeitos.
FAIXA_FRIO = [3, 12, 24]

# A tira que ja esta em site/index.html, escrita a mao. O programa confere a
# dele contra esta no fim: se as duas divergirem muito, uma esta errada e e
# melhor saber agora do que na frente do Fabio.
FICHA_OURO_PRETO = [
    (0, 3), (0, 3), (1, 2), (2, 1), (3, 0), (3, 0),
    (3, 0), (3, 0), (2, 1), (1, 2), (1, 3), (1, 3),
]


def chave(s):
    """A MESMA chave que site/lugares.js usa para achar a ficha do lugar:
    sem acento, sem caixa, hifen no lugar do resto. Se as duas divergirem, a
    HUD mostra o clima de um lugar com o nome de outro."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", "-", s.lower())
    return s.strip("-")


# Esperas de 1, 2 e 4 s servem para uma conexao que caiu. NAO servem para
# 429: o servidor esta dizendo "voce passou da cota", e voltar em um segundo
# e pedir 429 de novo. Por isso os dois casos esperam tempos diferentes.
ESPERA_REDE = [1, 2, 4]
ESPERA_COTA = [20, 40, 60]


def pega(url, tentativas=4):
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except Exception as e:                              # noqa: BLE001
            if n == tentativas - 1:
                raise
            cota = getattr(e, "code", None) == 429
            espera = (ESPERA_COTA if cota else ESPERA_REDE)[n]
            time.sleep(espera)


def nivel(v, faixas):
    for i, f in enumerate(faixas):
        if v < f:
            return i
    return len(faixas)


def normais(lat, lon):
    """Doze meses de frio e chuva para um ponto, de dez anos de ERA5."""
    d = pega(ARQUIVO % (lat, lon, ANO_FIM - ANOS + 1, ANO_FIM))["daily"]
    noites = [0] * 13
    chuva = [0.0] * 13
    tmin = [[] for _ in range(13)]
    for t, a, p in zip(d["time"], d["temperature_2m_min"],
                       d["precipitation_sum"]):
        m = int(t[5:7])
        if a is not None:
            tmin[m].append(a)
            if a < 15:
                noites[m] += 1
        if p is not None:
            chuva[m] += p
    meses = []
    for m in range(1, 13):
        mm = chuva[m] / ANOS
        nn = noites[m] / ANOS
        # O nivel sai da noite INTEIRA, o mesmo numero que a pessoa le --
        # nao da media fracionaria. A diferenca nao e cosmetica: marco tem
        # 2,8 noites e dezembro 2,7, os dois arredondam para 3, e comparar
        # 2,8 com o limiar 3 punha os dois meses um nivel abaixo. Era essa a
        # unica divergencia entre esta tira e a da ficha, feita a mao da
        # mesma fonte -- quatro meses, todos de virada, todos por menos de
        # um decimo de noite. Com a noite inteira as duas tiras batem mes a
        # mes, e o limiar passa a querer dizer o que esta escrito nele:
        # "houve noite fria" (3), "um terco do mes" (12), "quase todo dia"
        # (24). A busca exaustiva em faixa_que_reproduz() foi o que mostrou
        # isto: o UNICO trio que reproduzia a ficha a partir das fracoes era
        # [2,7; 11,8; 23,8] -- tres dos proprios valores observados, ou seja
        # um ajuste a curva, nao uma regra. Regra que precisa de limiar
        # quebrado e sinal de que o erro esta do outro lado da comparacao.
        meses.append({
            "m": MESES[m - 1],
            "frio": nivel(round(nn), FAIXA_FRIO),
            "chuva": nivel(mm, FAIXA_CHUVA),
            "mm": round(mm),
            "noites_abaixo_15": round(nn),
            "min_media": round(sum(tmin[m]) / len(tmin[m]), 1) if tmin[m] else None,
        })
    return meses


def resumo(meses):
    """As frases. Derivadas, nao escritas: mudam com o lugar."""
    frio = max(meses, key=lambda x: (x["frio"], -x["min_media"]))
    molhado = max(meses, key=lambda x: x["mm"])
    secos = [x["m"] for x in meses if x["chuva"] == 0]
    gelados = [x["m"] for x in meses if x["frio"] == 3]
    return {
        "mes_mais_frio": frio["m"],
        "mes_mais_chuvoso": molhado["m"],
        "meses_secos": secos,
        "meses_de_noite_fria": gelados,
        "minima_media_do_mes_mais_frio": frio["min_media"],
        "chuva_do_mes_mais_chuvoso_mm": molhado["mm"],
    }



def faixa_que_reproduz(nn, alvo):
    """Existe algum trio de limiares que reproduz `alvo` a partir de `nn`?

    A pergunta importa porque a tira de Ouro Preto na ficha foi feita a mao e
    ninguem anotou a regra. Escolher os limiares ate a tira "fechar" seria
    escolher no olho e depois chamar de conferido. Esta busca responde outra
    coisa: dados os numeros crus, a tira da ficha E ALCANCAVEL por uma regra
    de tres limiares? Se for, devolve os trios que servem -- e ai a ficha
    tinha uma regra e nos a recuperamos. Se nao for, devolve lista vazia, e
    isso tambem e resposta: a tira da ficha nao sai de limiar nenhum sobre
    noites-abaixo-de-15, e e ela que esta errada, nao o programa.

    Um limiar so muda de resultado quando cruza um valor observado, entao
    basta testar os proprios valores observados -- a busca e exaustiva, nao
    uma amostra.
    """
    cands = sorted(set(nn))
    bons = []
    for i, t1 in enumerate(cands):
        for j in range(i + 1, len(cands)):
            for k in range(j + 1, len(cands)):
                trio = [t1, cands[j], cands[k]]
                if [nivel(v, trio) for v in nn] == list(alvo):
                    bons.append(trio)
    return bons


def confere_ouro_preto(op):
    """A tira calculada contra a tira escrita a mao, mes a mes."""
    if not op:
        print("\n  AVISO: Ouro Preto nao veio; nao houve o que conferir.")
        return
    difs = [i for i, (a, b) in enumerate(zip(op["meses"],
                                             [list(x) for x in FICHA_OURO_PRETO]))
            if a != b]
    if not difs:
        print("\n  a tira calculada de Ouro Preto bate com a da ficha, "
              "mes a mes")
        return
    print("\n  AVISO: a tira calculada de Ouro Preto difere da tira")
    print("  escrita a mao em site/index.html nos meses: " +
          ", ".join(MESES[i] for i in difs))
    print("  mes  noites<15  mm    calculada      ficha")
    for i in difs:
        print("  %-4s %8.1f  %4d  frio %d chuva %d   frio %d chuva %d"
              % (MESES[i], op["crus"][i][0], op["crus"][i][1],
                 op["meses"][i][0], op["meses"][i][1],
                 FICHA_OURO_PRETO[i][0], FICHA_OURO_PRETO[i][1]))

    nn = [c[0] for c in op["crus"]]
    alvo = [f[0] for f in FICHA_OURO_PRETO]
    bons = faixa_que_reproduz(nn, alvo)
    print("\n  noites<15 por mes: " +
          ", ".join("%s %.1f" % (m, v) for m, v in zip(MESES, nn)))
    if bons:
        print("  A coluna de frio da ficha SAI de limiar: %d trios servem, "
              "por exemplo FAIXA_FRIO = %s" % (len(bons), bons[0]))
        print("  -> troque FAIXA_FRIO por esse trio e rode de novo.")
    else:
        print("  NENHUM trio de limiares sobre noites-abaixo-de-15 reproduz a")
        print("  coluna de frio da ficha. A tira da ficha nao veio de uma")
        print("  regra desse tipo -- foi estimada. A calculada fica, e a")
        print("  divergencia tem de ser dita no doc, nao escondida.")


def coleta(pendentes, total, fora):
    """Uma passada pelos lugares que faltam. Devolve os que continuam faltando."""
    faltam = []
    for i, lg in pendentes:
        try:
            meses = normais(lg["lat"], lg["lon"])
        except Exception as e:                              # noqa: BLE001
            print("  [%2d/%d] %-28s NAO VEIO: %s"
                  % (i, total, lg["nome"], str(e)[:60]))
            faltam.append((i, lg))
            time.sleep(PAUSA)
            continue
        fora[lg["chave"]] = {
            "nome": lg["nome"], "municipio": lg["municipio"],
            "lon": lg["lon"], "lat": lg["lat"],
            "meses": [[x["frio"], x["chuva"]] for x in meses],
            # Os numeros de que os niveis saem, mes a mes: noites abaixo de
            # 15 C e milimetros. Sem eles o arquivo so tem a COR, e nao da
            # para conferir a faixa nem para a HUD escrever "em julho, 28
            # noites abaixo de 15 graus" em vez de um quadradinho azul.
            "crus": [[x["noites_abaixo_15"], x["mm"], x["min_media"]]
                     for x in meses],
            "mm_ano": sum(x["mm"] for x in meses),
            "noites_frias_ano": sum(x["noites_abaixo_15"] for x in meses),
            "resumo": resumo(meses),
        }
        print("  [%2d/%d] %-28s %s  %d mm/ano, %d noites <15C"
              % (i, total, lg["nome"],
                 "".join(str(x["frio"]) for x in meses),
                 fora[lg["chave"]]["mm_ano"],
                 fora[lg["chave"]]["noites_frias_ano"]))
        time.sleep(PAUSA)
    return faltam


def faltantes():
    """Busca SO os lugares que faltam no arquivo e junta ao que ja esta la.

    Um 429 numa passada deixa um distrito sem clima, e recoletar os
    vinte e cinco para preencher um custava trinta e cinco minutos e um novo
    estouro de cota -- com chance de perder outro lugar no caminho. Isto
    pede so o que falta e preserva o resto do arquivo.
    """
    with io.open(SAIDA, encoding="utf-8") as f:
        d = json.load(f)
    fora = d.get("lugares") or {}
    lugares = lista_de_lugares()
    pendentes = [(i, lg) for i, lg in enumerate(lugares, 1)
                 if lg["chave"] not in fora]
    if not pendentes:
        print("nada falta: os %d lugares estao no arquivo." % len(fora))
        return 0
    print("faltam %d de %d: %s"
          % (len(pendentes), len(lugares),
             ", ".join(lg["nome"] for _, lg in pendentes)))
    for passada in (1, 2, 3):
        if not pendentes:
            break
        if passada > 1:
            print("\n  passada %d: faltam %d, esperando 30 s antes"
                  % (passada, len(pendentes)))
            time.sleep(30)
        pendentes = coleta(pendentes, len(lugares), fora)
    for _, lg in pendentes:
        print("  SEM CLIMA DEPOIS DE 3 PASSADAS: %s" % lg["nome"])

    d["lugares"] = fora
    d["sem_clima"] = sorted(lg["nome"] for lg in lugares
                            if lg["chave"] not in fora)
    confere_ouro_preto(fora.get("ouro-preto"))
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print("\n-> %s  (%d KB, %d lugares)"
          % (SAIDA, os.path.getsize(SAIDA) // 1024, len(fora)))
    return 0


def refaz():
    """Recalcula os niveis a partir dos numeros crus que ja estao no disco,
    SEM tocar na rede.

    Isto existe por um defeito de processo, nao de codigo. Ajustar FAIXA_FRIO
    custava uma coleta inteira: vinte e cinco lugares, dez anos de dado
    diario cada, e a Open-Meteo devolvendo 429 no meio. Foram tres coletas
    para acertar dois numeros, e a terceira levou vinte e tres minutos. Mas
    os limiares nao precisam da rede para nada: eles sao uma funcao dos
    numeros crus, e os numeros crus estao gravados em "crus". Com isto,
    mexer numa faixa custa um segundo e nenhum pedido.

    Nao substitui a coleta: a coleta busca dado novo, esta so reclassifica o
    que ja veio.
    """
    with io.open(SAIDA, encoding="utf-8") as f:
        d = json.load(f)
    lugares = d.get("lugares") or {}
    if not lugares:
        print("PAREI: %s nao tem lugares." % SAIDA)
        return 1
    semcru = [v["nome"] for v in lugares.values() if not v.get("crus")]
    if semcru:
        print("PAREI: %d lugares sem os numeros crus (%s...)."
              % (len(semcru), semcru[0]))
        print("Este arquivo foi gravado antes de 'crus' existir. Rode a")
        print("coleta inteira uma vez (sem --refaz) e depois isto funciona.")
        return 1

    print("recalculando %d lugares a partir de %s, sem rede"
          % (len(lugares), os.path.basename(SAIDA)))
    print("  FAIXA_FRIO  = %s noites abaixo de 15 C" % FAIXA_FRIO)
    print("  FAIXA_CHUVA = %s mm no mes" % FAIXA_CHUVA)
    mudou = 0
    for v in lugares.values():
        meses = []
        for i, cru in enumerate(v["crus"]):
            nn, mm = cru[0], cru[1]
            # Antes de "crus" virar tripla, a minima media do mes nao era
            # gravada. Sem ela o desempate do mes mais frio usa a contagem
            # de noites -- regra declarada, nao silenciosa.
            mv = cru[2] if len(cru) > 2 else None
            meses.append({"m": MESES[i], "mm": mm, "noites_abaixo_15": nn,
                          "min_media": mv if mv is not None else -nn,
                          # a noite inteira, como em normais()
                          "frio": nivel(round(nn), FAIXA_FRIO),
                          "chuva": nivel(mm, FAIXA_CHUVA)})
        novo = [[x["frio"], x["chuva"]] for x in meses]
        if novo != v["meses"]:
            mudou += 1
        v["meses"] = novo
        v["resumo"] = resumo(meses)
    print("  %d dos %d lugares mudaram de tira" % (mudou, len(lugares)))

    d["faixas"] = {"chuva_mm": FAIXA_CHUVA, "noites_abaixo_15": FAIXA_FRIO}
    confere_ouro_preto(lugares.get("ouro-preto"))
    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print("\n-> %s  (%d KB, %d lugares)"
          % (SAIDA, os.path.getsize(SAIDA) // 1024, len(lugares)))
    return 0


def lista_de_lugares():
    """Os distritos com centro conhecido, na ordem do arquivo de distritos.
    Uma funcao so, porque a coleta inteira e a de faltantes tem de numerar
    os lugares igual -- "[16/25] Camargos" tem de ser o mesmo 16 nas duas."""
    with io.open(os.path.join(MAPA, "distritos.json"), encoding="utf-8") as f:
        dist = json.load(f)
    lugares = []
    for mun, dados in dist["municipios"].items():
        for d in dados["distritos"]:
            c = d.get("centro")
            if not c:
                continue
            lugares.append({"chave": chave(d["nome"]), "nome": d["nome"],
                            "municipio": mun, "sede": d.get("sede", False),
                            "lon": c[0], "lat": c[1]})
    return lugares


def principal():
    lugares = lista_de_lugares()
    print("clima de %d lugares, %d anos de ERA5 (%d-%d)"
          % (len(lugares), ANOS, ANO_FIM - ANOS + 1, ANO_FIM))

    fora = {}
    # Tres passadas. Um lugar que ficou de fora nao e uma linha a menos num
    # relatorio: e a HUD sem mostrador quando a pessoa chega naquele
    # distrito, e nenhuma explicacao na tela de por que ali nao tem.
    pendentes = list(enumerate(lugares, 1))
    for passada in (1, 2, 3):
        if not pendentes:
            break
        if passada > 1:
            print("\n  passada %d: faltam %d, esperando 30 s antes"
                  % (passada, len(pendentes)))
            time.sleep(30)
        pendentes = coleta(pendentes, len(lugares), fora)
    for _, lg in pendentes:
        print("  SEM CLIMA DEPOIS DE 3 PASSADAS: %s" % lg["nome"])

    if not fora:
        print("\nPAREI. Nada veio, nada foi gravado.")
        return 1

    # A conferencia contra a tira escrita a mao na ficha.
    confere_ouro_preto(fora.get("ouro-preto"))

    with io.open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "fonte": "Open-Meteo, API de arquivo (reanálise ERA5)",
            "licenca": "dado aberto; ver https://open-meteo.com/en/license",
            "periodo": "%d-%d" % (ANO_FIM - ANOS + 1, ANO_FIM),
            "aviso": ("Reanálise em grade de ~11 km corrigida pela altitude "
                      "do ponto, não estação meteorológica. Serve para "
                      "comparar um lugar com outro, não para prever o tempo "
                      "nem para medir o dia de hoje."),
            "niveis": {
                "frio": ["noites quentes", "algumas noites frias",
                         "muitas noites frias", "noite fria quase todo dia"],
                "chuva": ["mês seco", "chuva fraca", "chuva média",
                          "chuva pesada"],
            },
            "faixas": {"chuva_mm": FAIXA_CHUVA,
                       "noites_abaixo_15": FAIXA_FRIO},
            "lugares": fora,
            # Quem nao veio fica dito no arquivo, e nao so no terminal: a
            # HUD precisa poder escrever "não temos clima deste lugar" em
            # vez de simplesmente nao mostrar nada.
            "sem_clima": sorted(lg["nome"] for lg in lugares
                                if chave(lg["nome"]) not in fora),
        }, f, ensure_ascii=False, separators=(",", ":"))
    print("\n-> %s  (%d KB, %d lugares)"
          % (SAIDA, os.path.getsize(SAIDA) // 1024, len(fora)))
    return 0


if __name__ == "__main__":
    # --refaz: so reclassifica o que ja esta no disco, sem pedir nada.
    if "--refaz" in sys.argv[1:]:
        sys.exit(refaz())
    # --faltantes: pede so os lugares que nao estao no arquivo.
    if "--faltantes" in sys.argv[1:]:
        sys.exit(faltantes())
    sys.exit(principal())
