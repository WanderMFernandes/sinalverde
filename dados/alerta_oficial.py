#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Como entrar na lista de alerta do governo -- que o app nunca substitui.

O BURACO QUE ISTO FECHA

O `docs/41` proibe o app de emitir alerta de evacuacao proprio, e a
proibicao esta certa: barragem e sirene e Defesa Civil, e um segundo
alerta concorrendo com o oficial mata gente. Mas a proibicao deixava
um buraco que ninguem tinha nomeado:

    a pessoa fica sabendo que existe um canal oficial,
    e nao fica sabendo como entrar nele.

A resposta apareceu testando outra coisa (ver docs/46): o governo ja
tem o canal, e gratuito, e quase ninguem sabe. Ensinar a usa-lo da a
mesma utilidade de um alerta proprio sem nenhum dos riscos -- e e o
que o projeto ja faz em todo o resto: apontar para o oficial.

OS DOIS CANAIS, E A DIFERENCA QUE IMPORTA PARA QUEM VIAJA

Eles nao sao alternativas. Sao complementares, e a diferenca e
exatamente o assunto deste app:

    SMS 40199            por CEP -- o lugar que voce CADASTRA
    Defesa Civil Alerta  por celula de rede -- o lugar onde voce ESTA

Quem viaja esta fora do CEP que cadastrou. O segundo canal e o que
cobre a viagem, e e o que ninguem conhece pelo nome.

O QUE NAO ENTROU, E POR QUE

Um post da Defesa Civil Nacional citava tambem WhatsApp (61) 2034-4611
e Telegram. Nenhum dos dois apareceu nas paginas oficiais que eu li.
Post e pauta, nao afirmacao (docs/42 H.2) -- entao eles ficam como
LACUNA declarada, que e o diferencial do produto, nao uma falha dele.

E uma linha que este arquivo nao escreve: nenhuma promessa de que o
alerta chega. O texto diz o que o orgao publica e para.
"""

import re

# Lido na fonte em 30/12/2026. Preco e numero de servico mudam: a data
# fica junto para que a proxima pessoa saiba o que reconferir.
CONFERIDO = "2026-12-30"

# ---------------------------------------------------------------- canais
#
# (icone, etiqueta, titulo, detalhe, orgao, citacao literal da fonte)

CANAIS = [
    ("sirene", "onde voc\u00ea est\u00e1", "Defesa Civil Alerta",
     "Chega sozinho, sem cadastro nenhum, pelo sinal da antena.",
     "Anatel",
     "exibe mensagens de texto em formato pop-up diretamente na tela "
     "do celular, interrompendo o que estiver sendo acessado no "
     "momento. Os alertas s\u00e3o enviados para celulares compat\u00edveis, "
     "conectados \u00e0s redes 4G ou 5G, localizados em \u00e1reas com risco "
     "de desastres"),
    ("mapa", "onde voc\u00ea mora", "SMS com o CEP para 40199",
     "Voc\u00ea manda o CEP, ele responde confirmando. D\u00e1 para p\u00f4r "
     "mais de um.",
     "Defesa Civil Nacional (Sedec)",
     "Envie um SMS com seu CEP para o n\u00famero 40199. Voc\u00ea receber\u00e1, "
     "imediatamente, uma mensagem: Cadastro realizado com sucesso."),
]

# Os comandos do 40199, citados literalmente da pagina do MDR.
COMANDOS = [
    ("CONSULTAR", "ver os CEP que voc\u00ea j\u00e1 p\u00f4s",
     "Envie CONSULTAR para 40199."),
    ("SAIR + CEP", "tirar um deles da lista",
     "Para cancelar, envie SAIR e o CEP para 40199."),
    ("AJUDA", "a lista de comandos, pelo pr\u00f3prio SMS",
     "Para obter a lista de comandos, envie a palavra AJUDA para o "
     "n\u00famero 40199."),
]

# O numero que diz que isto nao e obscuro -- e um servico com escala.
ESCALA = ("8 milh\u00f5es", "de pessoas j\u00e1 recebem o SMS",
          "Defesa Civil Nacional (Sedec)",
          "Faça como mais de 8 milhões de usuários. Cadastre-se!")

# A implantacao do Cell Broadcast, para dizer desde quando vale.
DESDE = ("outubro de 2025", "o Defesa Civil Alerta cobre o Brasil inteiro",
         "Anatel",
         "Em setembro de 2025, o sistema avan\u00e7ou para as regi\u00f5es Norte "
         "e Centro-Oeste, com conclus\u00e3o em 1\u00ba de outubro, quando ficou "
         "dispon\u00edvel em todo o Brasil.")

# O QUE FALTA, DITO NA TELA. O post citava; a pagina oficial, nao.
LACUNA = ("A Defesa Civil tamb&eacute;m cita WhatsApp e Telegram. "
          "<b>N&atilde;o achamos nas p&aacute;ginas oficiais</b> &mdash; "
          "ent&atilde;o n&atilde;o publicamos o n&uacute;mero.")

# A linha que impede o mal-entendido inteiro.
NAO_SOMOS = ("Quem avisa &eacute; a Defesa Civil, n&atilde;o este app. "
             "Aqui s&oacute; mostramos como entrar na lista.")

FONTES = [
    ("Anatel \u2014 Defesa Civil Alerta",
     "https://www.gov.br/anatel/pt-br/dados/utilidade-publica/"
     "alertas-de-desastres/defesa-civil-alerta"),
    ("Minist\u00e9rio da Integra\u00e7\u00e3o \u2014 Alertas de Desastres",
     "https://www.gov.br/mdr/pt-br/assuntos/protecao-e-defesa-civil/"
     "alertas-de-desastres"),
]

_PROIBIDA = re.compile(r"\bsegur[oa]s?\b", re.IGNORECASE)

# Promessa que o app nao pode fazer: dizer que o aviso CHEGA. Ele pode
# nao chegar -- aparelho sem 4G, sem sinal, desligado. Prometer entrega
# e assumir uma responsabilidade que nem a operadora assume.
_PROMESSA = re.compile(
    r"\b(voc[eê] (vai )?receber[aá]|garantimos|sempre (avisa|chega)|"
    r"n[uú]nca falha|n[óo]s avisamos|o app (te )?avisa)\b", re.IGNORECASE)


def confere():
    """A porta, nao o teste. Erro aqui vira conduta errada numa emergencia."""
    tudo = []
    for icone, etq, titulo, detalhe, orgao, cit in CANAIS:
        tudo.append((titulo, titulo + " " + detalhe + " " + etq, cit, orgao))
    for nome, o_que, cit in COMANDOS:
        tudo.append((nome, nome + " " + o_que, cit, "Sedec"))
    for rotulo, frase, cit, orgao in (
            (ESCALA[0], ESCALA[1], ESCALA[3], ESCALA[2]),
            (DESDE[0], DESDE[1], DESDE[3], DESDE[2])):
        tudo.append((rotulo, frase, cit, orgao))

    for nome, texto, citacao, orgao in tudo:
        if _PROIBIDA.search(texto):
            raise SystemExit("%r diz 'seguro' de um lugar" % nome)
        if _PROMESSA.search(texto):
            raise SystemExit("%r promete que o alerta chega: nao promete"
                             % nome)
        if not (citacao or "").strip():
            raise SystemExit("%r nao tem citacao da fonte" % nome)
        if not (orgao or "").strip():
            raise SystemExit("%r nao diz de quem e" % nome)
    for texto in (LACUNA, NAO_SOMOS):
        if _PROMESSA.search(texto):
            raise SystemExit("a moldura promete entrega")
    if "n&atilde;o este app" not in NAO_SOMOS:
        raise SystemExit("sumiu a linha que separa o app do orgao oficial")
    return True


if __name__ == "__main__":
    confere()
    print("alerta_oficial: %d canais, %d comandos, %d fontes"
          % (len(CANAIS), len(COMANDOS), len(FONTES)))
    print("  conferido na fonte em %s" % CONFERIDO)
    for _, _, t, _, orgao, _ in CANAIS:
        print("   - %-34s %s" % (t, orgao))
    print("  lacuna declarada: WhatsApp e Telegram, citados em post,")
    print("                    ausentes das paginas oficiais lidas.")
