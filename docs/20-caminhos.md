# 20 · Os caminhos possíveis

> Síntese de decisão, escrita em 04/12/2026 depois da análise do PROX.
> Documento para o time ler junto e escolher. Não é recomendação única — são opções reais,
> com o preço de cada uma.

---

## O reenquadramento que organiza tudo

Depois do PROX, a conclusão mais útil não é sobre concorrência. É sobre **o que o produto
realmente é.**

O PROX tem Cemig, IBRAM, Vale, Samarco, governo de MG, sete anos e uma empresa de tecnologia
competente. Chegou a 10 mil+ instalações para 536 barragens. **Software de alerta, sozinho,
não resolve este problema** — e isso já foi provado por quem tinha todo o dinheiro para
provar o contrário.

O que ninguém tem é a resposta à pergunta que a norma faz:

> **"Prove que a população da ZAS sabe o que fazer."**

A Resolução ANM 95/2022 exige simulado prático com a população, exige revisão do PAEBM
quando o simulado indicar, e prevê sistemas complementares quando se comprova ineficiência.
Hoje isso se "prova" com lista de presença.

**O produto não é o bot. É a evidência de preparo.** O software existe para que três pessoas
consigam produzir essa evidência para uma cidade inteira.

Esse reenquadramento muda quem vocês são: deixam de ser um time de ADM tentando competir em
tecnologia com a Venidera — e passam a ser as únicas pessoas dispostas a ir de casa em casa
na ZAS. **Isso não é fraqueza disfarçada. É a única parte do problema que dinheiro não
resolve sozinho.**

---

> ## ⚠️ Revisão de 04/12/2026
>
> O time apontou a restrição real: **sem orçamento, sem apoio definido, e com necessidade de
> algo para mostrar.** Com isso, a ordem recomendada no fim deste documento mudou — o
> **MVP demonstrável vem antes do diagnóstico de campo**, e as perguntas do diagnóstico
> passam a morar **dentro do produto** em vez de virar uma pesquisa à parte.
>
> O conteúdo dos caminhos abaixo continua válido. O que mudou foi a sequência.
> Ver [21 · MVP sem orçamento](21-mvp-sem-orcamento.md).

## Caminho 0 · O diagnóstico — vender antes de construir

**O que é:** um levantamento de campo, feito por vocês, numa comunidade da ZAS.
*"Raio-X do preparo da Zona de Autossalvamento."*

Questionário curto, 100 a 200 moradores, respondendo:
- Você sabe qual é o seu ponto de encontro? *(e aí: acerta ou não acerta)*
- Por onde você sairia? Já percorreu esse caminho?
- Tem o aplicativo PROX instalado?
- Tem WhatsApp?
- Alguém na casa precisa de ajuda para andar?
- Já participou de simulado?

**Por que isto vem antes de tudo:**

| | |
|---|---|
| **Não exige uma linha de código** | É trabalho de ADM: pesquisa, campo, análise. Está no domínio de vocês |
| **É vendável sozinho** | Mineradora precisa avaliar eficácia de simulado; prefeitura precisa saber quem está exposto |
| **Gera a linha de base** | Sem ela, nenhum resultado futuro é demonstrável |
| **Abre a porta da Defesa Civil** | Chegar oferecendo dado é diferente de chegar pedindo PAEBM |
| **É a prova do problema** | *"X% dos moradores da ZAS não sabem o ponto de encontro"* é o primeiro slide de tudo |
| **Testa a hipótese do PROX** | Se a penetração for alta, o diagnóstico de vocês muda — e melhor descobrir agora |
| **Vira TCC e artigo** | Mesmo que o negócio não ande |

**Custo:** alguns sábados e transporte. **Risco:** praticamente zero.
**Ticket possível:** R$ 5.000 a 20.000 se contratado por mineradora ou prefeitura;
R$ 0 se for extensão universitária — e ainda assim vale.

> Este é o único item desta lista que **não tem contra-argumento**. Faça-se ele primeiro,
> independentemente de qual dos caminhos abaixo o time escolher.

---

## Caminho A · Conformidade de simulado para mineradora
**O núcleo. Maior ticket, ciclo mais longo.**

Vender à mineradora o pacote que a Resolução ANM 95/2022 exige e que ela hoje entrega mal:
cadastro georreferenciado da ZAS, rota individual entregue e confirmada, convocação e
check-in de simulado, relatório de eficácia, e o canal de WhatsApp como sistema complementar.

| | |
|---|---|
| **Quem paga** | Vale, Anglo, CSN, Gerdau, Samarco — área de barragens ou relacionamento com comunidade |
| **Ticket** | R$ 40–90 mil de implantação, R$ 36–120 mil/ano, R$ 15–30 mil por simulado |
| **Por que ganha do PROX** | O PROX não tem operação de campo, não mede memória e não produz evidência de simulado. A própria Cemig diz que ele não substitui o PAEBM |
| **O que trava** | Procurement lento, homologação de fornecedor, exige CNPJ, seguro e LGPD formalizada |
| **O que mata** | *"Já temos o PROX e é de graça"* — respondido com o diagnóstico do Caminho 0 |
| **Chance realista** | 🟡 Média — alto valor, mas 12 a 18 meses até assinar |

---

## Caminho B · Parceria em vez de concorrência
**O mais rápido, o mais barato de testar, e o menos explorado.**

Procurar **Mining Hub, Venidera ou IBRAM** e se posicionar como a última milha que falta ao
PROX: o canal sem download e a operação de campo.

| | |
|---|---|
| **Custo de descobrir** | Um e-mail e uma reunião |
| **Ganho** | Credibilidade, acesso à indústria inteira, possível contrato ou piloto conjunto |
| **O Mining Hub existe para isso** | É hub de inovação aberta em mineração; recebe projeto externo por definição |
| **Risco** | Virar funcionalidade de outro produto e perder autonomia. Eles podem só copiar a ideia |
| **Mitigação** | Ir com o diagnóstico na mão, não com a ideia. Dado é mais difícil de copiar do que conceito |
| **Chance realista** | 🟢 Alta de conseguir conversa · 🟡 Média de virar algo |

> **Faça este caminho em paralelo a qualquer outro.** O custo é um e-mail e a informação
> que volta — mesmo num "não" — vale meses de especulação.

---

## Caminho C · Multirrisco municipal (sair de barragem)
**O maior mercado, o cliente mais pobre.**

Atacar os **3 em cada 10 municípios sem plano de contingência**, com deslizamento e enchente,
usando a setorização do SGB/CPRM que já existe de graça para 800 a 1.600 municípios.

| | |
|---|---|
| **Quem paga** | Prefeitura, via CPSI (teto R$ 1,6 mi, média nacional R$ 807 mil) |
| **Ticket** | R$ 18–72 mil/ano por município |
| **Por que é bom** | Universo 5× maior que barragem; o PROX é centrado em barragem via empresas; barragem tem prazo de validade (a Sul Superior descaracteriza em 2029) |
| **O que trava** | Município pequeno não tem dinheiro nem equipe; ciclo de 6 a 18 meses; troca de gestão |
| **Chance realista** | 🟡 Média — é o caminho de escala, mas é lento e exige volume de vendas |

---

## Caminho D · Inteligência de lugar e turismo
**O mais leve, o mais rápido de mostrar, o menor ticket.**

Ficha de lugar de Ouro Preto e Mariana como página web, piloto de evento num feriado grande,
financiado por COMTUR / MTur / Sebrae.

| | |
|---|---|
| **Quem paga** | Secretaria de Turismo, fundo municipal de turismo, parque, operadora |
| **Ticket** | R$ 500–4.000/mês · R$ 8–25 mil por evento |
| **Por que é bom** | Pote de verba separado; sem dado sensível nem risco de vida; roda na cidade onde vocês moram; vitrine pública rápida |
| **O que trava** | **Destinos Inteligentes** já está em 80+ cidades e 6 estados; turismo paga pouco |
| **Onde sobra espaço** | Na interseção: **risco e segurança para quem não conhece o lugar** — que nem o PROX nem o Destinos Inteligentes fazem |
| **Chance realista** | 🟢 Alta de sair do papel · 🔴 Baixa de sustentar o time sozinho |

---

## Caminho E · Acadêmico e de impacto, sem empresa
**O piso. E um piso respeitável.**

Projeto de extensão da UFOP + TCC + artigo + uma cidade atendida de verdade, sem CNPJ,
sem contrato, sem concorrer com ninguém.

| | |
|---|---|
| **Custo** | Baixo. Bolsa de extensão e IC cobrem |
| **Entrega** | Impacto real numa comunidade, produção acadêmica, currículo, carta da Defesa Civil |
| **O que não entrega** | Renda |
| **Chance realista** | 🟢 Alta |

> **Este caminho não é o prêmio de consolação.** Dos cenários em
> [09 · Análise crítica](09-analise-critica.md), ele é o desfecho mais provável (~50%), e
> entrega impacto real. O erro seria cair nele sem ter escolhido — e descobrir só no fim.

---

## Comparação

| | Ticket | Velocidade | Risco | Depende de código | Compete com |
|---|---|---|---|---|---|
| **0 · Diagnóstico** | R$ 5–20 mil | ⚡ Semanas | 🟢 Mínimo | ❌ Não | Ninguém |
| **A · Simulado / mineradora** | R$ 40–120 mil/ano | 🐢 12–18 meses | 🟠 Médio | ✅ Sim | PROX (de lado) |
| **B · Parceria** | ? | ⚡ Semanas p/ testar | 🟢 Baixo | ❌ Não | — |
| **C · Multirrisco municipal** | R$ 18–72 mil/ano | 🐢 6–18 meses | 🟠 Médio | ✅ Sim | Pouca gente |
| **D · Turismo** | R$ 6–48 mil/ano | 🏃 Meses | 🟢 Baixo | 🟡 Pouco | Destinos Inteligentes |
| **E · Acadêmico** | R$ 0 | 🏃 Meses | 🟢 Baixo | ❌ Não | Ninguém |

---

## A recomendação

**Não escolher um. Escolher uma combinação, nesta ordem:**

```
AGORA              MVP demonstrável, R$ 0, sem permissão de ninguém
(dez – jun)        └── com as 3 perguntas do diagnóstico embutidas
                   E · Abrir extensão na UFOP (garante o piso)
                            │
                            ▼
COM A DEMO         B · E-mail para Mining Hub / IBRAM / Venidera
PRONTA                  (taxa de resposta é outra com um link funcionando)
(jun – set)        0 · O dado do diagnóstico já se acumulou sozinho
                            │
                            ▼
DECISÃO            Com demonstração e dado na mão, escolher:
(set/2027)         A (mineradora, alto ticket)  ou
                   C (municípios, escala)
                            │
                            ▼
PARALELO           D · Ficha de Ouro Preto nos fins de semana
                   (vitrine, verba separada, zero risco)
```

**A lógica mudou:** com orçamento zero e sem apoio definido, nada melhora mais as chances do
que **ter algo funcionando para mostrar**. Ninguém marca reunião para ver slide; marca para
ver algo rodando. E o diagnóstico não desaparece — ele vira três perguntas dentro do
produto, coletando dado a cada pessoa que testa, sem custo e sem virar projeto à parte.

**O que decidir em setembro de 2027:** se a penetração do PROX for baixa e o desconhecimento
do ponto de encontro for alto — que é a hipótese —, o Caminho A fica forte. Se o PROX
estiver bem adotado, C ou D passa à frente.

---

## A única coisa que não é caminho

Construir um aplicativo de alerta de risco e esperar que as pessoas baixem.

Isso já foi feito, com Cemig, IBRAM, Vale, Samarco e o governo de Minas atrás, por sete
anos. Deu 10 mil downloads.
