# 14 · Roadmap

> Calibrado para o time real: **3 pessoas, capacidade técnica leve, sem orçamento inicial,
> estudando ao mesmo tempo.** Um roadmap que ignora isso é ficção.

Princípio: **cada fase precisa produzir uma prova que destrave a seguinte.** Nada é
construído "porque faz parte do produto".

---

## Fase 0 · Fundação · dez/2026 – fev/2027
**Objetivo: sair do papel sem escrever uma linha de código.**

| # | Entrega | Responsável | Prova de conclusão |
|---|---|---|---|
| 0.1 | Confirmar edital FAPEMIG 018/2026 e submeter se couber | Wander | Protocolo ou decisão registrada de não submeter |
| 0.2 | **Reunião com a Defesa Civil de Barão de Cocais** | Todos | Ata e nome do contato |
| 0.3 | **Obter o PAEBM** (ZAS/ZSS, rotas, pontos de encontro) | — | Arquivo em mãos |
| 0.4 | Abrir projeto de extensão na UFOP | — | Protocolo |
| 0.5 | Recrutar integrante técnico (Computação/Sistemas UFOP) | — | Pessoa no grupo |
| 0.6 | Acordo de sócios / divisão de papéis por escrito | Todos | Documento assinado |
| 0.7 | Registrar marca **Sinal Verde** no INPI | — | Protocolo |
| 0.8 | Transcrever o Guia para o esquema de `ficha` | Leyene | 3 fichas em JSON/Markdown |
| 0.9 | Landing page estática + formulário de interesse | integrante técnico | URL no ar |

**Critério de passagem:** itens 0.2, 0.3 e 0.5 concluídos.
**Se 0.3 falhar, o projeto não avança** — não há produto sem rota oficial. Nesse caso, o
plano B é digitalizar o mapa do PAEBM público da barragem e levá-lo à Defesa Civil **para
validação**, transformando o obstáculo em pretexto de reunião.

> ⚠️ Fase 0 não tem código de produto, e isso é deliberado. O erro mais comum de time
> pós-hackathon é começar a programar em janeiro e descobrir em junho que não tem as rotas.

---

## Fase 1 · MVP de campo · mar – ago/2027
**Objetivo: uma comunidade cadastrada, com rota na mão.**

Escopo deliberadamente mínimo: **uma zona, um bairro, 200 a 500 domicílios.** Não a cidade
inteira.

| # | Entrega | Detalhe |
|---|---|---|
| 1.1 | Base de dados com ZAS, pontos de encontro e rotas validadas | PostGIS. Ver [11 · Modelo de dados](11-modelo-de-dados.md) |
| 1.2 | Bot de cadastro e rota no WhatsApp | Cloud API + BSP |
| 1.3 | Cartão de rota em PNG, gerado automaticamente | A peça offline |
| 1.4 | Painel simples de cobertura | Pode ser Metabase ou Retool no começo |
| 1.5 | **Mutirão de cadastro presencial** | Escola, posto, associação de moradores, missa |
| 1.6 | Cartazes com QR Code instalados | Arte já pronta |
| 1.7 | Guia impresso distribuído | Arte já pronta |

**Meta:** 200+ domicílios cadastrados com rota entregue e confirmada.

**Atenção:** o item 1.5 é o que mais consome tempo e o que menos parece trabalho de produto.
É o mais importante. Reserve fins de semana, não horas vagas.

---

## Fase 2 · Memória e prova · set/2027 – fev/2028
**Objetivo: gerar o número que vende.**

| # | Entrega |
|---|---|
| 2.1 | **Quiz de memória periódico** |
| 2.2 | **Módulo de simulado**: convocação, check-in, relatório |
| 2.3 | Participar do simulado oficial da mineradora com o módulo rodando |
| 2.4 | Canal de relato de rota interditada |
| 2.5 | Expansão para os demais bairros da ZAS |
| 2.6 | **Relatório público de resultados do piloto** |
| 2.7 | **Carta de recomendação da Defesa Civil municipal** |

**Meta:** ≥ 40% dos domicílios da ZAS cadastrados · ≥ 70% de acerto no quiz · 1 simulado
medido · carta na mão.

> 2.3 é o momento decisivo do projeto. Um simulado oficial com o Rota Segura rodando, com
> taxa de comparecimento medida por bairro, é a prova que abre conversa com qualquer
> mineradora do país. **Planeje o calendário do piloto em torno da data do simulado da
> barragem**, não o contrário.

---

## Fase 3 · Primeira receita · 2028
**Objetivo: virar fornecedor.**

| # | Entrega |
|---|---|
| 3.1 | Constituir CNPJ |
| 3.2 | **Proposta comercial à mineradora** com o relatório de simulado em anexo |
| 3.3 | **CPSI com o município-piloto** |
| 3.4 | Expansão para 2 a 4 municípios do Quadrilátero |
| 3.5 | Painel para gestor em versão de produto |
| 3.6 | Conformidade LGPD formalizada (contrato de operador, política, DPO) |
| 3.7 | Seguro de responsabilidade civil |

**Meta:** R$ 150.000 a 400.000 contratados · 3 a 5 cidades ativas.

Itens 3.6 e 3.7 não são burocracia: são pré-requisito para assinar com mineradora, e
ninguém assina sem eles.

---

## Fase 4 · Multirrisco · 2029
**Objetivo: sair da dependência de barragem.**

| # | Entrega |
|---|---|
| 4.1 | Importar setorização do SGB/CPRM |
| 4.2 | Módulos de deslizamento e enchente |
| 4.3 | Gatilho por pluviômetro do CEMADEN, **com aprovação humana** |
| 4.4 | **Integração com o IDAP** |
| 4.5 | Oferta para municípios sem barragem |
| 4.6 | Proposta a governo estadual / consórcio |

**Por que importa:** barragem tem data de validade. A Sul Superior, de Barão de Cocais, tem
descaracterização prevista para 2029 — **o sucesso da política pública extingue o mercado
daquela cidade.** O multirrisco multiplica o universo endereçável de ~200 municípios com
barragem crítica para 800–1.600 com área de risco mapeada.

---

## Fase 5 · Inteligência de lugar · 2030+
Ver [05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md).

| # | Entrega |
|---|---|
| 5.1 | Ficha de lugar completa para as cidades já atendidas |
| 5.2 | Blocos de clima (INMET) e fauna (SINAN/CNES) automatizados |
| 5.3 | Curadoria cultural via extensão UFOP |
| 5.4 | Interface pública de consulta (web e, aí sim, app) |
| 5.5 | Anel 2: corredor turístico Ouro Preto–Mariana–Estrada Real |

---

## Visão em uma linha do tempo

```
2026 ──┬── dez · Fase 0
2027 ──┼── mar · Fase 1 — MVP de campo
       │   set · Fase 2 — memória e prova
2028 ──┼── Fase 3 — primeira receita · CNPJ · 3–5 cidades
2029 ──┼── Fase 4 — multirrisco · IDAP · 10–15 cidades
2030 ──┴── Fase 5 — inteligência de lugar
```

---

## Os cinco riscos de cronograma

| Risco | Impacto | O que fazer |
|---|---|---|
| **Não conseguir o PAEBM** | 🔴 Trava tudo | LAI + digitalizar PDF público + insistir pela Defesa Civil |
| **Não recrutar o técnico** | 🔴 Trava a Fase 1 | Tratar como tarefa número um. Oferecer sociedade, não "ajuda" |
| **Formatura e emprego** | 🟠 Perde pessoa | Documentar tudo. Este repositório é parte da mitigação |
| **Simulado adiado** | 🟠 Atrasa a prova | Fazer simulado próprio, menor, com a Defesa Civil |
| **Comunidade não adere** | 🔴 Mata o piloto | Entrar pela associação de moradores e pela igreja, nunca sozinhos |

## A única métrica que importa em cada fase

| Fase | Métrica |
|---|---|
| 0 | O PAEBM está na mão? (sim/não) |
| 1 | Nº de domicílios com rota confirmada |
| 2 | % de acerto no quiz |
| 3 | R$ contratados |
| 4 | Nº de municípios ativos |
| 5 | Nº de fichas de lugar completas |

Se uma atividade não move a métrica da fase em que vocês estão, ela pode esperar.
