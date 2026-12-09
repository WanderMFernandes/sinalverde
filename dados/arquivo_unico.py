#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera UM arquivo HTML com tudo dentro: ficha, mapa e dados.

POR QUE
-------
A apresentacao e numa sala, e o pior cenario nao e o mapa estar feio: e o
mapa nao abrir. As formas de nao abrir, em ordem de probabilidade:

  1. nao ter WiFi, ou o WiFi exigir login de visitante
  2. abrir de pendrive e o navegador bloquear os <script src> vizinhos
  3. a pasta dados/ ficar para tras ao copiar so o .html
  4. o GitHub Pages estar fora do ar, ou o link estar errado

Um arquivo so, sem nenhuma referencia externa, elimina as quatro. Da para
mandar por WhatsApp, abrir do Downloads, levar no pendrive.

O QUE ELE FAZ
-------------
Embute os pacotes de dados e o CSS/JS no HTML, troca a navegacao entre as
duas paginas por navegacao interna, e confere no fim que nao sobrou nenhuma
referencia a arquivo externo.

    python3 -I dados/arquivo_unico.py
"""

import io
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, "site")
DESTINO = os.path.join(SITE, "sinal-verde-offline.html")

# Tudo: num arquivo unico nao ha carga sob demanda que valha a pena, e a
# pessoa que abre de pendrive nao quer esperar duas vezes.
PACOTES = ["nucleo", "tabelas", "mg", "barragens", "contexto",
           "deslizamento", "estruturas", "risco", "taxonomia",
           # O relevo e os pontos de orientacao sao a BASE do mapa, nao um
           # extra: sem eles o arquivo de pendrive abre sem cidade embaixo do
           # risco. Pesam, e e por isso que no site eles descem sob demanda —
           # aqui nao ha sob demanda que valha, entao entram.
           "relevo", "cidade", "curvas", "ruas",
           # A grade de altura do modo 3D. Entra pela regra que abre esta
           # lista -- "tudo", porque aqui nao ha carga sob demanda -- e pela
           # negativa: deixar de fora faz o interruptor "Inclinar o mapa"
           # aparecer no pendrive e recusar, porque o carregador do arquivo
           # unico recusa pacote nao embutido (de proposito, ver abaixo).
           # Interruptor que existe e nao funciona e pior que peso.
           #
           # Custa 425 KB num arquivo de 4,2 MB: +10%. Se um dia o peso do
           # pendrive apertar, tirar daqui e a primeira economia obvia --
           # o 3D e ferramenta de PLANEJAMENTO, e o arquivo unico serve a
           # emergencia. Tirando, tire tambem o interruptor: ver INTERRUPTORES
           # em site/mapa.html, chave "tresd".
           "relevo3d",
           # As fichas de distrito. Vivem do lado da ficha, nao do mapa, mas
           # aqui as duas paginas sao a mesma.
           "lugares",
           # O pacote da HUD: contornos de municipio e de distrito, clima e a
           # grade de altimetria. Faltava, e o arquivo de pendrive abria com
           # a HUD muda -- sem erro de console, sem dizer por que. O nome era
           # "lugar", a um caractere de "lugares": dois pacotes diferentes
           # com nomes quase iguais e armadilha, por isso virou "hud".
           "hud",
           # O tempo de hoje. Entra no pendrive como todos os outros, e nao
           # precisa de tratamento especial para envelhecer: previsao.js se
           # cala sozinho quando a captura passa da validade. Um pendrive
           # guardado numa gaveta por um mes abre sem previsao nenhuma --
           # que e exatamente o certo.
           "previsao"]


def embute_locais(html):
    """Troca <script src="x.js"> e <link rel=stylesheet href="x.css"> pelo
    conteudo do arquivo, para arquivos do proprio site/ (sem barra no
    caminho). Nao toca em dados/, que tem tratamento proprio, nem em URL."""
    def js(m):
        nome = m.group(1)
        if "/" in nome: return m.group(0)
        return "<script>\n" + le(os.path.join(SITE, nome)) + "\n</script>"
    def css(m):
        nome = m.group(1)
        if "/" in nome: return m.group(0)
        return "<style>\n" + le(os.path.join(SITE, nome)) + "\n</style>"
    html = re.sub(r'<script src="([^":]+\.js)"></script>', js, html)
    html = re.sub(r'<link rel="stylesheet" href="([^":]+\.css)">', css, html)
    return html

def le(caminho):
    with io.open(caminho, encoding="utf-8") as f:
        return f.read()


def principal():
    mapa = le(os.path.join(SITE, "mapa.html"))
    ficha = le(os.path.join(SITE, "index.html"))

    # 1. os dados, embutidos no lugar das tags <script src="dados/...">
    dados = []
    for p in PACOTES:
        caminho = os.path.join(SITE, "dados", p + ".js")
        if not os.path.exists(caminho):
            raise SystemExit("falta %s — rode dados/empacota_site.py antes" % caminho)
        dados.append(le(caminho))
    bloco = "<script>\n" + "\n".join(dados) + "\n</script>"

    mapa = re.sub(r'<script src="dados/[^"]+\.js"></script>\s*', "", mapa)

    # 1b. os modulos e folhas de estilo locais (cobertura.js/.css), embutidos
    #     no lugar da tag. Sem isto o arquivo de pendrive pede um vizinho que
    #     nao existe e a secao de cobertura some sem dizer por que.
    mapa = embute_locais(mapa)
    # A lista do que REALMENTE entrou. O nome do pacote nao da para deduzir
    # do conteudo (barragens.js define C.mancha, C.zas, C.marcadores e
    # nenhum C.barragens), entao quem embute e quem declara.
    bloco += ('\n<script>window.__EMBUTIDOS__ = %s;'
              'window.__ARQUIVO_UNICO__ = true;</script>\n'
              % json.dumps(PACOTES))
    mapa = mapa.replace("<script>\n\"use strict\";", bloco + "\n<script>\n\"use strict\";", 1)

    # 2. nada de carregar pacote: ja esta tudo na memoria
    mapa = mapa.replace(
        '''  carregados[pacote] = new Promise(function(res, rej){
    var s = document.createElement("script");
    s.src = "dados/" + pacote + ".js";
    s.onload = function(){ res(); };
    s.onerror = function(){ rej(new Error("falhou: " + pacote)); };
    document.head.appendChild(s);
  });''',
        '''  // Versao de arquivo unico: o pacote ja veio embutido no HTML -- OU nao
  // veio, e ai e preciso dizer. A versao anterior respondia
  // Promise.resolve() para qualquer nome, entao um pacote esquecido na
  // lista PACOTES era dado como pronto e a camada desenhava com o dado
  // indefinido: "Cannot read properties of undefined", no console de quem
  // abriu do pendrive, longe de qualquer um de nos.
  carregados[pacote] = (window.__EMBUTIDOS__ || []).indexOf(pacote) >= 0
    ? Promise.resolve()
    : Promise.reject(new Error("pacote nao embutido no arquivo unico: " +
                               pacote));''')

    # 3. a ficha vira uma secao da mesma pagina, e os links viram internos
    corpo_ficha = ficha[ficha.index("<body"):ficha.index("</body>")]
    corpo_ficha = corpo_ficha[corpo_ficha.index(">") + 1:]
    estilo_ficha = ficha[ficha.index("<style>") + 7:ficha.index("</style>")]

    # A ficha pede cobertura.css, cobertura.js e dados/taxonomia.js. No
    # arquivo unico os tres ja vieram pelo lado do mapa; deixar as tags aqui
    # seria pedir vizinho que nao existe -- exatamente o que este arquivo
    # existe para evitar.
    corpo_ficha = re.sub(
        r'<link rel="stylesheet" href="cobertura\.css">\s*|'
        r'<script src="(?:cobertura\.js|previsao\.js|dados/[^"]+\.js)"></script>\s*',
        "", corpo_ficha)
    # lugares.js e da ficha e so dela: o mapa nao o carrega, entao nao
    # chegou pelo outro lado como cobertura.js chegou. Entra aqui.
    corpo_ficha = embute_locais(corpo_ficha)

    # links da ficha para o mapa
    corpo_ficha = re.sub(r'href="mapa\.html\?camada=([a-z]+)#([a-z]+)"',
                         r'href="#ir-\2-\1"', corpo_ficha)
    corpo_ficha = re.sub(r'href="mapa\.html#([a-z]+)"', r'href="#ir-\1"', corpo_ficha)

    # a ficha entra escondida; um botao alterna entre as duas
    corpo_ficha = corpo_ficha.replace(
        '<a href="index.html" class="atual" aria-current="page">Ficha</a>',
        '<a href="#ficha" class="atual ir-ficha">Ficha</a>')
    corpo_ficha = corpo_ficha.replace('<a href="mapa.html">Mapa</a>',
                                      '<a href="#mapa" class="ir-mapa">Mapa</a>')
    secao = ('<div id="pagina-ficha" hidden><style>' + estilo_ficha +
             "</style>" + corpo_ficha + "</div>")
    mapa = mapa.replace("</main>", "</main>\n" + secao, 1)
    # No arquivo unico nao ha segunda pagina para linkar: as duas abas
    # viram botoes que alternam entre as duas secoes do mesmo documento.
    # Sao DUAS barras -- a do mapa e a da ficha embutida -- e as quatro
    # ancoras precisam virar internas, senao a checagem do fim acusa
    # "link para outro arquivo" e, pior, um clique no pendrive abre uma
    # pagina em branco.
    mapa = mapa.replace('<a href="index.html">Ficha</a>',
                        '<a href="#ficha" class="ir-ficha">Ficha</a>')
    mapa = mapa.replace('<a href="mapa.html" class="atual" aria-current="page">Mapa</a>',
                        '<a href="#mapa" class="atual ir-mapa">Mapa</a>')

    # O "Abrir as fichas" da secao "o que isto faz" mora numa string de
    # JavaScript dentro do mapa, e nao no HTML. Mesma razao das quatro
    # ancoras acima: aqui nao existe segundo arquivo para linkar. A classe
    # ir-ficha o entrega ao mesmo alternador das abas.
    #
    # Se o texto em site/mapa.html mudar, esta troca para de casar -- e a
    # checagem do fim deste arquivo acusa "link para outro arquivo" e o
    # build falha. E o acoplamento que a gente quer: barulhento.
    mapa = mapa.replace('\'<a class="ver" href="index.html">\'',
                        '\'<a class="ver ir-ficha" href="#ficha">\'')

    alternancia = '''
<script>
/* Navegacao interna da versao de arquivo unico. As duas paginas viram duas
   secoes da mesma, porque nao existe segundo arquivo para linkar. */
(function(){
  var ficha = document.getElementById("pagina-ficha");
  var mapaUI = [document.querySelector("nav#abas"), document.querySelector("main")];
  function mostraFicha(sim){
    ficha.hidden = !sim;
    mapaUI.forEach(function(e){ if(e) e.style.display = sim ? "none" : ""; });
    // As duas barras de aba acompanham: a do mapa e a da ficha.
    [].forEach.call(document.querySelectorAll(".ir-ficha"), function(a){
      a.classList.toggle("atual", sim); });
    [].forEach.call(document.querySelectorAll(".ir-mapa"), function(a){
      a.classList.toggle("atual", !sim); });
    window.scrollTo(0, 0);
  }
  document.addEventListener("click", function(ev){
    var a = ev.target.closest(".ir-ficha, .ir-mapa");
    if(!a) return;
    ev.preventDefault();
    mostraFicha(a.classList.contains("ir-ficha"));
  });
  // os botoes "ver no mapa" de dentro da ficha
  document.addEventListener("click", function(ev){
    var a = ev.target.closest('a[href^="#ir-"]');
    if(!a) return;
    ev.preventDefault();
    var p = a.getAttribute("href").slice(4).split("-");
    mostraFicha(false);
    if(p[1] && window.SV && SV.ligaCamada) SV.ligaCamada(p[1]);
    var b = document.querySelector('nav button[data-vista="' + p[0] + '"]');
    if(b) b.click();
  });
})();
</script>'''
    mapa = mapa.replace("</body>", alternancia + "\n</body>", 1)

    # 4. expor o liga-camada para a ficha embutida poder pedir
    mapa = mapa.replace(
        'function ligada(id){ return !!ligadas[id]; }',
        'function ligada(id){ return !!ligadas[id]; }\nSV.ligaCamada = function(id){ ligadas[id] = true; };')

    with io.open(DESTINO, "w", encoding="utf-8") as f:
        f.write(mapa)

    # 5. a checagem que da sentido ao arquivo: nenhuma referencia externa
    texto = le(DESTINO)

    # Sem tirar os comentarios, a checagem acusa o proprio texto que explica
    # por que o arquivo usa <script src> na versao normal. Falso positivo que
    # treina a pessoa a ignorar o alarme — pior do que nao ter alarme.
    def sem_comentarios(t):
        t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
        t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
        t = re.sub(r"(?<![:\"'])//[^\n]*", "", t)
        return t

    limpo = sem_comentarios(texto)
    problemas = []
    for padrao, nome in [
        (r'<script[^>]+src=', "script externo"),
        (r'<link[^>]+href=', "folha de estilo externa"),
        (r'<img[^>]+src=', "imagem externa"),
        (r'url\((?![\'"]?data:)', "url() em CSS"),
        (r'\bfetch\s*\(', "chamada a fetch"),
        (r'XMLHttpRequest', "XMLHttpRequest"),
        (r'href="(?!#|mailto:|tel:|https?://)[^"]+\.html', "link para outro arquivo"),
    ]:
        for m in re.finditer(padrao, limpo):
            trecho = limpo[max(0, m.start() - 40):m.start() + 60].replace("\n", " ")
            problemas.append("%s: …%s…" % (nome, trecho))

    tam = os.path.getsize(DESTINO) / 1024
    print("-> %s" % DESTINO)
    print("   %.0f KB, %d linhas" % (tam, texto.count("\n") + 1))
    if problemas:
        print("\n%d REFERENCIA(S) EXTERNA(S) — o arquivo nao e autossuficiente:"
              % len(problemas))
        for p in problemas[:12]:
            print("   ! %s" % p)
        sys.exit(1)
    print("   nenhuma referencia externa: abre de pendrive, sem rede")


if __name__ == "__main__":
    principal()
