#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera dados/riscos/taxonomia.json a partir da tabela compacta abaixo.

A tabela aqui e a fonte unica. docs/33-taxonomia-de-riscos.md explica o
porque de cada decisao; este arquivo e a forma que o site le.

Rode:  python3 -I dados/riscos/gera_taxonomia.py
"""

import json, os, sys

VERSAO = "1.0"
DATA = "2026-12-06"

REGIMES = ["emergencia", "episodico", "sazonal", "permanente", "cronico"]
ALCANCES = ["ponto", "trecho", "area", "municipio", "regiao"]
ALVOS = ["pessoa", "patrimonio", "ambiente", "animal"]
PROCEDENCIAS = ["oficial_validado", "oficial_bruto", "medido", "relatado",
                "inferido"]
VERBOS = {
    "SAIR": "Saia da área agora, a pé, subindo",
    "SUBIR": "Vá para um ponto mais alto e espere",
    "NAO_ENTRAR": "Não entre",
    "EVITAR_AGORA": "Deixe para depois",
    "NAO_BEBER": "Não beba",
    "NAO_TOCAR": "Não entre na água, não toque",
    "OLHAR_ONDE_PISA": "Olhe onde pisa",
    "AFASTE_SE": "Afaste-se, não mexa",
    "PROCURAR_AJUDA": "Procure ajuda — veja onde",
    "SABER_ANTES": "Saiba antes de ir",
}

CATEGORIAS = {
    "ambiental": {"rotulo": "Ambiental", "cor": "#1f6f4a",
                  "descricao": "O chão, a água e a lama"},
    "clima":     {"rotulo": "Clima", "cor": "#2d6ca2",
                  "descricao": "Categoria e gatilho: a chuva dispara os outros"},
    "social":    {"rotulo": "Social", "cor": "#7a3e8f",
                  "descricao": "Majoritariamente camada de AJUDA, não de ameaça. "
                               "Ver docs/33, seção 5"},
    "animal":    {"rotulo": "Animal", "cor": "#9a6212",
                  "descricao": "Peçonhento, sinantrópico, silvestre"},
    "urbano":    {"rotulo": "Cidade", "cor": "#8a2d2d",
                  "descricao": "Infraestrutura. Quase sem dado oficial aberto: "
                               "é aqui que o relato do morador vira ordem de serviço"},
}

F = {   # atalhos de fonte, para nao repetir
 "paebm":  {"nome": "PAEBM — Plano de Ação de Emergência de Barragem de Mineração",
            "orgao": "empreendedor (Vale), sob Resolução ANM 95/2022",
            "url": "https://vale.com/esg/paebm", "atualizacao": "por revisão"},
 "snisb":  {"nome": "SNISB — Sistema Nacional de Informações sobre Segurança de Barragens",
            "orgao": "ANA", "url": "https://www.snisb.gov.br/", "atualizacao": "anual"},
 "cprm":   {"nome": "SGB-CPRM — Cartas de perigo a movimentos gravitacionais de massa",
            "orgao": "Serviço Geológico do Brasil",
            "url": "https://rigeo.sgb.gov.br/handle/doc/23423",
            "levantamento": "2021", "atualizacao": "irregular"},
 "cprm_s": {"nome": "SGB-CPRM — Carta de suscetibilidade a movimentos gravitacionais "
                    "de massa e inundação, 1:25.000",
            "orgao": "Serviço Geológico do Brasil",
            "url": "https://rigeo.sgb.gov.br/handle/doc/14972",
            "levantamento": "2014", "atualizacao": "irregular"},
 "cemaden":{"nome": "CEMADEN — monitoramento de áreas de risco",
            "orgao": "MCTI", "url": "https://www.gov.br/cemaden/pt-br/paginas/municipios-monitorados",
            "atualizacao": "contínua"},
 "inmet":  {"nome": "INMET — avisos meteorológicos",
            "orgao": "Ministério da Agricultura",
            "url": "https://portal.inmet.gov.br/", "atualizacao": "contínua"},
 "openm":  {"nome": "Open-Meteo / ERA5 — chuva observada e prevista",
            "orgao": "Open-Meteo", "url": "https://open-meteo.com/",
            "atualizacao": "horária"},
 "dcmg":   {"nome": "Defesa Civil de Minas Gerais e Corpo de Bombeiros — "
                    "alerta de cabeça d'água",
            "orgao": "Governo de MG",
            "url": "https://www.agenciaminas.mg.gov.br/noticia/corpo-de-bombeiros-de-minas-gerais-alerta-para-o-risco-de-cabeca-d-agua-no-verao",
            "atualizacao": "sazonal, por nota"},
 "sisagua":{"nome": "SISAGUA / Vigiágua — vigilância da qualidade da água para "
                    "consumo humano", "orgao": "Ministério da Saúde",
            "url": "https://dados.gov.br/", "atualizacao": "mensal"},
 "igam":   {"nome": "IGAM — Projeto Águas de Minas (IQA e Contaminação por Tóxicos), "
                    "~600 pontos", "orgao": "IGAM / Sisema",
            "url": "https://www.mg.gov.br/servico/acessar-dados-primarios-de-qualidade-das-aguas",
            "atualizacao": "trimestral"},
 "inpe":   {"nome": "INPE Queimadas — focos de calor", "orgao": "INPE",
            "url": "https://terrabrasilis.dpi.inpe.br/queimadas/", "atualizacao": "diária"},
 "sinan":  {"nome": "SINAN — notificação de acidente por animal peçonhento",
            "orgao": "Ministério da Saúde", "url": "https://dados.gov.br/",
            "atualizacao": "mensal"},
 "gbif":   {"nome": "GBIF — ocorrência de espécie", "orgao": "GBIF",
            "url": "https://api.gbif.org/", "atualizacao": "contínua"},
 "cnes":   {"nome": "CNES — Cadastro Nacional de Estabelecimentos de Saúde",
            "orgao": "Ministério da Saúde", "url": "https://dados.gov.br/",
            "atualizacao": "mensal"},
 "sejusp": {"nome": "SEJUSP-MG — dados abertos de segurança pública, "
                    "crime violento por município e mês",
            "orgao": "Governo de MG", "url": "https://dados.mg.gov.br/",
            "atualizacao": "mensal"},
 "prefeitura": {"nome": "Prefeitura de Ouro Preto — ouvidoria e cadastros",
            "orgao": "município", "url": None, "atualizacao": "sem compromisso"},
 "relato": {"nome": "Relato de morador ou visitante no próprio Sinal Verde",
            "orgao": "Sinal Verde", "url": None, "atualizacao": "contínua"},
 "dermg":  {"nome": "DER-MG — rodovias estaduais", "orgao": "DER-MG",
            "url": None, "atualizacao": "irregular"},
 "mde":    {"nome": "Modelo digital de elevação (declividade calculada por nós)",
            "orgao": "Sinal Verde, sobre base pública", "url": None,
            "atualizacao": "estático"},
}

# id | categoria | rotulo | regime | alcance | alvo | verbo | fonte |
# procedencia | dado | camada | nota
RISCOS = [
 # ---------------------------------------------------------------- ambiental
 ("rompimento-barragem", "ambiental", "Rompimento de barragem",
  ["permanente", "emergencia"], "area", ["pessoa", "patrimonio", "ambiente", "animal"],
  "SAIR", "paebm", "oficial_bruto", "em_mao",
  ["dados/mapa/zas.geojson", "dados/mapa/mancha-inundacao.geojson",
   "dados/mapa/rotas-fuga.geojson", "dados/mapa/pontos-encontro.geojson",
   "dados/mapa/risco-hidrodinamico.json", "dados/mapa/anm-boletins.json",
   "dados/mapa/anm-estabilidade.json"],
  "Escopo do piloto, seis barragens: Forquilha I, II e III e Agua Fria "
  "(Ouro Preto); Xingu e Dicao Leste (Mariana). Doutor e Timbopeba entram "
  "por carregarem a ZAS de Antonio Pereira. CORRECAO de uma nota anterior "
  "deste arquivo, que dizia que o nivel de emergencia so existe no SIGBM e "
  "nao podia ser obtido: ele e publicado todo mes no Boletim Mensal de "
  "Barragens de Mineracao da ANM, e esta em anm-boletins.json com data de "
  "referencia. O que continua valendo: nunca INFERIR o nivel. Ler do "
  "boletim, com a data, ou nao mostrar."),
 ("deslizamento-planar", "ambiental", "Deslizamento",
  ["permanente", "sazonal"], "area", ["pessoa", "patrimonio"],
  "NAO_ENTRAR", "cprm", "oficial_bruto", "em_mao",
  ["dados/mapa/perigo-deslizamento-ouro-preto.geojson"],
  "429 setores em Ouro Preto. Zoneamento de perigo: diz onde, não quando."),
 ("queda-de-blocos", "ambiental", "Queda de blocos",
  ["permanente"], "area", ["pessoa"], "NAO_ENTRAR", "cprm", "oficial_bruto",
  "em_mao", ["dados/mapa/perigo-deslizamento-ouro-preto.geojson"],
  "5 setores. Mesmo arquivo, campo processo."),
 ("fluxo-de-detritos", "ambiental", "Fluxo de detritos",
  ["permanente"], "area", ["pessoa"], "SAIR", "cprm", "oficial_bruto",
  "em_mao", ["dados/mapa/perigo-deslizamento-ouro-preto.geojson"],
  "4 setores."),
 ("inundacao", "ambiental", "Inundação e enxurrada",
  ["episodico"], "trecho", ["pessoa", "patrimonio"], "SUBIR", "cprm_s",
  "oficial_bruto", "fonte_identificada", [], None),
 ("alagamento-via", "ambiental", "Alagamento de via",
  ["episodico"], "ponto", ["pessoa"], "EVITAR_AGORA", "relato", "relatado",
  "depende_de_relato", [], None),
 ("cabeca-dagua", "ambiental", "Cabeça d'água",
  ["episodico", "sazonal"], "ponto", ["pessoa"], "SUBIR", "dcmg", "medido",
  "calculavel", [],
  "DESTAQUE. Elevação súbita por chuva na cabeceira. Mata todo verão em MG "
  "(Capitólio, 2021) e NÃO está em plano nenhum. Calculável pela chuva a "
  "montante, que já temos funcionando."),
 ("agua-consumo", "ambiental", "Qualidade da água de consumo",
  ["cronico"], "municipio", ["pessoa"], "NAO_BEBER", "sisagua", "oficial_bruto",
  "fonte_identificada", [], "O que sai da torneira."),
 ("agua-contato", "ambiental", "Qualidade da água de contato",
  ["cronico", "episodico"], "ponto", ["pessoa", "ambiente"], "NAO_TOCAR",
  "igam", "oficial_bruto", "fonte_identificada", [],
  "O rio, a cachoeira, a represa. IQA e Contaminação por Tóxicos."),
 ("contaminacao-captacao", "ambiental", "Evento de contaminação de captação",
  ["episodico"], "municipio", ["pessoa"], "NAO_BEBER", "paebm", "oficial_bruto",
  "fonte_identificada", [],
  "Em rompimento, a cidade a 200 km não se afoga: fica sem água. O PAEBM tem "
  "Seção III de Diagnóstico de Abastecimento, com plano de proteção de "
  "captação por município. Atinge 25 municípios; a ZAS atinge 3 distritos."),
 ("incendio-florestal", "ambiental", "Incêndio florestal",
  ["sazonal"], "area", ["pessoa", "ambiente", "patrimonio"], "NAO_ENTRAR",
  "inpe", "oficial_bruto", "fonte_identificada", [], None),
 ("cavidade-subsidencia", "ambiental", "Cavidade e subsidência",
  ["permanente"], "ponto", ["pessoa", "patrimonio"], "NAO_ENTRAR", "cprm",
  "oficial_bruto", "fonte_identificada", [],
  "Ouro Preto tem 300 anos de galeria de mina embaixo. Os PAEBM já trazem "
  "sítios espeleológicos."),
 ("qualidade-ar", "ambiental", "Qualidade do ar e poeira",
  ["cronico"], "area", ["pessoa"], "SABER_ANTES", "igam", "oficial_bruto",
  "fonte_identificada", [], None),
 # ---------------------------------------------------------------- clima
 ("chuva-intensa", "clima", "Chuva intensa",
  ["episodico"], "municipio", ["pessoa"], "EVITAR_AGORA", "inmet", "oficial_bruto",
  "em_mao", [], None, ["deslizamento-planar", "inundacao", "alagamento-via",
                       "cabeca-dagua", "leptospirose"]),
 ("raio", "clima", "Raio",
  ["episodico"], "area", ["pessoa"], "NAO_ENTRAR", "inmet", "oficial_bruto",
  "fonte_identificada", [], "Mata em trilha de serra."),
 ("vendaval-granizo", "clima", "Vendaval e granizo",
  ["episodico"], "municipio", ["pessoa", "patrimonio"], "SABER_ANTES", "inmet",
  "oficial_bruto", "em_mao", [], None),
 ("calor-seca", "clima", "Calor extremo e seca",
  ["sazonal"], "municipio", ["pessoa"], "SABER_ANTES", "openm", "medido",
  "em_mao", [], None, ["incendio-florestal"]),
 ("frio-trilha", "clima", "Frio e hipotermia em trilha",
  ["episodico"], "ponto", ["pessoa"], "SABER_ANTES", "openm", "medido",
  "em_mao", [], None),
 # ---------------------------------------------------------------- social
 ("onde-pedir-ajuda", "social", "Onde pedir ajuda",
  ["permanente"], "ponto", ["pessoa"], "PROCURAR_AJUDA", "prefeitura",
  "oficial_bruto", "fonte_identificada", [],
  "O item MAIS IMPORTANTE da categoria. DEAM, Centro de Referência da Mulher, "
  "180, 190, delegacia 24h, Bombeiros, SAMU: endereço, horário, telefone."),
 ("roubo-furto", "social", "Roubo e furto, em grão grosso",
  ["cronico"], "municipio", ["pessoa"], "SABER_ANTES", "sejusp", "oficial_bruto",
  "fonte_identificada", [],
  "APENAS por município e mês, que é o grão que a fonte publica. "
  "NUNCA por rua ou bairro. Ver docs/33, seção 5."),
 ("violencia-contra-mulher", "social", "Violência contra a mulher",
  ["permanente"], "ponto", ["pessoa"], "PROCURAR_AJUDA", "prefeitura",
  "oficial_bruto", "fonte_identificada", [],
  "NÃO É MAPA, por natureza do crime: acontece dentro de casa, por alguém "
  "conhecido. Mapa de calor seria mapa de onde as mulheres moram. Entra APENAS "
  "como canal de ajuda e explicação da medida protetiva."),
 ("golpe-ao-visitante", "social", "Golpe ao visitante",
  ["permanente"], "municipio", ["pessoa"], "SABER_ANTES", "relato", "relatado",
  "depende_de_relato", [], None),
 ("desaparecimento-trilha", "social", "Desaparecimento em trilha",
  ["permanente"], "trecho", ["pessoa"], "SABER_ANTES", "relato", "inferido",
  "lacuna", [], "LACUNA REAL: ninguém registra quem entrou na trilha."),
 ("dificuldade-locomocao", "social", "Dificuldade de locomoção na ZAS",
  ["permanente"], "ponto", ["pessoa"], "PROCURAR_AJUDA", "prefeitura",
  "oficial_validado", "fonte_identificada", [],
  "DADO SENSÍVEL. Acesso auditado, só Defesa Civil e SAMU. NUNCA público: "
  "publicar é entregar a lista de quem não consegue correr."),
 # ---------------------------------------------------------------- animal
 ("serpente", "animal", "Serpente peçonhenta",
  ["sazonal"], "regiao", ["pessoa"], "AFASTE_SE", "sinan", "oficial_bruto",
  "fonte_identificada", [], "SINAN dá acidente por município e mês; GBIF dá espécie."),
 ("escorpiao", "animal", "Escorpião amarelo",
  ["sazonal"], "municipio", ["pessoa"], "AFASTE_SE", "sinan", "oficial_bruto",
  "fonte_identificada", [], "Tityus serrulatus mata criança em Minas Gerais."),
 ("aranha", "animal", "Aranha (armadeira, marrom)",
  ["sazonal"], "municipio", ["pessoa"], "AFASTE_SE", "sinan", "oficial_bruto",
  "fonte_identificada", [], None),
 ("abelha", "animal", "Abelha africanizada",
  ["sazonal"], "ponto", ["pessoa"], "AFASTE_SE", "sinan", "oficial_bruto",
  "fonte_identificada", [], "Ataque em massa mata."),
 ("onde-tem-soro", "animal", "Onde tem soro antiveneno",
  ["permanente"], "ponto", ["pessoa"], "PROCURAR_AJUDA", "cnes", "oficial_bruto",
  "fonte_identificada", [],
  "DESTAQUE. Nem todo hospital tem soro. Numa picada na trilha, é isso que "
  "decide o desfecho."),
 ("raiva-morcego", "animal", "Morcego e raiva",
  ["permanente"], "municipio", ["pessoa", "animal"], "NAO_TOCAR", "prefeitura",
  "oficial_bruto", "fonte_identificada", [], None),
 ("leptospirose", "animal", "Leptospirose após alagamento",
  ["episodico"], "trecho", ["pessoa"], "NAO_TOCAR", "sinan", "oficial_bruto",
  "fonte_identificada", [], "Encadeado: só aparece onde houve alagamento."),
 ("fauna-rodovia", "animal", "Fauna em rodovia",
  ["permanente"], "trecho", ["pessoa", "animal"], "SABER_ANTES", "dermg",
  "oficial_bruto", "fonte_identificada", [], None),
 ("animal-marinho", "animal", "Animal marinho (tubarão, água-viva)",
  ["sazonal"], "trecho", ["pessoa"], "NAO_ENTRAR", "relato", "oficial_bruto",
  "nao_se_aplica", [],
  "NÃO EXISTE em Ouro Preto. Fica definido para quando o produto for para o "
  "litoral: a fonte lá é o CEMIT em Pernambuco e a Marinha. Serve de teste de "
  "que a taxonomia não é um esquema de uma cidade só."),
 # ---------------------------------------------------------------- urbano
 ("buraco-via", "urbano", "Buraco na via",
  ["cronico"], "ponto", ["pessoa"], "OLHAR_ONDE_PISA", "relato", "relatado",
  "depende_de_relato", [], None),
 ("piso-escorregadio", "urbano", "Piso escorregadio",
  ["episodico"], "trecho", ["pessoa"], "OLHAR_ONDE_PISA", "relato", "relatado",
  "depende_de_relato", [],
  "DESTAQUE. Pé de moleque molhado é a fratura clássica do turista em Ouro "
  "Preto. Encadeia com chuva."),
 ("calcada-escada", "urbano", "Calçada e escada sem corrimão",
  ["cronico"], "trecho", ["pessoa"], "OLHAR_ONDE_PISA", "relato", "relatado",
  "depende_de_relato", [], None),
 ("ladeira-ingreme", "urbano", "Ladeira íngreme",
  ["permanente"], "trecho", ["pessoa"], "SABER_ANTES", "mde", "medido",
  "calculavel", [], "Declividade calculada do modelo de elevação."),
 ("iluminacao", "urbano", "Iluminação apagada",
  ["cronico"], "trecho", ["pessoa"], "EVITAR_AGORA", "relato", "relatado",
  "depende_de_relato", [],
  "Troca 'bairro perigoso' por um fato verificável e consertável. Ver docs/33."),
 ("sinalizacao-rota-fuga", "urbano", "Falta de sinalização de rota de fuga",
  ["cronico"], "trecho", ["pessoa"], "SABER_ANTES", "prefeitura", "oficial_bruto",
  "em_mao", [],
  "O formulário oficial do PLANCON já pergunta: HÁ PLACAS DE SINALIZAÇÃO: "
  "ROTAS DE FUGA ( ) SIM ( ) NÃO. Ver docs/28."),
 ("travessia-curva-cega", "urbano", "Travessia perigosa e curva cega",
  ["permanente"], "ponto", ["pessoa"], "OLHAR_ONDE_PISA", "dermg", "oficial_bruto",
  "fonte_identificada", [], "MG-129 atravessa a ZAS da Doutor."),
 ("fio-poste-energia", "urbano", "Fio exposto, poste, queda de energia",
  ["episodico"], "ponto", ["pessoa"], "AFASTE_SE", "relato", "relatado",
  "depende_de_relato", [], None),
 ("esgoto-boca-de-lobo", "urbano", "Esgoto aberto, boca de lobo sem tampa",
  ["cronico"], "ponto", ["pessoa"], "NAO_TOCAR", "relato", "relatado",
  "depende_de_relato", [], None),
 ("obra-escavacao", "urbano", "Obra e escavação",
  ["episodico"], "ponto", ["pessoa"], "NAO_ENTRAR", "prefeitura", "oficial_bruto",
  "depende_de_relato", [], None),
]

CANDIDATAS = [
 {"id": "saude", "rotulo": "Saúde — arbovirose e surto",
  "porque": "O SINAN publica por município e semana. Dengue é real em Ouro Preto.",
  "falta": "verbo e grão"},
 {"id": "patrimonio", "rotulo": "Patrimônio — risco ao bem tombado",
  "porque": "É O risco de Ouro Preto. 29 bens materiais só na mancha da Doutor, "
            "mais o Núcleo Histórico de Bento Rodrigues e a Igreja de São Bento "
            "em ruínas. Alvo patrimonio, não pessoa.",
  "falta": "quem valida: IPHAN ou IEPHA"},
 {"id": "multidao", "rotulo": "Multidão — evento e aglomeração",
  "porque": "O carnaval de Ouro Preto são centenas de milhares de pessoas em "
            "ladeira de pedra. Comprador óbvio: a prefeitura, antes do carnaval.",
  "falta": "fonte de capacidade e de fluxo"},
 {"id": "transito", "rotulo": "Trânsito — acidente em rodovia",
  "porque": "MG-129 e BR-356 atravessam a ZAS.",
  "falta": "dado do DER-MG e da PRF"},
]

NAO_MOSTRA = [
 "Mapa de criminalidade em grão fino (rua, quadra ou bairro).",
 "Dado pessoal de morador: nome, CPF, composição familiar.",
 "O campo precisa_ajuda_locomocao em público.",
 "Rota com validada_por nulo apresentada como orientação oficial.",
 "Nível de emergência de barragem inventado ou inferido.",
 "Risco removido porque um cliente pagou.",
 "Previsão nossa (procedencia=inferido) vestida de alerta oficial.",
]

def main():
    saida = {
        "versao": VERSAO,
        "data": DATA,
        "leitura": "docs/33-taxonomia-de-riscos.md",
        "eixos": {
            "regime": {r: d for r, d in zip(REGIMES, [
                "segundos a minutos: toma a tela inteira",
                "horas a dias: faixa com validade, some quando vence",
                "semanas a meses: aviso de contexto na época",
                "não muda: camada de consulta no mapa",
                "meses a anos: ficha e número, para cobrar"])},
            "alcance": ALCANCES,
            "alvo": {
                "pessoa": "quem está lá",
                "patrimonio": "o bem tombado, a casa, a ponte",
                "ambiente": "o rio, a mata, a cavidade",
                "animal": "animal de produção e fauna",
                "_nota": "Mesmo eixo que a Resolução ANM 95/2022 usa para dividir "
                         "o PAEBM em cinco seções. Não inventamos esquema: "
                         "adotamos o que a norma já usa.",
            },
            "procedencia": {
                "oficial_validado": "documento oficial conferido pela Defesa Civil "
                                    "municipal — aparece normal",
                "oficial_bruto": "documento oficial que ninguém conferiu com o "
                                 "município — aparece COM TARJA",
                "medido": "medimos ou calculamos — aparece com o método declarado",
                "relatado": "morador ou visitante relatou — aparece COMO RELATO, "
                            "com data e contagem, nunca como fato",
                "inferido": "nosso modelo deduziu — só dentro do app, NUNCA "
                            "como alerta",
            },
            "verbo": VERBOS,
            "dado": {
                "em_mao": "já está no repositório",
                "calculavel": "dá para calcular com fonte que já temos",
                "fonte_identificada": "sabemos onde está, falta baixar",
                "depende_de_relato": "não existe fonte oficial aberta",
                "lacuna": "ninguém no país publica isso",
                "nao_se_aplica": "não existe neste município",
            },
        },
        "categorias": CATEGORIAS,
        "riscos": [],
        "categorias_candidatas": CANDIDATAS,
        "nunca_mostra": NAO_MOSTRA,
        "como_abrir_categoria": [
            "1. Fonte com nome e data: quem publica, quando atualiza, como se baixa.",
            "2. Verbo: cabe num dos dez? 'Tome cuidado' não é verbo, é ansiedade.",
            "3. Grão que o dado aguenta: desenhar mais fino que a fonte é mentir com mapa.",
            "4. Teste de dano: publicar machuca alguém? Se sim, vira camada de ajuda ou não entra.",
            "5. Quem valida: sem isso nasce oficial_bruto ou relatado, e a tarja vem junto.",
        ],
    }

    vistos = set()
    for r in RISCOS:
        (rid, cat, rot, reg, alc, alv, verbo, fonte, proc, dado, camadas,
         nota) = r[:12]
        aciona = r[12] if len(r) > 12 else []
        assert rid not in vistos, f"id repetido: {rid}"
        vistos.add(rid)
        assert cat in CATEGORIAS, f"{rid}: categoria {cat}"
        assert all(x in REGIMES for x in reg), f"{rid}: regime {reg}"
        assert alc in ALCANCES, f"{rid}: alcance {alc}"
        assert all(x in ALVOS for x in alv), f"{rid}: alvo {alv}"
        assert verbo in VERBOS, f"{rid}: verbo {verbo}"
        assert proc in PROCEDENCIAS, f"{rid}: procedencia {proc}"
        assert fonte in F, f"{rid}: fonte {fonte}"
        item = {
            "id": rid, "categoria": cat, "rotulo": rot,
            "regime": reg, "alcance": alc, "alvo": alv,
            "verbo": verbo, "acao": VERBOS[verbo],
            "fonte": F[fonte], "procedencia": proc,
            "validada_por": None,
            "dado": dado, "camadas": camadas,
            "sensivel": rid in ("dificuldade-locomocao",),
            "exibir_no_mapa": alc != "municipio" and rid not in (
                "roubo-furto", "violencia-contra-mulher", "dificuldade-locomocao",
                "golpe-ao-visitante"),
            "exibir_na_ficha": True,
        }
        if aciona:
            item["aciona"] = aciona
        if nota:
            item["nota"] = nota
        saida["riscos"].append(item)

    # toda referencia em `aciona` tem que existir
    for it in saida["riscos"]:
        for a in it.get("aciona", []):
            assert a in vistos, f"{it['id']} aciona risco inexistente: {a}"

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxonomia.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(saida, fh, ensure_ascii=False, indent=1)

    import collections
    c = collections.Counter(x["categoria"] for x in saida["riscos"])
    d = collections.Counter(x["dado"] for x in saida["riscos"])
    print(f"  taxonomia.json  {len(saida['riscos'])} riscos  "
          f"{os.path.getsize(p)/1024:.1f} KB")
    print("  por categoria:", dict(c))
    print("  por dado:     ", dict(d))
    print(f"  no mapa: {sum(1 for x in saida['riscos'] if x['exibir_no_mapa'])}  "
          f"só na ficha: {sum(1 for x in saida['riscos'] if not x['exibir_no_mapa'])}")

main()
