# 07 · Dimensionamento de mercado

⚠️ Todos os números abaixo têm fonte e data em [REFERENCIAS.md](REFERENCIAS.md). Vários vêm
de reportagens que resumem relatórios oficiais e **misturam recortes diferentes**. Confira na
fonte primária antes de usar em proposta.

---

## 1. Barragens no Brasil

Relatório de Segurança de Barragens, ciclo mais recente disponível (base 2025):

| Indicador | Número |
|---|---|
| Barragens cadastradas no SNISB | **29.761** |
| Enquadradas na PNSB | **6.609** |
| Com DPA alto/médio **ou** categoria de risco alta | 6.609 (22% do total) |
| **Prioritárias** (dano potencial alto **e** risco alto, simultaneamente) | **213** |
| Dessas, do setor de **mineração** | **55** |
| Dessas, de abastecimento de água | 51 |

> Cuidado com o número 6.609: ele aparece em reportagens tanto como "barragens enquadradas
> na PNSB" quanto como "22% com DPA alto/médio ou CRI alto". São recortes distintos.
> Não misture os dois num slide.

### O que isso significa para o mercado

- **55 barragens de mineração prioritárias** é o núcleo duro. São as que têm PAEBM ativo,
  comunidade na ZAS, sirene instalada e simulado obrigatório. **Cada uma é um cliente
  potencial da mineradora que a opera.**
- **213 barragens prioritárias** no total é o mercado endereçável de "barragem crítica",
  somando mineração, abastecimento, energia e irrigação.
- **6.609 barragens na PNSB** é o teto teórico de longo prazo.

### Minas Gerais
Minas concentra a maior parte das barragens de rejeito críticas do país. A ANM publica
**boletim mensal** com os níveis de emergência — é a lista de prospecção mais atualizada que
existe, e é pública.

Caso vivo e documentado: a **Barragem Sul Superior**, da Vale, em Barão de Cocais, teve o
nível de emergência reduzido de 3 para 2 em agosto de 2024, mas **a ZAS permanece evacuada**,
e ela ainda constava em nível 2 no boletim de abril de 2026. A descaracterização está prevista
para 2029. Já a Norte Laranjeiras, no mesmo município, saiu do nível de emergência em
fevereiro de 2026.

---

## 2. População exposta

| Indicador | Número | Observação |
|---|---|---|
| Pessoas em áreas de risco no Brasil | **8,27 milhões** em 872 municípios | Base Censo **2010** — defasada |
| Estimativa acadêmica com CNEFE 2022 + mapeamento SGB | **3,85 milhões** | Metodologia diferente, não comparável |
| Atualização oficial com Censo 2022 | **ainda não publicada** | Atrasada por adequação de sigilo |

> **Use com cuidado.** O número de 8,27 milhões é de 2010 e é o que circula na imprensa como
> "9,5 milhões". Se você citar "milhões de brasileiros em área de risco" num pitch e alguém
> perguntar a fonte, a resposta honesta é "Censo 2010, atualização em andamento". Dizer isso
> antes de perguntarem aumenta credibilidade.

### Municípios sem preparo
Levantamento com a metodologia EW4All, respondido por 2.289 dos 5.570 municípios:
**3 em cada 10 não têm plano de contingência** para desastres climáticos; menos de 8% têm
plano para onda de calor. **Esse é o número mais forte do arsenal do projeto** — ele
descreve a lacuna que o produto preenche, e vem de estudo acadêmico recente.

### Setorização de risco geológico (SGB/CPRM)
- Mandato original: **821 municípios** setorizados.
- Compilação de terceiros (projeto BELUGA) aponta cobertura de **~1.600 municípios** e
  **~18.890 feições** na camada nacional, servida por ArcGIS REST.
- Exemplo de densidade: Manaus, atualização de 2025, **438 setores de risco**.

Isso define o mercado da Fase 3 (multirrisco): **da ordem de 800 a 1.600 municípios já têm
área de risco mapeada e georreferenciada** — ou seja, o dado de entrada do produto já existe,
de graça, para esse universo.

---

## 3. Dinheiro disponível

### CFEM — royalties da mineração
| Indicador | Valor |
|---|---|
| Arrecadação em Minas Gerais, 2025 | **~R$ 3,6 bilhões** |
| Participação do minério de ferro | ~86% (mais de R$ 3 bi) |
| Concentração | 74% em **10 cidades** |
| Municípios mineiros com arrecadação de CFEM em 2025 | **~62%** |
| Municípios na lista de "afetados" para divisão dos 15% (ciclo 2026/2027) | **2.472** |
| Maior arrecadador em MG | Conceição do Mato Dentro, ~R$ 425 milhões |

**Leitura comercial:** os municípios que mais precisam do Rota Segura são, em grande parte,
os mesmos que recebem mais CFEM. Dinheiro e necessidade estão no mesmo lugar — o que é raro
e é uma das melhores notícias para o projeto.

> ⚠️ Não encontrei confirmação de regra de **vinculação obrigatória** da CFEM a gestão de
> risco. Antes de afirmar que "a prefeitura pode usar CFEM para isso", confirme na Lei
> 8.001/1990 e nas orientações do TCE-MG. A informação circula, mas não a verifiquei.

### Investimento social das mineradoras
| Indicador | Valor |
|---|---|
| Vale — investimento socioambiental e institucional, 2025 | **US$ 1,7 bilhão** (US$ 0,8 bi em social e institucional) |
| Fundação Vale — projetos sociais, 2025 | **R$ 88,9 milhões** em 43 municípios |
| Vale — comunidades com relacionamento direto | 1.214 |
| Vale — programa de descaracterização de barragens a montante | US$ 5 bilhões até 2035 |

**Leitura:** um contrato anual de R$ 100 a 300 mil é **arredondamento** nesse orçamento, e é
transformador para o projeto. O desafio não é o valor — é entrar no processo de procurement.

### Compra pública municipal
Via CPSI: teto de R$ 1,6 milhão por contrato, média nacional praticada de ~R$ 807,7 mil,
exemplo municipal real de edital com até R$ 600 mil na fase experimental.
Um piloto de R$ 80 a 150 mil é pequeno, rápido e politicamente fácil.

---

## 4. TAM / SAM / SOM

Estimativas **grosseiras e de ordem de grandeza**, construídas com premissas explícitas para
poderem ser contestadas. Não são projeção de receita.

### TAM — mercado total endereçável
Todos os municípios brasileiros com área de risco mapeada **ou** barragem enquadrada na PNSB.

> ~1.600 municípios com setorização + universo de barragens da PNSB.
> Premissa de ticket médio municipal de R$ 30 mil/ano (média entre cidade pequena e média).
>
> **TAM ≈ R$ 48 milhões/ano** no segmento público municipal, mais o segmento
> de mineradoras (centenas de estruturas × ticket maior).

### SAM — mercado atingível
Municípios com **barragem de mineração crítica** e comunidade na ZAS, concentrados em MG, PA,
MT e MS, somados às mineradoras que as operam.

> ~55 barragens de mineração prioritárias + entorno, da ordem de **80 a 150 municípios**.
> Ticket combinado (prefeitura + mineradora) de R$ 50 a 200 mil/ano por território.
>
> **SAM ≈ R$ 8 a 25 milhões/ano.**

### SOM — o que dá para capturar em 3 anos
Com um time pequeno, saindo de Minas:

| Ano | Cidades | Receita estimada |
|---|---|---|
| 1 | 1 piloto (Barão de Cocais) | R$ 0 a 80 mil — provavelmente subsidiado por edital |
| 2 | 3 a 5 cidades no Quadrilátero | R$ 150 a 400 mil |
| 3 | 10 a 15 cidades + 1 contrato de mineradora | R$ 600 mil a R$ 1,5 milhão |

**O gargalo não é demanda — é capacidade de entrega e ciclo de venda pública.** Venda para
prefeitura leva de 6 a 18 meses. Isso precisa estar no plano desde já.

---

## 5. Mercado da Camada 2 (referência)

Segmento global de *personal safety app* e *travel risk management*: as estimativas
publicadas variam de **US$ 1 bilhão a US$ 4,5 bilhões** para 2026, com projeções de
crescimento de 13 a 16% ao ano. A dispersão entre relatórios é de até 4×, o que significa que
**nenhum deles deve ser citado como fato** — servem para indicar ordem de grandeza e tendência.

O dado mais útil não é o tamanho: é a **composição**. O dinheiro está em plataformas
corporativas vendidas a empresas que precisam proteger funcionários em viagem, não em
assinatura de turista. Reforça a conclusão de [05 · Inteligência de lugar](05-inteligencia-de-lugar.md).

---

## 6. Os cinco números para decorar

Para pitch, edital e conversa de elevador:

1. **55** barragens de mineração no Brasil são prioritárias — dano potencial alto e risco alto.
2. **3 em cada 10** municípios brasileiros não têm plano de contingência.
3. Na **ZAS**, por definição legal, **não há tempo para a autoridade chegar**.
4. Minas arrecadou **R$ 3,6 bilhões** de CFEM em 2025; 62% dos municípios mineiros receberam.
5. O Defesa Civil Alerta já disparou **7,1 bilhões de mensagens** — e nenhuma delas diz
   para onde a pessoa deve ir.

O número 5 é o pitch inteiro em uma frase.
