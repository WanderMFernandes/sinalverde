# 41 · Modo 3D, porta de entrada e o número que explica o projeto

> **Documento criado em 08/12/2026**, a partir de três ideias do Wander levantadas no
> mesmo dia: (1) um mapa que incline para mostrar o relevo e até onde a lama chega,
> (2) a estética do site **Meu Guia Ouro Preto**, (3) um app de educação em risco no
> formato Duolingo.
>
> As três parecem assuntos diferentes. Não são. As três são a mesma pergunta:
> **"por que alguém abriria isto?"** — e esse é o buraco real do projeto hoje. O
> produto está correto e invisível.
>
> Este documento planeja a resposta. Não implementa nada.

---

## 0. A síntese das três ideias

| ideia | o que ela acertou | o que fica |
|---|---|---|
| mapa 3D | o perigo é geográfico: está no vale, e o mapa plano esconde isso | **modo 3D ligável** (parte A) |
| estética do guia | não temos porta de entrada; não demonstramos o produto | **a disciplina, não o visual** (parte B) |
| app Duolingo | falta um motivo pessoal para abrir, não cívico | **o número** (parte C) + um cenário de teste (parte D) |

E as três convergem numa frase só, que já temos o dado para escrever e que ninguém
no Brasil escreveu:

> ### A sua casa está 7 metros acima da lama.

Geográfica (o 3D ilustra), imediata (a porta de entrada entrega em 5 s) e pessoal
(o motivo para abrir e para mandar no grupo da família).

---

# PARTE A · O modo 3D

## A.1 O princípio, dado pelo Wander

> *"que seja algo habilitável assim como é no google maps, normal é 2d para evitar
> travamento"*

Está certo, e vira três regras de projeto:

1. **2D é o padrão.** Sempre. Ninguém paga por um recurso que não pediu.
2. **3D é um interruptor**, igual às camadas que já existem (`liga:`).
3. **O dado do 3D só é baixado quando a pessoa liga.** Quem nunca ligar não
   carrega um byte a mais.

A terceira é a que protege o celular fraco, e ela não é novidade nossa: é
exatamente como `relevo`, `curvas`, `ruas` e `barragens` já funcionam.

## A.2 A descoberta que torna isto barato

Medido em 08/12/2026, em `site/mapa.html`:

```js
var COS0 = Math.cos(19 * Math.PI / 180);
function px(lon){ return lon * COS0; }
function py(lat){ return -lat; }
```

**A projeção inteira são duas funções de uma linha**, e toda a geometria passa por
`pontos()`, `caminho()`, `pontoDe()` e `poligonos()`.

> **Consequência:** inclinar o mapa é mudar a projeção, **não** mexer nas 26 camadas.
> Ruas, mancha, rotas, sirenes, pontos de encontro e curvas de nível vêm juntos de
> graça, porque todos já desenham através do mesmo funil.

Isso derruba a estimativa de "semanas" para "dias".

## A.3 O desenho

### Projeção oblíqua

```
sx = px(lon)
sy = py(lat) · sen(θ) − (h / 111320) · exagero · cos(θ)
```

- `θ` = ângulo da câmera acima do horizonte. **30–32°** no protótipo.
- `exagero` = exageração vertical. **2,2–2,5×**, e **tem de estar escrito na tela**.
  Sem isso o desenho mente sobre a inclinação da encosta.
- `h` = altura do ponto, lida da grade de elevação.

Protótipo validado em 08/12/2026 com o dado real (vale de Antônio Pereira, mancha
do Doutor): o vale aparece, a lama desce por ele, e os dois lugares ficam nas
encostas. **A tese está provada; falta a engenharia.**

### O terreno

Perfis leste-oeste, desenhados **do mais longe para o mais perto**, cada um opaco.
A oclusão sai de graça: o morro da frente esconde o vale de trás sem cálculo nenhum.

| opção | formas | ao vivo? | decisão |
|---|---|---|---|
| perfis vetoriais (~60–120 linhas) | ~120 | ✅ | **é esta** |
| superfície sombreada em quads | ~36 000 | ❌ em SVG | só como figura de build |
| canvas com re-render no zoom | — | ✅ | **não agora**: segunda via de desenho para manter |
| WebGL / three.js | — | ✅ | **não.** Quebra rótulo, leitor de tela e bateria |

### As outras camadas

Todas as camadas vetoriais atravessam a mesma projeção, com a altura lida da grade.
Rua, mancha e rota **drapejam no terreno**. Isso é o que faz parecer Google Earth —
e continua sendo vetor, então **continua nítido em qualquer zoom**, que é a dívida
que pagamos em `docs/38`.

### Os rótulos

Texto **não** sofre a inclinação: é posicionado pelo ponto projetado e desenhado
reto. Texto cisalhado é ilegível e foi o motivo de não inclinarmos o mapa principal.

### Os limites

- 3D só disponível **abaixo da escala de município**. Na escala do estado não há
  relevo para ver e o custo não se paga.
- Ao ligar, se o desenho ficar abaixo de **50 fps**, o aviso aparece e o modo
  continua ligado — a pessoa decide, não nós.
- A rosa dos ventos passa a ser obrigatória no 3D: inclinado, o norte deixa de ser
  "para cima" e a pessoa perde a referência.
  **Medido em 09/12 e corrigido:** a projeção que acabou sendo construída *não
  gira* — o norte continua exatamente para cima. A rosa é obrigatória por outro
  motivo, e o motivo mudou o desenho dela. Ver a seção do item 6.

## A.4 O pacote de dado novo

`dados/relevo3d.py` → `site/dados/relevo3d.js`

- grade de elevação de **50 m**, um byte por célula, em degraus de 10 m;
- estimativa deste plano: **120–300 KB**, carregado **só quando a pessoa liga o 3D**.

A grade de `altimetria.json` que já existe (500 m) é boa para a HUD e **grossa
demais** para a escala de distrito: 500 m é 26 células numa tela de 13 km.

### ✅ Feito em 09/12/2026 — e a estimativa acima estava errada por dez vezes

Medido com o dado real, caixa de 89,7 × 75,2 km, 1794 × 1503 células:

| opção | peso do PNG | depois do base64 |
|---|---|---|
| caixa inteira, um byte por célula, cru | 2 633 KB | 3 511 KB |
| o mesmo no varint de polilinha (o codec das camadas) | 2 633 KB | — |
| caixa inteira, PNG de 8 bits com filtro por linha | 633 KB | 844 KB |
| **recortada, fora do recorte = 255 (sem dado)** | **317 KB** | **425 KB** |
| o mesmo com degrau de 7 m em vez de 10 m | 349 KB | 465 KB |
| o mesmo com célula de 40 m em vez de 50 m | 427 KB | 570 KB |

Três coisas que só a medição diz:

1. **o varint não serve aqui.** O codec que o projeto usa em todas as camadas
   ganha zero: 83,8% das diferenças entre células vizinhas caberiam em 2 bits,
   mas o varint tem piso de 1 byte. O PNG ganha 4× porque o filtro por linha é
   feito exatamente para campo de altura;
2. **o recorte é o que torna os 50 m pagáveis.** 60% da caixa fica fora dele, e
   região de valor constante some no zlib. Sem recorte, 50 m custaria o dobro;
3. **a estimativa do plano era de um décimo do custo real sem recorte.** Foi por
   isso que este item veio antes do desenho.

### O recorte: a primeira regra estava errada, e medir mostrou

A primeira versão recortou pelos **três municípios do piloto**. Parecia óbvio: é
o piloto. Medindo quantos pontos que o site **já desenha** ficavam sem terreno
embaixo, apareceram 99 — e nenhum deles era borda de município:

- **9 sirenes e 3 pontos de encontro da Forquilha**, em São Gonçalo do Bação e
  Ribeirão do Eixo, que são de **Itabirito**;
- **Gesteira e Barreto**, de **Barra Longa**, e 68 vértices da mancha da Doutor
  rio abaixo de Mariana — o corredor que 2015 destruiu.

O risco de uma barragem não respeita divisa, e o nosso recorte respeitava. Ligar
o 3D ali deixaria a mancha flutuando sobre nada. A regra passou a ser:

> **Terreno onde o site mostra risco.**

Recorte = união dos três municípios **com a mancha de inundação e as ZAS**, mais
1 km em volta destas (para o terreno sob a mancha ter margem e não virar uma fita
com parede vertical). Custou **19 672 células** a mais, 1,8% do que o recorte
municipal já cobria, e **6 KB** no PNG. Era barato; o que faltava era a pergunta.

Depois da troca: **zero** dos 1 549 pontos que o site desenha dentro da caixa
está sem terreno. É o invariante que `testes/testa_relevo3d.js` guarda, lendo os
mesmos arquivos que o mapa desenha — se amanhã entrar uma sirene em outro
município, o teste fica vermelho antes de o 3D mentir.

### O que continua fora, e isso é a caixa, não o recorte

680 pontos desenhados — 565 vértices da mancha da Doutor, 79 pontos de
referência, 29 pontos sensíveis, 7 localidades — estão **fora da caixa** de
`relevo.py` (lon −43,96 a −43,10). A mancha da Doutor segue mais de 60 km pelo
rio Doce. **Nenhum recorte os alcança, só uma caixa maior.** Então:

- `relevo3d.json` publica `aviso_borda`: *"O terreno acaba na borda desta caixa.
  A mancha da Doutor continua rio Doce abaixo, fora dela."*
- **o item 5 tem de dizer isso na tela** quando a vista chegar à borda. Mancha
  sem terreno embaixo é aceitável se estiver escrito; não é aceitável calada.

### Por que "sem dado" e não o vizinho repetido

Repetir o último valor conhecido comprime igual (314 KB contra 311 KB, medido) e
desenha um terreno liso, plausível e **falso** vale abaixo. Terreno inventado com
cara de dado é o defeito que este projeto mais evita. Fora do recorte a célula
vale 255, e quem desenha sabe que ali não há terreno.

### Decisão aberta, para o item 5

O arquivo único do pendrive (`sinal-verde-offline.html`, 4,2 MB) **não** embute
`relevo3d.js`. O carregador da versão offline já recusa pacote não embutido com
erro nomeado, então o 3D falharia alto, não calado. Embutir custa +425 KB (+10%)
num arquivo que serve a Defesa Civil em emergência, para um modo que o plano
descreve como de **planejamento**. A decisão fica para quando o interruptor
existir: ou entra na lista `PACOTES`, ou o interruptor se desabilita no offline
dizendo por quê. O que não pode é ficar como está e ninguém saber.

### ✅ Feito em 09/12/2026 — a projeção oblíqua e o interruptor

A descoberta de A.2 estava certa: **`px` não mudou numa única das 29 chamadas**.
Ruas, mancha, rotas, curvas, sirenes e pontos de encontro inclinaram juntos, de
graça, porque todos atravessam o mesmo funil. O que custou foi o que não estava
no plano.

**A projeção, como ficou.** A altura entra **relativa a um plano de referência**,
e não inteira:

```
sx = px(lon)
sy = −lat·sen(31°) − (h − hRef)·2,3·cos(31°)/111320
hRef = mediana do terreno dentro do recorte, calculada da própria imagem
```

Sem o plano de referência (o mesmo que `hRef = 0`) a altura entra inteira: em
Ouro Preto, a 1 140 m, **todo o desenho sobe 0,020 unidade, metade da altura de
uma tela de 7 km**. E, pior, o inverso deixa de existir — a HUD pergunta "que
lugar está no centro da tela" e precisa de `lat` a partir de `y`. Com a altura
relativa, o inverso do plano é `lat = −y/sen(θ)`, exato, mais uma correção pela
altura lida no ponto.

**Os dois defeitos reais, e nenhum deu erro no console.**

| defeito | sintoma | causa |
|---|---|---|
| 1 | tela **branca** | a geometria foi para o espaço inclinado e a **câmera** ficou no plano |
| 2 | mancha e ruas inclinam, **curvas de nível somem** | quatro caches de coordenada de tela sobreviveram à troca de projeção |

O defeito 1 foi denunciado pelo **selo do 3D**, que acusou "borda da área medida"
no meio de Antônio Pereira — o aviso que existe para não mentir sobre a encosta
foi o que apontou o erro. O defeito 2 é o mais instrutivo: `janelas`,
`_caixaLinha`, `_caixasFeic` e `_caixasChave` guardam **coordenada de tela**,
calculada uma vez. Um cache assim não sobrevive a uma troca de projeção, e o
sintoma foi seletivo — só a camada desenhada **por janela** sumiu.

**O que a troca de modo custa, e por quê.** Toda a geometria é refeita
(`feita = false`, grupo esvaziado) e os quatro caches são zerados. É caro, e é o
preço honesto de mudar a projeção: só acontece no clique do interruptor, nunca
num giro da roda.

**A leitura da grade, medida.** Perfil de 2 km amostrado a cada 15 m — mais fino
que a célula de 50 m, que é o caso da rua, da curva e da rota. Segunda diferença
da altura, que isola a oscilação ponto a ponto da inclinação real da encosta:

| leitura | mediana | p90 | máximo |
|---|---|---|---|
| célula mais próxima | 0 m | **10 m** | 20 m |
| bilinear | 0 m | **1,9 m** | 3,8 m |

Os 10 m do p90 são o degrau da grade inteiro, virando ~3,6 px de escada numa tela
de 7 km. Bilinear corta por cinco. **Interpolar entre amostras medidas não é
inventar dado** — é o que a curva de nível faz entre duas cotas. `SV.nav.alturaEm`
continua respondendo pela célula e devolvendo `null` onde não há terreno; quem
desenha usa `alturaDesenho`. As duas são separadas **e há teste exigindo que
continuem separadas**.

**O que bilinear NÃO conserta, e vai para o item 6.** A borda da mancha. Medido
ao longo de 160 vértices da mancha da Doutor em Antônio Pereira, 163 m entre
vértices: segunda diferença de 10 m pela célula e 12,3 m bilinear — igual. Ali o
dente de serra **não é da leitura**: a borda passeia por 100 m de altura (730 a
830 m) naquele trecho, porque é a extensão modelada de uma barragem num grid de
20 m e **não** uma linha de nível. Drapejada, ela mostra isso, e com exagero de
2,3× são **13 px de oscilação (p90 47 px)**. É dado, não defeito — mas é dado que
*parece* defeito. Suavizar a borda da mancha **para o desenho** é item 6, com a
razão escrita, nunca um ajuste calado.

**O selo.** `3D · exagero vertical 2,3× · câmera 31°`, na coluna da esquerda, em
fluxo e fora da `#hud` — fora porque a HUD se esconde sozinha em algumas escalas,
e em fluxo porque, absoluto, ele tapava o nome do lugar a 390 px. Quando o quadro
alcança a borda da área medida, o selo acrescenta a frase do A.4.

**O sombreado sai no 3D** (`plano:true`): imagem não drapeja, e um lençol reto por
baixo de ruas que subiram parece defeito de carregamento. Quem mostra o terreno
no 3D é a curva de nível, que é vetor — e por isso a curva passa a ir até MUNIC
quando o modo está ligado, em vez de entregar o turno à imagem.

**O pendrive.** A decisão que A.4 deixou aberta: `relevo3d` **entra** na lista
`PACOTES` do arquivo único. 4,2 → 4,68 MB, +10%. A alternativa era um interruptor
que aparece e recusa, porque o carregador do arquivo único rejeita pacote não
embutido — e interruptor que existe e não funciona é pior que peso. Se o peso do
pendrive apertar, esta é a primeira economia óbvia: o 3D é ferramenta de
**planejamento** e o arquivo único serve à **emergência**. Tirando o pacote, tire
junto o interruptor.

`testes/testa_3d.js`, 47 verificações **na entrega deste item** (o item 6
levou o arquivo a 74). Provado por mutação: comentar
`reenquadra()` derruba 6; comentar a limpeza dos caches derruba 2, incluindo "as
curvas continuam desenhadas"; esconder o selo derruba 15; trocar o exagero só na
projeção derruba 2, porque a conta deixa de fechar nos três pontos. A verificação
de "o mapa está na tela" conta **pixel**, não caixa envolvente: tela branca passa
em todo o resto e falha só ali.

### ✅ Feito em 09/12/2026 — o terreno, os rótulos e a rosa

Item 6 da ordem. Quatro peças; três delas mudaram de ideia no meio, cada uma
porque uma medição contrariou o que estava escrito aqui.

#### 1. O terreno em perfis — e por que ele não bastou

Perfis leste-oeste, desenhados do mais longe (norte) para o mais perto (sul),
cada um opaco: a oclusão sai de graça da ordem de pintura, e são ~140 perfis em
vez de 36 000 quadriláteros. Cada perfil quebra onde a grade **não tem dado**, em
polígonos separados; os buracos ficam buracos. A primeira versão desenhava a
linha inteira de ponta a ponta da janela, e ao encostar na borda do recorte
pintava chão liso sobre Itabirito e Barra Longa — **terreno inventado com cara
de dado**, que é o defeito que este projeto mais evita.

E então a tela ficou parecendo uma hachura bonita, que se lê como curva de nível
— não como morro. A medição explica:

> entre dois perfis vizinhos (8 px de tela = **73 m de chão**) a encosta sobe uns
> **15 m**, que o exagero de 2,3× vira **3,3 px** — menos que os 8 px de
> espaçamento. **Nenhum perfil cruza o de trás.** Não há oclusão para ver, por
> mais perfis que se desenhe.

Aumentar o exagero resolveria mentindo mais, e 2,3× já está declarado na tela.
A saída foi **perspectiva aérea**: o perfil mais ao norte é quase a cor do fundo,
o mais ao sul é a cor cheia, com a linha acompanhando. É pista de profundidade,
não dado: diz "isto está mais longe", que é verdade, e não codifica risco nenhum.
São quatro variáveis de CSS (`--terreno-longe`/`--terreno`,
`--terreno-linha-longe`/`--terreno-linha`) e uma interpolação por perfil.

**Uma representação do relevo por vez.** As curvas de nível ganharam
`plano:true` e saem quando se inclina. Medido em Antônio Pereira: a curva
desenhada por cima do terreno, sem oclusão, vira uma malha que atravessa os
morros da frente e apaga a forma que o perfil acabou de construir — e custa o
maior caminho do mapa em cima do segundo maior.

#### 2. A borda da mancha

`suaveM:500` na mancha e na ZAS: a suavização age **só no levantamento**, nunca
na geometria. A janela saiu de medição, não de gosto:

| janela | p90 | p99 | desloca até |
|---|---|---|---|
| 0 | 8,62 px | 23,59 px | 0 px |
| 250 m | 6,66 | 22,79 | 4 |
| **500 m** | **3,66** | **22,48** | **8** |
| 1 000 m | 2,06 | 17,20 | 14 |
| 2 000 m | 1,02 | 11,94 | 14 |

500 m é o joelho: o p90 cai pela metade e o deslocamento fica em 8 px, que nesta
tela valem ~22 m de cota — **dois degraus da própria grade**, que é de 10 m. A
regra que escolhe o número é essa: *a suavização nunca desloca a borda mais do
que a quantização do dado que ela lê.*

#### 3. Os rótulos retos — já estavam, agora estão medidos

Nenhum `<text>` do mapa tem transformação: o ponto é projetado, o texto é
desenhado reto a partir dele. O que faltava era a garantia. O teste mede a
**matriz de tela** (`getScreenCTM`) de cada um dos 79 rótulos e exige `b` e `c`
nulos — nem rotação nem cisalhamento, venha a transformação de onde vier na
árvore. Um `rotate(-12)` posto de propósito no desenhador derruba a verificação.

#### 4. A rosa dos ventos — o plano errou o motivo, e o motivo é o desenho

O plano pedia a rosa porque "o norte deixa de ser para cima". **Não deixa**: a
projeção é `py = −lat·sen(31°) − levanta()`, que comprime e levanta, mas não
gira. Uma rosa dizendo "N ↑" seria verdadeira e inútil.

O que a inclinação tira é a **isometria**. Em 2D uma unidade de tela vale 111 km
nos dois eixos (é para isso que `px` carrega o `cos(19°)`), com 0,8% de erro — a
espessura do próprio traço. Inclinado, a unidade vertical passa a cobrir **216
km** onde a horizontal cobre 110: **1 km para o norte desenha 1,9 vez menos que
1 km para o leste**. Esse é o referencial que se perde, e é o que a rosa tem de
devolver.

Daí ela ser um **"L" com os dois braços marcados com a mesma distância** — o
braço norte visivelmente mais curto, com a flecha do norte em cima. A rosa é a
barra de escala de um mapa que tem duas escalas. O teste exige que a razão entre
os braços seja `sen(31°)` com 1% de folga: desenhar os dois iguais faz a rosa
virar enfeite e passar a mentir, e derruba a verificação.

Ressalva que o desenho não cabe: o braço norte mede o **plano de referência**.
Andar 1 km para o norte numa encosta que sobe move mais do que `sen(31°)` manda,
porque o levantamento muda junto. A rosa mostra a projeção, não o passeio.

**Onde ela mora, e por quê.** Começou absoluta no canto inferior direito do
palco. Na tela de 390 px a lista de camadas empurra os botões de zoom para baixo
e a rosa caiu **em cima do "Reenquadrar"** — o mesmo acidente que a HUD e a
legenda já tinham tido. Consertado do mesmo jeito: a rosa é o último item da
*mesma coluna* dos controles, e numa coluna só dois elementos não têm como se
sobrepor. De brinde, `#camadas` passou a ceder espaço (`min-height:0;
overflow-y:auto`), então a lista rola e os controles ficam — antes disso a coluna
já transbordava o palco em silêncio numa tela baixa.

Em 2D a rosa não aparece: ali a projeção é quase isométrica e uma barra de escala
comum bastaria. Fica anotado como melhoria de 2D, **não feita aqui**, porque é
mobília nova numa tela que o Fábio já viu.

#### O que o teste ganhou

`testes/testa_3d.js` foi de 47 para **74 verificações**. As novas:

- a rosa não existe em 2D, existe em 3D, carrega o mesmo número nos dois braços,
  a razão é `sen(31°)`, o braço mede o que o rótulo diz, e não encosta em
  `#navmapa`, `#camadas` nem `#canto-esquerdo` — em 1280 px e em 390 px;
- os 79 rótulos estão retos, por matriz de tela;
- **o terreno quebra exatamente onde a grade acaba.** O teste reconstrói os
  perfis a partir de sete atributos `data-` do grupo (latitude inicial, passo,
  faixa de longitude, número de amostras), pergunta à grade por `SV.nav.alturaEm`
  onde há dado, conta as corridas contíguas e compara com o número de polígonos
  desenhados. Em Antônio Pereira: 140 = 140, um polígono por perfil. Numa janela
  que atravessa a borda a oeste (24% com dado): 88 trechos, e os dois números
  continuam batendo. Tirar a quebra do produto derruba as duas pontas.

#### Dois enganos do próprio teste, corrigidos no teste

1. **"Entra exatamente o terreno"** era falso. Inclinar pode trazer conteúdo novo
   para o quadro, porque o relevo *levanta* a geometria: o que está acima do
   plano de referência sobe para dentro da tela — em Antônio Pereira é a camada
   de deslizamento. Exigir o contrário seria exigir que a projeção não levantasse
   nada. O que **sai** continua fechado (sombreado e curvas, só).
2. **A régua da rosa estava errada, não a rosa.** O teste media px por km como
   `largura/viewBox.w`, mas o `<svg>` é `xMidYMid meet`: a escala é o *menor* dos
   dois lados, e naquela tela quem manda é a altura. Dava 9% de erro e acusava a
   rosa de mentir. A régua foi refeita a partir do atributo `viewBox`.

### ✅ Feito em 09/12/2026 — a medição do custo, e o aviso que o plano prometeu

Item 7 da ordem. `testes/mede_custo_3d.js` — **medição, não teste**: não falha,
imprime uma tabela. Os mesmos gestos (arrasto contínuo de 2 s, contando os
quadros entregues), na mesma tela, com o 3D desligado e ligado.

#### O critério do plano estava errado, e passou assim mesmo

O plano pedia **≥ 50 fps em 390×844 dpr 3**. Nessa tela o modo entrega
**59,5 a 60,8 fps nos cinco enquadramentos, nos dois modos** — o critério passa
com folga. Mas o critério, como piso absoluto, nunca foi alcançável: o mapa 2D
de hoje já roda a **28 fps no centro histórico** em 1280×820 nesta mesma
máquina (a tabela está no comentário de `FOLGA_RUA`, em `site/mapa.html`, de
quando a janela das camadas foi apertada). Um piso de 50 fps reprovaria o
produto que já existe, sem 3D nenhum.

Então o que vale é o **custo relativo**:

| vista | 2D fps | 3D fps | razão | 2D KB | 3D KB | maior caminho no 3D |
|---|---|---|---|---|---|---|
| **desktop 1280×820** | | | | | | |
| centro histórico | 28,3 | **31,1** | 1,10 | 1 284 | 863 | ruas 288 KB |
| Antônio Pereira | 60,2 | 42,9 | **0,71** | 1 383 | 1 170 | terreno 496 KB |
| Mariana | 38,0 | 30,4 | 0,80 | 1 348 | 891 | terreno 405 KB |
| Catas Altas | 60,2 | 49,5 | 0,82 | 2 089 | 1 302 | terreno 699 KB |
| Ouro Preto (69 km) | 60,7 | 60,2 | 0,99 | 896 | 629 | deslizamento 386 KB |
| **celular 390×844 dpr 3** | | | | | | |
| centro histórico | 60,6 | 60,6 | 1,00 | 1 284 | 836 | ruas 293 KB |
| Antônio Pereira | 60,5 | 59,5 | 0,98 | 1 383 | 884 | ruas 457 KB |
| Mariana | 60,5 | 60,5 | 1,00 | 1 348 | 739 | ruas 298 KB |
| Catas Altas | 60,8 | 60,4 | 0,99 | 2 089 | 781 | ruas 436 KB |
| Ouro Preto (69 km) | 60,5 | 60,8 | 1,01 | 896 | 523 | deslizamento 386 KB |

Três leituras que não estavam previstas:

1. **O pior caso é o desktop, não o celular.** Em 390 px a janela recorta tanta
   geometria que o terreno nem é o maior caminho — são as ruas. O modo custa
   onde há tela sobrando para desenhar.
2. **O centro histórico fica MAIS RÁPIDO com o 3D ligado** (28,3 → 31,1). As
   curvas de nível são o maior caminho do mapa ali, e elas saem ao inclinar.
3. **O caminho desenhado DIMINUI em todas as dez linhas**, de 10% a 63%. O
   terreno é mais barato do que as curvas que ele substitui.

**Esta máquina não é o celular do Fábio.** É um contêiner Linux com Chromium
sem interface e sem GPU, e 60 fps aqui é o teto do relógio, não do desenho. Os
números servem para comparar os dois modos entre si e para pegar regressão —
não para prometer fps em aparelho nenhum.

#### O aviso de lentidão, que o plano prometia e não existia

> "Ao ligar, se o desenho ficar abaixo de 50 fps, o aviso aparece e o modo
> continua ligado — a pessoa decide, não nós."

Agora existe. Mede **só durante o arrasto** (é quando quadro importa, e o laço
já estaria rodando de qualquer jeito; parado, não há laço nem bateria gasta) e
**só com o 3D ligado** (dizer "seu aparelho está lento" sobre o mapa normal não
ajuda ninguém). Arrasto de menos de meio segundo é descartado: dois ou três
quadros dão qualquer número. Abaixo de 50, o selo ganha a linha: *"Neste
aparelho o desenho está em N quadros por segundo. O mapa continua inclinado —
desligue o 3D se ficar ruim de arrastar."* Desligar o modo esquece a medição.

As duas metades são a promessa, e o teste cobra as duas: o aviso **tem** de
aparecer e o modo **não** pode se desligar sozinho. Um modo que se desliga
sozinho deixa a pessoa sem saber por quê, que é o contrário de decidir.

#### A nitidez

`px` não foi tocado — é a observação A.2 deste plano, e esta é a consequência
que a pessoa vê: **4,20 m/px no sentido leste-oeste nos dois modos**, e zero
imagens no SVG com o 3D ligado (é tudo vetor, nada é esticado). No sentido
norte-sul o metro por pixel *muda*, e muda de propósito: é a compressão que a
rosa declara.

#### Dois defeitos que a medição e a mutação acharam

1. **O medidor nunca terminava.** O "para" estava num ouvinte de `pointerup`
   registrado *antes* de `soltaPonteiro`, então `ponteiros` ainda não tinha sido
   atualizado e a condição `size === 0` nunca era verdadeira. Hoje o "para" vive
   dentro de `soltaPonteiro`, onde a ordem não é suposição.
2. **Uma mutação escapou.** O teste escrevia o fps direto e perguntava "o modo
   continua ligado?" — então um produto que se desligasse sozinho *dentro do
   medidor* passava, porque o atalho pulava o medidor. A decisão foi separada da
   contagem (`R3D.fps.registra`) e o teste passou a entrar pelo mesmo caminho do
   arrasto de verdade. Refeita a mutação, ela derruba três verificações.

`testes/testa_3d.js`: 74 → **86 verificações**.

## A.5 Como se mede se ficou bom

| o que | como | critério |
|---|---|---|
| não trava | fps nas 5 vistas que têm 3D, 390×844, dpr 3 | ≥ 50 fps com 3D ligado — medido **59,5 a 60,8** ✅ |
| não trava (desktop) | o mesmo em 1280×820 | custo relativo; pior caso **0,71×** (42,9 fps) ✅ |
| diz quando trava | aviso no selo abaixo de 50 fps, modo continua ligado | ✅ |
| não pesa quem não usa | peso da página com 3D desligado | **idêntico ao de hoje** ✅ |
| continua nítido | largura em metros por pixel no zoom máximo | igual ao 2D no eixo x: **4,20 m/px** ✅ |
| não mente | exagero vertical escrito na tela | presente em 100% dos quadros |
| norte legível | rosa dos ventos presente quando inclinado | sempre ✅ |
| escala legível | a rosa mostra a **compressão norte-sul**, não só o norte | razão = sen(θ) ✅ |

---

# PARTE B · A disciplina do guia (explicada)

> *"não vamos copiar o visual ok, mas tem uma certa qualidade na demonstração do app
> deles que ficaria bom termos"*

Exato — e a palavra certa é **demonstração**. Eles são bons em *mostrar o produto*.
Nós somos bons em *ter* o produto e péssimos em mostrá-lo. São sete hábitos, e
nenhum deles é estético.

### 1. A primeira tela se explica sozinha
Deles: em 2 s você sabe o que é, pra quem é e o que clicar.
Nosso hoje: logo pequeno, botão Ficha/Mapa, 3 chips de cidade, 3 links de distrito,
aviso do INMET — **e só então** o `<h1>` com o nome da cidade. No celular isso é
**uma tela inteira de navegação antes de dizer o que o site é**.

### 2. Mostrar o produto, não descrevê-lo
Eles enchem a página de telas do app. **Precisam de mockup porque não têm produto**
— os dois botões de loja dizem "Disponível em breve". Nós temos produto: então a
nossa versão disso é melhor, porque são **telas reais**, não desenho.
*(Na execução virou melhor ainda: nem tela real, e sim o produto fazendo a coisa.
Ver o bloco ✅ abaixo.)*

### 3. Dar nome às funcionalidades
Eles listam "01 Pontos turísticos · 02 Mapa interativo · 03 Agenda cultural…".
Nós temos 8 vistas, 24 fichas, catálogo de risco, mancha por barragem, rotas,
sirenes e modo offline — **e em nenhum lugar da página isso está escrito**. Um
estranho não tem como saber o que a coisa faz.

### 4. Uma frase que cabe num tweet
Deles: *"A plataforma de turismo digital de Ouro Preto."*
Nossa, hoje: não existe na página.

### 5. Prova de credibilidade visível
Eles mostram patrocinador. **O nosso equivalente é a fonte** — ANM, IBGE, INMET,
PAEBM, SNISB — e é mais forte, porque patrocinador compra e fonte verifica.

### 6. Uma chamada principal, óbvia
Deles: um botão dourado, impossível de não ver.
Nosso: tudo tem o mesmo peso, então nada é a ação principal.

### 7. Peças consistentes
Eles têm um kit pequeno (pílula, ícone contornado, número, sobretítulo) repetido
sem variação. Consistência lê como cuidado, e cuidado lê como confiável.

### ✅ Feito em 08/12/2026 — a porta de entrada (B1, B4, B6, metade de B3 e B5)

**O que havia.** O mapa abria com: barra escura dizendo "Sinal Verde", oito
pílulas de "Ir para" de peso igual, um mapa de Minas e — só no painel ao lado,
que no celular fica abaixo da dobra — *"853 municípios. Nove estruturas."* Bom
gancho, mas que já supõe que você sabe do que se trata. Nenhuma frase dizia o
que o site é. Nenhuma ação era a óbvia. As fontes, que são a nossa única prova
de credibilidade, estavam em cinza de 12 px no pé.

**O que há agora.**

| hábito | o que entrou |
|---|---|
| **B1** primeira tela se explica | a barra traz *"Onde está o risco em Ouro Preto, Mariana e Catas Altas"*, sempre visível, nas duas páginas. No celular ela pode ser o único texto lido antes de ficar ou sair |
| **B4** uma frase que cabe num tweet | *"Sinal Verde põe barragem, deslizamento, chuva, rota de fuga e ponto de encontro de 3 municípios vizinhos no mesmo mapa, a partir do dado que já é público. Abre sem internet."* |
| **B6** uma chamada principal | **um** botão verde cheio, largura toda: *"Ver Antônio Pereira no mapa"*. Oito pílulas de peso igual eram oito chamadas, que é o mesmo que nenhuma |
| **B3** dar nome ao que faz | seis números: 25 fichas · 9 barragens · 61 sirenes · 92 pontos de encontro · 606 rotas · 7 distritos em ZAS |
| **B5** prova de credibilidade | ANM · SNISB · PAEBM · IBGE · INMET · Serviço Geológico · OpenStreetMap, na primeira tela e não no rodapé |

E a tela abre com o fato, não com a navegação:

> **4 metros**
> É a diferença entre o chão de **Antônio Pereira** e o ponto mais próximo que
> a mancha da barragem **Doutor** alcança no plano de emergência dela. O
> documento é público há anos. **O número não estava em mapa nenhum.**

**Nenhum desses números está escrito no HTML.** Saem de `dados/mapa/porta.json`,
gerado pelo mesmo cálculo das fichas e embarcado em `tabelas.js`, que é primeira
carga (+0,7 KB: 47,9 → 48,6 KB). A razão é a mesma que vale para a ficha: no dia
em que um plano de emergência mudar, a primeira tela acompanha sozinha — e a
primeira tela é justamente a que ninguém relê.

**Duas coisas a menos**, porque tirar também é desenho:

- no celular a trilha ("Minas Gerais › Ouro Preto") sumiu: a HUD logo abaixo diz
  a mesma coisa com mais contexto e com `aria-live`. Eram duas linhas iguais numa
  tela de 390 px, e quem pagava era a frase que explica o site;
- os três *"os outros 12 distritos de Ouro Preto"* viraram *"mais 12 em Ouro
  Preto"*, lado a lado: três linhas de navegação viraram duas.

**O contraste, que o plano tinha marcado.** `--verde` passou de `#1F8A4C`
(4,38:1 sobre branco, 4,04:1 sobre o fundo tingido — reprova no mínimo de 4,5)
para `#1B7A43` (**5,37:1** e **4,95:1**). Como preenchimento é indistinguível;
como texto pequeno — a marca da ficha, os links de fonte — passa a ser legível.
O tema escuro já passava (7,25:1) e não mudou.

**Coberto por `testes/testa_porta.js`** (31 checagens), verificado contra três
mutações de propósito. A primeira versão do teste **passou verde** com o número
escrito à mão na página, porque procurava o algarismo no texto do bloco inteiro
e "9" também aparecia em "9 barragens". Foi a mutação que mostrou isso; o teste
agora lê elemento por elemento.

---

### ✅ Feito em 09/12/2026 — "O que isto faz" (B2 e o resto de B3)

**A decisão que mudou o plano.** O plano dizia "com telas reais". Ao implementar,
ficou claro que captura de tela é a **foto** de um produto — e nós temos o produto
na mesma página. O guia turístico precisa de mockup porque os dois botões de loja
dele dizem "disponível em breve"; nós não precisamos de nenhum dos dois. Então a
nossa versão de "mostre, não descreva" é **o produto fazendo a coisa**: cada item
tem um botão que voa para a vista onde aquilo está na tela e **acende a camada**
se ela estiver desligada.

Capturas também seriam PNG dentro do HTML, e o arquivo de pendrive já tem 4,2 MB.
Pagar peso para mostrar a foto do que está a um clique é pagar duas vezes.

| # | o que é | o que o botão faz |
|---|---|---|
| 01 | Um mapa só, 7 escalas | vai a Ouro Preto |
| 02 | Até onde a lama chega (9 barragens, uma cor cada) | vai à região **e acende a mancha** |
| 03 | Zona de autossalvamento (7 dos 25 distritos) | vai à região **e acende a ZAS** |
| 04 | O plano de fuga como foi publicado (606 rotas · 92 pontos · 61 sirenes) | vai a Antônio Pereira **e acende o plano de fuga** |
| 05 | Setores de deslizamento (168 setores em 429 áreas) | vai a Ouro Preto **e acende os setores** |
| 06 | Uma ficha por distrito (25) | abre a página de fichas |
| 07 | O que falta, dito por nós (43 riscos, 4 desenhados) | — |
| 08 | Abre sem internet | — |

Nenhum número está escrito à mão. **"7 escalas" a página conta em si mesma**,
na própria barra de abas, em vez de guardar uma constante que envelhece calada.
Os outros saem de `porta.json`, que ganhou mais quatro campos
(`setores_deslizamento`, `areas_deslizamento`, `riscos_catalogados`,
`riscos_no_mapa`) e foi de 693 B para 788 B.

**Erro de documentação corrigido no caminho:** chamávamos de "429 setores" o que
são **429 áreas em 168 setores** — um setor do Serviço Geológico costuma ser
recortado em vários polígonos. `porta.json` guarda os dois justamente para a
confusão não voltar.

**O acoplamento barulhento.** O link "Abrir as fichas" mora numa string de
JavaScript, e os dois empacotadores reescrevem esse `href`: vira `ficha.html` no
artefato e âncora interna no arquivo de pendrive. A checagem de
`arquivo_unico.py` pegou isso na primeira tentativa — o build **falhou** com
"1 referência externa" em vez de publicar um pendrive com um link morto.

**Coberto pelas 38 checagens de `testes/testa_porta.js`**, verificadas contra
três mutações. A primeira versão do teste **passou verde** com o `data-camada`
de "Ver as manchas" apagado: ele lia o atributo do próprio botão, então apagar o
atributo apagava a checagem junto. Agora a exigência sai do que o item
**promete** (o título), não do que ele carrega — a mesma lição do teste [10] de
`testa_lugares.js`.

---

### O que **não** se copia, e por quê

| deles | por que não |
|---|---|
| 5,3 MB, 4,3 MB em PNG, Google Fonts | não abre sem internet. O nosso abre de pendrive. **Isso é o produto** |
| herói escuro com foto atrás do texto | sol na tela, bateria no fim: preto no branco ganha sempre |
| voz de marketing | destrói credibilidade em assunto de barragem |
| mockup de celular | temos produto; desenhar um seria mais fraco |
| ouro `#C88A18` sobre creme | medido: **2,91:1**. Reprova em contraste |

### Achado nosso, no caminho
`--verde #1F8A4C` sobre branco dá **4,38:1** — reprova por pouco para texto pequeno
(mínimo 4,5). Escurecer um tom. ✅ **Feito**: `#1B7A43`, 5,37:1.

---

# PARTE C · O número

Para cada distrito: a cota do lugar, a cota da mancha oficial mais próxima, a
distância e a diferença.

### ✅ Feito em 08/12/2026 — o que está na ficha

Dos 25 distritos, **4 têm número**, **21 não podem ter** e **nenhum** está
dentro da mancha:

| lugar | cota | mancha a | terreno ali | diferença | classe |
|---|---|---|---|---|---|
| Antônio Pereira | 770 m | 150 m | 766 m | **+4 m** | H5 |
| Morro da Água Quente | 757 m | 230 m | 746 m | **+11 m** | H4 |
| Catas Altas | 766 m | 1,1 km | 727 m | **+39 m** | H1 |
| Santo Antônio do Leite | 1120 m | 8,8 km | 975 m | **+145 m** | H5 |

### O critério: quando a pergunta vale

O número foi calculado errado **três vezes** antes de ficar de pé, e as três
vezes o código rodou sem erro nenhum — ele imprimia:

| tentativa | método | o que saiu |
|---|---|---|
| 1 | maior cota da mancha num raio de 2 km | Antônio Pereira **−65 m**: o raio subia o vale e media a altura da *origem* da lama |
| 2 | célula mais próxima, só isso | Lavras Novas **+658 m a 19,4 km**, com uma bacia inteira no meio |
| 3 | corte arbitrário de 1 km | Catas Altas ficava de fora por 60 m de distância |

O critério que ficou não é um número ajustado à mão: **comparar duas cotas só
diz alguma coisa se não houver divisor de águas entre elas.** Lama não sobe
espigão. Então, antes de subtrair, o código percorre a reta entre o ponto e a
célula de mancha mais próxima e pergunta se o terreno sobe acima dos dois. Se
sobe, a ficha diz isso, **com a cota do espigão**, e não traz número.

Três ramos, exclusivos no dado e não só na ordem dos `if`:

1. **dentro da mancha** → é a manchete do lugar, em vermelho, com a classe H
   da célula sob o ponto;
2. **há espigão no meio** → explica o espigão, não dá número, e diz que isso
   **não** quer dizer fora de risco (a medição é contra o ponto *mais próximo*;
   outro trecho da mesma mancha pode chegar por outro caminho);
3. **tem margem** → o número, a distância, as duas cotas, a classe oficial e a
   ressalva da H6.

A cor segue faixas de leitura, não limiares de engenharia: ≤ 20 m grita
(vermelho — cabe numa casa de três andares), ≤ 60 m avisa (amarelo), acima
disso é informação.

### Achado de tabela, no caminho

O cálculo expôs um defeito que estava na base havia semanas: distrito **sem
polígono do OSM** recebia `raio_km = 0`. A "área" era um ponto só. Morro
D'Água Quente dizia *"763–763 m, 1 681 amostras"* e **zero** barragem, sirene e
rota — estando em ZAS com 3 sirenes, 4 pontos de encontro e 11 rotas. A ficha
ficava verde por falta de área, não por falta de risco. Agora: `raio 2 km`,
727–1181 m, 1 barragem, 3 sirenes, 11 rotas. O rótulo embaixo da ficha também
mentia ("raio de 4 km" para um ponto de raio zero) e foi corrigido.

Coberto por `testes/testa_margem.js` (19 checagens), que foi verificado contra
duas mutações de propósito: uma palavra proibida na nossa voz e um desvio na
aritmética — as duas ficaram vermelhas.

### ⚠️ A regra de redação, que não é negociável

**"+7 m" não quer dizer seguro.** A classe **H6** — que é **92% da mancha do
Doutor** — é definida só por energia (H×V > 4 m²/s) e **não tem teto de altura**.

- ✅ *"Você está 4 m acima do ponto mais próximo que a simulação oficial alcançou."*
- ❌ *"Sua casa está segura."*

A regra vale para a **nossa** voz. O texto oficial do PAEBM é citado em itálico
e atribuído, e a classe H1 do documento diz literalmente *"geralmente seguro
para veículos, pessoas e edifícios"* — apagar uma citação atribuída seria pior
do que o problema que a regra resolve. O teste separa as duas vozes.

O método fica à mostra, sempre. É medição de dado oficial contra terreno público —
não é inferência nossa, e não pode virar promessa.

---

# PARTE D · O cenário de decisão (teste, não produto)

Do app Duolingo sobrevive **uma peça**: um cenário visual de decisão, rodando no
motor de mapa que já existe. Não é o app, é o teste mais barato da ideia.

- **Um** cenário, Antônio Pereira, ~5 minutos, três escolhas.
- Usa a mancha oficial e os 7 m reais. Nada inventado.
- **Registro sério**: sem pontuação, sem personagem, sem "você perdeu".

### A regra de tom, também não negociável

| risco | cabe jogo? |
|---|---|
| tempestade, ladeira, trilha, cobra, água parada | 🟢 sim |
| **rompimento de barragem** | 🔴 **não.** Mariana e Brumadinho: 19 e 270 mortos, a 40 km daqui |

Jogo divertido sobre rompimento, feito por estudantes de Ouro Preto, encerra a
conversa com a prefeitura e com a Defesa Civil em um dia.

### ✅ Feito em 09/12/2026 — "Três decisões", e o que ele se recusa a fazer

Item 8 da ordem. Mora dentro de `mapa.html`, como uma vista da barra que toma o
painel e conduz três perguntas enquanto a câmera se move. Reaproveita o motor
inteiro: a mancha, os pontos de encontro, o 3D, a ficha.

A regra de tom desta parte do plano é a mais dura do projeto, e ela decidiu a
forma: **o cenário não julga a resposta.** Não há certo, não há errado, não há
"você morreu". A pessoa diz o que faria; o produto responde com o que os
**documentos** dizem sobre aquela decisão, citado e atribuído; no fim, as três
respostas ficam lado a lado com os três fatos, e acaba. Sem conclusão, de
propósito.

| decisão | o que o produto responde | de onde sai |
|---|---|---|
| **Onde fica a sua casa?** (Vila Samarco ou o centro) | as duas cotas, a distância até a mancha, a margem, a classe de perigo e o efeito oficial palavra por palavra | `fichas.margem.por_ponto` |
| **A sirene tocou. Para onde você vai?** (4 pontos mais próximos) | quantos pontos públicos o plano lista, e em quantos a coluna *Isolado* diz *Sim* | `pontos-encontro.geojson` |
| **Você levaria o carro?** | o texto oficial da classe põe **veículos e pessoas na mesma frase** — e este site não diz por onde ir | `risco_hidro` + a contagem de rotas |

#### O achado: o próprio plano marca 6 dos 9

Dos **9 pontos de encontro públicos** que o plano da Barragem Doutor lista em
Ouro Preto, **6 estão marcados como `Isolado: Sim`** na própria tabela do
documento. Não é leitura nossa: é uma coluna do PAEBM, reproduzida sem reescrita
(ver `dados/consolida_paebm.py`).

E o cenário **para aí**. O documento não define o termo naquela tabela, e a tela
diz isso com todas as letras — *"o que 'isolado' significa nessa tabela, o
documento não define, e nós não vamos inventar"*. Inventar um sentido plausível
("fica ilhado pela lama") seria exatamente o tipo de coisa que este projeto não
faz, e é uma das mutações que o teste derruba.

#### As três recusas, cada uma com um teste atrás

1. **"+7 m" nunca vira "seguro".** A frase do método aparece inteira, colada no
   número, e a classe H6 traz o bloco que nega: *não declara teto de
   profundidade; a mancha é até onde a simulação chegou, não até onde a lama
   consegue chegar* — com os **91,9%** lidos de `area_por_classe`. O teste exige
   que a palavra "seguro" só exista **sendo negada**, frase a frase (e que
   "Inseguro para veículos e pessoas", citação oficial, não conte como violação
   da regra que ela própria sustenta).
2. **Não manda ninguém por rua nenhuma.** As 606 rotas têm `validada_por` nulo,
   todas. A decisão 3 diz isso: *"um mapa que manda alguém por uma rua, num
   momento desses, precisa de uma assinatura que não temos"*.
3. **Não é jogo.** Sem pontuação, sem personagem, sem parabéns. O teste varre as
   sete telas atrás de palavra de jogo e só aceita as que aparecem negadas.

#### Dois defeitos silenciosos, dos que este projeto coleciona

1. **O 3D ligava pela metade.** `R3D.liga(true)` chamado de fora do interruptor
   acendia o selo e a rosa e deixava a **caixinha desmarcada** e a camada
   `terreno` apagada: a tela dizia "3D desligado" e estava inclinada. O cenário
   foi o primeiro caller de fora; o conserto é `ligaChave()`, que liga o caminho
   inteiro — estado, caixinha e modo.
2. **Ligar o 3D cancelava o voo.** `reenquadra()` dispara um `voaPara` próprio, e
   `voaPara` incrementa `vooId`: pedir as duas coisas juntas deixava a câmera
   parada a **5,4 km** em vez dos 2,2 km pedidos, sem erro nenhum. O conserto é
   `R3D.quandoPronto()`: as duas coisas em ordem, não juntas.

#### Uma mutação escapou, de novo, e de novo ensinou

Trocar `m.margem_m` por um `"7 m"` literal **passava no teste** — porque o teste
conferia "a tela diz 7" contra "o dado diz 7", e as duas coisas eram verdade. O
único teste que separa *ler o dado* de *concordar com ele por coincidência* é
**mexer no dado**: hoje o teste troca a margem para 42 m, a cota para 1 234 m e a
distância para 987 m, reabre o cenário e exige que a tela mude junto.

#### E um espelho que quebrou

A porta de entrada diz *"Um mapa só, N escalas"*, contando a barra. O teste
contava **com o mesmo seletor e a mesma exceção escrita à mão** — então, no dia
em que o nono botão entrou, a página passou a dizer 7 e o teste a exigir 8, e
nenhum dos dois estava medindo o que dizia medir. Os dois passaram a perguntar ao
mapa: `SV.nav.vistas()` devolve os **alvos de câmera que têm botão**, e a regra
se mantém sozinha quando o décimo botão entrar.

`testes/testa_cenario.js`, **44 verificações**, oito mutações provadas.

---

# A ordem

| # | o quê | custo | por que nessa ordem |
|---|---|---|---|
| ✅ 1 | **O número** na ficha de cada distrito | feito 08/12 | prova a tese inteira e o dado já está calculado |
| ✅ 2 | **Porta de entrada** (B1, B4, B6) | feito 08/12 | maior defeito do produto hoje |
| ✅ 3 | **"O que isto faz"** (B2, o resto de B3) | feito 09/12 | um estranho passa a saber o que é |
| ✅ 4 | **Pacote `relevo3d`** (50 m) | feito 09/12 | dado antes do desenho — e a estimativa estava errada |
| ✅ 5 | **Projeção oblíqua + interruptor 3D** | feito 09/12 | o coração da parte A |
| ✅ 6 | **Terreno em perfis + rótulos retos + rosa dos ventos + borda da mancha** | feito 09/12 | o que faz parecer 3D de verdade |
| ✅ 7 | **Medição de fps e nitidez, testes** | feito 09/12 | sem isto não sobe |
| ✅ 8 | **Cenário de Antônio Pereira** | feito 09/12 | só depois que 1–7 estiverem de pé |

**Itens 1 a 3 são independentes do 3D** e entregam sozinhos. Se o tempo acabar no
meio, o projeto fica melhor mesmo assim.

## Fora de escopo, e o motivo

| descartado | motivo |
|---|---|
| app de loja | PROX: 7 anos, melhor patrocínio do Brasil, 10 mil instalações / 536 barragens |
| alerta de evacuação próprio | sem autoridade nem garantia de entrega; errar uma vez queima o ativo |
| WebGL / 3D com rotação livre | quebra rótulo, leitor de tela e bateria |
| encher o vale como piscina (banheira) | inventa número **e** é fisicamente errado para rejeito |
| estética escura/ouro/foto | nos faria parecer startup de turismo |

---

## Fontes de dado usadas neste plano

- Mancha e classes H1–H6: KMZ do PAEBM (Vale/Fugro, 2024) — `dados/mapa/risco-hidrodinamico.json`
- Terreno: tiles terrarium (SRTM/NASA e fontes abertas) — `dados/relevo.py`
- Contraste: WCAG 2.1, mínimo 4,5:1 para texto pequeno e 3:1 para objeto gráfico
- Medições de 08/12/2026 registradas neste documento
