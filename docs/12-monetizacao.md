# 12 · Monetização

> *"Como poderíamos monetizar?"* — resposta curta: **quem paga é quem tem obrigação legal,
> não quem usa.** Morador nunca paga. Turista provavelmente nunca paga. Mineradora e
> prefeitura pagam, e pagam bem, se o produto provar que reduz risco delas.

---

## 1. Unit economics — o número que muda tudo

Mensagem *utility* no WhatsApp Business API no Brasil (tabela vigente em 2026):

| Tipo de mensagem | Preço |
|---|---|
| **Utility / autenticação / serviço** | **R$ 0,0350** por mensagem entregue |
| Com desconto por volume | até **R$ 0,0263** (descontos de 5% a 25%) |
| Marketing | R$ 0,3217 |
| Mensagens de serviço (resposta na janela de 24h) | **1.000 grátis/mês por número**, depois R$ 0,0350 |

> ⚠️ As fontes divergem sobre a regra de mensagens de serviço e sobre reajustes previstos.
> Confirme na tabela oficial da Meta antes de fechar preço com cliente.
> **E a tabela já mudou duas vezes desde 2025** — nunca assine contrato de preço fixo
> plurianual sem cláusula de repasse.

### Custo de operar uma cidade de 10.000 moradores cadastrados

| Item | Volume/mês | Custo/mês |
|---|---|---|
| Mensagens utility (4 por morador: 1 aviso + 1 quiz + 2 informes) | 40.000 | **R$ 1.400** |
| Infra (servidor, banco, storage) | — | R$ 150 – 400 |
| Geocodificação (só no cadastro, uma vez) | — | ~R$ 0 com Nominatim próprio |
| Provedor de WhatsApp API (BSP) | — | R$ 0 – 500 *(varia muito; há opções sem mensalidade)* |
| **Total** | | **≈ R$ 1.550 – 2.300/mês** |

**Custo por morador atendido: cerca de R$ 0,16 a R$ 0,23 por mês.**

Isso é o dado mais importante do modelo de negócio. Significa que:
- um piloto completo de 12 meses custa de R$ 18 a 28 mil em custo direto;
- a margem bruta de um contrato de R$ 60 mil/ano é superior a 60%;
- **dá para rodar o piloto inicial do próprio bolso se for preciso.** O time não está
  bloqueado por dinheiro — está bloqueado por acesso e trabalho de campo.

---

## 2. As fontes de receita, em ordem de atratividade

### 🥇 1. Mineradora — contrato de apoio ao PAEBM
**Melhor ticket, melhor encaixe, ciclo mais longo.**

**O que se vende:** não "um app". Vende-se **cumprimento de obrigação com evidência auditável**:

| Entregável | Obrigação que atende |
|---|---|
| Cadastro georreferenciado dos moradores da ZAS, com mobilidade reduzida | Conhecimento da população exposta |
| Rota individual entregue e confirmada por morador | "Divulgação e treinamento para comunidades potencialmente afetadas" |
| Módulo de simulado com convocação, check-in e relatório | Exercício simulado prático anual com a população |
| Relatório de eficácia do simulado | Insumo da revisão do PAEBM |
| Canal complementar de alerta, auditável | "Outros mecanismos de alerta de efetividade comprovada" |

**Precificação sugerida:**

| Modalidade | Valor |
|---|---|
| Implantação por barragem/comunidade (setup, cadastro de campo, validação de rotas) | **R$ 40.000 – 90.000** (uma vez) |
| Operação anual por comunidade | **R$ 36.000 – 120.000/ano** |
| Pacote de simulado (preparação, execução, relatório) | **R$ 15.000 – 30.000** por evento |

**Justificativa do preço:** a Vale declarou US$ 1,7 bilhão em investimento socioambiental e
institucional em 2025; a Fundação Vale, R$ 88,9 milhões em 43 municípios. Um contrato de
R$ 100 mil é 0,1% do que uma fundação dessas aplica em um ano. **O valor não é a barreira —
procurement e homologação de fornecedor são.**

**Cuidado inegociável:** contratar com a mineradora não pode significar que a marca seja da
mineradora. Ver [09 · Análise crítica](09-analise-critica.md), risco 8.

### 🥈 2. Prefeitura — SaaS municipal via CPSI
**Melhor caminho de entrada, ticket menor, ciclo médio.**

O **Contrato Público para Solução Inovadora** (LC 182/2021) existe exatamente para isto:
teto de R$ 1,6 milhão, até 12+12 meses, contratação simplificada, **sem exigir empresa
consolidada nem atestado de capacidade técnica**, e com contrato de fornecimento posterior
de até 5× o teto. A média nacional praticada é de ~R$ 807,7 mil, e há exemplos municipais
de até R$ 600 mil na fase experimental — ou seja, **um piloto de R$ 80 a 150 mil é pequeno
e passa fácil.**

**Precificação sugerida (por município/ano):**

| Porte | População | Valor anual |
|---|---|---|
| Pequeno | até 20 mil | R$ 18.000 – 30.000 |
| Médio | 20 – 100 mil | R$ 36.000 – 72.000 |
| Grande | acima de 100 mil | R$ 90.000 – 200.000 |

Fonte de recursos do município: orçamento da Defesa Civil, **CFEM** (62% dos municípios
mineiros arrecadaram em 2025), emenda parlamentar, convênio estadual.

> ⚠️ Antes de afirmar a um prefeito que ele "pode pagar com CFEM", confirme a regra de
> aplicação na Lei 8.001/1990 e com o TCE-MG. Não verifiquei essa vinculação.

### 🥉 3. Governo estadual / consórcio intermunicipal
Contrato único cobrindo N municípios. Ticket alto, ciclo longo, mas é o que faz o negócio
escalar sem multiplicar o esforço comercial. **Alvo do ano 3, não antes.**

### 4. Editais e fomento (ano 1)
Não é receita recorrente, mas é o que paga o piloto.
Ver [13 · Financiamento](13-financiamento.md).

### 5. Turismo — licenciamento da ficha de lugar
**Trilha paralela, financiada por outro bolso. Começa em 2027, não em 2029.**

Quem paga: **prefeitura, secretaria de turismo, fundo municipal de turismo (COMTUR), parque
e operadora de turismo de aventura.** Nunca o turista — ver abaixo.

Há precedente de compra pública: Jaboticatubas (MG) abriu pregão para app de rotas de
cicloturismo; circula modelo de termo de referência para *"locação de sistema de IA com
comunicação via WhatsApp para informar turistas"*; e Araras (SP) obteve seu app por parceria
acadêmica com a Fatec — precedente direto do caminho UFOP.

| Cliente | Ticket |
|---|---|
| Município pequeno turístico | R$ 500 – 1.500/mês |
| Município médio / estância turística | R$ 1.500 – 4.000/mês |
| Parque ou operadora de aventura | R$ 300 – 1.200/mês |
| **Pacote de evento** (Carnaval, Semana Santa, Festival de Inverno) | **R$ 8.000 – 25.000 por evento** |
| Contrato de circuito turístico ou consórcio | R$ 5.000 – 15.000/mês |

**A oferta de evento é a mais promissora para começar:** é pontual, tem verba própria, tem
urgência de segurança, repete todo ano no calendário, e é o momento em que Defesa Civil,
Turismo e Saúde decidem juntos. Ver a seção de convergência em
[05 · Inteligência de lugar](05-inteligencia-de-lugar.md).

**Gancho regulatório do turismo de aventura** (mais fraco que o da mineração, mas real e
endurecendo): Decreto 7.381/2010, ABNT NBR 15331 / NBR ISO 21101, e o PL 3096/2026, que
propõe regras nacionais de segurança com seguro obrigatório. Apenas **7 empresas brasileiras**
têm sistema de gestão da segurança certificado — ou seja, conformidade baixíssima num
mercado cuja lei está apertando.

---

## 3. O que NÃO fazer

| Ideia tentadora | Por que não |
|---|---|
| **Vender dados dos moradores** | Inegociável. Mata o projeto, viola LGPD, e trai quem confiou o endereço de casa |
| **Anúncio para o morador** | Canal de emergência com publicidade perde credibilidade na hora |
| **Cobrar do morador** | O usuário mais vulnerável nunca paga. Não é só ética — é o que viabiliza a adesão |
| **Assinatura para o turista** | Dos 39.711 apps de viagem no iOS americano, **0,8% faturam mais de US$ 1.000/mês**; a categoria tem o maior cancelamento por "uso insuficiente". O turista é ótimo usuário e péssimo assinante |
| **Freemium com "rota premium"** | Monstruoso. A rota é a função que salva a vida |
| **Comissão de pousada/passeio na Camada 2** | Vira OTA pequena, compete com Booking e corrói a autoridade de segurança |
| **Vender para seguradora precificar risco** | Pode penalizar justamente o morador de área de risco. Reavaliar só com muita maturidade ética |

---

## 4. Projeção de receita (conservadora)

| Ano | Trilha desastre (núcleo) | Trilha turismo (paralela) | Total |
|---|---|---|---|
| **2027** | Edital + extensão. Piloto Barão de Cocais · R$ 0 – 80.000 | Ficha de Ouro Preto + 1 piloto de evento · R$ 0 – 25.000 | **R$ 0 – 105.000** |
| **2028** | 2 a 4 municípios (CPSI) + 1 mineradora · R$ 150 – 400 mil | 2 a 3 municípios turísticos + 2 eventos · R$ 40 – 120 mil | **R$ 190 – 520 mil** |
| **2029** | 8 a 15 municípios + 2 mineradoras · R$ 600 mil – 1,5 mi | 5 a 8 municípios + circuito · R$ 120 – 350 mil | **R$ 720 mil – 1,85 mi** |
| **2030** | Estado/consórcio + multirrisco · R$ 1,5 – 4 mi | Circuito regional + parques · R$ 300 – 800 mil | **R$ 1,8 – 4,8 mi** |

> A trilha de turismo é cerca de 20% da receita e **quase 0% do risco jurídico**. Seu papel
> no modelo não é tamanho — é **diversificar a fonte de verba, acelerar a vitrine pública e
> dar ao time um produto que roda na cidade onde ele mora.**

**Premissas explícitas:** ciclo de venda pública de 6 a 18 meses; time de 3 pessoas até 2028;
nenhuma captação de investimento; churn baixo (contrato público renova por inércia, e esse
é um raro ponto a favor do B2G).

**Ponto de equilíbrio:** com custo operacional de ~R$ 2 mil/mês por cidade e nenhum salário
no ano 1, o break-even de caixa chega com **2 a 3 municípios pagantes**. O break-even com
três salários dignos chega por volta de **8 a 12 municípios** — ano 3, no cenário bom.

---

## 5. O argumento de venda em uma frase

**Para a mineradora:**
> *"A norma exige que vocês provem que a comunidade da ZAS sabe para onde ir. Hoje vocês
> provam com lista de presença de simulado. Nós provamos com 4.000 moradores cadastrados,
> rota individual entregue e 78% acertando o ponto de encontro no teste de memória."*

**Para o prefeito:**
> *"Se romper, a primeira pergunta vai ser: o município avisou? Hoje o senhor não tem como
> responder. Com isso, o senhor tem relatório por bairro, com data e hora."*

**Para a Defesa Civil:**
> *"O senhor para de receber 200 ligações perguntando a mesma coisa."*
