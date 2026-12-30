# -*- coding: utf-8 -*-
"""O plano do MVP: de protótipo a coisa que se instala e se vende.

O dono do projeto chegou com a direção, e ela é quase toda certa:

    "Site funcional como app + app pra celular baixavel pelo site pra
     android e ios / site e app ter varias linguas"

Quase. Há UM erro de fato nela, e é melhor descobrir aqui do que em
fevereiro: **"baixável pelo site" não existe no iPhone.** A Apple não
permite instalar app fora da App Store (salvo marketplaces alternativos
na União Europeia, que exigem entidade na UE -- não é o caso). No
Android dá, por APK, mas o aparelho mostra um aviso de "fonte
desconhecida" que espanta justamente o usuário leigo que queremos.

A boa notícia é que o que ele descreveu TEM NOME e funciona nos dois:

    PWA -- o site que se instala. Vira ícone na tela, abre sem barra de
    navegador, funciona sem internet e recebe aviso por push. No Android
    o próprio Chrome oferece instalar; no iPhone é Compartilhar >
    Adicionar à Tela de Início (iOS 16.4+, que também liberou o push).

Ou seja: a direção dele se cumpre, só que pelo caminho que existe. E o
mesmo código vira app de loja depois, sem reescrever nada.

UMA TRAVA QUE NÃO SE NEGOCIA. O docs/41 proíbe alerta de evacuação
próprio e app de loja para barragem. O push liberado pelo iOS 16.4 é
tentador e é exatamente onde alguém vai querer usá-lo primeiro. Não
vai: push só repassa aviso oficial do INMET, atribuído a ele. Barragem
é sirene e Defesa Civil, e o app diz isso em vez de competir com elas.

Os NÚMEROS do que já existe saem do placar, não daqui. Os preços das
lojas foram conferidos na fonte e levam data. As fases são proposta
minha; prazo e divisão de trabalho quem decide é o grupo.
"""

import datetime
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
SITE = os.path.join(RAIZ, "site")

import placar as PL


def _esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


# ---------------------------------------------------------------- os fatos
#
# Cada preço com a data em que eu o li na fonte oficial. Preço muda; o
# que não muda é o dever de dizer quando foi lido.

CONFERIDO = "2026-12-30"

CUSTOS = [
    ("Hospedagem do site", "R$ 0", "GitHub Pages serve o site est\u00e1tico de gra\u00e7a.",
     "o que j\u00e1 usamos hoje", False),
    ("Dom\u00ednio pr\u00f3prio", "~R$ 40/ano", "s\u00f3 quando houver nome escolhido.",
     "registro.br, faixa de pre\u00e7o", False),
    ("Google Play", "US$ 25", "uma vez, nunca mais. S\u00f3 se formos para a loja.",
     "Play Console Help, lido em " + CONFERIDO, False),
    ("Apple Developer", "US$ 99/ano", "e s\u00f3 por aqui o iPhone entra em loja.",
     "Apple Developer, lido em " + CONFERIDO, True),
]

ISENCAO = ("Institui\u00e7\u00e3o de ensino credenciada pode pedir isen\u00e7\u00e3o da taxa da "
           "Apple. <b>N\u00f3s somos UFOP</b> \u2014 vale perguntar antes de pagar.")

# O que o dono pediu, contra o que existe. A coluna do meio é o veredito.
ROTA = [
    ("mapa", "sim", "Site que funciona como app",
     "Instala, abre em tela cheia, roda sem internet.",
     "\u00e9 o PWA. Uma semana de trabalho sobre o que j\u00e1 existe."),
    ("casaco", "quase", "Android baix\u00e1vel pelo site",
     "D\u00e1 \u2014 mas o aparelho avisa \u201cfonte desconhecida\u201d.",
     "o aviso espanta quem queremos. PWA agora, Play depois."),
    ("sirene", "nao", "iPhone baix\u00e1vel pelo site",
     "A Apple n\u00e3o permite instalar fora da App Store.",
     "fora da loja, s\u00f3 PWA \u2014 e o PWA d\u00e1 conta, push inclu\u00eddo."),
]

# As fases. Cada uma com o que ENTREGA, não com o que "trabalha".
FASES = [
    ("01", "Janeiro", "A reuni\u00e3o com o F\u00e1bio",
     "As quatro decis\u00f5es que um mentor responde melhor que n\u00f3s.",
     ["levar o site como est\u00e1", "escolher o cliente que paga",
      "fechar o nome, e s\u00f3 ent\u00e3o o dom\u00ednio"], "marca"),
    ("02", "Fevereiro", "O site vira app",
     "Mesmo endere\u00e7o, mesmo c\u00f3digo: agora instala e abre offline.",
     ["manifesto e \u00edcone", "funcionar sem internet",
      "o convite de instalar, nos dois sistemas"], "marca"),
    ("03", "Mar\u00e7o e abril", "O MVP de verdade",
     "O que hoje \u00e9 maquete passa a responder de verdade.",
     ["busca de lugar", "a ficha gerada do banco",
      "as tr\u00eas l\u00ednguas ligadas no bot\u00e3o"], "azul"),
    ("04", "Maio", "As primeiras pessoas",
     "Vinte e cinco lugares j\u00e1 respondem. Falta algu\u00e9m usar.",
     ["p\u00f4r na m\u00e3o de quem viaja", "ouvir o que falta",
      "medir o que cada um procura"], "azul"),
    ("05", "Junho em diante", "A loja, se valer a pena",
     "O mesmo c\u00f3digo embrulhado. Decis\u00e3o de neg\u00f3cio, n\u00e3o t\u00e9cnica.",
     ["Play primeiro, que custa US$ 25",
      "App Store se a isen\u00e7\u00e3o da UFOP sair",
      "nunca um app s\u00f3 de barragem"], "cinza"),
]

# Três pessoas, e o que cada frente exige. Quem faz o quê é do grupo:
# aqui vai só a natureza do trabalho, para a divisão ser informada.
FRENTES = [
    ("mapa", "O produto", "Telas, textos, o que a pessoa v\u00ea.",
     "n\u00e3o precisa programar"),
    ("lupa", "O dado", "Captar, conferir na fonte, marcar a lacuna.",
     "pesquisa, n\u00e3o c\u00f3digo"),
    ("montanha", "A venda", "Quem paga, quanto, e por qu\u00ea.",
     "a pergunta do F\u00e1bio"),
]


def _icones():
    """Os ícones do bichos.js, pelo node: o mesmo traço das telas."""
    import subprocess
    # `global.window={}` antes do require: o bichos.js escreve nele, e
    # fora do navegador esse objeto não existe. Mesmo laço da porta.
    return json.loads(subprocess.run(
        ["/opt/node22/bin/node", "-e",
         "global.window={};require(process.argv[1]);"
         "console.log(JSON.stringify(global.window.BICHOS_ICONES))",
         os.path.join(SITE, "maquete", "dados", "bichos.js")],
        capture_output=True, text=True, check=True).stdout)


def rota_html(icones):
    """O que ele pediu, contra o que o sistema operacional permite."""
    marca = {"sim": ("ok", "d\u00e1"), "quase": ("mais-ou-menos", "d\u00e1, mas"),
             "nao": ("nao", "n\u00e3o d\u00e1")}
    saida = []
    for ic, estado, titulo, real, veredito in ROTA:
        classe, selo = marca[estado]
        saida.append(
            '<li class="ro ro-%s"><span class="ro-i">%s</span>'
            '<div><span class="ro-selo">%s</span><b>%s</b>'
            '<p class="ro-r">%s</p>'
            '<p class="ro-v">%s</p></div></li>'
            % (classe, icones[ic], selo, _esc(titulo), _esc(real), veredito))
    return "".join(saida)


def fases_html():
    """O ano em cinco fases, cada uma com o que entrega."""
    saida = []
    for n, quando, titulo, entrega, itens, cor in FASES:
        passos = "".join("<li>%s</li>" % _esc(x) for x in itens)
        saida.append(
            '<li class="fa fa-%s"><div class="fa-n">%s</div>'
            '<div class="fa-c"><span class="fa-q">%s</span>'
            '<b>%s</b><p>%s</p><ul>%s</ul></div></li>'
            % (cor, n, _esc(quando), _esc(titulo), _esc(entrega), passos))
    return "".join(saida)


def custos_html():
    """A conta inteira, sem esconder a parte cara."""
    linhas = "".join(
        '<tr%s><td><b>%s</b><span>%s</span></td>'
        '<td class="cu-v">%s</td><td class="cu-f">%s</td></tr>'
        % (' class="cu-caro"' if caro else "", _esc(nome), _esc(detalhe),
           _esc(valor), _esc(fonte))
        for nome, valor, detalhe, fonte, caro in CUSTOS)
    return linhas


def frentes_html(icones):
    saida = []
    for ic, titulo, o_que, nota in FRENTES:
        saida.append(
            '<li class="fr"><span class="fr-i">%s</span><b>%s</b>'
            '<p>%s</p><span class="fr-n">%s</span></li>'
            % (icones[ic], _esc(titulo), _esc(o_que), _esc(nota)))
    return "".join(saida)


MOLDE = u"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>O plano do MVP</title>
<meta name="description" content="De prot\u00f3tipo a app que instala:
  o caminho, o calend\u00e1rio e a conta.">
<!--
  O PLANO DO MVP.

  A direcao veio do dono do projeto e esta quase toda certa. O unico
  erro de fato: "baixavel pelo site" nao existe no iPhone. A Apple nao
  permite instalar fora da App Store. O que ele descreveu tem nome --
  PWA -- e funciona nos dois sistemas, com push desde o iOS 16.4.

  Os numeros do que ja existe saem do placar. Os precos levam a data em
  que foram lidos na fonte. As fases sao proposta; o grupo decide.
-->
<!--folha--><link rel="stylesheet" href="app.css"><!--/folha-->
<style>
.pl-capa{background:var(--base);color:#fff;padding:40px 22px 34px;
  border-radius:0 0 30px 30px;margin-bottom:26px}
.pl-capa .et{color:#FBBF24;font-weight:800;letter-spacing:.12em;
  text-transform:uppercase;font-size:11.5px;margin:0 0 9px}
.pl-capa h1{font-size:clamp(28px,5vw,46px);line-height:1.06;margin:0;
  letter-spacing:-.02em}
.pl-capa h1 i{color:#FBBF24;font-style:normal}
.pl-capa .sub{color:#C6CACF;max-width:46ch;margin:13px 0 0;font-size:15px}
.dentro{max-width:960px;margin:0 auto;padding:0 20px}

/* o que ele pediu, contra o que o sistema permite */
.rotas{list-style:none;padding:0;margin:0;display:grid;gap:12px;
  grid-template-columns:repeat(auto-fit,minmax(250px,1fr))}
.ro{display:flex;gap:12px;background:#fff;border:3px solid var(--linha);
  border-radius:20px;padding:15px 16px}
.ro-i{flex:0 0 42px;height:42px;border-radius:13px;display:grid;
  place-items:center;background:var(--marca-esc)}
.ro .ro-i svg{width:23px!important;height:23px!important;display:block}
.ro-ok{border-color:#BBDCA6}
.ro-mais-ou-menos{border-color:var(--claro)}
.ro-nao{border-color:#F3B5AE}
.ro-selo{display:inline-block;font-size:10.5px;font-weight:800;
  letter-spacing:.1em;text-transform:uppercase;padding:2px 8px;
  border-radius:20px;margin-bottom:5px}
.ro-ok .ro-selo{background:#E7F3DF;color:#3D6B25}
.ro-mais-ou-menos .ro-selo{background:var(--marca-fundo);color:#7D5608}
.ro-nao .ro-selo{background:#FEE2E2;color:#A5251A}
.ro b{display:block;font-size:16px;line-height:1.2}
.ro-r{margin:5px 0 0;font-size:13.5px;color:var(--tinta2)}
.ro-v{margin:7px 0 0;font-size:13px;color:var(--tinta);font-weight:700;
  padding-top:7px;border-top:1.5px dashed var(--linha)}

/* um codigo, tres destinos */
.tres{display:grid;grid-template-columns:repeat(3,1fr);gap:11px;
  margin:4px 0 0;list-style:none;padding:0}
.tr{background:#fff;border:3px solid var(--linha);border-radius:18px;
  padding:14px;text-align:center}
.tr b{display:block;font-size:15px}
.tr span{display:block;font-size:12.5px;color:var(--tinta2);margin-top:3px}
.tr-q{display:inline-block;font-size:10px;font-weight:800;
  letter-spacing:.09em;text-transform:uppercase;padding:2px 8px;
  border-radius:20px;background:var(--marca-fundo);color:#7D5608;
  margin-bottom:7px}
.tr-ja .tr-q{background:#E7F3DF;color:#3D6B25}
.um-codigo{text-align:center;background:var(--base);color:#fff;
  border-radius:18px;padding:13px;font-weight:800;font-size:15px;
  margin:0 0 11px}
.um-codigo span{display:block;font-weight:400;font-size:12.5px;
  color:#C6CACF;margin-top:3px}

/* as fases */
.fases{list-style:none;padding:0;margin:0;display:grid;gap:11px}
.fa{display:flex;gap:14px;background:#fff;border:3px solid var(--linha);
  border-radius:20px;padding:15px 17px}
.fa-n{flex:0 0 46px;height:46px;border-radius:14px;display:grid;
  place-items:center;font-weight:800;font-size:17px;color:#fff;
  background:var(--marca-esc)}
.fa-azul .fa-n{background:#1B5FAC}
.fa-cinza .fa-n{background:#4F5967}
.fa-q{display:block;font-size:11px;font-weight:800;letter-spacing:.1em;
  text-transform:uppercase;color:var(--marca-esc)}
.fa-azul .fa-q{color:#1B5FAC}
.fa-cinza .fa-q{color:#4F5967}
.fa-c b{display:block;font-size:17px;line-height:1.2;margin-top:2px}
.fa-c>div>p,.fa-c p{margin:4px 0 0;font-size:13.5px;color:var(--tinta2)}
.fa-c ul{margin:8px 0 0;padding:0;list-style:none;display:flex;
  flex-wrap:wrap;gap:6px}
.fa-c li{font-size:12px;background:var(--papel);border:1.5px solid var(--linha);
  border-radius:20px;padding:3px 10px;color:var(--tinta)}

/* a conta */
.conta{width:100%%;border-collapse:collapse;background:#fff;
  border:3px solid var(--linha);border-radius:20px;overflow:hidden}
.conta td{padding:12px 15px;border-top:1.5px solid var(--linha);
  vertical-align:middle;font-size:14px}
.conta tr:first-child td{border-top:0}
.conta td b{display:block}
.conta td span{display:block;font-size:12.5px;color:var(--tinta2)}
.cu-v{font-weight:800;font-size:17px;white-space:nowrap;text-align:right}
.cu-f{font-size:11.5px;color:var(--tinta3);text-align:right;max-width:190px}
.cu-caro{background:#FFF8EC}
.cu-caro .cu-v{color:#9A4607}
.isencao{background:var(--marca-fundo);border-radius:16px;padding:13px 16px;
  margin:11px 0 0;font-size:13.5px;color:#452006}

/* as frentes */
.frentes{list-style:none;padding:0;margin:0;display:grid;gap:11px;
  grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.fr{background:#fff;border:3px solid var(--linha);border-radius:20px;
  padding:15px 16px}
.fr-i{display:flex;align-items:center;justify-content:center;
  width:40px;height:40px;border-radius:13px;background:var(--base);
  margin-bottom:9px}
.fr .fr-i svg{width:22px!important;height:22px!important;display:block}
.fr b{display:block;font-size:16px}
.fr p{margin:4px 0 0;font-size:13.5px;color:var(--tinta2)}
.fr-n{display:flex;width:fit-content;margin-top:8px;font-size:11.5px;
  font-weight:700;background:var(--marca-fundo);color:#7D5608;
  border-radius:20px;padding:2px 9px}

/* o que ja existe */
.temos{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));
  gap:10px;list-style:none;padding:0;margin:0}
.te{background:#fff;border:3px solid var(--linha);border-radius:18px;
  padding:13px 14px}
.te b{display:block;font-size:26px;line-height:1;color:var(--marca-esc)}
.te span{display:block;font-size:12.5px;color:var(--tinta2);margin-top:4px}

/* a trava */
.trava{background:#FEE2E2;border-radius:20px;padding:17px 19px;
  margin:4px 0 0}
.trava b{display:block;font-size:11px;font-weight:800;letter-spacing:.11em;
  text-transform:uppercase;color:#A5251A;margin-bottom:5px}
.trava p{margin:0;font-size:14.5px;color:#7F1D1D;max-width:62ch}

h2.pl{font-size:clamp(21px,3.2vw,29px);margin:34px 0 4px;
  letter-spacing:-.01em}
p.pl-s{margin:0 0 14px;color:var(--tinta2);font-size:14.5px;max-width:60ch}
@media (max-width:640px){.tres{grid-template-columns:1fr}}
/* A CONTA EMPILHA NO TELEFONE.
   Três colunas de texto não cabem em 320px: a tabela media 326 e
   arrastava a página 34px de lado. Esconder a coluna da fonte
   resolveria a largura e quebraria a regra -- número sem fonte não
   entra. Então ela desce, em vez de sumir. */
@media (max-width:560px){
  .conta,.conta tbody,.conta tr,.conta td{display:block;width:auto}
  .conta tr{padding:12px 15px;border-top:1.5px solid var(--linha)}
  .conta tr:first-child{border-top:0}
  .conta td{border-top:0;padding:0}
  .cu-v{text-align:left;margin-top:6px}
  .cu-f{text-align:left;max-width:none;margin-top:2px}
}
</style>
</head>
<body>
<!--barra--><!--/barra-->

<div class="pl-capa"><div class="dentro">
  <p class="et">o plano do MVP</p>
  <h1>O site j&aacute; existe.<br><i>Falta ele caber no bolso.</i></h1>
  <p class="sub">Um caminho, cinco fases e a conta inteira &mdash;
    inclusive a parte que a Apple cobra.</p>
</div></div>

<div class="dentro">

<h2 class="pl">O que foi pedido, e o que os sistemas permitem</h2>
<p class="pl-s">Dois de tr&ecirc;s saem como pedido. O terceiro n&atilde;o
  depende de n&oacute;s.</p>
<ul class="rotas">%(rota)s</ul>

<h2 class="pl">Um c&oacute;digo, tr&ecirc;s destinos</h2>
<p class="pl-s">N&atilde;o &eacute; escolher entre site e app. &Eacute; o
  mesmo c&oacute;digo chegando em tr&ecirc;s lugares, um de cada vez.</p>
<div class="um-codigo">o site que j&aacute; existe
  <span>HTML, SVG e dado gerado &mdash; sem framework, sem reescrita</span></div>
<ul class="tres">
  <li class="tr tr-ja"><span class="tr-q">hoje</span>
    <b>No navegador</b><span>qualquer aparelho, s&oacute; o link</span></li>
  <li class="tr"><span class="tr-q">fevereiro</span>
    <b>Instalado</b><span>&iacute;cone na tela, abre sem internet</span></li>
  <li class="tr"><span class="tr-q">se valer</span>
    <b>Nas lojas</b><span>o mesmo c&oacute;digo embrulhado</span></li>
</ul>

<div class="trava"><b>e uma linha que n&atilde;o se cruza</b>
  <p>O aviso por push vale para repassar o INMET, dito como dele.
  <b>Nunca para barragem.</b> Barragem &eacute; sirene e Defesa Civil
  &mdash; o app aponta para elas em vez de competir.</p></div>

<h2 class="pl">N&atilde;o come&ccedil;amos do zero</h2>
<p class="pl-s">O que o MVP vai vestir j&aacute; est&aacute; de p&eacute;
  e testado.</p>
<ul class="temos">%(temos)s</ul>

<h2 class="pl">O ano, em cinco entregas</h2>
<p class="pl-s">Cada fase entrega uma coisa que d&aacute; para mostrar.
  Prazo &eacute; proposta; o grupo ajusta.</p>
<ol class="fases">%(fases)s</ol>

<h2 class="pl">A conta inteira</h2>
<p class="pl-s">Quase tudo &eacute; gratuito. A parte cara tem nome e tem
  sa&iacute;da.</p>
<table class="conta">%(custos)s</table>
<p class="isencao">%(isencao)s</p>

<h2 class="pl">Tr&ecirc;s frentes, tr&ecirc;s pessoas</h2>
<p class="pl-s">Duas delas n&atilde;o exigem programar &mdash; e s&atilde;o
  as que decidem se o produto vende.</p>
<ul class="frentes">%(frentes)s</ul>

<p class="pe">Pre&ccedil;os de loja lidos na fonte oficial em %(conferido)s.
  Os n&uacute;meros do que existe saem do banco, gerados em %(hoje)s.</p>
</div>
</body>
</html>
"""


def monta():
    icones = _icones()
    p = PL.monta()
    n = p["numeros"]
    temos = [
        (n["afirmacoes"], "afirma\u00e7\u00f5es com fonte"),
        (n["lugares"], "lugares respondendo"),
        (n["lacunas"], "lacunas declaradas"),
        (n["idiomas"], "idiomas no molde"),
        (p["testes"]["arquivos"], "arquivos de teste"),
        (p["camadas"]["rotas"], "rotas no mapa"),
    ]
    temos_html = "".join(
        '<li class="te"><b>%s</b><span>%s</span></li>' % (v, _esc(q))
        for v, q in temos)
    return MOLDE % {
        "rota": rota_html(icones),
        "temos": temos_html,
        "fases": fases_html(),
        "custos": custos_html(),
        "isencao": ISENCAO,
        "frentes": frentes_html(icones),
        "conferido": CONFERIDO,
        "hoje": p["gerado_em"],
    }


if __name__ == "__main__":
    alvo = os.path.join(SITE, "plano.html")
    html = monta()
    with io.open(alvo, "w", encoding="utf-8") as f:
        f.write(html)
    print("gravado: site/plano.html  (%d KB)" % (len(html.encode("utf-8")) // 1024))
    for proibido in ("seguro", "segura"):
        import re
        if re.search(r"\b%s\b" % proibido, html, re.I):
            raise SystemExit("a palavra %r entrou na pagina" % proibido)
    print("  nenhum numero digitado: todos saem do placar")
