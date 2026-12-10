#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/afirmacao.py — a unidade do banco de dados novo.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
O banco antigo era "lugar -> riscos". Isso apodrece no primeiro dado que
contradiz o outro, e não sobrevive a escopo mundial: para Kyoto não existe
nenhuma das 606 rotas, nenhum ponto de encontro, nenhuma mancha. Se
"cobertura" for sim/não, Kyoto fica de fora ou recebe linguiça.

Então a unidade mínima deixa de ser o lugar e passa a ser a AFIRMAÇÃO
VERIFICÁVEL: uma frase que carrega o próprio número, a própria fonte, e --
isto é o novo -- o próprio NÍVEL de cobertura e a própria LICENÇA.

  nível 1  mundial calculado   funciona em qualquer coordenada do planeta
  nível 2  nacional oficial    existe onde um país abriu o dado
  nível 3  campo nosso         só onde a gente foi

O relatório diz em que nível ele está. Um lugar com só nível 1 recebe um
relatório mais fino E DIZ ISSO, em vez de fingir cobertura.

A LICENÇA É CAMPO OBRIGATÓRIO, E ISSO É DE PROPÓSITO
----------------------------------------------------
O produto passa a ser pago. Dado público não é automaticamente dado
revendível: USGS, Open-Meteo, OSM e terrarium têm termos diferentes entre
si. Uma afirmação sem `licenca` conferida NÃO É PUBLICÁVEL -- a função
publicavel() recusa, e o gerador a joga para a seção "o que ainda não
podemos mostrar". É mais fácil consertar isso agora que depois da primeira
venda.

O TEXTO NÃO É GUARDADO. O MOLDE É.
----------------------------------
Esta é a decisão que faz três idiomas caberem em três pessoas. A afirmação
guarda `molde` + `valores`, nunca a frase pronta. A frase sai de
dados/moldes.py no idioma pedido, na hora.

  guardar a frase   ->  3 idiomas = 3 textos por afirmação = 3 revisões
  guardar o molde   ->  3 idiomas = 3 linhas no moldes.py, uma vez

Número calculado + frase de molde = tradução sem tradutor de plantão.
Texto à mão fica só nas aulas, que são poucas e fixas.
"""

import json
import math

NIVEIS = {
    1: "mundial calculado",
    2: "nacional oficial",
    3: "campo nosso",
}

# Categorias de docs/33. Fechadas de propósito: categoria nova entra aqui,
# com a decisão escrita, e não por digitação distraída no meio do código.
CATEGORIAS = (
    "barragem", "terreno", "clima", "sismo", "vulcao",
    "socorro", "doenca", "transito", "deslizamento",
    # Acidente com animal peçonhento. A categoria é ACIDENTE NOTIFICADO, não
    # presença de bicho: "tem cobra na região" é verdade em quase todo o
    # Brasil e não ajuda ninguém a decidir nada. Por isso também é a regra do
    # docs/33 sobre não plotar ocorrência do GBIF como risco -- presença de
    # espécie não é risco, acidente notificado é.
    "animal_peconhento",
)


# Que moldes RESPONDEM a cada categoria de risco. Lista branca: o que não
# está aqui não é apresentado como resposta, por mais útil que pareça.
#
# A regra que deu origem a isto: perguntar "tem cobra, então onde é o hospital
# mais próximo?" tem uma armadilha dentro. O hospital mais próximo não é a
# resposta a acidente com peçonhento -- a resposta é a unidade que TEM SORO,
# que pode não ser a mais perto. Mandar alguém para a unidade errada custa o
# tempo da transferência. É o mesmo defeito que a skill de captação já nomeia:
# número com fonte certa e significado errado.
#
# Por isso `equipamento_mais_proximo` não aparece em lista nenhuma aqui. Ele é
# contexto do lugar, não resposta a risco. O teste
# hospital_nao_responde_peconhento() impede que volte por distração.
RESPOSTA = {
    "barragem": ("ponto_de_encontro", "sirene_mais_proxima",
                 "sirene_mais_proxima_km", "rotas_nao_validadas"),
    "animal_peconhento": ("unidade_com_soro",),
}

# Categorias que não têm resposta nossa, e o motivo -- silêncio explicado vale
# mais que silêncio. O texto vai para a tela.
SEM_RESPOSTA = {
    "sismo": "nao_respondemos_sismo",
    "doenca": "nao_respondemos_doenca",
}


# Moldes que significam "este risco está vivo AQUI", e não só "este risco
# existe no mundo". É o gatilho da resposta: resposta só aparece colada a um
# alerta. Mostrar rota de fuga a quem está 9,85 km fora da mancha é ruído, e
# ruído ao lado de alerta ensina a ignorar alerta.
#
# `sismos_proximos` não entra de propósito: ele conta, e a contagem pode ser
# zero -- em Mariana é. `sismo_maior` só existe quando houve sismo de fato.
ALERTA = ("dentro_da_mancha", "dentro_da_zas", "sismo_maior",
          "acidentes_peconhentos")


def hospital_nao_responde_peconhento():
    """Autoteste: nenhum molde de equipamento genérico pode ser apresentado
    como resposta a acidente com animal peçonhento. Vazia é o certo."""
    proibidos = ("equipamento_mais_proximo", "equipamento_mais_proximo_m",
                 "sem_equipamento_mapeado")
    return [(c, m) for c, ms in RESPOSTA.items() if c == "animal_peconhento"
            for m in ms if m in proibidos]

# Categorias que NUNCA aceitam contribuição do público nem inferência.
# docs/33 proíbe mapa de crime em grão fino; `dificuldade_locomocao` é dado
# sensível de acesso auditado. Mantidas aqui para a fila de contribuição ter
# onde consultar.
CATEGORIAS_FECHADAS = ("crime", "dificuldade_locomocao")


# ----------------------------------------------------------------- geometria
# Repetidas aqui de propósito: o gerador de relatório precisa rodar sem
# importar o motor do mapa inteiro.

def km_por_grau(lat):
    """Devolve (km por grau de longitude, km por grau de latitude)."""
    return 111.320 * math.cos(math.radians(lat)), 110.574


def distancia_km(lon1, lat1, lon2, lat2):
    kx, ky = km_por_grau((lat1 + lat2) / 2.0)
    return math.hypot((lon2 - lon1) * kx, (lat2 - lat1) * ky)


def aneis(geom):
    """Todo polígono como lista de anéis, seja Polygon ou MultiPolygon."""
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def dentro(poligonos, lon, lat):
    """Ponto em polígono, com buracos. `poligonos` é lista de [exterior, ...]."""
    for poly in poligonos:
        if not poly:
            continue

        def no_anel(anel):
            d, n = False, len(anel)
            for i in range(n):
                x1, y1 = anel[i][0], anel[i][1]
                x2, y2 = anel[(i + 1) % n][0], anel[(i + 1) % n][1]
                if (y1 > lat) != (y2 > lat):
                    if lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                        d = not d
            return d

        if no_anel(poly[0]) and not any(no_anel(b) for b in poly[1:]):
            return True
    return False


def dist_a_borda_km(poligonos, lon, lat):
    """Distância ao vértice mais próximo da borda. É aproximação por vértice,
    não distância ao segmento -- bom o suficiente para um número que vai ser
    arredondado para duas casas, e honesto porque a mancha oficial tem
    vértice a cada poucas dezenas de metros."""
    melhor = float("inf")
    for poly in poligonos:
        for anel in poly:
            for c in anel:
                d = distancia_km(lon, lat, c[0], c[1])
                if d < melhor:
                    melhor = d
    return None if melhor == float("inf") else melhor


# ---------------------------------------------------------------- afirmação

def fonte(nome, url=None, data=None):
    return {"nome": nome, "url": url, "data": data}


def afirma(lugar, categoria, molde, nivel, fonte, licenca=None,
           valores=None, numero=None, unidade=None,
           validada_por=None, nota=None, conflito_com=None):
    """Monta uma afirmação. Levanta erro no que é erro de programação
    (categoria inexistente, nível inválido) e deixa passar, marcado, o que é
    falta de dado -- porque falta de dado é informação, não defeito."""
    if categoria not in CATEGORIAS:
        raise ValueError(f"categoria fora da taxonomia: {categoria}")
    if nivel not in NIVEIS:
        raise ValueError(f"nível inválido: {nivel}")
    if not fonte or not fonte.get("nome"):
        raise ValueError("afirmação sem fonte não existe")
    return {
        "lugar": lugar,
        "categoria": categoria,
        "molde": molde,
        "valores": dict(valores or {}),
        "numero": numero,
        "unidade": unidade,
        "nivel": nivel,
        "fonte": fonte,
        "licenca": licenca,
        "validada_por": validada_por,
        "nota": nota,
        "conflito_com": conflito_com,
    }


def lacuna(lugar, categoria, molde, nota=None):
    """O que a gente NÃO sabe sobre este lugar, como registro de primeira
    classe. É o que alimenta a caixa de contribuição: a gente publica a
    pergunta, nunca o boato."""
    return {
        "lugar": lugar,
        "categoria": categoria,
        "molde": molde,
        # Todo molde `lacuna_*` tem o encaixe {lugar}, então `valores` vazio
        # fazia moldes.texto() levantar KeyError numa lacuna montada só por
        # aqui. relatorio.py não sofria porque preenchia logo depois -- o
        # que é pior, não melhor: o defeito ficava escondido atrás do único
        # chamador que existia, esperando o segundo.
        "valores": {"lugar": lugar},
        "numero": None,
        "unidade": None,
        "nivel": None,
        "fonte": fonte("lacuna declarada por nós"),
        "licenca": "nossa",
        "validada_por": None,
        "nota": nota,
        "conflito_com": None,
        "lacuna": True,
    }


def publicavel(a):
    """(pode, motivo). Um 'não' aqui não é bug: é o campo licenca fazendo o
    trabalho dele antes de a gente cobrar por algo que não pode revender."""
    if a.get("lacuna"):
        return True, None
    if not a.get("licenca"):
        return False, "licença não conferida na origem"
    import moldes as M
    m = M.MOLDES.get(a["molde"])
    if not m:
        return False, f"molde inexistente: {a['molde']}"
    if m.get("exige_numero") and a.get("numero") is None:
        return False, "molde exige número e o número é nulo"
    if m.get("exige_validacao") and not a.get("validada_por"):
        return False, "molde só pode ser apresentado se validado por alguém"
    return True, None


def resumo(afirmacoes):
    """Conta o que entrou, por nível, e o que ficou de fora e por quê.
    É o que o relatório mostra na seção de método."""
    r = {"por_nivel": {1: 0, 2: 0, 3: 0}, "lacunas": 0,
         "barradas": [], "total": len(afirmacoes)}
    for a in afirmacoes:
        if a.get("lacuna"):
            r["lacunas"] += 1
            continue
        ok, motivo = publicavel(a)
        if ok:
            r["por_nivel"][a["nivel"]] += 1
        else:
            r["barradas"].append({"molde": a["molde"], "motivo": motivo})
    return r


if __name__ == "__main__":
    print(json.dumps({"niveis": NIVEIS, "categorias": CATEGORIAS},
                     ensure_ascii=False, indent=2))
