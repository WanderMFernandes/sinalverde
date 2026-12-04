# 02 · Visão e posicionamento

> 📌 **Atualizado em 04/12/2026.** A definição do projeto mudou e está em
> [25 · A definição do projeto](25-definicao.md): *"fazer a informação dos riscos de
> lugares chegar a pessoas que nem a procuram."* A tese deste documento — *"alertar é
> um problema resolvido, instruir não é"* — continua válida, mas descreve o que
> acontece **depois** que a pessoa já sabe que corre perigo. O doc 25 trata do
> problema anterior a esse, e é ele que define o produto hoje.

## A tese

> Alertar é um problema resolvido. **Instruir não é.**

O Brasil montou, em dois anos, uma infraestrutura de alerta de massa que funciona: o
Defesa Civil Alerta (cell broadcast) saiu de 398 avisos no primeiro semestre de 2025 para
1.768 no primeiro semestre de 2026, alcançando 2.779 municípios, com 7,1 bilhões de
mensagens entregues desde a criação. Nas áreas de barragem, a Lei 14.066/2020 e a Resolução
ANM 95/2022 obrigam sirene na ZAS e simulado prático anual com a população.

O aviso chega. O que não chega é a resposta individual: **esta pessoa, nesta casa, nesta
hora, deve ir por este caminho até este ponto.**

Essa lacuna é estrutural e não se fecha com mais um canal de alerta. Ela se fecha com
**conhecimento prévio** distribuído e memorizado antes do evento, e com **instrução
personalizada** no momento do evento.

## Posicionamento

**Rota Segura é a camada de última milha entre o alerta oficial e a ação da pessoa.**

Não competimos com a Defesa Civil, com a Anatel nem com a mineradora. Somos complemento
e, em termos comerciais, **fornecedor de quem tem a obrigação legal de fazer isso bem feito**.

```
┌─────────────────────────────────────────────────────────────┐
│  DETECÇÃO          ALERTA              AÇÃO                 │
│  ─────────         ──────              ────                 │
│  Monitoramento  →  Cell broadcast  →   ???                  │
│  da barragem       Sirene              ↑                    │
│  CEMADEN           IDAP                │                    │
│  Pluviômetro                           │                    │
│                                   ROTA SEGURA               │
│  (mineradora,      (Defesa Civil,      (ninguém hoje)       │
│   ANM, CEMADEN)     Anatel)                                 │
└─────────────────────────────────────────────────────────────┘
```

## O que o Rota Segura é

1. **Um cadastro georreferenciado de moradores por zona de risco**, com o ponto de encontro
   e a rota de cada endereço pré-calculados — incluindo quem precisa de ajuda para se locomover.
2. **Um canal de entrega no WhatsApp**, onde a pessoa já está, sem exigir download de app.
3. **Um programa de memória**: guia visual, quiz periódico, apoio aos simulados obrigatórios,
   sinalização física com QR Code.
4. **Um painel para a Defesa Civil municipal e para a mineradora**: quem está cadastrado,
   quem confirmou que leu, quem respondeu ao simulado, quais bairros estão descobertos.

## O concorrente que define o posicionamento

Existe um app que faz quase isto: o **PROX**, da Cemig com IBRAM e Mining Hub, com Vale e
Samarco, 536 barragens cadastradas e parceria com a Defesa Civil estadual de MG.

Em sete anos, chegou à faixa de **10 mil+ instalações** — algo entre 20 e 90 por barragem,
para comunidades que somam centenas de milhares de pessoas. Um usuário relata que, em chuva
forte em Belo Horizonte, *"o aplicativo ficou inerte"*.

> **O ator mais bem financiado do mercado brasileiro provou, às próprias custas e por sete
> anos, que um app não resolve a última milha.** Isso não enfraquece a tese do Rota Segura —
> é a evidência mais forte a favor dela.

Por isso o Rota Segura **não é um app**, e essa é uma decisão de estratégia, não de
orçamento. Ver [18 · PROX](18-prox-analise.md) e
[19 · Decisão de canal](19-decisao-canal.md).

## O que o Rota Segura não é

- **Não é sistema de detecção.** Não monitora barragem, não lê sensor, não prevê chuva.
  Quem faz isso é a mineradora, a ANM, o CEMADEN. Entrar nisso é assumir
  responsabilidade técnica e jurídica que o time não tem como sustentar.
- **Não é o alerta oficial.** Não substitui sirene nem cell broadcast. Se alguém
  confiar no Rota Segura em vez da sirene, o projeto piorou a situação. Ver
  [09 · Análise crítica](09-analise-critica.md).
- **Não é rede social.** Grupo de bairro com moderação é mecanismo de confiança e correção
  de dados, não feed.

## A estratégia de duas camadas

A decisão estratégica do projeto é **não escolher** entre o Rota Segura (B2G, barragem) e a
ideia da "inteligência de lugar" (consumo, turista) — e sim **ordená-las**.

### Camada 1 — Rota Segura (núcleo, agora)
Risco de desastre em zona delimitada, com obrigação legal, orçamento identificado e
comprador nomeável: **prefeitura e mineradora**.

Por que começa aqui:
- **Há obrigação legal.** A mineradora é obrigada a ter PAEBM, sirene na ZAS, rotas de fuga
  sinalizadas, pontos de encontro e simulado prático anual com a população. Produto que
  ajuda a cumprir obrigação se vende melhor do que produto que é bom ter.
- **Há dinheiro no lugar certo.** Minas arrecadou cerca de R$ 3,6 bilhões de CFEM em 2025.
  A Fundação Vale aplicou R$ 88,9 milhões em projetos sociais em 43 municípios no mesmo ano.
- **O dado mais caro já existe e é de outro.** Os mapas de inundação, as ZAS, as rotas de
  fuga e os pontos de encontro são produzidos pela mineradora dentro do PAEBM. Não
  precisamos levantá-los — precisamos **operacionalizá-los**.
- **O impacto é verificável.** Dá para medir cobertura de cadastro, taxa de acerto no quiz,
  tempo de deslocamento no simulado. Métrica de impacto fecha edital e fecha contrato.

### Camada 2 — Inteligência de lugar (trilha paralela, menor)
Mesmo motor — *"o que eu preciso saber sobre onde estou?"* — aplicado a qualquer lugar e a
qualquer risco, com clima, fauna e cultura. Público amplo, com destaque para o **turista**.

**Quem paga aqui é a cidade, o parque e a operadora — não o turista.** É exatamente a mesma
estrutura da Camada 1, onde o morador usa e a prefeitura paga. Há precedente concreto de
compra pública: Jaboticatubas (MG) abriu pregão para app de rotas de cicloturismo, e circula
modelo de termo de referência para locação de sistema com comunicação via WhatsApp para
informar turistas — a descrição quase literal deste produto.

Por que é **paralela e menor**, não principal:
- a obrigação legal existe (Decreto 7.381/2010, ABNT NBR 15331, PL 3096/2026 em tramitação),
  mas é difusa e mal fiscalizada — vende menos sozinha do que a norma da ANM;
- é financiada por **outro bolso** (fundo municipal de turismo, MTur, Sebrae), então não
  disputa verba com a trilha de desastre;
- é **muito mais leve**: ficha de lugar é conteúdo, sem cadastro de morador, sem dado
  sensível, sem responsabilidade de vida em emergência;
- roda em Ouro Preto e Mariana, onde o time já está.

Detalhado, com a análise de monetização e a nota de revisão, em
[05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md).

### Onde as duas se encontram: eventos de massa
Carnaval, Semana Santa, Festival de Inverno, Jubileu. A cidade multiplica de tamanho e a
população presente é majoritariamente gente que **não conhece o lugar** — não sabe onde é o
posto, não entende o relevo, não sabe para onde ir se algo acontecer.

É o problema do Rota Segura com uma população que muda toda semana, e é o único momento do
ano em que Defesa Civil, Turismo e Saúde sentam na mesma sala com orçamento e com urgência.
**É aí que as duas camadas deixam de ser duas.**

### A ponte entre as duas
O que a Camada 1 constrói e a Camada 2 herda:

| Ativo construído na Camada 1 | Como a Camada 2 usa |
|---|---|
| Modelo de dados "ficha de lugar + ficha de risco" | É o mesmo esquema, só muda o tipo de risco |
| Motor de rota a pé até ponto seguro | Vira "rota até abrigo/saída" para qualquer evento |
| Relacionamento com Defesa Civil municipal | Vira canal de dado oficial em escala |
| Conteúdo pedagógico (guia, quiz) | Vira biblioteca de "como agir" por tipo de risco |
| Marca Sinal Verde associada a segurança | Vira credibilidade para o público amplo |
| Base de moradores cadastrados | Vira os primeiros usuários e os validadores locais |

## Princípios de produto

1. **Funciona no celular que a pessoa tem.** WhatsApp e papel primeiro; web para
   profundidade. App que precisa ser baixado antes do desastre é app que não estará
   instalado na hora do desastre — e o PROX é a prova empírica disso, não uma suposição.
2. **Uma instrução, não um menu.** Em emergência, a pessoa não navega. Ela recebe uma frase:
   *"Suba a Rua São José até a Praça José Furtado. 8 minutos a pé."*
3. **O dado oficial manda.** A fonte de verdade é o PAEBM e a Defesa Civil. O Rota Segura
   distribui e explica; não inventa rota.
4. **Offline é requisito, não feature.** Energia e rede caem em desastre. A rota tem que
   existir no celular e no papel antes do evento.
5. **Acessibilidade é segurança.** Áudio para quem não lê bem. Letra grande. Linguagem de
   quinta série. Cadastro de quem precisa de ajuda para andar.
6. **Nunca ser o único canal.** Ver [09 · Análise crítica](09-analise-critica.md).

## Objetivo declarado (horizonte de 12 meses)

Definido com o time em dezembro de 2026:

- **Startup / MVP real** — construir e operar em pelo menos uma cidade.
- **Impacto social / parceria pública** — chegar na Defesa Civil e na comunidade de verdade.

A meta de 12 meses, portanto, não é faturamento: é **um piloto real, medido, com carta de
recomendação de uma Defesa Civil municipal na mão**. É isso que destrava edital, contrato
e a segunda cidade.
