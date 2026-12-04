# 05 · Camada de inteligência de lugar

> A ideia do mentor Fábio, estendida pela Leyene, analisada com honestidade.

## A ideia, como foi formulada

**Fábio:** o app leria a localização e diria as peculiaridades e os riscos daquele lugar —
enchente, deslizamento, rompimento de barragem, cobras venenosas nas redondezas, entre
outros — e como lidar com cada um, tendo esse conhecimento prévio.

**Leyene:** ampliar o banco de dados para além do risco — clima, cultura. *"Ouro Preto é uma
cidade que faz frio pra caramba e às vezes um turista não teria essa informação."*

**Wander:** isso serviria especialmente para turistas, com o risco como um bloco a mais
dentro de informações úteis sobre o lugar.

## O que a ideia realmente é

É uma **generalização do mesmo motor**. O Rota Segura responde:

> *"Estou neste ponto. O que eu preciso saber e fazer?"*

A camada de inteligência de lugar responde exatamente a mesma pergunta — só que o conjunto
de respostas é maior e o nível de urgência é menor. A arquitetura é a mesma:
**ponto no mapa → camadas que o contêm → fichas de conteúdo acionável.**

Isso é importante: **não é um segundo produto, é o mesmo produto com mais camadas.** Se o
modelo de dados do MVP for desenhado certo desde o começo
(ver [11 · Modelo de dados](11-modelo-de-dados.md)), a expansão é adição de conteúdo, não
reescrita de software.

## A análise honesta

### O que é forte na ideia

**1. O insight central está correto e é raro.**
Existe uma categoria de informação — *"o que é verdade sobre este lugar que um local sabe e
um visitante não"* — que hoje está espalhada entre Google, blog de viagem, grupo de Facebook
e conversa de balcão. Ninguém a estruturou como base de dados consultável por coordenada.

**2. Clima resolve um problema real e verificável.**
"Ouro Preto faz frio" é dado público, estruturado e gratuito: normais climatológicas do
INMET, por estação, por mês. Converter isso em *"em julho, mínima média de X°C — leve
agasalho mesmo se estiver calor em BH quando você sair"* é trivial tecnicamente e
genuinamente útil.

**3. Risco ambiental local tem base de dados oficial.**
Acidente ofídico é doença de notificação compulsória: o SINAN/DATASUS tem a série por
município. Dá para dizer com fonte: *"esta região registra X acidentes com serpentes por
ano; em trilha, use calçado fechado; se acontecer, o soro está no hospital Y."* Isso é
informação de utilidade pública que ninguém entrega no ponto de uso.

**4. Casa com a identidade regional do time.** Quadrilátero Ferrífero, Estrada Real, cidades
históricas, turismo de natureza. Vocês estão fisicamente dentro do melhor caso de uso.

### O que é frágil

**1. Não há obrigação legal e não há comprador óbvio.**
Na Camada 1, a mineradora *precisa* comprovar que orientou a população. Na Camada 2, ninguém
precisa de nada. Prefeitura de cidade turística *quer*, mas "querer" tem fila e orçamento curto.

**2. Google Maps é concorrente, e é de graça.**
Clima, horário, avaliação e trajeto já estão lá. O Rota Segura só ganha no que o Google não
faz: **o conselho acionável, local e contextual** — *"não suba a pé por aqui depois das 18h",
"esta trilha tem cobra, use coturno", "o ponto de ônibus muda no fim de semana"*. Isso é
conteúdo editorial e comunitário, não indexação. É um fosso real, mas lento e caro de cavar.

**3. O custo do dado cresce de forma não linear.**
Uma ficha boa de um município exige risco + clima + fauna + cultura + saúde + transporte,
com curadoria. Fazer 10 cidades bem é trabalho de alguns meses. Fazer 5.570 é um censo.
**Cobertura rala mata app de informação:** o usuário consulta duas vezes, não encontra a
cidade dele e desinstala.

**4. Frequência de uso baixa.** Turista viaja 2 a 4 vezes por ano. App consultado 3 vezes por
ano não constrói hábito nem retenção, e sem retenção não há assinatura.

**5. "Cultura" é um campo perigoso.** Descrever o costume de um lugar para um visitante
resvala fácil em estereótipo e em folclorização. Precisa de curadoria local de verdade — o
que, aliás, é a única forma de fazer isso bem: **quem escreve a ficha de uma cidade é gente
daquela cidade.**

### Veredito

**A ideia é boa e deve ser perseguida — como fase 4, em cima da base instalada, e com um
modelo de dados que já nasça preparado para ela.**

Não como MVP. Um app de "informação sobre lugares" sem cobertura, sem comprador e sem
frequência de uso é exatamente o tipo de projeto que fica bonito no pitch e morre no
mês cinco. O Rota Segura, por outro lado, tem lei, orçamento e urgência do lado dele.

**A sequência vence a ambição.** Primeiro vire fornecedor com contrato, dado e credibilidade.
Depois abra o leque.

---

## Como seria a Camada 2, se desenhada agora

### O objeto central: a **Ficha de Lugar**

Para um ponto (ou um município, ou um bairro, ou uma trilha), seis blocos:

| Bloco | Conteúdo | Origem do dado |
|---|---|---|
| 🚨 **Risco de desastre** | ZAS de barragem, setor de risco de deslizamento/enchente, o que fazer | SNISB/ANM, SGB/CPRM, CEMADEN, Defesa Civil |
| 🌡️ **Clima e preparo** | Normal climatológica do mês, amplitude térmica, chuva, "o que levar" | INMET |
| 🐍 **Fauna e natureza** | Animais peçonhentos da região, época, prevenção, onde tem soro | SINAN/DATASUS, Butantan, GBIF |
| 🏥 **Socorro** | Hospital mais próximo, posto, Defesa Civil local, sinal de celular | CNES, OSM, operadoras |
| 🧭 **Prático** | Altitude, relevo, acesso, transporte, o que abre e fecha quando | IBGE, OSM, prefeitura |
| 🎭 **Cultura e convivência** | Festa, costume, o que respeitar, o que o local gostaria que você soubesse | **Curadoria local** + IPHAN/Ministério do Turismo |

Detalhamento técnico em [11 · Modelo de dados](11-modelo-de-dados.md).

### Estratégia de cobertura (a parte que decide o sucesso)

Não tentar o Brasil. Três anéis:

1. **Anel 1 — cidades do piloto.** Já têm dado de risco por causa da Camada 1. Ficha completa,
   feita à mão. 3 a 5 cidades.
2. **Anel 2 — corredor turístico vizinho.** Ouro Preto, Mariana, Congonhas, Tiradentes,
   Catas Altas, Santa Bárbara, Caraça, Estrada Real. Afinidade geográfica, afinidade
   institucional (UFOP), e a mesma Defesa Civil regional. 15 a 25 cidades.
3. **Anel 3 — Brasil, só com dado automático.** Clima (INMET), risco (SGB/CEMADEN) e saúde
   (CNES) entram por *pipeline*, sem curadoria. A ficha sai mais pobre, mas existe — e a
   comunidade pode enriquecer.

> Regra: **nunca mostrar uma ficha vazia.** Com pouco dado, mostre pouco, bem, e diga
> honestamente que esta cidade ainda não tem curadoria. Ficha vazia destrói confiança
> mais rápido do que ausência de cobertura.

### Quem escreve a curadoria

A resposta mais barata e mais defensável é também a mais interessante academicamente:
**estudantes e a própria comunidade**, com validação.

- Projeto de extensão da UFOP: cada turma adota um município e produz a ficha.
- Guias de turismo cadastrados no Cadastur como curadores pagos ou creditados.
- Moradores, via o mesmo mecanismo de relato já previsto na Camada 1.
- Defesa Civil e Secretaria de Turismo municipais validam.

Isso resolve custo, resolve legitimidade e cria um vínculo institucional que vira carta de
apoio em edital.

### Monetização plausível da Camada 2

Honestamente: **fraca como produto de consumo, razoável como produto B2B/B2G.**

| Caminho | Avaliação |
|---|---|
| Assinatura do turista | ❌ Frequência baixa demais. Não paga |
| Anúncio / comissão de pousada e passeio | ⚠️ Vira OTA pequena competindo com Booking. Fora do propósito, e corrói a credibilidade de segurança |
| **Licença para prefeitura / secretaria de turismo** | ✅ "A ficha oficial da sua cidade, com QR Code na entrada e no centro de atendimento ao turista" |
| **Licença para parque, trilha, operadora de turismo de aventura** | ✅ Esses têm obrigação de segurança e seguro. Dor real |
| **Dado agregado e anonimizado para pesquisa / gestão pública** | ⚠️ Possível, mas exige maturidade e cuidado ético |
| **Patrocínio institucional** (mineradora, Sebrae, Sistema S) | ✅ Mais provável no curto prazo |

**Mercado de referência:** o segmento global de *travel safety* e *travel risk management*
gira em torno de US$ 1–2 bilhões, dominado por produtos corporativos (International SOS,
Safeture, Riskline) vendidos a empresas que precisam cuidar de funcionários em viagem — não
a turistas individuais. Isso confirma a leitura: **o dinheiro está no B2B, não no consumidor.**

---

## O que fazer hoje por causa da Camada 2

Três coisas baratas, agora, que preservam a opção sem atrasar o MVP:

1. **Desenhar o modelo de dados genérico desde o primeiro dia** — "lugar", "camada de risco",
   "ficha", "ação recomendada". Não hardcodar "barragem" no esquema.
2. **Registrar a marca guarda-chuva como Sinal Verde**, não como Rota Segura. Rota Segura é o
   produto da Camada 1; Sinal Verde comporta as duas.
3. **Começar uma ficha-piloto de Ouro Preto** como peça de demonstração — uma página, feita à
   mão, para mostrar em pitch. Custa um fim de semana e vale muito em apresentação.
