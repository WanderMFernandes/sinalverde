# Sinal Verde

> ### Fazer a informação dos riscos de lugares chegar a pessoas que nem a procuram.

Você pesquisa uma praia e recebe como chegar, onde comer e qual o melhor horário —
**e junto vem** que ali já houve ataque de tubarão e até onde dá para entrar no mar.
Você pesquisa uma trilha e recebe o percurso e a duração — **e junto vem** que ali
aparece cobra venenosa, e que é para ir de calça e bota.

Você não procurou o risco. Procurou outra coisa do lugar. E o risco chegou junto.

**Porque quem procura risco é quem já está com medo.** Todo o resto — a maioria —
nunca vai digitar "é perigoso?" na busca.

Em Boa Viagem, no Recife, há placas de aviso ao longo de toda a praia. Mesmo assim,
são 25 incidentes com tubarão desde 1992, o maior número de Pernambuco. A informação
existe, é oficial e está publicada. **Ela só está na areia** — lida por quem já viajou
mil quilômetros e já está de roupa de banho, e não na hora em que a pessoa ainda
escolhia para onde ir.

O **Sinal Verde** é um time de estudantes da UFOP construindo o que falta no meio
desse caminho. A definição completa está em
[25 · A definição do projeto](docs/25-definicao.md).

---

## 👀 Veja funcionando

### ➡️ **[wandermfernandes.github.io/sinalverde/site](https://wandermfernandes.github.io/sinalverde/site/)**

Está no ar, é público, abre no celular. São **duas abas**:

| | |
|---|---|
| **Ficha** | O que é bom saber antes de chegar num lugar, em frases. [Ouro Preto](https://wandermfernandes.github.io/sinalverde/site/#lugar=ouro-preto) escrita à mão, frase por frase, com fonte para cada uma — e mais **24 fichas de distrito** calculadas do dado: [Antônio Pereira](https://wandermfernandes.github.io/sinalverde/site/#lugar=antonio-pereira), [Mariana](https://wandermfernandes.github.io/sinalverde/site/#lugar=mariana), [Santa Rita Durão](https://wandermfernandes.github.io/sinalverde/site/#lugar=santa-rita-durao), [Passagem de Mariana](https://wandermfernandes.github.io/sinalverde/site/#lugar=passagem-de-mariana), [Catas Altas](https://wandermfernandes.github.io/sinalverde/site/#lugar=catas-altas)… |
| **[Mapa](https://wandermfernandes.github.io/sinalverde/site/mapa.html)** | O mesmo recorte, desenhado. Um mapa só, de Minas Gerais até a rua: 853 municípios, 168 setores de perigo geológico, as barragens com a mancha **de cada uma na sua cor**, a zona de autossalvamento, o plano de fuga, o relevo medido e **6 903 vias** de Ouro Preto, Mariana e Catas Altas inteiras. |

No canto do mapa, uma caixa responde três perguntas sobre o pedaço de chão que
está na tela — e as três mudam quando você arrasta: **que lugar é este**
(ponto dentro do polígono oficial, não "a cidade mais próxima"), **que altura
tem o chão aqui** (a faixa real do que está enquadrado: na tela do centro de
Ouro Preto o chão vai de 1 010 m a 1 460 m, e entre a Praça Tiradentes e o pico
do Itacolomi o modelo mede 616 m de diferença) e **como é o tempo neste ponto**
(dez anos de normais, lugar por lugar — Antônio Pereira tem 104 noites frias
por ano e Lavras Novas, 232 m mais alta, tem 252: são 148 noites de diferença
entre dois distritos do mesmo município).

**A lama de cada barragem tem a sua cor.** Eram todas o mesmo vermelho, e isso
apagava a pergunta: a lama da Doutor desce o vale e sai do município; a da
Timbopeba vai para o outro lado, pelo Rio do Carmo; a das Forquilhas nem chega
perto. A cor nunca é o único sinal — cada mancha leva o nome da barragem
escrito em cima, a legenda só nomeia as que estão na tela, e clicar abre a
ficha da estrutura.

Na ficha de Ouro Preto, na primeira tela e sem rolar: o nome da cidade e seis
símbolos — frio, chuva, ladeira, deslizamento, cobra, sirene. Toque em qualquer
um e a página leva até a explicação.

**As fichas de distrito não são prosa — são o cruzamento.** Escrever oito frases
sobre cada um dos 25 distritos, de cabeça, numa noite, seria produzir exatamente
o que este projeto existe para combater. Então cada ficha pergunta ao dado: qual
barragem tem mancha que entra aqui, este lugar está dentro de zona de
autossalvamento, quantos setores de perigo caem aqui, quantas sirenes, onde é o
ponto de encontro, que altitude. **E diz o que não tem** — "não temos o
levantamento de deslizamento de Mariana" é uma frase honesta e útil; "Mariana não
tem risco de deslizamento" seria mentira construída a partir de um arquivo que só
cobre Ouro Preto.

Nenhuma planilha, nenhum gráfico de barras, nenhum número solto. Sem servidor e
sem nada vindo de fora — depois de aberto uma vez, **funciona em modo avião**.

<details>
<summary>Rodar na sua máquina</summary>

```bash
git clone https://github.com/WanderMFernandes/sinalverde.git
python3 -m http.server -d sinalverde/site 8000
# abra http://localhost:8000
```
</details>

<details>
<summary>Levar num pendrive, para a sala sem WiFi</summary>

`site/sinal-verde-offline.html` é **um arquivo só**, com ficha, mapa e dados
dentro, e zero referência externa. Copie para o pendrive, abra do Downloads,
mande por WhatsApp. É gerado por `python3 -I dados/arquivo_unico.py`, que
confere no fim que não sobrou nenhum link para fora.
</details>

---

## Como a aplicação funciona

A ideia em uma frase: **mantemos um banco de dados sobre lugares e entregamos dele
só a informação que a pessoa precisa, no canal que ela já usa.**

```
  ONDE VOCÊ ESTÁ              O QUE A GENTE SABE              O QUE VOCÊ LÊ
                         ┌──────────────────────────┐
   Ouro Preto     ──────▶│  clima dos últimos       │─────▶  "Traga casaco.
   ou a sua rua          │  10 anos                 │         Até em janeiro."
   dentro da ZAS         │                          │
                         │  risco de encosta        │─────▶  "Esta cidade tem risco
                         │  e de barragem           │         de deslizamento."
                         │                          │
                         │  fauna da região         │─────▶  "Tem jararaca. Use
                         │                          │         calçado fechado."
                         │  rota validada pela      │─────▶  "Se tocar sirene, suba
                         │  Defesa Civil            │         pela Rua São José."
                         │                          │
                         │  o que o morador contou  │─────▶  "A Pilar fecha ao meio-dia."
                         └──────────────────────────┘
                              interno, nosso              público, em frase
```

### As três regras que definem o produto

**1 · O banco é nosso. O público lê frase.**
Ninguém quer saber que a cidade tem 168 noites por ano abaixo de 15 °C. Quer saber
que precisa trazer casaco. O dado sustenta a frase e fica fora da tela — e isso é
também a defesa competitiva: qualquer um baixa os mesmos dados abertos, mas
transformar em oito frases certas é trabalho de produto.

**2 · Nenhuma rota chega a um morador sem validação da Defesa Civil.**
Rota de fuga errada mata. Enquanto a validação não existe, o campo fica vazio e a
página diz que está vazio.

**3 · Funciona sem sinal.**
Numa cidade de morro já importa. Num desastre, é o requisito: nas enchentes do Rio
Grande do Sul em 2024 a rede de celular caiu em centenas de municípios e levou mais
de 120 dias para voltar ao normal.

### Duas pessoas, o mesmo motor

| | **Rota Segura** | **Ficha de lugar** |
|---|---|---|
| Quem usa | Quem mora em área de risco | Quem está de passagem |
| A pergunta | *"Para onde eu corro?"* | *"O que eu precisava saber daqui?"* |
| Quem paga | Prefeitura, mineradora | Prefeitura, fundo de turismo, parque |
| Por que paga | Lei 14.066 e Resolução ANM 95/2022 exigem comprovar que a população sabe a rota | Atrair visitante e reduzir acidente |
| Como chega | WhatsApp, cartão de rota, simulado | Página web, achável no Google |

Em nenhuma das duas o usuário paga. Em ambas, quem paga é quem tem a obrigação —
e as duas se abastecem do mesmo banco. **É o mesmo negócio.**

### Por que WhatsApp, e não um app

Porque já testaram o app. O **PROX**, da Cemig com IBRAM, Vale e Samarco, cobre 536
barragens e está no ar há sete anos — e chegou a 10 mil downloads. O morador não
instala aplicativo para uma emergência que talvez nunca aconteça. WhatsApp está em
93,9% dos celulares conectados do país e custa R$ 0,035 por mensagem.
Detalhes em [18 · PROX](docs/18-prox-analise.md) e [19 · Decisão de canal](docs/19-decisao-canal.md).

---

## De onde veio

Hackathon de Mineração do **II SIMPEI · Unidade EMBRAPII UFOP**, em Mariana/MG, 2026.
Tema: mineração. Em cinco horas o time montou uma comunidade de WhatsApp, um bot
simulado, um guia de seis páginas, um cartaz com QR code e o mascote Verdinho, para
resolver uma coisa só: informar a rota segura em caso de rompimento de barragem.

O mentor **Fábio** sugeriu ampliar para outros riscos — enchente, deslizamento,
cobra. A **Leyene** levou além do risco: clima e cultura, *"Ouro Preto é uma cidade
que faz frio pra caramba e às vezes um turista não teria essa informação"*.

Este repositório é o que veio depois: pesquisa, análise crítica e os primeiros
protótipos.

## Estado atual

| | |
|---|---|
| **Fase** | Protótipo + preparação de piloto |
| **No ar** | [Ficha de Ouro Preto](https://wandermfernandes.github.io/sinalverde/site/) · [script da camada de dados](dados/) |
| **Ainda não existe** | Backend, bot real, rota validada. Ver [roadmap](docs/14-roadmap.md) |
| **Orçamento** | R$ 0. Ver [21 · MVP sem orçamento](docs/21-mvp-sem-orcamento.md) |
| **Cidade-piloto alvo** | **Ouro Preto/MG** *(em decisão — ver [20 · Caminhos](docs/20-caminhos.md))*. Barão de Cocais fica como caso de barragem |
| **Time** | Wander Marcos Fernandes · Leyene Sherly Araujo Silva · Wiliam Pereira Papa |
| **Criado no hackathon também por** | Laura Miranda Nascimento (saiu do time depois do evento) |
| **Mentoria** | Fábio |

## 📌 Esta semana

| Quando | O quê | Material |
|---|---|---|
| **Hoje, 06/12** | Reunião do time — decisões, não atualização | [22 · Pauta](docs/22-reuniao-domingo.md) |
| **Hoje, depois** | Mandar as mensagens enquanto a decisão está quente | [26 · Mensagens prontas](docs/26-mensagens.md) |
| **A combinar** | Chamada com o Fábio | [23 · Roteiro da conversa](docs/23-conversa-fabio.md) |

---

## Índice da documentação

### Protótipos
| O quê | O que tem dentro |
|---|---|
| [**`site/`**](site/) · [**ver no ar ↗**](https://wandermfernandes.github.io/sinalverde/site/) | **A ficha de Ouro Preto.** A página pública: seis símbolos na primeira tela, oito frases abaixo, funciona sem internet |
| [`dados/`](dados/) | O motor por trás dela. Script em Python puro que monta a ficha de qualquer município a partir de APIs abertas |

### Contexto
| Documento | O que tem dentro |
|---|---|
| [01 · Contexto e origem](docs/01-contexto.md) | O hackathon, o problema, o que foi construído em 5 horas, o acervo |

### Produto
| Documento | O que tem dentro |
|---|---|
| [**25 · A definição do projeto**](docs/25-definicao.md) | **Comece por aqui.** Risco que chega a quem não procurou: por que essa é a definição, o que ela explica sobre o PROX, e a tensão com quem paga |
| [02 · Visão e posicionamento](docs/02-visao-produto.md) | O que é, o que não é, a tese central, a estratégia de duas camadas |
| [03 · Personas e jobs to be done](docs/03-personas.md) | Morador da ZAS, agente de Defesa Civil, mineradora, turista |
| [04 · Escopo funcional](docs/04-escopo-funcional.md) | Funcionalidades por fase, o que entra e o que fica de fora do MVP |
| [05 · Camada de inteligência de lugar](docs/05-inteligencia-de-lugar.md) | A trilha de turismo: risco + clima + cultura + fauna. A ideia do Fábio, da Leyene e do Wander. **Revisado em 04/12** |

### Mercado e viabilidade
| Documento | O que tem dentro |
|---|---|
| [06 · Contexto regulatório](docs/06-regulacao.md) | Lei 14.066, PAEBM, ZAS/ZSS, Res. ANM 95/2022, PNPDEC, IDAP — onde está a obrigação legal |
| [07 · Dimensionamento de mercado](docs/07-mercado.md) | TAM/SAM/SOM, barragens, municípios, população exposta, orçamento disponível |
| [08 · Concorrência](docs/08-concorrencia.md) | Quem já faz isso no Brasil e no mundo, e onde está o espaço livre |
| [**18 · PROX**](docs/18-prox-analise.md) | **Leia este.** O concorrente direto: Cemig + IBRAM + Vale, 536 barragens — e por que seus 10 mil downloads em 7 anos são a melhor notícia do projeto |
| [09 · Análise crítica](docs/09-analise-critica.md) | **E este.** O que pode matar o projeto, o que é fraco, o que não fecha |

### Dados
| Documento | O que tem dentro |
|---|---|
| [10 · Fontes de dados](docs/10-fontes-de-dados.md) | Catálogo: SNISB, CEMADEN, SGB/CPRM, IBGE, INMET, SINAN, OSM — o que dá para puxar e como |
| [**24 · Camada de dados abrangentes**](docs/24-camada-de-dados.md) | **Clima, cultura, fauna, acessibilidade: o que existe de verdade.** APIs testadas uma por uma, as quatro armadilhas, e por que o concorrente do público geral é o Google |
| [11 · Modelo de dados](docs/11-modelo-de-dados.md) | Como estruturar "ficha de lugar", "ficha de risco" e rota |

### Negócio
| Documento | O que tem dentro |
|---|---|
| [12 · Monetização](docs/12-monetizacao.md) | Quem paga, quanto, por quê. Unit economics com números reais |
| [13 · Financiamento](docs/13-financiamento.md) | Editais, CFEM, emendas, incubadora. **Com prazos** |

### Execução
| Documento | O que tem dentro |
|---|---|
| [14 · Roadmap](docs/14-roadmap.md) | Fases 0 a 4, com o que o time consegue fazer de verdade |
| [**21 · MVP sem orçamento**](docs/21-mvp-sem-orcamento.md) | **O que construir com R$ 0 e sem depender de ninguém.** Stack, peças, cronograma de fins de semana |
| [**20 · Os caminhos possíveis**](docs/20-caminhos.md) | **Comece por aqui se for decidir algo.** As 6 opções estratégicas, com ticket, velocidade e risco de cada uma |
| [**35 · Roteiro da apresentação**](docs/35-roteiro-da-apresentacao.md) | **As quatro telas na ordem, o que dizer em cada uma, as perguntas que o Fábio vai fazer e o que não dizer** |
| [**34 · O estado oficial das seis barragens**](docs/34-estado-oficial-das-barragens.md) | **Seis de seis em alerta ou emergência. Cinco das seis na lista da ANM de barragens sem estabilidade declarada. E a Água Fria, que tem plano mas não tem como achar** |
| [**33 · A taxonomia de riscos**](docs/33-taxonomia-de-riscos.md) | **O que o app cobre: 5 categorias, 43 riscos, 5 eixos. Por que não existe mapa de crime. Como abrir categoria nova** |
| [**32 · A geometria oficial do risco**](docs/32-geodados-paebm.md) | **Os KMZ dos PAEBM têm mancha, ZAS, 95 pontos de encontro e 606 rotas de fuga. E a ZAS de Ouro Preto já está evacuada** |
| [31 · Plano até terça 08/12](docs/31-plano-ate-terca.md) | As quatro telas para o Fábio, as fases, o que corta primeiro e o plano B |
| [30 · As barragens de Ouro Preto e Mariana](docs/30-barragens-ouro-preto.md) | 52 barragens com coordenada, verificadas no SNISB. O dossiê das duas cidades |
| [29 · O PAEBM da Vale — Barragem 5 (Mutuca)](docs/29-paebm-vale-mutuca.md) | A ZAS recebe sirene e carro de som. Mais nada. A cadeia inteira documentada |
| [28 · O PLANCON municipal](docs/28-plancon-municipal.md) | O plano do município e o da mineradora não conversam. Esse é o encaixe |
| [27 · Os planos de emergência são públicos?](docs/27-paebm-publico.md) | Baixei dois PAEBM completos sem login. O que tem dentro e por que isso prova a tese |
| [19 · Decisão de canal](docs/19-decisao-canal.md) | App, WhatsApp ou web? A pergunta respondida com os números do PROX |
| [15 · Arquitetura técnica](docs/15-arquitetura.md) | Stack, custo de infra, WhatsApp API, como construir barato |
| [16 · Plano de piloto](docs/16-plano-piloto.md) | Como fechar e rodar Barão de Cocais passo a passo (caso de barragem) |
| [17 · Marca](docs/17-marca.md) | Sinal Verde, Verdinho, cores, tom de voz |

### Conversas
| Documento | O que tem dentro |
|---|---|
| [22 · Reunião de domingo](docs/22-reuniao-domingo.md) | Pauta de 90 min com as decisões que o time tem que tomar, os nomes nas tarefas e a ata para preencher |
| [**26 · Mensagens prontas**](docs/26-mensagens.md) | **Para enviar no mesmo dia.** Recrutar o integrante técnico, marcar com o Fábio, combinar o crédito da Laura, procurar orientador |
| [23 · Conversa com o Fábio](docs/23-conversa-fabio.md) | Roteiro da chamada com o mentor: o que contar, o que pedir, as perguntas que ele vai fazer |

### Apoio
| Documento | O que tem dentro |
|---|---|
| [Referências](docs/REFERENCIAS.md) | Todas as fontes citadas, com link e data de acesso |
| [Acervo do hackathon](acervo/hackathon-2026/) | Deck, guia, cartaz, vídeo da demo — os originais |

---

## Como ler isto pela primeira vez

Se você só quer ver o que é: abra a [ficha de Ouro Preto](https://wandermfernandes.github.io/sinalverde/site/).

Se você tem uma reunião ou uma chamada marcada: [22 · Reunião de domingo](docs/22-reuniao-domingo.md) · [23 · Conversa com o Fábio](docs/23-conversa-fabio.md).

Se você vai construir agora: [21 · MVP sem orçamento](docs/21-mvp-sem-orcamento.md) → [24 · Camada de dados](docs/24-camada-de-dados.md).

Se você tem 10 minutos: [20 · Caminhos](docs/20-caminhos.md) → [18 · PROX](docs/18-prox-analise.md).

Se você quer entender a ideia: [25 · A definição](docs/25-definicao.md) → [02 · Visão](docs/02-visao-produto.md) → [09 · Análise crítica](docs/09-analise-critica.md).

Se você vai defender o projeto para alguém (mentor, prefeitura, edital, investidor):
[06 · Regulação](docs/06-regulacao.md) → [07 · Mercado](docs/07-mercado.md) → [12 · Monetização](docs/12-monetizacao.md).

Se você vai construir: [15 · Arquitetura](docs/15-arquitetura.md) → [14 · Roadmap](docs/14-roadmap.md).

---

## Aviso sobre os dados deste repositório

Os números aqui vêm de fontes públicas e estão **datados e linkados** em
[REFERENCIAS.md](docs/REFERENCIAS.md). Vários foram coletados de reportagens que resumem
relatórios oficiais; onde isso acontece, está marcado. **Antes de usar qualquer número em
edital, pitch ou proposta comercial, confira na fonte primária.** Um número errado numa
apresentação para prefeitura ou mineradora custa credibilidade que não volta.

Documentação compilada em dezembro de 2026.
