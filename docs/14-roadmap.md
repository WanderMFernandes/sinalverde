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
| 0.3 | **Baixar um PAEBM público** (Samarco, Anglo, Hydro, MRN, Gerdau, Mosaic) e georreferenciar o mapa no QGIS | integrante técnico | GeoJSON de ZAS, rotas e pontos |
| 0.3b | Pedir o PAEBM oficial à Defesa Civil — **desejável, não bloqueante** | — | Arquivo em mãos |
| 0.4 | Abrir projeto de extensão na UFOP | — | Protocolo |
| 0.5 | Recrutar integrante técnico (Computação/Sistemas UFOP) | — | Pessoa no grupo |
| 0.6 | Acordo de sócios / divisão de papéis por escrito | Todos | Documento assinado |
| 0.7 | Registrar marca **Sinal Verde** no INPI | — | Protocolo |
| 0.8 | Transcrever o Guia para o esquema de `ficha` | Leyene | 3 fichas em JSON/Markdown |
| 0.9 | **Primeira ficha de lugar navegável (Ouro Preto)** como página web | integrante técnico | URL no ar |
| 0.10 | Levantar quantos moradores da ZAS têm o **PROX** instalado | Todos | Contagem em reunião de bairro |

**Critério de passagem:** itens 0.3 e 0.5 concluídos.

> **Correção de 04/12/2026.** A versão anterior dizia que sem o PAEBM da Defesa Civil o
> projeto não avançava, e punha a reunião (0.2) como bloqueio. **Isso estava errado para um
> MVP de demonstração.** Várias mineradoras publicam o PAEBM abertamente, com mapa de
> inundação, ZAS, rotas e pontos de encontro — basta georreferenciar a figura no QGIS.
> O time constrói sozinho e só depois busca validação.
>
> A reunião com a Defesa Civil (0.2) continua valiosa, e fica **muito melhor com a
> demonstração na mão.** Deixou de ser pré-requisito e virou consequência.

**A construção do MVP sem orçamento está detalhada em
[21 · MVP sem orçamento](21-mvp-sem-orcamento.md).**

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

---

# Trilha paralela · Turismo e inteligência de lugar

> **Revisão de 04/12/2026.** Esta trilha estava originalmente na Fase 5 (2030). Foi
> antecipada para 2027 como trilha paralela. A justificativa está em
> [05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md#nota-de-revisão).

**Regra de ouro desta trilha: ela é deliberadamente pequena.** Um time de três pessoas que
abre duas frentes grandes fecha as duas. Se a trilha de turismo começar a competir por
atenção com o piloto de Barão de Cocais, ela é que para — não o contrário.

**Por que ela cabe mesmo assim:**
- é financiada por **outro bolso** (COMTUR, MTur, Sebrae), sem disputar verba com defesa civil;
- é **conteúdo**, não operação: sem cadastro de morador, sem dado sensível, sem
  responsabilidade de vida em emergência;
- roda em **Ouro Preto e Mariana**, onde vocês já estão — deslocamento quase zero;
- gera **vitrine pública rápida**, que ajuda a vender a trilha principal.

### T1 · Ficha-piloto · 1º semestre de 2027
| # | Entrega | Esforço |
|---|---|---|
| T1.1 | **Ficha de lugar de Ouro Preto**, feita à mão, publicada como página web | 1 fim de semana |
| T1.2 | Bloco de clima automatizado com normais do INMET | 1 semana |
| T1.3 | Ficha de Mariana | 1 fim de semana |
| T1.4 | Apresentar à Secretaria de Turismo de Ouro Preto | 1 reunião |

**Meta:** uma página no ar que sirva de demonstração para prefeitura, edital e mentor.

### T2 · Piloto de evento · 2º semestre de 2027
**A entrega mais importante desta trilha.** Um feriado grande, uma cidade, um canal de
WhatsApp que informa o visitante e, se precisar, orienta.

| # | Entrega |
|---|---|
| T2.1 | Escolher o evento (Carnaval, Semana Santa, Festival de Inverno, Jubileu do Caraça) |
| T2.2 | Articular Secretaria de Turismo + Defesa Civil + Saúde na mesma mesa |
| T2.3 | Canal de WhatsApp do evento: o que abre, onde é o posto, o que fazer se chover |
| T2.4 | QR Code na entrada da cidade e nos pontos de concentração |
| T2.5 | Relatório: acessos, perguntas mais frequentes, ocorrências |

**Meta:** relatório de evento que vire proposta comercial e case de edital de turismo.

### T3 · Primeiros contratos de turismo · 2028
| # | Entrega |
|---|---|
| T3.1 | Submeter a editais de fomento ao turismo (COMTUR municipal, MTur, Sebrae) |
| T3.2 | Proposta de locação para 2 a 3 municípios turísticos |
| T3.3 | Oferta para parque ou operadora de aventura, com o gancho da NBR 15331 |
| T3.4 | Blocos de fauna (SINAN/Butantan) e socorro (CNES) automatizados |

### T4 · Anel 2 · 2029
Corredor dos Inconfidentes e Estrada Real: Congonhas, Tiradentes, São João del-Rei,
Catas Altas, Santa Bárbara, Caraça, Itabirito. Curadoria via extensão da UFOP, com cada
turma adotando um município.

### T5 · Consulta pública ampla · 2030
Interface web aberta e, se os dados de uso justificarem, aplicativo. Anel 3 com dado
automático para o resto do Brasil.

---

## Visão em uma linha do tempo

```
         NÚCLEO · Rota Segura                    PARALELA · Turismo
         ─────────────────────                   ──────────────────
2026 ──┬── dez · Fase 0 — fundação
       │
2027 ──┼── mar · Fase 1 — MVP de campo       ··· T1 · ficha de Ouro Preto
       │   set · Fase 2 — memória e prova    ··· T2 · piloto de evento
       │
2028 ──┼── Fase 3 — 1ª receita · CNPJ        ··· T3 · 1ºs contratos de turismo
       │
2029 ──┼── Fase 4 — multirrisco · IDAP       ··· T4 · Anel 2 · Estrada Real
       │
2030 ──┴── Fase 5 — estado / consórcio       ··· T5 · consulta pública ampla
```

**Como decidir quando as duas competirem:** se numa dada semana só der para fazer uma coisa,
faz-se a do núcleo. A trilha de turismo avança nas semanas que sobram, e é por isso que ela
foi desenhada em entregas de "um fim de semana".

---

## Os cinco riscos de cronograma

| Risco | Impacto | O que fazer |
|---|---|---|
| **Não conseguir o PAEBM oficial** | 🟡 Atrasa a operação real, **não a demonstração** | PAEBM público + QGIS resolve o MVP. LAI e Defesa Civil para a validação |
| **Não recrutar o técnico** | 🔴 Trava a Fase 1 | Tratar como tarefa número um. Oferecer sociedade, não "ajuda" |
| **Formatura e emprego** | 🟠 Perde pessoa | Documentar tudo. Este repositório é parte da mitigação |
| **Simulado adiado** | 🟠 Atrasa a prova | Fazer simulado próprio, menor, com a Defesa Civil |
| **Comunidade não adere** | 🔴 Mata o piloto | Entrar pela associação de moradores e pela igreja, nunca sozinhos |
| **Dispersão entre as duas trilhas** | 🟠 Atrasa as duas | Regra escrita: em conflito, o núcleo vence. Turismo só em entregas de fim de semana |

## A única métrica que importa em cada fase

| Fase | Métrica |
|---|---|
| 0 | A demonstração está no ar? (sim/não) |
| 1 | Nº de domicílios com rota confirmada |
| 2 | % de acerto no quiz |
| 3 | R$ contratados |
| 4 | Nº de municípios ativos |
| 5 | Nº de fichas de lugar completas |
| **T1** | A ficha de Ouro Preto está no ar? (sim/não) |
| **T2** | Nº de visitantes alcançados no evento |
| **T3** | R$ contratados em turismo |

Se uma atividade não move a métrica da fase em que vocês estão, ela pode esperar.
