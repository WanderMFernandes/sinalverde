# -*- coding: utf-8 -*-
"""Onde é o atendimento de saúde num bairro, segundo o CNES.

POR QUE ESTE ARQUIVO EXISTE
---------------------------
A tela 11 da maquete responde uma pergunta que ninguém faz antes de
precisar: "estou na praia, e se acontecer alguma coisa, para onde eu vou?"
Google Maps responde "hospital perto de mim" com uma lista de pinos
patrocinados e clínicas de estética. O CNES -- Cadastro Nacional de
Estabelecimentos de Saúde -- responde com o cadastro do Ministério da
Saúde, que diz o TIPO da unidade, se ela atende pelo SUS e se abre 24
horas. São três coisas que o mapa de buscador não diz.

O DOWNLOAD FICA FORA, O PARSER FICA AQUI
----------------------------------------
Convenção do projeto, e aqui ela importa duas vezes, porque o serviço do
CNES recusa cliente sem `Referer`. Os comandos, exatamente como foram
rodados em 22/12/2026:

    R='Referer: https://cnes.datasus.gov.br/pages/estabelecimentos/consulta.jsp'
    UA='sinal-verde-mapa-de-risco/1.0'
    S='https://cnes.datasus.gov.br/services/estabelecimentos'

    # 1. a lista do município (Recife = 261160). Vem inteira, sem paginar.
    curl -s -A "$UA" -H "$R" "$S?municipio=261160&page=0" -o recife.json

    # 2. a ficha de cada um que atende pelo SUS. A lista não traz bairro
    #    nem coordenada: só a ficha traz.
    python3 -I -c "import json;print('\\n'.join(e['id'] for e in
        json.load(open('recife.json')) if e.get('atendeSus')=='S'))" > ids.txt
    xargs -a ids.txt -n1 -P4 -I{} curl -s -A "$UA" -H "$R" "$S/{}" -o det/{}.json

Depois:  python3 -I dados/postos_cnes.py --det det --bairro "BOA VIAGEM"

LICENÇA
-------
O portal do CNES não declara licença, termos de uso nem aviso de direitos
em nenhuma página sua -- conferido na origem em 22/12/2026. Ausência de
termos não é concessão, e continua não sendo.

O que publicamos é `FATO_PUBLICADO`, pelo mesmo raciocínio já aplicado à
lista de hospitais de referência para animais peçonhentos em
`soro_antiofidico.py`: é ato administrativo publicado. O Ministério da
Saúde mantém este cadastro justamente para que a população saiba onde é o
atendimento, e dizer que a USF da rua tal existe e abre de dia não é
copiar o banco deles -- é dizer o que eles publicam para ser sabido.

A linha que NÃO atravessamos: não baixamos o cadastro inteiro, não o
redistribuímos e não o oferecemos como base. Onze linhas de um bairro, com
o nome do órgão em cima, é citação de registro público.

O QUE ESTE PROGRAMA DESCOBRIU, E QUE VIRA LACUNA NA TELA
--------------------------------------------------------
O CNES traz latitude e longitude. Nem sempre certas.

Em Boa Viagem, de 11 unidades, uma não tem coordenada nenhuma e três caem
a quilômetros do bairro que o próprio cadastro declara -- uma delas a 20
km, em outro município. O campo `bairro` diz BOA VIAGEM; o par lat/lon diz
outra coisa.

Isso não é motivo para jogar o dado fora, e é motivo para não desenhar o
alfinete. O programa calcula a distância de cada unidade até a MEDIANA das
coordenadas do bairro (não até um ponto oficial, que não existe: é conta
nossa, e está dito assim na saída) e marca `coordenada_suspeita` acima do
limiar. A tela mostra o endereço, que o cadastro acerta, e diz que não
mostra o ponto, que ele erra.
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)   # -I tira o diretório do script do sys.path

RAIO_TERRA_KM = 6371.0

# Acima disto a coordenada não é do bairro que o cadastro diz ser. Três
# quilômetros é largo de propósito: Boa Viagem tem uns 5 km de ponta a
# ponta, e o que queremos pegar é o erro grosseiro, não o impreciso.
LIMIAR_SUSPEITA_KM = 3.0

# O rótulo do CNES é de cadastro, não de gente. "CENTRO DE SAUDE/UNIDADE
# BASICA" é o posto do bairro; quem mora ali chama de posto. O molde fica
# aqui porque é língua -- em outro idioma troca-se esta tabela e mais nada.
TIPO_CURTO = {
    "CENTRO DE SAUDE/UNIDADE BASICA": "Posto de saúde",
    "HOSPITAL GERAL": "Hospital",
    "PRONTO SOCORRO GERAL": "Pronto-socorro",
    "PRONTO ATENDIMENTO": "Pronto atendimento",
    "UNIDADE MISTA": "Unidade mista",
    "POLICLINICA": "Policlínica",
    "CENTRO DE ATENCAO PSICOSSOCIAL": "Saúde mental",
    "POLO ACADEMIA DA SAUDE": "Academia da saúde",
    "CLINICA/CENTRO DE ESPECIALIDADE": "Especialidades",
    "UNIDADE DE APOIO DIAGNOSE E TERAPIA (SADT ISOLADO)": "Exames",
    "UNIDADE MOVEL DE NIVEL PRE-HOSPITALAR NA AREA DE URGENCIA": "Ambulância",
    "CENTRO DE APOIO A SAUDE DA FAMILIA": "Apoio à família",
    "UNIDADE DE VIGILANCIA EM SAUDE": "Vigilância",
}

# Quem atende quem chegou passando mal, sem hora marcada. A tela põe estes
# primeiro, porque é a pergunta que a pessoa faz quando abre a tela.
ATENDE_SEM_HORA = {"HOSPITAL GERAL", "PRONTO SOCORRO GERAL",
                   "PRONTO ATENDIMENTO", "UNIDADE MISTA"}


def km(a, b):
    """Distância em linha reta entre dois (lat, lon), em quilômetros."""
    la1, lo1, la2, lo2 = (math.radians(x) for x in (a[0], a[1], b[0], b[1]))
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * RAIO_TERRA_KM * math.asin(math.sqrt(h))


def mediana(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def _coord(d):
    """Devolve (lat, lon) do registro, ou None. O CNES manda string."""
    try:
        la, lo = float(d["nuLatitude"]), float(d["nuLongitude"])
    except (TypeError, ValueError, KeyError):
        return None
    # Um par (0, 0) é cadastro em branco, não a ilha de Null.
    return None if (la == 0 and lo == 0) else (la, lo)


def _titulo(nome):
    """"US 137 USF MAIS PROF DJAIR BRINDEIRO" -> "USF Mais Prof Djair
    Brindeiro". O CNES grava tudo em maiúscula e prefixa com o número
    interno da unidade, que não diz nada a ninguém de fora.

    O QUE NÃO FAZEMOS AQUI: devolver os acentos. O cadastro grava "GRACAS"
    e "ANIZIO", e sai daqui "Gracas" e "Anizio". Acentuar seria adivinhar
    o nome próprio alheio -- "Gracas" é "Graças" sem dúvida nenhuma, mas a
    mesma regra erraria noutro nome, e nome de unidade de saúde é o que a
    pessoa vai procurar na placa da porta. Fica como o Ministério grava."""
    partes = (nome or "").split()
    # Tira o prefixo "US <numero>", que é código do cadastro municipal.
    if len(partes) > 2 and partes[0] == "US" and partes[1].isdigit():
        partes = partes[2:]
    SIGLA = {"USF", "UPA", "UBS", "CAPS", "SAMU", "CHS", "US", "AME", "UPAE"}
    MINUSCULA = {"DE", "DA", "DO", "DAS", "DOS", "E"}
    saida = []
    for i, p in enumerate(partes):
        if p in SIGLA:
            saida.append(p)
        elif i and p in MINUSCULA:
            saida.append(p.lower())
        else:
            saida.append(p.capitalize())
    return " ".join(saida)


# Abreviações de endereço. Não é edição do cadastro: "Avenida" e "Av" são a
# mesma rua, e o CNES grava as duas formas na mesma cidade -- "Av Beira Mar"
# e "Avenida Boa Viagem" convivem no bairro. Uniformizar é o mínimo para a
# lista não parecer de duas fontes.
ABREVIA = {"Avenida": "Av.", "Av": "Av.", "Rua": "R.", "Praca": "Pç.",
           "Praça": "Pç.", "Estrada": "Estr.", "Rodovia": "Rod.",
           "Travessa": "Tv.", "Alameda": "Al."}


def _endereco(d):
    rua = _titulo(d.get("noLogradouro") or "")
    pa = rua.split(" ", 1)
    if len(pa) == 2 and pa[0] in ABREVIA:
        rua = ABREVIA[pa[0]] + " " + pa[1]
    n = (d.get("nuEndereco") or "").strip()
    return (rua + (", " + n if n and n.lower() != "s/n" else "")).strip(", ")


def le_fichas(pasta):
    """Lê as fichas baixadas. Só as que têm bairro -- as outras são
    resposta de erro do serviço, e entram na conta de perdidas."""
    fichas, ruins = [], 0
    for nome in sorted(os.listdir(pasta)):
        if not nome.endswith(".json"):
            continue
        try:
            with open(os.path.join(pasta, nome), encoding="utf-8") as f:
                d = json.load(f)
        except (ValueError, OSError):
            ruins += 1
            continue
        if isinstance(d, dict) and d.get("bairro"):
            fichas.append(d)
        else:
            ruins += 1
    return fichas, ruins


def do_bairro(fichas, bairro):
    return [d for d in fichas
            if (d.get("bairro") or "").strip().upper() == bairro.strip().upper()]


def monta(fichas, bairro, lido_em):
    """O balanço do bairro: as unidades, e o que o cadastro erra nelas."""
    no_bairro = do_bairro(fichas, bairro)
    if not no_bairro:
        raise SystemExit("nenhuma unidade com bairro %r" % bairro)

    coords = [c for c in (_coord(d) for d in no_bairro) if c]
    centro = (mediana([c[0] for c in coords]), mediana([c[1] for c in coords]))

    itens = []
    for d in no_bairro:
        c = _coord(d)
        bruto = (d.get("dsTpUnidade") or "").strip()
        dist = round(km(centro, c), 2) if c else None
        itens.append({
            "nome": _titulo(d.get("noFantasia")),
            "tipo": TIPO_CURTO.get(bruto, bruto.capitalize()),
            "tipo_cnes": bruto,
            "sem_hora_marcada": bruto in ATENDE_SEM_HORA,
            "vinte_e_quatro_horas": d.get("tpSempreAberto") == "S",
            "endereco": _endereco(d),
            "cnes": d.get("cnes"),
            "atualizado_em": d.get("dtAtualizacao"),
            # A coordenada NÃO vai para a saída de propósito: ver a nota
            # de cabeçalho. O que vai é o diagnóstico dela.
            "tem_coordenada": c is not None,
            "km_da_mediana": dist,
            "coordenada_suspeita": bool(c) and dist > LIMIAR_SUSPEITA_KM,
        })

    # Urgência primeiro, 24 horas depois, e o resto em ordem de nome: é a
    # ordem em que a pergunta aparece na cabeça de quem abre a tela.
    itens.sort(key=lambda i: (not i["sem_hora_marcada"],
                              not i["vinte_e_quatro_horas"], i["nome"]))

    sem_coord = [i for i in itens if not i["tem_coordenada"]]
    suspeitas = [i for i in itens if i["coordenada_suspeita"]]
    return {
        "tipo": "unidades-de-saude-por-bairro",
        "bairro": bairro.title(),
        "municipio": (no_bairro[0].get("noMunicipio") or "").title(),
        "uf": no_bairro[0].get("uf"),
        "fonte": "Ministério da Saúde — CNES, Cadastro Nacional de "
                 "Estabelecimentos de Saúde",
        "fonte_url": "https://cnes.datasus.gov.br/",
        # Ver a nota de licença no cabeçalho: o portal não declara nenhuma,
        # e o que publicamos é ato administrativo publicado.
        "licenca": "FATO_PUBLICADO",
        "lido_em": lido_em,
        "unidades": itens,
        "total": len(itens),
        "com_urgencia": sum(1 for i in itens if i["sem_hora_marcada"]),
        "abertas_24h": sum(1 for i in itens if i["vinte_e_quatro_horas"]),
        "sem_coordenada": len(sem_coord),
        "coordenada_suspeita": len(suspeitas),
        "limiar_suspeita_km": LIMIAR_SUSPEITA_KM,
        "aviso": ("Só as unidades que atendem pelo SUS. O cadastro diz o "
                  "tipo e o endereço; não diz se há médico na hora, nem "
                  "quanto se espera."),
        # A lacuna é o achado deste captador, e vai por extenso para que a
        # tela não precise saber contar.
        "lacuna": ("%d das %d têm o ponto errado no cadastro — damos o "
                   "endereço, não o alfinete."
                   % (len(sem_coord) + len(suspeitas), len(itens))),
        "nota_metodo": ("'Ponto errado' é conta nossa, não do Ministério: "
                        "é estar a mais de %.0f km da mediana das "
                        "coordenadas do próprio bairro, ou não ter "
                        "coordenada nenhuma. Não existe ponto oficial do "
                        "bairro para comparar." % LIMIAR_SUSPEITA_KM),
    }


def uma(fichas, cnes_id, lido_em, referencia):
    """Uma unidade só, conferida contra um ponto que já temos de outra fonte.

    O bairro tem mediana para comparar; uma unidade sozinha não tem. Então
    aqui a conferência é contra `referencia`, um ponto do pontos-cidade.json
    (OpenStreetMap), que é a mesma unidade vista por outra fonte. Se as duas
    não batem, uma das duas está errada, e o número da distância não pode
    sair do CNES.

    É assim que se descobriu que o CNES põe a Santa Casa de Ouro Preto a
    mais de trinta quilômetros de onde ela está.
    """
    ache = [d for d in fichas if str(d.get("id")) == str(cnes_id)
            or str(d.get("cnes")) == str(cnes_id)]
    if not ache:
        raise SystemExit("nenhuma ficha com id %r" % cnes_id)
    d = ache[0]
    c = _coord(d)
    bruto = (d.get("dsTpUnidade") or "").strip()
    fora = round(km(referencia, c), 1) if c else None
    return {
        "tipo": "unidade-de-saude",
        "nome": _titulo(d.get("noFantasia")),
        "nome_da_outra_fonte": referencia[2],
        "tipo_unidade": TIPO_CURTO.get(bruto, bruto.capitalize()),
        "tipo_cnes": bruto,
        "sem_hora_marcada": bruto in ATENDE_SEM_HORA,
        "vinte_e_quatro_horas": d.get("tpSempreAberto") == "S",
        "endereco": _endereco(d),
        "bairro": (d.get("bairro") or "").title(),
        "municipio": (d.get("noMunicipio") or "").title(),
        "uf": d.get("uf"),
        "cnes": d.get("cnes"),
        "atualizado_em": d.get("dtAtualizacao"),
        # Mesma regra do bairro: o diagnóstico da coordenada sai, a
        # coordenada não.
        "tem_coordenada": c is not None,
        "km_da_outra_fonte": fora,
        "coordenada_suspeita": bool(c) and fora > LIMIAR_SUSPEITA_KM,
        "fonte": "Ministério da Saúde — CNES, Cadastro Nacional de "
                 "Estabelecimentos de Saúde",
        "fonte_url": "https://cnes.datasus.gov.br/",
        "licenca": "FATO_PUBLICADO",
        "lido_em": lido_em,
        "aviso": ("O cadastro diz que a unidade é sempre aberta; não diz se "
                  "há médico na hora, nem quanto se espera."),
        "lacuna": ("O cadastro põe esta unidade a %s km de onde o "
                   "OpenStreetMap a põe — a distância tem de sair do "
                   "OpenStreetMap, não daqui." % fora
                   if fora and fora > LIMIAR_SUSPEITA_KM else
                   "As duas fontes põem a unidade no mesmo lugar."),
    }


def main(argv):
    def opc(nome, padrao=None):
        return argv[argv.index(nome) + 1] if nome in argv else padrao

    pasta = opc("--det")
    bairro = opc("--bairro", "BOA VIAGEM")
    lido = opc("--lido", "2026-12-22")
    saida_em = opc("--saida", os.path.join(AQUI, "mapa",
                                           "postos-boa-viagem.json"))
    if not pasta or not os.path.isdir(pasta):
        raise SystemExit(__doc__.split("Depois:")[0].strip()
                         + "\n\nFalta --det <pasta com as fichas baixadas>")

    fichas, ruins = le_fichas(pasta)

    # --unidade: uma só, conferida contra --ref "lat,lon,nome" de outra fonte.
    um = opc("--unidade")
    if um:
        lat, lon, nome = (opc("--ref") or "").split(",", 2)
        doc = uma(fichas, um, lido, (float(lat), float(lon), nome))
        doc["fichas_lidas"] = len(fichas)
        with open(saida_em, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
        print("-> %s" % saida_em)
        print("   %s · %s" % (doc["nome"], doc["tipo_unidade"]))
        print("   sempre aberta: %s · %s"
              % ("sim" if doc["vinte_e_quatro_horas"] else "não",
                 doc["endereco"]))
        print("   %s" % doc["lacuna"])
        return 0

    doc = monta(fichas, bairro, lido)
    doc["fichas_lidas"] = len(fichas)
    doc["fichas_perdidas"] = ruins

    with open(saida_em, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")

    print("-> %s" % saida_em)
    print("   %s, %s/%s: %d unidades do SUS"
          % (doc["bairro"], doc["municipio"], doc["uf"], doc["total"]))
    print("   %d atendem sem hora marcada, %d abrem 24 horas"
          % (doc["com_urgencia"], doc["abertas_24h"]))
    print("   %d sem coordenada, %d com coordenada fora do bairro"
          % (doc["sem_coordenada"], doc["coordenada_suspeita"]))
    if ruins:
        print("   (%d fichas não vieram do serviço e ficaram de fora)" % ruins)
    for i in doc["unidades"]:
        marca = "24h" if i["vinte_e_quatro_horas"] else "   "
        ponto = "!" if (i["coordenada_suspeita"] or not i["tem_coordenada"]) else " "
        print("   %s %s %-34s %s" % (marca, ponto, i["nome"][:34], i["tipo"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
