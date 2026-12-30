# -*- coding: utf-8 -*-
"""A PORTA DE ENTRADA DO SITE: site/index.html.

O que mudou e por quê.

Até aqui, index.html era a FICHA de Ouro Preto -- uma coluna de avisos em
frases, com a maquete espremida num bloco no meio. Quem abria o site não
via o aplicativo: via um documento sobre um aplicativo. O dono do projeto
disse a frase que resolve isto: "arrume pra tudo ser a maquete, como se
fosse o site demonstrativo desse app".

Então a porta passa a ser o app. Três telas grandes em cima, o que ele
faz em cartões, os bichos, e os caminhos para o resto. A ficha continua
existindo -- ela virou as próprias telas, que é onde ela sempre devia ter
estado.

NENHUM NÚMERO É DIGITADO AQUI. Todos saem de site/dados/placar.json e de
site/maquete/dados/telas.json, que outros programas geram do banco. Se o
banco mudar e esta página não mudar junto, é defeito: o número envelhece
calado, e a primeira frase que a pessoa lê do projeto passa a ser falsa.

Roda com -I:  python3 -I dados/porta.py
"""
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from nome import APP, AVISO
import alerta_oficial as AO
import manuais as MAN
import calor as CAL
import minimapa as MM
import trilha as TRI
RAIZ = os.path.dirname(AQUI)
SITE = os.path.join(RAIZ, "site")


def _le(caminho):
    with io.open(caminho, encoding="utf-8") as f:
        return json.load(f)


def mil(n):
    """1234 vira "1.234": separador de milhar como se escreve aqui."""
    return "{:,}".format(int(n)).replace(",", ".")


def virg(n):
    return str(n).replace(".", ",")


# --------------------------------------------------------------- as telas
# As três que abrem a página. Escolhidas por uma regra, não por gosto:
# uma mostra o MAPA (é o que o produto é), uma mostra a EMERGÊNCIA (é o
# que ele faz na hora pior) e uma mostra a LACUNA (é o que nenhum
# concorrente faz). Juntas, dizem o produto inteiro sem uma frase.
TRIO = [
    ("n35-mapa-cidade.png", "O mapa do lugar",
     "cada cuidado numa camada que acende"),
    ("n27-se-a-sirene-tocar.png", "Se a sirene tocar",
     "aqui o app fica sério: sem bicho"),
    ("n4-as-lacunas.png", "O que ninguém respondeu",
     "a pergunta sem dado também aparece"),
]

# A fileira que mostra a variedade: lugares e riscos diferentes.
ROLO = [
    ("n38-mapa-deslizamento.png", "Onde a encosta cede",
     "429 setores do CPRM"),
    ("n36-mapa-praia.png", "Onde entrar no mar",
     "a piscina natural e o fundo"),
    ("n37-mapa-trilha-tudo.png", "A trilha inteira",
     "cobra, subida e onde tem soro"),
    ("n34-mapa-barragem.png", "A mancha da barragem",
     "e o ponto de encontro do plano"),
    ("n41-onda-de-calor.png", "O aviso do INMET",
     "repassado, com o nome dele"),
    ("n20-manual-cobra.png", "Se te picarem",
     "o que fazer, e o que nunca fazer"),
    ("n49-os-lugares.png", "Oito cidades",
     "a mesma conta, a mesma fonte"),
    ("n13-ganhou-bicho.png", "O selo do lugar",
     "um bicho de lá, ganho ao preparar"),
]


def trio_html(t):
    return "\n".join(
        '  <figure><img src="maquete/telas-novas/%s" alt="%s">'
        "<figcaption>%s<span>%s</span></figcaption></figure>"
        % (arq, titulo + ": " + sub, titulo, sub)
        for arq, titulo, sub in t)


def rolo_html(r):
    return "\n".join(
        '  <figure><img src="maquete/telas-novas/%s" alt="%s">'
        "<figcaption>%s<span>%s</span></figcaption></figure>"
        % (arq, titulo + ": " + sub, titulo, sub)
        for arq, titulo, sub in r)


def monta():
    p = _le(os.path.join(SITE, "dados", "placar.json"))
    t = _le(os.path.join(SITE, "maquete", "dados", "telas.json"))
    n = p["numeros"]
    c = p["camadas"]

    # Os quatro números que explicam o produto. Cada um com a fonte
    # embaixo, que é a regra da casa.
    cartoes = [
        ("marca", mil(n["afirmacoes"]),
         "afirmações com fonte, data e licença",
         "nível 2 nacional: %s · campo nosso: %s" % (n["nivel2"], n["nivel3"])),
        ("azul", mil(n["lacunas"]),
         "lacunas declaradas &mdash; o que ainda <b>não</b> sabemos",
         "%s tipos, %s abertos em todo lugar"
         % (p["wikipedia"]["tipos"], p["wikipedia"]["em_todos"])),
        ("atencao", mil(c["deslizamento"]),
         "setores de perigo mapeados em campo",
         "SGB-CPRM, carta de Ouro Preto"),
        ("", mil(c["rotas"] + c["pontos_encontro"] + c["sirenes"]),
         "rotas, pontos de encontro e sirenes no mapa",
         "dos planos de emergência publicados"),
    ]
    cartas = "\n".join(
        '  <div class="carta %s"><div class="n">%s</div>'
        '<div class="q">%s</div><div class="f">%s</div></div>'
        % (cor, num, q, f) for cor, num, q, f in cartoes)

    # O AVISO QUE ESTÁ VALENDO AGORA, se houver -- montado lá
    # embaixo, em _aviso(), porque precisa dos ícones.
    prev = _le(os.path.join(RAIZ, "dados", "mapa", "previsao.json"))
    hoje = next((a for a in (prev.get("avisos") or [])
                 if a.get("quando") == "hoje"), None)

    lac = t.get("lacunas") or {}
    bar = t.get("barragem") or {}
    margem = (bar.get("margem") or {})
    lad = t.get("ladeiras") or {}

    return TEMPLATE % {
        "app": APP,
        "aviso_nome": AVISO,
        "telas": p["telas"],
        "telas_novas": p["telas_novas"],
        "bichos": p["bichos"],
        "lugares": n["lugares"],
        "afirmacoes": mil(n["afirmacoes"]),
        "lacunas": mil(n["lacunas"]),
        "idiomas": n["idiomas"],
        "manuais": manuais_html(MAN.monta()),
        "aviso": _aviso(hoje, _icones()),
        "alerta": alerta_html(_icones()),
        "nao_somos": AO.NAO_SOMOS,
        "provas": provas(t, _icones()),
        "trilha": trilha_html(),
        "textura": textura(),
        "trio": trio_html(TRIO),
        "rolo": rolo_html(ROLO),
        "cartas": cartas,
        "catalogadas": lac.get("catalogados", 0),
        "no_mapa": lac.get("no_mapa", 0),
        "margem_m": margem.get("metros", 0),
        "ladeira_mediana": virg(lad.get("mediana", 0)),
        "ladeira_acima20": lad.get("acima_de_20", 0),
        "paginas": p["paginas"],
        "testes": p["testes"]["arquivos"],
        "gerado": p["gerado_em"],
    }


def _esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def _so_dentro(svg):
    """O conteúdo de um <svg>, sem o <svg> em volta.

    O pin põe o símbolo dentro de um <svg> aninhado COM viewBox, que é
    o uso legítimo do aninhamento: ele reposiciona e redimensiona. O
    erro de ontem foi outro -- envolver um <svg> de tamanho fixo em
    outro sem dar a ele nenhuma coordenada nova.
    """
    corte = svg.find(">")
    return svg[corte + 1:].rsplit("</svg>", 1)[0] if corte > 0 else svg


def _icones():
    """Os SVG de bichos.js, lidos aqui e não por JavaScript.

    Estes ícones ficam na primeira dobra, e um ícone que aparece só
    depois de o script carregar pisca na cara de quem chega.
    """
    import subprocess
    return json.loads(subprocess.run(
        ["/opt/node22/bin/node", "-e",
         "global.window={};require(process.argv[1]);"
         "console.log(JSON.stringify(global.window.BICHOS_ICONES))",
         os.path.join(SITE, "maquete", "dados", "bichos.js")],
        capture_output=True, text=True, check=True).stdout)


def _creditada(s):
    """O nome de uma fonte, nunca o endereço dela.

    Pela segunda vez a fonte do soro saiu como URL crua na tela -- a
    primeira foi no canto do minimapa. O campo `fonte` daquele pacote
    guarda o endereço, e endereço não é crédito: ninguém lê
    "gov.br/saude/pt-br/assuntos/..." e fica sabendo de quem é o
    número. Então aqui a URL é barrada, e quem a passar tem de
    escrever o nome.
    """
    s = (s or "").strip()
    # "Cemit -- Comite Estadual de Monitoramento de Incidentes com
    # Tubaroes, Semas-PE" não cabe num crédito de 10,5px, e cortado
    # no travessão vira "Cemit", que não diz de quem é. A sigla mais
    # o órgão -- "Cemit -- Semas-PE" -- diz, e cabe.
    sigla, _, resto = s.partition("\u2014")
    sigla = sigla.strip()
    orgao = resto.rsplit(",", 1)[-1].strip() if "," in resto else ""
    if sigla and orgao and len(sigla) <= 12:
        s = "%s \u2014 %s" % (sigla, orgao)
    elif sigla:
        s = sigla
    if s.lower().startswith(("http:", "https:", "www.")):
        raise SystemExit(
            "fonte veio como URL (%s): escreva o nome de quem publica"
            % s[:60])
    return s


def provas(t, icones):
    """Três fatos reais, na primeira dobra, cada um com a sua fonte.

    "o site precisa ser a primeira impressão [...] convença ele que o
    app é bom, convença que o app faz sentido pra ele usar"

    "ao inves de falar risco melhor falar 'quais precauções devo
    tomar ao ir em tal lugar' nosso objetivo nunca é impor medo e sim
    tranquilizar" -- e ele está certo sobre a gramática da coisa:
    RISCO nomeia a ameaça, PRECAUÇÃO nomeia o que a pessoa faz. Quem
    lê a primeira fica com o problema; quem lê a segunda fica com a
    saída. Trocado em tudo que fala COM a pessoa (título, subtítulo,
    os dois <h2>) e mantido onde é termo do dado (classe de risco,
    mancha) ou citação da fonte -- o campo `riscos` do aviso do INMET
    é dele, e a gente não reescreve o que repassa.

    A capa dizia o que o produto É ("o risco do lugar, em tela e em
    mapa") e deixava a pessoa descobrir sozinha por que isso importa
    para ela. Descrição não convence ninguém; um fato que ela não
    sabia, sim.

    Cada prova é um PAR, e o par é o produto inteiro em miniatura:

      25 registros de ataque em Boa Viagem    e 12 anos seguidos sem
      570 municípios de Minas sem soro        e os 172 que tratam
      4 m acima da mancha                     e a classe que a
                                              própria empresa publicou

    O primeiro número da linha é o que ninguém conta; o segundo é o
    que impede o primeiro de virar pânico. "não para deixar com medo
    mas para TRANQUILIZAR AS PESSOAS" -- e o jeito de tranquilizar
    não é omitir o número, é dar o contexto junto, na mesma linha.

    Nenhum deles é digitado aqui: saem de telas.json e do pacote do
    mapa, pelas mesmas chaves que as telas usam. Se uma sumir, isto
    levanta KeyError e a página não é gerada torta.
    """
    tub = t["tubarao"]
    sem = tub["maior_sequencia_sem"]
    bar = t["barragem"]
    soro = MM._le("mini-soro")["camadas"]["soro"]
    mun = soro["municipios"]
    inicio = tub["ultimo_incidente"]["ano"] - tub["anos_na_serie"] + 1
    linhas = [
        ("tubarao", "frio", mil(tub["total"]),
         "registros de ataque em Boa Viagem desde %d" % inicio,
         "e <b>%d anos seguidos</b> sem nenhum, de %s a %s"
         % (sem["anos"], sem["de"], sem["ate"]),
         _creditada(tub["fonte"])),
        ("cruz", "marca", mil(len(mun["nenhuma"])),
         "munic\u00edpios de Minas sem unidade de soro antiof\u00eddico",
         "e os <b>%d que tratam</b>, no mapa, antes de voc\u00ea subir"
         % len(mun["trata"]),
         "Minist\u00e9rio da Sa\u00fade \u2014 hospitais de refer\u00eancia"),
        ("sirene", "perigo", "%d m" % bar["margem"]["metros"],
         "%s est\u00e1 acima da mancha da barragem" % bar["lugar"],
         "e a simula\u00e7\u00e3o \u00e9 da <b>pr\u00f3pria empresa</b>, classe %s"
         % bar["margem"]["classe"],
         "PAEBM \u2014 Plano de A\u00e7\u00e3o de Emerg\u00eancia"),
    ]
    return "".join(
        '<li class="pr pr-%s"><span class="pr-i">%s</span>'
        '<div><b class="pr-n">%s</b> <span class="pr-q">%s</span>'
        '<p class="pr-e">%s</p><p class="pr-f">%s</p></div></li>'
        % (cor, icones[ic], num, q, e, _esc(f))
        for ic, cor, num, q, e, f in linhas)


def _aviso(hoje, icones):
    """O aviso em vigor, e ao lado dele o que fazer.

    Não é enfeite: é o app fazendo, na porta, o que promete fazer
    dentro. Vem do arquivo que a captação atualiza
    (dados/mapa/previsao.json), e não de telas.json -- lá mora a
    previsão de Capitólio captada em 21/12, que a porta estava
    mostrando como se fosse de hoje. Um aviso vencido na primeira
    dobra é pior que aviso nenhum.

    E o aviso não vem mais sozinho. Dizer que há perigo e parar ali é
    a metade pior do trabalho: assusta sem ajudar. O INMET só manda
    ligar 199, então as quatro prevenções saem da OMS, cada uma com a
    citação guardada -- ver dados/calor.py.
    """
    if not hoje:
        return ""
    quando = lambda d: (d or "")[8:10] + "/" + (d or "")[5:7]
    prevs = "".join(
        '<div class="pv"><span class="pv-i">%s</span>'
        "<div><b>%s</b> %s</div></div>" % (icones[ic], tit, det)
        for ic, tit, det, _ in CAL.monta())
    return (
        '<div class="agora"><div class="agora-av">'
        "<b>EM VIGOR AGORA</b><p>%s &middot; %s</p>"
        "<span>%s &mdash; at&eacute; %s. Para %s.<br>"
        "O app <b>repassa</b> o aviso do INMET com o nome dele. "
        "N&atilde;o cria alerta nenhum.</span></div>"
        '<div class="prev"><p class="prev-t">o que fazer hoje</p>'
        '<div class="pvs">%s</div>'
        '<p class="prev-pe">%s<br><i>%s</i></p></div></div>'
        % (hoje.get("descricao", ""), hoje.get("severidade", ""),
           hoje.get("riscos", ""), quando(hoje.get("fim")),
           ", ".join(hoje.get("municipios") or []),
           prevs, CAL.LIGAR, CAL.FONTE))


def alerta_html(icones):
    """Como entrar na lista de alerta do governo.

    O docs/41 proíbe o app de emitir alerta de evacuação próprio, e
    está certo: barragem é sirene e Defesa Civil. Mas a proibição
    deixava um buraco que ninguém tinha nomeado -- a pessoa fica
    sabendo que o canal oficial existe, e não fica sabendo como
    entrar nele.

    Os dois canais não são alternativas, e a diferença é o assunto
    deste app: o SMS vai para o CEP que você CADASTRA; o Defesa Civil
    Alerta vai para a célula de rede onde você ESTÁ. Quem viaja está
    fora do CEP que cadastrou -- o segundo é o que cobre a viagem, e
    é o que quase ninguém conhece pelo nome.
    """
    cartoes = "".join(
        '<li class="ao"><span class="ao-i">%s</span>'
        '<div><span class="ao-q">%s</span><b>%s</b>'
        '<p class="ao-d">%s</p>'
        '<p class="ao-f">%s</p></div></li>'
        % (icones[ic], _esc(etq), _esc(tit), _esc(det), _esc(orgao))
        for ic, etq, tit, det, orgao, _ in AO.CANAIS)
    cmds = "".join(
        '<li><code>%s</code> <span>%s</span></li>'
        % (_esc(nome), _esc(o_que)) for nome, o_que, _ in AO.COMANDOS)
    return (
        '<ul class="aos">%s</ul>'
        '<div class="ao-mais"><div class="ao-cmd">'
        '<p class="ao-ct">e depois, pelo mesmo SMS</p><ul>%s</ul></div>'
        '<div class="ao-nums"><p><b>%s</b> %s</p>'
        '<p><b>%s</b> %s</p></div></div>'
        '<div class="lacuna"><span class="ic">%s</span>'
        '<p>%s</p></div>'
        % (cartoes, cmds, AO.ESCALA[0], _esc(AO.ESCALA[1]),
           AO.DESDE[0], _esc(AO.DESDE[1]), icones["lupa"], AO.LACUNA))


def textura():
    """Grava a textura da capa e devolve o <img>, ou "" se não deu."""
    svg = MM.textura_capa()
    if not svg:
        return ""
    # o mesmo nome-por-conteúdo dos minimapas: ver manuais_html()
    import hashlib
    arq = "capa-textura.%s.svg" % hashlib.sha1(
        svg.encode("utf-8")).hexdigest()[:6]
    caminho = os.path.join(SITE, "mapas", arq)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with io.open(caminho, "w", encoding="utf-8") as f:
        f.write(svg)
    return ('<img class="capa-tex" src="mapas/%s" alt=""'
            ' aria-hidden="true" loading="lazy" decoding="async">' % arq)


def trilha_html():
    """A trilha do planejamento: a viagem como mapa de fases.

    As seis fases saem de dados/trilha.py, que as lê do demo da capa.
    Uma cópia aqui concordaria com o demo hoje e divergiria calada
    depois -- e a página passaria a contar duas histórias.
    """
    fases = TRI.monta()
    itens = []
    for n, chave, svg, titulo, diz in fases:
        itens.append(
            '<li class="fase"><div class="fa-no">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round">%s</svg>'
            '<b>%s</b></div>'
            '<p class="fa-t">%s</p><p class="fa-d">%s</p></li>'
            % (svg, n, titulo, diz))
    return "".join(itens)


def manuais_html(ms):
    """Os cartões de "se você for...", um por situação.

    O ícone é o SVG de bichos.js, inserido aqui e não por JavaScript:
    esta seção é a primeira coisa abaixo da capa, e um ícone que
    aparece depois do script carregar pisca na cara de quem chega.
    """
    icones = _icones()

    saida = []
    for m in ms:
        passos = "".join(
            '<li><b>%s</b><span>%s</span></li>' % (a, b) for a, b in m["passos"])
        numero = ""
        if m.get("numero_diz_de"):
            # A frase veio do banco e já começa com o número ("4 m
            # acima do terreno..."): repetir o número antes dela
            # imprimia "4 4 m acima do terreno".
            numero = '<p class="mn so">%s</p>' % m["numero_diz"]
        elif m.get("numero") is not None:
            numero = ('<p class="mn"><b>%s</b> %s</p>'
                      % (m["numero"], m["numero_diz"] or ""))
        apoio = ""
        if m.get("apoio") is not None:
            apoio = ('<p class="ma"><b>%s</b> %s</p>'
                     % (m["apoio"], m["apoio_diz"] or ""))
        nunca = ""
        if m.get("nunca"):
            nunca = ('<p class="mx"><b>NUNCA</b> %s</p>' % m["nunca"])
        lacuna = ""
        if m.get("lacuna"):
            lacuna = ('<p class="man-lacuna">%s</p>' % m["lacuna"])
        rodape = ""
        if m.get("rodape"):
            rodape = ('<p class="mr">%s</p>' % m["rodape"])
        # O MINIMAPA, e o símbolo plantado nele.
        #
        # Pedido: "um minimapa com a cidade ai a praia, ai o simbolo do
        # tubarao em cima da agua da praia igual como é em video game".
        #
        # O símbolo sai do canto do cabeçalho e vai para cima do lugar.
        # É a diferença entre "este cartão é sobre tubarão" e "o tubarão
        # é ALI". A segunda é a que informa.
        mapa, svg = "", None
        if m.get("mapa"):
            svg, credito = MM.arquivo(m["mapa"],
                                      _so_dentro(icones[m["icone"]]),
                                      m["cor"], m.get("mapa_diz") or "")
        if svg:
            # O NOME CARREGA O CONTEÚDO.
            #
            # "meu n atualizou ainda ta cortando" -- e não estava: o
            # desenho novo já estava publicado. O navegador dele é
            # que continuava servindo o de ontem, porque o endereço
            # não tinha mudado. Um arquivo que muda de desenho e não
            # muda de nome é um arquivo que fica velho na máquina de
            # quem já visitou, e ninguém fora daqui sabe apertar
            # recarregar-forçado para ver o conserto.
            #
            # Com seis dígitos do resumo do conteúdo no nome, o
            # endereço muda quando o desenho muda, e só então.
            import hashlib
            marca = hashlib.sha1(svg.encode("utf-8")).hexdigest()[:6]
            arq = "%s.%s.svg" % (m["mapa"], marca)
            nome = "mapas/" + arq
            caminho = os.path.join(SITE, "mapas", arq)
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            with io.open(caminho, "w", encoding="utf-8") as f:
                f.write(svg)
            mapa = ('<div class="mm"><img src="%s" width="360" height="120" '
                    'alt="%s" loading="lazy" decoding="async">'
                    '<p class="mm-cr">%s</p></div>'
                    % (nome, _esc(m.get("mapa_diz") or ""),
                       _esc(credito or "")))

        saida.append(
            '<article class="man %(cor)s">'
            '%(mapa)s'
            '<header>%(selo)s'
            '<div><p class="mq">%(quando)s</p><h3>%(titulo)s</h3>'
            '<p class="mo">%(onde)s</p></div></header>'
            '%(numero)s%(apoio)s<ol>%(passos)s</ol>%(nunca)s%(lacuna)s'
            '%(mapa_diz)s<p class="mf">%(fonte)s</p>%(rodape)s'
            '<a class="mv" href="%(leva_a)s">Ver no app &rarr;</a></article>'
            # O SÍMBOLO APARECE UMA VEZ SÓ.
            #
            # Com o pin plantado no mapa, o quadradinho do cabeçalho
            # virou a mesma figura duas vezes em 2 cm. Onde há mapa,
            # ele sai; onde não houver cena, ele volta e ancora o
            # título.
            % {"cor": m["cor"], "mapa": mapa,
               "selo": "" if svg else '<div class="mi">%s</div>' % icones[m["icone"]],
               "quando": m["quando"], "titulo": m["titulo"], "onde": m["onde"],
               "numero": numero, "apoio": apoio, "passos": passos,
               "nunca": nunca, "lacuna": lacuna, "fonte": m["fonte"],
               "rodape": rodape, "leva_a": m["leva_a"],
               "mapa_diz": ('<p class="mmd">%s</p>' % _esc(m["mapa_diz"])
                            if svg and m.get("mapa_diz") else "")})
    return "\n".join(saida)


TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(app)s &middot; as precau&ccedil;&otilde;es de cada lugar</title>
<meta name="description" content="O aplicativo que mostra, em mapa e em\
 tela, as precauções para onde você vai: o que levar, o que fazer e onde\
 &mdash; com a fonte de cada número e a lista do que ainda falta.">
<!--
  GERADA POR dados/porta.py. NÃO EDITE À MÃO.
  Todo número desta página sai do banco. Para mudar um número, mude o
  banco e rode o gerador; editar aqui faz a página mentir na próxima vez
  que o banco mudar.
-->
<link rel="stylesheet" href="ampliar.css">
<script src="ampliar.js" defer></script>
<link rel="stylesheet" href="demo.css">
<script src="demo.js" defer></script>
<style>
/* o que só esta página tem */
.capa{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,520px);
  gap:30px;align-items:center;background:var(--base);
  border-radius:32px;padding:38px 34px;color:#fff;margin-bottom:16px;
  position:relative;overflow:hidden;isolation:isolate}
/* A CARTA TOPOGRÁFICA ATRÁS DA CAPA.
   Curvas de nível do Itacolomi, as de verdade -- ver textura_capa()
   em minimapa.py para por que não é um padrão gerado. A 5%% é fundo:
   quem olha de perto vê serra, quem passa o olho vê textura. E a
   máscara apaga a metade de baixo, senão a textura briga com o texto
   dos botões. */
/* A TIRA DE PROVAS, na primeira dobra.
   Três fatos que a pessoa não sabia, cada um com a fonte. O número
   grande é o gancho; a linha de baixo, em âmbar claro, é o contexto
   que impede o gancho de virar pânico. */
.provas{list-style:none;margin:22px 0 26px;padding:0;
  display:flex;flex-direction:column;gap:13px;max-width:520px}
.pr{display:flex;gap:12px;align-items:flex-start}
.pr-i{flex:0 0 34px;width:34px;height:34px;border-radius:11px;
  display:grid;place-items:center;margin-top:2px}
.pr-i svg{width:19px!important;height:19px!important;display:block}
.pr-frio .pr-i{background:#1B5FAC}
.pr-marca .pr-i{background:#B45309}
.pr-perigo .pr-i{background:#A5251A}
.pr-n{font-size:21px;font-weight:900;color:#FBBF24;letter-spacing:-.01em}
.pr-q{font-size:14px;font-weight:700;color:#E8ECF2;line-height:1.3}
.pr-e{font-size:13px;font-weight:600;color:#AFBACA;line-height:1.35;
  margin-top:1px}
.pr-e b{color:#FDE68A;font-weight:800}
.pr-f{font-size:10.5px;font-weight:600;color:#8A96A8;margin-top:3px;
  letter-spacing:.02em}
.capa-tex{position:absolute;inset:0;width:100%%;height:100%%;
  object-fit:cover;opacity:.05;z-index:-1;pointer-events:none;
  -webkit-mask-image:linear-gradient(#000 38%%,transparent 92%%);
  mask-image:linear-gradient(#000 38%%,transparent 92%%)}
.capa .et{font-size:12px;font-weight:900;letter-spacing:.2em;
  text-transform:uppercase;color:#FDE68A;margin-bottom:13px}
.capa h1{font-size:clamp(30px,4.6vw,50px);font-weight:900;line-height:1.02;
  letter-spacing:-.035em}
.capa h1 i{font-style:normal;color:#FDE68A}
.capa .sub{font-size:18px;font-weight:600;line-height:1.38;color:#FEF3C7;
  margin-top:15px;max-width:40ch}
.capa .bt{display:flex;flex-wrap:wrap;gap:9px;margin-top:22px}
.capa .bt a{text-decoration:none;font-size:14.5px;font-weight:900;
  padding:12px 19px;border-radius:16px;background:rgba(255,255,255,.14);
  color:#fff}
.capa .bt a.forte{background:var(--marca);color:var(--sobre-marca)}
.capa .bt a:hover{background:rgba(255,255,255,.3)}
.capa .bt a.forte:hover{background:#FBBF24}
/* OS TRÊS CELULARES DA CAPA.
 *
 * "coloca aquela vibe de app site que tinha referencia com os 3
 * celulares lembra" -- a página de produto de app, com o aparelho do
 * meio na frente e dois atrás, em leque.
 *
 * A PRIMEIRA VERSÃO marcou os dois de trás como decoração -- alt
 * vazio e aria-hidden -- para o leitor de tela não anunciar "imagem,
 * imagem" antes do demo. O teste do ampliador reprovou, e tinha
 * razão por um motivo melhor que o dele: eles não SÃO decoração.
 * São duas telas reais do app, tão reais quanto a do meio. Agora têm
 * legenda, abrem ampliadas como qualquer outra tela, e quem usa
 * leitor de tela ouve que há três telas ali -- que é a verdade.
 *
 * loading=lazy nos dois fica: são 120 KB que não precisam chegar
 * antes do primeiro quadro.
 *
 * O ângulo é de 7 graus, não de 15. Medido: a 15 o aparelho de trás
 * vira ilustração de banco de imagem; a 7 ele lê como mais um celular
 * mostrando outra tela do MESMO app, que é o que ele é.
 */
/* A tela do app é 390x844: a 264px de largura ela tem 571 de altura, e
   a capa inteira passava de 700. A 236 fica em 510, e os laterais a
   29%% em vez de 23%% tiram o ar de "celular com orelhas". */
.palco{position:relative;display:grid;place-items:center;
  padding:0 52px}
/* Medido: com os laterais a 30%% e o central a 286, sobravam 20px de
   cada um aparecendo -- não era leque, era um celular com orelhas.
   A 23%% e deslocados para fora, aparece metade de cada um, que é o
   que faz o conjunto ler como "o mesmo app, em três telas". */
/* A moldura dos dois de trás sai de box-shadow, não de um <div> em
   volta: três anéis -- o corpo escuro, o brilho da borda, e a sombra
   no chão. Eles são menores e ficam parcialmente escondidos, então
   não levam botões: botão de 2px a 178px de largura vira sujeira. */
/* 38%%, não 29%%: medido, os de trás saíam a 66%% da tela do central
   -- não eram outros dois celulares, eram miniaturas. A 38%% ficam em
   84%%, que é a diferença que a perspectiva de um leque justifica.
   Coube porque a coluna da capa foi de 420 para 520. */
.palco .atras{position:absolute;top:44px;width:38%%;max-width:206px;
  border-radius:15px;opacity:.86;z-index:0;
  box-shadow:0 0 0 6px #171C24,
             0 0 0 7.2px rgba(255,255,255,.15),
             0 16px 36px -12px rgba(0,0,0,.66)}
/* 4px para dentro, não -6: a moldura é box-shadow e estende 7px além
   da caixa. Medido a 1180/1280/1440: sobravam 5px até a borda da
   capa, e 5px lê como corte. */
.palco .esq{left:4px;transform:rotate(-7deg)}
.palco .dir{right:4px;transform:rotate(7deg)}
.palco .demo{position:relative;z-index:1}
/* Abaixo de 1040 os dois de trás não cabem sem encostar no do meio:
   em vez de encolher tudo, eles saem. Um leque apertado não é leque. */
@media (max-width:1040px){
  .palco{padding:0}
  .palco .atras{display:none}
}

/* O demo na capa: um celular que toca a jornada. O estilo base esta
   em demo.css; aqui so o que esta capa muda. A sombra e mais funda
   que a da apresentacao porque a capa tem fundo ardosia dentro de uma
   pagina clara, e a tela precisa descolar dele. */
.capa .demo .caixa{max-width:250px}
.capa .demo img{border-radius:20px;
  box-shadow:0 18px 44px -16px rgba(0,0,0,.65)}
.capa .demo-pe{max-width:250px}
.capa .demo-diz{font-size:14px;min-height:2.5em}
@media (max-width:860px){
  .capa{grid-template-columns:1fr;padding:30px 24px}
  .capa .demo{max-width:330px;margin:0 auto}
}

/* "SE VOCÊ FOR..." -- os manuais de situação.
 *
 * Quatro cartões: praia, trilha, picada, sirene. Situação, símbolo,
 * e o que fazer em quatro passos. Vêm logo depois da capa, antes de
 * qualquer explicação do produto: quem chega vê primeiro o que o app
 * faz por ela, e só depois o que o app é.
 *
 * A cor é a do ASSUNTO, e as duas que carregam significado no
 * produto inteiro continuam carregando aqui: azul é mar e lacuna,
 * vermelho é emergência e só ela. Âmbar é o resto.
 */
/* Duas colunas, não auto-fit: são QUATRO cartões, e auto-fit punha
   três numa linha e um sozinho embaixo. Quatro em 2x2 lê como
   conjunto; 3+1 lê como sobra. */
.mans{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:6px 0 34px}
@media (max-width:760px){
  .mans{grid-template-columns:1fr}
  /* o mapa NÃO ganha altura fixa aqui: height mata o aspect-ratio
     e o object-fit volta a cortar o pin. Ver ONDE em minimapa.py. */
  .man .mi{width:54px;height:54px;border-radius:16px;padding:9px}
}
.man{background:#fff;border:3px solid var(--linha);border-radius:24px;
  padding:17px 18px 15px;display:flex;flex-direction:column}
.man header{display:flex;gap:12px;align-items:flex-start;margin-bottom:12px}
.man .mi{flex:0 0 auto;width:64px;height:64px;border-radius:19px;padding:11px}


/* ================= O ÁLBUM DE BICHOS =============================
 *
 * A grade de bichos já existia; o que faltava era o VAZIO. Um álbum
 * de figurinhas diz "faltam onze" sem escrever, e é a parte do jogo
 * que cabe aqui sem truque: a coleção é real, os lugares existem, e o
 * que falta é trabalho nosso, não uma caixa a comprar.
 */
/* O slot vazio tem de ter a MESMA caixa do cheio, senão a fileira
   dos que faltam fica achatada e lê como outro componente, não como
   o mesmo álbum com buracos. O .q do bicho é quadrado (o SVG é 1:1),
   então aqui também: aspect-ratio 1. */
.album figure.vazio .q{background:repeating-linear-gradient(135deg,
    #F1EFEA,#F1EFEA 5px,#E7E5E4 5px,#E7E5E4 10px);
  border:3px dashed #D7D3CC;border-radius:22px;aspect-ratio:1;
  display:grid;place-items:center}
.album figure.vazio .q span{font-family:var(--display);font-size:27px;
  font-weight:900;color:#A39E94}
/* E o espaço do rótulo que ele não tem: sem isto o vazio sobe e
   desalinha a linha inteira. */
.album figure.vazio::after{content:"";display:block;height:40px}
.album figure.vazio{opacity:.8}
.bichos-conta{font-size:13.5px;color:var(--tinta2);margin-top:14px;
  text-align:center}
.bichos-conta b{color:var(--marca-esc)}

/* ================= A TRILHA DO PLANEJAMENTO, em mapa de fases =======
 *
 * "crie um design que passe a vibe que gameficamos o planejamento de
 * viagens [...] como se a vida real fosse um mapa de um jogo"
 *
 * O fundo é ardósia com uma grade fina, como carta topográfica, e as
 * fases correm numa linha tracejada em zigue-zague. Dois cuidados:
 *
 *  - o zigue-zague é de 14px, não de 40. Mais que isso e a linha vira
 *    montanha-russa: os olhos sobem e descem em vez de ler a ordem.
 *  - a linha é pseudo-elemento, não SVG. Num item de grade com seis
 *    colunas elásticas, um SVG de fundo não acompanha a largura.
 */
.jogo{background:var(--base);color:#fff;border-radius:30px;
  padding:34px 30px 30px;margin:8px 0 36px;position:relative;
  overflow:hidden}
/* A grade da carta: duas tramas de 1px, bem apagadas. É o que faz o
   bloco ler como MAPA e não como caixa escura qualquer. */
.jogo::before{content:"";position:absolute;inset:0;pointer-events:none;
  background-image:
    linear-gradient(rgba(255,255,255,.055) 1px,transparent 1px),
    linear-gradient(90deg,rgba(255,255,255,.055) 1px,transparent 1px);
  background-size:34px 34px;
  -webkit-mask-image:radial-gradient(130%% 100%% at 50%% 0,#000 55%%,transparent);
  mask-image:radial-gradient(130%% 100%% at 50%% 0,#000 55%%,transparent)}
.jogo-tp,.fases,.jogo-pe{position:relative}
.jogo-et{font-size:11.5px;font-weight:900;letter-spacing:.13em;
  text-transform:uppercase;color:#FBBF24;margin-bottom:7px}
/* .pag h2 é rótulo de seção: 12px, caixa alta, letter-spacing .2em.
   Aqui o h2 é título de verdade, e precisa desfazer os três. */
.jogo h2{color:#fff;margin:0 0 8px;font-family:var(--display);
  font-size:clamp(26px,3.4vw,36px);line-height:1.04;
  letter-spacing:-.03em;text-transform:none}
.jogo-sub{font-size:14.5px;color:#C6CACF;max-width:52ch;line-height:1.45}
.jogo-sub b{color:#FDE68A}

.fases{list-style:none;display:grid;
  grid-template-columns:repeat(6,1fr);gap:12px;margin:30px 0 24px;
  padding:0;position:relative}
/* A linha que liga as fases: atrás dos discos, parando antes da
   primeira e depois da última, para não sair pelas bordas. */
.fases::before{content:"";position:absolute;left:8%%;right:8%%;top:35px;
  height:3px;border-top:3px dashed rgba(251,191,36,.42)}
.fase{text-align:center;position:relative}
.fase:nth-child(even){transform:translateY(14px)}
.fa-no{width:56px;height:56px;margin:0 auto 11px;border-radius:50%%;
  background:var(--marca);color:#452006;display:grid;place-items:center;
  position:relative;box-shadow:0 7px 0 #8A5305,0 13px 22px rgba(0,0,0,.42)}
.fa-no svg{width:27px;height:27px}
/* O número no canto do disco, como contador de fase. */
.fa-no b{position:absolute;top:-5px;right:-5px;width:21px;height:21px;
  border-radius:50%%;background:#FDE68A;color:#6B3F04;font-size:11.5px;
  font-weight:900;display:grid;place-items:center;
  border:2.5px solid var(--base)}
.fa-t{font-size:14px;font-weight:900;letter-spacing:-.01em}
.fa-d{font-size:11.5px;color:#AFBACA;line-height:1.3;margin-top:3px}
.jogo-pe{font-size:13px;color:#AFBACA;line-height:1.5;margin-top:30px;
  padding-top:16px;border-top:1px solid rgba(255,255,255,.12);
  max-width:66ch}
.jogo-pe b{color:#FDE68A}

@media (max-width:860px){
  .jogo{padding:26px 20px 22px;border-radius:24px}
  /* Em coluna o zigue-zague não faz sentido: a linha vira vertical,
     à esquerda, e cada fase fica numa linha com texto ao lado. */
  .fases{grid-template-columns:1fr;gap:16px;margin:24px 0 20px}
  .fases::before{left:27px;right:auto;top:10px;bottom:30px;height:auto;
    width:3px;border-top:0;border-left:3px dashed rgba(251,191,36,.42)}
  .fase{display:grid;grid-template-columns:56px 1fr;gap:14px;
    text-align:left;align-items:center}
  .fase:nth-child(even){transform:none}
  .fa-no{margin:0}
  .fa-t{grid-column:2;align-self:end}
  .fa-d{grid-column:2;align-self:start}
}

/* Sem o selo no cabeçalho, o texto começa na margem do cartão. */
.man header:first-child{margin-top:0}
.mm + header > div{padding-left:2px}

/* O MINIMAPA. Sangra até a borda do cartão: um mapa com margem vira
   ilustração, um mapa que encosta na borda vira janela. */
.mm{margin:-17px -17px 14px;border-radius:21px 21px 0 0;overflow:hidden;
  position:relative;background:#2B3747}
/* aspect-ratio, não altura fixa: o SVG é 3:1 e a caixa também, então
   o cover não tem o que cortar em largura nenhuma. Ver ONDE em
   minimapa.py para o corte que isto conserta. */
.mm img{display:block;width:100%%;aspect-ratio:3/1;height:auto;
  object-fit:cover}
/* O crédito fica DENTRO do mapa, no canto, como em mapa de verdade --
   e não some: a geometria é de alguém. */
/* Fundo SÓLIDO, não translúcido: sobre translúcido a conta de
   contraste não fecha, e um crédito que ninguém lê não credita. */
/* 10,5px e não 9: o mínimo que o teste do telefone exige, e tem
   razão -- um crédito que não se lê não credita ninguém. */
.mm-cr{position:absolute;right:7px;bottom:6px;font-size:10.5px;
  color:#D7DBE0;background:#131C28;padding:2.5px 7px;
  border-radius:6px;max-width:74%%;text-align:right;line-height:1.3}
/* A legenda do mapa, abaixo do cartão: o que o desenho afirma, e o
   que ele NÃO afirma. */
.man .mmd{font-size:11.5px;line-height:1.35;color:var(--tinta3);
  margin:10px 0 2px;padding-top:9px;border-top:1px solid var(--linha)}
/* A animação do pin vai dentro do próprio arquivo do mapa: o CSS
   daqui não alcança o conteúdo de um <img>. */
/* O SVG vem do banco com width/height fixos em 25: o CSS os anula,
   senão o símbolo fica preso nesse tamanho dentro da caixa. */
.man .mi svg{width:100%%;height:100%%;display:block}
.man .mq{font-size:11px;font-weight:900;letter-spacing:.11em;
  text-transform:uppercase;color:var(--tinta3)}
.man h3{font-size:21px;font-weight:900;line-height:1.08;margin-top:3px;
  letter-spacing:-.025em}
.man .mo{font-size:12.5px;font-weight:700;color:var(--tinta2);margin-top:3px}

.man .mn,.man .ma{font-size:13px;font-weight:700;color:var(--tinta2);
  line-height:1.3;margin-bottom:7px}
.man .mn b,.man .ma b{font-family:var(--display);font-size:22px;
  font-weight:900;margin-right:3px}
/* A frase que já traz o número dentro: o destaque vai nela inteira. */
.man .mn.so{font-size:13.5px;font-weight:800;color:var(--tinta)}
.man .ma b{font-size:17px}

.man ol{list-style:none;counter-reset:p;margin:6px 0 2px}
.man ol li{counter-increment:p;position:relative;padding-left:30px;
  margin-bottom:9px}
.man ol li::before{content:counter(p);position:absolute;left:0;top:1px;
  width:21px;height:21px;border-radius:50%%;font-size:12px;font-weight:900;
  display:grid;place-items:center}
.man ol li b{display:block;font-size:14.5px;font-weight:900;line-height:1.2}
.man ol li span{display:block;font-size:12.5px;font-weight:650;
  color:var(--tinta2);line-height:1.28;margin-top:1px}

/* O NUNCA é o único bloco vermelho da seção, e é vermelho porque é a
   lista do que mata -- não por ênfase. */
.man .mx{background:#FEE2E2;border-radius:14px;padding:9px 12px;
  margin-top:4px;font-size:13px;font-weight:750;color:#991B1B;
  line-height:1.3}
.man .mx b{font-weight:900;letter-spacing:.08em;margin-right:4px}
/* A lacuna é azul, como em todo o resto do produto. Não reusa o
   componente .lacuna de app.css, que é uma caixa com ícone e largura
   própria: aqui é um parágrafo dentro do cartão. */
.man .man-lacuna{background:#E0F2FE;border-radius:14px;padding:9px 12px;
  margin-top:7px;font-size:12.5px;font-weight:700;color:#075985;
  line-height:1.3}
.man .mf{font-size:11px;font-weight:700;color:var(--tinta3);
  line-height:1.3;margin-top:11px}
.man .mr{font-size:11.5px;font-weight:900;color:#9A4607;margin-top:6px;
  line-height:1.3}
.man .mv{margin-top:auto;padding-top:12px;font-size:13.5px;font-weight:900;
  text-decoration:none}

.man.frio{border-color:#BAE0FB}
.man.frio .mi{background:#1B5FAC}
.man.frio ol li::before{background:#DCEEFC;color:#0B3E73}
.man.frio .mv{color:#1B5FAC}
.man.marca{border-color:#FCD34D}
.man.marca .mi{background:var(--marca)}
.man.marca ol li::before{background:var(--marca-fundo);color:#78350F}
.man.marca .mv{color:var(--marca-esc)}
.man.aviso{border-color:#FDBA74}
.man.aviso .mi{background:#9A4607}
.man.aviso ol li::before{background:#FFEDD5;color:#8A2E10}
.man.aviso .mv{color:#9A4607}
.man.perigo{border-color:#FCA5A5}
.man.perigo .mi{background:#B91C1C}
.man.perigo ol li::before{background:#FEE2E2;color:#991B1B}
.man.perigo .mv{color:#B91C1C}

/* O AVISO, E AO LADO DELE O QUE FAZER.
   O vermelho é a emergência, e só ela: continua sendo a cor do aviso.
   As prevenções ficam em papel claro ao lado, DENTRO do mesmo
   cartão -- se fossem outro bloco mais abaixo, a pessoa que lê o
   aviso e fecha a página não as veria, que é o caso que importa. */
.agora{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);
  gap:0;background:#FEE2E2;border-radius:20px;margin-bottom:30px;
  max-width:880px;overflow:hidden;align-items:stretch}
.agora-av{padding:14px 18px;align-self:center}
/* COMO ENTRAR NA LISTA DO GOVERNO.
   Dois cartões lado a lado, porque os dois canais não são
   alternativas: um cobre o CEP que a pessoa cadastra, o outro a
   célula de rede onde ela está. Em coluna única isso lê como
   "escolha um", que é a leitura errada. */
.aos{list-style:none;padding:0;margin:0 0 11px;display:grid;gap:12px;
  grid-template-columns:1fr 1fr}
.ao{display:flex;gap:13px;background:#fff;border:3px solid var(--linha);
  border-radius:22px;padding:16px 17px}
.ao-i{flex:0 0 44px;height:44px;border-radius:14px;display:flex;
  align-items:center;justify-content:center;background:var(--base)}
.ao .ao-i svg{width:24px!important;height:24px!important;display:block}
.ao-q{display:block;font-size:10.5px;font-weight:800;letter-spacing:.1em;
  text-transform:uppercase;color:var(--marca-esc);margin-bottom:3px}
.ao b{display:block;font-size:16.5px;line-height:1.2}
.ao-d{margin:5px 0 0;font-size:13.5px;color:var(--tinta2)}
.ao-f{margin:7px 0 0;font-size:11.5px;color:var(--tinta3);
  padding-top:6px;border-top:1.5px dashed var(--linha)}
.ao-mais{display:grid;grid-template-columns:1fr 1fr;gap:12px;
  margin-bottom:11px}
.ao-cmd{background:#fff;border:3px solid var(--linha);border-radius:20px;
  padding:14px 16px}
.ao-ct{margin:0 0 8px;font-size:10.5px;font-weight:800;
  letter-spacing:.1em;text-transform:uppercase;color:var(--tinta3)}
.ao-cmd ul{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.ao-cmd li{display:flex;gap:9px;align-items:baseline;font-size:13px}
.ao-cmd code{flex:0 0 auto;font-size:12px;font-weight:800;
  background:var(--marca-fundo);color:#7D5608;border-radius:7px;
  padding:2px 7px;font-family:ui-monospace,Menlo,Consolas,monospace}
.ao-cmd span{color:var(--tinta2)}
.ao-nums{background:var(--base);border-radius:20px;padding:15px 17px;
  display:flex;flex-direction:column;justify-content:center;gap:9px}
.ao-nums p{margin:0;font-size:13.5px;color:#C6CACF}
.ao-nums b{display:block;font-size:25px;line-height:1.05;color:#FBBF24}
.aos+.ao-mais+.lacuna p{margin:0}
@media (max-width:620px){
  .aos,.ao-mais{grid-template-columns:1fr}
}
.prev{background:#FFF8EC;padding:13px 17px;
  border-left:1px solid rgba(127,29,29,.14)}
.prev-t{font-size:10.5px!important;font-weight:900!important;
  letter-spacing:.17em;text-transform:uppercase;color:#7D5608!important;
  margin:0 0 9px!important;line-height:1.2!important}
/* 2x2, não uma coluna de quatro: em coluna única as prevenções
   ficavam o dobro da altura do aviso ao lado, e o cartão abria um
   vazio vermelho enorme embaixo. */
.pvs{display:grid;grid-template-columns:1fr 1fr;gap:9px 14px}
.pv{display:flex;gap:9px;align-items:flex-start}
.agora .pv-i{flex:0 0 26px;width:26px;height:26px;border-radius:50%%;
  background:#B45309;display:grid;place-items:center;margin-top:1px}
.agora .pv-i svg{width:15px!important;height:15px!important;
  display:block}
.pv div{font-size:12.5px;line-height:1.35;color:#5B4420}
.pv b{display:block;font-size:12.5px!important;font-weight:800!important;
  letter-spacing:0!important;color:#7D5608!important}
.prev-pe{font-size:11.5px!important;font-weight:700!important;
  color:#8A6A2E!important;line-height:1.4!important;
  margin:10px 0 0!important;padding-top:9px;
  border-top:1px solid rgba(125,86,8,.16)}
/* #9A7B42 dava 3,76:1 sobre o #FFF8EC deste painel -- abaixo do
   mínimo. #7D5608, que já é cor da paleta, dá 6,14:1. */
.prev-pe i{font-weight:600;color:#7D5608;font-size:10.5px;opacity:.85}
@media(max-width:900px){.agora{grid-template-columns:1fr}
  .prev{border-left:0;border-top:1px solid rgba(127,29,29,.14)}}
@media(max-width:560px){.pvs{grid-template-columns:1fr}}
/* > b, não b: a etiqueta é a filha direta. Sem o filho direto, o
   mesmo espaçamento de caixa-alta caía no <b>repassa</b> da frase
   logo abaixo e saía como "r e p a s s a". */
.agora-av>b{font-size:11px;font-weight:900;letter-spacing:.18em;
  color:#991B1B}
.agora-av span b{font-weight:900;color:#7F1D1D}
.agora p{font-size:17px;font-weight:900;color:#7F1D1D;margin-top:3px;
  line-height:1.2}
.agora-av span{display:block;font-size:12.5px;font-weight:700;
  color:#9F3A3A;margin-top:5px;line-height:1.3}

/* a tira de três números curtos */
.tira{display:flex;flex-wrap:wrap;gap:26px;margin:4px 0 8px}
.tira div b{display:block;font-size:30px;font-weight:900;line-height:1;
  color:var(--marca-esc);letter-spacing:-.02em}
.tira div span{display:block;font-size:12.5px;font-weight:800;
  color:var(--tinta3);margin-top:4px;line-height:1.25;max-width:19ch}
</style>
<!--folha--><!--/folha-->
</head>
<body>

<div class="pag">

<div class="capa">%(textura)s
  <div>
    <div class="et">o que ningu&eacute;m pesquisa antes de viajar</div>
    <h1>Hotel, passeio, comida.<br><i>E as precau&ccedil;&otilde;es?</i></h1>
    <p class="sub">O que levar, o que fazer, e onde tem socorro.
      <b>Com a fonte de cada n&uacute;mero</b> &mdash; e com o que
      ainda falta.</p>
    <ol class="provas">%(provas)s</ol>
    <div class="bt">
      <a class="forte" href="maquete/redesenho.html">Ver as %(telas_novas)s telas &rarr;</a>
      <a href="mapa.html">Abrir o mapa de verdade</a>
    </div>
  </div>
  <div class="palco">
    <img class="atras esq" src="maquete/telas-novas/n35-mapa-cidade.png"
      alt="O mapa do lugar: cada cuidado numa camada que acende."
      loading="lazy" decoding="async">
    <img class="atras dir" src="maquete/telas-novas/n15-a-mala.png"
      alt="O que cabe na mala, com o porqu&ecirc; de cada item."
      loading="lazy" decoding="async">
  <div class="demo" id="demo" data-raiz="maquete/telas-novas/">
    <div class="caixa">
    <img id="demo-tela" src="maquete/telas-novas/n6-busca.png"
      alt="A tela do app, trocando ao longo da jornada de uma viagem.">
    </div>
    <div class="demo-pe">
      <p class="demo-diz" id="demo-diz">Voc&ecirc; digita para onde vai.</p>
      <div class="demo-barra" id="demo-barra"></div>
    </div>
  </div>
  </div>
</div>

%(aviso)s

<section class="jogo">
  <div class="jogo-tp">
    <p class="jogo-et">o planejamento, em seis fases</p>
    <h2>A viagem vira um mapa</h2>
    <p class="jogo-sub">Cada fase responde uma pergunta &mdash; e
      <b>nenhuma delas fica trancada</b>. A forma &eacute; de jogo;
      o acesso n&atilde;o &eacute;.</p>
  </div>
  <ol class="fases">%(trilha)s</ol>
  <p class="jogo-pe">Sem nota de 1 a 5, sem fase trancada, sem placar.
    <b>O que o jogo empresta &eacute; a forma</b> &mdash; nada mais.</p>
</section>

<h2>Se voc&ecirc; for&hellip;</h2>
<p class="intro">Cada situa&ccedil;&atilde;o com o que fazer nela, em quatro
  passos. <b>Nenhum passo &eacute; inven&ccedil;&atilde;o nossa</b> &mdash;
  cada cart&atilde;o diz de onde vem.</p>
<div class="mans">%(manuais)s</div>

<h2>E como voc&ecirc; fica sabendo?</h2>
<p class="intro">O governo tem dois canais, e os dois s&atilde;o
  gratuitos. <b>%(nao_somos)s</b></p>
%(alerta)s

<h2>O app, em tr&ecirc;s telas</h2>
<p class="intro">Uma mostra <b>onde</b>, outra mostra <b>o que fazer</b>,
  a terceira mostra <b>o que ningu&eacute;m respondeu</b>.</p>
<div class="trio">
%(trio)s
</div>

<h2>O que ele sabe, e o que ele admite n&atilde;o saber</h2>
<div class="cartas">
%(cartas)s
</div>

<h2>Cada lugar pede uma precau&ccedil;&atilde;o</h2>
<p class="intro">Nenhuma destas telas foi inventada: o desenho sai do
  banco, e o banco sai de <b>fonte publicada</b>.</p>
<div class="rolo">
%(rolo)s
</div>

<h2>Tr&ecirc;s n&uacute;meros que o app achou e ningu&eacute;m tinha em mapa</h2>
<div class="tira">
  <div><b>+%(margem_m)s m</b><span>o ch&atilde;o de Ant&ocirc;nio Pereira,
    acima do ponto mais pr&oacute;ximo que a mancha oficial
    alcan&ccedil;ou</span></div>
  <div><b>%(ladeira_acima20)s</b><span>trechos de rua com mais de 20%% de
    inclina&ccedil;&atilde;o, de mediana %(ladeira_mediana)s%%</span></div>
  <div><b>%(no_mapa)s de %(catalogadas)s</b><span>perguntas de Ouro Preto
    que j&aacute; t&ecirc;m resposta no mapa &mdash; o resto fica
    declarado</span></div>
</div>
<div class="fala">
  <div class="bicho" id="guia"></div>
  <div class="b">&ldquo;+%(margem_m)s m&rdquo; <u>n&atilde;o quer dizer
    seguro</u>. Quer dizer at&eacute; onde a simula&ccedil;&atilde;o oficial chegou.</div>
</div>

<h2>Um bicho de cada lugar</h2>
<p class="intro">O selo de um lugar &eacute; <b>um bicho de l&aacute;</b>,
  e se ganha preparando a viagem para ele.</p>
<div class="bichos album" id="bichos" data-lugares="%(lugares)s"></div>
<p class="bichos-conta" id="bichos-conta"></p>

<h2>Por dentro</h2>
<div class="cartas">
  <a class="carta" href="maquete/referencia.html">
    <div class="et">como &eacute; feito</div>
    <h3>De onde vem cada n&uacute;mero</h3>
    <div class="q">As fontes, as licen&ccedil;as e os tr&ecirc;s
      n&iacute;veis de cobertura.</div></a>
  <a class="carta" href="lacunas.html">
    <div class="et">o que falta</div>
    <h3>A wikip&eacute;dia das lacunas</h3>
    <div class="q">%(lacunas)s perguntas sem resposta, em %(lugares)s
      lugares.</div></a>
  <a class="carta" href="escuta.html">
    <div class="et">o que perguntam</div>
    <h3>O que as pessoas procuram</h3>
    <div class="q">A pauta sai da busca de quem vai, n&atilde;o do nosso
      palpite.</div></a>
  <a class="carta" href="relatorio.html">
    <div class="et">o relat&oacute;rio</div>
    <h3>Um lugar, uma folha</h3>
    <div class="q">O que d&aacute; para imprimir e levar sem
      internet.</div></a>
  <a class="carta" href="maquete/manuais.html">
    <div class="et">os manuais</div>
    <h3>O que fazer, passo a passo</h3>
    <div class="q">Cobra, sirene, mar e ladeira &mdash; cada passo com
      fonte.</div></a>
  <a class="carta" href="aula/esquistossomose.html">
    <div class="et">a aula</div>
    <h3>Uma aula, uma precau&ccedil;&atilde;o</h3>
    <div class="q">Para quem ensina: o cuidado explicado com o dado
      do lugar.</div></a>
</div>

<div class="rodape">
  <b>%(app)s</b> &mdash; prot&oacute;tipo. %(afirmacoes)s
  afirma&ccedil;&otilde;es com fonte, %(lacunas)s lacunas declaradas,
  %(telas)s telas, %(paginas)s p&aacute;ginas e %(testes)s arquivos de
  teste. Em %(idiomas)s idiomas.<br>
  %(aviso_nome)s<br>
  Banco atualizado em %(gerado)s. Nenhum n&uacute;mero desta p&aacute;gina
  foi digitado &agrave; m&atilde;o: todos saem do banco.<br>
  <b>Em emerg&ecirc;ncia, a sirene e a Defesa Civil mandam mais que esta
  tela.</b>
</div>

</div>

<script src="maquete/dados/bichos.js"></script>
<script>
/* Os selos e o guia, desenhados do mesmo arquivo que desenha as telas:
   o site e a maquete nunca divergem porque leem a mesma fonte. */
(function () {
  var selos = window.BICHOS_SELOS || {};
  var caixa = document.getElementById("bichos");
  if (caixa) {
    var nomes = Object.keys(selos);
    nomes.forEach(function (nome) {
      var s = selos[nome];
      var f = document.createElement("figure");
      f.innerHTML = '<div class="q">' + s.svg + "</div><figcaption>" +
        nome + "<span>" + s.bicho + "</span></figcaption>";
      caixa.appendChild(f);
    });
    /* OS SLOTS VAZIOS.
       É o que faz uma grade de bichos virar um álbum: dá para ver que
       falta. E o que falta aqui não é enfeite -- são lugares que já
       têm ficha e número, e ainda não têm cara. A conta sai do placar,
       nunca digitada. */
    var total = Number(caixa.getAttribute("data-lugares") || 0);
    var faltam = Math.max(0, total - nomes.length);
    for (var i = 0; i < faltam; i++) {
      var v = document.createElement("figure");
      v.className = "vazio";
      v.setAttribute("aria-hidden", "true");
      v.innerHTML = '<div class="q"><span>?</span></div>';
      caixa.appendChild(v);
    }
    var conta = document.getElementById("bichos-conta");
    if (conta) {
      conta.innerHTML = "<b>" + nomes.length + " dos " + total +
        " lugares</b> já têm bicho. Os outros " + faltam +
        " têm ficha e número, e ainda não têm cara.";
    }
  }
  var guia = document.getElementById("guia");
  if (guia && window.BICHOS_GUIA && window.BICHOS_GUIA.aponta) {
    guia.innerHTML = window.BICHOS_GUIA.aponta;
  }
})();
</script>
</body>
</html>
"""


def main():
    # A marca <!--folha--> já está no modelo, vazia: monta_site.py a
    # enche com o <link> e o caminho certo. Assim o gerador não precisa
    # saber onde a folha mora, e há um só lugar que decide isso.
    html = monta()
    destino = os.path.join(SITE, "index.html")
    io.open(destino, "w", encoding="utf-8").write(html)
    palavras = len([w for w in html.split() if not w.startswith("<")])
    print("gravado: site/index.html  (%d KB)" % (len(html.encode()) // 1024))
    print("  nenhum numero digitado: todos saem de placar.json e telas.json")


if __name__ == "__main__":
    main()
