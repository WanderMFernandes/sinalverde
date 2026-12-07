#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monta a pasta que vai para o artefato da Claude (e serve de ensaio do
GitHub Pages), em build/artefato/.

POR QUE EXISTE
--------------
O artefato estava sendo publicado como UM arquivo de 2 MB --
sinal-verde-offline.html, o mesmo do pendrive. Num arquivo unico nao ha
carga sob demanda: o navegador so pinta a primeira tela depois de baixar e
executar os 2 MB inteiros, relevo, curvas e malha viaria inclusive. No
notebook do Wander isso virou "demora pra abrir e trava".

Aqui e o contrario: entra o site normal, com as tags <script src>
preservadas. A primeira carga e nucleo + tabelas (~49 KB) e cada pacote
desce quando a camada dele acende. O arquivo unico continua existindo e
continua sendo o certo para pendrive e sala sem WiFi -- sao dois alvos
diferentes, nao duas versoes do mesmo.

A UNICA DIFERENCA PARA O site/
------------------------------
O artefato precisa que a porta de entrada se chame index.html, e no
repositorio esse nome e da ficha. Entao aqui o mapa vira index.html, a
ficha vira ficha.html, e os links entre as duas sao reescritos. Nada mais
e tocado: e o mesmo HTML, o mesmo CSS, os mesmos dados.

    python3 -I dados/publica_artefato.py
"""

import io
import os
import re
import shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, "site")
SAIDA = os.path.join(RAIZ, "build", "artefato")

# O que o navegador vai pedir. O offline de 2 MB NAO entra: ele e para
# pendrive, e aqui seria 2 MB baixados para nada.
AVULSOS = ["cobertura.js", "cobertura.css", "lugares.js", "previsao.js"]


def le(c):
    with io.open(c, encoding="utf-8") as f:
        return f.read()


def escreve(c, t):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    with io.open(c, "w", encoding="utf-8") as f:
        f.write(t)


def principal():
    if os.path.isdir(SAIDA):
        shutil.rmtree(SAIDA)

    # 1. o mapa vira a porta de entrada.
    #    A troca passa por um marcador porque os dois nomes se cruzam: a
    #    aba "Ficha" aponta para index.html e tem de virar ficha.html; a
    #    aba "Mapa" aponta para mapa.html e tem de virar index.html.
    #    Trocando um depois do outro, a primeira troca vira entrada da
    #    segunda e as duas abas acabam no mesmo lugar.
    def renomeia(texto):
        texto = texto.replace('href="index.html', 'href="\x00FICHA\x00')
        texto = texto.replace('href="mapa.html', 'href="index.html')
        return texto.replace('\x00FICHA\x00', 'ficha.html')

    escreve(os.path.join(SAIDA, "index.html"),
            renomeia(le(os.path.join(SITE, "mapa.html"))))

    # 2. a ficha passa a se chamar ficha.html. Alem dos links escritos no
    #    HTML, lugares.js monta links para o mapa em tempo de execucao: a
    #    pagina declara o nome do arquivo e ele usa.
    ficha = renomeia(le(os.path.join(SITE, "index.html")))
    ficha = ficha.replace(
        '<script src="lugares.js"></script>',
        '<script>window.__MAPA__ = "index.html";</script>\n'
        '<script src="lugares.js"></script>')
    escreve(os.path.join(SAIDA, "ficha.html"), ficha)

    # 3. o resto vai como esta
    for nome in AVULSOS:
        shutil.copy2(os.path.join(SITE, nome), os.path.join(SAIDA, nome))
    dados = os.path.join(SAIDA, "dados")
    os.makedirs(dados)
    for nome in sorted(os.listdir(os.path.join(SITE, "dados"))):
        if nome.endswith(".js"):
            shutil.copy2(os.path.join(SITE, "dados", nome),
                         os.path.join(dados, nome))

    # 4. a checagem que da sentido ao programa: nenhum link para um arquivo
    #    que nao foi copiado. Um href errado aqui nao levanta erro de
    #    console -- so leva a pessoa a uma pagina em branco.
    faltando = []
    for pagina in ["index.html", "ficha.html"]:
        texto = le(os.path.join(SAIDA, pagina))
        # Sem tirar os comentarios, a checagem acusa o proprio texto que
        # explica de onde vem o dado ("<script src=\"dados/*.js\">").
        # Alarme falso treina a pessoa a ignorar o alarme.
        texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
        texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
        for ref in re.findall(r'(?:src|href)="([^"#?:*]+\.(?:js|css|html))',
                              texto):
            if not os.path.exists(os.path.join(SAIDA, ref)):
                faltando.append("%s pede %s" % (pagina, ref))

    primeira = sum(os.path.getsize(os.path.join(SAIDA, p))
                   for p in ["index.html", "dados/nucleo.js",
                             "dados/tabelas.js", "cobertura.js",
                             "cobertura.css"]) / 1024
    total = sum(os.path.getsize(os.path.join(d, f))
                for d, _, fs in os.walk(SAIDA) for f in fs) / 1024
    n = sum(len(fs) for _, _, fs in os.walk(SAIDA))

    print("-> %s" % SAIDA)
    print("   %d arquivos, %.0f KB no total" % (n, total))
    print("   primeira carga: %.0f KB (o resto desce quando a camada acende)"
          % primeira)
    if faltando:
        raise SystemExit("\nLINK QUEBRADO:\n   " + "\n   ".join(faltando))
    print("   nenhum link apontando para arquivo que nao foi copiado")


if __name__ == "__main__":
    principal()
