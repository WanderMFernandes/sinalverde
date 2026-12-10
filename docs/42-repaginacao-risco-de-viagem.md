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

1. **uma marca ou duas?** Turista, escola e prefeitura são três compradores. Uma marca que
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
| 9 | **Demanda: Planner + Trends + autocomplete em 3 idiomas** | define quais lugares entram primeiro |
| 10 | **Lista de 20 lugares semente, com Nível 2 real** | "mundial" precisa de um começo concreto |
| 11 | **Pagamento e o relatório pago** | depois de existir algo que valha R$ 9,90 |
| 12 | **Uma aula, uma categoria** | prova o formato de educação antes de vender a secretaria |
| 13 | **A wikipédia das lacunas** | sai da estrutura do item 1, de graça |
| 14 | **Marca e nome** | depois das três decisões da Parte F |

Os itens 1 a 6 são o MVP. Do 7 ao 11 é o que o transforma em receita. Do 12 ao 14 é a
empresa.

---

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

## As perguntas que continuam abertas

Não dá para fechar estas aqui sozinho:

1. **CNPJ.** Vender para pessoa física exige nota. Abre quando?
2. **Quem revisa o texto de segurança em inglês e espanhol?** Molde traduzido resolve o
   número; não resolve a aula.
3. **Quais 20 lugares semente?** Mesmo "mundial" precisa de uma lista para o Nível 2.
4. **A IA responde quando o banco está em silêncio?** Minha proposta: ela diz o que não sabe
   e aponta a fonte oficial — nunca preenche. Precisa de "sim" explícito.
5. **Quem é o moderador da wikipédia?** Fila sem moderador é feed.
6. **A aula precisa de alinhamento com a BNCC** para a Secretaria de Educação comprar?
7. **O conteúdo de Nível 1 que não tem número** — aviso consular, por exemplo — pode entrar
   citado, ou fica fora?
8. **A ODbL do OpenStreetMap obriga a gente a abrir o banco derivado?** Achado do protótipo;
   decide se OSM pode ser fonte de um produto pago ou se só serve para a versão grátis.
9. **Existe piso de cobertura para cobrar?** O relatório de Kyoto tem 4 afirmações; o de
   Mariana, 17. Vender os dois a R$ 9,90 é vender coisas diferentes pelo mesmo preço.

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
