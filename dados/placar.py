# -*- coding: utf-8 -*-
"""O placar da apresentação: o que existe, contado do que existe.

POR QUE ESTE ARQUIVO PRECISOU SER ESCRITO
-----------------------------------------
A `apresentacao.html` -- a peça que se abre numa reunião -- tinha os
números digitados à mão no HTML:

    <span class="numerao">56</span> afirmações com fonte
    <span class="numerao">37</span> lacunas declaradas

Em 23/12/2026 os números reais eram **358** e **198**. A peça que vende o
projeto o subestimava em seis vezes, e ninguém tinha como notar, porque
número digitado não envelhece com aviso: ele só fica errado em silêncio.

É a mesma regra que vale em toda peça do projeto -- NENHUM NÚMERO DIGITADO
NO HTML -- e a apresentação era a única que a quebrava. Justamente a que um
avaliador lê primeiro.

O QUE ESTE SCRIPT CONTA, E DE ONDE
----------------------------------
Só o que está no repositório, lido dos mesmos arquivos que o site serve.
Nada é estimado, e nada que não dê para contar entra na lista.
"""

import datetime
import io
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
SITE = os.path.join(RAIZ, "site")
DADOS = os.path.join(SITE, "dados")
RELATORIOS = ("relatorios.json", "relatorios-semente.json")


def _le(caminho):
    if not os.path.exists(caminho):
        return None
    with io.open(caminho, encoding="utf-8") as f:
        return json.load(f)


def conta_afirmacoes():
    """Afirmações, lacunas, níveis, idiomas e lugares, dos relatórios."""
    af = lac = n1 = n2 = n3 = 0
    lugares, fontes, paises = set(), set(), set()
    moldes = {}
    for arq in RELATORIOS:
        d = _le(os.path.join(DADOS, arq))
        if not d:
            continue
        moldes.update(d.get("moldes", {}))
        for r in d.get("relatorios", []):
            lugares.add(r.get("lugar"))
            # o país sai do próprio relatório, não de palpite sobre o nome
            if r.get("pais"):
                paises.add(r["pais"])
            for a in r.get("afirmacoes", []):
                if d["moldes"].get(a.get("molde"), {}).get("lacuna"):
                    lac += 1
                    continue
                af += 1
                nivel = a.get("nivel")
                if nivel == 1:
                    n1 += 1
                elif nivel == 2:
                    n2 += 1
                elif nivel == 3:
                    n3 += 1
                f = a.get("fonte") or {}
                nome = f.get("nome") if isinstance(f, dict) else f
                if isinstance(nome, str) and "lacuna" not in nome.lower():
                    fontes.add(nome)
    idiomas = set()
    for m in moldes.values():
        for k in ("pt", "en", "es"):
            if m.get(k):
                idiomas.add(k)
    return {"afirmacoes": af, "lacunas": lac, "lugares": len(lugares),
            "nivel1": n1, "nivel2": n2, "nivel3": n3,
            "moldes": len(moldes), "fontes": len(fontes),
            "idiomas": len(idiomas), "paises": len(paises)}


def conta_camadas():
    """Feições das camadas do mapa, lidas dos arquivos que o site serve.

    Cada camada é uma linha `SV.camadas["nome"]={...}` com uma lista "f".
    Contar objeto por objeto exigiria decodificar a geometria; o que
    interessa aqui é quantas feições existem, e isso é o tamanho da lista.
    """
    fora = {}
    for arq in ("estruturas", "barragens", "risco", "ruas", "deslizamento"):
        caminho = os.path.join(DADOS, arq + ".js")
        if not os.path.exists(caminho):
            continue
        texto = io.open(caminho, encoding="utf-8").read()
        for nome, corpo in re.findall(
                r'SV\.camadas\["([^"]+)"\]=(\{.*?\});', texto, re.S):
            quantas = corpo.count('"t":"')
            # camada que não conta assim (grade, malha) fica de fora em vez
            # de entrar como zero: zero lido como "não temos" seria mentira
            if quantas:
                fora[nome] = quantas
    return fora


def _conta_bichos():
    """Quantos selos de bicho existem. Sai do arquivo que o site carrega,
    não de uma contagem minha: o dia em que alguém desenhar o décimo
    quinto, o número muda sozinho."""
    caminho = os.path.join(SITE, "maquete", "dados", "bichos.js")
    if not os.path.exists(caminho):
        return 0
    texto = io.open(caminho, encoding="utf-8").read()
    # cada selo traz uma chave "pais": contar por ela não depende de
    # como o nome do lugar é escrito
    return texto.count('"pais"')


def conta_testes():
    """Checagens que a bateria roda. Sai do que os testes imprimem."""
    pasta = os.path.join(RAIZ, "testes")
    if not os.path.isdir(pasta):
        return {"arquivos": 0}
    arquivos = [a for a in os.listdir(pasta)
                if a.startswith("testa_") and a.endswith(".js")]
    return {"arquivos": len(arquivos)}


def monta():
    a = conta_afirmacoes()
    camadas = conta_camadas()
    aula = _le(os.path.join(DADOS, "aula-esquistossomose.json")) or {}
    lacunas = _le(os.path.join(DADOS, "lacunas.json")) or {}
    escuta = _le(os.path.join(DADOS, "escuta.json")) or {}
    # TODAS as páginas do site, não só as da raiz: o número antigo
    # ignorava a maquete e a aula, que são metade do site, e dizia 11
    # quando eram 18.
    paginas = [os.path.join(p, f)
               for p, _, fs in os.walk(SITE) for f in fs
               if f.endswith(".html")]

    return {
        "gerado_em": datetime.date.today().isoformat(),
        "numeros": a,
        "camadas": camadas,
        "rotas": camadas.get("rotas", 0),
        "aula": {"elos": len(aula.get("elos", [])),
                 "passos": len(aula.get("passos", [])),
                 "secoes": len(aula.get("secoes_conferidas", []) or [])},
        "wikipedia": {"perguntas": lacunas.get("total_lacunas", 0),
                      "lugares": lacunas.get("total_lugares", 0),
                      "tipos": len(lacunas.get("tipos", [])),
                      "em_todos": len([t for t in lacunas.get("tipos", [])
                                       if t.get("em_todos")])},
        "escuta": {"pautas": len(escuta.get("pautas", [])),
                   "descobertas": (escuta.get("resumo") or {}).get("descobertas", 0),
                   "com_resposta": (escuta.get("resumo") or {}).get("com_resposta", 0),
                   "sondadas": (escuta.get("resumo") or {}).get("frases_sondadas", 0)},
        "testes": conta_testes(),
        "paginas": len(paginas),
        # Quantas telas a maquete tem. Estava digitado como "27 telas" na
        # porta de entrada e já eram 30: um número à mão envelhece calado
        # na primeira frase que a pessoa lê do projeto. Hoje conta as
        # DUAS pastas -- as telas do desenho antigo e as do redesenho --
        # porque o site mostra as duas, lado a lado.
        "telas": sum(len([f for f in os.listdir(os.path.join(SITE, "maquete", d))
                          if f.endswith(".png")])
                     for d in ("telas", "telas-novas")
                     if os.path.isdir(os.path.join(SITE, "maquete", d))),
        # A lista das telas, em ordem, para a tira do fecho da
        # apresentação. Sai daqui e não do HTML pelo mesmo motivo que
        # o número: uma tela nova entra na tira sozinha.
        "tira": sorted(
            (f[:-4] for f in os.listdir(
                os.path.join(SITE, "maquete", "telas-novas"))
             if f.endswith(".png")),
            key=lambda n: int(n[1:].split("-")[0])),
        "telas_novas": len([f for f in os.listdir(
            os.path.join(SITE, "maquete", "telas-novas")) if f.endswith(".png")]),
        "bichos": _conta_bichos(),
    }


if __name__ == "__main__":
    d = monta()
    base = os.path.join(DADOS, "placar")
    texto = json.dumps(d, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.PLACAR = " + texto + ";\n")
    n = d["numeros"]
    print("gravado: site/dados/placar.json e .js")
    print("  %d afirmações com fonte (nível 2: %d · nível 3: %d)"
          % (n["afirmacoes"], n["nivel2"], n["nivel3"]))
    print("  %d lacunas declaradas · %d lugares · %d moldes · %d idiomas"
          % (n["lacunas"], n["lugares"], n["moldes"], n["idiomas"]))
    print("  wikipédia: %d perguntas, %d tipos, %d abertos em todo lugar"
          % (d["wikipedia"]["perguntas"], d["wikipedia"]["tipos"],
             d["wikipedia"]["em_todos"]))
    print("  %d telas na maquete" % d["telas"])
    print("  camadas: " + ", ".join("%s=%d" % (k, v)
                                    for k, v in sorted(d["camadas"].items())))
