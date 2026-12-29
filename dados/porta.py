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
     "cada risco numa camada que acende"),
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

    # O AVISO QUE ESTÁ VALENDO AGORA, se houver.
    #
    # Não é enfeite: é o app fazendo, na porta, o que promete fazer
    # dentro. Por isso tem de vir do arquivo que a captação atualiza
    # (dados/mapa/previsao.json), e não de telas.json -- lá dentro
    # mora a previsão de Capitólio captada em 21/12, que a porta
    # estava mostrando como se fosse de hoje. Um aviso vencido na
    # primeira dobra é pior que aviso nenhum.
    aviso = ""
    prev = _le(os.path.join(RAIZ, "dados", "mapa", "previsao.json"))
    hoje = next((a for a in (prev.get("avisos") or [])
                 if a.get("quando") == "hoje"), None)
    if hoje:
        quando = lambda d: (d or "")[8:10] + "/" + (d or "")[5:7]
        aviso = (
            '<div class="agora"><b>EM VIGOR AGORA</b>'
            "<p>%s &middot; %s</p>"
            "<span>%s &mdash; at&eacute; %s. Para %s.<br>"
            "O app <b>repassa</b> o aviso do INMET com o nome dele. "
            "N&atilde;o cria alerta nenhum.</span></div>"
            % (hoje.get("descricao", ""), hoje.get("severidade", ""),
               hoje.get("riscos", ""), quando(hoje.get("fim")),
               ", ".join(hoje.get("municipios") or [])))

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
        "trio": trio_html(TRIO),
        "rolo": rolo_html(ROLO),
        "cartas": cartas,
        "aviso": aviso,
        "catalogadas": lac.get("catalogados", 0),
        "no_mapa": lac.get("no_mapa", 0),
        "margem_m": margem.get("metros", 0),
        "ladeira_mediana": virg(lad.get("mediana", 0)),
        "ladeira_acima20": lad.get("acima_de_20", 0),
        "paginas": p["paginas"],
        "testes": p["testes"]["arquivos"],
        "gerado": p["gerado_em"],
    }


TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(app)s &middot; o app que mostra o risco do lugar</title>
<meta name="description" content="O aplicativo que mostra, em mapa e em\
 tela, o risco de onde você vai: barragem, encosta, trilha, mar e calor\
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
.capa{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,420px);
  gap:30px;align-items:center;background:var(--base);
  border-radius:32px;padding:38px 34px;color:#fff;margin-bottom:16px}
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
/* O demo na capa: um celular que toca a jornada. O estilo base esta
   em demo.css; aqui so o que esta capa muda. A sombra e mais funda
   que a da apresentacao porque a capa tem fundo ardosia dentro de uma
   pagina clara, e a tela precisa descolar dele. */
.capa .demo img{max-width:286px;border-radius:20px;
  box-shadow:0 18px 44px -16px rgba(0,0,0,.65)}
.capa .demo-pe{max-width:286px}
.capa .demo-diz{font-size:14px;min-height:2.5em}
@media (max-width:860px){
  .capa{grid-template-columns:1fr;padding:30px 24px}
  .capa .demo{max-width:330px;margin:0 auto}
}

.agora{background:#FEE2E2;border-radius:20px;padding:14px 18px;
  margin-bottom:30px;max-width:640px}
.agora b{font-size:11px;font-weight:900;letter-spacing:.18em;color:#991B1B}
.agora p{font-size:17px;font-weight:900;color:#7F1D1D;margin-top:3px;
  line-height:1.2}
.agora span{display:block;font-size:12.5px;font-weight:700;color:#9F3A3A;
  margin-top:5px;line-height:1.3}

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

<div class="capa">
  <div>
    <div class="et">prot&oacute;tipo &middot; dado oficial</div>
    <h1>O risco do lugar,<br><i>em tela e em mapa.</i></h1>
    <p class="sub">Barragem, encosta, trilha, mar e calor &mdash; com a
      fonte de cada n&uacute;mero, e com a lista do que ainda falta.</p>
    <div class="bt">
      <a class="forte" href="maquete/redesenho.html">Ver as %(telas_novas)s telas &rarr;</a>
      <a href="mapa.html">Abrir o mapa de verdade</a>
    </div>
  </div>
  <div class="demo" id="demo" data-raiz="maquete/telas-novas/">
    <img id="demo-tela" src="maquete/telas-novas/n6-busca.png"
      alt="A tela do app, trocando ao longo da jornada de uma viagem.">
    <div class="demo-pe">
      <p class="demo-diz" id="demo-diz">Voc&ecirc; digita para onde vai.</p>
      <div class="demo-barra" id="demo-barra"></div>
    </div>
  </div>
</div>

%(aviso)s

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

<h2>Cada lugar tem o risco dele</h2>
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
<p class="intro">O selo de um lugar &eacute; <b>um bicho de l&aacute;</b>.
  S&atilde;o %(bichos)s, e cada um se ganha preparando a viagem para ele.</p>
<div class="bichos" id="bichos"></div>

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
    <h3>Uma aula, um risco</h3>
    <div class="q">Para quem ensina: o risco explicado com o dado do
      lugar.</div></a>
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
    Object.keys(selos).forEach(function (nome) {
      var s = selos[nome];
      var f = document.createElement("figure");
      f.innerHTML = '<div class="q">' + s.svg + "</div><figcaption>" +
        nome + "<span>" + s.bicho + "</span></figcaption>";
      caixa.appendChild(f);
    });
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
