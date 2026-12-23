# -*- coding: utf-8 -*-
"""A wikipédia das lacunas: o que não sabemos, lugar por lugar.

A IDEIA, E A CORREÇÃO QUE A SALVOU
----------------------------------
`docs/42` B.4 registra a ideia como "a melhor coisa da reunião" -- *"não
sabemos tal coisa, se você souber nos responda"* -- e explica por que ela é
o oposto de um feed: **a gente publica a lacuna, não o boato.**

E registra a correção do Wander em 10/12, que é a que torna isto
construível:

    "não é wikipédia no sentido de editar. O usuário ENVIA informação nova;
     não mexe no que já está lá."

Sem essa correção, seria preciso histórico de versão, reversão e moderação
de edição. Com ela, é uma CAIXA DE ENTRADA -- e nada disso é necessário.

AS TRÊS REGRAS (docs/42 B.4), que o gerador faz valer aqui e a página faz
valer na tela:

  1. a contribuição nasce em fila, nunca publicada direta;
  2. categorias FECHADAS para contribuição: crime em grão fino,
     `dificuldade_locomocao` (dado sensível, nunca público) e qualquer
     coisa que gere alerta;
  3. contribuição sem fonte nunca ganha `validada_por`, e por isso nunca
     aparece como oficial.

ISTO NÃO CUSTA NADA DE SE PRODUZIR, E É O PONTO
-----------------------------------------------
O banco já sabe o que não sabe: um molde com `lacuna: true` é exatamente
uma pergunta aberta. A lista inteira sai da estrutura que já existe -- não
há trabalho novo de conteúdo, só de leitura.

O QUE O NÚMERO MOSTRA, E QUE VALE DIZER EM VOZ ALTA
---------------------------------------------------
Sete dos nove tipos de lacuna aparecem em TODOS os lugares do banco. Isso
não é desleixo nosso: é que não existe, no Brasil, fonte publicada por
município para aquelas sete perguntas. A lacuna que se repete em 25 de 25
lugares não é uma tarefa pendente -- é um buraco do país, e nomeá-lo é o
serviço.
"""

import collections
import datetime
import io
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
DADOS = os.path.join(RAIZ, "site", "dados")
FONTES = ("relatorios.json", "relatorios-semente.json")

# CATEGORIAS FECHADAS PARA CONTRIBUIÇÃO -- regra 2.
# Não é desconfiança de quem escreve: é que estes três assuntos fazem dano
# mesmo quando a informação é verdadeira.
FECHADAS = {
    "crime": ("Mapa de crime em grão fino estigmatiza bairro e não protege "
              "ninguém: quem lê não muda de rota, muda de opinião sobre quem "
              "mora ali."),
    "dificuldade_locomocao": ("É dado sensível sobre pessoas, e nunca é "
                              "público neste projeto."),
    "alerta": ("Alerta é competência da Defesa Civil e do Corpo de "
               "Bombeiros. Nós repassamos o aviso oficial deles, atribuído "
               "a eles, e não emitimos nenhum."),
}

# A PERGUNTA CURTA, por tipo de lacuna.
#
# O molde do banco EXPLICA a lacuna -- "não sabemos quantas dessas unidades
# ficam abertas de madrugada: o cadastro só diz isso na ficha de cada uma..."
# -- e está certo para o relatório, onde a pessoa quer saber por que falta.
#
# Aqui ela precisa de outra coisa: uma PERGUNTA que alguém consiga responder
# de cabeça. Quem mora em Antônio Pereira não sabe o que é ficha de cadastro;
# sabe qual posto abre de madrugada. Nove frases, escritas uma a uma, em voz
# de gente e dirigidas a quem tem a resposta na memória, não no arquivo.
PERGUNTA_CURTA = {
    "lacuna_unidade_sempre_aberta":
        "Qual posto ou hospital daqui atende de madrugada?",
    "lacuna_unidade_soro":
        "Onde tem soro contra picada de cobra mais perto daqui?",
    "lacuna_deslizamento":
        "Que encosta daqui já escorregou, ou dá medo quando chove forte?",
    "lacuna_doenca":
        "Que doença se pega aqui que quem vem de fora não imagina?",
    "lacuna_animal_peconhento":
        "Que bicho peçonhento aparece aqui, e em que época do ano?",
    "lacuna_transito":
        "Que trecho de estrada daqui é perigoso, e por quê?",
    "lacuna_aviso_oficial":
        "Como a população daqui fica sabendo quando vem temporal?",
    "lacuna_barragem":
        "Tem barragem perto daqui? Qual, e de quem?",
    "lacuna_conselho_local":
        "O que você diria a quem chega aqui pela primeira vez?",
}

# ORDENAR POR MUNICÍPIO, NÃO POR STRING.
# Duas coisas quebravam a lista: "São Luís" caía depois de "Sobral" porque
# o acento vem depois de z na ordem de código; e "Mariana (sede)" ficava
# longe de "Mariana, MG", que é o MESMO município em outro recorte -- o
# distrito tem dado de campo nosso, o município tem o cadastro nacional.
# Lado a lado eles se explicam; separados parecem duplicata.
SEM_ACENTO = {"á":"a","à":"a","â":"a","ã":"a","é":"e","ê":"e","í":"i",
              "ó":"o","ô":"o","õ":"o","ú":"u","ç":"c"}


def chave_ordem(nome):
    base = nome.split(",")[0].split("(")[0].strip().lower()
    base = "".join(SEM_ACENTO.get(c, c) for c in base)
    # o município inteiro vem antes do seu distrito-sede
    return (base, 0 if "," in nome else 1, nome)


# QUEM SABERIA, E O QUE FARIA VIRAR AFIRMAÇÃO -- POR MOLDE, NÃO POR CATEGORIA.
#
# Isto já esteve indexado por categoria, e estava errado: dois pares de
# moldes dividem a mesma categoria --
#
#   lacuna_conselho_local  e  lacuna_unidade_sempre_aberta  -> socorro
#   lacuna_animal_peconhento e lacuna_unidade_soro -> animal_peconhento
#
# -- de modo que a pergunta "o que você diria a quem chega aqui pela
# primeira vez?" respondia "quem saberia: quem trabalha na unidade", e a do
# bicho peçonhento mandava procurar soro. Certo para a categoria, errado
# para a pergunta. A chave é o molde.
COMO_RESPONDER = {
    "lacuna_unidade_sempre_aberta": {
        "quem": "quem trabalha na unidade, ou quem já precisou dela de madrugada",
        "fonte": "o horário afixado na porta, ou a página da prefeitura que "
                 "publica o horário de atendimento",
    },
    "lacuna_unidade_soro": {
        "quem": "o hospital de referência da região, ou quem já levou alguém picado",
        "fonte": "a confirmação por telefone com a unidade, e a data da ligação",
    },
    "lacuna_animal_peconhento": {
        "quem": "quem trabalha no campo, na mata ou na roça daqui",
        "fonte": "o levantamento de fauna do município, ou a série de "
                 "atendimentos do posto",
    },
    "lacuna_doenca": {
        "quem": "agente de saúde, posto, ou quem acompanha a vigilância do município",
        "fonte": "boletim da secretaria de saúde, ou o número no painel do município",
    },
    "lacuna_deslizamento": {
        "quem": "Defesa Civil municipal, ou quem mora na encosta",
        "fonte": "o plano municipal de redução de riscos, ou o laudo do setor",
    },
    "lacuna_transito": {
        "quem": "quem dirige o trecho toda semana",
        "fonte": "boletim da PRF ou da polícia rodoviária estadual do trecho",
    },
    "lacuna_aviso_oficial": {
        "quem": "a Defesa Civil municipal, ou quem já recebeu o aviso",
        "fonte": "o canal oficial que avisa aqui — SMS do 40199, sirene, "
                 "carro de som, grupo de rádio",
    },
    "lacuna_barragem": {
        "quem": "quem recebeu o plano de emergência, ou participou do simulado",
        "fonte": "o PAEBM, a ata do simulado, ou o cadastro da ANM",
    },
    "lacuna_conselho_local": {
        "quem": "quem mora aqui — e esta é a única pergunta da lista que não "
                "precisa de documento nenhum",
        "fonte": "nenhuma: conselho de morador entra como RELATO, nunca como "
                 "afirmação oficial, e aparece dito assim",
    },
}


def le(arq):
    caminho = os.path.join(DADOS, arq)
    if not os.path.exists(caminho):
        return None
    with io.open(caminho, encoding="utf-8") as f:
        return json.load(f)


def monta():
    tipos = collections.OrderedDict()
    lugares = collections.OrderedDict()
    vistos = set()
    moldes_lacuna = {}

    for arq in FONTES:
        d = le(arq)
        if not d:
            continue
        moldes = d.get("moldes", {})
        for r in d.get("relatorios", []):
            nome = r.get("lugar")
            if not nome or nome in vistos:
                continue
            vistos.add(nome)
            abertas = []
            for a in r.get("afirmacoes", []):
                mol = moldes.get(a.get("molde"), {})
                if not mol.get("lacuna"):
                    continue
                chave = a["molde"]
                moldes_lacuna[chave] = mol
                abertas.append({"molde": chave, "categoria": a.get("categoria"),
                                "valores": a.get("valores") or {}})
                t = tipos.setdefault(chave, {
                    "molde": chave, "categoria": mol.get("categoria"),
                    "lugares": [],
                    "pergunta": PERGUNTA_CURTA.get(chave, ""),
                    "explica": mol.get("pt", ""),
                    "como": COMO_RESPONDER.get(chave, {})})
                t["lugares"].append(nome)
            if abertas:
                lugares[nome] = {"nome": nome,
                                 "recorte": "distrito" if "(" in nome
                                            else "município",
                                 "abertas": abertas,
                                 "com_fonte": sum(
                                     1 for a in r.get("afirmacoes", [])
                                     if not moldes.get(a.get("molde"), {}).get("lacuna"))}

    total_lugares = len(lugares)
    for t in tipos.values():
        t["quantos"] = len(t["lugares"])
        # EM TODO LUGAR QUE OLHAMOS: a marca de que o buraco não é nosso.
        t["em_todos"] = (t["quantos"] == total_lugares and total_lugares > 1)

    return {
        "gerado_em": datetime.date.today().isoformat(),
        "total_lacunas": sum(len(l["abertas"]) for l in lugares.values()),
        "total_lugares": total_lugares,
        "tipos": sorted(tipos.values(),
                        key=lambda t: (-t["quantos"], t["molde"])),
        "lugares": sorted(lugares.values(),
                          key=lambda l: chave_ordem(l["nome"])),
        "fechadas": [{"chave": k, "porque": v} for k, v in FECHADAS.items()],
        "regras": [
            "A sua resposta entra numa fila. Nada vai ao ar direto.",
            "Com fonte, vira afirmação e leva o nome da fonte junto. "
            "Sem fonte, entra como relato e aparece dito assim.",
            "Nenhuma resposta daqui vira alerta. Alerta é da Defesa Civil.",
        ],
    }


if __name__ == "__main__":
    d = monta()
    faltam = [t["molde"] for t in d["tipos"] if not t["pergunta"]]
    if faltam:
        raise SystemExit("sem PERGUNTA_CURTA, e lacuna sem pergunta nao "
                         "entra calada: " + ", ".join(faltam))
    mudos = [t["molde"] for t in d["tipos"]
             if not (t["como"].get("quem") and t["como"].get("fonte"))]
    if mudos:
        raise SystemExit("sem COMO_RESPONDER: a pergunta apareceria sem "
                         "dizer quem sabe responder: " + ", ".join(mudos))
    base = os.path.join(DADOS, "lacunas")
    texto = json.dumps(d, ensure_ascii=False, indent=1)
    io.open(base + ".json", "w", encoding="utf-8").write(texto)
    io.open(base + ".js", "w", encoding="utf-8").write(
        "window.LACUNAS = " + texto + ";\n")
    print("gravado: site/dados/lacunas.json e .js (%d KB)"
          % (os.path.getsize(base + ".js") // 1024))
    print("%d perguntas abertas em %d lugares, %d tipos"
          % (d["total_lacunas"], d["total_lugares"], len(d["tipos"])))
    for t in d["tipos"]:
        print("  %-30s %2d lugares%s" % (t["molde"], t["quantos"],
                                         "  <- em TODOS" if t["em_todos"] else ""))
