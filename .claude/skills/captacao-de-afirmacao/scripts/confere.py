#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
confere.py — valida registros de afirmação contra o código de verdade.

Não reimplementa a regra: importa dados/afirmacao.py e dados/moldes.py do
repositório. Reimplementar validação numa skill é como ter dois relógios --
você nunca sabe que horas são.

  python3 -I .claude/skills/captacao-de-afirmacao/scripts/confere.py registro.json
"""

import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "dados"))

try:
    import afirmacao as A
    import moldes as M
except ImportError:
    sys.exit("não achei dados/afirmacao.py a partir de " + RAIZ +
             " -- rode a partir da raiz do repositório")


def confere(a, i):
    erros, avisos = [], []
    if a.get("lacuna"):
        if not str(a.get("molde", "")).startswith("lacuna_"):
            erros.append("lacuna com molde que não é lacuna_*")
        if a.get("numero") is not None:
            erros.append("lacuna com número: ou é lacuna, ou é afirmação")
    else:
        if a.get("categoria") not in A.CATEGORIAS:
            erros.append("categoria fora da taxonomia: %r" % a.get("categoria"))
        if a.get("categoria") in A.CATEGORIAS_FECHADAS:
            erros.append("categoria FECHADA, não aceita afirmação: %r"
                         % a.get("categoria"))
        if a.get("nivel") not in A.NIVEIS:
            erros.append("nível inválido: %r" % a.get("nivel"))
        f = a.get("fonte") or {}
        if not f.get("nome"):
            erros.append("sem fonte: afirmação sem fonte não existe")
        if not f.get("data"):
            avisos.append("fonte sem data")
        if not a.get("nota"):
            avisos.append("sem nota: onde está a citação da fonte?")
        if a.get("validada_por"):
            erros.append("validada_por preenchido: só quem foi a campo valida")

    m = M.MOLDES.get(a.get("molde"))
    if not m:
        if a.get("molde_proposto"):
            avisos.append("molde proposto, ainda não existe: vai para revisão")
            for idi in M.IDIOMAS:
                if not (a.get("molde_texto") or {}).get(idi):
                    erros.append("molde proposto sem o idioma %s" % idi)
        else:
            erros.append("molde inexistente: %r" % a.get("molde"))
    else:
        faltam = [i for i in M.IDIOMAS if i not in m]
        if faltam:
            erros.append("molde sem os idiomas: %s" % ", ".join(faltam))
        try:
            for idi in M.IDIOMAS:
                M.texto(a, idi)
        except Exception as e:                                 # noqa: BLE001
            erros.append("não dá para montar a frase: %s" % e)

    if not erros and not a.get("lacuna"):
        ok, motivo = A.publicavel(a)
        if not ok:
            avisos.append("não publicável: " + str(motivo))
    return erros, avisos


def principal():
    if len(sys.argv) < 2:
        sys.exit("uso: confere.py registro.json")
    with open(sys.argv[1], encoding="utf-8") as f:
        dados = json.load(f)
    if isinstance(dados, dict):
        dados = [dados]

    ruins = publicaveis = lacunas = barradas = 0
    for i, a in enumerate(dados):
        erros, avisos = confere(a, i)
        marca = "ERRO" if erros else ("ok  " if not avisos else "ok? ")
        print("%s [%d] %s" % (marca, i, a.get("molde", "?")))
        for e in erros:
            print("       ✗", e)
        for v in avisos:
            print("       ·", v)
        if erros:
            ruins += 1
        elif a.get("lacuna"):
            lacunas += 1
        elif A.publicavel(a)[0]:
            publicaveis += 1
            try:
                print("       pt:", M.texto(a, "pt"))
            except Exception:                                  # noqa: BLE001
                pass
        else:
            barradas += 1

    print("\n%d registros: %d publicáveis, %d lacunas, %d barradas por "
          "licença, %d com erro" % (len(dados), publicaveis, lacunas,
                                    barradas, ruins))
    # Os dois autotestes dos moldes, de graça, porque uma proposta de molde
    # nova é justamente onde a regra costuma ser quebrada.
    p = M.sem_a_palavra_proibida()
    g = M.sem_genero_junto_do_encaixe()
    if p:
        print("REGRA QUEBRADA — palavra proibida em molde:", p)
    if g:
        print("REGRA QUEBRADA — artigo com gênero junto do encaixe:", g)
    sys.exit(1 if (ruins or p or g) else 0)


if __name__ == "__main__":
    principal()
