#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Previsao de tempo e avisos meteorologicos oficiais, do INMET.

POR QUE ISTO EXISTE

A ficha le igual em 3 de janeiro e em 3 de julho. "De outubro a marco,
chove forte" e normal climatica -- verdade sobre o ano, muda de assunto
quando a pessoa esta na rua hoje. E o risco que mais atinge turista em
Ouro Preto nao e barragem: e chuva forte em cidade de ladeira de pedra.

O INMET publica duas coisas, as duas sem chave e sem cadastro:

  previsao/<codigo IBGE>   5 dias, por turno, com resumo em portugues
  avisos/ativos            aviso oficial em formato CAP, com risco e instrucao

O aviso e o mais valioso dos dois, e e o unico alerta que este projeto pode
repassar sem quebrar a propria regra: ele e ALERTA OFICIAL DE OUTRO ORGAO,
nao risco inferido por nos. A regra proibe promover inferencia nossa a
alerta; repassar o alerta do INMET, com o nome do INMET em cima, e outra
coisa.

POR QUE E CAPTURA NA CONSTRUCAO, E NAO CHAMADA AO VIVO

Medido em 7/12/2026: a resposta do INMET NAO traz cabecalho
`Access-Control-Allow-Origin`. Um navegador em wandermfernandes.github.io
nao consegue chamar apiprevmet3.inmet.gov.br -- o CORS barra antes de sair.
Chamada ao vivo exigiria um servidor nosso no meio, e o projeto inteiro e
estatico e roda de pendrive sem rede.

Entao o dado e capturado aqui e carrega a HORA em que foi capturado.

A VALIDADE QUE SE APAGA SOZINHA

Previsao velha e PIOR que nenhuma previsao: "pancadas de chuva a tarde" lido
tres dias depois do que foi dito e uma frase que mente com cara de dado. Por
isso o arquivo grava `obtido_em` e `validade_h`, e a pagina so mostra o bloco
enquanto ele e novo. Passou da validade, o bloco some e a normal climatica
-- que nunca envelhece -- fica sozinha, como era antes.

Nao e precaucao exagerada: e a diferenca entre uma demo que envelhece calada
e um arquivo que sabe quando parar de falar.

O PESO

A resposta crua tem 275 KB para UM municipio, porque cada turno embute o
icone como PNG em base64. O icone e descartado: fica o `cod_icone`, que e o
numero, e a pagina desenha o que quiser com ele. Sobra ~1 KB por municipio.

    python3 -I dados/previsao.py
    python3 -I dados/previsao.py --municipios 3112802=Capitólio \\
            --saida site/maquete/dados/previsao-capitolio.json
"""

import datetime
import io
import json
import os
import re
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "mapa", "previsao.json")

PREVISAO = "https://apiprevmet3.inmet.gov.br/previsao/{cod}"
AVISOS = "https://apiprevmet3.inmet.gov.br/avisos/ativos"
UA = "sinal-verde-mapa-de-risco/1.0"

# Os mesmos tres do piloto. O codigo e o do IBGE, e e a chave que o aviso
# tambem usa -- por isso da para cruzar os dois sem casar nome de cidade,
# que e onde acento e "d'Agua" costumam derrubar o cruzamento.
MUNICIPIOS = {
    "3146107": "Ouro Preto",
    "3140001": "Mariana",
    "3115359": "Catas Altas",
}

# Quanto tempo a previsao vale na tela. 36 h cobre "capturei ontem a noite,
# apresento amanha de manha" e nao cobre "capturei na semana passada".
VALIDADE_H = 36


def opcoes(argv):
    """--municipios '3112802=Capitolio,...' e --saida <arquivo>.

    Sem argumento nenhum, nada muda: roda os tres do piloto e grava em
    mapa/previsao.json, como sempre. As opcoes existem para capturar um
    municipio que NAO e do piloto sem sujar o arquivo do site -- a maquete
    precisa de Capitolio, e Capitolio nao tem ficha nem mapa aqui.
    """
    def pega(nome, padrao):
        return argv[argv.index(nome) + 1] if nome in argv else padrao

    municipios = MUNICIPIOS
    crus = pega("--municipios", None)
    if crus:
        municipios = {}
        for par in crus.split(","):
            cod, _, nome = par.partition("=")
            cod, nome = cod.strip(), nome.strip()
            if not (cod.isdigit() and len(cod) == 7 and nome):
                raise SystemExit("--municipios quer 'codigoIBGE=Nome', "
                                 "separados por virgula; veio %r" % par)
            municipios[cod] = nome
    return municipios, pega("--saida", SAIDA)

# Campos que ficam de cada turno. Tudo o mais e icone em base64.
CAMPOS = ("resumo", "temp_max", "temp_min", "int_vento", "dir_vento",
          "cod_icone", "umidade_max", "umidade_min")


def baixa(url, tentativas=4):
    """O INMET derruba conexao de vez em quando (visto em 7/12/2026:
    'Recv failure: Connection reset by peer' no segundo municipio de tres).
    Nao e erro de rota nem de codigo: e a mesma URL que respondeu antes."""
    ultimo = ""
    for n in range(tentativas):
        if n:
            time.sleep(2 * n)
        p = subprocess.run(["curl", "-sS", "-A", UA, "--max-time", "90", url],
                           capture_output=True)
        if p.returncode != 0:
            ultimo = p.stderr.decode()[:200].strip()
            print(f"      (tentativa {n + 1} falhou: {ultimo})")
            continue
        try:
            return json.loads(p.stdout)
        except ValueError:
            ultimo = "resposta nao era JSON: " + p.stdout[:160].decode(
                "utf-8", "replace")
            print(f"      (tentativa {n + 1}: {ultimo})")
    raise SystemExit(f"desisti de {url}\n  {ultimo}")


def enxuga_previsao(bruto, cod):
    """Tira os icones em base64 e devolve so o que a tela usa.

    O INMET muda de FORMA no meio da resposta, e isso custou uma rodada:
    os dois primeiros dias vem partidos em manha/tarde/noite, e os tres
    seguintes vem chapados, com os campos do tempo direto no dia. Ler so o
    primeiro formato nao da erro -- da um arquivo com dois dias em vez de
    cinco, calado. Aqui os dois viram a mesma coisa: dia -> turno -> campos,
    com o turno chamado "dia" quando a fonte nao separa.
    """
    por_dia = bruto.get(cod) or {}
    saida = {}
    for dia, v in por_dia.items():
        if not isinstance(v, dict):
            continue
        limpo = {}
        if any(t in v for t in ("manha", "tarde", "noite")):
            for turno in ("manha", "tarde", "noite"):
                t = v.get(turno)
                if isinstance(t, dict):
                    limpo[turno] = {c: t[c] for c in CAMPOS
                                    if t.get(c) not in (None, "")}
        else:
            limpo["dia"] = {c: v[c] for c in CAMPOS if v.get(c) not in (None, "")}
        limpo = {k: d for k, d in limpo.items() if d}
        if limpo:
            saida[dia] = limpo
    return saida


def codigos_do_aviso(a):
    """Os codigos IBGE que um aviso cobre.

    O campo `municipios` e uma STRING gigante, com milhares de cidades
    separadas por virgula, cada uma no formato "Nome - UF (codigo)". Em
    7/12/2026 um unico aviso de chuva cobria quinze estados. Ler o codigo
    por expressao regular e mais barato e mais seguro que partir por virgula:
    ha nome de cidade com virgula no meio.
    """
    texto = str(a.get("municipios") or "")
    cods = set(re.findall(r"\((\d{7})\)", texto))
    for g in (a.get("geocodes") or []):
        cods.add(str(g))
    return cods


def nossos_avisos(bruto):
    saida = []
    for quando in ("hoje", "futuro"):
        for a in (bruto.get(quando) or []):
            cods = codigos_do_aviso(a)
            atinge = sorted(c for c in MUNICIPIOS if c in cods)
            if not atinge:
                continue
            # `riscos` e `instrucoes` vem ora como lista, ora como texto,
            # no mesmo endereco e no mesmo dia. Uma unica funcao para os
            # dois: a diferenca nao diz nada e nao vale um ramo no codigo.
            def frase(v):
                if isinstance(v, list):
                    v = " ".join(str(x) for x in v)
                return (str(v or "")).strip() or None
            saida.append({
                "quando": quando,
                "descricao": a.get("descricao"),
                "severidade": a.get("severidade"),
                "cor": a.get("aviso_cor"),
                "inicio": a.get("inicio"),
                "fim": a.get("fim"),
                "riscos": frase(a.get("riscos")),
                "instrucoes": frase(a.get("instrucoes")),
                "municipios": [MUNICIPIOS[c] for c in atinge],
                # A fonte vai junto de cada aviso, e nao so no rodape: este
                # bloco e a unica coisa do projeto que diz "agora", e quem
                # le precisa saber de quem e a palavra.
                "fonte": "INMET",
            })
    return saida


def main():
    global MUNICIPIOS
    MUNICIPIOS, saida = opcoes(sys.argv[1:])
    agora = datetime.datetime.now(datetime.timezone.utc)
    print("1. previsao por municipio")
    previsao = {}
    for cod, nome in MUNICIPIOS.items():
        d = enxuga_previsao(baixa(PREVISAO.format(cod=cod)), cod)
        if not d:
            print(f"   {nome:14s} SEM DADO (o INMET nao devolveu nada)")
            continue
        previsao[nome] = d
        dias = sorted(d.keys())
        primeiro = d[dias[0]]
        turno = primeiro.get("manha") or list(primeiro.values())[0]
        print(f"   {nome:14s} {len(d)} dias  |  hoje: "
              f"{turno.get('resumo', '?')}, "
              f"{turno.get('temp_min', '?')}–{turno.get('temp_max', '?')}°")

    print("\n2. avisos ativos")
    avisos = nossos_avisos(baixa(AVISOS))
    if not avisos:
        print("   nenhum aviso ativo alcanca %s" % (
            "os tres municipios" if len(MUNICIPIOS) == 3
            else "os municipios pedidos"))
    for a in avisos:
        print(f"   [{a['quando']}] {a['descricao']} · {a['severidade']} "
              f"· {a['inicio']} a {a['fim']} · {', '.join(a['municipios'])}")

    if not previsao:
        print("\nPAREI. Sem previsao de nenhum municipio nao ha o que gravar.")
        return 1

    doc = {
        "fonte": "INMET — Instituto Nacional de Meteorologia",
        "licenca": "dado publico, sem chave",
        "obtido_em": agora.replace(microsecond=0).isoformat(),
        "validade_h": VALIDADE_H,
        "aviso": ("Previsao capturada na construcao do site, nao ao vivo: a "
                  "API do INMET nao permite chamada de navegador (sem CORS). "
                  "A pagina esconde este bloco depois de "
                  f"{VALIDADE_H} h, porque previsao velha mente."),
        "previsao": previsao,
        "avisos": avisos,
    }
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    with io.open(saida, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    kb = os.path.getsize(saida) / 1024
    print(f"\n-> {saida}  ({kb:.1f} KB, {len(previsao)} municipios, "
          f"{len(avisos)} avisos)")
    print(f"   vale ate {(agora + datetime.timedelta(hours=VALIDADE_H)).replace(microsecond=0).isoformat()}")
    return 0


sys.exit(main())
