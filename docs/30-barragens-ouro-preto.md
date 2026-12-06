# 30 · As barragens de Ouro Preto e Mariana

> Dossiê das duas cidades do [31 · Plano até terça](31-plano-ate-terca.md).
> Aberto em 06/12/2026 com informação do time, **verificado no mesmo dia contra o SNISB**.
>
> **Resultado: 52 barragens cadastradas nos dois municípios, com coordenada.**
> O que o time trouxe se confirmou — e faltavam quatro estruturas grandes.

---

## 1 · A fonte, e como chegar nela

**SNISB — Sistema Nacional de Informações sobre Segurança de Barragens**, da ANA, pelo
serviço geoespacial público:

```
portal1.snirh.gov.br/server/rest/services/SNISB/Barragens_SNISB/MapServer/0
```

Sem chave, sem cadastro, devolve GeoJSON. Script em
[`dados/barragens.py`](../dados/barragens.py), resultado em
[`dados/barragens-op-mariana.json`](../dados/barragens-op-mariana.json).

> ⚠️ **O SNISB NÃO traz nível de emergência.** O campo `NIVEL_PERIGO` está vazio nas 52.
> NE-1, NE-2 e NE-3 estão no **SIGBM**, da ANM, que é outro sistema.
>
> **Não confundir `CATEGORIA_RISCO` com nível de emergência.** São coisas diferentes:
> categoria de risco é uma classificação da condição da estrutura; nível de emergência é o
> estado dela agora. Confundir os dois numa reunião queima a credibilidade do time.

---

## 2 · O que o time trouxe, conferido

| Afirmação do time | Veredito |
|---|---|
| Forquilha I, II e III são da Vale, no complexo da mina Fábrica | ✅ **Confere.** As três estão em Ouro Preto, Vale S.A., a oeste do município (long. −43,83 a −43,86), que é a região de Miguel Burnier |
| As três em processo de descaracterização | ✅ **Confere.** `FASE_DE_VIDA` = "Em descaracterização" nas três |
| Conclusão prevista até 2035 | 🟡 **Não verificável aqui.** O SNISB não traz prazo de descaracterização |
| Forquilha II e III em nível 2; Forquilha I reduzida para 1 em ago/2026 | 🟡 **Não verificável aqui** — o SNISB não traz nível de emergência. Fica para o SIGBM |
| Barragem de Doutor, perto do distrito de Antônio Pereira | ✅ **Confere.** Vale S.A., em −20,2904 / −43,4905 — a poucos quilômetros de Antônio Pereira |
| Doutor encerrou operação em 2019, descaracterização até 2029 | 🟡 Fase confere ("Em descaracterização"); as **datas** não estão no SNISB |

### O que faltava

| | |
|---|---|
| **Forquilha IV e V** | Também existem, também da Vale, ambas **desativadas** e ambas com **dano potencial ALTO**. A IV tem **105 m** — é a mais alta de Ouro Preto |
| **Timbopeba** | Vale, **65 m**, 26,39 hm³, DPA alto, **em OPERAÇÃO** (não em descaracterização), em −20,2705 / −43,4962 — **mais perto de Antônio Pereira que a própria Doutor** |
| **Água Fria** | Topazio Imperial, **risco ALTO e DPA ALTO**, em descaracterização |
| **Alemães e Baias da UTM II** | Gerdau Açominas, DPA alto |
| **Barragem Marzagão** | Hindalco, 58 m, DPA alto |

---

## 3 · O retrato dos dois municípios

| | Ouro Preto + Mariana |
|---|---|
| Barragens cadastradas | **52** |
| Com **dano potencial ALTO** | **27** |
| Com **categoria de risco ALTO** | **5** |
| Em descaracterização | 13 |
| Em operação | 33 |

### 🔴 As cinco de risco alto — são estas que importam

| Barragem | Município | DPA | Fase | Altura |
|---|---|---|---|---|
| **Forquilha I** | Ouro Preto | Alto | Em descaracterização | 94,44 m |
| **Forquilha II** | Ouro Preto | Alto | Em descaracterização | 94,3 m |
| **Forquilha III** | Ouro Preto | Alto | Em descaracterização | 77 m |
| **Água Fria** | Ouro Preto | Alto | Em descaracterização | 34 m |
| **Xingu** | Mariana | Alto | Em descaracterização | 72 m |

**Quatro das cinco estão em Ouro Preto.** Todas as cinco em descaracterização — o que quer
dizer que estão sendo desmontadas, não que o risco acabou.

### Dano potencial alto em Ouro Preto

| Barragem | Empreendedor | Risco | Fase | PAE | Altura | lat, lon |
|---|---|---|---|---|---|---|
| **Forquilha IV** | Vale | Baixo | Desativada | Sim | 105 m | −20,3948 / −43,8516 |
| **Forquilha V** | Vale | Baixo | Desativada | Sim | 99,2 m | −20,3950 / −43,8397 |
| **Forquilha I** | Vale | **Alto** | Em descaract. | Sim | 94,44 m | −20,4061 / −43,8557 |
| **Forquilha II** | Vale | **Alto** | Em descaract. | Sim | 94,3 m | −20,4083 / −43,8518 |
| **Doutor** | Vale | Baixo | Em descaract. | Sim | 79,98 m | −20,2904 / −43,4905 |
| **Forquilha III** | Vale | **Alto** | Em descaract. | Sim | 77 m | −20,4109 / −43,8366 |
| **Timbopeba** | Vale | Baixo | **Operação** | Sim | 65,24 m | −20,2705 / −43,4962 |
| **Alemães** | Gerdau Açominas | Baixo | Operação | Sim | 61 m | −20,4231 / −43,7527 |
| **Marzagão** | Hindalco | Baixo | — | Sim | 58 m | −20,3996 / −43,5413 |
| **CGH Caboclo** | Maynart Energética | Baixo | Operação | **não decl.** | 45 m | −20,4950 / −43,4828 |
| **Água Fria** | Topazio Imperial | **Alto** | Em descaract. | Sim | 34 m | −20,4474 / −43,6438 |
| **CGH Cachoeira dos Prazeres** | Maynart Energética | Baixo | Operação | **não decl.** | 24 m | −20,4772 / −43,4467 |
| **Baias da UTM II** | Gerdau Açominas | Baixo | Operação | Sim | 22 m | −20,4546 / −43,7772 |
| **Área IX** | Vale | Baixo | Em descaract. | Sim | 13,01 m | −20,4123 / −43,8789 |

### Dano potencial alto em Mariana

| Barragem | Empreendedor | Risco | Fase | Altura | Capacidade |
|---|---|---|---|---|---|
| **Barragem de Germano** | Samarco | Baixo | Em descaract. | **163 m** | **130,5 hm³** |
| **Campo Grande** | Vale | Baixo | Em descaract. | 93,98 m | 20,59 |
| **Xingu** | Vale | **Alto** | Em descaract. | 72 m | 7,535 |
| **Cava do Germano** | Samarco | Baixo | Em descaract. | 51 m | 13,1 |
| **Nova Barragem de Santarém** | Samarco | Baixo | Operação | 48 m | 10,284 |
| **Barragem Eixo 1** | Samarco | Baixo | Em descaract. | 41 m | 0,173 |
| *(mais 7 estruturas menores)* | | | | | |

> **Germano tem 163 metros e 130,5 hm³** — é a maior estrutura das duas cidades, por larga
> margem, e fica em Mariana.

---

## 4 · 🟡 Duas barragens de dano potencial alto sem PAE declarado

| Barragem | Empreendedor | Município |
|---|---|---|
| CGH Caboclo — Barragem Ribeirão da Cachoeira | Maynart Energética | Ouro Preto |
| CGH Cachoeira dos Prazeres — Barragem do Custódio | Maynart Energética | Ouro Preto |

São duas hidrelétricas, não barragens de rejeito, fiscalizadas pela **ANEEL**.

> ### ⚠️ Como falar disso, e como NÃO falar
>
> O campo `POSSUI_PAE` vem vazio. Isso significa **"não declarado no SNISB"** — e **não**
> "não tem plano de emergência".
>
> **Nunca dizer** *"essas barragens não têm plano"*. Seria acusação sem prova, contra
> empresa com nome e CNPJ, e destruiria a credibilidade do projeto no primeiro contato
> institucional.
>
> **Dizer assim:** *"no sistema nacional, duas estruturas de dano potencial alto em Ouro
> Preto aparecem sem PAE declarado. Vale perguntar à ANEEL e ao empreendedor se é lacuna
> de cadastro ou de plano."*
>
> Essa é uma pergunta útil e defensável. A outra frase é um processo.

---

## 5 · Por que isso muda o projeto

### 5.1 Ouro Preto fecha as três camadas do produto

| Camada | Em Ouro Preto |
|---|---|
| Turismo | Vive disso |
| Encosta / deslizamento | Mais áreas de risco mapeadas do Brasil |
| **Barragem** | **27 estruturas de dano potencial alto nas duas cidades · 4 das 5 de risco alto em Ouro Preto** |

Era o único 🟡 de Ouro Preto na tabela de decisão do [20 · Caminhos](20-caminhos.md).
**Deixou de ser.**

### 5.2 Antônio Pereira tem duas, não uma

O time lembrou de Doutor. Mas **Timbopeba está mais perto, tem 65 m, e está em operação**,
enquanto Doutor está sendo desmontada. Para a tela do mapa, Antônio Pereira aparece entre
duas estruturas, não ao lado de uma.

### 5.3 O mapa já tem o que precisa para existir

52 pontos com coordenada, nome, empreendedor, altura, risco e dano potencial. **A Fase 2 do
plano está destravada para a camada de barragem.** O que ainda falta é ZAS e ponto de
encontro — que dependem do PAEBM.

---

## 6 · O que já sabemos de Ouro Preto, em um lugar só

| | | Fonte |
|---|---|---|
| População | **74.821** | IBGE, Censo 2022 — ✅ verificado |
| Área | 1.245,9 km² | IBGE |
| Altitude | ~1.179 m | 🟡 imprensa |
| Áreas de risco geológico | Maior número mapeado do Brasil · SGB 2016: ~313 áreas, 882 domicílios em risco alto/muito alto, ~3.006 pessoas · PMRR 2023: 184 setores | SGB/CPRM · PMRR |
| CFEM | R$ 10.237.678,29 num relatório mensal (ago/2025) | ANM |
| **Barragens** | **52 nos dois municípios · 27 DPA alto · 5 risco alto** | **SNISB — ✅ verificado** |
| Visitantes/ano | 🔴 **Não usar.** 300 mil a 1,5 mi, nenhuma fonte oficial | — |
| Emprego em turismo | ~6 mil pessoas | Prefeitura, via imprensa |
| Clima | 168 noites abaixo de 15 °C · mín. 4,2 °C · dez 249 mm, jul 9 mm | ERA5 — ✅ verificado |
| Fauna | 117 *Bothrops* · 7 *Phoneutria* · 0 *Crotalus*, *Micrurus*, *Tityus* | GBIF — ✅ verificado |

---

## 7 · O que ainda falta verificar

| # | O quê | Onde | Status |
|---|---|---|---|
| 1 | **Níveis de emergência** (NE-1/2/3) das Forquilha e demais | **SIGBM / ANM** — não está no SNISB | 🔴 Aberto |
| 2 | **As ZAS de Forquilha II e III estão evacuadas? Há gente removida?** | KMZ do PAEBM — inventário de edificações | ✅ **Respondido em [32](32-geodados-paebm.md).** Nas Forquilhas, 16 evacuadas + 15 desativadas de 34, **2 ainda ocupadas**. No Doutor, 494 de 564 evacuadas e **1 ocupada em processo judicial** |
| 3 | PAEBM de Forquilha, Doutor, Timbopeba, Germano — com **ponto de encontro de comunidade** | `vale.com/esg/paebm` → `valpaebmstorage.blob.core.windows.net` | ✅ **Baixados.** 75 pontos de encontro com coordenada e 503 trechos de rota de fuga em `dados/mapa/` — [32](32-geodados-paebm.md) |
| 4 | Prazos de descaracterização (2029 e 2035) | SIGBM · comunicado das empresas | 🟡 |
| 5 | As duas CGH sem PAE declarado: lacuna de cadastro ou de plano? | ANEEL · empreendedor | 🟡 |
| 6 | Ouro Preto tem PLANCON de barragem? | LAI à Defesa Civil municipal — [28 · PLANCON](28-plancon-municipal.md) | 🔴 |

> **A regra continua:** nada entra em apresentação sem a fonte do lado. O que veio do SNISB
> pode ir com ✅. O nível de emergência **não pode**, até o SIGBM confirmar.

**Fechado em 06/12/2026:** os itens 2 e 3 saíram do vermelho. O portão da Fase 0 está
aberto — ver [32 · A geometria oficial do risco](32-geodados-paebm.md), que também
derruba a premissa de que o morador da ZAS de Ouro Preto é o nosso usuário: ele não mora
mais lá. O usuário é quem passa.

---

## Fontes

- **SNISB / ANA** — serviço geoespacial público, consultado em 06/12/2026.
  52 barragens em Ouro Preto e Mariana, com coordenada.
  [portal1.snirh.gov.br](https://portal1.snirh.gov.br/server/rest/services/SNISB/Barragens_SNISB/MapServer/0) ·
  [portal SNISB](https://www.snisb.gov.br/consultar-barragem/)
- Script e dado bruto: [`dados/barragens.py`](../dados/barragens.py) ·
  [`dados/barragens-op-mariana.json`](../dados/barragens-op-mariana.json)
- Níveis de emergência e prazos de descaracterização: **informação do time, 06/12/2026**,
  ainda não verificada no SIGBM
- IBGE Censo 2022 · ANM CFEM · SGB/CPRM · PMRR 2023 · GBIF · ERA5 — ver
  [24 · Camada de dados](24-camada-de-dados.md) e [REFERENCIAS.md](REFERENCIAS.md)
