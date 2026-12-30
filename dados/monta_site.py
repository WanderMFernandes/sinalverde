# -*- coding: utf-8 -*-
"""A BARRA DO SITE, UMA SÓ, EM TODA PÁGINA.

Antes disto cada página tinha a sua própria navegação, escrita à mão, e
elas tinham divergido: a maquete listava cinco páginas, a ficha listava
três, e duas páginas não tinham navegação nenhuma -- quem entrava nelas
por um link direto ficava sem saída.

Aqui a barra é escrita UMA vez, em `ABAS`, e este script a enxerta em
todas as páginas, entre marcas que ele mesmo põe. Rodar de novo
substitui o que estava entre as marcas, nunca duplica. Para mudar a
navegação do site inteiro, mude `ABAS` e rode.

Também enxerta o <link> da folha única, com a quantidade certa de "../"
para a profundidade de cada página.

Roda com -I:  python3 -I dados/monta_site.py
"""
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from nome import APP_HTML
RAIZ = os.path.dirname(AQUI)
SITE = os.path.join(RAIZ, "site")

# A navegação do site, em ordem de leitura: o app primeiro, o que
# sustenta o app depois. Cada entrada: (endereço a partir da raiz do
# site, rótulo).
ABAS = [
    ("index.html", "O app"),
    ("maquete/redesenho.html", "As telas"),
    ("mapa.html", "O mapa de verdade"),
    ("ficha.html", "A ficha"),
    ("lacunas.html", "O que falta"),
    ("plano.html", "O plano"),
    ("escuta.html", "O que perguntam"),
    ("relatorio.html", "O relatório"),
    ("maquete/referencia.html", "Como é feito"),
]

ABRE_B, FECHA_B = "<!--barra-->", "<!--/barra-->"
ABRE_L, FECHA_L = "<!--folha-->", "<!--/folha-->"


def _prefixo(rel):
    """Quantos "../" uma página precisa para chegar à raiz do site."""
    fundo = rel.replace(os.sep, "/").count("/")
    return "../" * fundo


def barra(rel):
    """A barra desta página: a aba dela fica marcada, as outras não."""
    pre = _prefixo(rel)
    atual = rel.replace(os.sep, "/")
    itens = []
    for destino, rotulo in ABAS:
        marca = ' aria-current="page"' if destino == atual else ""
        itens.append('<a href="%s%s"%s>%s</a>' % (pre, destino, marca, rotulo))
    return (
        '%s\n<header class="barra">'
        '<a class="nome" href="%sindex.html">%s</a>'
        "<nav>%s</nav></header>\n%s"
        % (ABRE_B, pre, APP_HTML, "".join(itens), FECHA_B)
    )


def folha(rel):
    return '%s<link rel="stylesheet" href="%sapp.css">%s' % (
        ABRE_L, _prefixo(rel), FECHA_L)


def _troca(texto, abre, fecha, novo):
    """Põe `novo` no lugar do bloco entre as marcas, ou devolve None."""
    padrao = re.compile(re.escape(abre) + ".*?" + re.escape(fecha), re.S)
    if padrao.search(texto):
        return padrao.sub(lambda _: novo, texto, count=1)
    return None


def _antes_do_estilo(texto, rel):
    """Deixa o par <!--folha-->...<!--/folha--> antes do primeiro <style>.

    Se já está antes, não mexe. Se está depois, recorta e reinsere: é a
    diferença entre a folha do sistema ser base e ser camada por cima.
    """
    ini = texto.find(ABRE_L)
    fim = texto.find(FECHA_L)
    if ini < 0 or fim < 0:
        return texto
    fim += len(FECHA_L)
    bloco = texto[ini:fim]
    resto = texto[:ini].rstrip("\n") + "\n" + texto[fim:].lstrip("\n")
    estilo = resto.find("<style")
    cabeca = resto.find("</head>")
    # só vale um <style> que esteja DENTRO do head
    if estilo < 0 or (cabeca >= 0 and estilo > cabeca):
        if cabeca < 0:
            return texto
        return resto[:cabeca] + bloco + "\n" + resto[cabeca:]
    return resto[:estilo] + bloco + "\n" + resto[estilo:]


def monta(caminho, rel):
    texto = io.open(caminho, encoding="utf-8").read()
    antes = texto
    impressao = os.path.basename(caminho) in FORA

    # A folha, ANTES do estilo da página -- mas NÃO nas páginas de
    # impressão: o app.css troca família e corpo de texto, e isso muda a
    # altura de uma folha calibrada para os 1123 px de uma A4 a 96 dpi.
    # Foi o que estourou duas folhas da ficha paga, para 1175 e 1164 px.
    #
    # ANTES, e não depois, porque uma folha de sistema é BASE: ela diz o
    # comum e cada página especializa. Vinha por último e ganhava todo
    # empate de especificidade -- em relatorio.html, que abre em tema
    # escuro, o `body{color:var(--tinta)}` do sistema vencia o
    # `body{color:var(--ink)}` da página e deixava texto quase preto
    # sobre fundo quase preto: 1,02:1, a página inteira ilegível.
    #
    # A barra não perde nada com a inversão: as regras dela são
    # `.barra ...`, duas classes, e ganham do seletor nu de uma página
    # em qualquer ordem.
    if impressao:
        novo = _troca(texto, ABRE_L, FECHA_L, ABRE_L + FECHA_L)
        if novo is not None:
            texto = novo
    else:
        novo = _troca(texto, ABRE_L, FECHA_L, folha(rel))
        if novo is not None:
            # já tem o marcador: se ele estiver depois de um <style>,
            # move o par inteiro para antes do primeiro <style> do head
            texto = _antes_do_estilo(novo, rel)
        elif "</head>" in texto:
            texto = _antes_do_estilo(
                texto.replace("</head>", folha(rel) + "\n</head>", 1), rel)

    # a barra, logo depois do <body...>
    novo = _troca(texto, ABRE_B, FECHA_B, barra(rel))
    if novo is not None:
        texto = novo
    else:
        m = re.search(r"<body[^>]*>", texto)
        if m:
            texto = texto[:m.end()] + "\n" + barra(rel) + texto[m.end():]

    if texto != antes:
        io.open(caminho, "w", encoding="utf-8").write(texto)
        return True
    return False


# Páginas que NÃO levam a barra, e por quê:
#   sinal-verde-offline.html -- é a ficha para imprimir e levar no
#     bolso, sem internet. Uma barra de navegação numa folha de papel
#     não leva a lugar nenhum, e gasta tinta.
# A ficha paga entrou nesta lista depois de testa_ficha_paga.js reprovar
# duas folhas: 1175 px e 1164 px, onde A4 comporta 1123. A barra é
# navegação de tela e numa folha para imprimir ela empurra o conteúdo
# para fora da página.
FORA = {
    "sinal-verde-offline.html",
    "relatorio-pago.html",
}


def main():
    mudadas, vistas = [], 0
    for pasta, _, arquivos in os.walk(SITE):
        for nome in sorted(arquivos):
            if not nome.endswith(".html"):
                continue
            caminho = os.path.join(pasta, nome)
            rel = os.path.relpath(caminho, SITE).replace(os.sep, "/")
            if rel in FORA:
                continue
            vistas += 1
            if monta(caminho, rel):
                mudadas.append(rel)
    print("paginas com a barra do site: %d de %d" % (len(mudadas), vistas))
    for rel in mudadas:
        print("  +", rel)
    if not mudadas:
        print("  (nenhuma mudou: ja estavam todas em dia)")


if __name__ == "__main__":
    main()
