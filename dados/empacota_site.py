#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Empacota as camadas de dados/mapa/ em arquivos .js carregaveis por <script>.

POR QUE .js E NAO fetch() DE .geojson
--------------------------------------
A apresentacao e terca a tarde, numa sala, com WiFi que pode nao existir.
Se o mapa depender de fetch(), ele QUEBRA ao ser aberto por file:// (duplo
clique no arquivo, pendrive, pasta de Downloads): o navegador bloqueia a
requisicao por CORS, mesmo sendo um arquivo ao lado. O erro aparece so no
console, e a tela fica em branco.

Empacotar como `window.SV.camadas['nome'] = {...}` dentro de um <script>
funciona nos dois mundos: file:// e GitHub Pages. Nenhuma requisicao, nenhum
servidor, nenhuma dependencia de rede.

ORCAMENTO
---------
O plano (doc 31) pediu ~600 KB no total. O dado bruto tem 2,1 MB. A solucao
nao e cortar camada: e (a) arredondar coordenada ao que a tela consegue
mostrar e (b) separar em pacotes que carregam sob demanda.

Arredondar resolve quase tudo. Num celular de 375 px de largura mostrando
Minas Gerais inteira (~10 graus de longitude), 1 pixel vale ~0,027 grau.
Guardar 6 casas decimais (~0,1 m) nessa tela e guardar 5 casas de lixo.

ARMADILHA DO ARREDONDAMENTO (e por que fronteira nao abre buraco)
-----------------------------------------------------------------
Dois municipios vizinhos compartilham a mesma linha de fronteira. Se cada um
for simplificado por conta propria (Douglas-Peucker, por exemplo), as duas
versoes da mesma linha divergem e aparece uma fresta branca entre eles.
Arredondamento nao tem esse problema: o mesmo ponto arredonda para o mesmo
valor nos dois poligonos, sempre. Por isso aqui se arredonda e se removem
pontos repetidos em sequencia, em vez de simplificar a geometria.

USO
---
    python3 -I dados/empacota_site.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geocodec

RAIZ = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(RAIZ, "mapa")
SAIDA = os.path.join(os.path.dirname(RAIZ), "site", "dados")

# Casas decimais por pacote. 3 casas = ~110 m, 5 casas = ~1 m.
# A regra: a precisao serve ao zoom em que a camada aparece, nao ao arquivo
# de origem.
PACOTES = [
    # (arquivo.js, casas, [(nome_na_js, arquivo_de_origem), ...])
    ("nucleo.js", 4, [
        ("mg_contorno", "base/mg-contorno.geojson"),
        ("piloto", "base/municipios-piloto.geojson"),
        ("barramentos", "barramentos.geojson"),
        ("localidades", "localidades.geojson"),
    ]),
    ("mg.js", 3, [
        ("mg_municipios", "base/mg-municipios.geojson"),
    ]),
    ("barragens.js", 5, [
        ("zas", "zas.geojson"),
        ("mancha", "mancha-inundacao.geojson"),
        ("rotas", "rotas-fuga.geojson"),
        ("pontos_encontro", "pontos-encontro.geojson"),
        ("sirenes", "sirenes.geojson"),
        ("publico_flutuante", "publico-flutuante.geojson"),
    ]),
    ("contexto.js", 4, [
        ("zss", "zss.geojson"),
        ("pontos_sensiveis", "pontos-sensiveis.geojson"),
    ]),
    ("deslizamento.js", 5, [
        ("deslizamento", "perigo-deslizamento-ouro-preto.geojson"),
    ]),
    ("estruturas.js", 5, [
        ("estruturas_zas", "estruturas-zas.geojson"),
    ]),
]

# Imagens que viram data: URI dentro do .js. So o relevo, por enquanto.
# Vai como pacote e nao como <img src>: assim funciona igual no site e no
# arquivo unico do pendrive, sem requisicao nenhuma -- a mesma razao de
# todo o resto estar em .js (ver o cabecalho).
IMAGENS = [
    ("relevo.js", [
        ("relevo", "relevo.png", "relevo.json"),
    ]),
    # A grade de altura de 50 m usada pelo modo 3D, recortada pelos tres
    # municipios (fora deles o pixel vale 255 = sem dado). Pacote proprio,
    # e so ele: quem nunca liga o 3D nunca baixa estes 415 KB.
    ("relevo3d.js", [
        ("relevo3d", "relevo3d.png", "relevo3d.json"),
    ]),
]

# JSON que entra inteiro, sem mexer na geometria (nao tem geometria).
TABELAS = [
    ("tabelas.js", [
        ("marcadores", "barragens-marcadores.json"),
        ("estabilidade", "anm-estabilidade.json"),
        ("boletins", "anm-boletins.json"),
        ("municipios_atingidos", "municipios-atingidos.json"),
        ("risco_classes", "../riscos/classes-risco-hidrodinamico.json"),
        # A primeira tela do mapa. ~700 bytes, e tem de estar AQUI: e o
        # texto que a pessoa le antes de qualquer camada descer.
        ("porta", "porta.json"),
    ]),
    ("risco.js", [
        ("risco_hidro", "risco-hidrodinamico.json"),
    ]),
    # Os pontos pelos quais a pessoa se acha: igrejas, UFOP, praca, eixos.
    # Pacote proprio porque so entra da escala do municipio para baixo.
    ("cidade.js", [
        ("pontos_cidade", "pontos-cidade.json"),
    ]),
    # As fichas de lugar: os 23 distritos oficiais de Ouro Preto e Mariana
    # com o que cada um tem de risco, calculado em dados/fichas.py a partir
    # dos dados que ja estao aqui. Pacote proprio porque a ficha usa e o
    # mapa nao -- quem so abre o mapa nunca baixa este arquivo.
    ("lugares.js", [
        ("fichas", "fichas.json"),
    ]),
    ("taxonomia.js", [
        ("taxonomia", "../riscos/taxonomia.json"),
        # O balanco de cobertura: 43 riscos, a situacao de cada um e por que
        # nao esta no mapa. Vem no mesmo pacote da taxonomia porque e derivado
        # dela e porque as duas telas que o usam sao as mesmas.
        ("cobertura", "cobertura-riscos.json"),
    ]),
    # O que a HUD do mapa mostra alem do nome: o mostrador de frio e chuva
    # do lugar (normais de dez anos, por ponto) e a grade grossa de
    # altitude, que responde a faixa do que esta na tela. Vao no mesmo
    # pacote dos contornos: sao tres perguntas da mesma caixinha, e separar
    # daria tres requisicoes para desenhar uma coisa so.
    # A previsao tem pacote proprio e nao vai no hud.js porque as DUAS
    # paginas precisam dela, e a ficha nao carrega o hud. 8 KB sozinho e
    # mais barato que a ficha puxar os 80 KB do mostrador de clima so para
    # escrever uma linha sobre hoje.
    ("previsao.js", [
        ("previsao", "previsao.json"),
    ]),
    ("hud.js", [
        ("clima", "clima.json"),
        ("altimetria", "altimetria.json"),
    ]),
]

# Arquivos que nao sao FeatureCollection mas sao cheios de POLILINHA: as
# curvas de nivel e a malha viaria. Entravam inteiros, como tabela, e eram
# os dois maiores pacotes do projeto -- 2 694 KB de curva e 1 310 KB de rua,
# contra 166 KB do pacote das barragens, que passa pelo codec.
#
# O par [lon, lat] escrito em JSON com 4 casas gasta uns 20 caracteres. O
# mesmo par, como delta em varint base64 (o codec que o resto do projeto ja
# usa, e cujo decodificador ja esta na pagina), gasta dois ou tres: uma
# curva de nivel anda devagar, e o delta entre vertices vizinhos cabe quase
# sempre num caractere so. Nao e compressao: e parar de escrever o valor
# absoluto 134 mil vezes.
#
# (nome.js, [(nome_na_js, arquivo, campo_da_lista, casas), ...])
LINHAS = [
    # Pacote separado do sombreado porque vivem em escalas diferentes: o
    # sombreado some quando a tela aperta e a curva so aparece ali. Quem
    # fica na escala do municipio nunca baixa este arquivo.
    ("curvas.js", [("curvas", "curvas.json", "curvas", 4)]),
    # A malha viaria, tambem so abaixo de 13 km.
    ("ruas.js", [("ruas", "ruas.json", "vias", 5)]),
    # Os contornos que a HUD usa para responder "que lugar e este?".
    # Municipio e distrito na mesma lista de pacote, porque a HUD precisa
    # dos dois na mesma pergunta.
    ("hud.js", [("contornos", "contornos.json",
                   ["municipios", "lugares"], 4)]),
]

# Campos de atributo que nao servem para nada na tela e so pesam.
# Mantidos de proposito: nome, codigo, municipio, barragem, classe, descricao,
# populacao, tipo, fonte.
LIXO = {
    "OBJECTID", "Shape_Leng", "Shape_Area", "Shape_Length", "GlobalID",
    "created_us", "created_da", "last_edi_1", "last_edite", "SHAPE_Leng",
    "SHAPE_Area", "Id", "ORIG_FID", "FID", "Join_Count", "TARGET_FID",
}


def arredonda(coords, casas):
    """Arredonda em profundidade e remove pontos repetidos em sequencia."""
    if not coords:
        return coords
    if isinstance(coords[0], (int, float)):
        # um ponto: [lon, lat] (ignora Z, que o KML as vezes traz)
        return [round(coords[0], casas), round(coords[1], casas)]
    saida = [arredonda(c, casas) for c in coords]
    # remove repeticao consecutiva, mas so numa lista de pontos
    if saida and isinstance(saida[0], list) and saida[0] \
            and isinstance(saida[0][0], (int, float)):
        limpo = [saida[0]]
        for p in saida[1:]:
            if p != limpo[-1]:
                limpo.append(p)
        # um anel precisa de pelo menos 4 pontos para ser poligono valido
        if len(limpo) < 2:
            return saida
        return limpo
    return saida


def limpa_props(p):
    return {k: v for k, v in (p or {}).items()
            if k not in LIXO and v not in (None, "", " ")}


def conta_pontos(coords, acc=None):
    if isinstance(coords[0], (int, float)):
        return 1
    return sum(conta_pontos(c) for c in coords)


def codifica_colecao(d, casas):
    """FeatureCollection -> dict compacto, com verificacao de ida e volta.

    Formato: {"p":casas,"f":[{"t":tipo,"s":estrutura,"c":codificado,"d":props}]}
    A geometria de cada feicao e verificada antes de entrar: ver geocodec.
    """
    saida = []
    pior = 0.0
    pontos = 0
    for ft in d.get("features", []):
        g = ft.get("geometry") or {}
        if not g.get("coordinates"):
            continue
        t, e, c = geocodec.codifica_geometria(g, casas)
        pior = max(pior, geocodec.verifica(g, t, e, c, casas))
        lst = []
        geocodec._todos_pontos(g["coordinates"], lst)
        pontos += len(lst)
        item = {"t": t, "c": c}
        if not isinstance(e, int) or e != 1:
            item["s"] = e
        props = limpa_props(ft.get("properties"))
        if props:
            item["d"] = props
        saida.append(item)
    return {"p": casas, "f": saida}, pior, pontos


def principal():
    os.makedirs(SAIDA, exist_ok=True)
    relatorio = []
    saidas = {}

    for nome_js, casas, camadas in PACOTES:
        partes = []
        for chave, origem in camadas:
            caminho = os.path.join(MAPA, origem)
            with open(caminho, encoding="utf-8") as f:
                d = json.load(f)
            bruto = len(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
            pacote, pior, pontos = codifica_colecao(d, casas)
            compacto = json.dumps(pacote, ensure_ascii=False,
                                  separators=(",", ":"))
            partes.append("SV.camadas[%s]=%s;" % (json.dumps(chave), compacto))
            relatorio.append((nome_js, chave, len(pacote["f"]), pontos,
                              bruto, len(compacto), pior))
        acumula(saidas, nome_js, partes)

    for nome_js, imagens in IMAGENS:
        import base64
        partes = []
        for chave, arq_png, arq_meta in imagens:
            caminho = os.path.normpath(os.path.join(MAPA, arq_png))
            if not os.path.exists(caminho):
                print(f"  (pulando {chave}: {arq_png} não existe — "
                      f"rode dados/{chave}.py)")
                continue
            with open(caminho, "rb") as f:
                png = f.read()
            with open(os.path.normpath(os.path.join(MAPA, arq_meta)),
                      encoding="utf-8") as f:
                meta = json.load(f)
            meta["png"] = ("data:image/png;base64," +
                           base64.b64encode(png).decode("ascii"))
            compacto = json.dumps(meta, ensure_ascii=False, separators=(",", ":"))
            partes.append("SV.camadas[%s]=%s;" % (json.dumps(chave), compacto))
            relatorio.append((nome_js, chave, "-", "-", len(png),
                              len(compacto), 0.0))
        if partes:
            acumula(saidas, nome_js, partes)

    for nome_js, listas in LINHAS:
        partes = []
        for chave, origem, campo, casas in listas:
            caminho = os.path.normpath(os.path.join(MAPA, origem))
            with open(caminho, encoding="utf-8") as f:
                d = json.load(f)
            bruto = len(json.dumps(d, ensure_ascii=False,
                                   separators=(",", ":")))
            pontos = 0
            pior = 0.0
            feicoes = 0
            # `campo` pode ser mais de uma lista no mesmo arquivo: os
            # contornos trazem as divisas dos municipios e as dos distritos
            # lado a lado, e as duas sao polilinha.
            campos = [campo] if isinstance(campo, str) else campo
            for nome_campo in campos:
              for item in d.get(nome_campo, []):
                linha = item.pop("l")
                feicoes += 1
                pontos += len(linha)
                if not linha:
                    item["c"] = ""
                    continue
                _, _, cod = geocodec.codifica_geometria(
                    {"type": "LineString", "coordinates": linha}, casas)
                # Ida e volta conferida item a item: uma curva de nivel
                # errada nao da erro nenhum, so desenha o morro no lugar
                # errado, e isso ninguem ve numa revisao.
                volta = geocodec.decodifica_geometria(
                    "LineString", len(linha), cod, casas)["coordinates"]
                for a, b in zip(linha, volta):
                    pior = max(pior, abs(a[0] - b[0]), abs(a[1] - b[1]))
                item["c"] = cod
            d["p"] = casas
            compacto = json.dumps(d, ensure_ascii=False,
                                  separators=(",", ":"))
            partes.append("SV.camadas[%s]=%s;" % (json.dumps(chave), compacto))
            relatorio.append((nome_js, chave, feicoes, pontos,
                              bruto, len(compacto), pior))
        acumula(saidas, nome_js, partes)

    for nome_js, tabelas in TABELAS:
        partes = []
        for chave, origem in tabelas:
            caminho = os.path.normpath(os.path.join(MAPA, origem))
            with open(caminho, encoding="utf-8") as f:
                d = json.load(f)
            compacto = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
            partes.append("SV.camadas[%s]=%s;" % (json.dumps(chave), compacto))
            relatorio.append((nome_js, chave, "-", "-", len(compacto),
                              len(compacto), 0.0))
        acumula(saidas, nome_js, partes)

    for nome_js in sorted(saidas):
        escreve(nome_js, saidas[nome_js])

    print("%-17s %-21s %6s %7s %8s %8s %7s" % (
        "pacote", "camada", "feic", "pontos", "antes KB", "depois", "ganho"))
    for nome_js, chave, nf, pontos, bruto, tam, pior in relatorio:
        g = ("%.1fx" % (bruto / tam)) if tam else "-"
        print("%-17s %-21s %6s %7s %8.1f %8.1f %7s" % (
            nome_js, chave, nf, pontos, bruto / 1024, tam / 1024, g))

    print()
    print("%-17s %9s" % ("PACOTE", "KB"))
    soma = 0
    for nome_js in sorted(set(n for n, *_ in relatorio)):
        kb = os.path.getsize(os.path.join(SAIDA, nome_js)) / 1024
        soma += kb
        print("%-17s %9.1f" % (nome_js, kb))
    print("%-17s %9.1f" % ("TOTAL", soma))

    primeiro = sum(os.path.getsize(os.path.join(SAIDA, n)) / 1024
                   for n in ("nucleo.js", "tabelas.js"))
    print()
    print("Primeira carga (nucleo + tabelas): %.1f KB" % primeiro)
    maior = max((p for *_, p in relatorio))
    print("Pior erro de quantizacao em todas as camadas: %.9f grau" % maior)
    print("(1 quantum a 5 casas = 0,000010 grau = ~1,1 m)")


def acumula(saidas, nome_js, partes):
    """Varias listas podem alimentar o MESMO .js. Sem isto, a segunda
    chamada de escreve() apagava o que a primeira tinha posto la."""
    saidas.setdefault(nome_js, []).extend(partes)


def escreve(nome_js, partes):
    cab = ("// Gerado por dados/empacota_site.py. Nao editar a mao.\n"
           "window.SV=window.SV||{};SV.camadas=SV.camadas||{};\n")
    caminho = os.path.join(SAIDA, nome_js)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(cab)
        f.write("\n".join(partes))
        f.write("\n")


if __name__ == "__main__":
    principal()
