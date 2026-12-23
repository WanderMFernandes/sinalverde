# -*- coding: utf-8 -*-
"""Casos confirmados de esquistossomose por município, do SINAN.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O `docs/42` D.1 registrou o exemplo que começou a conversa sobre educação:

    "Dizem que tem um caracol na Cachoeira do Brumado."

e fechou com a condição que vale para tudo neste projeto:

    "O que é, o que a fonte oficial registra de ocorrência ali, e o que fazer
     se tiver contato. -- A PUBLICAR SOMENTE DEPOIS DE CONFERIR O SINAN."

Este arquivo é o cumprimento dessa condição. Sem ele a aula seria uma aula
sobre um parasita; com ele é uma aula sobre ESTE lugar, e a diferença entre
as duas é a única coisa que o projeto tem para vender.

O QUE É O SINAN, E O QUE ELE NÃO É
----------------------------------
Sistema de Informação de Agravos de Notificação, do Ministério da Saúde. Um
caso entra ali quando alguém foi diagnosticado E a notificação foi feita. Não
é a contagem de quem tem a doença: é a contagem de quem foi contado. A
diferença tem nome na literatura -- subnotificação -- e por isso NENHUMA
frase gerada aqui diz "houve N casos". Todas dizem "o SINAN registra N casos
notificados", que é o que o número realmente significa.

Zero notificações não é prova de ausência, e o molde correspondente nunca
afirma que não há doença: afirma que não há registro. É a mesma distinção que
derrubou três frases na ficha paga -- ausência lida como negação.

A ARMADILHA DESTE CADASTRO EM PARTICULAR
----------------------------------------
O TabNet identifica o município pelo código IBGE SEM o dígito verificador, e
o nome vem TRUNCADO em 22 caracteres. Em Minas isso põe lado a lado:

    311535  CATAS ALTAS               25 casos   <- o nosso, na Serra do Caraça
    311540  CATAS ALTAS DA NORUEGA    67 casos   <- outro, a 180 km dali

Casar por nome truncado pegaria "CATAS ALTAS DA NORUEGA" para quem pergunta
de Catas Altas e publicaria 67 casos de um município onde a pessoa não está.
Por isso este arquivo casa SEMPRE pelo código de seis dígitos, nunca por
nome, e `casos_do_municipio` exige o código IBGE completo de quem chama.

(É o terceiro parente dessa família neste projeto: o código do IBGE que
apontava para Carmo da Cachoeira em vez de Capitólio, e o SNISB consultado
sem acento que respondeu zero para Bagé, que tem dezessete barragens.)
"""

import html
import os
import re
import sys
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

# Um .def por UF, mais o do Brasil. O do Brasil responde para qualquer
# município e é o que mantém isto em pé fora de Minas.
TABNET = "http://tabnet.datasus.gov.br/cgi/%s?sinannet/cnv/%s"
DEF_BR = "esquistobr.def"
# Os arquivos anuais chamam-se esqubr07.dbf .. esqubr26.dbf. O intervalo é
# conferido contra o formulário a cada captação: um ano novo aparece ali
# antes de aparecer aqui.
ANO_INICIAL, ANO_FINAL = 7, 26

UA = "sinal-verde-mapa-de-risco/1.0"


def _pega(url, dados=None, timeout=180, tentativas=3):
    """GET ou POST no TabNet. Devolve texto já decodificado de latin-1."""
    ultimo = None
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, data=dados, headers={
                "User-Agent": UA,
                "Content-Type": "application/x-www-form-urlencoded"})
            return urllib.request.urlopen(req, timeout=timeout).read().decode("latin-1")
        except Exception as e:                                    # noqa: BLE001
            ultimo = e
    raise ultimo


def _celulas(bruta):
    """As células de uma linha de tabela do TabNet.

    O TabNet serve HTML 4 solto: <TR> e <TD> sem fechamento. Um parser que
    procure </TD> não encontra célula nenhuma e devolve uma tabela vazia --
    que lida sem desconfiança viraria "nenhum caso registrado aqui".
    """
    saida = []
    for c in re.split(r"<T[DH]\b", bruta, flags=re.I)[1:]:
        c = c.split(">", 1)[1] if ">" in c else c       # fora os atributos
        c = html.unescape(re.sub(r"<[^>]*>", "", c))
        saida.append(re.sub(r"\s+", " ", c).strip())
    return [c for c in saida if c != ""]


def _formulario(arquivo_def):
    """Lê o formulário e devolve (filtros, anos_disponiveis).

    Todo <select> de filtro vai no POST com o valor que já vem marcado. Se
    um faltar, o TabNet responde com o cabeçalho certo e NENHUMA linha --
    uma tabela vazia que passa por "não há casos".
    """
    h = _pega(TABNET % ("deftohtm.exe", arquivo_def), timeout=90)
    form = h[h.lower().find("<form"):]
    filtros, pulo = [], {"linha", "coluna", "incremento", "arquivos"}
    for atributos, corpo in re.findall(r"<select\b([^>]*)>(.*?)</select>",
                                       form, re.I | re.S):
        m = re.search(r'name=["\']?([^"\'>\s]+)', atributos, re.I)
        if not m:
            continue
        nome = m.group(1)
        if nome.lower() in pulo or nome.lower().startswith("listahidden"):
            continue
        sel = re.search(r"<option([^>]*selected[^>]*)>", corpo, re.I)
        v = re.search(r'value=["\']?([^"\'>\s]*)', sel.group(1), re.I) if sel else None
        filtros.append((nome, v.group(1) if v else "TODAS_AS_CATEGORIAS__"))
    anos = sorted(set(re.findall(r"esqu\w*?(\d\d)\.dbf", form, re.I)))
    return filtros, anos


def serie_por_municipio(arquivo_def=DEF_BR):
    """{codigo6: {"nome": str, "anos": {ano: casos}, "total": int}} do SINAN.

    `codigo6` é o código IBGE sem o dígito verificador, que é como o TabNet
    identifica o município. Ano sem notificação vem do TabNet como "-" e é
    guardado como 0 -- zero NOTIFICAÇÕES, nunca zero casos.
    """
    filtros, anos_disp = _formulario(arquivo_def)
    prefixo = re.match(r"(esqu\w*?)\d\d\.dbf",
                       "esqubr07.dbf" if arquivo_def == DEF_BR else
                       arquivo_def.replace(".def", "07.dbf")).group(1)
    campos = [("Linha", "Município_de_notificação"),
              ("Coluna", "Ano_Notificação"),
              ("Incremento", "Casos_confirmados"),
              ("formato", "table"), ("mostre", "Mostra")]
    campos += [("Arquivos", "%s%s.dbf" % (prefixo, a)) for a in anos_disp]
    campos += filtros
    corpo = urllib.parse.urlencode(campos, encoding="latin-1").encode("latin-1")
    h = _pega(TABNET % ("tabcgi.exe", arquivo_def), dados=corpo)

    i = h.lower().find('class="tabdados"')
    if i < 0:
        raise RuntimeError("o TabNet não devolveu tabela para %s" % arquivo_def)
    tabela = h[i:h.lower().find("</table>", i)]
    linhas = [l for l in (_celulas(b)
                          for b in re.split(r"<TR\b", tabela, flags=re.I)[1:]) if l]
    if len(linhas) < 3:
        raise RuntimeError("tabela sem linhas de dado: filtro faltando no POST")

    anos = [a for a in linhas[1][1:] if a.isdigit()]
    saida = {}
    for l in linhas[2:]:
        if not l[0] or not l[0][0].isdigit():
            continue
        codigo, _, nome = l[0].partition(" ")
        valores = [0 if v in ("-", "...", "") else int(v.replace(".", ""))
                   for v in l[1:len(anos) + 1]]
        saida[codigo] = {"nome": nome.strip(),
                         "anos": dict(zip(anos, valores)),
                         "total": sum(valores)}
    return saida


def casos_do_municipio(serie, codigo_ibge):
    """A entrada de UM município, casada pelo código -- nunca pelo nome.

    `codigo_ibge` é o código completo de sete dígitos. Casar por nome aqui
    devolveria Catas Altas da Noruega para quem perguntou de Catas Altas.
    """
    codigo = str(codigo_ibge)[:6]
    if len(codigo) < 6:
        raise ValueError("código IBGE incompleto: %r" % (codigo_ibge,))
    return serie.get(codigo)


if __name__ == "__main__":
    serie = serie_por_municipio()
    print("municípios com notificação:", len(serie))
    for cod in ("3140001", "3146107", "3115359", "3115409"):
        e = casos_do_municipio(serie, cod)
        if not e:
            print("  %s: sem registro" % cod)
            continue
        anos = e["anos"]
        ultimo = max((a for a, v in anos.items() if v), default=None)
        print("  %-8s %-24s total=%-6d último ano com notificação: %s"
              % (cod, e["nome"][:24], e["total"], ultimo or "nenhum"))
