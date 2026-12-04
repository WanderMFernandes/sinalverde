# 05 · Camada de inteligência de lugar

> A ideia do mentor Fábio, estendida pela Leyene e pelo Wander.
> **Documento revisado em 04/12/2026** após questionamento do time sobre o público turista.
> A revisão mudou a conclusão: ver [nota de revisão](#nota-de-revisão) no fim.

## A ideia, como foi formulada

**Fábio:** o app leria a localização e diria as peculiaridades e os riscos daquele lugar —
enchente, deslizamento, rompimento de barragem, cobras venenosas nas redondezas, entre
outros — e como lidar com cada um, tendo esse conhecimento prévio.

**Leyene:** ampliar o banco de dados para além do risco — clima, cultura. *"Ouro Preto é uma
cidade que faz frio pra caramba e às vezes um turista não teria essa informação."*

> ✅ **Verificado com dado, em 04/12/2026.** Ouro Preto tem **168 noites por ano abaixo de
> 15 °C** — quase metade do ano. Mariana, a 12 km, tem 101. A intuição da Leyene não era
> impressão: era um dado que ninguém havia medido. Ver
> [24 · Camada de dados](24-camada-de-dados.md) e o script em [`../dados/`](../dados/).

**Wander:** isso serviria especialmente para turistas, que gostariam de ter conhecimento
prévio sobre as cidades que vão visitar, com o risco como um bloco a mais dentro de
informações úteis sobre o lugar.

## O que a ideia realmente é

É uma **generalização do mesmo motor**. O Rota Segura responde:

> *"Estou neste ponto. O que eu preciso saber e fazer?"*

A camada de inteligência de lugar responde exatamente a mesma pergunta — o conjunto de
respostas é maior e a urgência é menor. A arquitetura é idêntica:
**ponto no mapa → camadas que o contêm → fichas de conteúdo acionável.**

**Não é um segundo produto. É o mesmo produto com mais camadas.** Com o modelo de dados de
[11 · Modelo de dados](11-modelo-de-dados.md), a expansão é adição de conteúdo, não reescrita.

---

## A análise

### O que é forte

**1. O insight central está correto e é raro.**
Existe uma categoria de informação — *"o que é verdade sobre este lugar que um local sabe e
um visitante não"* — hoje espalhada entre Google, blog de viagem, grupo de Facebook e
conversa de balcão. Ninguém a estruturou como base consultável por coordenada.

**2. Clima resolve um problema real com dado gratuito.**
Normais climatológicas 1991–2020 do INMET, por estação, mês a mês. Converter isso em
*"em julho, mínima média de X°C — leve agasalho mesmo se estiver calor em BH quando você
sair"* é trivial. O caso da Leyene se resolve com uma tabela pública.

**3. O risco para o visitante é real, mensurável e desatendido.**
O Corpo de Bombeiros de Minas atendeu **85 ocorrências de afogamento entre 1º de janeiro e
21 de abril de 2026**. Houve morte em cachoeira no fim de semana de Carnaval. Em
Delfinópolis, um turista de São Paulo morreu na Cachoeira Zé Carlinhos. Em Grão-Mogol, o
resgate exigiu helicóptero *"devido às dificuldades de locomoção por trilhas"*.

**São turistas morrendo em lugares onde ninguém lhes disse o que esperar.** Esse é o mesmo
problema do Rota Segura — aviso que não chega a quem precisa — em outro contexto.

**4. A demanda tem volume.** Ouro Preto registrou **30 mil visitantes em um único feriado**,
com 90% de ocupação hoteleira; os municípios monitorados somaram mais de 129 mil. Minas vive
o melhor momento da série histórica no turismo internacional, com reservas crescendo 74% no
último trimestre de 2025.

**5. Há regulação — mais fraca que na mineração, mas existe e está endurecendo.**

| Norma | O que diz |
|---|---|
| **Lei 11.771/2008** (Política Nacional de Turismo) | Obriga cadastro no **Cadastur** para prestadores |
| **Decreto 7.381/2010** | Citado como base para exigir **sistema de gestão de segurança** em toda atividade de turismo de aventura oferecida |
| **ABNT NBR 15331 / NBR ISO 21101** | Sistema de gestão da segurança em turismo de aventura |
| **PL 3096/2026** (em tramitação) | Propõe regras nacionais de segurança para esportes de aventura, **incluindo seguro de acidentes pessoais** e multas |

Dois dados reveladores: **apenas 7 empresas brasileiras têm sistema de gestão da segurança
certificado** em turismo de aventura, e a fiscalização é reconhecidamente fraca — mas
municípios já usam o Cadastur para liberar alvará (caso de Brotas/SP).

**Leitura:** é um mercado com obrigação difusa, baixa conformidade e lei endurecendo. Isso
é exatamente o perfil de mercado em que uma ferramenta barata de conformidade se vende —
desde que chegue antes da fiscalização, não depois.

**6. Prefeituras já compram isto.** Não é hipótese:
- **Jaboticatubas (MG)** abriu pregão para criação e implantação de aplicativo de divulgação
  de rotas de cicloturismo.
- Circula um modelo de termo de referência para **"locação de sistema de inteligência
  artificial com comunicação via WhatsApp para informar turistas"** — que é, quase palavra
  por palavra, a descrição deste produto.
- **Araras (SP)** obteve seu app de turismo por **Termo de Parceria Acadêmica com a Fatec**,
  sem pagar empresa. Precedente direto do caminho UFOP.

**7. Acessa um pote de dinheiro diferente.** Fundos municipais de turismo (COMTUR),
Ministério do Turismo, Sebrae, secretarias estaduais. **Editais de turismo não competem com
editais de defesa civil** — são bancas, prazos e orçamentos distintos. Duas frentes de
captação em vez de uma.

### O que continua frágil

**1. Vender assinatura para o turista não funciona. Os dados são duros.**

Análise de **39.711 apps de viagem no iOS americano** (outubro de 2026):
- **5,0%** geram alguma receita (contra 7,2% da loja inteira);
- **0,8%** — 334 apps — faturam mais de US$ 1.000/mês;
- é classificada como uma das piores categorias grandes da App Store em monetização.

O relatório de assinaturas de 2026 registra que viagem tem alta conversão de teste para
pago, **mas também o maior índice de cancelamento por "uso insuficiente"** — o caso de uso
é curto demais para virar hábito. Conversão mediana de freemium em apps de consumo:
**2% a 5%**.

**Conclusão específica, não genérica: o turista é um ótimo usuário e um péssimo assinante.**

**2. Google Maps é concorrente e é de graça** para clima, horário, avaliação e trajeto.
O espaço livre é o **conselho acionável, local e contextual** — *"esta cachoeira tem
correnteza forte depois de chuva", "esta trilha tem jararaca, use coturno", "o soro
antiofídico mais próximo está no hospital Y"*. Isso é curadoria, não indexação.

**3. Cobertura rala mata app de informação.** O usuário consulta duas vezes, não encontra a
cidade dele e desinstala. Exige disciplina de escopo geográfico.

**4. "Cultura" é campo perigoso.** Descrever o costume de um lugar resvala em estereótipo.
Só funciona com curadoria de quem é de lá — o que, aliás, é a forma certa de fazer.

---

## Veredito revisado

> **A camada de turismo é vendável, e o Wander está certo. Mas vende-se para a cidade, o
> parque e a operadora — não para o turista.**

Eu havia tratado "turista não paga" como argumento para despriorizar a camada. Isso foi um
erro de coerência: na Camada 1 o **morador também não paga**, e isso nunca foi problema —
quem paga é quem tem a obrigação. **A mesma estrutura vale aqui.**

| | Camada 1 · Rota Segura | Camada 2 · Inteligência de lugar |
|---|---|---|
| **Quem usa** | Morador da ZAS | Turista e visitante |
| **Quem paga** | Prefeitura, mineradora | **Prefeitura, parque, operadora, fundo de turismo** |
| **Por que paga** | Lei 14.066, Res. ANM 95/2022 | Atrair visitante, reduzir acidente, Decreto 7.381, PL 3096 |
| **Canal** | WhatsApp | WhatsApp |
| **Motor** | ficha de lugar + camada de risco | **o mesmo** |

São o mesmo negócio, com o mesmo canal e o mesmo tipo de comprador. Isso não é uma
coincidência conveniente — **é a razão pela qual a visão do Fábio faz sentido.**

### O que muda no plano

**Antes:** Camada 2 = Fase 5, a partir de 2030, depois da base instalada.

**Agora:** Camada 2 vira uma **trilha paralela, deliberadamente pequena, começando em 2027**.
Justificativas concretas:

1. **É financiada por outro bolso.** Fundo municipal de turismo e editais do MTur não
   disputam verba com defesa civil.
2. **É muito mais leve de construir.** Ficha de lugar é conteúdo. Não tem cadastro de
   morador, não tem dado sensível de mobilidade, não tem responsabilidade de vida em
   emergência. **O risco jurídico é uma fração.**
3. **Roda em casa.** Ouro Preto e Mariana ficam onde vocês estão. Barão de Cocais são 2h de
   viagem por visita. A trilha de turismo custa deslocamento quase zero.
4. **Existe precedente de execução por universidade** — Araras/Fatec. A UFOP pode fazer o
   mesmo, e isso é projeto de extensão, TCC e bolsa.
5. **Gera vitrine pública rápida**, que ajuda a vender a trilha de desastre. É mais fácil
   mostrar a uma prefeitura algo no ar do que um PDF.

**O que NÃO muda:** o Rota Segura continua sendo o núcleo. A trilha de turismo é pequena
por decisão, não por acidente — um time de três pessoas que abre duas frentes grandes
fecha as duas.

---

## A convergência: eventos de massa

O ponto onde as duas camadas deixam de ser duas.

Carnaval em Ouro Preto, Semana Santa, Festival de Inverno, Jubileu no Caraça: a cidade
multiplica de tamanho em dias, e a população presente é majoritariamente **gente que não
conhece a cidade** — não sabe onde fica o posto médico, não entende o relevo, não sabe que a
chuva de verão alaga a rua, não sabe para onde ir se algo acontecer.

É exatamente o problema do Rota Segura, com uma população que muda toda semana.

E é o momento em que a prefeitura tem **as duas coisas ao mesmo tempo: orçamento e urgência**
— porque evento tem verba e tem medo de tragédia. Defesa Civil, Secretaria de Turismo e
Secretaria de Saúde sentam na mesma sala, o que não acontece no resto do ano.

**Recomendação concreta:** o primeiro produto da trilha de turismo deve ser um
**piloto de evento** — uma cidade, um feriado grande, um canal de WhatsApp que informa o
visitante e, se precisar, orienta. Mede-se acesso, pergunta mais frequente e ocorrência
evitada. É pequeno, é datado, cabe num semestre e serve às duas camadas.

---

## Como seria a Camada 2

### O objeto central: a **Ficha de Lugar**

| Bloco | Conteúdo | Origem do dado |
|---|---|---|
| 🚨 **Risco de desastre** | ZAS, setor de risco de deslizamento/enchente, o que fazer | SNISB/ANM, SGB/CPRM, CEMADEN, Defesa Civil |
| 🌡️ **Clima e preparo** | Normal climatológica do mês, amplitude térmica, chuva, "o que levar" | INMET |
| 🏞️ **Risco ao visitante** | Correnteza, afogamento, trilha, sinal de celular, horário seguro | Bombeiros, gestor do parque, **curadoria local** |
| 🐍 **Fauna** | Animais peçonhentos, época, prevenção, onde tem soro | SINAN/DATASUS, Butantan, GBIF |
| 🏥 **Socorro** | Hospital, posto, Defesa Civil local, cobertura de celular | CNES, OSM |
| 🧭 **Prático** | Altitude, relevo, acesso, transporte, o que abre e fecha quando | IBGE, OSM, prefeitura |
| 🎭 **Cultura e convivência** | Festa, costume, o que respeitar | **Curadoria local** + IPHAN/MTur |

### Estratégia de cobertura

Três anéis, nunca o Brasil inteiro de uma vez:

1. **Anel 1 — Ouro Preto e Mariana.** Onde vocês estão. Ficha completa, feita à mão,
   com curadoria de quem mora lá. 2 cidades.
2. **Anel 2 — corredor dos Inconfidentes e Estrada Real.** Congonhas, Tiradentes,
   São João del-Rei, Catas Altas, Santa Bárbara, Caraça, Itabirito. 10 a 20 cidades.
3. **Anel 3 — Brasil, só com dado automático.** Clima (INMET), risco (SGB/CEMADEN) e
   saúde (CNES) por *pipeline*, sem curadoria. Ficha mais pobre, mas honesta.

> **Nunca mostrar ficha vazia.** Com pouco dado, mostre pouco, bem, e diga que esta cidade
> ainda não tem curadoria. Ficha vazia destrói confiança mais rápido que ausência de cobertura.

### Quem escreve a curadoria

**Estudantes e a comunidade, com validação institucional.** É o mais barato, o mais
defensável e o mais interessante academicamente:

- projeto de extensão da UFOP, com cada turma adotando um município;
- guias cadastrados no Cadastur como curadores pagos ou creditados;
- moradores, pelo mesmo mecanismo de relato da Camada 1;
- Defesa Civil e Secretaria de Turismo validando.

Resolve custo, resolve legitimidade e vira carta de apoio em edital.

---

## Monetização da Camada 2 — revisada

| Caminho | Veredito | Observação |
|---|---|---|
| **Licença para prefeitura / secretaria de turismo** | 🟢 **Principal** | Precedente real: pregão de Jaboticatubas; TR de locação de sistema com WhatsApp para turistas |
| **Fundo municipal de turismo (COMTUR)** | 🟢 Forte | Editais locais, valores pequenos, baixa concorrência, decisão rápida |
| **Parque, trilha, operadora de aventura** | 🟢 Forte | Têm obrigação de segurança (Decreto 7.381, NBR 15331) e PL 3096 endurecendo |
| **Patrocínio institucional** (Sebrae, Sistema S, mineradora) | 🟢 Provável no curto prazo | Turismo é agenda de desenvolvimento regional |
| **Contrato de evento** (Carnaval, Semana Santa) | 🟡 Promissor | Receita pontual, mas alta e recorrente por calendário |
| **Compra avulsa de região pelo turista** (R$ 5–15, offline) | 🟡 Possível, pequeno | Os dados mostram que pagamento único por região funciona melhor que assinatura |
| **Assinatura do turista** | 🔴 **Não** | 0,8% dos apps de viagem passam de US$ 1.000/mês. Maior cancelamento por "uso insuficiente" |
| **Comissão de pousada e passeio** | 🔴 Não | Vira OTA pequena e corrói a autoridade de segurança |
| **Anúncio** | 🔴 Não | Destrói a credibilidade que é o ativo central |

### Ordens de grandeza

| Cliente | Ticket |
|---|---|
| Município pequeno turístico | R$ 500 – 1.500/mês |
| Município médio / estância turística | R$ 1.500 – 4.000/mês |
| Parque ou operadora de aventura | R$ 300 – 1.200/mês |
| Pacote de evento (feriado grande) | R$ 8.000 – 25.000 por evento |
| Contrato regional (circuito turístico, consórcio) | R$ 5.000 – 15.000/mês |

**Mercado de referência:** o segmento global de *travel safety* e *travel risk management*
gira entre US$ 1 e 2 bilhões, dominado por produtos **corporativos** vendidos a empresas que
protegem funcionários em viagem. O dinheiro, globalmente, está no B2B — o que confirma a
direção, não a desencoraja.

---

## O que fazer agora por causa da Camada 2

1. **Desenhar o modelo de dados genérico desde o primeiro dia.** Nada de "barragem"
   hardcoded. Já está em [11 · Modelo de dados](11-modelo-de-dados.md).
2. **Registrar a marca guarda-chuva como Sinal Verde**, não Rota Segura.
3. **Montar a ficha de Ouro Preto à mão** — uma página, um fim de semana. Serve de
   demonstração para prefeitura, para edital e para o mentor.
4. **Abrir o projeto de extensão na UFOP cobrindo as duas trilhas.** O precedente de
   Araras/Fatec mostra que prefeitura aceita app feito por universidade.
5. **Mapear o calendário de eventos de Ouro Preto e Mariana** e escolher um para o piloto
   de evento de 2027.

---

## Nota de revisão

**Versão 1 (04/12/2026, manhã):** concluiu que a camada de turismo deveria ficar para a
Fase 5, em 2030, com monetização "fraca como produto de consumo".

**O questionamento do time:** o turista é público real, quer conhecimento prévio, e por isso
é possível vender o app.

**O que a revisão encontrou:** o questionamento está certo e a versão 1 continha um erro de
coerência — usou "o usuário não paga" como argumento contra a Camada 2, sendo que na Camada 1
o usuário também não paga e isso nunca foi tratado como problema. Corrigido o erro, e com a
pesquisa adicional sobre regulação de turismo de aventura, compras públicas municipais de
apps de turismo e dados de acidentes com visitantes, a conclusão mudou: **a camada é
vendável e sobe de Fase 5 para trilha paralela a partir de 2027.**

**O que a revisão confirmou da versão 1:** assinatura de turista não se sustenta, e agora com
número — 0,8% dos apps de viagem no iOS americano faturam mais de US$ 1.000/mês. A correção
é no **modelo de receita**, não na existência do produto.
