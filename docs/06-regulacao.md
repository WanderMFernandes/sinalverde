# 06 · Contexto regulatório

> Este é o documento mais importante para vender o projeto. **A obrigação legal é o motor
> comercial do Rota Segura.** Quem compra não compra por bondade: compra porque a norma
> manda e a fiscalização existe.

⚠️ **Antes de usar em proposta ou edital:** confira cada norma no texto consolidado vigente
(Planalto e portal da ANM). Parte do que está abaixo foi levantado a partir de documentos de
empresas e reportagens que citam as normas, e está marcado. Regulação de barragem mudou três
vezes desde 2020.

---

## 1. Segurança de barragens

### Lei 12.334/2010 — Política Nacional de Segurança de Barragens (PNSB)
Marco inicial. Cria a PNSB e o **SNISB** (Sistema Nacional de Informações sobre Segurança
de Barragens).

### Lei 14.066/2020 — a lei pós-Brumadinho
Altera a 12.334/2010 e endurece tudo. O que interessa ao projeto:

- Define **Zona de Autossalvamento (ZAS)**: *"trecho do vale a jusante da barragem em que não
  haja tempo suficiente para intervenção da autoridade competente em situação de emergência,
  conforme mapa de inundação"*. Literalmente: **quem está na ZAS se salva sozinho.** Essa
  definição é a razão de ser do produto.
- Define **Zona de Segurança Secundária (ZSS)**: a jusante da ZAS, onde há tempo de intervenção.
- Exige **PAEBM** (Plano de Ação de Emergência para Barragens de Mineração) quando há
  comunidade na ZAS.
- Proíbe barragem a montante e obriga descaracterização das existentes.

### Resolução ANM 95/2022 (alterada pelas Resoluções ANM 130/2023 e 175/2024)
É a norma operacional do PAEBM. Os pontos que viram funcionalidade:

| Exigência | Produto correspondente |
|---|---|
| Sistema de alerta na ZAS com sirenes **ou outros mecanismos de efetividade comprovada** | Abre espaço legal para canal complementar auditável |
| Rotas de fuga e pontos de encontro descritos e **sinalizados** | Cartaz com QR Code, cartão de rota, placas |
| **Exercício simulado prático** com a Defesa Civil e a população da ZAS | Módulo de simulado (F9) — convocação, check-in, relatório |
| Revisão do PAEBM quando o simulado indicar necessidade | Relatório do Rota Segura vira insumo da revisão |
| Em caso de ineficiência comprovada em simulado, instalação de **sistemas complementares** | Gatilho comercial direto |

> **Leia a última linha de novo.** Simulado que vai mal obriga complemento. O Rota Segura é,
> literalmente, um sistema complementar de alerta e orientação. Esse é o encaixe normativo
> mais limpo que o projeto tem, e é com ele que se abre conversa com gerência de barragem.
>
> *(Fonte: leitura de PAEBMs publicados por Hydro, Samarco, Anglo American e Gerdau, que
> citam a resolução. Confirmar no texto consolidado da ANM antes de afirmar em proposta.)*

### Jurisprudência
Decisão em ação civil pública contra a Vale determinou instalar na ZAS sistema de alarme com
sirenes, **programas de treinamento e divulgação para as comunidades potencialmente afetadas**
e exercícios simulados periódicos. "Treinamento e divulgação para comunidade" é, em termos
de produto, exatamente o que o Rota Segura faz.

### SIGBM e boletins da ANM
A ANM mantém o SIGBM e publica **boletim mensal de segurança de barragens de mineração**, com
os níveis de emergência (1, 2, 3) de cada estrutura. É fonte pública, mensal e nomeada
— serve tanto para prospecção comercial quanto como gatilho de conteúdo.

---

## 2. Proteção e defesa civil

### Lei 12.608/2012 — PNPDEC
Institui a Política Nacional de Proteção e Defesa Civil e o SINPDEC. Atribui ao **município**
o dever de identificar áreas de risco, manter sistema de alerta, organizar e orientar a
população, e manter plano de contingência.

> Na prática, **3 em cada 10 municípios brasileiros não têm plano de contingência** para
> desastres climáticos, segundo levantamento conduzido com a metodologia da iniciativa
> *Early Warnings for All*. Para planos específicos de onda de calor, menos de 8% têm.
> **Essa lacuna é o mercado.**

### Defesa Civil Alerta — cell broadcast
Em operação desde novembro de 2024, coordenado pela Defesa Civil Nacional e pela Anatel,
executado pelas operadoras.

- Toca como sirene mesmo no silencioso; a tela trava até a pessoa confirmar.
- **Sem cadastro e sem crédito** — é broadcast por antena, chega a quem está na área.
- Dois níveis: **severo** (ação preventiva) e **extremo** (risco imediato à vida).
- Escala: 1.768 notificações no 1º semestre de 2026 (contra 398 no mesmo período de 2025),
  alcançando 2.779 municípios; 7,1 bilhões de mensagens desde a criação.

### IDAP — Interface de Divulgação de Alertas Públicos
**O ponto de integração mais estratégico do projeto.**

O órgão municipal de Defesa Civil cadastra a ocorrência prevista no IDAP, plataforma do
MIDR, e é a partir daí que o alerta é disparado à população. Ou seja: **o agente municipal
já tem um fluxo de trabalho, e ele passa pelo IDAP.**

Implicação de produto: o Rota Segura não deve criar um segundo fluxo concorrente. Deve
**pendurar-se no IDAP** — quando o agente lança a ocorrência, o Rota Segura complementa o
aviso genérico com a instrução individual por bairro. Tratado em F14
([04 · Escopo funcional](04-escopo-funcional.md)).

### Canal oficial por SMS
Há também cadastro por SMS enviando o CEP para o **40199**, e cadastro por WhatsApp/Telegram
para informações da Defesa Civil. **Observação de produto:** o Rota Segura deve orientar o
morador a usar esses canais oficiais, não competir com eles. Posicionar-se como "o que
completa o alerta oficial" é mais seguro juridicamente e mais convincente comercialmente.

### Vulnerabilidade conhecida do sistema oficial
Em junho de 2026, um ataque com mensagens falsas tirou a plataforma de alerta do ar; a Anatel
informou que os alertas encaminhados pelas prestadoras se originam em plataforma própria da
Defesa Civil, e a Polícia Federal foi acionada.

Duas leituras, ambas úteis:
1. **Argumento de venda:** canal único é ponto único de falha. Redundância tem valor.
2. **Alerta para nós:** um canal de aviso é alvo. Autenticidade da mensagem, controle de
   quem dispara e trilha de auditoria **são requisitos de segurança desde o MVP**, não
   melhorias futuras.

---

## 3. Compra pública

### Lei 14.133/2021 — Nova Lei de Licitações
Base das contratações. Para o projeto, o que importa é que há caminhos sem concorrência
ampla para valores baixos e para solução inovadora.

### LC 182/2021 — Marco Legal das Startups · CPSI
**O veículo contratual desenhado para exatamente a situação de vocês.**

O **Contrato Público para Solução Inovadora (CPSI)** permite à administração contratar, por
licitação especial simplificada, uma solução inovadora em fase experimental.

| Parâmetro | Valor |
|---|---|
| Teto por contrato CPSI | **R$ 1,6 milhão** *(valor citado em materiais oficiais federais; um guia estadual menciona R$ 1,9 mi — confirmar o valor vigente)* |
| Prazo | Até 12 meses, prorrogável por mais 12 |
| Contrato de fornecimento posterior | Até **5×** o teto do CPSI (ordem de R$ 8 milhões) |
| Valor médio praticado no país | ~R$ 807,7 mil |
| Quem pode ser contratado | Pessoa física ou jurídica, isolada ou em consórcio — **não precisa ser startup formalizada** |

**Implicações práticas:**
- Não é preciso ter empresa grande, histórico ou atestado de capacidade técnica para
  participar. Isso derruba a barreira clássica de entrada no setor público.
- Um piloto de R$ 80 a 150 mil cabe folgadamente e é pequeno o bastante para passar sem
  fricção política.
- O contrato de fornecimento posterior é o que transforma piloto em receita recorrente.

### LGPD — Lei 13.709/2018
O Rota Segura trata **nome, telefone, endereço residencial e informação sobre mobilidade
reduzida**. O último é o mais delicado: informação sobre saúde é **dado pessoal sensível**,
com exigência reforçada.

Requisitos mínimos, desde o MVP:
- base legal explícita (consentimento do titular e, no contexto público, execução de
  política pública / proteção da vida);
- consentimento registrado, em linguagem simples, dentro do próprio WhatsApp;
- finalidade declarada e restrita: **orientação de emergência e nada mais**;
- minimização: não pedir CPF, não pedir renda, não pedir o que não for usar;
- prazo de retenção e caminho de exclusão a pedido;
- quem é controlador e quem é operador definido em contrato — em geral o **município é
  controlador** e o Rota Segura é **operador**. Isso precisa estar escrito;
- trilha de auditoria de quem disparou o quê, para quem e quando.

> Isto não é burocracia opcional. Vazamento de uma lista de moradores de área de risco com
> indicação de quem não consegue andar é um incidente grave, e encerraria o projeto.

---

## 4. Contexto internacional que ajuda no discurso

A ONU lançou em 2022 a iniciativa **Early Warnings for All (EW4All)**, com a meta de que
toda pessoa no planeta esteja protegida por sistema de alerta antecipado **até o fim de 2027**,
com plano de ação de US$ 3,1 bilhões em cinco anos sobre quatro pilares: conhecimento do
risco, observação, **disseminação e comunicação do aviso**, e **preparação e resposta**.

**Os dois últimos pilares são exatamente o escopo do Rota Segura.** Isso é útil em edital
internacional, em edital federal e em conversa com área de ESG — ancora o projeto numa
agenda global com prazo e com dinheiro, não numa ideia solta de estudantes.

---

## Resumo: onde está a alavanca

| Alavanca | Força | Quem paga por causa dela |
|---|:---:|---|
| Res. ANM 95/2022 — simulado e sistema complementar | 🟢 Alta | Mineradora |
| Lei 14.066 — PAEBM e ZAS | 🟢 Alta | Mineradora |
| Lei 12.608 — dever municipal + 30% sem plano | 🟡 Média | Prefeitura |
| CPSI (LC 182/2021) | 🟢 Alta *(como caminho, não como motivo)* | Prefeitura |
| EW4All / agenda ONU 2027 | 🟡 Média | Edital, ESG |
| Responsabilização pós-desastre | 🟢 Alta *(motivador silencioso)* | Ambos |
