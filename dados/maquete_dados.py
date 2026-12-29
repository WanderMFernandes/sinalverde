#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Os NUMEROS das telas de dados da maquete (etapa 3 do docs/44).

POR QUE ISTO EXISTE, e e o mesmo motivo do maquete_geo.py
---------------------------------------------------------
No maquete_geo.py a regra e "a geometria nao e desenhada a mao". Aqui a
regra e a irma dela: **nenhum numero e digitado na tela**.

Uma maquete de venda com numero digitado a mao e uma mentira barata: o
numero fica bonito, ninguem confere, e no dia em que o banco mudar a
tela continua dizendo o valor velho com a mesma confianca. Pior: numero
digitado a mao e o unico tipo de numero que PODE ser escolhido para
ficar bonito. Este arquivo tira essa escolha da mao de quem desenha.

Tudo que as oito telas mostram sai daqui, lido do banco:

   4 · O que levar na mala        clima.json + op-ladeiras.json
   5 · O frio, mes a mes          clima.json
   6 · Calcado para ladeira       op-ladeiras.json
  10 · O historico, sem panico    tubaroes-pe.json
  14 · O que levar na trilha      itacolomi-trilha.json + soro-minas.json
  17 · O cartao que acalma        fichas.json + sirenes.geojson
  20 · A sirene                   sirenes.geojson + FATOS (Vale)
  23 · Condicao de hoje           previsao-capitolio.json

E OS FATOS QUE NAO SAO NUMERO?
------------------------------
Tres telas dependem de frase publicada por orgao -- a regra das 11h do
IEF, a rotina de teste de sirene da Vale, o horario do parque. Essas
frases nao sao calculaveis: sao citacao. Ficam no bloco FATOS, cada uma
com fonte, URL e data de leitura, e vao para o JSON junto com os
numeros. A tela nunca cita de memoria; cita este arquivo, que cita a
pagina.

O QUE ESTE ARQUIVO NAO FAZ
--------------------------
Nao inventa recomendacao. A lista da mala e da trilha nao e conselho de
viagem: cada item carrega o NUMERO que o justifica, e um item sem numero
nao entra. "Leve casaco" e opiniao; "julho teve 30 das 31 noites abaixo
de 15 graus, e a minima media foi 11,3" e dado, e quem decide sobre o
casaco e quem le.

    python3 -I dados/maquete_dados.py
"""

import io
import math
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

RAIZ = os.path.dirname(AQUI)
BANCO = os.path.join(AQUI, "mapa")
GEO = os.path.join(RAIZ, "site", "maquete", "geo")
SAIDA_DIR = os.path.join(RAIZ, "site", "maquete", "dados")
SAIDA = os.path.join(SAIDA_DIR, "telas.json")
# O MESMO DADO, DUAS VEZES, E POR QUE ISSO NAO E DESPERDICIO.
#
# O .json e para quem gera as telas: os arquivos de producao sao servidos
# por HTTP e usam fetch(). O .js e para quem ABRE a galeria -- e ela e
# aberta com duplo clique, de pendrive, numa sala que pode nao ter WiFi.
# Por file:// o navegador bloqueia fetch() por CORS, mesmo de um arquivo
# ao lado, e a pagina fica muda sem dizer por que. Um <script> carrega nos
# dois mundos. E o mesmo raciocinio de empacota_site.py, pelo mesmo motivo.
SAIDA_JS = os.path.join(SAIDA_DIR, "telas.js")

# NENHUMA CONSTANTE DE LUGAR, E NENHUMA CONTA DE DISTANCIA, VIVEM AQUI.
#
# Isto ja deu errado uma vez, neste arquivo: copiei a constante da praca
# de Antonio Pereira (que e o CENTRO do quadro) em vez da de "voce", e
# refiz a conta de distancia com a minha propria formula. O cartao passou
# a dizer "sirene a 400 m, ponto a 288 m" enquanto o mapa ao lado dizia
# 293 m e 0,6 km -- os dois pontos estao a 287 m um do outro, e as duas
# telas pareciam certas separadamente. Mesmo depois de acertar o ponto,
# a minha formula dava 294 onde a do mapa dava 293.
#
# Constante copiada e conta repetida nao dao erro: dao divergencia, que e
# pior, porque ninguem percebe. Entao as distancias de Antonio Pereira
# sao LIDAS de site/maquete/geo/ap-ponto.json, onde o maquete_geo ja as
# mediu com a projecao da propria cena.

MES = ["jan", "fev", "mar", "abr", "mai", "jun",
       "jul", "ago", "set", "out", "nov", "dez"]
# Numa frase corrida, "em jul" le como planilha. O nome por extenso e
# LINGUA, nao dado: em outro idioma troca-se esta tabela e mais nada.
MES_LONGO = {"jan": "janeiro", "fev": "fevereiro", "mar": "março",
             "abr": "abril", "mai": "maio", "jun": "junho", "jul": "julho",
             "ago": "agosto", "set": "setembro", "out": "outubro",
             "nov": "novembro", "dez": "dezembro"}
DIAS_DO_MES = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# ---------------------------------------------------------------------------
# FATOS CITADOS. Frase publicada por orgao, com onde foi lida e quando.
# Nenhuma delas e calculada; todas tem que poder ser reconferidas pelo
# link. Se um link morrer, o fato sai da tela -- nao vira memoria.
# ---------------------------------------------------------------------------
FATOS = {
    "itacolomi": {
        "fonte": "IEF-MG — Parque Estadual do Itacolomi",
        "url": "https://www.ief.mg.gov.br/193-parque-estadual-do-itacolomi",
        "lido_em": "2026-12-21",
        "licenca": "FATO_PUBLICADO",
        "visitacao": "terça a domingo, 7h às 17h",
        "credenciamento_ate": "16h",
        "saida_pico_ate": "11h",
        "saida_pico_motivo": "por questões de segurança",
        "pico_extensao_km": 6,
        "pico_ida_e_volta_km": 12,
        "pico_horas": 4,
        "pico_dificuldade": "média para alta",
        "pico_altitude_m": 1772,
        "estrada_de_terra_km": 5,
    },
    "sirene_timbopeba": {
        "fonte": "Vale S.A. — comunicados do sistema de alerta da Mina de "
                 "Timbopeba",
        "url": "https://vale.com/w/vale-comissiona-nova-sirene-em-"
               "ant%C3%B4nio-pereira-distrito-de-ouro-preto",
        "lido_em": "2026-12-21",
        "licenca": "FATO_PUBLICADO",
        "barragens_atendidas": ["Doutor", "Natividade", "Timbopeba"],
        "teste_quando": "primeiro sábado do mês",
        "teste_hora": "10h",
        "teste_som": "música instrumental",
        "aviso_antes": "antes do toque é emitida uma mensagem reforçando "
                       "que se trata de um teste",
        "acao_do_morador": "não é necessária nenhuma ação por parte dos "
                           "moradores da região ou por quem escutar o sinal "
                           "sonoro",
        "comissionamento_som": "som real de emergência",
        "comissionamento_minutos": 7,
    },
}


# --------------------------------------------------------------- utilitarios

def le(caminho):
    return json.load(io.open(caminho, encoding="utf-8"))


# ------------------------------------------------------------------- 5 e 4

# A conta do clima.json e "noites com minima abaixo disto". O numero mora
# aqui, uma vez, porque ele aparece escrito em cinco telas.
LIMIAR_NOITE_FRIA_C = 15


def frio(clima, chave):
    """Os 12 meses de um lugar: noites abaixo de 15 graus, chuva, minima.

    `crus` do clima.json e [noites_abaixo_15, chuva_mm, minima_media], um
    por mes, de janeiro a dezembro, media de 2015-2024.
    """
    L = clima["lugares"][chave]
    meses = []
    for i, (noites, mm, minima) in enumerate(L["crus"]):
        meses.append({"mes": MES[i], "dias_do_mes": DIAS_DO_MES[i],
                      "noites_frias": noites, "chuva_mm": mm,
                      "minima_media": minima})
    pico = max(meses, key=lambda m: (m["noites_frias"], -m["minima_media"]))
    chuvoso = max(meses, key=lambda m: m["chuva_mm"])
    return {
        "lugar": L["nome"], "municipio": L["municipio"],
        "meses": meses,
        "noites_frias_ano": L["noites_frias_ano"],
        "mm_ano": L["mm_ano"],
        # `longo` e `limiar_c` existem porque TELA NENHUMA pode escrever
        # "julho" nem "15 °C" a mao. A tela 3 passou semanas dizendo "24 das
        # 31 noites" e "normal de 1991-2020" depois que a serie virou
        # 2015-2024, justamente por ter os dois escritos no HTML.
        "mes_mais_frio": dict(pico, longo=MES_LONGO[pico["mes"]]),
        "limiar_c": LIMIAR_NOITE_FRIA_C,
        # O mes mais frio pode EMPATAR em noites (julho e agosto, 30 cada);
        # o desempate e a minima media, e esta explicito acima. A tela
        # precisa saber do empate para nao rotular so um dos dois.
        "meses_no_pico": [m["mes"] for m in meses
                          if m["noites_frias"] == pico["noites_frias"]],
        "mes_mais_chuvoso": chuvoso,
        "meses_de_noite_fria": L["resumo"]["meses_de_noite_fria"],
        "fonte": clima["fonte"], "periodo": clima["periodo"],
        "licenca": clima["licenca"], "aviso": clima["aviso"],
    }


def mala(f, lad):
    """A lista da mala, cada item amarrado ao numero que o justifica.

    Item sem numero nao entra. E por isso que a lista e curta: o banco e curto.

    O terceiro item e o que prova que a lista e CALCULADA e nao escrita: ele
    muda de lado conforme o mes. Em julho (9 mm) a capa de chuva FICA EM CASA,
    e a tela diz isso -- "o que voce nao precisa levar" e informacao util que
    ninguem publica. Em dezembro (249 mm) o mesmo item vira obrigatorio.

    O campo `leva` carrega essa decisao para a tela. A tela nao recalcula.
    """
    p = f["mes_mais_frio"]
    chuva_do_mes = {m["mes"]: m for m in f["meses"]}[p["mes"]]["chuva_mm"]
    chuvoso = f["mes_mais_chuvoso"]
    # 50 mm no mes e o nosso corte, e e nosso mesmo: nao existe limiar
    # oficial de "mes chuvoso" para fazer mala. Esta declarado para nao
    # passar por norma.
    leva_capa = chuva_do_mes >= 50
    itens = [
        {"o_que": "Casaco de verdade",
         "numero": "%d das %d noites" % (p["noites_frias"], p["dias_do_mes"]),
         "porque": "em %s a mínima média é de %s °C"
                   % (MES_LONGO[p["mes"]],
                      str(p["minima_media"]).replace(".", ",")),
         "leva": True, "de_onde": "clima"},
        {"o_que": "Calçado fechado, de sola firme",
         "numero": "%d%% das ladeiras" % lad["acima_de_20"],
         "porque": "passam de 20%% de inclinação — a mediana é %s%%"
                   % str(lad["mediana"]).replace(".", ","),
         "leva": True, "de_onde": "ladeiras"},
    ]
    if leva_capa:
        itens.append(
            {"o_que": "Capa de chuva, não guarda-chuva",
             "numero": "%d mm em %s" % (chuva_do_mes, MES_LONGO[p["mes"]]),
             "porque": "e as duas mãos ficam livres na ladeira molhada",
             "leva": True, "de_onde": "clima"})
    else:
        itens.append(
            {"o_que": "Capa de chuva pode ficar em casa",
             "numero": "%d mm em %s" % (chuva_do_mes, MES_LONGO[p["mes"]]),
             "porque": "é o mês mais seco do ano — em %s são %d mm, e aí ela "
                       "é obrigatória" % (MES_LONGO[chuvoso["mes"]],
                                          chuvoso["chuva_mm"]),
             "leva": False, "de_onde": "clima"})
    # A MESMA mala em dois meses, para a tela poder dizer que a lista muda
    # com a data -- que e a promessa da tela 2. Sem numero dos dois meses
    # essa frase seria so marketing.
    por_mes = {m["mes"]: m for m in f["meses"]}
    return {"para": f["lugar"], "mes": p["mes"], "itens": itens,
            "compara": {m: {"noites_frias": por_mes[m]["noites_frias"],
                            "dias_do_mes": por_mes[m]["dias_do_mes"],
                            "minima_media": por_mes[m]["minima_media"],
                            "chuva_mm": por_mes[m]["chuva_mm"]}
                        for m in ("jul", "dez")}}


# ----------------------------------------------------------------------- 6

def ladeiras(geo):
    """A inclinacao traduzida para metros, que e como o corpo entende.

    9,7% nao quer dizer nada para quem esta fazendo a mala. "Sobe quase um
    metro a cada dez que voce anda" quer.
    """
    r = dict(geo["ladeiras_resumo"])
    r["sobe_por_10m"] = round(r["mediana"] / 10.0, 2)
    r["sobe_por_10m_maior"] = round(r["maior"] / 10.0, 1)
    # Duas pecas separadas: a RESSALVA, que o leitor precisa ler, e a
    # PROCEDENCIA, que vai no rodape. Juntas viravam um paragrafo cinza de
    # quatro linhas no pe da tela, onde ninguem le a ressalva.
    r["aviso"] = ("É a rampa da rua, não a da calçada — e trecho curto é "
                  "mais íngreme que a média.")
    r["procedencia"] = ("Medido por nós a cada 45 m na grade de elevação, "
                        "sobre as ruas do OpenStreetMap (ODbL).")
    r["lacuna"] = ("Ninguém publica qual calçado usar no calçamento "
                   "daqui — e não vamos inventar.")
    return r


# ---------------------------------------------------------------------- 10

def maior_sequencia(anos):
    """O trecho mais longo de anos consecutivos da lista. Devolve inicio e fim."""
    if not anos:
        return None
    anos = sorted(anos)
    melhor = atual = [anos[0], anos[0]]
    for a in anos[1:]:
        if a == atual[1] + 1:
            atual[1] = a
        else:
            atual = [a, a]
        if atual[1] - atual[0] > melhor[1] - melhor[0]:
            melhor = list(atual)
    return {"de": melhor[0], "ate": melhor[1], "anos": melhor[1] - melhor[0] + 1}


def tubarao(t, praia="Boa Viagem"):
    """A serie de uma praia, e as duas metades da frase.

    A primeira metade (a queda) sozinha seria propaganda. A segunda (o
    incidente recente) sozinha seria panico. As duas tem que sair daqui
    juntas, e por isso saem no mesmo dicionario.
    """
    p = t["praias"][praia]
    anos = p["por_ano"]
    primeiro, ultimo = 1992, max(int(a) for a in anos)
    serie = [{"ano": a, "n": anos.get(str(a), 0)}
             for a in range(primeiro, ultimo + 1)]
    maior = max(x["n"] for x in serie)
    pico = {"n": maior, "anos": [x["ano"] for x in serie if x["n"] == maior]}
    estado = t["recortes"].get("pe", {})
    anos_pe = estado.get("por_ano", {})
    # desde quando o estado nao via um ano tao cheio quanto o ultimo
    n_ultimo = anos_pe.get(str(ultimo), 0)
    antes = [int(a) for a, n in anos_pe.items()
             if int(a) < ultimo and n >= n_ultimo]
    return {
        "praia": praia, "municipio": "Recife",
        "serie": serie, "pico": pico,
        "total": p["total"], "mortes": p["mortes"],
        "por_decada": p["por_decada"],
        "anos_sem_incidente": p["anos_sem_incidente"],
        # A maior SEQUENCIA de anos vazios, para o grafico poder rotular o
        # vao em vez de deixar o leitor contar barra por barra. "Vinte dos
        # trinta e cinco" e verdade; "treze seguidos" e a mesma verdade de
        # um jeito que o olho entende sem contar.
        "maior_sequencia_sem": maior_sequencia(p["anos_sem_incidente"]),
        "anos_na_serie": ultimo - primeiro + 1,
        "ultimo_incidente": p["ultimo_incidente"],
        "por_atividade": p["por_atividade"],
        "por_origem": p["por_origem"],
        "estado": {
            "total": estado.get("total"), "mortes": estado.get("mortes"),
            "no_ultimo_ano": n_ultimo,
            "ultimo_ano": ultimo,
            "ano_anterior_tao_cheio": max(antes) if antes else None,
        },
        "fonte": t["fonte"], "fonte_url": t["fonte_url"],
        "atualizado_em": t["atualizado_em"], "lido_em": t["lido_em"],
        "aviso": t["aviso"],
        "lacuna": ("O registro diz quando e onde, não quantos estavam na "
                   "água — contagem não é taxa."),
    }


# ---------------------------------------------------------------------- 14

def trilha(geo, soro):
    """O que levar na trilha, amarrado ao que medimos e ao que o IEF publica."""
    f = FATOS["itacolomi"]
    nomeadas = {t["nome"]: t for t in geo["camadas"]["trilhas"]["nomeadas"]}
    pico = nomeadas["Trilha do Pico do Itacolomi"]
    s = soro["camadas"]["soro"]["a_sua"]
    itens = [
        {"o_que": "Água para 4 horas",
         "numero": "%d km ida e volta" % f["pico_ida_e_volta_km"],
         "porque": "o IEF publica %d h de percurso, dificuldade %s"
                   % (f["pico_horas"], f["pico_dificuldade"]),
         "de_onde": "IEF"},
        {"o_que": "Bota ou tênis de solado firme",
         "numero": "+%d m de subida" % pico["subida"],
         "porque": "de %d a %d m, medido por nós na grade de elevação"
                   % (pico["baixo"], pico["alto"]),
         "de_onde": "nosso"},
        # `destaque`: este item NAO entra na lista da tela -- ele vira a faixa
        # de cima. E a regra que decide se da para ir hoje, entao nao pode
        # disputar espaco com garrafa de agua.
        {"o_que": "Sair cedo — e não depois das 11h", "destaque": True,
         "numero": "saída até %s" % f["saida_pico_ate"],
         "porque": "regra do parque, “%s”; o parque fecha às 17h"
                   % f["saida_pico_motivo"],
         "de_onde": "IEF"},
        # Era "calça comprida, e o manual de cobra no bolso". Calca comprida
        # contra picada e recomendacao de saude, e nao achamos a fonte oficial
        # publicada para ela -- entao saiu. O que ficou e o numero que temos
        # com fonte: onde esta o soro, e a que distancia da portaria.
        {"o_que": "Saber onde está o soro, antes de subir",
         "numero": "%s km" % str(s["km_da_portaria"]).replace(".", ","),
         "porque": "é a distância da portaria até a %s, que tem os %d soros"
                   % (s["unidade"], len(s["soros"])),
         "de_onde": "Ministério da Saúde + nosso"},
        {"o_que": "Combustível e paciência na estrada",
         "numero": "%d km de terra" % f["estrada_de_terra_km"],
         "porque": "da portaria até o Centro de Visitantes, por onde a "
                   "trilha começa",
         "de_onde": "IEF"},
    ]
    return {"trilha": pico["nome"], "itens": itens,
            # a subida ja estava calculada para o item da bota: sai tambem
            # solta, porque e o numero que a tela de busca mostra
            "subida_m": pico["subida"],
            "medido_m": pico["m"], "publicado_km": f["pico_extensao_km"],
            "altitude_cume_m": f["pico_altitude_m"],
            "outras": [{"nome": n, "m": t["m"], "subida": t["subida"]}
                       for n, t in nomeadas.items()
                       if n != pico["nome"] and t["m"] > 200],
            "fatos": f,
            "licenca_tracado": geo["camadas"]["trilhas"]["licenca"],
            "lacuna": ("O IEF publica %d km; o mapa tem %s traçados. A "
                       "subida medida é só desse pedaço."
                       % (f["pico_extensao_km"],
                          ("%.1f" % (pico["m"] / 1000.0)).replace(".", ","))),
            }


# ------------------------------------------------------------------ 17 e 20

def barragem(fichas, sirenes, geo_ap):
    """O cartao de Antonio Pereira, e a sirene.

    REGRA DO docs/41, que manda nesta funcao: a margem em metros NUNCA
    vira "seguro". O campo se chama `margem_m` e a frase que o acompanha
    e sempre "acima do terreno no ponto mais proximo que a simulacao
    oficial alcancou". Quem escrever "voce esta 4 m seguro" quebrou a
    regra, nao a formatacao.
    """
    ap = None
    for f in fichas["municipios"]["Ouro Preto"]:
        if f["nome"] == "Antônio Pereira":
            ap = f
            break
    if ap is None:
        raise SystemExit("ficha de Antônio Pereira não encontrada")

    m = ap["margem"]["pior"]
    publicos = [p for p in ap["pontos_encontro"] if p.get("publico")]

    # AS DISTANCIAS NAO SAO RECALCULADAS AQUI.
    #
    # Elas ja existem, medidas pelo maquete_geo com a projecao da propria
    # cena, e estao em ap-ponto.json. Recalcular com a minha formula deu
    # 294 m onde o mapa ao lado diz 293 -- um metro, que ninguem nota e
    # que e exatamente o tipo de divergencia que corroi a confianca numa
    # tela de seguranca. Duas contas da mesma coisa divergem sempre; a que
    # diverge e a que ninguem testou. Entao ha UMA conta, e e a do mapa.
    perto = geo_ap["voce"]["perto"]
    # O sistema inteiro da Mina de Timbopeba: codigo unico, ja deduplicado
    # pelo consolida_paebm. Antes do dedupe isto contava o dobro.
    sistema = sorted({f["properties"]["codigo"]
                      for f in sirenes["features"]
                      if {"Timbopeba", "Doutor"}
                      & set(f["properties"].get("barragens", []))})

    return {
        "lugar": ap["nome"], "municipio": ap["municipio"],
        "dentro_zas": ap["dentro_zas"],
        "barragens": [{"nome": b["nome"],
                       "zas": b["zas"], "mancha": b["mancha"],
                       "estruturas": b["estruturas"]}
                      for b in ap["barragens"]],
        "margem": {
            "metros": m["margem_m"],
            "cota_do_terreno": m["cota_ponto"],
            "cota_da_mancha": m["cota_mancha"],
            "km_ate_a_mancha": m["km_ate_mancha"],
            "barragem": m["barragem_nome"],
            "classe": m["classe"],
            "classe_texto": m["classe_texto"],
            # A frase, por extenso, para a tela nao ter que montar.
            # docs/41: "+N m" nunca vira "seguro".
            "como_dizer": ("%d m acima do terreno no ponto mais próximo que "
                           "a simulação oficial alcançou" % m["margem_m"]),
        },
        "ponto_de_encontro": {
            "publicos_no_distrito": len(publicos),
            "no_plano_no_distrito": len(ap["pontos_encontro"]),
            # O mais perto de VOCE, e so entre os publicos. Os de dentro da
            # mina existem no plano, estao mais perto, e nao sao seus --
            # e foi exatamente esse o erro que o relatorio ja publicou uma
            # vez, apontando um ponto dentro da Mina Timbopeba.
            "mais_perto": perto.get("ponto_publico"),
            # O de dentro da mina FICA na tela, em cinza, dito que nao e
            # seu. Esconde-lo seria mentir por omissao; apresenta-lo como
            # destino seria mandar o morador para dentro da barragem.
            "mais_perto_interno": perto.get("ponto_interno"),
        },
        "sirene": {
            "mais_perto_m": perto["sirene"]["m"],
            "codigo_mais_perto": perto["sirene"].get("codigo"),
            "no_distrito": ap["sirenes"],
            "no_sistema": len(sistema),
            "fatos": FATOS["sirene_timbopeba"],
            # Esta frase morava escrita dentro da tela 20. Veio para ca
            # porque a tela 25 publica as cinco lacunas juntas, e lacuna
            # escrita em dois lugares e lacuna que um dia vai divergir.
            "lacuna": ("Como soa o toque de verdade não está publicado. "
                       "A empresa diz “som real de emergência”, e só."),
        },
        "rotas_no_plano": ap.get("rotas"),
        "altitude": ap["altitude"],
    }


# ---------------------------------------------------------------------- 23

def medidas_do_aviso(texto):
    """Pesca os numeros do texto oficial do INMET para a tela mostrar em ficha.

    NAO reescreve o aviso e nao infere nada: so acha o que ja esta escrito.
    O que nao casar simplesmente nao vira ficha -- fica so no texto, que a
    tela continua mostrando por extenso.
    """
    achados = []
    chuva = re.search(r"[Cc]huva entre ([\d]+) e ([\d]+) mm/h", texto)
    if chuva:
        achados.append({"o_que": "chuva", "valor": "%s–%s" % chuva.groups(),
                        "unidade": "mm/h", "icone": "chuva"})
    vento = re.search(r"\(([\d]+)[-–]([\d]+) km/h\)", texto)
    if vento:
        achados.append({"o_que": "vento", "valor": "%s–%s" % vento.groups(),
                        "unidade": "km/h", "icone": "vento"})
    if re.search(r"granizo", texto, re.I):
        achados.append({"o_que": "granizo", "valor": "granizo",
                        "unidade": "queda prevista", "icone": "granizo"})
    return achados


def capitolio(prev, municipio="Capitólio"):
    """O que existe hoje para Capitolio: previsao e aviso do INMET.

    O que NAO existe, e a tela diz: boletim oficial de aberto/fechado dos
    canions. Nao achamos nenhum. Entao a tela nao tem semaforo -- tem o
    aviso do INMET, com o nome do INMET em cima, e a hora da captura.

    Esta e a tela que responde ao achado da tela 22: em 8 de janeiro de
    2022 o alerta de chuva forte JA TINHA SAIDO, e nao chegou a quem
    estava no barco.
    """
    dias = prev["previsao"].get(municipio) or {}
    ordenados = sorted(dias, key=lambda d: tuple(reversed(d.split("/"))))
    hoje = ordenados[0] if ordenados else None
    agora = dias.get(hoje) or {}
    piores = {"Perigo Potencial": 1, "Perigo": 2, "Grande Perigo": 3}
    avisos = [a for a in prev["avisos"] if municipio in a["municipios"]]
    de_hoje = [a for a in avisos if a["quando"] == "hoje"]
    pior = max(de_hoje, key=lambda a: piores.get(a["severidade"], 0)) \
        if de_hoje else None
    if pior:
        # O texto do INMET traz os numeros DENTRO da frase. Uma tela que quer
        # ser lida num segundo precisa deles soltos, em ficha. A extracao e
        # explicita e conferivel, e o texto original continua inteiro no
        # campo `riscos` -- o resumo nunca substitui a fonte.
        pior["medidas"] = medidas_do_aviso(pior["riscos"])
    return {
        "municipio": municipio,
        "dia": hoje,
        "turnos": agora,
        "avisos_hoje": de_hoje,
        "avisos_futuros": [a for a in avisos if a["quando"] != "hoje"],
        "pior_de_hoje": pior,
        "obtido_em": prev["obtido_em"],
        "validade_h": prev["validade_h"],
        "fonte": prev["fonte"],
        # Curta de proposito: uma lacuna que ocupa quatro linhas nao e
        # lida, e lacuna nao lida e lacuna escondida.
        "lacuna": ("Ninguém publica “cânion aberto ou fechado”. Quem decide "
                   "é o condutor, na hora."),
    }


def busca(doc, clima, fichas):
    """Tela 1 -- a busca. Cada lugar sugerido com UM numero que ja e nosso.

    O ponto da tela nao e o campo de texto: e que a sugestao ja venha com
    dado. Um app que lista "Ouro Preto, MG" e igual a qualquer outro; um
    que lista "Ouro Preto, MG -- 30 das 31 noites de julho abaixo de
    15 °C" ja respondeu antes de ser aberto.

    NENHUM numero aqui e novo. Todos saem das telas que ja existem neste
    mesmo arquivo -- e e por isso que a funcao recebe `doc` em vez de
    reler o banco: se a tela 5 mudar, esta muda junto, e nao ha como as
    duas discordarem.
    """
    f, t = doc["frio"], doc["tubarao"]
    p, tr, b = f["mes_mais_frio"], doc["trilha"], doc["barragem"]
    cap = doc["capitolio"]
    sugestoes = [
        {"nome": "Ouro Preto", "uf": "MG", "sinal": "frio", "nivel": "atencao",
         "numero": "%d das %d noites" % (p["noites_frias"], p["dias_do_mes"]),
         "do_que": "de %s abaixo de 15 °C" % MES_LONGO[p["mes"]]},
        {"nome": "Boa Viagem", "uf": "Recife", "sinal": "mar", "nivel": "dica",
         "numero": "%d dos %d anos" % (len(t["anos_sem_incidente"]),
                                       t["anos_na_serie"]),
         "do_que": "sem nenhum incidente"},
        {"nome": "Pico do Itacolomi", "uf": "Ouro Preto", "sinal": "trilha",
         "nivel": "atencao",
         "numero": "+%d m" % tr["subida_m"],
         "do_que": "de subida, medidos por nós"},
        {"nome": "Antônio Pereira", "uf": "Ouro Preto", "sinal": "barragem",
         "nivel": "atencao",
         "numero": "%d m" % b["sirene"]["mais_perto_m"],
         "do_que": "até a sirene mais perto"},
        {"nome": "Capitólio", "uf": "MG", "sinal": "tempo",
         "nivel": "atencao" if cap["pior_de_hoje"] else "dica",
         "numero": (cap["pior_de_hoje"]["severidade"]
                    if cap["pior_de_hoje"] else "sem aviso"),
         "do_que": "no aviso do INMET de hoje"},
    ]
    # Quantos lugares o banco cobre DE VERDADE. Nao e o numero de telas da
    # maquete: e quantos distritos tem clima calculado e ficha de pe. Um
    # app que diz "milhares de destinos" e um app que nao conferiu nenhum.
    distritos = sum(len(v) for v in fichas["municipios"].values())
    return {
        "sugestoes": sugestoes,
        "com_clima": len(clima["lugares"]),
        "distritos": distritos,
        "municipios": len(fichas["municipios"]),
        # A busca e o lugar mais honesto para dizer o tamanho do banco: e
        # onde a pessoa espera achar o mundo inteiro.
        "lacuna": ("Fora destes não temos ficha conferida — e "
                   "preferimos dizer isso."),
    }


def viagem(f, fichas):
    """A viagem que a maquete esta respondendo, como dado.

    O destino e o mes NAO sao escolha de quem desenha: o mes sai de
    `mes_mais_frio`, o mesmo que a tela das datas destaca, e o numero de
    noites frias sai do clima. O que e cenario -- e esta marcado como
    tal -- sao os dias do mes e a duracao.
    """
    p = f["mes_mais_frio"]
    ini, fim = 12, 18
    return {
        "cenario": True,
        "nota_cenario": ("As datas são uma demonstração. O mês não é: "
                         "sai de mes_mais_frio, do clima do lugar."),
        "destino": "Ouro Preto",
        "uf": "MG",
        "mes": p["mes"],
        "mes_longo": MES_LONGO[p["mes"]],
        "dia_ini": ini,
        "dia_fim": fim,
        "noites": fim - ini,
        "periodo_curto": "%d-%d %s" % (ini, fim, p["mes"]),
        "periodo_longo": "%d a %d de %s" % (ini, fim, MES_LONGO[p["mes"]]),
        "noites_frias": p["noites_frias"],
        "dias_do_mes": p["dias_do_mes"],
        "minima": p["minima_media"],
        "chuva": p["chuva_mm"],
        "fonte": f["fonte"],
        "periodo_clima": f["periodo"],
    }


def datas(f):
    """Tela 2 -- as datas. O mes escolhido ja muda a resposta.

    Doze meses, cada um com o seu proprio numero de noites frias, e o
    escolhido aberto embaixo. A tela existe para mostrar que a data NAO e
    um filtro de calendario: e o que decide o que vai na mala.

    O "12 a 18 de julho" das outras telas nasce aqui, e por isso o mes
    destacado tem de ser o mesmo -- vem de `mes_mais_frio`, nao de uma
    escolha escrita a mao.
    """
    p = f["mes_mais_frio"]
    meses = [{"mes": m["mes"], "longo": MES_LONGO[m["mes"]],
              "noites": m["noites_frias"], "chuva": m["chuva_mm"],
              "minima": m["minima_media"], "dias": m["dias_do_mes"],
              "escolhido": m["mes"] == p["mes"]}
             for m in f["meses"]]
    maior = max(x["noites"] for x in meses)
    for x in meses:
        x["altura"] = round(x["noites"] / float(maior), 3)
    return {
        "meses": meses,
        "escolhido": p["mes"],
        "escolhido_longo": MES_LONGO[p["mes"]],
        "periodo": f["periodo"],
        "fonte": f["fonte"],
        # A ressalva que toda tela de calendario precisa e quase nenhuma
        # tem: isto e a media de dez anos, nao a previsao da semana dele.
        "aviso": ("É a média de %s, não a previsão da sua semana."
                  % f["periodo"]),
    }


def emergencia_tela():
    """Tela 24 -- os numeros de emergencia, e o que nao achamos.

    Le `dados/emergencia.py`, que e onde cada numero ja mora com a citacao
    literal, a URL e a data de leitura. A tela nao digita telefone: se o
    numero nao estiver la com citacao, ele nao aparece.

    A LACUNA desta tela mudou de natureza em 22/12/2026, e vale registrar
    por que, porque e o tipo de coisa que normalmente some do historico.

    Ate 21/12 ela dizia "190 e 193 nao achamos em pagina oficial". Era
    verdade e era incomodo: todo brasileiro sabe esses numeros de cor, e
    "saber de cor" e exatamente o que este produto se recusa a publicar.
    No dia seguinte a rede foi liberada para os sites estaduais, a frase
    apareceu, e os tres numeros entraram no banco com citacao literal.

    A lacuna NAO sumiu -- encolheu. A fonte que acha os tres e ESTADUAL (o
    portal do Governo de Minas), e nao federal. Isso basta para publicar e
    nao basta para calar: a tela continua dizendo de onde veio, porque uma
    lacuna que encolhe e uma lacuna que ainda existe.
    """
    import emergencia as EM
    saida = []
    for sigla, pais in EM.PAIS.items():
        itens = []
        for servico, numero, citacao in pais["numeros"]:
            itens.append({"servico": servico,
                          "rotulo": EM.SERVICO[servico]["pt"],
                          "numero": numero, "citacao": citacao,
                          "fonte": pais["fonte"]["nome"]["pt"],
                          "url": pais["fonte"]["url"],
                          "lido_em": pais["fonte"]["data"]})
        saida.append({"pais": sigla, "numeros": itens,
                      "nota_lacuna": pais.get("nota_lacuna")})
    for sigla, servico, numero, citacao, fonte, _lic in EM.PAIS_EXTRA:
        for p in saida:
            if p["pais"] == sigla:
                p["numeros"].append({"servico": servico,
                                     "rotulo": EM.SERVICO[servico]["pt"],
                                     "numero": numero, "citacao": citacao,
                                     "fonte": fonte["nome"]["pt"],
                                     "url": fonte["url"],
                                     "lido_em": fonte["data"]})
    ordem = {"br": 0, "pe": 1, "jp": 2}
    saida.sort(key=lambda p: ordem.get(p["pais"], 9))
    NOME = {"br": "Brasil", "pe": "Peru", "jp": "Japão"}
    for p in saida:
        p["nome"] = NOME.get(p["pais"], p["pais"].upper())
    return {
        "paises": saida,
        "aqui": "br",
        "offline": ("Esta tela não precisa de internet: os números ficam "
                    "no aparelho desde o download do lugar."),
        # A lacuna encolheu, e a frase mudou junto. Não é mais "não
        # achamos": é "achamos num estado, não no país".
        "lacuna": ("190, 193 e 197 achamos no portal de Minas — "
                   "não numa página federal."),
    }


def barragens_perto(marcadores, pontos, raio_km=25):
    """Quantas barragens do banco estão a `raio_km` da Praça Tiradentes.

    A tela 3 dizia "3 barragens num raio de 25 km". São quatro: Doutor,
    Timbopeba e Água Fria em Ouro Preto, e Xingu em Mariana, a 24,5 km. O
    número foi escrito à mão antes de o banco ter a quarta, e nunca mais
    foi conferido.

    O que esta função devolve é o que O NOSSO BANCO tem, e a tela diz
    assim. O banco não é o SIGBM inteiro: é o recorte dos três municípios,
    e `fora_do_banco` existe para a tela não poder fingir o contrário.
    """
    praca = [x for x in pontos["pontos"] if x["chave"] == "tiradentes"][0]
    perto = []
    for e in marcadores["estruturas"]:
        if e.get("lat") is None or e.get("lon") is None:
            continue
        d = _km_entre(praca["lat"], praca["lon"], e["lat"], e["lon"])
        if d <= raio_km:
            perto.append({"nome": e["nome"], "municipio": e["municipio"],
                          "km": round(d, 1)})
    perto.sort(key=lambda x: x["km"])
    return {
        "quantas": len(perto),
        "raio_km": raio_km,
        "de_onde": praca["nome"],
        "estruturas": perto,
        "fora_do_banco": ("O banco cobre Ouro Preto, Mariana e Catas Altas. "
                          "Fora desses três municípios, o número não vale."),
    }


def socorro(cnes, pontos):
    """O cartão de socorro da tela 3, com as DUAS fontes que ele precisa.

    A tela dizia "Santa Casa, pronto-socorro 24 h, a 1,4 km. Duas farmácias
    até meia-noite", e atribuía isso ao CNES. Nada disso saiu do CNES: o
    1,4 km, os 8 minutos do título e as farmácias foram escritos à mão em
    2026 e ganharam uma fonte que não os sustenta. Numa maquete cuja tese é
    "cada número tem fonte", essa era a pior linha do arquivo.

    O que cada fonte dá, e só:
      CNES  diz que a unidade existe, é hospital e é sempre aberta.
      OSM   diz onde ela fica -- porque a coordenada do CNES a põe a 34 km
            dali, e isso está medido em socorro-ouro-preto.json.

    E a distância sai em LINHA RETA, dito na tela. Em Ouro Preto isso não é
    preciosismo: a linha reta e a subida são números diferentes, e quem
    sobe a ladeira sabe disso melhor do que nós.
    """
    # O arquivo tem 24 pontos, todos de Ouro Preto, com chave única; se um
    # dia tiver dois municípios, esta linha estoura em vez de pegar o
    # ponto errado em silêncio, que é o que se quer.
    por_chave = {p["chave"]: p for p in pontos["pontos"]}
    assert len(por_chave) == len(pontos["pontos"]), "chave de ponto repetida"
    praca, casa = por_chave["tiradentes"], por_chave["santa_casa"]
    reta = _km_entre(praca["lat"], praca["lon"], casa["lat"], casa["lon"])
    return {
        "nome": casa["nome"],
        "tipo": cnes["tipo_unidade"],
        "sempre_aberta": cnes["vinte_e_quatro_horas"],
        "endereco": cnes["endereco"],
        "bairro": cnes["bairro"],
        "de_onde": praca["nome"],
        "km_em_linha_reta": round(reta, 1),
        "fonte_do_fato": cnes["fonte"],
        "fonte_do_lugar": pontos["fonte"],
        "licenca_do_lugar": pontos["licenca"],
        "lido_em": cnes["lido_em"],
        "ressalva": "Linha reta, não caminhada: em Ouro Preto a subida "
                    "muda a conta.",
        "lacuna": cnes["lacuna"],
    }


def _km_entre(lat1, lon1, lat2, lon2):
    """Haversine. Mesma conta de postos_cnes.py, e pelo mesmo motivo."""
    r = 6371.0
    f1, f2 = math.radians(lat1), math.radians(lat2)
    dl, df = math.radians(lon2 - lon1), f2 - f1
    a = (math.sin(df / 2) ** 2
         + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2)
    return 2 * r * math.asin(math.sqrt(a))


def postos(caminho):
    """Tela 11 -- onde e o atendimento no bairro, e o que o cadastro erra.

    Le `dados/mapa/postos-boa-viagem.json`, que `postos_cnes.py` produz do
    CNES. A tela NAO desenha mapa, e isso e a decisao inteira: de 11
    unidades que o cadastro poe em Boa Viagem, uma nao tem coordenada e
    tres caem a quilometros dali -- uma delas em outro municipio.

    Um app que desenhasse os onze alfinetes estaria mandando quatro
    pessoas para o lugar errado com cara de certeza. Um app que escondesse
    as quatro estaria mentindo por omissao. Este mostra o endereco, que o
    cadastro acerta, e diz na tela que nao mostra o ponto, que ele erra.
    """
    d = le(caminho)
    # QUAIS DAS ONZE ENTRAM NA TELA, E POR QUE NAO SAO AS CINCO PRIMEIRAS.
    #
    # A ordem que o captador devolve poe urgencia primeiro e 24 horas
    # depois. Cortar as cinco primeiras dessa ordem daria: dois hospitais,
    # uma AMBULANCIA e um centro de saude mental -- e nenhum posto de
    # saude. Para quem mora no bairro, o posto e justamente a resposta
    # mais provavel, e ele ficaria de fora por ser o que menos urge.
    #
    # Entao a tela escolhe por TIPO, e nao por posicao: quem atende sem
    # hora marcada, mais os postos de saude. O resto do cadastro (a
    # ambulancia, a academia da saude, o laboratorio de exames) vira uma
    # linha de contagem, que e informacao sem ocupar a tela.
    cabe = [u for u in d["unidades"]
            if u["sem_hora_marcada"] or u["tipo"] == "Posto de saúde"]
    MOSTRA = 5
    return {
        "bairro": d["bairro"], "municipio": d["municipio"], "uf": d["uf"],
        "total": d["total"],
        "com_urgencia": d["com_urgencia"],
        "abertas_24h": d["abertas_24h"],
        "ponto_torto": d["sem_coordenada"] + d["coordenada_suspeita"],
        "unidades": [{"nome": u["nome"], "tipo": u["tipo"],
                      "endereco": u["endereco"],
                      "urgencia": u["sem_hora_marcada"],
                      "vinte_quatro": u["vinte_e_quatro_horas"],
                      "ponto_torto": (u["coordenada_suspeita"]
                                      or not u["tem_coordenada"])}
                     for u in cabe[:MOSTRA]],
        "restantes": d["total"] - len(cabe[:MOSTRA]),
        "fonte": d["fonte"], "lido_em": d["lido_em"],
        "aviso": d["aviso"], "lacuna": d["lacuna"],
    }


def lacunas(doc, cobertura):
    """Tela 25 -- o que nao sabemos, que e o produto.

    NADA aqui e escrito de novo. Cada frase e exatamente a mesma que a sua
    tela de origem publica, colhida de `doc`. Se uma lacuna for fechada la,
    some daqui sozinha -- e e assim que esta tela nao vira uma lista velha
    de desculpas.

    Os numeros do rodape vem de `dados/mapa/cobertura-riscos.json`, que ja
    e o balanco entre a taxonomia de 43 riscos e o que existe no disco.
    """
    de = [
        ("Ouro Preto", "ladeira", doc["ladeiras"]["lacuna"]),
        ("Boa Viagem", "mar", doc["tubarao"]["lacuna"]),
        ("Pico do Itacolomi", "trilha", doc["trilha"]["lacuna"]),
        ("Antônio Pereira", "barragem", doc["barragem"]["sirene"]["lacuna"]),
        ("Capitólio", "tempo", doc["capitolio"]["lacuna"]),
    ]
    itens = [{"lugar": l, "sinal": s, "frase": f} for l, s, f in de if f]
    r = cobertura["resumo"]
    return {
        "itens": itens,
        "catalogados": r["total"],
        "no_mapa": r["desenhado"],
        "esperando_dado": r["desenhavel_sem_dado"],
        "so_relato": r["so_relato"],
        "ninguem_registra": r["lacuna"],
        "situacoes": cobertura["situacoes"],
        "convite": "Mora aqui e sabe disso? Conte pra gente.",
    }


def aula(doc, geo_ap):
    """Tela 26 -- a aula, que e o produto de escola.

    O que muda de uma cartilha: o mapa da aula e o da CIDADE DO ALUNO, e
    os numeros sao os dela. "Uma barragem pode romper" e materia de
    jornal. "A sua escola fica 4 m acima do ponto mais proximo que a
    simulacao oficial alcancou, e a sirene esta a 293 m" e aula.

    Os tres passos nao sao conteudo novo: sao as telas 16, 17 e 18 postas
    em ordem de aula. Nenhuma afirmacao nova entra aqui -- a aula nao pode
    saber mais que o banco.
    """
    b = doc["barragem"]
    return {
        "lugar": b["lugar"],
        "serie": "Ensino fundamental II",
        "duracao_min": 50,
        "categoria": "Barragem",
        "passos": [
            {"n": 1, "titulo": "Onde elas estão",
             "numero": str(len(b["barragens"])),
             "unidade": "barragens no raio da aula",
             "faz": "Cada aluno acha a própria rua no mapa da turma."},
            {"n": 2, "titulo": "Por que aqui não alaga igual",
             "numero": "%d m" % b["margem"]["metros"],
             "unidade": "acima, no ponto mais próximo",
             "faz": "A turma mede a diferença no corte do vale."},
            {"n": 3, "titulo": "O que fazer quando tocar",
             "numero": "%d m" % b["sirene"]["mais_perto_m"],
             "unidade": "até a sirene mais perto",
             "faz": "A turma caminha até o ponto de encontro, cronometrando."},
        ],
        "sirenes_no_distrito": b["sirene"]["no_distrito"],
        "ponto_km": b["ponto_de_encontro"]["mais_perto"]["km"],
        # Uma aula que termina na aula nao serve. Termina em casa.
        "leva_pra_casa": ("Leva o mapa da própria rua e uma pergunta: "
                          "por onde a gente sai?"),
        "lacuna": ("Nós não caminhamos a rota — quem caminha "
                   "é a turma, e esse é o exercício."),
    }


# ------------------------------------------------------------------ principal

def main():
    clima = le(os.path.join(BANCO, "clima.json"))
    fichas = le(os.path.join(BANCO, "fichas.json"))
    sirenes = le(os.path.join(BANCO, "sirenes.geojson"))
    tub = le(os.path.join(BANCO, "tubaroes-pe.json"))
    lad_geo = le(os.path.join(GEO, "op-ladeiras.json"))
    itc = le(os.path.join(GEO, "itacolomi-trilha.json"))
    soro = le(os.path.join(GEO, "soro-minas.json"))
    prev = le(os.path.join(SAIDA_DIR, "previsao-capitolio.json"))

    f_op = frio(clima, "ouro-preto")
    lad = ladeiras(lad_geo)

    doc = {
        "gerado_por": "dados/maquete_dados.py",
        "aviso": ("Números das telas de dados da maquete. Todos saem do "
                  "banco; nenhum foi digitado na tela. As frases citadas "
                  "trazem fonte, URL e data de leitura."),
        "frio": f_op,
        "mala": mala(f_op, lad),
        "ladeiras": lad,
        "tubarao": tubarao(tub),
        "trilha": trilha(itc, soro),
        "barragem": barragem(fichas, sirenes, le(os.path.join(GEO, "ap-ponto.json"))),
        "capitolio": capitolio(prev),
    }
    # As quatro telas da etapa 4 vem DEPOIS, e de proposito: todas se
    # alimentam das anteriores. A busca mostra um numero de cada tela, a
    # tela das lacunas colhe a frase de cada uma, e a aula remonta tres
    # telas de Antonio Pereira em ordem de aula. Nenhuma inventa dado.
    doc["busca"] = busca(doc, clima, fichas)
    doc["datas"] = datas(f_op)
    doc["viagem"] = viagem(f_op, fichas)
    doc["emergencia"] = emergencia_tela()
    doc["lacunas"] = lacunas(doc, le(os.path.join(BANCO, "cobertura-riscos.json")))
    doc["aula"] = aula(doc, le(os.path.join(GEO, "ap-ponto.json")))
    doc["postos"] = postos(os.path.join(BANCO, "postos-boa-viagem.json"))
    doc["socorro"] = socorro(le(os.path.join(BANCO, "socorro-ouro-preto.json")),
                             le(os.path.join(BANCO, "pontos-cidade.json")))
    doc["barragens_perto"] = barragens_perto(
        le(os.path.join(BANCO, "barragens-marcadores.json")),
        le(os.path.join(BANCO, "pontos-cidade.json")))

    os.makedirs(SAIDA_DIR, exist_ok=True)
    io.open(SAIDA, "w", encoding="utf-8").write(
        json.dumps(doc, ensure_ascii=False, indent=1))
    io.open(SAIDA_JS, "w", encoding="utf-8").write(
        "/* Gerado por dados/maquete_dados.py. Nao edite. */\n"
        "window.TELAS = " + json.dumps(doc, ensure_ascii=False) + ";\n")

    kb = os.path.getsize(SAIDA) / 1024.0
    print("-> %s (%.1f KB)" % (SAIDA, kb))
    print("-> %s (%.1f KB, para abrir sem servidor)"
          % (SAIDA_JS, os.path.getsize(SAIDA_JS) / 1024.0))
    p = f_op["mes_mais_frio"]
    print("   frio      %s: %d das %d noites abaixo de 15 °C, mínima média %s °C"
          % (p["mes"], p["noites_frias"], p["dias_do_mes"], p["minima_media"]))
    print("   ladeiras  %d trechos, mediana %s%%, sobe %s m a cada 10"
          % (lad["trechos"], lad["mediana"], lad["sobe_por_10m"]))
    t = doc["tubarao"]
    print("   tubarão   %s: %d incidentes, %d mortes, %d dos %d anos sem nenhum"
          % (t["praia"], t["total"], t["mortes"],
             len(t["anos_sem_incidente"]), t["anos_na_serie"]))
    b = doc["barragem"]
    print("   barragem  %s: %d barragens, margem %d m, sirene a %d m, "
          "ponto público a %d m"
          % (b["lugar"], len(b["barragens"]), b["margem"]["metros"],
             b["sirene"]["mais_perto_m"],
             b["ponto_de_encontro"]["mais_perto"]["m"]))
    c = doc["capitolio"]
    print("   capitólio %s: %s" % (c["dia"], (c["pior_de_hoje"] or {}).get(
        "severidade", "nenhum aviso hoje")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
