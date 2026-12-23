# 42 · Repaginação: de mapa de barragem a banco de dados de risco de viagem

> Reunião com o Fábio, 09/12/2026. Plano escrito em 10/12/2026.
> Time: Wander Marcos Fernandes, Leyene Sherly Araujo Silva, Wiliam Pereira Papa.

Este documento não substitui os 41 anteriores. Ele muda o **destino**; o que foi medido
continua medido, e as regras inegociáveis continuam valendo — com uma nova, que a própria
reunião exigiu.

---

## 0. As quatro decisões tomadas

| Pergunta | Decisão |
|---|---|
| Quem paga primeiro | **Turista** — relatório de R$ 9,90 |
| Escopo do banco | **Mundial desde o começo** |
| Tranquilizar × a regra do "nunca seguro" | **Só tranquiliza com número medido** |
| Público e idioma | **Os dois ao mesmo tempo** — pt-BR, en, es |

E uma que fica aberta de propósito: **o nome e a estética da marca**, a construir do zero.

---

# PARTE A · A tensão central, e como ela se resolve

## A.1 Duas das quatro decisões se contradizem

"Mundial desde o começo" e "só tranquiliza com número medido" não cabem juntas de forma
ingênua. Para tranquilizar com número é preciso **ter o número**; e o dado que produz os
nossos números hoje — 606 rotas do PAEBM, 70 sirenes, 95 pontos de encontro, 8 ZAS, 10
manchas de inundação — **não existe para Kyoto, Cusco ou Lisboa**. Ninguém publicou.

A saída não é escolher uma das duas. É parar de tratar "cobertura" como sim/não.

## A.2 Três níveis de cobertura, e o relatório diz em qual ele está

**Nível 1 — Mundial, calculado.** Funciona em qualquer coordenada do planeta, sem ninguém
ter ido lá. Já temos dois dos motores rodando no projeto:

| O que | Fonte | Já usamos? | Número que produz |
|---|---|---|---|
| Elevação | ladrilhos terrarium | ✅ sim, no modo 3D | altitude, inclinação, cota acima do fundo de vale |
| Clima e extremos | Open-Meteo | ✅ sim, na ficha | chuva prevista, histórico de extremo |
| Sismos | catálogo USGS (API aberta) | ❌ | nº de sismos ≥ 4,0 em 100 km nos últimos 50 anos |
| Vulcões | Smithsonian Global Volcanism Program | ❌ | distância ao vulcão ativo mais próximo |
| Tsunami histórico | NOAA/NGDC | ❌ | eventos registrados no litoral mais próximo |
| Equipamento urbano | OpenStreetMap | ✅ parcial (ruas) | distância ao hospital, polícia, farmácia, água |
| Aviso oficial por país | Itamaraty, US State Dept, UK FCDO | ❌ | o texto oficial, citado e atribuído |

**Nível 2 — Nacional, oficial.** Existe onde um país abriu o dado. Hoje: Brasil.
PAEBM/ANM/SIGBM, setores de risco do Serviço Geológico, SINAN/DATASUS para doença, PRF
para acidente de estrada, INMET para aviso, INPE para queimada.

**Nível 3 — Campo, nosso.** Só onde a gente foi: as 606 rotas, os pontos de encontro, o
conselho local, a contribuição validada. É o ativo que ninguém copia — e é caro por metro
quadrado.

> **A regra que isso cria:** cada afirmação do relatório carrega o nível em que está.
> Um lugar com só Nível 1 recebe um relatório mais fino **e o relatório diz isso**, em vez
> de encher linguiça com texto genérico que um LLM já escreve de graça.

## A.3 Por que não usar uma grade global de multirrisco e pronto

Olhei. As grades globais de multirrisco da NASA/SEDAC existem, são obra do governo dos EUA
(uso comercial liberado) e cobrem terremoto, enchente, deslizamento e vulcão — mas a
resolução é **0,0417°, cerca de 4,6 km**, e parte das camadas é de **2000**.

Quatro vírgula seis quilômetros é maior que a sede de Mariana inteira. Vinte e cinco anos é
mais velho que o rompimento de Fundão. Serve para pintar um mapa-múndi em tom de aviso;
**não serve para dizer a um turista se o lugar onde ele vai dormir está exposto.** Fica
como pano de fundo, nunca como o número.

---

# PARTE B · O super banco de dados

## B.1 O modelo: a unidade não é "lugar", é **afirmação**

O erro fácil aqui é modelar "cidade → riscos". Isso apodrece no primeiro dado que
contradiz o outro. A unidade mínima é a **afirmação verificável**:

```
afirmacao {
  lugar        — coordenada + nome + hierarquia (país/UF/município/distrito)
  categoria    — a taxonomia de docs/33
  texto        — pt-BR | en | es  (gerado de molde, não escrito à mão)
  numero       — o valor medido + unidade  (pode ser nulo)
  nivel        — 1 mundial calculado | 2 nacional oficial | 3 campo nosso
  fonte        — nome, URL, data de publicação, data da nossa coleta
  licenca      — se podemos revender  ← bloqueia a publicação se nulo
  validada_por — quem conferiu  (nulo = não apresentar como oficial)
  conflito_com — outra afirmação que diz o contrário
}
```

Dois campos aqui são novos e são os que sustentam o negócio: **`licenca`**, porque agora
vamos **vender**, e `nivel`, porque é ele que deixa "mundial" ser honesto.

O campo `validada_por` já existe e já pegou um problema real: **todas as 606 rotas de fuga
têm `validada_por: null`** e por isso nenhuma é apresentada como oficial. A regra sobrevive
à repaginação.

## B.2 Captação 1 — o público e global (é o que faz "mundial" existir)

Um trabalhador por fonte, cada um devolvendo afirmações no formato acima. São todos
gratuitos e com API ou arquivo: USGS, Smithsonian GVP, NOAA, OSM/Overpass, Open-Meteo,
terrarium, avisos consulares.

**Antes de a primeira venda acontecer, cada fonte precisa de uma linha de licença
conferida na origem.** Não achei os termos de USGS, GEM, JRC e Smithsonian nas buscas —
tem que ir no site de cada um. Dado público não é automaticamente dado revendível, e o
produto é pago desde o dia 1. Isso é tarefa, não detalhe.

## B.3 Captação 2 — o público e local

É o Brasil, e é onde a gente é imbatível hoje. Já está no repositório ou já foi mapeado
em `docs/10` e `docs/39`. Nada novo a planejar: o que falta é o **relacionamento**, que
`docs/10` já marcou como o elo faltante (ZAS ↔ rota ↔ ponto de encontro).

## B.4 Captação 3 — o que não é público

Você citou redes sociais, Mariana Acontece, Twitter, pessoas da cidade. Concordo, com uma
regra de parede:

> **Nada que vem de rede social entra no banco como risco.** Entra como **pergunta aberta**
> — "pessoas comentam X aqui; ainda não confirmamos" — e só vira afirmação quando uma fonte
> de Nível 1 ou 2 confirmar, ou alguém de campo validar.

O motivo não é pudor. É que `docs/33` já proíbe mapa de crime em grão fino, e um feed de
rede social sobre segurança de bairro **é** um mapa de crime construído por boato. Se a
gente publicar "rua X é perigosa porque três pessoas tuitaram", a gente virou o problema
que o projeto nasceu para resolver.

### A wikipédia do lugar

A sua ideia — *"não sabemos tal coisa, se você souber nos responda"* — é a melhor coisa da
reunião, e ela é exatamente o oposto de um feed: **a gente publica a lacuna, não o boato.**
O banco já sabe o que não sabe (`numero: null`, `nivel` ausente), então a lista de perguntas
abertas por lugar **sai de graça da estrutura**.

> **Correção do Wander, 10/12:** não é wikipédia no sentido de editar. **O usuário ENVIA
> informação nova; não mexe no que já está lá.** Isso simplifica muito: não precisa de
> histórico de versão, não precisa de reversão, não precisa de moderação de edição. É caixa
> de entrada, não wiki editável.

Três regras:

1. a contribuição nasce em fila, nunca publicada direta;
2. categorias fechadas para contribuição: crime em grão fino, `dificuldade_locomocao`
   (dado sensível, nunca público) e qualquer coisa que gere alerta;
3. contribuição sem fonte nunca ganha `validada_por`, e por isso nunca aparece como oficial.

## B.5 A skill de captação

Sua ideia de "criar uma skill própria nossa para termos uma IA de captação". Isso é
construível e é o item mais alavancado do plano: uma skill que recebe `(lugar, categoria)`,
procura, lê a fonte, **extrai o número**, e devolve o registro de `afirmacao` preenchido —
com `fonte`, `data` e `licenca`, e **recusando-se a preencher `numero` quando a fonte não
dá número**. O trabalho humano vira conferir, não garimpar.

Ela é a única forma de "mundial" não significar "três pessoas digitando para sempre".

## B.6 O que a demanda pede — e a correção de ferramenta

Você mesmo corrigiu: não é Analytics. A divisão certa:

| Ferramenta | O que dá | Limite real |
|---|---|---|
| **Keyword Planner** (Google Ads, grátis) | **volume mensal** por palavra, por país e idioma | sem gasto em anúncio, mostra **faixas** ("100–1 mil", "1 mil–10 mil"), não o número exato |
| **Google Trends** | interesse relativo e **"consultas em ascensão"** | nenhum volume absoluto |
| **Autocomplete / "Outras perguntas"** | a **redação exata** da dúvida | sem API oficial |
| **Search Console** | as buscas que caem no nosso site | inútil até termos tráfego |

Planner dá o tamanho, Trends dá o movimento, autocomplete dá a frase. O produto que a gente
vende é a **resposta à frase do autocomplete** — por isso ela é a mais importante das três,
mesmo sendo a sem número.

---

# PARTE C · O produto pago

## C.1 O relatório de R$ 9,90 — o que entra

A pergunta que decide tudo: **por que pagar por algo que o Google dá de graça?** A resposta
não pode ser "porque é organizado". Tem que ser algo que não existe em outro lugar. São
quatro coisas, e três delas só nós temos:

1. **O que é verdade e o que é boato sobre este lugar**, com número. Ninguém no mundo
   calcula "a sede de Mariana está 9,85 km fora da mancha de inundação oficial". É o achado
   da reunião virado produto, e é a seção que vai ser lida primeiro.
2. **Os riscos que de fato se aplicam ali**, por categoria, cada um com fonte e nível.
3. **O que fazer em cada um** — o conteúdo de educação, reaproveitado.
4. **O que a gente não sabe sobre este lugar**, nomeado. Isso constrói confiança e alimenta
   a wikipédia.

Mais o que já funciona offline: PDF e o cartão de rota em PNG (`docs/21`, peça 2).

## C.2 R$ 9,90 não é US$ 9.90 — e o relatório não é a receita

R$ 9,90 são cerca de **US$ 1,80**. Num escopo mundial isso cria dois problemas de conta:

- **Taxa fixa come o preço.** Cartão a ~4% + R$ 0,40 fixo tira ~8% de um ticket de R$ 9,90.
  Pix resolve no Brasil e não existe fora.
  > **Corrigido em 22/12/2026, na PARTE O.5:** conferido na origem, o Mercado Pago **não
  > cobra taxa fixa**. Pix custa 0,99% (R$ 0,10 de R$ 9,90) e cartão de 3,98% a 4,98%. A
  > estimativa de 8% estava pessimista; o aperto de R$ 9,90 é de volume, não de taxa.
- **Volume.** Com margem de 50%, R$ 9,90 exige cerca de **20 mil relatórios por ano** para
  pagar um salário. Não é impossível; é uma meta de tráfego, não de produto.

Então vou escrever o plano com o relatório no papel que ele realmente joga bem: **validador
de demanda e motor de tráfego** (que, de quebra, é o que finalmente faz o Search Console
servir). A receita que paga o banco de dados vem depois, de prefeitura e escola — e o
relatório é a prova de que alguém quer.

## C.3 A IA de conversa — o concorrente já lançou

Preciso te dar essa notícia antes de a gente investir nela: a **GeoSure**, que `docs/08` já
lista como concorrente internacional, tem hoje um app separado chamado **GeoSure AI**, com
faixas de US$ 0,99 / 9,99 / 79,99; o app principal cobra US$ 4,99/mês. "Pagar para
conversar com uma IA que conhece o lugar" é um produto que **já está na loja**.

Isso não mata a ideia. Mata a ideia *como diferencial*. O que a GeoSure não tem e não vai
ter: **Nível 2 e Nível 3**. Ela não tem as 606 rotas, não tem os pontos de encontro, não
sabe que Antônio Pereira está dentro de duas ZAS. A IA é a **embalagem**; o diferencial é o
banco por baixo dela. Se a gente vender a embalagem, perde para quem tem mais dinheiro.

### C.3.1 As seis categorias dela, e as que faltam · conferido em 11/12/2026

Eu tinha escrito acima que a GeoSure "não tem Nível 2 e Nível 3" sem ter conferido **o que
ela tem**. Conferido agora, pela descrição dos próprios apps na App Store: o eixo é
**ameaça humana**, com nota de 1 a 100 em seis categorias.

| categoria da GeoSure | o que é | existe no Sinal Verde? |
|---|---|---|
| Overall Safety | nota agregada | não |
| Women's Safety | risco para mulheres | não |
| LGBTQ+ Safety | risco para LGBTQ+ | não |
| Physical Harm | violência e perda patrimonial | não |
| Health & Medical | saúde e atendimento | **parcial** — `socorro` e `doenca` |
| Political Freedoms | liberdades básicas | não |

"Theft" **não aparece como categoria nomeada** em nenhuma das listagens; furto e roubo
devem estar dentro de "Physical Harm". Então "foco assalto" acerta o espírito e erra o
recorte: o produto deles responde *"este lugar é perigoso para uma pessoa como eu?"*.

**O achado não é a lista. É o avesso dela.** Nenhuma das seis é risco físico do território:
não há barragem, deslizamento, sismo, enchente nem vulcão. Uma pessoa pode abrir a GeoSure
em Antônio Pereira, receber nota boa, e não ficar sabendo da mancha de inundação a 600 m.
Das dez categorias da PARTE K, a GeoSure toca **uma e meia**. O terreno que escolhemos não
está disputado — está vazio.

**E o método deles é exatamente o que decidimos que não pode virar afirmação.** A descrição
diz que as notas saem de **"800+ news sources"**. Isso é o trabalhador de escuta da PARTE
H, e lá está escrito que a escuta produz **pauta**, não afirmação — que pode escrever `nota`
e abrir `lacuna`, e **não tem permissão para escrever `numero` nem `nivel`**, porque *"um
feed sobre segurança de bairro é um mapa de crime construído por boato"*. Eles pegam o mesmo
material e **publicam como número**: um 73/100 sem fonte por registro, sem data, sem dizer
qual notícia moveu a nota nem quando. É o oposto do nosso esquema, em que cada afirmação
carrega `fonte`, `data`, `nivel` e `licenca`, e em que a publicação é barrada quando falta
prova — comportamento medido na PARTE L, quando os oito telefones de emergência ficaram em
"0 publicáveis" até existir o `FATO_PUBLICADO`.

A parte "assalto" disso, além de tudo, é terreno que o `docs/33` descartou de propósito, e
por razão que é do Brasil: nota de segurança pessoal por bairro em cidade brasileira é mapa
de renda e de cor. Não é lacuna nossa a preencher.

**Para a conversa com o Fábio:** a GeoSure não disputa banco de dados com a gente, disputa
**atenção**. Ela responde "devo ter medo daqui?" com um número sem lastro. Nós respondemos
"o que existe aqui, quem disse, quando, e o que fazer" — e, no que não sabemos, dizemos que
não sabemos. O objetivo é TRANQUILIZAR, e nota de 1 a 100 sem fonte não tranquiliza: ou
assusta, ou mente.

> **Cuidado com esta fonte.** As categorias acima são texto de marketing da própria empresa,
> auto-declarado, e as duas listagens (GeoSure e GeoSure AI) descrevem conjuntos diferentes
> — a antiga fala de "sete categorias adicionais". Conferir de novo antes de apresentar.
> Preço e categoria de app mudam sem aviso.

## C.4 Responsabilidade — o que a gente promete

Agora existe alguém pagando, e isso muda o risco jurídico. As regras:

- o relatório **nunca** diz "seguro". Diz o número, a fonte, e o que fazer;
- o relatório declara, em texto visível, que **não substitui** sirene, Defesa Civil Alerta,
  nem o PAEBM;
- continua valendo: **nenhum alerta de evacuação nosso** (`docs/41`);
- repassar aviso oficial do INMET, atribuído ao INMET, continua permitido e não é inferência.

---

# PARTE D · Educação

## D.1 Uma aula por risco, e a taxonomia já existe

`docs/33` já tem as categorias. O produto é: **uma aula curta por categoria de risco**, no
formato que você descreveu — curta, repetível, divertida. Cada aula termina no mesmo lugar
que o relatório: *o que fazer*.

O exemplo que você deu é perfeito para fixar o formato. "Dizem que tem um caracol na
Cachoeira do Brumado": o caramujo está associado à esquistossomose, e a resposta honesta
não é "não se preocupe" nem "não vá". É **o que é, o que a fonte oficial diz sobre a
ocorrência ali, e o que fazer** — e a ocorrência ali tem que sair do SINAN/DATASUS antes de
a gente publicar qualquer coisa. O formato é esse em todas as categorias.

## D.2 Duas observações de nome e de porta

- **PROERD é programa da Polícia Militar.** Dá para ser parceiro; não dá para usar o nome
  nem imitar a marca. Parceria com PM/Defesa Civil é porta de entrada em escola, e é de graça.
- Quem compra é a **Secretaria de Educação**, não a escola. Ciclo diferente do turista.

---

# PARTE E · Tranquilizar, com a regra

## E.1 A medição que faz a frase do Fábio funcionar

Medi a distância de cada sede à mancha de inundação oficial das barragens mapeadas:

| lugar | dentro da mancha oficial? | borda mais próxima |
|---|---|---|
| **Mariana (sede)** | não | **9,85 km fora** |
| Ouro Preto (sede) | não | 9,53 km fora |
| **Catas Altas (sede)** | não | **0,69 km fora** |
| Antônio Pereira (distrito) | **sim** | — |

É isso que torna "tranquilizar" um produto em vez de um slogan: **a mesma frase é
defensável em Mariana e quase falsa em Catas Altas.** Seiscentos e noventa metros não são
nove quilômetros e oitocentos e cinquenta. Sem a conta por lugar, a campanha mente em um
dos dois casos.

## E.2 As duas peças da reunião, reescritas com número

As suas duas frases, com a regra aplicada:

> **"Você deixou de ir a Mariana achando que a barragem destruiu a cidade?"**
> O rompimento foi em Bento Rodrigues, distrito. **A sede de Mariana está 9,85 km fora da
> mancha de inundação oficial** das barragens mapeadas na região. *(fonte: mancha oficial
> PAEBM/Vale — medida por nós, 10/12/2026)*

> **"Dizem que tem caracol na Cachoeira do Brumado."**
> O que é, o que a fonte oficial registra de ocorrência ali, e o que fazer se tiver contato.
> — **a publicar somente depois de conferir o SINAN.**

A diferença entre a sua versão e essa é uma só: o número e a fonte dentro da frase. Com
eles, a peça é verdadeira e checável por quem desconfiar. Sem eles, a gente está pedindo
que o leitor confie — e ontem a gente descobriu que nem nós mesmos lemos "zona de
autossalvamento" certo.

---

# PARTE F · A marca

## F.1 O que decidir antes do nome

O nome não é o primeiro passo; é consequência de três decisões ainda abertas:

1. ~~**uma marca ou duas?**~~ **Respondida em 23/12/2026, na PARTE Q.3: uma.** O que muda
   entre turista, escola e prefeitura não é o tom da marca — é o número que ela abriga.
   Turista, escola e prefeitura são três compradores. Uma marca que
   fala com turista ("sua viagem tranquila") soa frívola numa licitação de Defesa Civil;
2. **o nome precisa funcionar em pt, en e es** — decisão já tomada na pergunta 4. Isso
   empurra para **uma palavra**, não uma frase, e para som que não quebre em espanhol;
3. **a estética tem que suportar a regra do número.** Marca de risco que usa vermelho e
   sirene contradiz o objetivo de tranquilizar; marca que usa só verde e sol contradiz a
   regra de nunca dizer "seguro". O sistema visual precisa de um lugar para **o número**.

## F.2 "Safe Trip" tem três problemas

É descritivo (marca descritiva é fraca e difícil de registrar no INPI), é inglês num produto
cujo primeiro mercado é brasileiro, e é quase certamente já usado — "safe travel"/"safe
trip" é expressão comum e nome de vários apps. Não vou propor nome neste documento; vou
propor que a decisão venha **depois** dos três itens acima, com busca no INPI antes de
qualquer arte.

---

# PARTE G · O MVP, e como chegar nele

## G.1 O corte

Dadas as quatro decisões, o MVP é **um só artefato**: o relatório de um lugar, gerado por
motor, em três idiomas, com Nível 1 em qualquer lugar do mundo e Nível 2/3 onde existir.

O que faz isso caber em três pessoas sem orçamento é uma coisa só, e ela é a descoberta
técnica deste plano:

> **Se o número é calculado e a frase é molde, três idiomas são três arquivos de molde —
> não três equipes de redação.** `"{lugar} está {n} km fora da mancha de inundação
> oficial"` virou `"{place} is {n} km outside the official flood zone"` sem ninguém
> escrever texto de segurança em inglês. Texto à mão só nas aulas, que são poucas e fixas.

É isso que torna "os dois idiomas ao mesmo tempo" uma decisão barata em vez de suicida.

## G.2 Os marcos, em ordem

| # | Marco | Por que é esse o próximo |
|---|---|---|
| 1 | **Esquema de `afirmacao` + os campos `nivel` e `licenca`** | tudo depende do formato; sem `licenca` não se pode vender |
| 2 | **Trabalhador de Nível 1: elevação + Open-Meteo + OSM** | já temos os três no projeto; é o menor caminho até "funciona em qualquer coordenada" |
| 3 | **Migrar o que já existe para o esquema novo** | 606 rotas, 70 sirenes, 95 pontos, 8 ZAS, 10 manchas, 168 setores entram como Nível 2 e 3 |
| 4 | **O motor de molde em pt/en/es** | prova a tese dos três idiomas antes de haver conteúdo |
| 5 | **A seção "verdade e boato", com a conta de distância à mancha** | é o diferencial, e já está medida para quatro lugares |
| 6 | **Relatório v0 na tela, um lugar, grátis** | para ter o que mostrar e o que medir |
| 7 | **Licença conferida na origem, fonte por fonte** | porta de entrada obrigatória para cobrar |
| 8 | **A skill de captação** | só agora: ela precisa do esquema do item 1 para preencher |
| 9 | **O trabalhador de escuta** (Parte H): autocomplete, Trends, Keyword Planner, Reddit, notícia local | descobre o medo que não está em documento oficial; define a fila de lugares e alimenta as lacunas. Escreve `nota` e `lacuna`, nunca `numero` — ✅ 23/12/2026, PARTE T |
| 10 | **Lista de 20 lugares semente, com Nível 2 real** | "mundial" precisa de um começo concreto — ✅ feito em 22/12/2026, ver PARTE N |
| 11 | **Pagamento e o relatório pago** | depois de existir algo que valha R$ 9,90 — ✅ a peça feita em 22/12/2026, ver PARTE O; o pagamento em si espera CNPJ |
| 12 | **Uma aula, uma categoria** | prova o formato de educação antes de vender a secretaria — ✅ esquistossomose, 23/12/2026, ver PARTE P |
| 13 | **A wikipédia das lacunas** | sai da estrutura do item 1, de graça — ✅ 23/12/2026, PARTE R |
| 14 | **Marca e nome** | depois das três decisões da Parte F — **ainda aberto**: três nomes desenhados em 23/12/2026 e recusados, ver PARTE Q |

Os itens 1 a 6 são o MVP. Do 7 ao 11 é o que o transforma em receita. Do 12 ao 14 é a
empresa.

---

---

# PARTE H · A escuta — o que a rede social pode e o que não pode

Escrita em 10/12/2026, depois da pergunta do Wander: *"a skill é capaz de abranger redes
sociais?"* A resposta curta é não, e a longa é mais interessante que a curta.

## H.1 Dois trabalhadores, não um

A captação não serve para rede social, e forçá-la a servir estragaria as duas coisas. O
desenho certo são dois trabalhadores com produtos diferentes:

| | **captação** (feita) | **escuta** (a fazer) |
|---|---|---|
| Fonte | órgão oficial, documento, API | rede, fórum, review, autocomplete, notícia local |
| Produz | **afirmação** com número e fonte | **pauta**: o que as pessoas perguntam e temem |
| Vira | linha do relatório | lacuna publicada + peça de campanha + ordem da fila |
| Pode virar afirmação? | é o trabalho dela | **nunca**, até uma fonte oficial confirmar |

## H.2 Por que rede social nunca vira afirmação

Não é pudor. `docs/33` proíbe mapa de crime em grão fino desde o começo, e **um feed sobre
segurança de bairro é um mapa de crime construído por boato.** Publicar "a rua X é perigosa
porque três pessoas postaram" é virar o problema que o projeto nasceu para resolver.

A trava, em uma linha: a escuta escreve no campo `nota` e cria `lacuna`. Ela não tem
permissão de escrever `numero` nem `nivel`.

## H.3 Rede social não é fonte de resposta — é fonte de **pergunta**

E é aqui que ela vale muito. O medo que o Fábio descreveu — *"deixei de ir a Mariana porque
achei que a barragem destruiu a cidade"* — **não existe em documento oficial nenhum**. Ele
só existe na conversa das pessoas. A rede social diz o que temem; o banco responde com o
número oficial.

Isso fecha o circuito do produto inteiro:

```
escuta descobre o medo  →  vira lacuna publicada ("não sabemos X; conte para nós")
                        →  vira pauta de captação (ir buscar o número oficial)
                        →  vira peça de campanha (o medo, respondido com o número)
```

A frase do Fábio sobre Mariana é exatamente a terceira etapa, e ela só pôde ser escrita com
9,85 km dentro porque alguém mediu depois de alguém ouvir.

## H.4 O que está fechado, e isso muda o plano

Vale saber antes de orçar, porque metade do que se imagina por "varrer as redes" não é
alcançável de forma legítima:

| Canal | Situação |
|---|---|
| X / Twitter | API paga e cara |
| Facebook e Instagram | sem API pública para conteúdo de grupo; raspar fere os termos — **"Mariana Acontece", sendo grupo de Facebook, não é alcançável** |
| Reddit | API utilizável |
| Comentários do YouTube | API utilizável |
| Reviews (Google Places, TripAdvisor) | parcial, por API, com limite |
| Notícia e blog local | alcançável |
| **Autocomplete e "Outras perguntas" do Google** | **o mais valioso de todos: entrega a redação exata da dúvida** |

Então a escuta realista **não é varredura de redes**. É autocomplete + Trends + Reddit +
notícia local + reviews. E as redes fechadas entram por onde já estava desenhado: pela
**caixa de contribuição**, onde o usuário envia o que sabe.

Isso é bom, não ruim: o canal fechado vira motivo para a pessoa falar com a gente.

---

# PARTE I · As licenças, lidas na origem — marco 7

Feito em 10/12/2026. Método: abrir a página de termos **no site da fonte**, copiar a frase
literal em inglês, guardar a URL exata. Não vale lembrança, não vale resumo de terceiro, e
**"dado público" não é licença** — é adjetivo.

Quatro das cinco páginas não abriram na primeira tentativa, e isso virou um achado de
método: o endereço `open-meteo.com/en/license` **redireciona por JavaScript** para
`/en/licence`, grafia britânica. Um leitor que só segue redirecionamento de HTTP nunca
chega lá e conclui "não abriu". Quem concluísse "não tem licença" estaria errado por causa
de uma letra.

## I.1 OpenStreetMap e a ODbL — a resposta da pergunta #8

**Pode vender?** O **relatório**, sim. O **banco** é que tem condição.

A cadeia, cláusula por cláusula, do texto da ODbL 1.0:

1. O que conta como banco derivado — `"Derivative Database" – Means a database based upon
   the Database, and includes any translation, adaptation, arrangement, modification, or any
   other alteration of the Database or of a Substantial part of the Contents. This includes,
   but is not limited to, Extracting or Re-utilising the whole or a Substantial part of the
   Contents in a new Database.`
2. O relatório **não** é banco derivado — `Using this Database, a Derivative Database, or
   this Database as part of a Collective Database to create a Produced Work does not create
   a Derivative Database for purposes of Section 4.4` (4.5 b). O relatório é "Produced Work":
   `a work (such as an image, audiovisual material, text, or sounds) resulting from using the
   whole or a Substantial part of the Contents (via a search or other query)`.
3. Mas publicar o relatório **aciona** a obrigação sobre o banco que está atrás dele — `A
   Derivative Database is Publicly Used and so must comply with Section 4.4. if a Produced
   Work created from the Derivative Database is Publicly Used` (4.4 c).
4. E a obrigação acionada é a mais pesada — `If You Publicly Use a Derivative Database or a
   Produced Work from a Derivative Database, You must also offer to recipients of the
   Derivative Database or Produced Work a copy in a machine readable form of: a. The entire
   Derivative Database; or b. A file containing all of the alterations made to the Database`
   (4.6).
5. Uso interno está fora — `Use of a Derivative Database internally within an organisation
   is not to the public and therefore does not fall under the requirements of Section 4.4`
   (4.5 c).

**Lido junto, em uma frase:** vender o relatório é permitido; guardar as POIs do OSM num
banco nosso e vender relatório a partir dele obriga a **oferecer esse banco inteiro, legível
por máquina, a quem comprou o relatório**. Isso colide de frente com "super banco de dados
proprietário".

A saída não é jurídica, é de arquitetura, e são três:

| | o que fazer | custo |
|---|---|---|
| **A** | **separar a camada OSM e aceitar a ODbL nela**: publicar socorro (hospital, farmácia, sirene) como dado aberto e legível por máquina; manter Nível 2 e 3, moldes e aulas fora dela | abre o que é do OSM, e só isso |
| **B** | não guardar nada: consultar o OSM na hora do relatório | morre em escala (os três espelhos do Overpass caíram em 10/12) e fere a política do Nominatim |
| **C** | montar a camada a partir de **extrato do planeta** (Geofabrik), não da API | é o único caminho legítimo para "mundial"; não muda o share-alike |

**Decisão proposta: A + C.** E aqui o esquema se defendeu: **`licenca` por afirmação, e não
por banco, é exatamente o que torna a separação possível.** Se a licença fosse um campo do
banco, abrir o socorro significaria abrir o Nível 3 junto — o nosso trabalho de campo, que é
o ativo. Como a licença viaja dentro de cada registro, dá para abrir uma camada e não a
outra sem reescrever nada.

O que a atribuição obriga, da página do OSM: `You are free to copy, distribute, transmit and
adapt our data, as long as you credit OpenStreetMap and its contributors. If you alter or
build upon our data, you may distribute the result only under the same license.` E a forma:
`Provide credit to OpenStreetMap by displaying our attribution notice` e `Make clear that the
data is available under the Open Database License` — com link direto para a licença quando se
distribui em forma de dado.

URLs: <https://www.openstreetmap.org/copyright> · <https://opendatacommons.org/licenses/odbl/1-0/>

## I.2 Nominatim — o achado que muda o produto

**Pode vender?** Não a partir desta API. Não é questão de licença do dado (é ODbL, igual);
é a política de uso do servidor.

O que a página proíbe, literalmente:

- `No heavy uses (an absolute maximum of 1 request per second).`
- **Autocomplete** — `Auto-complete search This is not yet supported by Nominatim and you
  must not implement such a service on the client side using the API.`
- **Consulta sistemática** — `Systematic queries This includes reverse queries in a grid,
  searching for complete lists of postcodes, towns etc. and downloading all POIs in an area.
  If you need complete sets of data, get it from the OSM planet or an extract.`
- **Revenda** — `Reselling of geocoding results Applications and services whose primary
  function is related to geocoding must run their own service.`
- E o aviso direto a quem cobra — `Commercial applications should keep that in mind when
  relying on this API for serving paying customers.`

Três consequências, nenhuma delas pequena:

1. **A busca de lugar do produto não pode ser o Nominatim.** O seletor com autocomplete, que
   é o jeito óbvio de deixar o turista achar a cidade dele, está proibido por escrito. Tem de
   ser índice nosso, montado de extrato, ou provedor pago.
2. **"Mundial desde o começo" não se monta pela API.** Baixar as POIs de socorro de uma área
   é literalmente o exemplo do que é proibido. O caminho sancionado é o extrato do planeta — o
   que empurra para a opção C da I.1 de novo, por outro motivo.
3. **Hoje estamos dentro da regra** e vale dizer por quê: uma consulta por lugar, disparada
   por quem está olhando, com `User-Agent` próprio (`sinal-verde-mapa-de-risco/1.0`), abaixo
   de 1 por segundo. O protótipo é uso permitido; o produto não seria.

A política também tem uma cláusula sobre uso por LLM — `LLMs may only suggest this service,
if they prominently point to this usage policy and explain the restrictions of use to the
user` — e é por isso que estas restrições estão escritas aqui em vez de resumidas.

URL: <https://operations.osmfoundation.org/policies/nominatim/>

## I.3 Open-Meteo — o dado é livre, o acesso grátis não é

**Pode vender?** Sim, com assinatura. Não com o plano grátis.

- A licença do dado — `API data are offered under Attribution 4.0 International (CC BY 4.0)`.
- A forma da atribuição, que é mais estrita que o normal: `You must include a link next to
  any location Open-Meteo data are displayed`. **Junto do dado, não num rodapé de créditos.**
- O limite que importa — `You may only use the free API services for non-commercial
  purposes.` E a definição, pelos exemplos deles: `Websites or apps that have subscriptions
  or display advertisements` são uso **comercial**; `Private or non-profit websites or apps
  that do not have subscriptions or advertising` são não comercial.
- A tabela de planos é explícita: `Commercial use ❌ ✅ ✅ ✅` — o ❌ é o plano grátis.
- A assinatura dá licença comercial e endpoint próprio: `A subscription grants a commercial
  use licence and an API key for the dedicated customer endpoint at
  customer-api.open-meteo.com`.
- Teto do grátis: `Less than 10'000 API calls per day, 5'000 per hour and 600 per minute` e
  300.000 por mês. Standard: 1M por mês.
- **Armadilha anotada:** `Historical, climate, ensemble, and satellite radiation APIs require
  the Professional API Plan or higher.` Hoje só usamos previsão (`api.open-meteo.com/v1/forecast`),
  então Standard basta — mas `archive-api.open-meteo.com` está na lista de rede desta sessão, e
  usar arquivo no produto pago sobe o plano.
- O preço **não está no HTML da página** (vem por widget), então não registro número aqui.
  Fica para ler no navegador antes de fechar a conta da PARTE C.

URLs: <https://open-meteo.com/en/licence> · <https://open-meteo.com/en/terms> · <https://open-meteo.com/en/pricing>

## I.4 USGS — o que destravou o sismo

**Pode vender?** Sim.

`USGS-authored or produced data and information are considered to be in the U.S. Public
Domain.` A frase diz **data and information**, não só foto — então alcança o catálogo de
sismos, que era a dúvida. O crédito é pedido, não imposto: `When using information from USGS
information products, publications, or websites, we ask that proper credit be given`, na
forma `Credit: U.S. Geological Survey`.

As exceções são nomeadas e não nos atingem: fotografias de terceiros marcadas como
protegidas, e imagem ou voz de pessoal do USGS.

A página do ComCat, lida antes, **não tem texto de licença nenhum** — quem procurasse só ali
concluiria "não dá para determinar". A resposta estava na página de políticas.

Efeito no código, hoje: `LIC["usgs"]` deixou de ser `None`, e as afirmações de sismo saíram
da seção "o que ainda não podemos mostrar" para o corpo do relatório.

URL: <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>

## I.5 Terrarium (elevação) — licença por fonte, não por produto

**Pode vender?** Sim, com condições, e as condições mudam conforme o pedaço do mundo.

A página de atribuição do Tilezen/Joerd não dá uma licença: dá uma lista, e manda pesquisar
— `you are responsible for researching each project to follow their license terms`. Para o
Brasil as fontes que valem são SRTM e GMTED2010, as duas do USGS, o que remete à I.4. Duas
obrigações concretas:

- `Acknowledgement of the U.S. Geological Survey would be appreciated in products derived
  from these data.`
- `Any user who modifies the data is obligated to describe the types of modifications they
  perform.` — **essa é obrigação, não pedido.** A nossa modificação está descrita: ladrilho
  z=13 (≈18 m/px), amostra de 41×41 pontos numa caixa de 2 km, altitude e inclinação média
  derivadas dela.

Fica **uma frase não resolvida**, e ela vai para as perguntas abertas em vez de ser
decidida por palpite: a especificação da SRTM afirma `Copyright protection is asserted for
all products generated by these specifications`, e isso aparece ligado a produtos
distribuídos fora dos EUA. A página de copyrights do USGS, que é fonte primária e foi lida
hoje, diz o contrário para dado produzido pelo USGS. Enquanto as duas não forem conciliadas,
a altitude continua publicável — porque a fonte primária permite — e a dúvida fica anotada.

URL: <https://github.com/tilezen/joerd/blob/master/docs/attribution.md>

## I.6 O que mudou no código por causa disto

| arquivo | mudança |
|---|---|
| `dados/relatorio.py` | `LIC` preenchido com o que cada termo obriga; `"usgs"` deixou de ser `None` |
| `site/relatorio.html` | bloco de créditos no rodapé, na forma que cada termo pede, e só das fontes que aquele relatório usou |
| `site/dados/relatorios.json` | regerado: sismo saiu de "barrado por licença" |

## I.8 Três defeitos que a tela mostrou depois, e nenhum deles era de licença

Reger o relatório para soltar o sismo pôs frases novas na tela, e frases na tela
denunciam o que o código não denuncia:

1. **"a farmácia mais próxima mapead*o*".** O molde punha `mapeado` **depois** do
   encaixe, onde não concorda com nada. A regra 5 proibia gênero **antes** do encaixe, e o
   próprio teste dizia, por escrito, que o lado de depois "não tem regex, tem leitura". O
   defeito caiu exatamente no ponto cego que o teste declarava. Agora a ressalva do mapa é
   locução — *"segundo o mapa"* — que não concorda com substantivo nenhum, e o teste cobre
   os dois lados, com **lista** de palavras que variam com gênero. Lista, não gramática: é o
   que é, e está dito assim no código.
2. **"Distância até a farmácia mais próxima: 0 km".** O número estava certo e a frase o
   jogava fora: a farmácia fica a **44 m**. A regra "metro abaixo de 1 km, km acima" já
   existia — escrita à mão dentro do bloco da sirene, e por isso o bloco do equipamento
   nasceu sem ela. Virou `metro_ou_km()`, num lugar só, e a sirene passou a usar a mesma.
3. **O rodapé de créditos saía em português no relatório em inglês.** Eu escrevi o texto de
   ligação fixo e furei a regra da casa no único lugar onde ela não estava valendo. As
   fórmulas exigidas (`© OpenStreetMap contributors`, `Credit: U.S. Geological Survey`) ficam
   como estão, porque fórmula exigida não se traduz; o que liga as partes passou para a
   tabela de idioma.

O item 2 é o mais barato de todos e o que mais muda a leitura: **"0 km" lê como "aqui
dentro"; "44 m" lê como "na esquina".** Nenhum teste pegaria — só olhar a tela.

E um ganho do desenho, medido: corrigir a redação dos cinco relatórios **não exigiu
recoletar nada**. Trocou-se a tabela `moldes` dentro do JSON e as frases nasceram certas.
"O texto não é guardado, o molde é" deixou de ser frase bonita e virou economia.

## I.7 A conta que a licença mudou

Antes da PARTE C fechar: a licença acabou de criar **custo fixo mensal antes do primeiro
R$ 9,90**. Assinatura do Open-Meteo (comercial) e busca de lugar própria ou paga são despesa
que existe com zero venda. A conta de "20 mil relatórios por ano para um salário" da C.2 não
contava com isso.

---

# PARTE J · Risco não anda sozinho: risco → resposta

Nasceu de uma pergunta do Wander, em 10/12/2026:

> *"temos que pensar em coisas tipo tal lugar tem cobra então onde é o hospital mais
> próximo?"*

A ideia está certa e faltava no produto: **risco sozinho não ajuda ninguém a decidir nada.**
Até aqui o relatório agrupava por **nível de cobertura** — que é eixo nosso, epistemológico,
útil para quem audita o banco e inútil para quem está com medo. Faltava o eixo do leitor:
*isto é verdade aqui, e isto responde a isso.*

## J.1 A armadilha que está dentro da pergunta

E a pergunta, exatamente como foi feita, carrega um defeito que vale mais que a ideia:

**para acidente com animal peçonhento, o hospital mais próximo não é a resposta.** A
resposta é a unidade que **tem soro**, e ela pode não ser a mais perto. Mandar alguém para a
unidade errada custa o tempo da transferência — e esse é justamente o tempo que importa.

É o mesmo defeito que a skill de captação já nomeia no caso de Capitólio: **número com fonte
certa e significado errado.** "Hospital mais próximo: 900 m" é verdadeiro, verificável,
bem-atribuído — e, como resposta a uma picada, pode matar.

Por isso o desenho tem uma lista branca, não uma regra genérica:

```python
RESPOSTA = {
    "barragem":          ("ponto_de_encontro", "sirene_mais_proxima",
                          "sirene_mais_proxima_km", "rotas_nao_validadas"),
    "animal_peconhento": ("unidade_com_soro",),
}
```

`equipamento_mais_proximo` **não aparece em lista nenhuma.** Ele é contexto do lugar, não
resposta a risco. E como lista branca pode ser afrouxada por distração, há teste:
`hospital_nao_responde_peconhento()`, em `dados/afirmacao.py`.

## J.2 A resposta só aparece colada ao alerta

Segunda regra, e ela é de produto, não de dado: **resposta sem risco é ruído, e ruído ao
lado de alerta ensina a ignorar alerta.**

Em Mariana, 9,85 km fora da mancha, o ponto de encontro é curiosidade. Em Antônio Pereira,
dentro de duas ZAS, é a única coisa que importa na tela. Então existe `ALERTA` — a lista dos
moldes que significam "este risco está vivo **aqui**", não "este risco existe no mundo":

```python
ALERTA = ("dentro_da_mancha", "dentro_da_zas", "sismo_maior",
          "acidentes_peconhentos")
```

`sismos_proximos` ficou **de fora de propósito**: ele conta, e a contagem pode ser zero — em
Mariana é. `sismo_maior` só existe quando houve sismo de verdade.

Medido nos cinco relatórios do protótipo:

| lugar | alerta em | bloco de resposta |
|---|---|---|
| Mariana (sede) | — | nenhum (certo) |
| Antônio Pereira | barragem | sirene 293 m · ponto de encontro público 0,6 km · 292 rotas, nenhuma validada |
| Catas Altas (sede) | — | nenhum (certo) |
| Kyoto | sismo | silêncio explicado |
| Cusco | sismo | silêncio explicado |

## J.3 Silêncio explicado vale mais que silêncio

Para algumas categorias nós **não temos resposta**, e dizer isso é melhor que calar:

- **sismo** — *"o catálogo diz o que já aconteceu, não o que fazer. Quem orienta é a defesa
  civil local."*
- **doenca** — *"não tem resposta de emergência: tem prevenção, e quem orienta é a
  vigilância em saúde do município."*

Detalhe de arquitetura que custou uma correção: **o silêncio explicado não é afirmação.**
Não é dado sobre o lugar, é política nossa — não tem fonte, não tem número, não tem data.
Então não vira registro no banco: vira texto montado do molde na hora de desenhar. Dar
cartão de fonte a ele seria atribuir a alguém uma frase que é nossa.

## J.4 A categoria nova, e por que ela não é "tem cobra"

Entrou `animal_peconhento` em `CATEGORIAS`. E a categoria é **acidente notificado**, não
presença de bicho:

> "tem cobra na região" é verdade em quase todo o Brasil e não ajuda ninguém a decidir nada.

Isso não é escrúpulo novo: é a mesma regra do `docs/33` que proíbe plotar ocorrência do GBIF
como risco. **Presença de espécie não é risco; acidente notificado é.** A fonte certa é
notificação (SINAN), não observação de fauna.

Hoje a categoria entra com **duas lacunas, não uma**, e elas são coisas diferentes:

1. o **risco** — quantos acidentes são notificados aqui;
2. a **resposta** — qual unidade tem soro, *"e a mais próxima nem sempre tem"*.

A segunda frase vai para a tela exatamente assim. Ela é, ao mesmo tempo, pergunta ao público
e aviso de que a resposta óbvia pode estar errada.

## J.5 O que falta para isto sair do papel

- **A lista de unidades com soro antiofídico.** Tentei ler na origem em 10/12/2026 e não
  consegui: `dados.gov.br` passou a exigir chave de API (HTTP 401) e
  `apidadosabertos.saude.gov.br` derrubou a conexão. Pela regra da casa isso é **lacuna, não
  afirmação** — e é a lacuna de maior valor do plano hoje, porque é resposta, não risco.
- **Contagem de acidentes por município (SINAN).** Os hosts do DATASUS já estão liberados na
  rede desta sessão; falta o trabalho de captação.
- **Um molde de conteúdo para `doenca`.** Continua faltando: hoje dá para declarar a lacuna
  de doença, não a doença.

---

# PARTE K · O mapa das dez categorias

Feito em 10/12/2026, a pedido do Wander: *"continue mapeando risco → resposta categoria por
categoria"*. O resultado tem **três estados**, não dois, e a descoberta do terceiro foi o que
o mapa deu de melhor.

## K.1 Os três estados

| | significado | categorias |
|---|---|---|
| **RESPOSTA** | é risco, e temos (ou teremos) o que responde | barragem, animal_peconhento, deslizamento, clima, vulcao |
| **SEM_RESPOSTA** | é risco, não temos resposta, e dizemos quem orienta | sismo, doenca, transito |
| **NAO_E_RISCO** | **não é risco**: é insumo ou é a própria infraestrutura de resposta | terreno, socorro |

O terceiro estado não é detalhe de organização. **Tratar insumo como risco é como um produto
deste tipo começa a assustar sem motivo.** `terreno` — altitude, inclinação — alimenta outros
riscos e não é risco nenhum sozinho. `socorro` é o lado de lá da conta: é o que responde,
não o que ameaça.

Há trava: `toda_categoria_classificada()` falha se qualquer categoria estiver em nenhum ou
em mais de um estado. Testada por mutação — categoria nova sem classificação, e categoria em
dois estados, as duas são pegas. Ninguém acrescenta categoria sem decidir o que ela é.

## K.2 O mapa, categoria por categoria

| categoria | o que responde | a armadilha — o que **parece** resposta e não é |
|---|---|---|
| **barragem** | ponto de encontro, sirene, rotas (sempre com a ressalva de não validadas) | hospital; e rota não validada apresentada como oficial |
| **animal_peconhento** | a unidade que **tem soro** | o hospital mais próximo: pode não ter soro, e a transferência custa o tempo que importa |
| **deslizamento** | saber que há setor mapeado, e quem orienta | **a inclinação do terreno** — é insumo, não risco: depende também de chuva, solo, corte e vegetação |
| **clima** | o aviso **oficial**, repassado e atribuído | **o milímetro de chuva** — previsão não é aviso, e a leitura não pode ser nossa |
| **vulcao** | o nível de alerta do observatório e a zona que ele declarou | **a distância até o vulcão** — vulcão a 20 km em nível 0 é outra coisa que vulcão a 60 km em nível 3 |
| **sismo** | nada nosso; defesa civil local | a **contagem** de sismos como alerta: ela pode ser zero, e em Mariana é |
| **doenca** | nada de emergência; prevenção, vigilância em saúde | hospital — não é caso de emergência |
| **transito** | o trecho e a alternativa — não temos nenhum dos dois | o hospital mais próximo: **trauma vai para o que tem capacidade**, mesma armadilha do soro |
| **terreno** | não é risco | promover altitude ou inclinação a alerta |
| **socorro** | não é risco: é a resposta | tratá-lo como ameaça |

**O padrão que apareceu sozinho:** em cinco das dez categorias a armadilha é a mesma —
*um número com fonte certa e significado errado*, oferecido como resposta porque é o número
que a gente tem. Hospital mais próximo para picada e para trauma; inclinação para
deslizamento; milímetro para enchente; distância para vulcão. Todos verdadeiros. Todos
errados como resposta.

Por isso existe a tabela `ARMADILHA`, em `dados/afirmacao.py`. Ela **não é lida por tela
nenhuma**: existe para o teste `armadilhas_fora_da_resposta()` e para quem for mexer em
`RESPOSTA` daqui a um ano. A mecânica continua sendo uma só — a lista branca; isto é a
guarda dela. (Duas mecânicas seriam dois relógios.)

## K.3 A resposta que atravessa quase tudo, e que não temos

Mapear as dez revelou uma ausência que não aparecia enquanto o banco era só barragem: **o
número de emergência**. É a resposta mais universal que existe num produto de viagem — e é
diferente em cada país, que é exatamente o caso de uso do Nível 2.

Não está no banco. Afirmar de memória é proibido, então entrou como lacuna em todos os
relatórios, **em primeiro lugar na lista**.

## K.4 Lacuna de resposta vem antes de lacuna de risco

Ordem deliberada na tela. Não saber o **risco** atrapalha a decisão de ir; não saber a
**resposta** atrapalha o que fazer depois de já estar lá — e quem já está lá não pode mais
escolher.

## K.5 Onde o bloco entra importa tanto quanto o que ele diz

Defeito encontrado na tela, não no código: em Kyoto não há cartão vermelho — o sismo aparece
na lista de fatos —, e o bloco "e o que não tem resposta nossa" **flutuou para o topo da
página**. A primeira coisa que se lia sobre Kyoto era "não temos resposta". Alerta sem fato
antes é susto.

Regra agora: categoria com cartão de perigo responde no alto, colada nele; o resto responde
**depois** dos fatos que explica.

| lugar | ordem na tela |
|---|---|
| Antônio Pereira | verdade (4 cartões vermelhos) → **o que responde a isso** → fatos → lacunas |
| Kyoto | fatos → **e o que não tem resposta nossa** → lacunas |

## K.6 O preço do mapa, medido

O mapa criou lacunas novas, e isso tem custo que precisa estar escrito:

| lugar | afirmações | lacunas | % do relatório que é "não sabemos" |
|---|---|---|---|
| Mariana (sede) | 12 | 8 | **40%** |
| Antônio Pereira | 12 | 8 | **40%** |
| Catas Altas (sede) | 10 | 8 | 44% |
| Cusco | 7 | 9 | 56% |
| **Kyoto** | 5 | 9 | **64%** |

Nenhuma dessas lacunas é invenção: todas existiam antes e estavam **escondidas por falta de
categoria**. O mapa não criou ignorância, revelou a que já havia.

Mas um relatório que é dois terços "não sabemos" é difícil de vender a R$ 9,90, e isto é a
pergunta aberta #9 (piso de cobertura) deixando de ser teórica. Dois caminhos, e eles não se
excluem: **encher as lacunas** (captação) ou **cobrar pelo que há** (preço ou escopo por
cobertura). Esconder lacuna não é caminho — é o oposto do produto.

---

# PARTE L · O número de emergência, e a parede que ele encontrou

Captação de 10/12/2026, com a própria skill. Pedido: Brasil, Japão e Peru — os países dos
cinco lugares do protótipo. Resultado: **8 números com citação literal, 0 publicáveis.**
E a razão de não publicar é o achado mais importante do dia.

## L.1 O que entrou no banco

| país | serviço | número | fonte |
|---|---|---|---|
| Brasil | socorro médico | **192** | Ministério da Saúde, gov.br |
| Japão | bombeiros e socorro médico | **119** | JNTO |
| Japão | polícia | **110** | JNTO |
| Peru | polícia | **105** | PNP, gob.pe |
| Peru | bombeiros | **116** | PNP, gob.pe |
| Peru | polícia rodoviária | **110** | PNP, gob.pe |
| Peru | defesa civil | **115** | PNP, gob.pe |
| Peru | socorro médico | **106** | MINSA, gob.pe |

Cada um guarda a citação literal da página — a regra do passo 3 da skill. Exemplo, o 192:
*"O serviço é gratuito , acessado pelo número 192 , funciona 24 horas por dia e 07 dias por
semana"*.

**Brasil 190 e 193 não entraram.** Não achei nenhum dos dois em página oficial do gov.br: a
busca do portal não devolveu resultado útil e a página do Ministério da Justiça consultada
não traz os números. De memória eu "sei" os dois. Memória não é fonte, então ficam de fora
e viram nota.

## L.2 O dado derrubou o meu molde

A primeira versão era `"O número de emergência em {lugar} é {telefone}"`. **Não existe um
número por país.** Japão tem 119 e 110; Peru tem cinco; Brasil tem pelo menos quatro. Uma
frase que tenta falar de dois números não é verificável — e isso é exatamente o que a skill
diz no passo 1 sobre afirmações que falam de duas coisas.

Virou uma afirmação **por serviço**, com o serviço entrando como locução traduzível que
carrega o próprio artigo: `{servico}` = *"a polícia"* / *"the police"* / *"la policía"*.
Mesma mecânica da farmácia, pela mesma razão.

## L.3 A parede: nenhuma das três fontes concede reuso

Esta é a parte que precisa de decisão sua.

| fonte | o que a página diz sobre direitos |
|---|---|
| **gov.br** (Ministério da Saúde) | **as duas coisas, na mesma página**: selo de *Creative Commons Atribuição-**SemDerivações** 3.0* e, no rodapé, *"©2025 - Ministério da Saúde \| Todos os direitos reservados."* |
| **JNTO** (Japão) | *"Copyright © Japan Tourism Agency. All Rights Reserved."* |
| **gob.pe** (Peru) | não há página de termos: `gob.pe/terminos-de-uso` devolve **404** |

Note o detalhe do Brasil: **SemDerivações (ND)** morde precisamente o que o produto faz.
Renderizar a frase por molde, em três idiomas, é obra derivada. E a mesma página se
contradiz no rodapé. Contradição dentro de uma fonte só não se resolve por escolha nossa.

Então as 8 afirmações entraram com `licenca: None` e **estão barradas**. O `confere.py`
confirma: *"8 registros: 0 publicáveis, 0 lacunas, 8 barradas por licença, 0 com erro"*. Na
tela de Cusco aparece "o que ainda não podemos mostrar — 5 ×".

## L.4 A pergunta que isso abre, e que é sua

Barrar foi a escolha certa **por enquanto**, porque barrar demais é erro que não machuca
ninguém. Mas a regra, aplicada ao pé da letra, acabou de barrar **um telefone de
emergência** — e isso aponta um defeito na própria regra.

A distinção que importa: **direito autoral protege a expressão, não o fato.** "O número do
SAMU é 192" é um fato. A frase que vai para a tela é nossa, montada do nosso molde, em três
idiomas que a fonte não escreveu. Não estamos copiando a prosa do Ministério da Saúde nem a
compilação do JNTO — estamos dizendo um número que eles publicaram para que as pessoas
saibam.

O campo `licenca` hoje mistura duas perguntas diferentes:

1. **podemos redistribuir o material deles?** — pergunta de licença, e é a certa para o
   OpenStreetMap, onde copiaríamos a base;
2. **podemos dizer um fato que aprendemos ali?** — isso não é pergunta de licença.

Não sou advogado e não resolvi isso sozinho. Se a regra continuasse como estava, **o banco
mundial não publicaria quase nenhum fato de Nível 2**, porque página de governo quase nunca
concede licença — foi 3 em 3 aqui.

### Decidido em 10/12/2026: existe o terceiro estado

O Wander aprovou `afirmacao.FATO_PUBLICADO`. O campo `licenca` passa a ter três estados:

1. **licença lida e escrita por extenso** — o caso normal;
2. **nulo** — barra;
3. **`FATO_PUBLICADO`** — o número que um órgão oficial divulga justamente para que as
   pessoas saibam.

**A linha que separa o 3 do 1 é compilação contra fato.** A base do OpenStreetMap continua
sob ODbL, porque ali copiaríamos o banco deles e a PARTE I.1 não muda em nada. Um telefone
não é um banco.

E o estado 3 é **mais difícil de usar que os outros**, não mais fácil. `publicavel()` recusa
se faltar qualquer uma destas:

- `fonte.url` — alguém tem de poder conferir;
- citação literal na `nota`;
- **o número tem de aparecer dentro da citação.**

A terceira é a que vale: citação que não contém o número não prova nada. É exatamente o erro
que o passo 3 da skill descreve — *"se você não consegue citar, você não tem o número, tem
uma lembrança"* — e agora a máquina recusa em vez de confiar. Testada por mutação: tirei a
URL, tirei a citação, e troquei a citação por uma que não contém o 192; as três foram
barradas.

Resultado na tela: `confere.py` passou de *"0 publicáveis, 8 barradas"* para **"8
publicáveis, 0 barradas, 0 com erro"**. Cusco abre com cinco números nacionais antes de
qualquer dado calculado — que é a ordem certa para quem viaja.

A skill foi alinhada junto (`SKILL.md` passo 5, `references/esquema.md`,
`references/fontes.md`): ela ensinava dois estados e ensinaria a regra velha para sempre.

## L.5 Um defeito que a captação revelou de brinde

A lacuna diz **"não sabemos"**. A conta dela filtrava por `publicavel()` — então o relatório
de Cusco teria mostrado, na mesma página, *"não sabemos qual é o número de emergência"* e,
logo abaixo, cinco números barrados por licença. **Uma das duas frases seria mentira.**

Saber e não poder mostrar são estados diferentes, e a seção "o que ainda não podemos
mostrar" existe para o segundo. A conta das lacunas passou a ser sobre **conhecimento**.

## L.6 O que isto custa para escalar

Três países deram 8 números, 3 fontes, 1 contradição e 1 portal sem termos. Multiplicar isso
por ~190 países à mão não é plano. Duas saídas para avaliar: uma fonte multinacional única
(a UIT mantém lista; não está liberada na rede desta sessão), ou **a caixa de contribuição**
— o número de emergência é exatamente o tipo de coisa que quem mora no lugar sabe de cor.

---

## ✅ Feito em 10/12/2026 — o protótipo, e as quatro coisas que ele ensinou

Construído: `dados/afirmacao.py` (o esquema), `dados/moldes.py` (20 moldes × 3 idiomas),
`dados/relatorio.py` (cinco trabalhadores) e `site/relatorio.html` (a tela). Cinco lugares
de demonstração: Mariana, Antônio Pereira, Catas Altas, **Kyoto e Cusco**.

Funciona de ponta a ponta. Mariana sai com **9,85 km fora da mancha oficial da Doutor** —
o mesmo número que a medição independente deu —, Cusco sai com **3 336 m de altitude** e
hospital a 0,5 km, e Antônio Pereira sai com quatro cartões vermelhos: dentro da mancha e
dentro da ZAS da Doutor **e** da Timbopeba.

### 1. "O farmácia mais próximo" — molde com valor traduzível não basta

A primeira versão do molde era `"O {equipamento} mais próximo"`. Com
`{equipamento}="farmácia"` ela imprimiu **"O farmácia mais próximo"**. Português e espanhol
têm gênero; inglês não — então o defeito aparece em dois dos três idiomas e **passa
despercebido por quem revisa o inglês**.

A correção não é escrever dois moldes por equipamento: é a concordância morar **dentro** do
valor traduzível, que passa a ser a locução inteira (`"a farmácia mais próxima"`), e o molde
ficar sem artigo ao lado do encaixe (`"Distância até {equipamento} mapeado: {numero} km."`).
`sem_genero_junto_do_encaixe()` recusa o contrário, e foi **verificado por mutação**: com o
molde errado de volta, o teste acusa.

Isso não enfraquece a tese dos três idiomas — confirma o preço dela. Molde traduz número de
graça; **gramática, não.**

### 2. A ODbL tem compartilhamento pela mesma licença — e isso é problema de negócio

O próprio servidor do Overpass declara: *"The data is made available under ODbL."* A ODbL
exige atribuição **e compartilhamento pela mesma licença**. Um banco derivado de OSM que a
gente **distribua** pode ter de sair sob ODbL também — o que colide de frente com "super
banco de dados proprietário que a gente vende".

Não é impedimento resolvido aqui, e não dá para resolver lendo: é pergunta para quem entende
de licença de dado. Entra na lista de abertas. Enquanto isso, o campo `licenca` do OSM está
preenchido com a ressalva escrita por extenso.

### 3. Cartão verde embaixo de cartão vermelho

Visto na tela, não no código: Antônio Pereira mostrava quatro cartões vermelhos de "está
DENTRO" e, logo abaixo, um cartão **verde** dizendo "está a 13,19 km fora da mancha da
Xingu". Verde embaixo de vermelho, na mesma seção, é tranquilizar ao lado do alerta.

Regra nova, já no código: **se o lugar está dentro de alguma mancha, as outras não entram.**
Estar longe de uma terceira barragem não muda nada para quem já está dentro de duas.

### 4. O relatório de Kyoto é fino — e esse é o preço de "mundial desde o começo"

Kyoto sai com **4 afirmações de nível 1, zero de nível 2, zero de nível 3** e quatro lacunas
declaradas. O relatório é honesto: o rodapé diz `níveis 1: 4 / 2: 0 / 3: 0` e a tela declara
que fora do Brasil ainda não lemos dado de barragem.

Honesto, sim. **Mas alguém pagaria R$ 9,90 por ele?** Essa é a pergunta que o protótipo
coloca na mesa, e ela é a mesma decisão de escopo, vista pelo lado do caixa: para Mariana o
relatório tem 17 afirmações e três níveis; para Kyoto tem quatro e um nível. O produto pago
provavelmente precisa de um piso de cobertura — "este lugar ainda não tem relatório pago" —
em vez de vender fino pelo mesmo preço.

### O que estava no ar, e o que não estava

| Fonte | Estado em 10/12/2026 |
|---|---|
| ladrilhos terrarium (elevação) | ✅ |
| Open-Meteo | ✅ |
| USGS (sismos) | ✅ coleta, ❌ **barrado por licença não conferida** |
| `overpass-api.de` | ❌ conexão resetada |
| `overpass.kumi.systems` | ❌ erro de servidor (banco desmontado) |
| `overpass.private.coffee` | ❌ erro |
| **API crua do OSM** (`api.openstreetmap.org`) | ✅ **é o caminho que funciona hoje** |

O trabalhador tenta Overpass e cai para a API crua. Custa caro — a caixa vem inteira, 3,5 MB
para 5 km — e em cidade densa estoura o limite da API, então ele encolhe o raio uma vez
antes de desistir. Em Kyoto nem assim passou, e **a falha entrou no relatório como falha
nomeada**, que é o comportamento certo.

---

# PARTE M · O concorrente que chegou às nossas regras sozinho

Você me mandou `hogarfax.com/en/maps` em 11/12/2026. Li a home, a página de mapas, a de
metodologia, a de API e **baixei o PDF de exemplo** (15 páginas, 3,4 MB, em
`/en/examples/pdf`). Esta parte é o que achei, e ela vale mais que a C.3 inteira.

## M.1 O que é a Hogarfax

Plataforma espanhola de inteligência sobre **o imóvel que você vai comprar**. Não é turismo:
o grito da home é *"Don't sign anything without seeing this first"*. Relatório em PDF,
revisado à mão, entregue em horas (máx. 24 h).

| | |
|---|---|
| Começou | **março de 2026** (nove meses) |
| Volume | **5.094 análises**, contador ao vivo na home |
| Reputação | **4,7 no Trustpilot**, auto-declarado |
| Avulso | **€ 29,90** |
| Pacote | **€ 79** por cinco, válidos 30 dias |
| B2B | **a partir de € 129/mês**, 10 a 30 relatórios |
| Add-on | análise registral **+€ 24,90** (o cliente sobe a nota simple) |
| Canais | extensão para o Idealista, app de iPhone em preparo, API sob contrato |
| Isca | **8 mapas temáticos grátis** → relatório pago do imóvel específico |

Os oito mapas: radônio, sismicidade, cheia fluvial, cheia marítima, aterros de resíduos,
usinas nucleares (com as zonas de 10 km e 30 km), risco de incêndio florestal, e focos
ativos agora.

## M.2 A metodologia deles é a nossa, e isso é a melhor notícia do mês

Não é parecida. É a mesma, e duas equipes que não se conhecem chegaram lá sozinhas.

| o que a Hogarfax escreve, literal | a nossa regra equivalente |
|---|---|
| *"We don't fill gaps with guesses: when a source doesn't cover an area, a period or a property type, the report says so instead of inventing a value."* | `lacuna` — a afirmação que diz NÃO SABEMOS |
| *"And when something is missing, we say so: **never green by default**"* | "seguro" nunca entra em molde nenhum, em idioma nenhum |
| *"We never mark a check as fine just because we could not look at it."* | `publicavel()` barra o que não tem prova |
| *"Each hazard **on your plot, not the town average**"* | `alcance ∈ {municipio, regiao}` nunca vira desenho |
| *"provisional post-DANA DPH surfaces are shown separately and **are never presented as final legal boundaries**"* | `docs/41`: a mancha é simulação; "+4 m" nunca vira "seguro" |
| *"an informative first layer — it doesn't replace legal, technical, architectural or valuation advice"* | C.4: não substitui sirene, Defesa Civil Alerta nem PAEBM |
| *"deterministic processes... **with no artificial intelligence**"* | C.3: "a IA é a embalagem" |
| *"If it's our interpretation, we fix it. If it comes from an official source, we note the limitation"* | a wikipédia das lacunas (#45) |
| **"Radon, earthquakes and dams upstream"** | **barragem a montante — a nossa categoria-mãe** |

**Leia como validação, não como ameaça.** O maior risco deste projeto era a regra da lacuna
ser preciosismo que atrasa o produto e ninguém paga. Alguém cobra € 29,90 por ela, há nove
meses, com 4,7 no Trustpilot. A regra não é escrúpulo acadêmico: é o produto.

## M.3 O PDF cumpre a promessa? Parcialmente — e perdemos num ponto, ganhamos noutro

A home promete *"with the official source and date next to each result"*. Fui conferir no
PDF. O relatório é organizado em tabelas com cinco colunas:

```
CHECK            CONCLUSION                      ANALYSIS                                  SOURCE   STATUS
River flood      Area with flood risk            Geospatial analysis with official cart.             ISSUE DETECTED
Radon            Area with possible radon        Official record (municipal level)                   ATTENTION RECOMMENDED
Ground movement  Ground sinking ~2.0 mm/year     Geospatial analysis with official cart.             ATTENTION RECOMMENDED
```

**Fonte: existe a coluna, mas o conteúdo dela é método, não fonte.** "Geospatial analysis
with official cartography" e "Official record (municipal level)" descrevem *como* olharam,
não *quem* publicou. O nome da instituição aparece, sim, mas **na legenda do mapa e no
rodapé da página**, não na linha do item: CSN (radônio), NCSE-02 (sismicidade), IGME
1:1.000.000 e satélite EGMS (movimento de terreno), MITECO com período de retorno de 100
anos (cheia), EFFIS (área queimada), FIRMS (focos ativos), PNOA / Instituto Geográfico
Nacional (imagem aérea), OpenStreetMap ODbL (distâncias).

**Data: não existe por item.** A string `10/12/2026` aparece 30 vezes — duas por página, nas
15 páginas. É a **data de emissão do relatório**, não a data da fonte. O rodapé diz *"as of
its issue date"*. Então não há como saber, lendo o PDF, se a cartografia de cheia é de 2019
ou de ontem.

**Nisto o nosso esquema é estritamente mais forte.** Cada `afirmacao` nossa carrega `fonte`
com nome **e URL**, `data` da própria fonte, `nivel` de cobertura e `licenca`. A deles
carrega um rótulo de método por linha e uma data de emissão por relatório. Essa é a primeira
coisa que a gente tem e eles não.

## M.4 O que eles têm e nós não: duas cores

O rodapé declara a classificação completa, e ela tem **cinco estados**, não três:

> *"Classification (green/amber/red/blue/grey); blue = to be verified by the buyer; purple =
> checked with the Full Report + Land Registry (nota simple); **grey = not enough data**."*

- **verde / âmbar / vermelho** — os nossos três níveis de gravidade. Empate.
- **cinza = dados insuficientes** — a nossa `lacuna`, promovida a cor no mapa e a estado na
  tabela. Empate, e bom ver confirmado.
- **roxo** — marcador de upsell (só sai com o add-on registral). Não nos serve.
- **azul = a ser verificado pelo comprador.** **Este nos falta, e é um erro nosso.**

O azul é um estado que não existe no nosso banco: *"isto é sabível, mas não por banco de
dados nenhum — só por você, no local."* Hoje a gente só tem dois lados: sabemos (afirmação)
e não sabemos (lacuna). Falta o terceiro: **sabível apenas no local**.

E isso bate exatamente no Nível 3. Nosso nível 3 é "campo **nosso**" — nós fomos lá. Não há
estado para "campo **seu**". Para um turista isso é ouro: *"confirme na recepção onde é o
ponto de encontro"*, *"pergunte se a trilha está aberta"*. É honesto, é acionável, e é a
diferença entre uma lacuna que frustra e uma lacuna que **manda fazer algo**. Entra como
tarefa (#50).

Vale também copiar a prática do **"Scope of this block"**: cada bloco do PDF declara o que
ele *não* responde — *"It does not tell you whether the house has already suffered... and it
does not replace a technical inspection"*. É o nosso silêncio explicado da PARTE J, por
bloco em vez de por categoria.

## M.5 Dois consolos, e um achado de licença de brinde

**O bug deles é o bug que eu consertei ontem.** O PDF em inglês tem espanhol vazado dentro:
`PELIGROSIDAD FLUVIAL`, `PELIGROSIDAD MARÍTIMA`, *"Zona con riesgo de inundación"*, *"Zona
cercana al mar"* — em plena página de riscos naturais. É exatamente o defeito da PARTE I,
quando o crédito e o nome do PAEBM saíam em português dentro do relatório em inglês. Empresa
com cliente pagante e 4,7 no Trustpilot entrega isso. Serve de régua: a barra não é
perfeição, é honestidade.

**E eles respondem a nossa pergunta aberta de ODbL na prática.** O rodapé do PDF pago, de um
produto comercial vendido a € 29,90 na União Europeia, traz:

> *"Images: PNOA courtesy of © Instituto Geográfico Nacional · © OpenStreetMap contributors
> (ODbL)."*

E na página de serviços: *"Source: OpenStreetMap, © OpenStreetMap contributors, ODbL
licence."* Ou seja: tratam o PDF como **Produced Work**, atribuem, e vendem. É precisamente
a leitura a que a PARTE I chegou. **Não resolve a cláusula 4.6** (oferecer a base derivada a
quem recebe), que continua sendo a nossa pergunta de verdade — mas tira a opção A+C do campo
da teoria: é o que o mercado faz.

## M.6 As quatro conclusões que mudam decisão

**1. R$ 9,90 está errado em quase uma ordem de grandeza — e não se conserta subindo o
número.** Eles cobram 18× mais porque o relatório senta em cima de uma decisão de € 200 mil.
O nosso senta em cima de uma viagem de fim de semana. O problema não é o preço, é **quem
compra**. A C.2 já havia concluído que o relatório é validador de demanda e motor de
tráfego, não receita; isso confirma com número de terceiro. 5.094 relatórios em nove meses
dá cerca de **566 por mês** — para comparar com os ~1.667/mês que a C.2 calculou que R$ 9,90
exigiria só para pagar um salário.

**2. O funil deles é o nosso, invertido, e o deles é melhor.** Oito mapas grátis como isca de
SEO; o relatório do endereço específico como produto. Nós temos o mapa como produto e o
relatório como acessório barato. **Os mapas já existem no nosso site.** Falta a conversão:
"este mapa mostra o município — quer o seu endereço?"

**3. Existe um produto brasileiro vago e estamos a meio caminho dele.** "Comprar casa em Ouro
Preto / Mariana" junta barragem a montante, deslizamento, mancha de inundação, tombamento do
IPHAN e área de risco da Defesa Civil. A gente **já tem** a camada de barragem, a mancha, a
declividade e as 606 rotas. Ninguém faz isso no Brasil, e quem compra casa de R$ 400 mil paga
R$ 180 sem pestanejar. Não é o Sinal Verde turístico: é um vizinho que reusa a maior parte do
banco. Decisão sua, anotada como #51.

**4. A IA não é o eixo.** A GeoSure vende IA; a Hogarfax vende a **ausência** de IA como
selo ("AI-Free Runtime", "Nothing is made up by an AI"). As duas têm cliente. Então o
mercado não compra IA nem a falta dela: compra **confiança**. Isso fecha a C.3 com mais
força do que ela tinha.

## M.7 A comparação, nós três

| | **Sinal Verde** | **Hogarfax** | **GeoSure** |
|---|---|---|---|
| Objeto | lugar que você **visita** | imóvel que você **compra** | lugar que você **visita** |
| Eixo | risco físico do território | risco físico + jurídico do lote | ameaça humana |
| Geografia | MG → global | **só Espanha** | global |
| Preço | R$ 9,90 | **€ 29,90** avulso | US$ 4,99/mês |
| Entrega | instantânea | **até 24 h, revisada à mão** | instantânea |
| Lacuna declarada | **sim** | **sim** (cinza) | não |
| "Verificar no local" | **não — falta** | **sim** (azul) | não |
| Fonte nomeada por item | **sim, com URL** | não (só no rodapé e na legenda) | não |
| Data da fonte por item | **sim** | **não** (só data de emissão) | não |
| Barragem a montante | **sim** | **sim** | não |
| Nível 3 (campo nosso) | **sim — 606 rotas, pontos de encontro** | não | não |
| Educação / contribuição | planejado | não | não |
| IA | em aberto | **anti-IA como bandeira** | **IA como bandeira** |

## M.8 O que eu não verifiquei

- **5.094 e 4,7 são auto-declarados** na página deles. Não abri o Trustpilot.
- O PDF de exemplo avisa, em duas figuras, *"Real image from another property, shown for
  illustration; not the sample property"*. Honesto, mas significa que parte do exemplo não é
  de um imóvel real analisado.
- **Preço de API e de parceria não é público** ("contact us"). O "a partir de € 129/mês" é o
  plano Professional de checkout, não a API.
- Não conferi se as fontes que eles citam (MITECO, CSN, IGME, EFFIS, FIRMS, EGMS) permitem
  uso comercial. Se a gente for para o produto da #51, isso vira trabalho de marco 7 para o
  Brasil, não para a Espanha.

---

# PARTE N · Os 20 lugares semente — marco 10

Feita em 22/12/2026. Esta parte **fecha a pergunta #3** da lista abaixo, que estava aberta
desde o começo: *"Quais 20 lugares semente? Mesmo 'mundial' precisa de uma lista para o
Nível 2."*

A resposta fácil seria sentar e escrever vinte nomes. Uma lista assim não se defende numa
reunião, não se audita e não se refaz no ano que vem sem a mesma pessoa. Então a lista saiu
de duas fontes oficiais que se cruzam — e o cruzamento é a tese do produto inteiro.

## N.1 O número que justifica o produto

Antes da lista, o que a conta mostrou:

> **Dos 57 municípios de categoria A do Mapa do Turismo Brasileiro — o topo do turismo do
> país — 25 têm barragem de dano potencial alto dentro do próprio território.**
>
> Belo Horizonte tem treze. São Luís, doze. Brasília, seis. O dado está aberto há anos no
> SNISB, e nenhum aplicativo de viagem diz isso a ninguém.

É o melhor argumento de venda que este projeto produziu até agora, e não foi escrito: foi
contado. No país inteiro são **3.997 barragens de dano potencial alto, em 1.451
municípios**.

"Dano potencial alto" é a classificação oficial do que acontece **se** romper — gente ou
patrimônio abaixo. **Não é probabilidade de romper**, que é a categoria de risco, outra
coluna do mesmo cadastro. Uma barragem novinha e bem mantida com uma cidade embaixo é dano
potencial alto e risco baixo. Confundir as duas é a maneira mais fácil de assustar alguém
com um dado que diz outra coisa, e por isso o molde escreve *"se romperem"* por extenso.

## N.2 Por que nenhum critério sozinho serve

As duas fontes falham de maneiras opostas, e isso ficou medido:

| critério sozinho | o que dá | por que não serve |
|---|---|---|
| **só demanda turística** | São Paulo, Rio, Brasília, Salvador, Fortaleza… | dezoito capitais. Prova que capital tem gente, não que o produto tem razão de existir |
| **só número de barragens** | Uruguaiana (84), Alegrete (69), São Borja (55), Dom Pedrito (46) | a fronteira do Rio Grande do Sul inteira: açudes de arroz, e o turista não está lá |

Uruguaiana tem 84 barragens de dano potencial alto e 67 mil visitantes por ano. É o
contraexemplo perfeito, e foi ele que matou o critério simples.

## N.3 A regra, e as duas portas

**Porta 1 — o cruzamento (16 lugares).** No Mapa do Turismo com demanda doméstica ≥ 200.000
**e** ≥ 5 barragens de dano potencial alto no SNISB. Ordem: número de barragens, desempate
por demanda. **Teto de 3 por UF**, senão a lista vira um retrato do Rio Grande do Sul e de
Minas, e "mundial" começa torto.

**Porta 2 — onde já fomos (4 lugares).** Mariana, Catas Altas, Recife e Capitólio não passam
no corte — e são os lugares de maior cobertura do banco hoje, porque são os únicos com
Nível 3: as 606 rotas, os pontos de encontro, as sirenes, a série do CEMIT. Deixá-los de
fora seria escolher a regra contra o dado.

Os cortes foram **medidos antes de escolhidos**, e estão no código para poderem ser mudados
com a conta na mão:

| corte | quantos | UFs | |
|---|---|---|---|
| demanda ≥ 200k, barragens ≥ 5 | 22 | 13 | ✅ escolhido |
| demanda ≥ 200k, barragens ≥ 3 | 33 | 17 | largo demais |
| demanda ≥ 500k, barragens ≥ 3 | 11 | 11 | curto demais |
| demanda ≥ 150k, barragens ≥ 6 | 20 | 11 | menos diverso |

## N.4 A lista

| # | lugar | UF | cat. | barragens DPA | porta |
|---|---|---|---|---|---|
| 1 | Bagé | RS | C | 17 | cruzamento |
| 2 | Ouro Preto | MG | B | 15 | cruzamento |
| 3 | Belo Horizonte | MG | A | 13 | cruzamento |
| 4 | Santa Maria | RS | B | 13 | cruzamento |
| 5 | Parauapebas | PA | B | 13 | cruzamento |
| 6 | São Luís | MA | A | 12 | cruzamento |
| 7 | Sobral | CE | C | 12 | cruzamento |
| 8 | Poços de Caldas | MG | B | 11 | cruzamento |
| 9 | Marabá | PA | B | 9 | cruzamento |
| 10 | Camaçari | BA | B | 9 | cruzamento |
| 11 | Mata de São João | BA | A | 8 | cruzamento |
| 12 | Caruaru | PE | B | 7 | cruzamento |
| 13 | Rio Verde | GO | B | 7 | cruzamento |
| 14 | Brasília | DF | A | 6 | cruzamento |
| 15 | Londrina | PR | B | 6 | cruzamento |
| 16 | Pelotas | RS | B | 6 | cruzamento |
| 17 | Mariana | MG | B | 13 | já fomos |
| 18 | Catas Altas | MG | C | 1 | já fomos |
| 19 | Recife | PE | A | 0 | já fomos |
| 20 | Capitólio | MG | C | 1 | já fomos |

Dez estados. Cortados pelo teto por UF, e que entram primeiro se a lista crescer: Porto
Seguro (BA), Campo Grande (MS), Caxias do Sul (RS), Campina Grande (PB), Palmas (TO) e Juiz
de Fora (MG), todos com 5.

**Bagé é o achado mais duro da lista:** 17 barragens de dano potencial alto e **nenhuma com
plano de ação de emergência declarado** no cadastro. Isso não quer dizer que não exista
plano — quer dizer que nenhum foi declarado, e é essa a frase que o molde usa.

## N.5 O que foi preciso construir para a lista valer

Uma lista de nomes não é entrega: o marco pede **Nível 2 real**. Até aqui o único trabalhador
de Nível 2 que respondia fora dos três municípios do piloto era o do número de emergência.
Entraram dois, os dois nacionais:

- **`n2_barragem_br`** — as barragens de dano potencial alto do município, pelo SNISB, em
  qualquer coordenada do Brasil. Diz quantas são e quantas não declararam PAE. **Não** diz
  até onde a água chegaria: isso é a mancha, vem do PAEBM, é campo nosso e só existe em três
  municípios. O trabalhador nunca produz a frase *"está fora da mancha"*, que é a única que
  tranquiliza.
- **`n2_socorro_br`** — as unidades que atendem pelo SUS no município, pelo CNES.

## N.6 Três erros que esta etapa cometeu, e o que cada um ensinou

Nenhum dos três foi erro de código que estoura. Os três produziam **frase falsa publicável**,
que é a única categoria de defeito que este produto não pode ter.

**1. O código IBGE que abriu o município errado.** A porta 2 era identificada por código, e
o de Capitólio estava errado: `3113909` é Carmo da Cachoeira. O dicionário devolveu a linha
sem reclamar e a lista saiu com um município de 4.510 visitantes no lugar do cânion. É a
armadilha que o próprio arquivo documenta três telas acima de onde ela aconteceu. Agora o
código tem de concordar com o nome, e a função morre se não concordar.

**2. O acento que devolveu zero.** O SNISB foi consultado com
`UPPER(ING_NM_MUNICIPIO)='BAGE'`, sem acento, porque é assim que se comparam nomes em todo o
resto do projeto. O banco respondeu `{"count": 0}` — sem erro, sem aviso — e o relatório de
Bagé saiu dizendo *"o cadastro nacional não registra nenhuma barragem de dano potencial alto
em Bagé"*. Bagé tem dezessete. **Um cadastro que responde zero para a pergunta errada é pior
do que um que recusa:** a frase falsa é publicável, soa tranquilizadora, e é exatamente a
frase que não se pode errar. Agora pergunta-se com acento e, se vier zero, sem.

**3. O campo que não vinha na lista.** O trabalhador do CNES procurava `tpSempreAberto` na
lista do município para dizer *"há N unidades sempre abertas"*. Esse campo só existe na ficha
individual. Não achando, concluiu que não havia nenhuma — e o relatório de Ouro Preto saiu
dizendo que a cidade não tem unidade aberta de madrugada, com a Santa Casa aberta 24 horas a
2,5 km da Praça Tiradentes. Agora o trabalhador afirma só o que a lista sustenta (quantas
atendem pelo SUS) e **declara a lacuna em voz alta**; a resposta cheia é trabalho da ficha,
que tem `postos_cnes.py`.

> O padrão dos três: **ausência lida como negação**. Código errado → outro município;
> consulta errada → zero; campo ausente → nenhum. Em cada caso o sistema tinha como saber que
> não sabia, e respondeu como se soubesse.

## N.7 A rodada dos vinte, e o limite que ela encontrou

O relatório rodou nos vinte (`python3 -I dados/relatorio.py --semente`):

> **20 dos 20 lugares têm pelo menos uma afirmação de Nível 2 publicável**, com média de 6,9
> por lugar e 138 no total. **Nenhuma afirmação foi barrada por licença** — as fontes novas
> entraram com a licença conferida antes de serem usadas.

Por lugar, a cobertura vai de **5 afirmações de Nível 2** (Brasília) a **9** (Ouro Preto).
Os três do piloto são os únicos com Nível 3: Ouro Preto e Mariana com 2, Catas Altas com 3.

E a rodada encontrou outra coisa, que vale mais que o placar: foi a primeira vez que o
projeto consultou as fontes **em escala**, e as duas gratuitas disseram não. Catorze falhas
de clima com **429 Too Many Requests** do Open-Meteo e duas de emergência com **629** do
Nominatim. Dezesseis falhas em vinte lugares, nenhuma por erro de código.

**Pus uma pausa de 20 s entre lugares para reduzir a perda, e ela não reduziu:** a segunda
rodada deu **18** falhas em vez de 16, e levou sete minutos a mais. O número está aqui porque
foi medido, não porque convém. A explicação é que o limite do Open-Meteo não é de rajada, é
de **janela longa** — a cota do dia. Espaçar não devolve cota.

Isso não é defeito a consertar com `sleep`: é a PARTE I acontecendo na prática. O plano
grátis do Open-Meteo é para uso **não comercial** (I.3) e a política do Nominatim proíbe
consulta **sistemática** (I.2). **Vinte lugares já estouram a cota; um produto não cabe
nela.** A solução tem nome no plano — índice próprio e clima pago ou local — e agora tem
número para justificar o gasto.

## N.8 As licenças, conferidas antes do uso

| fonte | licença | como foi usada |
|---|---|---|
| **Categorização dos Municípios Turísticos** (MTur) | **ODbL**, declarada pelo portal (`odc-odbl`) | critério de seleção. Pela cláusula 4.5 c, *"Use of a Derivative Database internally within an organisation is not to the public"*. Sai a lista dos vinte e a categoria de cada um, atribuída; a tabela dos 3.285 municípios **não** é redistribuída |
| **SNISB** (ANA) | **FATO_PUBLICADO** | o portal não declara licença nem termos — conferido na home e no serviço ArcGIS, que devolve `copyrightText` vazio. Dois fundamentos: o sistema é instituído pela **Lei nº 12.334/2010**, e o próprio portal diz *"O cidadão pode navegar livremente, fazer pesquisas, acompanhar a situação das barragens"*. Sai a contagem por município, não as 3.997 fichas |
| **CNES** (Ministério da Saúde) | **FATO_PUBLICADO** | mesma análise de `docs/44` §4.6 |
| **Nominatim** | ODbL | a coordenada aproximada, e nada mais |

## N.9 O que a lista não mede, e está dito no arquivo

A regra mede risco por **barragem**, porque é o único risco com cadastro nacional, por
município, com classificação oficial de dano. Deslizamento tem carta do SGB em parte dos
municípios; mar, trilha e doença não têm cadastro equivalente. **Um destino de praia entra
por fluxo, não por risco medido** — e isso é lacuna da regra, não do lugar. Recife está na
lista com zero barragens, pela porta 2.

Duas outras, registradas no próprio JSON:

- **A demanda é de 2017/2018.** É o dado mais novo que o MTur publicou em formato aberto; o
  de 2019 existe só em XLS binário, e a plataforma viva do Mapa do Turismo aponta para
  `localhost:8080` num arquivo de configuração publicado — está quebrada.
- **Seis dos vinte pontos são o centróide do município, não da cidade.** O arquivo diz qual
  é qual, por lugar, em `ponto.tipo`. A diferença não é pequena: em Ouro Preto são 17 km
  entre um e outro.

**Arquivos:** `dados/lugares_semente.py` → `dados/mapa/lugares-semente.json`;
`site/dados/relatorios-semente.json` é a rodada dos vinte.

---

# PARTE O · A ficha de viagem, e a conta do pagamento — marco 11

Feita em 22/12/2026. O marco diz *"depois de existir algo que valha R$ 9,90"*, e a PARTE
N acabou de construir esse algo: Nível 2 em qualquer município do Brasil. Esta parte é a
peça que a pessoa recebe, e a conta de cobrar por ela.

## O.1 O corte: o que é grátis, o que é pago

Não é "as três primeiras seções de graça". O corte é o mesmo eixo que organiza o banco
inteiro — e é por isso que ele se defende numa reunião:

| | o que entra | por quê |
|---|---|---|
| **GRÁTIS** | **Nível 1** — altitude, série de clima, catálogo de sismo, o que o OSM mapeou perto. Mais **todas as lacunas** | qualquer um calcula com dado mundial. E a lacuna é de graça por projeto: ela alimenta a wikipédia e pede ajuda |
| **PAGO** | **Nível 2 e 3** — barragens do SNISB, mancha do PAEBM, ZAS, sirenes, pontos de encontro, rotas. Mais **o que fazer** | exige cadastro nacional ou campo nosso. É o que ninguém mais tem |

A consequência é dura e fica assim de propósito:

> **Em lugar sem Nível 2 não há o que vender, e a peça diz isso em vez de cobrar.**

Em Kyoto a folha 2 sai escrito *"Uma ficha deste lugar ainda não vale o que custa — e por
isso ela não é vendida"*, e o Nível 1 vai junto de graça. É o oposto exato do concorrente
da PARTE M, que devolve nota de 1 a 100 para qualquer coordenada do planeta.

## O.2 A peça: quatro folhas A4 que funcionam sem sinal

O relatório grátis (`site/relatorio.html`) é uma página: responde *"o que se sabe daqui"* a
quem está decidindo. A ficha paga (`site/relatorio-pago.html`) é um **documento**, e
responde outra coisa: *"o que eu levo comigo"*.

| folha | o que tem |
|---|---|
| **1 · capa** | o achado em tarja âmbar, **a resposta colada embaixo em verde**, o corte do terreno, e três números: o que é oficial, o que é calculado, o que falta |
| **2 · o que existe aqui** | uma ficha por afirmação: número grande, rótulo curto, fonte e data. Nível 2 e 3 em cima; Nível 1 embaixo, marcado como "de graça no site" |
| **3 · o que fazer** | os passos de resposta, numerados, e os telefones em caixa grande |
| **4 · o que não sabemos** | as lacunas, uma a uma, e de onde veio cada número |

Ela **abre de pendrive**. `fetch()` não funciona em `file://`, e metade da razão de pagar é
levar o arquivo para onde pode não haver sinal — então o banco entra por `<script src>` e o
teste abre o arquivo direto, sem servidor.

## O.3 O desenho que justifica o preço

Numa ficha o produto mostra duas medidas que parecem brigar e não brigam:

> **A mancha é PLANTA** e diz que a área foi alcançada.
> **A margem é COTA** e diz a que altura.

Em Antônio Pereira a planta da simulação cobre o lugar **e** o terreno está 4 m acima do
ponto mais próximo que a água atingiu, a 150 m. Em frase, parece contradição; em corte,
qualquer pessoa entende em dois segundos — e é por isso que a capa traz o corte desenhado,
com a cota da água, a cota do chão e a faixa entre as duas.

As duas afirmações saem com `conflito_com` apontando uma para a outra. O esquema tem esse
campo desde o marco 1 e esta é a primeira vez que ele serve.

Isso obrigou a ligar o molde **`margem_acima`**, que existia desde o marco 4 e que
**nenhum trabalhador produzia** — o número mais valioso do banco estava órfão.

## O.4 A frase oficial que o produto NÃO repassa

As classes hidrodinâmicas do PAEBM descrevem o que acontece onde a água chega. Nas altas,
o texto oficial é *"Inseguro para veículos e pessoas"* — repassar isso é o nosso trabalho.
Nas baixas, ele diz **"Geralmente seguro para veículos, pessoas e edifícios"**, e essa sai.

Em Catas Altas ela chegou a aparecer na capa. A frase é verdadeira **dentro da tabela de
classes**, que fala da lâmina d'água numa célula, e vira outra coisa numa ficha de viagem
logo abaixo do nome de uma cidade: quem lê não vê "classe H1 da simulação", vê o produto
dizendo que o lugar é seguro.

O `docs/41` não abre exceção: **a palavra "seguro" só existe sendo negada**. Nem entre
aspas, nem com a fonte do lado. Onde a classe é baixa, a peça diz *"a simulação oficial
classifica o alcance aqui numa faixa de dano menor — o número acima é o que dizemos a
respeito"*, e o número fala por si.

O teste que pegou isso teve de ser reescrito: a primeira versão lia o **arquivo** e a frase
vinha do **banco**. Agora ele lê o DOM montado, lugar por lugar.

## O.5 A conta de cobrar — taxas conferidas em 22/12/2026

A C.2 dizia *"cartão a ~4% + R$ 0,40 fixo tira ~8% de um ticket de R$ 9,90"*. **Conferido
na origem, está pessimista:** o Mercado Pago não cobra taxa fixa por transação.

| meio | taxa | de R$ 9,90 sobra | perde |
|---|---|---|---|
| **Pix** | 0,99% | **R$ 9,80** | 1,0% |
| Pix, CNPJ acima de R$ 15 mil/mês | 0,49% | R$ 9,85 | 0,5% |
| Cartão, recebimento em 30 dias | 3,98% | R$ 9,51 | 4,0% |
| Cartão, recebimento na hora | 4,98% | R$ 9,41 | 5,0% |

Então **Pix no Brasil custa 1%, não 8%** — e isso muda a conversa. O problema de R$ 9,90
nunca foi a taxa: é o volume. Com margem de 50%, ainda são cerca de 20 mil fichas por ano
para pagar um salário. É meta de tráfego, não de produto, e segue valendo o papel que a C.2
deu ao relatório: **validador de demanda e motor de tráfego**, com a receita do banco vindo
de prefeitura e escola.

> **Ressalva:** os números acima são de páginas de marketing do próprio Mercado Pago, sem
> data de vigência declarada. Conferir na tabela oficial antes de pôr num slide.

## O.6 O que falta, e por que não dá para fazer aqui

A peça existe e se testa. **O pagamento em si não foi montado, e não é teimosia:**

- exige **CNPJ ou MEI** no nome de alguém — decisão de sócio, não de código;
- exige **conta no gateway** e credencial, que não devem existir neste repositório;
- exige **servidor**, e o site é estático no GitHub Pages: validar um pagamento no navegador
  é o mesmo que não validar.

O caminho mais curto quando houver CNPJ: **link de pagamento do Mercado Pago** com Pix, e a
ficha entregue por link assim que o webhook confirma. Isso tira o servidor da conta no
começo — a plataforma hospeda a página de pagamento e manda o aviso.

**Arquivos:** `site/relatorio-pago.html` (a peça), `testes/testa_ficha_paga.js` (29
checagens, abre por `file://`), `dados/relatorio.py --remoldar` (atualiza as tabelas de um
banco já gerado sem gastar cota de API).

---

# PARTE P · A aula, e o caderno que a gente não leu — marco 12

Feita em 23/12/2026. O marco pede "uma aula, uma categoria", para *"provar o formato de
educação antes de vender a secretaria"*. A categoria escolhida foi a que a PARTE D.1 já
tinha deixado engatilhada, com a condição junto:

> **"Dizem que tem um caracol na Cachoeira do Brumado."**
> O que é, o que a fonte oficial registra de ocorrência ali, e o que fazer se tiver
> contato. — **a publicar somente depois de conferir o SINAN.**

Esta parte é o cumprimento dessa condição.

## P.1 Por que esta categoria, e não barragem

Barragem é o que o projeto sabe melhor — e é o pior começo para escola. Em Mariana o
assunto tem luto dentro, o `docs/41` já proíbe jogo sobre rompimento, e uma aula de
estreia que mexe nisso testa a nossa sensibilidade, não o nosso formato.

A esquistossomose testa o formato no caso difícil pelo motivo certo: **é boato de verdade,
circulando sobre um lugar de verdade**, e a resposta honesta não é "não se preocupe" nem
"não vá".

## P.2 O que separa isto de uma cartilha

Uma cartilha de esquistossomose serve para o Brasil inteiro, e por isso não responde à
pergunta que a pessoa fez — que é sobre a cachoeira onde ela vai no domingo. A aula tem
três partes, nesta ordem, e a do meio é a que ninguém mais tem:

| | | |
|---|---|---|
| **o que é** | a corrente de transmissão | qualquer cartilha tem |
| **o que está registrado AQUI** | SINAN, por município | **só nós** |
| **o que fazer** | quatro passos, todos citados | qualquer cartilha tem |

## P.3 As nove telas

| tela | o que faz |
|---|---|
| 1 | **o boato**, na voz em que ele chega |
| 2 | **"sozinho, ele não transmite nada"** — e a palavra *obrigatoriamente*, da norma, em corpo 70 |
| 3 | **a corrente**: cinco coisas têm de acontecer, em ordem |
| 4 | **quebre um elo** — tocar num elo apaga ele e todos os seguintes |
| 5 | **o relógio**: 11h–15h, quando a larva é liberada |
| 6 | **o número daqui**: Mariana no SINAN, ano a ano |
| 7 | **são dois cadernos, a gente leu um** |
| 8 | **o que fazer**: quatro passos, cada um com a citação na tela |
| 9 | de onde veio cada coisa |

A tela 4 é o coração: quebrar o elo 2 — **esgoto tratado** — derruba a corrente inteira do
mesmo jeito que quebrar o 5, e é muito mais barato. A criança descobre isso tocando, não
ouvindo.

A tela 2 é o que desarma o boato, e é citação literal: *"Schistosoma mansoni, para ser
transmitido, necessita, **obrigatoriamente**, sair do hospedeiro definitivo (homem), passar
por ciclo complementar no interior do hospedeiro intermediário (caramujo)"*. **O caramujo
que nunca encontrou o ovo não transmite nada.**

## P.4 O que o SINAN mostrou, e o que ele esconde

Casos confirmados, 2007–2026, pelo código IBGE:

| município | casos notificados | último ano com registro |
|---|---|---|
| **Mariana** | **299** | 2018 |
| Ouro Preto | 94 | 2025 |
| Catas Altas | 25 | 2021 |

E então veio o achado que virou a tela mais importante. A diretriz de 2024, seção 8.3:

> *"A esquistossomose é doença de notificação compulsória nas áreas **não endêmicas** [...]
> Entretanto todas as formas graves, independentemente da área, devem ser notificadas."*
> *"Nas áreas endêmicas, é utilizado o **SISPCE** para os registros [...]"*

**Minas é área endêmica.** Logo, em Mariana notificar ao SINAN não é obrigatório, exceto
para as formas graves. O 299 é um **piso**, não um retrato, e "nenhum caso desde 2018" seria
exatamente o defeito que custou três frases na ficha paga: ausência de registro lida como
ausência de fato.

A tela 7 diz isso em desenho, não em parágrafo: dois cadernos lado a lado, **299** e **?**.

**Fica uma lacuna nova e nomeada:** o SISPCE, que não lemos. Entra na wikipédia das lacunas
(marco 13).

## P.5 Quatro erros, e o que cada um ensina

1. **O TabNet serve HTML 4 solto** — `<TR>` e `<TD>` sem fechamento. O parser procurava
   `</TD>` e devolvia tabela vazia: 616 municípios lidos como zero. Tabela vazia que passa
   por "não há casos" é a mesma família de erro de sempre.
2. **Faltava um filtro no POST** e o TabNet respondeu com o cabeçalho certo e nenhuma linha
   — a resposta tinha 108 KB e parecia completa.
3. **"CATAS ALTAS" e "CATAS ALTAS DA NORUEGA"** — dois municípios a 180 km, 25 e 67 casos,
   e o TabNet trunca o nome em 22 caracteres. Casar por nome publicaria o número do
   município errado. Casa-se pelo código, sempre. *(É o terceiro parente: o código do IBGE
   que apontava para Carmo da Cachoeira em vez de Capitólio, e o SNISB sem acento que
   respondeu zero para Bagé, que tem dezessete barragens.)*
4. **Três seções citadas com o endereço errado** — escrevi "4.1 Fase aguda", "4.2
   Diagnóstico laboratorial" e "8.7 Objetivos do programa" pelo assunto do trecho, sem ler
   o sumário. Os três números existem e apontam para outro conteúdo, **o que é pior do que
   não citar**: quem conferir acha a seção, não acha a frase, e conclui que inventamos.
   Agora há `SECOES_CONFERIDAS`, e o teste recusa endereço que não esteja nela.

## P.6 Onde isto fica

`site/aula/esquistossomose.html` (abre de pendrive, por `<script src>`), gerada por
`dados/aula.py`, que lê o SINAN por `dados/esquisto.py` — captador que funciona para
**qualquer município do Brasil**: 2.417 têm registro. `testes/testa_aula.js`, 52 checagens.
O link mora no fim da porta de entrada, não entre as abas, porque **quem compra educação é
a Secretaria, não o turista** (D.2).

---

# PARTE T · A escuta, e a diferença entre descobrir e confirmar — marco 9

Feita em 23/12/2026. **O último marco de construção do plano.**

## T.1 O que as fontes de verdade deram

A PARTE H.4 listou o que seria alcançável. Testado neste ambiente:

| canal | resultado |
|---|---|
| **DuckDuckGo autocomplete** | **funciona**, e é o mais valioso: devolve a redação exata da dúvida |
| **Google Notícias (RSS)** | **funciona**, para a notícia local |
| Google autocomplete | responde `["termo",[]]` — lista vazia. Não se finge que funcionou |
| Reddit | a rede deste ambiente não o alcança, e não é liberável |
| X, Facebook, Instagram | fechados por termo de uso, como H.4 já previa |

**224 frases sondadas em 6 lugares → 72 pautas, 48 descobertas.** O banco já
responde 18; 54 viram pauta de captação.

## T.2 A frase do Fábio estava no autocomplete

> *"Deixei de ir a Mariana porque achei que a barragem destruiu a cidade."*

Sondando `mariana mg é`, a terceira sugestão que volta é **"mariana mg
desastre"**. O medo que não existe em documento oficial nenhum está ali, escrito
por muita gente, de graça, agregado.

E o banco responde: *o cadastro nacional registra 13 barragens em Mariana
classificadas como de dano potencial alto* — SNISB, nível 2. **A escuta achou a
pergunta; a captação já tinha a resposta; ninguém tinha juntado as duas.**

## T.3 Descobrir não é confirmar — e a diferença é metodológica

Sondar `mariana rompimento` devolve *"rompimento da barragem de mariana"*.
Parece descoberta e não é: **eu plantei a palavra.** O que voltou foi o meu
próprio termo, reescrito.

> **Um prefixo que já carrega a palavra de risco não descobre medo: confirma o
> meu.** Só o prefixo neutro traz o que as pessoas perguntam sozinhas.

Por isso os prefixos estão em dois grupos, cada pauta diz de qual veio, e só a
neutra conta como descoberta. Das 72, **24 eram plantadas por mim** — e estão
marcadas como tal em vez de inflarem o número.

## T.4 A trava, e por que ela é o produto

A escuta **não tem permissão** de escrever `numero` nem `nivel`. Não basta não
escrever: `monta_pauta()` monta um dicionário de chaves fechadas, confere contra
`_PROIBIDAS`, e `monta()` confere de novo depois do cruzamento — se alguém
acrescentar o campo um dia, **o script para em vez de publicar**.

O motivo, do H.2: *um feed sobre segurança de bairro é um mapa de crime
construído por boato.* Publicar "a rua X é perigosa porque três pessoas
postaram" seria virar o problema que o projeto nasceu para resolver.

Nenhuma pessoa é identificada: o autocomplete devolve frases agregadas, nunca um
autor, um perfil ou um post.

## T.5 Quatro erros, e três são o mesmo erro

**1. Notícia não é pergunta.** O pareamento por categoria produziu *"Mariana
registra temporal com 50 mm em menos de 2 horas"* respondido com *"a previsão
soma 0,1 mm nos próximos 3 dias"*. Uma é o que caiu, a outra é o que vem. **O
banco não responde uma notícia — ele a absorve depois, se houver laudo.** Notícia
é sempre pauta de captação.

**2, 3 e 4 são lugares que não são o lugar:**

| entrou como | era |
|---|---|
| "vila mariana é seguro" → Mariana, MG | bairro de São Paulo, 600 km |
| "Previsão para **Catas Altas da Noruega**" → Catas Altas | outro município, 180 km |
| "Enxurrada no Nepal **lembra** tragédias como Brumadinho" | notícia do Nepal |

O segundo é **exatamente o par que já custou caro em `dados/esquisto.py`** — 25
casos de esquistossomose num, 67 no outro. Lá a solução foi casar pelo código do
IBGE; aqui não há código, só o título do jornal. A lista de xarás é **manual** e
tem de crescer com os lugares: "Ouro Preto do Oeste" não se deduz de regra
nenhuma, e tentar deduzir por *nome + de/da/do* recusaria "Deslizamento em Ouro
Preto **de madrugada**", que é notícia legítima.

O terceiro: **citar não é noticiar.** Se um marcador de comparação vem antes do
nome, o lugar entrou de exemplo.

## T.6 O que a escuta achou e o banco não sabia

- **Deslizamento atingiu um hotel tombado em Ouro Preto**, 21–22/11/2026, em
  quatro veículos. Temos `lacuna_deslizamento` aberta lá.
- **Barragem Forquilha I teve o nível de emergência reduzido** (26/08/2026) — e a
  Forquilha I está no nosso banco. Quase se perdeu na deduplicação, porque o nome
  do lugar aparece em toda manchete e inflava a semelhança.
- **"Mineração gera medo e angústia entre moradores de Ouro Preto"** — Assembleia
  Legislativa de MG. O medo nomeado por fonte institucional.
- **Brumadinho**: muita pergunta, **zero resposta nossa**. É a prova de que a
  escuta define a fila — onde há demanda e não há dado, é ali que vale trabalhar.

**Arquivos:** `dados/escuta.py`, `site/escuta.html`, `testes/testa_escuta.js`
(753 checagens). Ligado na porta de entrada, antes das lacunas — é ela que as
descobre.

---

# PARTE S · A apresentação, e o número que envelheceu calado

Feita em 23/12/2026, ao perguntar "o que fazemos agora?" duas semanas antes da
reunião de janeiro. O levantamento do estado deu isto:

| | |
|---|---|
| Marcos do plano | **13 de 14 feitos** |
| Páginas no ar | 15 |
| Commits | 103 |
| Falta construir | **1** — o trabalhador de escuta (marco 9) |

## S.1 O buraco que o levantamento achou

**`apresentacao.html` — a peça que se abre numa reunião — tinha zero links para a
ficha paga, a aula e a wikipédia das lacunas.** As três entregas mais fortes do
mês eram invisíveis para quem não abrisse o repositório.

E havia coisa pior dentro dela:

```html
<span class="numerao">56</span> afirmações com fonte
<span class="numerao">37</span> lacunas declaradas na tela
```

Os números reais eram **358** e **198**. Estavam digitados à mão desde novembro.

> **Número digitado não envelhece com aviso: ele só fica errado em silêncio.**
> A peça que vende o projeto passou um mês subestimando-o em seis vezes, e nada
> no projeto tinha como notar.

Toda outra peça já seguia a regra *nenhum número digitado no HTML*. Esta era a
única exceção — e justamente a primeira que um avaliador lê.

## S.2 O que foi feito

`dados/placar.py` conta do que existe, lendo os mesmos arquivos que o site serve,
e grava `site/dados/placar.js`. O placar passou a mostrar:

**358** afirmações com fonte · **198** lacunas declaradas · **25** lugares em três
continentes · **172** vindas de cadastro nacional · **606** rotas de fuga ·
**38** moldes em três idiomas.

Uma seção nova, *Três peças novas — uma para cada comprador*, liga as três a quem
paga por elas: a ficha ao **turista**, a aula à **escola**, as lacunas a **quem
mora lá**.

`testes/testa_apresentacao.js` (40 checagens) recusa daqui em diante qualquer
número do placar escrito dentro de `<span class="numerao">`, e confere que cada
cartão traz um número que existe no banco. A checagem [3b] guarda nominalmente o
56 e o 37, para o caso de alguém reescrever a seção de memória.

## S.3 Dois erros de desenho no caminho

**Entidade HTML crua.** O número passa por `esc()`, que escapa o `&` de propósito —
de modo que um `&nbsp;` escrito ali aparecia literal na tela: `R$&nbsp;9,90`.
Caracteres de verdade resolvem; a checagem [4] agora recusa entidade em número.

**Um cartão estourando a grade.** O texto da terceira peça era o dobro dos outros
dois, e a coluna transbordava enquanto as vizinhas ficavam vazias. Os três textos
têm agora o mesmo tamanho, e a checagem [4] cobra isso em caracteres.

## S.4 O que isto muda no diagnóstico

**Construir deixou de ser o gargalo.** O que trava agora são as seis decisões da
lista de perguntas abertas — CNPJ, quem modera a fila, piso de cobertura para
cobrar, o "sim" da ODbL, se a IA fala quando o banco está em silêncio, e a busca
de lugar. Nenhuma delas é código.

---

# PARTE R · A wikipédia das lacunas — marco 13

Feita em 23/12/2026. A ideia é de B.4 e é a melhor coisa que saiu da reunião:
*"não sabemos tal coisa, se você souber nos responda."* É o oposto de um feed —
**a gente publica a lacuna, não o boato.**

## R.1 A correção que tornou isto construível

> **Wander, 10/12:** *"não é wikipédia no sentido de editar. O usuário ENVIA
> informação nova; não mexe no que já está lá."*

Sem ela: histórico de versão, reversão, moderação de edição, guerra de edição.
Com ela: **caixa de entrada**, e nada disso existe. É a diferença entre um
projeto de dois anos e uma página.

## R.2 O que o número mostrou, e que vale dizer em voz alta

**198 perguntas abertas em 25 lugares, de 9 tipos.** E o achado:

> **Sete dos nove tipos estão abertos em TODOS os 25 lugares.**

Isso não é desleixo nosso, e a página diz isso com todas as letras: não existe,
no Brasil, fonte publicada por município para aquelas sete perguntas. **A lacuna
que se repete em 25 de 25 lugares não é tarefa pendente — é um buraco do país, e
nomeá-lo é o serviço.** A grade de lugar × tipo mostra isso num olhar: colunas
inteiras azuis.

E custou zero de conteúdo novo: um molde com `lacuna: true` **já é** uma pergunta
aberta. A lista inteira saiu da estrutura que existia.

## R.3 O molde explica; a wikipédia pergunta

O molde do banco diz *"não sabemos quantas dessas unidades ficam abertas de
madrugada: o cadastro só diz isso na ficha de cada uma…"*. Está certo no
relatório, onde a pessoa quer saber **por que** falta.

Aqui ela precisa de outra coisa. Quem mora em Antônio Pereira não sabe o que é
ficha de cadastro; **sabe qual posto abre de madrugada.** Nove perguntas novas,
escritas uma a uma, em voz de gente:

| em vez de | a pergunta |
|---|---|
| lacuna_unidade_sempre_aberta | *Qual posto ou hospital daqui atende de madrugada?* |
| lacuna_deslizamento | *Que encosta daqui já escorregou, ou dá medo quando chove forte?* |
| lacuna_doenca | *Que doença se pega aqui que quem vem de fora não imagina?* |
| lacuna_conselho_local | *O que você diria a quem chega aqui pela primeira vez?* |

O texto explicativo não some: fica embaixo da pergunta escolhida, no formulário.

## R.4 A regra 3, visível antes de enviar

A terceira regra de B.4 — *contribuição sem fonte nunca ganha `validada_por`* —
costuma virar letra miúda. Aqui ela é **o maior elemento da tela**: enquanto a
pessoa digita, um painel mostra se aquilo vai virar **afirmação** (verde, com a
fonte junto) ou **relato** (âmbar, dito assim). Nenhum dos dois é recusado. A
diferença é que ela é mostrada **antes**, não descoberta depois.

E a pergunta do conselho local é a única da lista que **não pede documento
nenhum** — conselho de morador vale muito, e vale como relato.

## R.5 O erro que o teste agora trava

`COMO_RESPONDER` estava indexado por **categoria**, e dois pares de moldes
dividem categoria:

```
lacuna_conselho_local     e  lacuna_unidade_sempre_aberta  -> socorro
lacuna_animal_peconhento  e  lacuna_unidade_soro           -> animal_peconhento
```

Resultado: *"o que você diria a quem chega aqui?"* respondia **"quem saberia:
quem trabalha na unidade"**, e a pergunta do bicho peçonhento mandava procurar
soro. Certo para a categoria, errado para a pergunta. A chave é o molde — e a
checagem [4b] agora recusa dois moldes que compartilhem o mesmo "quem saberia".

Dois outros, menores: `São Luís` caía depois de `Sobral` (acento depois de z na
ordem de código), e `Mariana (sede)` ficava longe de `Mariana, MG`, que é o mesmo
município noutro recorte — o distrito tem dado de campo nosso, o município tem o
cadastro nacional. Lado a lado se explicam; separados pareciam duplicata.

## R.6 O envio automático não existe, e a página admite

O site é estático: não há servidor para receber a fila, e **um formulário que
finge enviar é pior do que nenhum**. O botão monta a resposta pronta para colar.
A estrutura — que é a parte difícil — está feita; quando houver caixa de entrada,
muda só o transporte.

**Fica em aberto a pergunta #5:** *quem é o moderador?* Fila sem moderador é
feed. A decisão do canal (e-mail, formulário hospedado, issue pública) é sua, e
muda quem modera.

**Arquivos:** `dados/lacunas.py`, `site/lacunas.html`, `testes/testa_lacunas.js`
(69 checagens). Ligado na porta de entrada, antes da aula — é a única peça que
pede algo de volta de quem lê, e pedir vem antes de vender.

---

# PARTE Q · A marca, e o nome que quebra a própria regra — marco 14

> **Estado em 23/12/2026: o problema está achado, o nome NÃO está resolvido.**
> As três propostas abaixo (COTA, MARCO, MIRA) foram mostradas ao Wander no mesmo dia e
> **recusadas**. Ficam registradas como caminho já tentado, não como recomendação — quem
> retomar isto começa sabendo que a direção "instrumento de medida" já foi ao ar e não
> pegou. O marco 14 volta a **aberto**.
>
> O que **não** depende de nome e continua valendo: o diagnóstico de Q.0, a condição de
> Q.1, a resposta "uma marca, três vozes" de Q.3 e o erro de desenho de Q.4.

Feita em 23/12/2026. A PARTE F tinha adiado o nome até três decisões estarem tomadas.
Duas estão; e ao retomar apareceu uma coisa que não está em documento nenhum:

> ## O produto se chama **Rota Segura**, e o `docs/41` proíbe a palavra "seguro".
>
> A regra não tem exceção — nem entre aspas, nem com a fonte do lado. Ela derrubou a
> citação do PAEBM na capa da ficha paga em 22/12. E o produto que a aplica carrega a
> palavra no nome.

**"Sinal Verde" tem a versão silenciosa do mesmo problema.** Sinal verde quer dizer *pode
ir*: é promessa de segurança por outro caminho, e vinda de um produto cujo trabalho é
dizer o que não sabe. Nenhum dos dois sobrevive à própria norma.

## Q.1 A condição que elimina quase tudo

A PARTE F deixou três condições. A terceira é a difícil:

> *"a estética tem que suportar a regra do número. Marca de risco que usa vermelho e
> sirene contradiz o objetivo de tranquilizar; marca que usa só verde e sol contradiz a
> regra de nunca dizer 'seguro'. O sistema visual precisa de um lugar para **o número**."*

A saída é não ilustrar risco nenhum:

> **O símbolo não representa o perigo. Ele mede.**
> Um instrumento de medida não assusta nem promete — e tem, por construção, onde escrever
> o número.

## Q.2 Os três nomes — **recusados em 23/12/2026**

| | o que é | serve | pega |
|---|---|---|---|
| **COTA** ← recomendado | a altura de um ponto em relação a uma referência | é a palavra que o projeto **já usa** no dado mais valioso que tem: *"o terreno está 4 m acima"* | em português também é parcela |
| **MARCO** | o marco geodésico: ponto medido e **publicado** | institucional; ecoa *landmark* e *benchmark* | nome próprio comum atrapalha busca e registro |
| **MIRA** | a régua graduada que o topógrafo lê | a mais curta; em espanhol é também *olhe* | é também a mira de uma arma |

A recomendação era **COTA** — medida e não veredito, séria numa licitação e neutra para o
turista, mesma palavra em espanhol. **Não foi aceita.** A família inteira parte de
vocabulário de topografia, e é provável que o problema esteja aí e não em qual das três:
palavra de instrumento resolve a norma e não diz nada a quem vai viajar.

## Q.3 Uma marca, três vozes

A resposta à pergunta aberta #1 (*"uma marca ou duas?"*) é **uma**. O que muda entre o
turista, a escola e a prefeitura não é o tom da marca: **é o número que ela abriga.** No
app, `+4 m`. Na ficha, `15 com fonte / 8 lacunas`. No ofício, `Lacunas declaradas: 8`.

A palheta não muda: já é normativa e já passou por todas as peças.

## Q.4 O erro que o próprio desenho cometeu

A primeira versão do símbolo era um triângulo apoiado na base com um ponto no meio — ou
seja, **um triângulo de advertência**, que o `base.css` proíbe como elemento principal em
todas as letras. O desenho contradizia a norma do produto na primeira coisa que alguém vê.

A marca de cota do desenho técnico é o oposto: **vértice para baixo**, tocando o ponto
medido, metade preenchida. Aponta em vez de advertir. É uma diferença de 180° que decide
se o símbolo acalma ou assusta.

## Q.5 O que falta, e não é decisão de desenho

**A busca de anterioridade no INPI** — classes 9 (software), 41 (educação) e 42 (serviços
de tecnologia) — só se faz no sistema deles, com login. Nenhum nome acima deve virar
papelaria antes disso, e nome curto e não descritivo tem mais chance de passar, não
garantia. **É um passo seu, não meu.**

**Arquivo:** `site/marca.html`. O `docs/17` ficou com um aviso no topo apontando para cá.

---

## A pauta da reunião de janeiro

Gerada por `dados/pauta.py`, na tela em `site/pauta.html`, teste
`testes/testa_pauta.js` (73 checagens). **55 minutos**, e a estrutura é a
tese do produto aplicada à própria reunião:

| | |
|---|---|
| **18 min** | **Mostrar.** Sem slide e sem introdução: abrir a tela. |
| **30 min** | **As quatro perguntas.** Uma por vez, com o material aberto. |
| **7 min** | **Combinar.** O que sai daqui, e quem faz o quê. |

**Começa pela frase do próprio Fábio** — *"deixei de ir a Mariana porque
achei que a barragem destruiu a cidade"* — porque a escuta achou esse medo
no autocomplete (`mariana mg desastre`) e o banco responde com as 13
barragens do SNISB, consultadas em 22/12/2026. É o produto inteiro em dez
segundos, usando o que o próprio interlocutor trouxe: ninguém precisa
acreditar em nós para acreditar na própria frase.

**A ordem é mostrar antes de explicar.** Quem explica primeiro pede
confiança; quem mostra primeiro a dispensa.

**Quatro perguntas difíceis vêm com resposta curta e um cuidado cada**
("quem paga?", "isso já não existe?", "e se o dado estiver errado?",
"vocês não assumem responsabilidade legal?"). O cuidado existe porque a
resposta sozinha é o que faz prometer demais — e o teste cobra os dois.

**O que NÃO entra na pauta está listado**: as nove decisões que esperam
venda ou escala, mais a marca. Listá-las protege o tempo das quatro.

Travas do teste que merecem nota: nenhuma página que a pauta manda abrir
pode faltar (404 durante a reunião), o tempo tem de fechar bloco a bloco,
toda abertura tem de ser **fala entre aspas** e não tópico (tópico vira
improviso, e improviso sobre risco erra), e nenhuma data em formato ISO —
ninguém lê "dois mil e vinte e seis traço doze" em voz alta.

## As perguntas que continuam abertas

> **Em 23/12/2026 esta lista deixou de ser o rodapé do plano e virou o plano.**
> Com os catorze marcos de construção resolvidos, **nenhuma delas se resolve
> escrevendo software**.
>
> **E nenhuma trava o protótipo.** A primeira versão da página agrupava estas
> decisões pelo que elas travam e recomendava *abrir o MEI agora*. O Wander
> corrigiu em uma frase — *"é pra ser só protótipo, n precisa de mei agora"* —
> e tinha razão: protótipo não emite nota porque protótipo não vende, e a
> reunião de janeiro é pré-MVP. A recomendação fazia o dono pagar ~R$ 80 por
> mês por uma estrutura sem uso.
>
> O eixo passou a ser **quando**, não *o que trava*. E o reagrupamento tornou
> visível o que a versão anterior escondia: são **quatro perguntas para levar
> ao Fábio** e nove que começam depois. A coluna "se ninguém decidir" prova o
> ponto — na maior parte das linhas ela diz, com todas as letras, que não
> acontece nada. O teste `[9]` recusa uma recomendação que mande gastar
> dinheiro recorrente *agora*, para que a página não volte a apressar o
> projeto.
>
> Estão desenhadas, com opções, custo de cada uma, minha recomendação e — a
> coluna que falta em toda lista de pendências — **o que acontece se ninguém
> decidir**, em `site/decisoes.html` (gerador: `dados/decisoes.py`, teste:
> `testes/testa_decisoes.js`). A página está ligada no fim da apresentação:
> uma peça que só mostra o que está pronto esconde metade do estado.
>
> O número que tirou uma delas do campo teórico: a cobertura dos 25 lugares
> vai de **29% de lacuna em Antônio Pereira a 53% em Kyoto**. Vender os dois
> extremos por R$ 9,90 é vender coisas diferentes pelo mesmo preço.

Não dá para fechar estas aqui sozinho:

1. **CNPJ.** Vender para pessoa física exige nota. Abre quando?
2. **Quem revisa o texto de segurança em inglês e espanhol?** Molde traduzido resolve o
   número; não resolve a aula.
3. ~~**Quais 20 lugares semente?** Mesmo "mundial" precisa de uma lista para o Nível 2.~~
   **Respondida em 22/12/2026, na PARTE N:** saem do cruzamento entre a categorização do
   Ministério do Turismo e as barragens de dano potencial alto do SNISB, por duas portas e
   com teto por estado. Os vinte estão rodando, com 6,9 afirmações de Nível 2 cada.
4. **A IA responde quando o banco está em silêncio?** Minha proposta: ela diz o que não sabe
   e aponta a fonte oficial — nunca preenche. Precisa de "sim" explícito.
5. **Quem é o moderador da wikipédia?** Fila sem moderador é feed.
6. **A aula precisa de alinhamento com a BNCC** para a Secretaria de Educação comprar?
7. **O conteúdo de Nível 1 que não tem número** — aviso consular, por exemplo — pode entrar
   citado, ou fica fora?
8. ~~**A ODbL do OpenStreetMap obriga a gente a abrir o banco derivado?**~~ **Respondida em
   10/12/2026, na PARTE I.1:** vender o relatório, sim; guardar POIs do OSM num banco nosso e
   vender a partir dele obriga a oferecer esse banco legível por máquina. Vira decisão, não
   pergunta: **aceitar a ODbL na camada OSM e montá-la de extrato do planeta** (opção A + C).
   O que falta é o seu "sim".
9. **Existe piso de cobertura para cobrar?** Agora com número (PARTE K.6): o relatório de
   Kyoto é **64% lacuna**; o de Mariana, 40%. Vender os dois a R$ 9,90 é vender coisas
   diferentes pelo mesmo preço. Deixou de ser pergunta teórica.
10. **A busca de lugar vai ser índice nosso ou provedor pago?** A PARTE I.2 fechou que não
    pode ser o Nominatim. Índice próprio custa trabalho uma vez; provedor custa todo mês.
11. **(#8b) A frase de copyright da especificação da SRTM** contradiz a página do USGS. Vale
    conciliar antes de vender altitude fora do Brasil, ou trocar a base por GMTED/3DEP onde
    houver.
12. **Quem assina a assinatura do Open-Meteo?** É o primeiro custo fixo do projeto, e precisa
    de CNPJ ou cartão de alguém (ver pergunta 1).

**13. O estado azul: "verificar no local".** A Hogarfax tem uma cor que nós não temos (PARTE
M.4). Hoje o nosso banco só sabe dizer "sabemos" e "não sabemos". Falta "isto é sabível, mas
só por você, aí". Vale um quarto estado de `afirmacao`, ou é um campo `verificar_no_local` na
lacuna? Minha inclinação é campo, não estado — o estado multiplica os testes. Tarefa #50.

**14. O Hogarfax brasileiro: entra no roadmap ou fica anotado?** "Comprar casa em Ouro Preto"
reusa barragem, mancha, declividade e rotas, e o comprador de uma casa de R$ 400 mil paga
R$ 180 sem pestanejar (PARTE M.6). É o único caminho que eu vi, nesta pesquisa toda, em que
o preço do relatório fecha a conta. Também é um produto diferente, com responsabilidade
jurídica maior. Decisão sua. Tarefa #51.

## Fora de escopo, e o motivo

- **Mapa de crime em grão fino** — proibido desde `docs/33`; a repaginação não reabre.
- **`dificuldade_locomocao` público** — dado sensível, acesso auditado.
- **Alerta de evacuação nosso** — `docs/41`; nem com IA, nem com app.
- **Jogo na barragem** — `docs/41`; a educação é aula, não jogo sobre rompimento.
- **Grade global de multirrisco como o número** — 4,6 km e 2000 não respondem onde dormir.
- **Comprar dado de risco de terceiro** — sem orçamento, e enterraria a vantagem do Nível 3.

## Fontes de dado usadas neste plano

- Mancha de inundação oficial (PAEBM/Vale) e ZAS — `dados/mapa/mancha-inundacao.geojson`,
  `dados/mapa/zas.geojson`. Distâncias das sedes medidas por nós em 10/12/2026.
- Rotas, sirenes, pontos de encontro — `dados/mapa/rotas-fuga.geojson` (606, todas com
  `validada_por: null`), `sirenes.geojson` (70), `pontos-encontro.geojson` (95).
- Grades globais de multirrisco — NASA/SEDAC, 0,0417°, parte das camadas de 2000, obra do
  governo dos EUA.
- Keyword Planner sem gasto em anúncio: faixas, não números exatos (fontes de terceiros; a
  documentação oficial do Google que achei fala de arredondamento, não de faixas).
- GeoSure: US$ 4,99/mês no app principal; GeoSure AI em app separado com faixas de
  US$ 0,99 / 9,99 / 79,99 (listagens da App Store, dezembro de 2026).
