# 43 · Balanço de dezembro e o plano de 2027

> Escrito em 19/12/2026, depois de oito dias sem tocar no código, a pedido do Wander.
> Ampliado em 21/12 com o plano de 2027, que faltava: a primeira versão parava na reunião
> de janeiro e não dizia para onde o projeto vai depois dela.
> Objetivo: olhar de fora, dizer onde estamos de verdade, definir o que levar para o Fábio
> em janeiro, e traçar o ano.

---

## 1 · O que existe hoje, medido e não estimado

Verificado no banco publicado em 19/12/2026:

| | |
|---|---|
| Lugares no banco | **5** — Mariana (sede), Antônio Pereira, Catas Altas (sede), Kyoto, Cusco |
| Continentes | **3** — América do Sul, Ásia |
| Itens | **93** |
| Afirmações reais | **56** |
| Lacunas declaradas | **37 (40%)** |
| Moldes | **32**, em pt-BR, en e es |

Por lugar, a lacuna vai de **35%** (Mariana e Antônio Pereira) a **53%** (Kyoto). Em
11/12 a captação dos telefones de emergência derrubou Kyoto de 64% para 53% e Mariana de
40% para 35% — **a primeira vez que a gente mediu captação diminuindo ignorância, e não
apenas revelando-a.**

### O que está pronto e testado

- Esquema de `afirmacao` com `nivel` (1 mundial calculado · 2 nacional oficial · 3 campo
  nosso) e `licenca` com **três estados**: licença escrita por extenso, `None` que barra a
  publicação, e `FATO_PUBLICADO`.
- Motor de moldes em três idiomas, com dois testes estruturais que rodam limpos: nenhuma
  palavra proibida, nenhum artigo com gênero junto do encaixe.
- Mapa das dez categorias de risco com `RESPOSTA`, `SEM_RESPOSTA` e `ARMADILHA`, mais
  dois testes de integridade.
- Licença das cinco fontes **lida na origem**, com citação literal e URL.
- Skill de captação que sabe voltar de mãos vazias.
- Motor de mapa SVG em três zooms, modo 3D com exagero vertical sempre na tela, 606 rotas,
  mancha por barragem com cor própria.
- Relatório na tela, renderizando sem erro de console nos três idiomas.

**Custo de operação hoje: praticamente zero.** GitHub Pages estático, Python só com
biblioteca padrão. O único custo recorrente identificado em toda a pesquisa é a assinatura
comercial do Open-Meteo.

---

## 2 · O problema central: uma decisão morreu e ninguém a enterrou

Este é o achado deste balanço, e é mais específico do que "o projeto perdeu o rumo".

O `docs/42`, escrito no começo de dezembro, abre com **quatro decisões tomadas**. Três
continuam de pé. A primeira morreu:

| decisão do `docs/42` | estado em 19/12 |
|---|---|
| Escopo do banco: **mundial desde o começo** | ✅ de pé, e confirmado por Kyoto e Cusco funcionarem |
| **Só tranquiliza com número medido** | ✅ de pé, e validado por concorrente pagante |
| Público e idioma: **pt-BR, en e es ao mesmo tempo** | ✅ de pé, 32 moldes nos três |
| Quem paga primeiro: **turista, relatório de R$ 9,90** | ❌ **morta** |

Ela foi morta por três evidências independentes, todas produzidas por este projeto:

1. **A conta de volume do próprio `docs/42`** (C.2): R$ 9,90 exige ~20 mil relatórios por
   ano, ~1.667/mês, só para pagar um salário.
2. **A Hogarfax** (`docs/42` PARTE M): cobra **18× mais** pelas mesmas regras
   metodológicas, e faz ~566 relatórios/mês. Quem vende rigor cobra caro, e mesmo assim
   não faz o volume que a nossa conta exigia.
3. **A análise de quem economiza e quem financia** (17 e 19/12): o pagador real é
   institucional, e o `docs/13` já dizia isso desde o começo — *"o ano 1 não se paga com
   venda"*.

### E o mais importante: o `docs/23` já sabia

A parte incômoda deste balanço é que o roteiro da conversa com o Fábio, escrito **antes**
do `docs/42`, já continha a resposta inteira:

> *"o produto não é o bot — é a **evidência de preparo**. A Resolução ANM 95/2022 exige que
> a empresa comprove que a população da ZAS conhece a rota. Hoje essa comprovação é lista
> de presença de reunião. A gente entrega dado."*

E também já tinha corrigido o erro antes de ele ser cometido:

> *"pela nossa primeira análise, a gente quase descartou por achar que turista não paga.
> Estava errado: o turista não paga, mas **prefeitura, fundo de turismo, parque e operadora
> pagam** — pelos mesmos motivos legais que a mineradora paga na outra camada."*

Ou seja: o `docs/42` tomou, numa sentada, uma decisão que o `docs/23` já havia analisado e
descartado. E as conversas de 17 e 19/12 gastaram duas rodadas redescobrindo o que estava
escrito. **Lição de método, não de estratégia: antes de decidir, reler o que o próprio
repositório já decidiu.** Cinquenta documentos só valem se forem consultados.

### O que muda quando a decisão é formalmente revertida

Quase nada no código, e tudo na conversa. A arquitetura foi construída certa: os três
níveis e o banco de afirmações servem o morador da ZAS **e** o turista, porque a diferença
entre eles é profundidade de cobertura, não natureza do dado. Mariana tem Nível 3; Kyoto
tem só Nível 1; é o mesmo motor.

O que muda é **com quem se fala**. Não com turista, e sim com instituição.

---

## 3 · O que dezembro produziu de fato

Não foi código — foram três certezas que o projeto não tinha:

1. **A arquitetura está certa, e isso agora tem prova externa.** A Hogarfax cobra € 29,90,
   há nove meses, com 4,7 no Trustpilot, aplicando as nossas regras escritas com outras
   palavras: lacuna declarada, nunca verde por omissão, risco no lote e não na média do
   município, mancha nunca apresentada como fronteira legal. O maior risco conceitual do
   projeto — "esse rigor todo é preciosismo que ninguém paga" — está eliminado.
2. **O preço ao consumidor não fecha**, pelos três motivos acima.
3. **O modelo certo é app grátis ao público, financiado por instituição** — e a
   arquitetura estática já suporta isso, porque a operação custa perto de zero.

E duas lacunas nossas, descobertas ao olhar o concorrente:

- **O estado "verificar no local"** (azul, na Hogarfax). Hoje o banco só sabe dizer
  *sabemos* e *não sabemos*. Falta *"é sabível, mas só por você, aí"*. Tarefa #50.
- **O "escopo deste bloco"**: declarar, por bloco, o que ele *não* responde.

---

## 4 · Os riscos reais, em ordem

**1. Não há ninguém programando em tempo integral.** O próprio `docs/23` já registra isto
como *"a tarefa nº 1"*, e ela segue aberta. Todo o resto deste documento assume fins de
semana. Nenhum plano aqui sobrevive se essa linha não mudar.

**2. O projeto tem 50 documentos e 5 lugares no banco.** A proporção entre pesquisa e
captação está invertida. Dezembro inteiro produziu três commits de dado e nove de
documentação. Isso foi certo enquanto a arquitetura estava sendo decidida; a partir de
agora é sintoma.

**3. Nada foi mostrado a ninguém de fora.** O roteiro do `docs/23` foi escrito mas não há
registro de a chamada ter acontecido. Se ela não aconteceu, a reunião de janeiro é a
**primeira avaliação externa em quatro meses de trabalho**. Isso é um risco e uma
oportunidade: é muito material acumulado sem contato com a realidade.

**4. Seis decisões estão paradas esperando o Wander** — ODbL A+C, quem paga o Open-Meteo,
busca de lugar (#47), estado azul (#50), o produto imobiliário (#51) e, agora, a reversão
formal da decisão de preço. Três delas mudam o que se constrói em seguida.

**5. O nome.** O projeto se chama "Sinal Verde" em alguns documentos e "Rota Segura" em
outros. Não dá para bater na porta da EMBRAPII com dois nomes.

---

## 5 · A entrega de janeiro — pré-MVP

### O princípio: uma decisão, uma entrega técnica, uma demonstração

Capacidade real em janeiro, antes da reunião: **três a quatro dias de fim de semana**. O
escopo abaixo cabe nisso. Tudo que não está aqui está explicitamente fora.

### 5.1 · A decisão, escrita em uma página — *custo: zero código*

Reverter formalmente a decisão de preço no `docs/42` e registrar o modelo
instituição-financiadora. Isto vem **antes** de qualquer linha de código, porque muda o que
se mostra e para quem.

Dentro dela, a regra estrutural que impede o modelo de morrer quando o edital acaba:

> **O financiador paga pela expansão do banco, nunca pela operação do app.** Uma afirmação
> captada, com fonte, data, nível e licença, é permanente — e, se vencer, ela mesma diz que
> venceu. Um servidor que o edital paga morre no mês seguinte. Portanto o edital compra
> *"N municípios de cobertura de Nível 2"*, entregue e auditável, não *"um ano de aplicativo
> no ar"*.

### 5.2 · A entrega técnica — duas coisas, não dez

**a) O estado "verificar no local" (#50).** É barato — um campo na lacuna, um conjunto de
moldes nos três idiomas, uma renderização — e é o que transforma 40% de lacuna de fraqueza
em voz do produto. *"Não sabemos"* vira *"confirme na recepção onde é o ponto de encontro"*.
Na reunião, isso responde sozinho à pergunta "e o que vocês fazem quando não têm o dado?".

**b) Dez lugares brasileiros com Nível 2 real (recorte da #42).** Não vinte, e não
espalhados pelo mundo: **dez, no Brasil**. O motivo é concreto — a licença das fontes
brasileiras já foi lida na origem; Japão e Peru custaram um dia cada só de leitura de termos.
Dez lugares brasileiros é trabalho de captação, não de pesquisa. E quinze lugares no banco
(os 5 atuais + 10) é o primeiro número que permite dizer se 40% de lacuna é o normal ou foi
sorte — que é a pergunta aberta nº 9, a que trava a decisão de cobrança.

### 5.3 · O nome (#46), no mínimo viável

Um nome escolhido. Não identidade visual completa, não manual de marca: **um nome, e os dois
antigos aposentados nos documentos**. É pré-requisito de qualquer porta institucional.

### 5.4 · A demonstração — três minutos, um fluxo

A tela tem que provar uma coisa só, e é a coisa certa:

1. **Abrir Mariana.** Nível 3: a mancha por barragem, as 606 rotas, o ponto de encontro, o
   número de quanto o distrito está acima da mancha, o PAEBM citado e atribuído.
2. **Abrir Kyoto, no mesmo aplicativo.** Nível 1: altitude, clima, sismo, hospital mais
   próximo — e **53% de lacuna, declarada na tela**.
3. **Dizer a frase:** *"É o mesmo motor. A diferença entre as duas telas não é tecnologia, é
   cobertura — e a cobertura é exatamente o que a instituição financia."*

Esse contraste **é** o produto. Nenhum concorrente faz os dois: o PROX só faz o fundo, a
GeoSure e a Hogarfax só fazem a superfície, e nenhum dos três declara o que não sabe.

### 5.5 · O número para abrir a conversa

**Ouro Preto tem 168 noites por ano abaixo de 15 °C. Mariana, a 12 km, tem 101.**

Abrir com isso, e não com arquitetura. É medido, é da intuição da Leyene, nenhum app de
previsão responde (eles dizem o que acontece amanhã, não o que esperar do lugar) — e é a
prova mais curta de que o banco produz conhecimento que não existia.

---

## 6 · Os quatro pedidos ao Fábio

Já estavam escritos no `docs/23` e continuam certos. Atualizados:

| pedido | por que ele |
|---|---|
| **1 · O caminho EMBRAPII** | **Subiu para primeiro lugar.** O modelo é empresa traz demanda, EMBRAPII subsidia, ICT executa. É o único arranjo que resolve **financiamento e cliente no mesmo contrato**, e ele conhece a unidade da UFOP — foi ela que sediou o hackathon. |
| **2 · Apresentação ao Mining Hub ou IBRAM** | São os dois que patrocinam o PROX. A pergunta é complementaridade, não competição. |
| **3 · Orientação acadêmica** | Extensão ou iniciação científica garante o piso do projeto mesmo se o negócio não decolar — e é a via mais realista de resolver o risco nº 1, trazendo um aluno técnico com bolsa. |
| **4 · A leitura dele sobre quem financia** | Agora a pergunta é melhor que em novembro: não é mais "mineradora ou município", é **"qual instituição ganha com população ciente a ponto de pagar para o app ser grátis?"** Candidatos pareados: Defesa Civil municipal (ganha por dever legal da Lei 12.608, não tem orçamento) com CFEM ou emenda; COMTUR (decisão rápida, concorrência baixa); EMBRAPII com mineradora demandante. |

E a pergunta que ele vai fazer, com a resposta honesta já pronta:

> *"Quem programa?"* — **Hoje, ninguém em tempo integral.** É a tarefa nº 1 e é também um
> pedido: um aluno de computação com bolsa de IC resolve mais que qualquer edital.

---

## 7 · O que NÃO fazer até a reunião

Escrito para ser lido quando der vontade de fazer:

- **Pagamento e checkout (#43).** A decisão de preço está sendo revertida; construir
  cobrança agora é construir para um modelo morto.
- **O trabalhador de escuta (#41).** Grande, e o risco de virar boato com número é real.
- **A wikipédia das lacunas (#45).** Depende de ter público, que não existe ainda.
- **O Hogarfax brasileiro (#51).** É bifurcação de produto, não entrega de janeiro. Fica
  anotado como a melhor segunda avenida conhecida.
- **Busca de lugar por provedor pago (#47).** Só importa com tráfego.
- **Qualquer documento novo de pesquisa.** A proporção entre pesquisa e captação já está
  invertida (risco nº 2). Em janeiro, dado entra no banco ou não entra nada.

---

## 8 · O plano de 2027

### A régua: o projeto se mede em cobertura, não em funcionalidade

O ativo é **o banco de afirmações**. Site, app, relatório, aula e mapa são superfícies sobre
ele. Toda vez que o projeto foi medido em funcionalidade, ele produziu documento; toda vez
que foi medido em cobertura, produziu dado. Portanto o plano inteiro abaixo tem **uma
unidade de medida só: lugar com Nível 2 real.**

E tem **um número que ninguém mediu ainda, e que é o eixo do ano**:

> **Quanto custa, em horas, captar um lugar no Nível 2?**

Japão e Peru custaram cerca de um dia cada, quase todo em leitura de licença na origem. O
Brasil já teve esse custo pago — as fontes brasileiras foram lidas no marco 7. Então os dez
lugares brasileiros de janeiro medem o custo marginal real. **É o número que permite
precificar um edital** ("N municípios por R$ X") e o número que diz se o projeto escala com
três pessoas de fim de semana ou não escala de jeito nenhum. Sem ele, todo o resto é palpite.

---

### Fase A · Provar — janeiro a março

**Pergunta da fase:** o rigor escala, e alguém de fora acha que vale?

| entrega | tarefa |
|---|---|
| Decisão de preço revertida por escrito | — |
| Estado "verificar no local" | **#50** |
| Dez lugares brasileiros com Nível 2 | recorte da **#42** |
| Um nome escolhido, os dois antigos aposentados | **#46** |
| Reunião com o Fábio, com demo de três minutos | — |

**Métricas de saída:** 15 lugares no banco · % de lacuna estabilizada ou não · **horas por
lugar, medidas** · uma porta institucional aberta (conversa EMBRAPII iniciada **ou** um
edital de COMTUR protocolado).

**O que mata a fase:** chegar em março com 15 lugares e nenhuma conversa externa. Dado sem
interlocutor é diário, não projeto.

---

### Fase B · Financiar — março a junho

**Pergunta da fase:** existe dinheiro e existe braço?

Esta é a fase que decide o ano, e ela tem **duas entregas que não são software**:

1. **Um integrante técnico com bolsa.** É a "tarefa nº 1" do `docs/23`, aberta desde
   novembro. A via realista é iniciação científica ou extensão na UFOP — o Fábio é o pedido
   nº 3 exatamente por isso. Três pessoas de fim de semana não constroem o Nível 2 de um
   estado.
2. **Um edital protocolado, e de preferência ganho.** Centelha 3 (FAPEMIG), FINEP/Tecnova,
   COMTUR municipal. O `docs/13` já mapeou prazos; a janela de 2026 passou e a de 2027
   precisa ser vigiada.

| entrega | tarefa |
|---|---|
| Nível 2 de um recorte inteiro — um circuito turístico ou um município com todos os distritos, não lugares espalhados | **#42** continuada |
| A lista de unidades com soro antiofídico | **#48** |
| Marca de verdade, a partir do nome da Fase A | **#46** |

**Métricas de saída:** primeiro dinheiro entrando **ou** primeira carta de apoio assinada ·
um integrante técnico com bolsa · um recorte geográfico coberto por inteiro.

**O que mata a fase:** chegar em junho sem braço e sem dinheiro. Ver "o critério de parada".

---

### Fase C · Cobrir — junho a dezembro

**Pergunta da fase:** o financiador renova?

Só agora entram as frentes grandes, porque só agora existe time e tráfego para sustentá-las:

| entrega | tarefa | por que só agora |
|---|---|---|
| Trabalhador de escuta | **#41** | precisa de gente para curar pauta; sem curadoria vira boato com número |
| Uma aula, uma categoria | **#44** | o produto de educação é o que a prefeitura compra, e precisa de marca pronta |
| A wikipédia das lacunas | **#45** | depende de público, que não existe antes da Fase B |
| Busca de lugar decidida | **#47** | só importa com tráfego |

**A métrica que importa mais que todas:** **a primeira renovação.** Um financiador que paga
a segunda vez é a única prova de que o modelo funciona. Edital inaugural qualquer projeto
bonito ganha uma vez.

---

### Fase D · A bifurcação — 2028, decidida e não derivada

Três avenidas, e a escolha **não se faz por preferência, e sim por qual delas tracionou nas
fases A a C**:

| avenida | o que é | quando escolher |
|---|---|---|
| **Profundidade — ZAS e PLANCON** | evidência de preparo sob a Res. ANM 95/2022, PLANCON gerado a partir do PAEBM | se a porta EMBRAPII/mineradora abriu |
| **Largura — turismo mundial** | o banco global, grátis, financiado por turismo e Defesa Civil | se COMTUR e turismo responderam |
| **O Hogarfax brasileiro** | risco do imóvel que se vai comprar | **#51** · se nenhuma das duas acima pagou, e a conta de R$ 180 por relatório ainda for a única que fecha |

A regra: **uma, não três.** O projeto já provou que consegue abrir frentes mais rápido do
que consegue cobri-las.

Fica explicitamente fora até lá: pagamento e checkout (**#43**), que só existe se a avenida
escolhida for a terceira.

---

### O estado final, dito em voz alta

Para saber se o plano acertou, é preciso saber onde ele tenta chegar:

> **O banco de risco territorial de referência dos lugares brasileiros: grátis para quem
> consulta, pago por quem tem obrigação legal de informar, e o único que diz o que não
> sabe.**

As três partes importam igualmente. Grátis, porque o objetivo é tranquilizar e informação
de segurança atrás de paywall não tranquiliza ninguém. Pago por quem é obrigado a informar,
porque é o único pagador cujo incentivo aponta para a verdade. E a lacuna declarada, porque
é a única coisa que nenhum dos três concorrentes conhecidos faz — e, pelo que a Hogarfax
mostrou, é o que o cliente pagante valoriza.

---

### O critério de parada

Um plano sem isto é um desejo.

**Se em junho de 2027 não houver integrante técnico com bolsa nem um real de edital**, a
decisão honesta não é insistir nos fins de semana até 2028. É **converter em entrega
acadêmica** — TCC, extensão, iniciação científica — e manter o banco vivo e citável em vez
de fingir que é empresa. O trabalho não se perde: 15 lugares com fonte, data, nível e
licença é dado publicável, e `docs/45` (a wikipédia das lacunas) é um artigo possível.

O pior desfecho não é o projeto parar. É o projeto continuar com dado velho no ar, prometendo
atualidade que não tem, em cima de um assunto onde desatualização machuca gente.

---

## 9 · O balanço, em três frases

O projeto tem **arquitetura certa, validada por um concorrente pagante, e cinco lugares no
banco**. Dezembro provou que o rigor se vende e que o turista não é quem compra — e a resposta
de quem compra já estava escrita no `docs/23` desde novembro. **Janeiro não precisa de mais
pesquisa: precisa de uma decisão revertida, dez lugares captados, um nome, e trinta minutos
de conversa com a primeira pessoa de fora a ver isso em quatro meses.**

E o ano tem uma forma simples: **janeiro mede quanto custa um lugar; o resto de 2027 é
multiplicar esse número com dinheiro de outra pessoa.** Se até junho não houver braço nem
edital, o desfecho honesto é acadêmico — e isso também é um bom desfecho.
