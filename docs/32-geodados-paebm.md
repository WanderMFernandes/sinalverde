# 32 — A geometria oficial do risco: o que os KMZ dos PAEBM entregam

**Data:** 06/12/2026
**Para:** decisão de produto antes da apresentação de terça (08/12) ao Fábio
**Depende de:** [27 — Os PAEBM são públicos](27-paebm-publico.md) · [29 — PAEBM Vale (Mutuca)](29-paebm-vale-mutuca.md) · [30 — Barragens de Ouro Preto e Mariana](30-barragens-ouro-preto.md)

---

## O que mudou

Em 27 provamos que o PAEBM é público. Em 29 lemos um deles em PDF. Agora encontramos
a camada que estava faltando: **os PAEBM da Vale publicam, junto com o PDF, os arquivos
KMZ do Google Earth com a geometria completa** — mancha de inundação, ZAS, ZSS, classes
de risco hidrodinâmico, pontos de encontro com coordenada, **rotas de fuga como linha**,
sirenes, inventário de edificações e isolinhas de tempo de chegada.

Não é dado derivado. Não é estimativa nossa. É o arquivo que o engenheiro usou para
desenhar o mapa impresso, com a etiqueta *CLASSIFICAÇÃO DA INFORMAÇÃO: PÚBLICA* no
próprio documento.

Isso resolve de uma vez o item mais difícil do plano de terça: *"achar os pontos de
encontro dos manuais de segurança das barragens e criar umas espécies de rotas, de x
local até y encontro"*. As rotas existem, são oficiais, e agora estão em
`dados/mapa/rotas-fuga.geojson`.

---

## Como pegamos sem estourar o disco

O portal `vale.com/esg/paebm` serve **83 arquivos ZIP**, um por barragem ou complexo.
Os que interessam para Ouro Preto e Mariana pesam de 272 MB a 2,4 GB. Baixar os quatro
daria 6,0 GB — mais do que a sessão aguenta, e 99% seriam mapas em PDF de 50 MB cada
que não vamos usar.

O Azure Blob aceita `Range`. Então:

1. `dados/scripts/zipdir.py` lê os últimos 64 KB do arquivo remoto, acha o
   *End of Central Directory* e imprime o índice do ZIP — nome, offset e tamanho de
   cada item — **sem baixar o ZIP**.
2. `dados/scripts/zipget.py` busca só o intervalo de bytes de um item.
3. Todos os itens que queríamos estão guardados **sem compressão** (`method 0`).
   O intervalo de bytes já é o PDF ou o KMZ, pronto para abrir.

**6,0 GB viraram 60 MB de download.** O índice completo das quatro barragens, com
offsets, está em `dados/mapa/_fontes.json` — dá para reproduzir byte a byte.

---

## O que entrou no repositório

`dados/mapa/`, gerado por `dados/consolida_paebm.py`:

| Camada | Feições | O que é |
|---|---:|---|
| `mancha-inundacao.geojson` | 10 | Extensão modelada da lama, por barragem |
| `zas.geojson` | 8 | Zona de Autossalvamento |
| `zss.geojson` | 260 | Zona de Segurança Secundária (um polígono por trecho de município) |
| `risco-hidrodinamico.json` | 6 grades | Classes H1–H6 em grade de 20 m (ver abaixo) |
| `pontos-encontro.geojson` | 95 | Ponto de encontro oficial, com referência de rua e população esperada |
| `rotas-fuga.geojson` | 606 | **Rota de fuga oficial, como linha** |
| `sirenes.geojson` | 70 | Sirene com coordenada |
| `pontos-referencia.geojson` | 165 | Onde a modelagem calcula tempo, profundidade e velocidade |
| `estruturas-zas.geojson` | 612 | Inventário de edificações na ZAS, com status de ocupação |
| `localidades.geojson` | 35 | Localidade atingida |
| `pontos-sensiveis.geojson` | 37 | Escola, posto, prefeitura, ETA na ZSS |
| `publico-flutuante.geojson` | 5 | Local de público flutuante declarado |
| `barramentos.geojson` | 12 | O barramento |
| `municipios-atingidos.json` | 27 | Municípios citados nos PAEBM do escopo |
| `anm-boletins.json` | 6 edições | Série mensal de nível de emergência (ANM) |
| `anm-estabilidade.json` | 6 + 4 | Situação de DCE/DCO por barragem (ANM) |
| `perigo-deslizamento-ouro-preto.geojson` | 429 | Setores de perigo de deslizamento (SGB-CPRM) |

### Por que a camada de risco deixou de ser GeoJSON

A versão GeoJSON tinha 43.805 polígonos. Simplificada para caber na página, virou
1.927 — **96 % descartados, sem um aviso**. O mapa mudava de forma invisível, e mudava
na direção errada (ver a correção de número mais abaixo).

Trocamos por uma **grade com run-length encoding**, célula de 20 m, regra "a classe mais
severa ganha a célula". A grade é construída sobre a geometria bruta, por varredura de
linha com regra par-ímpar, o que trata os buracos dos polígonos dissolvidos.
Resultado: **109 KB para as seis barragens**, sem descartar nada.

Erra para o lado do perigo, de propósito: a mancha da Doutor dá 7,30 km² na grade contra
6,381 km² na geometria bruta, porque qualquer encosto na célula pinta a célula inteira.

As quatro barragens: **Doutor** e **Timbopeba** (mina Timbopeba, Ouro Preto),
**Forquilha I, II, III, IV, Grupo e Dique de Pedra** (mina Fábrica, Ouro Preto e
Itabirito), **Xingu** (mina Alegria, Mariana).

### Números medidos nos polígonos

| Barragem | Mancha | ZAS | ZSS | Rotas | Pontos de encontro | Sirenes |
|---|---:|---:|---:|---:|---:|---:|
| Doutor | 72,91 km² | 6,53 km² | 66,48 km² | 39,6 km | 27 | 16 |
| Timbopeba | 27,69 km² | 5,52 km² | 22,17 km² | 32,0 km | 3 únicos | 16 |
| Forquilhas | 10,15 km² | 10,15 km² | — | 61,8 km | 42 | 23 |
| Xingu | 0,47 km² | 0,47 km² | — | 6,6 km | 3 | 2 |

A mancha do Doutor desce o rio Gualaxo do Norte e o rio Doce até **Belo Oriente e
Ipatinga** — 25 municípios, ~250 km. Serve exatamente para a tela de Minas Gerais.

---

## As três descobertas que mudam o produto

### 1. A ZAS de Ouro Preto já está evacuada

O inventário de edificações do Doutor tem 564 registros dentro da ZAS. O status:

| Status da edificação | Qtd |
|---|---:|
| EVACUADA | 494 |
| NÃO ENTREVISTADA (DESOCUPADO) | 48 |
| INTERDITADA PELA DEFESA CIVIL | 20 |
| **ENTREVISTADA E OCUPADA (PROCESSO JUDICIAL)** | **1** |

No Timbopeba, 190 de 221 evacuadas. Nas Forquilhas, 16 evacuadas e 15 desativadas de 34,
com **duas ainda ocupadas**.

Ou seja: a ZAS — o lugar onde a pessoa tem 30 minutos e tem que se salvar sozinha — **em
Ouro Preto já foi esvaziada pela mineradora**. Uma casa resiste, em processo judicial.

Isso derruba a premissa que estávamos carregando desde o começo: *"o morador da ZAS não
sabe o que fazer"*. Em Ouro Preto, o morador da ZAS não mora mais lá.

**O que não foi esvaziado:** a ZSS (66 km² só do Doutor, com escola, posto de saúde e
prefeitura de Barra Longa dentro) e, sobretudo, quem passa.

### 2. O plano é majoritariamente para empregado, não para o público

Dos 75 pontos de encontro das quatro barragens, o próprio documento classifica
cada um em `Zoneamento: Interno` ou `Externo`, e o código carrega isso:
`OUPPE003` é externo, `OUPPEI004` é interno.

| | Pontos |
|---|---:|
| **PEI — interno**, dentro da mina | **61** |
| **PE — externo**, para a população | **14** |

E dos 14 externos, 4 são de planos de acesso de terceiros (16 pontos no total citam o
*plano de acesso MRS*, a ferrovia). Os pontos externos de verdade em Antônio Pereira,
com população declarada, são:

| Código | População esperada | Onde |
|---|---:|---|
| OUPPE003 | 30 | Parte superior da Praça principal, Vila Residencial Antônio Pereira |
| OUPPE001 | 12 | Em frente à Escola Estadual Professora Daura de Carvalho Neto |
| OUPPE005 | 20 | Recuo à direita na MG-129, próximo ao km 126 |
| OUPPE006 | 30 | Acesso à direita na MG-129, próximo ao km 122 |
| OUPPE007 | 35* | Recuo à direita na MG-129, próximo ao km 125 |
| OUPPE008 | 30 | Descampado no acesso entre a MG-129 e a **Cachoeira do Pinguela** |
| OUPPE009 | 30 | Descampado próximo à sirene TIMB-S03 |

Soma: cerca de 190 pessoas previstas em sete pontos. Os pontos internos, somados,
preveem mais gente que isso.

Não é crítica ao plano: é consequência de a ZAS estar evacuada. O plano está
dimensionado para quem sobrou — o trabalhador da descaracterização.

### 3. O público flutuante inteiro de Ouro Preto é um ponto

A camada `Público flutuante` dos PAEBM do Doutor e do Timbopeba tem **um lugar**:

> **Cachoeira do Pinguela** — Trilha cachoeira do Pinguela, Vila Samarco, Ouro Preto
> −20,277464 / −43,467415

Dentro da ZAS. Dentro da classe H6. Com um ponto de encontro próprio (OUPPE008,
30 pessoas) e sirene a 500 m.

Ouro Preto recebe mais de um milhão de visitantes por ano e é Patrimônio Mundial.
No conjunto da geometria oficial das barragens do município, o visitante aparece
uma vez, como uma trilha de cachoeira com capacidade estimada de 30 pessoas.

**É aqui que o Sinal Verde entra.** Não para substituir o plano da mineradora — ele
existe, é detalhado e a ZAS foi evacuada. Para cobrir quem o plano não tem como
alcançar: quem não mora lá, não trabalha lá, não recebeu treinamento, não sabe o que
a sirene significa e vai estar na trilha no sábado.

Turismo e segurança não são dois produtos. São o mesmo buraco.

---

## O mapa de risco oficial tem seis cores. Quantas usa depende da barragem

As classes H1–H6 do risco hidrodinâmico (profundidade × velocidade) vêm separadas no
KMZ, com rampa de cor azul → verde → amarelo → laranja. H6 é a mais severa: *todos os
tipos de edifícios considerados vulneráveis a falhas*. A legenda oficial, em português,
está transcrita em `dados/riscos/classes-risco-hidrodinamico.json`.

Área de cada classe, em km², medida na grade de 20 m (`dados/mapa/risco-hidrodinamico.json`):

| Barragem | H1 | H2 | H3 | H4 | H5 | **H6** | total | **H6 / total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Doutor | 0,028 | 0,023 | 0,025 | 0,064 | 0,374 | **5,867** | 6,381 | **91,9 %** |
| Timbopeba | 0,043 | 0,012 | 0,052 | 0,073 | 0,334 | **4,923** | 5,437 | **90,5 %** |
| Xingu | 0,004 | 0,004 | 0,015 | 0,015 | 0,044 | **0,377** | 0,460 | **81,9 %** |
| Forquilhas | 0,211 | 0,123 | 0,215 | 0,172 | 1,072 | **7,950** | 9,743 | **81,6 %** |
| Dicão Leste (maciço) | 0,130 | 0,094 | 0,216 | 0,186 | 0,319 | **0,123** | 1,068 | **11,5 %** |
| Dicão Leste (dique de sela) | 0,018 | 0,013 | 0,047 | 0,043 | 0,149 | **0,029** | 0,298 | **9,7 %** |

### Correção de um número que publicamos errado

A primeira versão deste documento dizia 98,2 % / 96,5 % / 88,1 % para Doutor, Timbopeba
e Xingu. Estava errado, e errado numa direção só.

Aqueles percentuais foram medidos sobre a geometria **simplificada** (Douglas-Peucker),
que havia descartado 96 % dos polígonos. Os polígonos descartados eram os pequenos, e os
pequenos são justamente a franja de classes baixas na borda da mancha. Simplificar
apagou a franja e inflou a classe H6.

A lição não é "simplificamos demais". É que **uma perda de dado silenciosa tem direção**,
e a direção dela aqui empurrava para o lado de parecer mais perigoso do que o dado
oficial diz. Num projeto cuja tese é "o dado existe e ninguém entrega direito", publicar
número inflado é o pior erro possível. Os valores da tabela acima vêm da grade, que é
construída sobre a geometria bruta e não descarta nada.

### O gradiente acompanha o tamanho da barragem

| | altura | volume | H6 |
|---|---:|---:|---:|
| Doutor, Timbopeba, Forquilhas, Xingu | 34–94 m | 2,5–22,8 hm³ | 82–92 % |
| Dicão Leste | 13,25 m | 0,731 hm³ | 9,7–11,5 % |

Nas quatro grandes, não existe gradiente: quase toda a mancha é a classe em que *toda
edificação é vulnerável a colapso*. As outras cinco classes são uma franja de poucos
metros na borda.

Na Dicão Leste, existe gradiente de verdade. A classe mais comum é H5 (29,8 %), e
H1+H2+H3 somam 41,2 % da mancha — ou seja, em dois quintos da área inundável da Dicão
as classes oficiais dizem que o problema é o carro pequeno ou a criança a pé, não o
colapso da casa. **Dentro da mancha da Dicão Leste existem lugares onde se sobrevive.**

**Consequência para a interface — e a regra:** não escolhemos entre "binário" e
"degradê" por estilo. A escolha sai do dado, por barragem:

- **H6 ≥ ~80 % da mancha** → mostrar **borda, não degradê**. Seis cores aqui seriam
  honestas no arquivo e mentirosas na tela: sugerem que existe um lado menos ruim onde
  não existe. A informação útil é binária: **dentro ou fora**.
- **H6 minoritária** (Dicão Leste) → mostrar **as classes**. Esconder o gradiente aqui
  jogaria fora a única informação que muda o que a pessoa faz.

Quem quiser o detalhe sempre pode clicar e ver as classes, nos dois casos. O que muda é
o que aparece sem clique.

---

## O que o dado oficial erra (e nós temos que corrigir, não copiar)

Encontrado na mão, em documento aprovado e em vigor:

1. **`OUPPE002` tem longitude `43,484`**, sem o sinal de menos, na tabela de atributos.
   Plotado por esse campo, o ponto de encontro de Antônio Pereira cai na Austrália.
   A geometria `<coordinates>` está certa.
2. **A Cachoeira do Pinguela, no KMZ do Timbopeba, tem Latitude e Longitude trocadas
   entre si** na tabela. Geometria certa.
3. **Rotas de fuga sem nome:** `RF-MARPE`, `RF-MARPEXXX`, `RF-MARPEXXXX` e
   `RF-OUPPPEI020` (com três P). São rótulos de rascunho que ficaram no arquivo
   publicado.
4. **Os nomes de campo estão truncados em 10 caracteres** pelo shapefile de origem:
   `Referênci`, `Populaçã`, `LOCALIZAÇ`, `STATUS_ENT`. Não é erro de leitura nossa.
5. **Os KML não são XML válido:** usam o prefixo `xsi:` sem declará-lo. Qualquer parser
   quebra em `unbound prefix: line 3`. É preciso injetar `xmlns:xsi` antes de parsear.
6. **`DATA_PESQU` = `0`** em 148 dos 221 registros do inventário do Timbopeba. Dos que
   têm data, todos são **2019**. O cadastro das edificações da ZAS tem sete anos.

Essas seis coisas são o argumento mais forte que temos para a prefeitura, e nenhuma
delas é acusação: são erros de digitação e de versão num documento técnico enorme.
O ponto é que **ninguém está olhando**. Nós olhamos em uma tarde.

> ### Regra de linguagem, mantida de [30](30-barragens-ouro-preto.md)
> ❌ *"o plano da Vale está errado"* — contra empresa com CNPJ, é processo.
> ✅ *"no KMZ publicado do PAEBM do Doutor, o ponto OUPPE002 aparece com longitude
> positiva na tabela de atributos; a geometria está correta. Vale avisar a Vale e a
> Defesa Civil."*
> Encontrar erro em dado público e avisar é serviço prestado. Dizer que o plano é ruim
> é opinião, e opinião não se vende para prefeitura.

---

## Perguntas de [30](30-barragens-ouro-preto.md) que isso responde

| Pergunta | Resposta |
|---|---|
| A ZAS da Forquilha II/III está evacuada? | Nas Forquilhas, 16 evacuadas + 15 desativadas de 34; **2 ainda ocupadas**. No Doutor/Timbopeba, praticamente toda evacuada. |
| Onde estão os pontos de encontro? | 75 pontos com coordenada, em `dados/mapa/pontos-encontro.geojson`. |
| Existem rotas oficiais? | Sim, como linha. 503 trechos, 140 km. |
| Onde estão as sirenes? | 57, com coordenada. As do Mutuca, tarjadas na Seção I, aparecem no mapa GERAL da Seção II. |

**Continua aberto:** o nível de emergência de cada barragem (1, 2 ou 3) não está no KMZ
nem no SNISB — está no SIGBM, e muda com o tempo. Ver [30](30-barragens-ouro-preto.md).

---

## A base cartográfica

Os KMZ dão o risco. Faltava o fundo do mapa. `dados/malhas_ibge.py` baixa da API de
malhas do IBGE (pública, sem chave):

| Arquivo | O que é |
|---|---|
| `dados/mapa/base/mg-contorno.geojson` | Contorno de Minas Gerais, 876 pontos |
| `dados/mapa/base/mg-municipios.geojson` | Os 853 municípios de MG, linha de fundo |
| `dados/mapa/base/municipios-piloto.geojson` | Ouro Preto, Mariana e Itabirito em qualidade máxima |
| `dados/mapa/municipios-atingidos.json` | **Os 26 municípios que a mancha atinge**, com código IBGE |

Ouro Preto é atingida pelas **quatro** barragens: Doutor, Timbopeba, Xingu e o
complexo Forquilha. Mariana por três. Barra Longa, Ponte Nova, Rio Doce e Santa Cruz
do Escalvado por duas.

### Mais quatro armadilhas, essas da API do IBGE

1. O parâmetro é `qualidade` e aceita **só** `minima`, `intermediaria` ou `maxima`.
   Passar `qualidade=4` devolve HTTP 400 — e o `curl -o` grava a mensagem de erro
   como se fosse o GeoJSON. Arquivo de 125 bytes, nenhum aviso.
2. Para um estado, `intrarregiao` **não** aceita `UF`. Para só o contorno, omita.
3. A malha vem com uma única propriedade, `codarea`. **Nome de município não vem** —
   é preciso cruzar com `/api/v1/localidades/estados/31/municipios`.
4. **Itabirito é 3131901. 3131307 é Ipatinga.** As duas estão na mancha do Doutor,
   a 250 km uma da outra. Trocar uma pela outra não dá erro em lugar nenhum: a API
   devolve 200 e um polígono válido do município errado. Descobrimos porque o
   cruzamento com a lista do IBGE discordou do que havíamos escrito à mão.

Essa última é o tipo de erro que, num mapa de emergência, manda a pessoa para o lado
errado. Serve de lembrete: **todo código de município neste projeto tem que vir de
consulta, nunca de memória.**

---

## Fonte

Portal: <https://vale.com/esg/paebm> · Arquivos: `valpaebmstorage.blob.core.windows.net`
Índice completo, com offsets para reproduzir: `dados/mapa/_fontes.json`
Scripts: `dados/scripts/zipdir.py`, `dados/scripts/zipget.py`,
`dados/scripts/kml2geojson.py`, `dados/consolida_paebm.py`

Documentos acessados sem pedir permissão, sem cadastro e sem login, em 06/12/2026.
