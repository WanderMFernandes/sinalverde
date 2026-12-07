# -*- coding: utf-8 -*-
"""Liga a taxonomia (dados/riscos/taxonomia.json) ao que existe de fato no
disco, e produz o balanco de cobertura que a interface consome.

Por que isto existe
-------------------
A taxonomia descreve 43 riscos. O mapa desenha uns poucos. Enquanto esses
dois fatos moram em arquivos diferentes, a tela mente por omissao: mostra
barragem e deslizamento e deixa o resto parecer inexistente, quando na
verdade ele existe, tem fonte conhecida e so nao foi baixado.

Este programa torna a lacuna um DADO. Para cada risco ele responde tres
coisas:

  1. Pode aparecer no mapa?   (regra de alcance — ver abaixo)
  2. Aparece hoje?            (a camada existe no disco?)
  3. Se nao, por que?         (uma frase, nao um silencio)

A REGRA QUE MAIS IMPORTA
------------------------
`alcance` em {municipio, regiao} NUNCA vira desenho no mapa. O dado de
roubo e por municipio e por mes; o de serpente e por regiao. Pintar um
bairro com um numero municipal e inventar precisao que a fonte nao tem --
e, no caso de crime, e estigma com cara de dado oficial (doc 33, secao
"por que o Sinal Verde nao tem mapa de crime"). Esses riscos vao para a
ficha, em numero e frase, e o campo `porque_nao_no_mapa` diz isso na cara.

Saida: dados/mapa/cobertura-riscos.json
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAX  = os.path.join(RAIZ, "dados", "riscos", "taxonomia.json")
SAIDA= os.path.join(RAIZ, "dados", "mapa", "cobertura-riscos.json")

# alcance que o mapa aceita desenhar
DESENHAVEL = {"ponto", "trecho", "area"}

# As situacoes sao EXCLUSIVAS e cobrem os 43 riscos: a ordem em que sao
# testadas esta no laco abaixo. O texto e o que a interface mostra.
SITUACAO = {
 "desenhado":           "Está no mapa",
 "desenhavel_sem_dado": "Caberia no mapa, falta o dado",
 "so_relato":           "Só existe se alguém relatar",
 "so_ficha_por_grao":   "Só na ficha: o dado é grosso demais para desenhar",
 "nunca_publico":       "Nunca público",
 "lacuna":              "Ninguém registra isso",
 "nao_se_aplica":       "Não ocorre aqui",
 "fora_por_decisao":    "Fora do mapa por decisão nossa",
}

# dado -> como dizer isso para uma pessoa, e o que falta fazer
ESTADO = {
    "em_mao":             ("Dado em mão",            "desenhar"),
    "calculavel":         ("Dá para calcular",        "calcular com fonte que já temos"),
    "fonte_identificada": ("Fonte identificada",      "baixar"),
    "depende_de_relato":  ("Só existe se alguém relatar", "abrir o canal de relato"),
    "lacuna":             ("Ninguém registra isso",   "é lacuna real, não falta nossa"),
    "nao_se_aplica":      ("Não ocorre aqui",         "fica pronto para outra praça"),
}

def principal():
    tax = json.load(open(TAX, encoding="utf-8"))
    riscos, problemas = [], []

    for r in tax["riscos"]:
        rid = r["id"]
        camadas = r.get("camadas") or []
        existem = [c for c in camadas if os.path.exists(os.path.join(RAIZ, c))]
        faltam  = [c for c in camadas if c not in existem]
        for c in faltam:
            problemas.append(f"{rid}: camada declarada e inexistente: {c}")

        alcance  = r.get("alcance")
        sensivel = bool(r.get("sensivel"))
        quer_mapa= bool(r.get("exibir_no_mapa"))

        # --- as tres perguntas -------------------------------------------
        pode = alcance in DESENHAVEL and not sensivel
        tem  = bool(existem)
        no_mapa = pode and tem and quer_mapa

        # A frase tem que ACRESCENTAR ao chip, nao repeti-lo. A primeira
        # versao escrevia "so existe se alguem relatar -- falta abrir o canal
        # de relato" embaixo de um chip que ja dizia "SO EXISTE SE ALGUEM
        # RELATAR": duas linhas para uma informacao so, e o olho aprende a
        # pular as duas.
        orgao = (r.get("fonte") or {}).get("orgao") or ""
        dado  = r.get("dado")
        if sensivel:
            porque = "dado de saúde: acesso auditado, só Defesa Civil e SAMU"
        elif alcance not in DESENHAVEL:
            # Com acento: este texto vai para a tela, nao e comentario.
            grao = {"municipio": "município", "regiao": "região"}[alcance]
            porque = (f"a fonte publica por {grao} — desenhar mais fino "
                      f"seria inventar precisão")
        elif not quer_mapa:
            porque = "é canal de ajuda, não camada de ameaça"
        elif not tem:
            if dado == "depende_de_relato":
                porque = ("não existe fonte pública: nasce no canal de relato, "
                          "e cada relato vira ordem de serviço para a prefeitura")
            elif dado == "calculavel":
                porque = "falta calcular — a fonte de entrada já está em mão"
            elif dado == "em_mao":
                porque = "o dado está em mão: falta desenhar"
            elif dado == "lacuna":
                porque = "ninguém no país registra isso — é lacuna real, não falta nossa"
            elif dado == "nao_se_aplica":
                porque = "não ocorre aqui; a categoria fica pronta para outra praça"
            elif orgao in ("município", "municipio"):
                # "falta baixar de municipio" nao e frase. Quando a fonte e a
                # prefeitura, o passo nao e baixar: e pedir.
                porque = "falta levantar na prefeitura — não há base pública"
            else:
                porque = "falta baixar" + (f" de {orgao}" if orgao else "")
        else:
            porque = None

        # incoerencias que so aparecem cruzando os dois arquivos
        if quer_mapa and alcance not in DESENHAVEL and not sensivel:
            problemas.append(
                f"{rid}: exibir_no_mapa=true mas alcance={alcance} "
                f"(a regra de alcance proibe desenhar)")
        if tem and not quer_mapa:
            problemas.append(f"{rid}: tem camada no disco mas exibir_no_mapa=false")

        # --- uma situacao so por risco, em ordem de precedencia ----------
        # Baldes que se sobrepoem fazem o total nao fechar, e um numero que
        # nao fecha numa reuniao custa a credibilidade do resto.
        if no_mapa:                               situacao = "desenhado"
        elif sensivel:                            situacao = "nunca_publico"
        elif alcance not in DESENHAVEL:           situacao = "so_ficha_por_grao"
        elif r.get("dado") == "depende_de_relato":situacao = "so_relato"
        elif r.get("dado") == "lacuna":           situacao = "lacuna"
        elif r.get("dado") == "nao_se_aplica":    situacao = "nao_se_aplica"
        elif not quer_mapa:                       situacao = "fora_por_decisao"
        else:                                     situacao = "desenhavel_sem_dado"

        riscos.append({
            "situacao": situacao,
            "id": rid,
            "rotulo": r.get("rotulo"),
            "categoria": r.get("categoria"),
            "regime": r.get("regime", []),
            "alcance": alcance,
            "verbo": r.get("verbo"),
            "acao": r.get("acao"),
            "procedencia": r.get("procedencia"),
            "validada_por": r.get("validada_por"),
            "dado": r.get("dado"),
            "estado_rotulo": ESTADO.get(r.get("dado"), ("?", "?"))[0],
            "proximo_passo": ESTADO.get(r.get("dado"), ("?", "?"))[1],
            "camadas": existem,
            "no_mapa": no_mapa,
            "na_ficha": bool(r.get("exibir_na_ficha")) and not sensivel,
            "porque_nao_no_mapa": porque,
            "fonte": r.get("fonte", {}),
            "nota": r.get("nota"),
        })

    conta = {}
    for x in riscos:
        conta[x["situacao"]] = conta.get(x["situacao"], 0) + 1
    resumo = {"total": len(riscos)}
    resumo.update({k: conta.get(k, 0) for k in SITUACAO})
    soma = sum(conta.values())
    assert soma == len(riscos), (
        f"os baldes somam {soma} e ha {len(riscos)} riscos: ha risco em dois "
        f"baldes ou em nenhum, e o numero nao vai fechar na reuniao")

    por_cat = {}
    for c, meta in tax["categorias"].items():
        meus = [x for x in riscos if x["categoria"] == c]
        por_cat[c] = {
            "rotulo": meta.get("rotulo") if isinstance(meta, dict) else str(meta),
            "descricao": (meta.get("descricao") if isinstance(meta, dict) else None),
            "total": len(meus),
            "no_mapa": sum(1 for x in meus if x["no_mapa"]),
            "na_ficha": sum(1 for x in meus if x["na_ficha"]),
        }

    saida = {
        "_gerado_por": "dados/cobertura.py",
        "versao_taxonomia": tax.get("versao"),
        "resumo": resumo,
        "situacoes": SITUACAO,
        "categorias": por_cat,
        "riscos": riscos,
    }
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump(saida, open(SAIDA, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"-> {SAIDA}")
    r = saida["resumo"]
    print(f"   {r['total']} riscos no total")
    for k, rot in SITUACAO.items():
        if r.get(k): print(f"     {r[k]:3}  {rot}")
    for c, v in por_cat.items():
        print(f"   {c:10} {v['no_mapa']}/{v['total']} no mapa")
    if problemas:
        print("\n   INCOERÊNCIAS taxonomia × disco:")
        for p in problemas: print("    -", p)
    return 1 if problemas else 0

if __name__ == "__main__":
    sys.exit(principal())
