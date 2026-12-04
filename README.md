# Sinal Verde · Rota Segura

> **Toda pessoa que mora numa zona de risco deveria saber, de cor, para onde correr.**
> Hoje ela não sabe. O Rota Segura resolve isso pelo canal que ela já tem no bolso: o WhatsApp.

Este repositório é a documentação viva do projeto **Rota Segura**, criado pela **Equipe Sinal Verde**
no Hackathon de Mineração do **II SIMPEI · Unidade EMBRAPII UFOP** (Mariana/MG, 2026), e do seu
desdobramento como produto.

---

## Em uma frase

Uma camada de **"última milha" do alerta de desastre**: o governo já avisa que o perigo existe
(cell broadcast da Defesa Civil, sirene da mineradora) — o Rota Segura responde a pergunta que
o aviso não responde: **"e eu, para onde vou?"**

E, na trilha paralela, a mesma pergunta para quem acabou de chegar numa cidade:
**"o que eu precisava saber sobre este lugar e ninguém me contou?"**

Exemplo, medido em 04/12/2026: **Ouro Preto tem 168 noites por ano abaixo de 15 °C.
Mariana, a 12 km, tem 101.** Nenhum app de previsão do tempo responde isso — eles dizem o
que vai acontecer amanhã, não o que esperar do lugar.

## Duas trilhas, um motor

| | **Núcleo · Rota Segura** | **Paralela · Inteligência de lugar** |
|---|---|---|
| Quem usa | Morador de área de risco | Turista e visitante |
| Quem paga | Prefeitura, mineradora | Prefeitura, fundo de turismo, parque, operadora |
| Por que paga | Lei 14.066, Res. ANM 95/2022 | Atrair visitante, reduzir acidente, Decreto 7.381 |
| Canal | WhatsApp | WhatsApp |
| Começa | 2027 | 2027, menor |

Em nenhuma das duas o usuário paga. Em ambas, quem paga é quem tem a obrigação.
**É o mesmo negócio.**

## Estado atual

| | |
|---|---|
| **Fase** | Pós-hackathon · documentação e preparação de piloto |
| **Produto validado** | Protótipo conceitual (deck, guia, bot simulado, cartaz) |
| **Código** | Ainda não existe. Ver [roadmap](docs/14-roadmap.md) |
| **Cidade-piloto alvo** | Barão de Cocais/MG |
| **Time** | Wander Marcos Fernandes · Leyene Sherly Araujo Silva · Wiliam Pereira Papa |
| **Criado no hackathon também por** | Laura Miranda Nascimento (saiu do time depois do evento) |

## 📌 Esta semana

| Quando | O quê | Material |
|---|---|---|
| **Domingo, 06/12** | Reunião do time — decisões, não atualização | [22 · Pauta da reunião](docs/22-reuniao-domingo.md) |
| **A combinar** | Chamada com o Fábio (mentor do hackathon) | [23 · Roteiro da conversa](docs/23-conversa-fabio.md) |

---

## Índice da documentação

### Contexto
| Documento | O que tem dentro |
|---|---|
| [01 · Contexto e origem](docs/01-contexto.md) | O hackathon, o problema, o que foi construído em 5 horas, o acervo |

### Produto
| Documento | O que tem dentro |
|---|---|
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
| [`dados/`](dados/) | Script que monta uma ficha de lugar real, em Python puro. Roda sem instalar nada |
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
| [19 · Decisão de canal](docs/19-decisao-canal.md) | App, WhatsApp ou web? A pergunta respondida com os números do PROX |
| [15 · Arquitetura técnica](docs/15-arquitetura.md) | Stack, custo de infra, WhatsApp API, como construir barato |
| [16 · Plano de piloto](docs/16-plano-piloto.md) | Como fechar e rodar Barão de Cocais passo a passo |
| [17 · Marca](docs/17-marca.md) | Sinal Verde, Verdinho, cores, tom de voz |

### Conversas
| Documento | O que tem dentro |
|---|---|
| [22 · Reunião de domingo](docs/22-reuniao-domingo.md) | Pauta de 90 min com as decisões que o time tem que tomar, e os nomes nas tarefas |
| [23 · Conversa com o Fábio](docs/23-conversa-fabio.md) | Roteiro da chamada com o mentor: o que contar, o que pedir, as perguntas que ele vai fazer |

### Apoio
| Documento | O que tem dentro |
|---|---|
| [Referências](docs/REFERENCIAS.md) | Todas as fontes citadas, com link e data de acesso |
| [Acervo do hackathon](acervo/hackathon-2026/) | Deck, guia, cartaz, vídeo da demo — os originais |

---

## Como ler isto pela primeira vez

Se você tem uma reunião ou uma chamada marcada: [22 · Reunião de domingo](docs/22-reuniao-domingo.md) · [23 · Conversa com o Fábio](docs/23-conversa-fabio.md).

Se você vai construir agora: [21 · MVP sem orçamento](docs/21-mvp-sem-orcamento.md) → [24 · Camada de dados](docs/24-camada-de-dados.md).

Se você tem 10 minutos: [20 · Caminhos](docs/20-caminhos.md) → [18 · PROX](docs/18-prox-analise.md).

Se você quer o contexto completo: [02 · Visão](docs/02-visao-produto.md) → [09 · Análise crítica](docs/09-analise-critica.md).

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
