#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dados/moldes.py — as frases, nos três idiomas, uma vez.

Cada molde é uma linha por idioma. A afirmação guarda o molde e os valores;
a frase nasce aqui, na hora, no idioma pedido. É isto que faz pt-BR + en +
es custar três linhas em vez de três revisores.

AS REGRAS DE REDAÇÃO QUE ESTÃO CODIFICADAS AQUI
-----------------------------------------------
1. NUNCA a palavra "seguro" sobre um lugar. Nenhum molde a contém, em
   nenhum idioma. A frase diz o número e a fonte; quem conclui é o leitor.
   (docs/41, regra inegociável; vale também para "safe" e "seguro"/"a
   salvo" em espanhol.)

2. A margem nunca é "está acima da mancha". É "acima do terreno no ponto
   mais próximo que a simulação oficial alcançou" -- porque a simulação não
   declara teto de profundidade.

3. A zona de autossalvamento é explicada dentro da própria frase, sempre.
   O nome se lê ao contrário do que significa: em 09/12/2026 o próprio time
   leu "zona de autossalvamento" como "zona segura". Se nós erramos, o
   leitor erra. Então o molde carrega a explicação junto, sem exceção.

4. Rota não validada nunca aparece sem a frase que diz que não foi
   validada. É `exige_validacao` invertido: o molde JÁ contém a ressalva.

5. NENHUM artigo ou adjetivo com gênero ao lado de um encaixe, em pt e es.
   Medido no protótipo de 10/12/2026: "O {equipamento} mais próximo" com
   {equipamento}="farmácia" imprimiu "O farmácia mais próximo". Português e
   espanhol têm gênero; inglês não, então o erro só aparece em dois dos três
   idiomas e passa desapercebido por quem revisa o inglês. A concordância
   mora DENTRO do valor traduzível, que é a locução inteira ("a farmácia
   mais próxima"). sem_genero_junto_do_encaixe() recusa o contrário.
"""

# `exige_numero`   : sem número, a afirmação não é publicável.
# `exige_validacao`: sem validada_por, não é publicável (reservado para
#                    moldes que afirmam algo como oficial).
MOLDES = {
    # --------------------------------------------- barragem, nível 2 nacional
    # Estes três funcionam em QUALQUER município do Brasil, porque o SNISB é
    # cadastro nacional. São o que separa "mundial calculado" de "nacional
    # oficial" fora dos três municípios do piloto: não dizem até onde a água
    # chegaria -- isso exige o PAEBM, que é campo nosso --, dizem que a
    # estrutura existe, quantas são e o que o cadastro declara sobre elas.
    #
    # DANO POTENCIAL ALTO é a classificação oficial do que acontece SE
    # romper. NÃO é probabilidade de romper, que é a categoria de risco, e
    # confundir as duas é a maneira mais fácil de assustar alguém com um
    # dado que não diz aquilo. O molde diz "se romper" por extenso, sempre.
    "barragens_no_municipio": {
        "curto": {"pt": 'barragens de dano alto', "en": 'high-damage dams', "es": 'represas de daño alto'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "O cadastro nacional registra {numero} {unidade} em {lugar} "
              "classificadas como de dano potencial alto — a classificação "
              "oficial de que, se romperem, atingem gente ou patrimônio.",
        "en": "The national register lists {numero} {unidade} in {lugar} "
              "classified as high damage potential — the official rating "
              "for dams that would reach people or property if they failed.",
        "es": "El catastro nacional registra {numero} {unidade} en {lugar} "
              "clasificadas como de daño potencial alto — la clasificación "
              "oficial de que, si se rompen, alcanzan a gente o patrimonio.",
    },
    "barragens_sem_pae": {
        "curto": {"pt": 'sem plano declarado', "en": 'no plan declared', "es": 'sin plan declarado'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "Dessas, {numero} não têm plano de ação de emergência "
              "declarado no cadastro — o que não quer dizer que não exista, "
              "e sim que não foi declarado.",
        "en": "Of those, {numero} have no emergency action plan declared in "
              "the register — which does not mean none exists, only that "
              "none was declared.",
        "es": "De esas, {numero} no tienen plan de acción de emergencia "
              "declarado en el catastro — lo que no significa que no exista, "
              "sino que no fue declarado.",
    },
    "sem_barragem_no_municipio": {
        "curto": {"pt": 'nenhuma barragem de dano alto', "en": 'no high-damage dam', "es": 'ninguna represa de daño alto'},
        "categoria": "barragem",
        "pt": "O cadastro nacional não registra nenhuma barragem de dano "
              "potencial alto em {lugar}.",
        "en": "The national register lists no high-damage-potential dam in "
              "{lugar}.",
        "es": "El catastro nacional no registra ninguna represa de daño "
              "potencial alto en {lugar}.",
    },
    # ---------------------------------------------- socorro, nível 2 nacional
    # O CNES diz se a unidade é sempre aberta; não diz se há médico na hora.
    # O molde não promete atendimento, promete PORTA ABERTA -- e são coisas
    # diferentes para quem está decidindo onde chegar.
    "unidades_sus_no_municipio": {
        "curto": {"pt": 'unidades do SUS', "en": 'public-health units', "es": 'unidades públicas'},
        "categoria": "socorro", "exige_numero": True,
        "pt": "{lugar} tem {numero} {unidade} de saúde que atendem pelo "
              "SUS, no cadastro do Ministério da Saúde.",
        "en": "{lugar} has {numero} public-health {unidade} on the Health "
              "Ministry register.",
        "es": "{lugar} tiene {numero} {unidade} de salud de la red pública, "
              "en el catastro del Ministerio de Salud.",
    },
    "sem_unidade_sus_no_municipio": {
        "curto": {"pt": 'nenhuma unidade do SUS', "en": 'no public-health unit', "es": 'ninguna unidad pública'},
        "categoria": "socorro",
        "pt": "O cadastro do Ministério da Saúde não registra unidade "
              "atendendo pelo SUS em {lugar}.",
        "en": "The Health Ministry register lists no public-health facility "
              "in {lugar}.",
        "es": "El catastro del Ministerio de Salud no registra unidades de "
              "la red pública en {lugar}.",
    },
    "lacuna_unidade_sempre_aberta": {
        "categoria": "socorro", "lacuna": True,
        "pt": "Não sabemos quantas dessas unidades de {lugar} ficam abertas "
              "de madrugada: o cadastro só diz isso na ficha de cada uma, e "
              "a ficha é aberta quando o lugar entra no banco de verdade.",
        "en": "We do not know how many of these facilities in {lugar} stay "
              "open overnight: the register says so only on each one's own "
              "record, which we open when the place properly enters the "
              "database.",
        "es": "No sabemos cuántas de esas unidades de {lugar} abren de "
              "madrugada: el catastro lo dice solo en la ficha de cada una, "
              "y esa ficha se abre cuando el lugar entra de verdad en el "
              "banco.",
    },
    # ------------------------------------------------------------ barragem
    "fora_da_mancha": {
        "curto": {"pt": 'fora da mancha de {barragem}', "en": "outside {barragem}'s flood zone", "es": 'fuera de la mancha de {barragem}'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "{lugar} está a {numero} km fora da mancha de inundação "
              "oficial de {barragem}.",
        "en": "{lugar} is {numero} km outside the official flood zone of "
              "{barragem}.",
        "es": "{lugar} está a {numero} km fuera de la mancha de inundación "
              "oficial de {barragem}.",
    },
    "dentro_da_mancha": {
        "curto": {"pt": 'DENTRO da mancha de {barragem}', "en": "INSIDE {barragem}'s flood zone", "es": 'DENTRO de la mancha de {barragem}'},
        "categoria": "barragem",
        "pt": "{lugar} está DENTRO da mancha de inundação oficial de "
              "{barragem}.",
        "en": "{lugar} is INSIDE the official flood zone of {barragem}.",
        "es": "{lugar} está DENTRO de la mancha de inundación oficial de "
              "{barragem}.",
    },
    "dentro_da_zas": {
        "curto": {"pt": 'na zona de autossalvamento de {barragem}', "en": "in {barragem}'s self-rescue zone", "es": 'en la zona de autosalvamento de {barragem}'},
        "categoria": "barragem",
        "pt": "{lugar} está dentro da zona de autossalvamento de "
              "{barragem} — o trecho do vale onde a onda chega em até 30 "
              "minutos, antes de o socorro conseguir chegar.",
        "en": "{lugar} is inside the self-rescue zone of {barragem} — the "
              "stretch of valley the wave reaches within 30 minutes, "
              "before rescue teams can arrive.",
        "es": "{lugar} está dentro de la zona de autosalvamento de "
              "{barragem} — el tramo del valle al que la onda llega en "
              "hasta 30 minutos, antes de que pueda llegar el socorro.",
    },
    "margem_acima": {
        "curto": {"pt": 'acima do alcance da água', "en": "above the water's reach", "es": 'sobre el alcance del agua'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "O terreno em {lugar} está {numero} m acima do terreno no "
              "ponto mais próximo que a simulação oficial de {barragem} "
              "alcançou.",
        "en": "The ground at {lugar} is {numero} m above the ground at the "
              "nearest point the official {barragem} simulation reached.",
        "es": "El terreno en {lugar} está {numero} m por encima del "
              "terreno en el punto más cercano que alcanzó la simulación "
              "oficial de {barragem}.",
    },

    # ------------------------------------------------------------- terreno
    "altitude": {
        "curto": {"pt": 'de altitude', "en": 'above sea level', "es": 'de altitud'},
        "categoria": "terreno", "exige_numero": True,
        "pt": "{lugar} está a {numero} m de altitude.",
        "en": "{lugar} sits at {numero} m above sea level.",
        "es": "{lugar} está a {numero} m de altitud.",
    },
    "acima_do_vale": {
        "curto": {"pt": 'acima do fundo do vale', "en": 'above the valley floor', "es": 'sobre el fondo del valle'},
        "categoria": "terreno", "exige_numero": True,
        "pt": "O terreno em {lugar} está {numero} m acima do fundo de vale "
              "mais baixo num raio de 2 km.",
        "en": "The ground at {lugar} is {numero} m above the lowest valley "
              "floor within 2 km.",
        "es": "El terreno en {lugar} está {numero} m por encima del fondo "
              "de valle más bajo en un radio de 2 km.",
    },
    "inclinacao": {
        "curto": {"pt": 'de inclinação média', "en": 'average slope', "es": 'de pendiente media'},
        "categoria": "terreno", "exige_numero": True,
        "pt": "A inclinação média do terreno no entorno de {lugar} é de "
              "{numero} graus.",
        "en": "The average ground slope around {lugar} is {numero} degrees.",
        "es": "La pendiente media del terreno alrededor de {lugar} es de "
              "{numero} grados.",
    },

    # --------------------------------------------------------------- clima
    "chuva_prevista": {
        "curto": {"pt": 'de chuva prevista', "en": 'of rain forecast', "es": 'de lluvia prevista'},
        "categoria": "clima", "exige_numero": True,
        "pt": "A previsão soma {numero} mm de chuva em {lugar} nos "
              "próximos {dias} dias.",
        "en": "The forecast adds up to {numero} mm of rain at {lugar} over "
              "the next {dias} days.",
        "es": "El pronóstico suma {numero} mm de lluvia en {lugar} en los "
              "próximos {dias} días.",
    },

    # --------------------------------------------------------------- sismo
    "sismos_proximos": {
        "curto": {"pt": 'sismos em 100 km desde 1975', "en": 'quakes within 100 km since 1975', "es": 'sismos en 100 km desde 1975'},
        "categoria": "sismo", "exige_numero": True,
        "pt": "O catálogo do USGS registra {numero} sismos de magnitude "
              "{magnitude} ou mais num raio de {raio} km de {lugar} desde "
              "{desde}.",
        "en": "The USGS catalogue records {numero} earthquakes of magnitude "
              "{magnitude} or above within {raio} km of {lugar} since "
              "{desde}.",
        "es": "El catálogo del USGS registra {numero} sismos de magnitud "
              "{magnitude} o más en un radio de {raio} km de {lugar} desde "
              "{desde}.",
    },
    "sismo_maior": {
        "curto": {"pt": 'o maior, em {quando}', "en": 'the largest, in {quando}', "es": 'el mayor, en {quando}'},
        # `neutros`: encaixes que recebem número, e portanto não têm gênero.
        # Sem essa declaração o teste da regra 5 acusa "a {distancia} km",
        # onde o "a" é preposição e não artigo. A saída não é afrouxar a
        # regex -- é o molde dizer o que é número.
        "categoria": "sismo", "exige_numero": True,
        "neutros": ("distancia",),
        "pt": "O maior deles foi de magnitude {numero}, em {quando}, a "
              "{distancia} km.",
        "en": "The largest was magnitude {numero}, in {quando}, {distancia} "
              "km away.",
        "es": "El mayor fue de magnitud {numero}, en {quando}, a "
              "{distancia} km.",
    },

    # ------------------------------------------------------------- socorro
    # ATENÇÃO, regra 5: o molde não pode ter artigo nem adjetivo com gênero
    # ao lado do encaixe. A primeira versão era "O {equipamento} mais
    # próximo", e com {equipamento}="farmácia" saiu "O farmácia mais
    # próximo". O artigo e a concordância moram DENTRO do valor traduzível,
    # que por isso é a locução inteira. sem_genero_junto_do_encaixe() testa.
    "equipamento_mais_proximo": {
        "curto": {"pt": 'até {equipamento}', "en": 'to {equipamento}', "es": 'hasta {equipamento}'},
        "categoria": "socorro", "exige_numero": True,
        # "mapeado" estava DEPOIS do encaixe e não concordava com nada:
        # com {equipamento}="a farmácia mais próxima" saía "a farmácia mais
        # próxima mapeado". A regra 5 proibia gênero ANTES do encaixe; este
        # era o outro lado. A ressalva do mapa continua -- ausência no mapa
        # não é ausência no mundo --, mas agora como locução sobre o mapa, que
        # não concorda com substantivo nenhum.
        "pt": "Distância até {equipamento}, segundo o mapa: {numero} km.",
        "en": "Distance to {equipamento}, according to the map: {numero} km.",
        "es": "Distancia hasta {equipamento}, según el mapa: {numero} km.",
    },
    # Ausência no mapa não é ausência no mundo, e o molde diz "mapeado" por
    # isso. Mesmo assim é informação útil de verdade para quem viaja: num
    # distrito pequeno a farmácia mais perto pode estar a uma hora de carro.
    "sem_equipamento_mapeado": {
        "curto": {"pt": 'nada mapeado perto', "en": 'nothing mapped nearby', "es": 'nada mapeado cerca'},
        "categoria": "socorro",
        "pt": "Não há hospital, farmácia nem posto de polícia mapeado num "
              "raio de {raio} km de {lugar}.",
        "en": "No hospital, pharmacy or police station is mapped within "
              "{raio} km of {lugar}.",
        "es": "No hay hospital, farmacia ni puesto de policía mapeado en un "
              "radio de {raio} km de {lugar}.",
        "neutros": ("raio",),
    },
    # Gêmeo do equipamento em metro. Mesma razão da sirene: "0 km" é número
    # certo e frase errada -- a farmácia a 30 m de distância aparecia como
    # "0 km", que lê como "aqui dentro".
    "equipamento_mais_proximo_m": {
        "curto": {"pt": 'até {equipamento}', "en": 'to {equipamento}', "es": 'hasta {equipamento}'},
        "categoria": "socorro", "exige_numero": True,
        "pt": "Distância até {equipamento}, segundo o mapa: {numero} m.",
        "en": "Distance to {equipamento}, according to the map: {numero} m.",
        "es": "Distancia hasta {equipamento}, según el mapa: {numero} m.",
    },
    "sirene_mais_proxima_km": {
        "curto": {"pt": 'até a sirene mais próxima', "en": 'to the nearest siren', "es": 'hasta la sirena más cercana'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "A sirene mais próxima está a {numero} km de {lugar}.",
        "en": "The nearest siren is {numero} km from {lugar}.",
        "es": "La sirena más cercana está a {numero} km de {lugar}.",
    },
    "sirene_mais_proxima": {
        "curto": {"pt": 'até a sirene mais próxima', "en": 'to the nearest siren', "es": 'hasta la sirena más cercana'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "A sirene mais próxima está a {numero} m de {lugar}.",
        "en": "The nearest siren is {numero} m from {lugar}.",
        "es": "La sirena más cercana está a {numero} m de {lugar}.",
    },
    "ponto_de_encontro": {
        "curto": {"pt": 'até o ponto de encontro', "en": 'to the meeting point', "es": 'hasta el punto de encuentro'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "O ponto de encontro do plano oficial mais próximo está a "
              "{numero} km de {lugar}.",
        "en": "The nearest meeting point in the official plan is {numero} "
              "km from {lugar}.",
        "es": "El punto de encuentro del plan oficial más cercano está a "
              "{numero} km de {lugar}.",
    },
    "rotas_nao_validadas": {
        "curto": {"pt": 'rotas no plano, nenhuma validada por nós', "en": 'routes in the plan, none validated by us', "es": 'rutas en el plan, ninguna validada por nosotros'},
        "categoria": "barragem", "exige_numero": True,
        "pt": "Há {numero} rotas de fuga publicadas no plano oficial num "
              "raio de {raio} km de {lugar}. Nenhuma foi validada em campo "
              "por nós, então não as apresentamos como oficiais.",
        "en": "There are {numero} escape routes published in the official "
              "plan within {raio} km of {lugar}. None has been validated "
              "on the ground by us, so we do not present them as official.",
        "es": "Hay {numero} rutas de fuga publicadas en el plan oficial en "
              "un radio de {raio} km de {lugar}. Ninguna fue validada en "
              "campo por nosotros, así que no las presentamos como "
              "oficiales.",
    },

    # -------------------------------------------------------------- lacunas
    # Publicar a pergunta, nunca o boato. É daqui que sai a caixa de
    # contribuição: o usuário ENVIA informação nova, não edita o que existe.
    # ===== animal peçonhento, e a resposta que não é "o hospital mais perto"
    "acidentes_peconhentos": {
        "curto": {"pt": 'acidentes notificados', "en": 'reported cases', "es": 'accidentes notificados'},
        "categoria": "animal_peconhento", "exige_numero": True,
        "pt": "{lugar} notificou {numero} acidentes com animais peçonhentos "
              "em {ano}.",
        "en": "{lugar} reported {numero} venomous-animal accidents in {ano}.",
        "es": "{lugar} notificó {numero} accidentes con animales ponzoñosos "
              "en {ano}.",
    },
    # O molde de RESPOSTA. Ele nomeia a unidade porque é disso que o leitor
    # precisa -- "o hospital mais próximo" é a pergunta errada quando a mais
    # próxima pode não ter soro.
    "unidade_com_soro": {
        "curto": {"pt": 'até a unidade com soro', "en": 'to the antivenom unit', "es": 'hasta la unidad con suero'},
        "categoria": "animal_peconhento", "exige_numero": True,
        "pt": "A unidade de saúde com soro antiofídico mais perto de {lugar} "
              "é {unidade}, a {numero} km.",
        "en": "The nearest health unit stocking antivenom to {lugar} is "
              "{unidade}, {numero} km away.",
        "es": "La unidad de salud con suero antiofídico más cerca de {lugar} "
              "es {unidade}, a {numero} km.",
    },
    "lacuna_animal_peconhento": {
        "categoria": "animal_peconhento", "exige_numero": False,
        "lacuna": True,
        "pt": "Não sabemos quantos acidentes com animais peçonhentos são "
              "notificados em {lugar}. Se você souber, conte para nós.",
        "en": "We do not know how many venomous-animal accidents are "
              "reported in {lugar}. If you know, tell us.",
        "es": "No sabemos cuántos accidentes con animales ponzoñosos se "
              "notifican en {lugar}. Si lo sabe, cuéntenos.",
    },
    # A lacuna da RESPOSTA, e ela diz em voz alta por que a pergunta óbvia
    # está errada. Enquanto não soubermos, é isto que vai para a tela.
    "lacuna_unidade_soro": {
        "categoria": "animal_peconhento", "exige_numero": False,
        "lacuna": True,
        "pt": "Não sabemos qual unidade de saúde perto de {lugar} tem soro "
              "antiofídico — e a mais próxima nem sempre tem. Se você "
              "souber, conte para nós.",
        "en": "We do not know which health unit near {lugar} stocks "
              "antivenom — and the nearest one does not always. If you know, "
              "tell us.",
        "es": "No sabemos qué unidad de salud cerca de {lugar} tiene suero "
              "antiofídico — y la más cercana no siempre lo tiene. Si lo "
              "sabe, cuéntenos.",
    },
    # ===== a resposta que atravessa quase todas as categorias
    # Categoria `socorro` de propósito: o telefone é infraestrutura de
    # resposta, não risco -- é o lado de lá da conta, como diz NAO_E_RISCO.
    # Por isso RESPOSTA["deslizamento"] e RESPOSTA["clima"] apontam para ele
    # mesmo ele não sendo da categoria delas.
    # A captação de 10/12/2026 derrubou a primeira versão deste molde, que
    # era "O número de emergência em {lugar} é {telefone}". NÃO EXISTE um
    # número por país: o Japão tem 119 e 110, o Peru tem cinco, o Brasil tem
    # pelo menos quatro. Uma frase que tenta falar de dois números não é
    # verificável. Então é uma afirmação POR SERVIÇO, e o serviço entra como
    # locução traduzível com o próprio artigo.
    "telefone_emergencia": {
        "curto": {"pt": '{servico}', "en": '{servico}', "es": '{servico}'},
        "categoria": "socorro", "exige_numero": False,
        "pt": "Em {lugar}, o número para {servico} é {telefone}.",
        "en": "In {lugar}, the number for {servico} is {telefone}.",
        "es": "En {lugar}, el número para {servico} es {telefone}.",
    },
    "lacuna_telefone_emergencia": {
        "categoria": "socorro", "exige_numero": False, "lacuna": True,
        "pt": "Não sabemos qual é o número de emergência em {lugar}. Se "
              "você souber, conte para nós.",
        "en": "We do not know the emergency number in {lugar}. If you know, "
              "tell us.",
        "es": "No sabemos cuál es el número de emergencia en {lugar}. Si lo "
              "sabe, cuéntenos.",
    },
    # ===== encosta
    "lacuna_deslizamento": {
        "categoria": "deslizamento", "exige_numero": False, "lacuna": True,
        "pt": "Não sabemos se há setor de risco de deslizamento mapeado em "
              "{lugar}. Se você souber, conte para nós.",
        "en": "We do not know whether any mapped landslide risk sector "
              "exists in {lugar}. If you know, tell us.",
        "es": "No sabemos si hay sector de riesgo de deslizamiento mapeado "
              "en {lugar}. Si lo sabe, cuéntenos.",
    },
    # ===== clima: a lacuna carrega a armadilha na própria frase
    "lacuna_aviso_oficial": {
        "categoria": "clima", "exige_numero": False, "lacuna": True,
        "pt": "Não sabemos se há aviso meteorológico oficial vigente para "
              "{lugar} — previsão em milímetros não é aviso. Se você "
              "souber, conte para nós.",
        "en": "We do not know whether an official weather warning is in "
              "force for {lugar} — a forecast in millimetres is not a "
              "warning. If you know, tell us.",
        "es": "No sabemos si hay aviso meteorológico oficial vigente para "
              "{lugar} — un pronóstico en milímetros no es un aviso. Si lo "
              "sabe, cuéntenos.",
    },
    # ===== silêncio explicado: categorias para as quais não temos resposta
    "nao_respondemos_sismo": {
        "categoria": "sismo", "exige_numero": False,
        "pt": "Não temos resposta a oferecer para sismo: o catálogo diz o que "
              "já aconteceu, não o que fazer. Quem orienta é a defesa civil "
              "local.",
        "en": "We have no response to offer for earthquakes: the catalogue "
              "says what has happened, not what to do. Local civil defence "
              "is who advises.",
        "es": "No tenemos respuesta que ofrecer para sismos: el catálogo dice "
              "lo que ya pasó, no qué hacer. Quien orienta es la defensa "
              "civil local.",
    },
    "nao_respondemos_doenca": {
        "categoria": "doenca", "exige_numero": False,
        "pt": "Doença de contato com água ou solo não tem resposta de "
              "emergência: tem prevenção, e quem orienta é a vigilância em "
              "saúde do município.",
        "en": "Water- or soil-contact disease has no emergency response: it "
              "has prevention, and the municipal health surveillance service "
              "is who advises.",
        "es": "La enfermedad por contacto con agua o suelo no tiene "
              "respuesta de emergencia: tiene prevención, y quien orienta es "
              "la vigilancia en salud del municipio.",
    },
    "nao_respondemos_transito": {
        "categoria": "transito", "exige_numero": False,
        "pt": "Não temos resposta a oferecer para risco de estrada: o que "
              "responde é o trecho e a alternativa, e não temos nenhum dos "
              "dois.",
        "en": "We have no response to offer for road risk: what answers it "
              "is the stretch and the alternative, and we have neither.",
        "es": "No tenemos respuesta que ofrecer para el riesgo de carretera: "
              "lo que responde es el tramo y la alternativa, y no tenemos "
              "ninguno de los dos.",
    },
    "lacuna_doenca": {
        "categoria": "doenca", "lacuna": True,
        "pt": "Não sabemos quais doenças de contato com água ou solo são "
              "registradas em {lugar}. Se você souber, conte para nós.",
        "en": "We do not know which water- or soil-contact diseases are "
              "recorded at {lugar}. If you know, tell us.",
        "es": "No sabemos qué enfermedades de contacto con agua o suelo se "
              "registran en {lugar}. Si lo sabe, cuéntenos.",
    },
    "lacuna_transito": {
        "categoria": "transito", "lacuna": True,
        "pt": "Não temos dado de acidente de estrada no acesso a {lugar}. "
              "Se você conhece o trecho, conte para nós.",
        "en": "We have no road-accident data for the approach to {lugar}. "
              "If you know the road, tell us.",
        "es": "No tenemos datos de accidentes de carretera en el acceso a "
              "{lugar}. Si conoce el tramo, cuéntenos.",
    },
    "lacuna_conselho_local": {
        "categoria": "socorro", "lacuna": True,
        "pt": "Não temos conselho de quem mora em {lugar} — o que um "
              "visitante deveria saber e não está em nenhum documento "
              "oficial. Se você é de lá, conte para nós.",
        "en": "We have no advice from people who live at {lugar} — what a "
              "visitor should know that is in no official document. If you "
              "are from there, tell us.",
        "es": "No tenemos consejos de quien vive en {lugar} — lo que un "
              "visitante debería saber y no está en ningún documento "
              "oficial. Si usted es de allí, cuéntenos.",
    },
    # A primeira versão dizia "Fora do Brasil ainda não lemos esse dado",
    # porque foi escrita olhando só para Kyoto. Em Capitólio ela imprimia
    # DUAS frases falsas: o SNISB registra PAE para as estruturas de Furnas,
    # e Capitólio fica no Brasil. A razão de não termos o dado é nossa e
    # varia; o que o leitor precisa saber é o que falta, não por quê. O
    # motivo vai na `nota` do registro, que não vai para a tela.
    "lacuna_barragem": {
        "categoria": "barragem", "lacuna": True,
        "pt": "Não sabemos se há barragem com plano de emergência a "
              "montante de {lugar}, nem até onde a água chegaria. Se você "
              "souber, conte para nós.",
        "en": "We do not know whether there is a dam with an emergency plan "
              "upstream of {lugar}, nor how far the water would reach. If "
              "you know, tell us.",
        "es": "No sabemos si hay una represa con plan de emergencia aguas "
              "arriba de {lugar}, ni hasta dónde llegaría el agua. Si lo "
              "sabe, cuéntenos.",
    },
}

IDIOMAS = ("pt", "en", "es")

# pt e es escrevem decimal com vírgula; en com ponto. Milhar fica de fora de
# propósito: nenhum número do relatório passa de mil, e separador de milhar
# em três idiomas é três convenções a mais para errar.
_VIRGULA = ("pt", "es")


def fmt_numero(v, idioma, casas=None):
    """Até duas casas, sem zero à direita. A precisão vem do VALOR, não de um
    parâmetro: 9.85 sai "9,85", 2.3 sai "2,3" e 711 sai "711". Arredondar no
    formatador escondia a segunda casa de uma distância que a gente mediu com
    duas -- e a segunda casa é a diferença entre 9,8 km e 9,85 km numa frase
    que alguém vai conferir."""
    if v is None:
        return None
    if casas is not None:
        s = f"{v:.{casas}f}"
    elif isinstance(v, int) or float(v) == int(v):
        s = str(int(v))
    else:
        s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") if idioma in _VIRGULA else s


def texto(a, idioma="pt", casas=None):
    """A frase da afirmação, no idioma pedido. Erra alto se o molde não tem
    o idioma: molde sem tradução é defeito nosso, não dado faltando."""
    m = MOLDES.get(a["molde"])
    if not m:
        raise KeyError(f"molde inexistente: {a['molde']}")
    if idioma not in m:
        raise KeyError(f"molde {a['molde']} não tem o idioma {idioma}")
    vals = dict(a.get("valores") or {})
    if a.get("numero") is not None:
        vals["numero"] = fmt_numero(a["numero"], idioma, casas)
    for k, v in list(vals.items()):
        # Um valor pode ser traduzível ele mesmo -- "hospital/farmácia" não é
        # número nem nome próprio. Então um dicionário com as chaves dos três
        # idiomas é resolvido aqui, e não vira dois moldes por equipamento.
        if isinstance(v, dict) and all(i in v for i in IDIOMAS):
            vals[k] = v[idioma]
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            vals[k] = fmt_numero(v, idioma)
    return m[idioma].format(**vals)


def sem_a_palavra_proibida():
    """Autoteste da regra 1: nenhum molde pode conter a palavra que o
    projeto proibiu, em nenhum dos três idiomas. Devolve a lista de
    violações -- vazia é o certo."""
    import re
    proibidas = re.compile(
        r"\b(seguro|segura|seguros|seguras|safe|safety|a salvo)\b", re.I)
    ruins = []
    for nome, m in MOLDES.items():
        for idi in IDIOMAS:
            if idi in m and proibidas.search(m[idi]):
                ruins.append((nome, idi, m[idi]))
    return ruins


# Artigos e preposições com gênero que não podem encostar num encaixe.
_GENERO = r"(?:o|a|os|as|do|da|dos|das|no|na|um|uma|ao|à|" \
          r"el|la|los|las|del|al|un|una)"


# Palavras que variam com gênero e que, por isso, não podem ficar coladas a um
# encaixe cujo valor traz o próprio artigo. Lista, não gramática: cresce quando
# um molde novo usar uma palavra assim. Vale para pt e es.
_CONCORDA = (
    "mapeado", "mapeada", "mapeados", "mapeadas",
    "próximo", "próxima", "proximo", "proxima",
    "cercano", "cercana", "cercanos", "cercanas",
    "localizado", "localizada", "situado", "situada",
    "encontrado", "encontrada", "registrado", "registrada",
    "registado", "registada", "previsto", "prevista",
    "medido", "medida", "validado", "validada",
    "aberto", "aberta", "fechado", "fechada",
)


def sem_genero_junto_do_encaixe():
    """Autoteste da regra 5. Devolve a lista de (molde, idioma, trecho) em que
    um artigo com gênero aparece imediatamente antes de um encaixe, em pt ou
    es. Vazia é o certo.

    Cobre os dois lados do encaixe. A primeira versão só cobria o de antes, e
    dizia na própria documentação que o de depois "não tem regex, tem
    leitura" -- e foi exatamente ali que o defeito seguinte caiu, em
    "{equipamento} mapeado". Então o de depois virou LISTA: não é analisador
    gramatical, é o conjunto das palavras com gênero que os nossos moldes de
    fato usam. Palavra nova com gênero entra aqui quando for escrita."""
    import re
    padrao = re.compile(r"(?:^|[.!?:;]\s|\s)" + _GENERO + r"\s+\{(\w+)\}",
                        re.I)
    depois = re.compile(r"\{(\w+)\}\s+(" + "|".join(_CONCORDA) + r")\b",
                        re.I)
    ruins = []
    for nome, m in MOLDES.items():
        neutros = ("numero", "lugar") + tuple(m.get("neutros") or ())
        for idi in ("pt", "es"):
            if idi not in m:
                continue
            for achado in padrao.finditer(m[idi]):
                # {numero} e {lugar} são sempre neutros: número não tem
                # gênero e lugar entra como nome próprio. Os demais encaixes
                # numéricos o molde declara em `neutros`.
                if achado.group(1) in neutros:
                    continue
                ruins.append((nome, idi, achado.group(0).strip()))
            for achado in depois.finditer(m[idi]):
                if achado.group(1) in neutros:
                    continue
                ruins.append((nome, idi, achado.group(0).strip()))
    return ruins


if __name__ == "__main__":
    ruins = sem_a_palavra_proibida()
    print(f"moldes: {len(MOLDES)}  idiomas: {len(IDIOMAS)}")
    print("palavra proibida em molde:",
          "nenhuma" if not ruins else ruins)
    g = sem_genero_junto_do_encaixe()
    print("artigo com gênero junto do encaixe:",
          "nenhum" if not g else g)
