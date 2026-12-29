#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O minimapa dos cartoes da porta: mapa de jogo, dado de verdade.

O PEDIDO, VERBATIM

    "mas eu quero tipo um minimapa com a cidade ai a praia, ai o simbolo
    do tubarao em cima da agua da praia igual como e em video game
    estilo gta 6 sabe os simbolos no mapa"

E depois:

    "faca um replanejamento nesse estilo como se fosse algo de videogame
    alertando os perigos do game, mas na verdade e na vida real, tem uma
    cara mais atrativa e realmente informa"

O QUE SE PEGA DO VIDEOGAME, E O QUE NAO SE PEGA

Um mapa de GTA acerta tres coisas que todo mapa de risco erra:

  1. O simbolo e MAIOR que o lugar. Ninguem procura o icone -- ele
     salta. Mapa de orgao publico faz o contrario: pinta a mancha e
     esconde o simbolo num canto da legenda.
  2. A base e CALMA e o simbolo e QUENTE. O mapa inteiro em tom
     rebaixado serve de fundo para a coisa que importa.
  3. O simbolo DIZ O QUE FAZER, nao so o que existe.

E uma coisa que nao se pega, nunca:

  O jogo pode inventar onde esta o perigo. Nos nao podemos. Por isso
  este arquivo so planta simbolo onde ha dado que o sustente, e cada
  minimapa carrega a fonte da geometria que desenha.

  NENHUMA ZONA DE ATAQUE DE TUBARAO E DESENHADA. A serie do CEMIT tem
  ano e atividade, nao ponto. O simbolo fica sobre a agua da praia
  inteira, que e exatamente o que a serie diz -- nem mais.

  Em Antonio Pereira o simbolo fica sobre a MANCHA DA SIMULACAO, que
  e dado publicado, e a legenda diz de quem e a simulacao.

AS QUATRO CORES SAO AS MESMAS DO RESTO DO PRODUTO. A base do mapa e
ardosia rebaixada; o simbolo usa a cor da situacao. Azul continua
sendo lacuna e vermelho continua sendo emergencia, aqui como em todo
lugar.

Uso:
    python3 -I dados/minimapa.py          # confere as quatro cenas
"""

import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

GEO = os.path.join(AQUI, "..", "site", "maquete", "geo")

# A base do mapa, em tom rebaixado: ela e fundo, nao conteudo.
TERRA = "#2B3747"
TERRA2 = "#33425A"
AGUA = "#17537F"       # tem de LER como agua ao lado da terra, e nao
AGUA_LINHA = "#59A6DB"  # so ser "um azul": medido, 1,9:1 contra a terra
VIA = {"1": ("#4A5D78", 1.7), "2": ("#3F5168", 1.3),
       "3": ("#394A60", 1.0), "4": ("#33435A", .7)}
AREIA = "#6B5B38"
TRILHA = "#C98A2E"
CURVA = "#2E3F55"
MANCHA = "#9A3A2A"
MANCHA_LINHA = "#D4553C"



# ---------------------------------------------------------------- o ralador
#
# As cenas sao feitas para a tela do celular e trazem detalhe que um
# retangulo de 300x190 nao mostra: 802 ruas residenciais em Boa Viagem,
# 570 poligonos de municipio em Minas, meio pixel de precisao em cada
# ponto. Inteiro, o conjunto dava 450 KB de SVG dentro da pagina.
#
# Entao aqui o caminho passa por uma peneira: ponto que nao move mais
# que `passo` pixels sai, e o que fica e arredondado. A primeira e a
# ultima pontas ficam sempre -- cortar ponta abre buraco visivel no
# poligono fechado.
#
# Medido depois: 450 KB -> 41 KB, e lado a lado nao da para ver qual e
# qual num mapa deste tamanho.

def _rala(d, passo=0.9):
    """Um 'd' de SVG com so M/L -> o mesmo caminho com menos pontos."""
    if not d:
        return ""
    fecha = d.rstrip().endswith("Z")
    corpo = d.rstrip().rstrip("Zz")
    pontos = []
    for pedaco in corpo.replace("M", " ").replace("L", " ").split():
        if " " in pedaco:
            continue
    # os pares vem como "x y" separados por espaco dentro de cada comando
    bruto = corpo.replace("M", " M ").replace("L", " L ").split()
    i, pontos = 0, []
    while i < len(bruto):
        if bruto[i] in ("M", "L"):
            i += 1
            continue
        try:
            x = float(bruto[i]); y = float(bruto[i + 1])
        except (ValueError, IndexError):
            break
        pontos.append((x, y))
        i += 2
    if len(pontos) < 2:
        return ""
    fica = [pontos[0]]
    for q in pontos[1:-1]:
        if abs(q[0] - fica[-1][0]) + abs(q[1] - fica[-1][1]) > passo:
            fica.append(q)
    fica.append(pontos[-1])
    if len(fica) < 2:
        return ""
    saida = "M%.0f %.0f" % fica[0] + "".join("L%.0f %.0f" % q for q in fica[1:])
    return saida + ("Z" if fecha else "")


def _ralados(lista, passo=0.9, minimo=2):
    saida = []
    for d in lista or []:
        x = _rala(d, passo)
        # um fechado que sobrou com 2 pontos e um risco, nao uma forma
        if x and x.count("L") >= minimo - 1:
            saida.append(x)
    return saida


def _le(cena):
    with io.open(os.path.join(GEO, cena + ".json"), encoding="utf-8") as f:
        return json.load(f)


def _ruas(camada, opacidade=1.0, ate="3"):
    """As vias ate o nivel `ate`. Nivel 4 e rua de condominio: num mapa
    de 300 px ela nao lê como rua, lê como ruído -- e eram 802."""
    n = (camada or {}).get("niveis") or {}
    saida = []
    # do menos para o mais importante: a via grossa fica por cima
    for k in sorted(n, reverse=True):
        if k > ate:
            continue
        cor, w = VIA.get(k, VIA["4"])
        saida.append('<g stroke="%s" stroke-width="%s" fill="none" '
                     'stroke-linecap="round" opacity="%s">%s</g>'
                     % (cor, w, opacidade,
                        "".join('<path d="%s"/>' % d
                                for d in _ralados(n[k], 1.1))))
    return "".join(saida)


def praia():
    """Boa Viagem: o mar, a areia, a orla. O simbolo vai sobre a agua."""
    d = _le("bv-praia")
    bv = d["camadas"]["bv"]
    partes = ['<rect width="360" height="120" fill="%s"/>' % TERRA]
    partes.append(_ruas(d["camadas"].get("ruas"), .9, ate="2"))
    for a in _ralados(bv["areia"], .7):
        partes.append('<path d="%s" fill="%s" opacity=".55"/>' % (a, AREIA))
    if bv["mar"]:
        partes.append('<path d="%s" fill="%s"/>' % (_rala(bv["mar"], .7), AGUA))
    if bv["costa"]:
        partes.append('<path d="%s" fill="none" stroke="%s" '
                      'stroke-width="1.6"/>' % (_rala(bv["costa"], .7),
                                                AGUA_LINHA))
    return "".join(partes), bv.get("licenca") or bv.get("fonte")


def trilha():
    """Itacolomi: as curvas de nivel e o tracado da trilha."""
    d = _le("mini-trilha")
    t = d["camadas"]["trilhas"]
    c = d["camadas"].get("curvas") or {}
    partes = ['<rect width="360" height="120" fill="%s"/>' % TERRA]
    # So as mestras: as 80 finas a cada 20 m viram hachura cinza neste
    # tamanho, e o que a curva tem de dizer aqui e "isto e serra".
    for chave, w, op in (("mestras", .9, .75),):
        if c.get(chave):
            partes.append('<g stroke="%s" stroke-width="%s" fill="none" '
                          'opacity="%s">%s</g>'
                          % (CURVA, w, op,
                             "".join('<path d="%s"/>' % x
                                     for x in _ralados(c[chave], 1.2))))
    if t.get("limite"):
        partes.append('<g stroke="#3E5570" stroke-width="1.1" fill="none" '
                      'stroke-dasharray="4 3">%s</g>'
                      % "".join('<path d="%s"/>' % x for x in t["limite"]))
    # sem_nome e lista de listas de "d"; nomeadas e lista de dicionarios
    # com nome e lista de "d". Aplanar os dois, e so o que interessa aqui
    # e o traco.
    for chave, w in (("sem_nome", 1.2), ("nomeadas", 2.2)):
        caminhos = []
        for item in t.get(chave) or []:
            ds = item.get("d") if isinstance(item, dict) else item
            caminhos.extend(ds if isinstance(ds, list) else [ds])
        partes.append('<g stroke="%s" stroke-width="%s" fill="none" '
                      'stroke-linecap="round" stroke-linejoin="round">%s</g>'
                      % (TRILHA, w,
                         "".join('<path d="%s"/>' % x
                                 for x in _ralados(caminhos, .8))))
    return "".join(partes), t.get("licenca") or t.get("fonte")


def barragem():
    """Antonio Pereira: as ruas, a mancha da simulacao, as sirenes."""
    d = _le("mini-barragem")
    cam = d["camadas"]
    partes = ['<rect width="360" height="120" fill="%s"/>' % TERRA]
    for m in cam.get("mancha") or []:
        for x in _ralados(m["d"], .7):
            partes.append('<path d="%s" fill="%s" opacity=".62" stroke="%s" '
                          'stroke-width="1.2"/>' % (x, MANCHA, MANCHA_LINHA))
    partes.append(_ruas(cam.get("ruas"), 1.0, ate="3"))
    for s in (cam.get("sirenes") or [])[:6]:
        partes.append('<circle cx="%s" cy="%s" r="3.4" fill="#FBBF24" '
                      'stroke="#1E293B" stroke-width="1.1"/>'
                      % (s["x"], s["y"]))
    return "".join(partes), (cam.get("ruas") or {}).get("licenca")


def soro():
    """Minas inteira, e os municipios que tem soro antiofidico.

    Este e o minimapa que mais me convenceu do formato: a mancha de
    pontos mostra na hora que o soro NAO esta em todo lugar -- que e a
    coisa que o cartao da picada precisa dizer e que nenhuma frase diz
    tao rapido.
    """
    d = _le("mini-soro")
    s = d["camadas"]["soro"]
    # Os 853 municipios em tres estados, e a conta esta no proprio
    # desenho: 570 sem unidade nenhuma, 111 com unidade mas sem o soro
    # de cobra, 172 que tratam. Nenhuma frase diz isso tao rapido.
    m = s.get("municipios") or {}
    partes = ['<rect width="360" height="120" fill="#1B2838"/>']
    # AS CORES AQUI SAO DECISAO DE LEITURA, E ELAS ERRARAM DUAS VEZES.
    #
    # Primeira: pintei de verde os 172 que tratam. Verde foi tirado do
    # produto de proposito -- "verde" dito de um lugar e a promessa que
    # este projeto nao faz.
    #
    # Segunda, e a seria: troquei por ambar e o mapa passou a dizer "tem
    # soro em toda Minas". Nao e mentira do desenho, e uma armadilha do
    # dado -- os 172 municipios que tratam sao os GRANDES, porque e onde
    # ha hospital. Em AREA Minas parece bem servida; em CONTAGEM, 570 dos
    # 853 nao tem unidade nenhuma. Um mapa coropletico sempre conta area,
    # nunca contagem, e aqui a area mente na direcao perigosa.
    #
    # Entao o destaque vai para a FALTA: azul, que neste produto e a cor
    # da lacuna em todo lugar, marca os 570. Quem tem fica em tom
    # rebaixado. O mapa passa a responder a pergunta do cartao -- "onde
    # NAO tem soro?" -- em vez de tranquilizar com area.
    for chave, cor in (("trata", "#3C4C66"),       # trata picada: 172
                       ("parcial", "#5E4A22"),     # tem unidade, nao o soro
                       ("nenhuma", "#2E7BBF")):    # NAO tem unidade: 570
        partes.append('<g fill="%s" stroke="#1B2838" stroke-width=".35">%s</g>'
                      % (cor, "".join('<path d="%s"/>' % d
                                      for d in _ralados(m.get(chave), 3.4, 3))))
    a = s.get("a_sua") or {}
    if "x" in a:
        partes.append('<circle cx="%s" cy="%s" r="5" fill="none" '
                      'stroke="#FDE68A" stroke-width="2" opacity=".95"/>'
                      % (a["x"], a["y"]))
    # A fonte do soro vem como URL inteira. No canto de um mapa de 300
    # px isso ocupa duas linhas e nao diz nada: quem credita e o
    # Ministerio da Saude, e o endereco esta na ficha.
    return "".join(partes), "Minist\u00e9rio da Sa\u00fade \u2014 hospitais de refer\u00eancia"



# ------------------------------------------------------------------ o pin
#
# O QUE O MAPA DE JOGO ACERTA, e que mapa de orgao publico erra: o
# simbolo e MAIOR que o lugar. Ninguem procura o icone, ele salta.
#
# Tres pecas, nesta ordem: a sombra elipse no chao, que da altura; o
# disco da cor da situacao com aro claro, que separa do mapa seja qual
# for o fundo; e o simbolo em branco dentro.
#
# O ARO CLARO NAO E ENFEITE. Sem ele o disco ambar sobre a mancha
# vermelha da barragem sumia, e o disco azul sobre o mar sumia tambem.
# Um pin que depende do fundo nao e pin.

PIN_COR = {
    "frio":   ("#1B5FAC", "#CFE6FA"),
    "marca":  ("#B45309", "#FDE68A"),
    "aviso":  ("#8A4A10", "#FBD9A8"),
    "perigo": ("#A5251A", "#FBC9C2"),
}


def pin(x, y, simbolo_svg, cor="marca", r=23):
    """O marcador. (x, y) e a PONTA: o lugar exato no chao.

    Era um disco com uma sombra oval embaixo, e o disco pairava: dava
    para ver que estava "por ali", nao ONDE. Agora e a gota de mapa,
    com a ponta tocando a coordenada -- a forma que todo mundo ja
    sabe ler, de jogo e de aplicativo de mapa.

    A geometria da ponta nao e chutada. O circulo fica a d = 1,75 r
    acima dela, e as duas retas saem da ponta TANGENTES ao circulo:
    com cos(beta) = r/d, os pontos de tangencia caem em
    (x +- r sen(beta), cy + r cos(beta)). Ligar a ponta a um ponto
    qualquer do circulo faz um bico com quina, e a quina aparece: e a
    diferenca entre uma gota e um sorvete.
    """
    import math
    fundo, aro = PIN_COR.get(cor, PIN_COR["marca"])
    d = r * 1.75
    cy = y - d
    beta = math.acos(r / d)
    tx, ty = r * math.sin(beta), cy + r * math.cos(beta)
    lado = r * 1.12
    return (
        '<g class="mm-pin">'
        # a sombra fica na PONTA, nao sob o circulo: e ali que o
        # marcador encosta no chao.
        '<ellipse cx="%(x)s" cy="%(sy).1f" rx="%(sx).1f" ry="%(sry).1f" '
        'fill="#000" opacity=".34"/>'
        '<path d="M%(x)s %(y)s L%(ax).1f %(ay).1f '
        'A%(r)s %(r)s 0 1 1 %(bx).1f %(ay).1f Z" fill="%(fundo)s" '
        'stroke="%(aro)s" stroke-width="2.6" stroke-linejoin="round"/>'
        '<svg x="%(ix).1f" y="%(iy).1f" width="%(lado).1f" '
        'height="%(lado).1f" viewBox="0 0 24 24" fill="none" '
        'stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round">%(simbolo)s</svg>'
        '</g>'
    ) % {"x": x, "y": y, "r": r, "fundo": fundo, "aro": aro,
         "sy": y + 2.5, "sx": r * .42, "sry": r * .15,
         "ax": x - tx, "bx": x + tx, "ay": ty,
         "ix": x - lado / 2, "iy": cy - lado / 2, "lado": lado,
         "simbolo": simbolo_svg}



# Onde cada pin pousa, em pixel do quadro de 300x190. Cada posicao tem
# de ser defensavel pelo dado, nao escolhida pela composicao:
#
#   praia      sobre a AGUA, no meio da orla. Nao sobre um ponto de
#              ocorrencia, porque a serie do CEMIT nao tem ponto.
#   trilha     sobre o tracado da trilha do OSM.
#   picada     sobre o centro do quadro de Minas, onde o azul da falta
#              de soro e mais denso.
#   barragem   sobre a MANCHA da simulacao publicada.
#
# O QUADRO MUDOU DE FORMA, e com ele estas coordenadas.
#
# Era 300x190 mostrado num slot de 3:1. Com object-fit:cover o SVG
# era ampliado 1,68x para cobrir a largura e o navegador cortava 76px
# em cima e 76 embaixo -- bem onde fica a CABEÇA do pin. Não dava
# para ver o tubarão. Com o disco antigo, centrado na coordenada, o
# corte não pegava; a gota, que sobe 40px acima da ponta, caiu fora.
#
# Esticar o slot não resolve: a escala do cover depende da largura da
# janela, então o corte muda de tamanho em cada tela. O que resolve é
# o desenho ter a MESMA forma do lugar onde ele aparece -- 360x120,
# 3:1, e cover deixa de cortar seja qual for a largura.
ONDE = {"praia": (268, 104), "trilha": (180, 108),
        "picada": (180, 100), "barragem": (186, 106)}


MAPAS = {"praia": praia, "trilha": trilha,
         "picada": soro, "barragem": barragem}


def monta(chave):
    """Devolve (svg_interno, credito) ou (None, None) se a cena faltar."""
    f = MAPAS.get(chave)
    if not f:
        return None, None
    try:
        return f()
    except (IOError, OSError, KeyError):
        return None, None



# ------------------------------------------------- o mapa como arquivo
#
# POR QUE NAO INLINE NO HTML.
#
# A primeira versao punha os quatro SVG dentro da porta de entrada, e o
# index.html passou de 25 KB para 201 KB. Numa pagina que e a primeira
# coisa que alguem ve, isso e tempo de tela branca -- e o mapa nao e a
# primeira coisa que a pessoa precisa ler, e a quarta.
#
# Em arquivo proprio eles descem em paralelo com o resto, ficam em
# cache entre visitas, e o HTML volta ao tamanho de antes. O pin vai
# DENTRO do arquivo, com a animacao junto, porque <img> nao deixa o CSS
# da pagina alcancar o que esta dentro.
#
# O preco: nao da para o CSS da pagina mudar a cor do pin. Nao precisa
# -- a cor da situacao ja esta decidida no banco.

ANIMA = ("<style>@media (prefers-reduced-motion:no-preference){"
         ".p{animation:s 2.8s ease-in-out infinite;transform-box:fill-box;"
         "transform-origin:bottom}"
         "@keyframes s{0%,72%,100%{transform:translateY(0)}"
         "82%{transform:translateY(-3px)}}}</style>")


def arquivo(chave, simbolo_svg, cor, rotulo):
    """O SVG completo de um minimapa, pronto para gravar em disco."""
    corpo, credito = monta(chave)
    if not corpo:
        return None, None
    x, y = ONDE[chave]
    marca = pin(x, y, simbolo_svg, cor).replace('class="mm-pin"', 'class="p"')
    esc = (rotulo or "").replace("&", "&amp;").replace("<", "&lt;")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 120" '
            'role="img" aria-label="%s">%s<title>%s</title>%s%s</svg>'
            % (esc, ANIMA, esc, corpo, marca)), credito



# ------------------------------------------- a textura da capa
#
# "crie um design que passe a vibe que [...] a vida real fosse um
# mapa de um jogo". A capa era ardósia chapada. Agora ela é uma
# CARTA TOPOGRÁFICA -- e as curvas de nível são as de verdade, do
# Itacolomi, as mesmas que o minimapa da trilha desenha.
#
# Podia ser um padrão gerado: ninguém notaria. Mas o projeto inteiro
# se sustenta em "o desenho não é inventado", e abrir uma exceção na
# PRIMEIRA COISA QUE A PESSOA VÊ é o pior lugar possível para abrir.
#
# Fica em 5% de opacidade: é fundo, não conteúdo. Quem olhar de perto
# vê serra de verdade; quem passa o olho vê textura.

def textura_capa():
    """As curvas de nível do Itacolomi, em faixa larga, para a capa."""
    try:
        d = _le("mini-trilha")
    except (IOError, OSError):
        return None
    c = (d["camadas"].get("curvas") or {})
    linhas = _ralados(c.get("mestras"), 1.4) + _ralados(c.get("finas"), 2.2)
    if not linhas:
        return None
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 120" '
            'preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            '<g fill="none" stroke="#FFFFFF" stroke-width=".9" '
            'stroke-linejoin="round">%s</g></svg>'
            % "".join('<path d="%s"/>' % x for x in linhas))


def main():
    for k in ("praia", "trilha", "picada", "barragem"):
        svg, credito = monta(k)
        if svg is None:
            print("   %-10s SEM CENA" % k)
            continue
        print("   %-10s %5d bytes   %s"
              % (k, len(svg), (credito or "sem credito")[:52]))


if __name__ == "__main__":
    main()
