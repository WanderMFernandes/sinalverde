# 38 — O mapa legível: base de orientação, relevo e a mancha como opção

> Pedido de 07/12, relido item por item. Apresentação é **amanhã à tarde**,
> 08/12. Este documento é plano e corte: o que entra, o que fica, e o que
> não dá — com o motivo, não com desculpa.

---

## 1. O que foi pedido, item por item

| # | Pedido (palavras do Wander) | Veredito | Situação em 07/12, 13h40 |
|---|---|---|---|
| 1 | "mapa de fácil visibilidade assim como google maps e waze" | **entra** | **feito** — relevo colorido por altitude, malha viária, pontos de orientação |
| 2 | "conforme a pessoa dê zoom mostra as áreas dos menores riscos" | **mantém** | **feito** (doc 36, seção 4) |
| 3 | "que fique claro onde tem barragem" | **entra** | **feito** — alfinete com halo, sem interruptor, última camada; teste prova que não some com tudo aceso |
| 4 | "não precisa mostrar o rastro da lama, tem q ser opção extra" | **entra, primeiro** | **feito** — mancha e ZAS nascem desligadas, em interruptores separados |
| 5 | "google earth, as regiões, as altitudes" | **entra em parte** | **feito o que dá** — altitude de verdade, conferida; satélite e 3D não, ver 2.1 |
| 6 | "categorias de todos os riscos, no local exato" | **entra com a verdade junto** | **feito** — 32 desenhados, 11 com o motivo no painel de cobertura |
| 7 | "locais exatos das barragens" | **mantém e destaca** | **feito** |
| 8 | "tudo junto da ficha, primeira impressão" | **mantém, reforça** | **feito** |
| 9 | "mostre a cidade, igrejas, UFOP, para se localizar" | **entra** | **feito** — 24 pontos + 1 796 vias |
| 10 | "mostre as ruas também" (pedido de 07/12, à tarde) | **entra** | **feito** — ver 4.6 |
| 11 | "arrume as legendas, não dá para ler" | **entra** | **feito** — corpo de 11 px para 13,5 px, fundo opaco, sombra |
| 12 | "está feio, lagando muito, não dá pra identificar as coisas; faça bem mais clean e minimalista como o Google Maps" (07/12, à noite, com foto da tela) | **entra, é defeito** | **feito** — três causas distintas, ver 8 |
| 13 | "arrume pra abrir no site" | **entra, é defeito** | **feito** — artefato em arquivos separados, 170 KB na abertura em vez de 2 MB |
| 14 | "pega as ruas de Mariana também, Passagem de Mariana, Mariana toda e caminho até Antônio Pereira" | **entra** | **feito** — 6 caixas, 3 037 vias, ver 9.1 |
| 15 | "acople esse mapa junto da página do GitHub da ficha; ficha de Ouro Preto e Mariana, com subdivisão para distritos; uma aba pra ficha e outra pro mapa; link no README" | **entra** | **feito** — ver 9.2 e 9.3 |

---

## 2. Três coisas que eu preciso dizer antes de prometer

### 2.1 Imagem de satélite do Google Earth não dá — e não é teimosia

Três paredes, qualquer uma delas sozinha já bastaria:

1. **Licença.** A imagem do Google Earth/Maps não pode ser embutida num
   arquivo que a gente distribui em pendrive. Isso não é detalhe jurídico
   para depois: é o tipo de coisa que, numa apresentação para mentor, vira a
   pergunta "e vocês podem usar isso?".
2. **Offline.** A demo abre sem internet — é metade do que a torna confiável
   numa sala. Imagem de satélite é megabyte por tile, vindo de servidor.
3. **Acesso.** Deste ambiente não há rota para tile de satélite nenhum.

**O que dá, e é o mesmo miolo da ideia:** o Google Earth impressiona porque
mostra o **relevo**. Ouro Preto é uma cidade de morro — o relevo é o que
explica a cidade. As tiles públicas de elevação (AWS, dado SRTM/NASA)
respondem daqui: **testado, HTTP 200, 31 KB por tile**. Com elas dá para
calcular sombreamento de relevo e curvas de nível **de verdade**, embutidos,
sem rede. Vai parecer mapa topográfico, não foto — e para "onde é o morro
atrás da minha casa" o topográfico informa mais que a foto.

### 2.2 Ruas: o poço secou, mas havia outro poço

> **Atualizado em 07/12, 13h.** O que está escrito abaixo descreve a situação
> da manhã e ficou **superado**: a malha viária entrou. O relato fica porque
> explica por que o caminho foi outro. Ver 4.6.



O jeito normal de pegar ruas é o Overpass (OSM). **Daqui ele está morto**:
testei POST e GET, duas tentativas cada, todas `Connection reset by peer`.
O host está liberado na lista do ambiente — é o túnel que cai. O Geofabrik
(download do mapa inteiro) está fora da lista, e o extrato do Sudeste tem
centenas de megabytes: não caberia na noite nem no disco.

**O que respondeu:** o Nominatim, e melhor do que eu esperava — ele devolve
**geometria**, não só o ponto. Testado agora:

```
Praça Tiradentes          Polygon      -20.38577,-43.50362
Rua Conde de Bobadela     LineString   5 pontos
Igreja de São Francisco   Polygon      -20.38687,-43.50278
Escola de Minas           Polygon      -20.39821,-43.50882
Rodoviária de Ouro Preto  Polygon      -20.38071,-43.50768
```

**A limitação, dita agora e não depois:** o Nominatim devolve *um* trecho
por nome, não a rua inteira — uma rua no OSM é partida em vários pedaços.
Então não vamos ter a malha viária completa de Ouro Preto. Vamos ter **os
eixos que a pessoa nomeia e os pontos que ela usa para se achar**. Para
orientação isso resolve: ninguém se localiza por viela, se localiza pela
Praça Tiradentes, pela Matriz, pela Escola de Minas.

### 2.3 "Todos os riscos no local exato" esbarra na fonte, não na vontade

Dos 43 riscos catalogados, **11 têm alcance de município ou região** — a
fonte publica por município e por mês. Para esses não existe "o local
exato": inventar um é o que a gente combinou que nunca faz (doc 33, regra
do alcance). O mapa desenha onde há ponto, e **diz em uma frase** por que os
outros não estão — que é o painel de cobertura que já existe.

Isso não é perda: numa reunião, "39 lacunas, cada uma com motivo e próximo
passo" é uma posição mais forte que um mapa bonito que inventa.

---

## 3. A arquitetura visual: base quieta, risco por cima

O erro de hoje é que **tudo tem o mesmo peso**. Google Maps funciona porque
a base é quase invisível e só o que importa tem cor.

Ordem de pintura, de baixo para cima:

| # | camada | cor | quando |
|---|---|---|---|
| 1 | **relevo** (sombreamento do DEM) | cinza muito claro | < 250 km |
| 2 | **curvas de nível** + cota | bege | < 13 km |
| 3 | **água** (Gualaxo, ribeirões) | azul claro | < 80 km |
| 4 | limites de município/distrito | linha fina | sempre |
| 5 | **mancha urbana** (onde a cidade é) | bege quente | < 80 km |
| 6 | **ruas principais** | branco com borda cinza | < 13 km |
| 7 | riscos: deslizamento | 3 cores da taxonomia | < 80 km, **ligado** |
| 8 | riscos: **mancha de lama** | vermelho translúcido | **DESLIGADO por padrão** |
| 9 | plano de fuga (rotas, sirenes, pontos) | verde/amarelo | < 13 km, ligado |
| 10 | **BARRAGENS** | pino vermelho, halo branco | **sempre, no topo** |
| 11 | pontos de orientação (igrejas, UFOP) | ícone cinza | < 25 km |
| 12 | rótulos | | por escala |

**Regra nova e inegociável:** nenhuma camada de risco pode cobrir um
marcador de barragem. A barragem é o assunto; se ela some debaixo do
vermelho, o mapa falhou no item 3 do pedido.

**A mancha desligada por padrão** muda o argumento da apresentação, e para
melhor: em vez de abrir gritando vermelho, a pessoa vê a cidade, acha a
barragem, e **aí** liga a mancha. O vermelho passa a ser uma resposta a uma
pergunta, não um susto de entrada.

---

## 4. Como construir cada peça

### 4.1 Relevo e altitude — `dados/relevo.py` (novo)

Tiles *terrarium* (`elevation-tiles-prod`): PNG em que
`altura_m = (R·256 + G + B/256) − 32768`.

1. Baixa as tiles z12 que cobrem o piloto (≈ 12 tiles) e z13 da sede.
2. Decodifica o PNG com `zlib` + desfiltragem (stdlib — não há Pillow aqui;
   são ~60 linhas e é código que a gente entende).
3. Gera **duas** saídas do mesmo grid:
   - **sombreado**: azimute 315°, altura 45°, gravado como PNG cinza
     reduzido e embutido em base64 (orçamento: ≤ 350 KB);
   - **curvas de nível** por *marching squares* a cada 50 m, como vetor
     (orçamento: ≤ 80 KB) — escala com o zoom e aceita rótulo de cota.
4. Verificação obrigatória: a cota do Pico do Itacolomi tem de sair perto de
   **1 772 m** e a da Praça Tiradentes perto de **1 179 m**. Se não bater, o
   decodificador está errado e o mapa inteiro mente.

### 4.2 Orientação — `dados/pontos_cidade.py` (novo)

Lista curada, um pedido por item ao Nominatim a cada 1,1 s:

- **Praças e igrejas:** Praça Tiradentes, São Francisco de Assis, Matriz
  N. S. do Pilar, N. S. da Conceição, Igreja do Carmo, Santa Efigênia.
- **Ensino:** UFOP Morro do Cruzeiro, Escola de Minas, IFMG.
- **Serviço:** Rodoviária, Santa Casa, Mercado, Estação Ferroviária.
- **Turismo:** Museu da Inconfidência, Mina Chico Rei, Parque do Itacolomi.
- **Eixos:** Conde de Bobadela (Rua Direita), São José, Padre Rolim,
  Xavier da Veiga, Barão de Camargos, Av. JK.
- **Distritos:** os 13 do IBGE, que já vieram (Antônio Pereira, Cachoeira do
  Campo, Lavras Novas, Miguel Burnier...).

Cada resultado passa por **duas peneiras**, e isso não é zelo excessivo —
este geocodificador já nos devolveu um heliponto em Belo Horizonte quando
pedimos hospital em Ouro Preto:

1. a coordenada cai dentro da caixa do município;
2. a `category`/`type` do OSM bate com o que a gente pediu (uma igreja tem
   de voltar como `amenity/place_of_worship`).

O que não passar **não entra e fica registrado como não encontrado** — a
mesma regra da Água Fria.

### 4.3 Água

Primeira tentativa: Nominatim pelos nomes (Rio Gualaxo do Norte, Ribeirão
do Funil, Córrego Tripuí). Se vier fragmentado, segunda opção: derivar a
drenagem do próprio DEM por acumulação de fluxo — o dado já está em casa e
não depende de rede.

### 4.4 Barragem que não some

- Pino (gota) em vez de círculo: forma diferente de tudo o mais no mapa.
- Halo branco de 2 px e sombra leve: funciona sobre qualquer fundo.
- Sempre a última camada pintada, e **sem interruptor** — não dá para
  desligar.
- O anel externo tem a cor do nível ANM (normal / atenção / alerta /
  emergência), que é informação que hoje só aparece na ficha.
- Rótulo com o nome a partir de 25 km.

### 4.6 A malha viária — `dados/ruas.py` (novo)

**O que estava errado:** oito eixos, pescados nome a nome no Nominatim. Oito
ruas não são "as ruas". Quem abria o centro histórico via igrejas flutuando
sobre curvas de nível e não reconhecia a própria cidade.

**Por onde veio:** a API oficial do OpenStreetMap, `/api/0.6/map`, por caixa.
Não era a primeira escolha — o Overpass deixa pedir **só** as vias, enquanto
esta devolve a caixa inteira, prédio e cerca junto, 11 MB para a sede. Virou
a escolha porque é o que estava de pé:

| servidor | resposta na noite de 07/12 |
|---|---|
| `overpass-api.de` | `connection reset by peer` — o túnel do ambiente cai |
| `overpass.kumi.systems` | HTTP 200 com `runtime error: open64: 2 No such file or directory /opt/osm/db//osm3s_osm_base` |
| `overpass.private.coffee` | o mesmo erro — base fora do ar |
| `api.openstreetmap.org` | **HTTP 200, 11 MB, 3,6 s** |

Isso exigiu liberar `api.openstreetmap.org` na lista de hosts do ambiente.

**O que entra:** as classes que servem para se achar e para sair a pé. Ficam
de fora `service` (acesso de garagem), `track` (estrada de fazenda) e
`footway` sem nome: são milhares de tracinhos que engordam o arquivo e não
ajudam ninguém a se localizar.

**Resultado:** 1 796 vias, 8 725 vértices, 896 com nome, 236 KB.

| nível | o que é | quantas | aparece abaixo de |
|---|---|---|---|
| 1 | via de ligação | 87 | 13 km |
| 2 | via de circulação | 278 | 13 km |
| 3 | rua onde se mora | 1 135 | 6 km |
| 4 | ladeira e escadaria | 296 | 2,5 km |

**Duas decisões que não são detalhe:**

1. **Duas passadas, não duas por via.** Borda cinza de TODA a malha, depois
   miolo branco de toda ela. Desenhando borda e miolo via a via, cada
   cruzamento ganha uma costura cinza por cima do asfalto branco do vizinho.
2. **Caixa que não veio inteira não entra no arquivo.** O mapa não desenha
   rua nenhuma lá, em vez de desenhar metade. Meia malha é pior que nenhuma:
   a pessoa olha, não acha a rua dela, e conclui que a rua dela não existe.

**O que ainda não tem:** Mariana. A coleta cobre a sede de Ouro Preto e
Antônio Pereira, que são as duas caixas onde a tela chega abaixo de 13 km.

### 4.7 A cor da altitude, sem engordar o arquivo

O sombreado cinza explica a **forma** do terreno e não a **altura**: um morro
de 900 m desenha o mesmo cinza que um de 1 800 m. A cor por faixa de altitude
— que é o que o Google Earth faz e é o motivo de ele impressionar — responde
"quão alto", que em Ouro Preto é a pergunta: a sede num fundo de vale a
1 100 m cercada de cumes a 1 700.

Cor normalmente triplica o arquivo (3 bytes por pixel em vez de 1). Aqui não:
o PNG aceita **paleta**, e 1 byte por pixel continua sendo 1 byte por pixel.
São 8 faixas de altitude × 8 degraus de sombra = 64 cores.

**O colorido saiu MENOR que o cinza: 459 KB contra 673.** O índice de paleta
varia devagar entre vizinhos e o filtro por linha aproveita isso melhor que o
cinza posterizado. Não houve escolha entre "bonito" e "leve".

Uma correção no caminho: a primeira versão usava cor cheia e ficou bonita
demais para a função dela — um atlas em que o morro é o assunto. Aqui o
assunto é o **risco**, e os setores de deslizamento são marrons: em cima de um
morro marrom cheio, eles sumiam. A cor é lavada em 55% de branco.

E a divisa do município precisou subir para **cima** do relevo: embaixo da
imagem ela sumia, e é ela que diz à pessoa onde ela está.

### 4.5 A ficha como primeira impressão

Mantém como está, com dois ajustes:
- o botão "ver no mapa" de cada bloco leva à **escala certa** do assunto;
- o mapa abre com a mancha desligada, então quem vem da ficha vê a cidade.

---

## 5. Ordem de execução, com a linha de corte

Tempo real até a apresentação: **uma noite**. Em ordem de valor por minuto:

| ordem | item | por que primeiro |
|---|---|---|
| 1 | mancha desligada + barragem no topo | é o item 3 e o 4 do pedido, e custa minutos |
| 2 | paleta da base esfriada (cinza/bege) | faz o risco saltar sem desenhar nada novo |
| 3 | pontos de orientação (Nominatim) | é o item 9, e é o que faz "eu sei onde estou" |
| 4 | relevo sombreado + curvas | é o item 5, e é o que faz parecer mapa de verdade |
| 5 | ruas principais | completa o item 1 |
| 6 | água | bônus de orientação |

**--- linha de corte: o que estiver abaixo daqui fica para depois ---**

| 7 | drenagem derivada do DEM |
| 8 | ~~rótulos sem colisão~~ — **subiu e foi feito**, ver abaixo |
| 9 | ~~ícone próprio por tipo de ponto~~ — **feito** |

### 5.1 O que entrou depois da linha de corte, e por quê

**Rótulos sem colisão** era item 8, abaixo do corte. Subiu porque no centro
histórico há oito igrejas num quadrado de 700 m, e duas legendas sobrepostas
informam zero — na escala construída justamente para a pessoa se achar.

A regra é a de qualquer atlas: cada rótulo declara um **peso**, percorre-se do
mais pesado ao mais leve, e quem encosta em alguém já aceito desaparece até o
próximo zoom. Três decisões:

- mede-se em **pixel de tela**, não em coordenada de mapa: colisão é fato da
  tela. Os mesmos dois nomes se cruzam a 3 km e ficam a 20 km de distância a
  1 200 km;
- esconde-se com `visibility`, não `display:none`, porque `visibility`
  preserva o retângulo — o rótulo escondido continua medível e volta sozinho;
- recorta-se ao quadro: `getBoundingClientRect` devolve retângulo para um
  rótulo a 300 km dali, e sem o recorte "Bento Rodrigues", invisível, podia
  derrubar um nome que a pessoa está vendo.

O peso **não mede importância do lugar, mede utilidade para se achar**: praça
> serviço > ensino > igreja > turismo. Há oito igrejas e uma Praça Tiradentes;
a rodoviária e a Santa Casa são para onde a pessoa **vai**.

O alfinete de barragem entra na disputa com peso 92, entre o nome do núcleo
(95) e o nome da barragem (90). Contra o nome da barragem ele ganha —
"Timbopeba" por baixo dele aparecia como "Timb...a". Contra "Antônio Pereira"
ele perde, e também certo: a barragem Doutor fica a 1 km dali, o que a 68 km
de tela são dois pixels, e apagar os dois pontos por onde a mancha entra no
município seria apagar o que o próprio painel cita pelo nome.

**Nome do mapa não é nome do cartório.** O OSM guarda "Igreja de Nossa Senhora
do Rosário dos Pretos". Esse nome fica guardado e aparece ao tocar no ponto;
como rótulo vira "N. S. do Rosário". A redução é por **regra**, não escolhida
a dedo, para continuar valendo quando a coleta rodar de novo. Siglas são a
única exceção, e são quatro, porque "UFOP" não se deriva de nada.

Cada item entra **com teste e com o mapa funcionando**. Um item pela metade
é pior que um item fora: na reunião, o que está na tela é o que existe.

---

## 6. O que isso muda no roteiro de terça

A abertura do mapa deixa de ser uma parede vermelha e passa a ser uma
cidade. A frase muda junto:

> *"Esse é o município. Isso aqui é a sede, a Praça Tiradentes, a Escola de
> Minas. Esses morros em volta são os 429 setores de perigo geológico — é o
> risco que mora com a pessoa. E esses pinos são as nove barragens."*
>
> *(liga a camada)* *"Agora, se você quiser ver até onde a lama chegaria
> segundo o plano oficial — é isso."*

O vermelho vira resposta, não ruído.

---

## 7. Defeitos que esta noite expôs, e cada um só se via olhando

- **A rua estava invisível por soma de dois acertos.** `data-spx` converte
  pixel para unidade de viewBox; `vector-effect:non-scaling-stroke` manda
  tratar o número como pixel. Juntos, 6 px viravam 0,0002 px. Os oito eixos
  estavam no DOM, com a cor certa e a geometria certa, e nenhum aparecia.
  Nenhum teste pegou porque todos perguntavam "existe?" e nenhum perguntava
  "dá para ver?". Agora há um que mede a espessura na tela.
- **O arquivo de pendrive dava um pacote como pronto sem ter embutido.**
  O carregador do arquivo único respondia `Promise.resolve()` para qualquer
  nome. Um pacote esquecido na lista virava `Cannot read properties of
  undefined` no console de quem abriu do pendrive, longe de qualquer um de
  nós. Agora ele declara o que embutiu e recusa o que não tem.
- **O tracejado colapsava no zoom.** `stroke-dasharray` mora no sistema de
  coordenadas do elemento e `non-scaling-stroke` corrige a espessura mas não
  o padrão. A zona de autossalvamento, que é um **contorno**, aparecia como
  mancha laranja maciça — a coisa mais gritante da tela, o oposto do que ela
  é. Agora o traço também vive em pixel.
- **A ZAS dividia interruptor com a mancha.** Desligar o rastro da lama
  apagava junto o limite legal de autossalvamento, que não é a mesma coisa:
  um é área, outro é a fronteira onde a lei manda sair por conta própria.
  Separados — e os dois desligados, porque a ZAS acompanha os mesmos vales e
  acesa por padrão tomava a tela do município.
- **O relevo cortava o município numa reta.** A caixa parava em −20,54 e
  −43,28: 10 km do sul de Ouro Preto e 17 km do leste de Mariana ficavam de
  fora, e a borda reta da imagem atravessava o município.
- **O sombreado virava névoa abaixo de 8 km.** A fonte tem ~30 m de passo;
  numa tela de 3,6 km um pixel de origem cobre 1% da largura. Não é defeito
  do desenho, é o dado dizendo onde acaba. Dali para baixo quem fala é a
  curva de nível — o mesmo dado em outra representação, que não depende de
  resolução para ser lida.
- **O painel de camadas e a legenda eram os dois únicos textos sobre o mapa,
  e os dois menores da página.** 11 px sobre fundo semitransparente em cima
  de relevo claro.

---

## 8. A foto da tela do Wander: três reclamações, três causas diferentes

A mensagem veio com uma captura, e a captura dizia mais que a mensagem: o
mapa dele estava **escuro**, ruas brancas sobre preto, legenda cinza sobre
cinza. Nenhuma das três queixas tinha a ver com as outras duas, e nenhuma
era "polimento".

### 8.1 "Está feio" — era um tema sequestrado, não gosto

A ficha declara tema escuro em `:root` dentro de um
`@media (prefers-color-scheme: dark)`. O arquivo de pêndrive junta ficha e
mapa num documento só, e as variáveis dela, por serem declaradas **depois**,
valiam para o mapa inteiro. Num computador em modo escuro — o do Wander —
`--bg` virava `#0B120E` e o mapa abria invertido.

`<html data-theme="light">` resolve, porque a regra da ficha já se protegia
com `:root:not([data-theme="light"])`.

Nenhum teste pegou **porque todos rodavam em modo claro**. O Playwright abre
em claro por omissão, e ninguém nunca pediu o contrário. A seção [14] dos
testes agora abre as duas páginas com `colorScheme: 'dark'` e mede a
luminosidade do fundo.

### 8.2 "Lagando muito" — um elemento de SVG por feição

5 920 nós no centro histórico. O atributo `d` de um `<path>` aceita quantos
subcaminhos se queira — cada um começa com um `M` próprio — e **o custo do
navegador é por nó, não por vértice**. Juntando cada grupo de estilo num
caminho só:

| camada | elementos antes | depois |
|---|---|---|
| ruas | 3 304 | 8 |
| rotas de fuga | 606 | 1 |
| curvas de nível | 348 | 2 |
| municípios de MG | 853 | 1 |
| **total no `centro`** | **5 920** | **401** |

Dez giros de roda no centro: **195 ms → 25 ms**.

Duas assertivas que contavam elementos `<path>` passaram a contar
subcaminhos. Contar elementos tinha virado uma medida do estilo do código,
não do mapa.

E a medição do custo foi para **dentro** da página. Medida por fora, cada
`mouse.wheel` do Playwright custa ~48 ms de ida e volta de CDP com o mapa
cheio ou vazio (minas, 64 nós: 481 ms os dez; centro, 401 nós: 1 915 ms) —
seria cronometrar o nosso robô, não o mapa do Wander.

### 8.3 "Não dá pra identificar as coisas" — catorze linhas do mesmo peso

A legenda listava altitude, curva de nível, rua e praça com o mesmo corpo e
o mesmo quadradinho de "não entre". Tudo igualmente importante é o mesmo que
nada importante.

Agora são dois blocos: **risco e fuga** em cima, **a base** embaixo de um fio
e em corpo menor. Nada foi escondido — foi hierarquizado. Junto:

- quem no mapa é **linha** (curva, rua, divisa, limite da ZAS) ganha uma
  linha na legenda. O quadradinho de contorno colorido e miolo transparente
  lia-se como caixa de marcar desmarcada, e a pessoa procurava onde clicar;
- a paleta da base recuou (`--cota`, `--via-borda`, `--via-pe` mais claros);
- `#legenda div` já valia para o próprio bloco da base, que virava um flex
  container: as cinco linhas se enfileiravam lado a lado e "Curva de nível
  (50 em 50 m)" quebrava em seis linhas de uma palavra, vazando para fora da
  tela. `display:block`.

### 8.4 "Arrume pra abrir no site" — o artefato era o arquivo de pêndrive

O que estava publicado era `sinal-verde-offline.html`: 2 MB com tudo dentro.
**Num arquivo único não há carga sob demanda** — o navegador só pinta a
primeira tela depois de baixar e executar os 2 MB inteiros, relevo, curvas e
malha viária inclusive, mesmo que a pessoa nunca acenda essas camadas.

`dados/publica_artefato.py` monta a pasta do artefato a partir do `site/`
normal, com as tags `<script src>` preservadas: **170 KB na primeira carga**
e cada pacote descendo quando a camada dele acende.

O arquivo único continua existindo e continua sendo o certo para pêndrive e
sala sem WiFi. São dois alvos diferentes, não duas versões do mesmo.

A única diferença para o `site/` é o nome da porta de entrada: o artefato
exige `index.html` e no repositório esse nome é da ficha. O mapa vira
`index.html`, a ficha vira `ficha.html`, os links entre as duas são
reescritos, e o programa confere no fim que nenhuma página aponta para um
arquivo que não foi copiado — `href` errado não levanta erro de console, só
leva a pessoa a uma página em branco.

### 8.5 O que estes quatro defeitos têm em comum

Todos passaram por 83 checagens verdes. Todas perguntavam **se a coisa
existe**; nenhuma perguntava se dá para olhar, quanto custa, ou como fica no
computador de outra pessoa. É o mesmo erro do `data-spx` com
`non-scaling-stroke` (seção 7): o teste que confirma o DOM e nunca mede a
tela confirma o nosso modelo do mapa, não o mapa.

---

## 9. O corredor, os 23 distritos e as duas abas

### 9.1 As ruas pararam de parar na divisa

A malha viária foi de duas caixas para seis. Não é "mais área": é que o
pedido era um **corredor**, e malha que acaba no meio do caminho não serve
para se orientar num caminho.

| caixa | o que cobre | vias |
|---|---|---|
| sede | Ouro Preto, centro histórico, Passagem de Mariana | 1 561 |
| mariana | Mariana sede e a entrada pela BR-356 | 1 124 |
| antonio | Antônio Pereira e Vila Samarco | 235 |
| camargos | o vão entre Mariana e o norte | 59 |
| caraca | a subida para Santa Rita Durão | 14 |
| bento | Bento Rodrigues, Fazenda Santa Luzia, Santa Rita Durão | 44 |

**3 037 vias, 15 823 vértices, 1 498 com nome, 420 KB.** As seis caixas
vieram inteiras da API oficial do OpenStreetMap, em 12 segundos somados.

Bento Rodrigues e Santa Rita Durão estão além do pedido ao pé da letra e
entraram assim mesmo: Bento é o lugar de que este projeto trata, está na
zona de autossalvamento da Doutor, e a caixa é barata porque é serra.

O que **não** entrou: o leste de Mariana — Paracatu, Barra Longa, Gesteira.
São 2 000 km² e a rua só é desenhada abaixo de 13 km de tela. Baixar tudo
para nunca desenhar seria pedir a um serviço público de graça um trabalho
que a gente joga fora. Quando o mapa ganhar atalho para lá, a caixa entra na
lista e o resto funciona sozinho.

As **curvas de nível** seguiram as mesmas seis caixas, pela razão de sempre:
curva que pára numa reta no meio do mapa é o defeito do retângulo de relevo
outra vez — e a reta cairia justo onde começam as ruas de Mariana. 348 → 887
curvas, 184 → 391 KB.

E entrou o atalho **Mariana** na barra de câmera. Sem ele, as 1 124 vias
existiam no arquivo e ninguém chegava lá.

### 9.2 Por que a ficha de distrito não é prosa

A ficha de Ouro Preto tem oito frases escritas uma a uma, com fonte para
cada. Escrever outras oito para Mariana e mais oito para cada um dos 23
distritos, de cabeça, numa noite, seria produzir exatamente aquilo que este
projeto existe para combater: informação de risco sobre um lugar, dita com
confiança, sem ninguém ter verificado.

Então a ficha de distrito é **o cruzamento**. Dois programas novos:

| | pergunta | fonte |
|---|---|---|
| `dados/distritos.py` | **quais** distritos existem, e **onde** ficam | IBGE (lista oficial) + OpenStreetMap/Nominatim (polígono) |
| `dados/fichas.py` | **o que** cada um tem | os dados que já estavam no repositório |

E cada ficha diz o que **não** tem. "Não temos o levantamento de
deslizamento de Mariana" é frase honesta e útil; "Mariana não tem risco de
deslizamento" seria mentira construída a partir de um arquivo cujo nome é
`perigo-deslizamento-ouro-preto.geojson`.

**Três peneiras que o Nominatim obrigou**, pela mesma razão de
`pontos_cidade.py` (ele já devolveu um heliponto em Belo Horizonte quando
pedimos "hospital, Ouro Preto"):

1. **cair dentro do polígono do município certo**;
2. **nome igual, não nome contido** — a primeira versão casava "Mariana"
   com "Passagem de Mariana" e os dois distritos saíam com o mesmo polígono.
   A ficha de Mariana sede desenhava Passagem, e ninguém perceberia: Passagem
   fica a 4 km da sede e o mapa parecia plausível;
3. **o município inteiro não é o distrito sede** — "Ouro Preto" casava com a
   relação do município, 55 × 52 km, e a "ficha do distrito" descreveria os
   1 245 km². Hoje os dois distritos-sede usam o ponto de rótulo do município
   (Ouro Preto −20,3857/−43,5036, a 300 m da Praça Tiradentes; Mariana
   −20,3778/−43,4163, a 200 m da Praça Gomes Freire) e a ficha **diz** que o
   limite é "ponto da cidade, raio de 4 km".

O IBGE **não** serve a malha dos distritos: `/malhas/distritos/{id}` responde
404 e `/malhas/municipios/{id}?intrarregiao=distrito` responde 400. Conferido
nos dois nesta coleta, e registrado aqui para ninguém tentar de novo.

### 9.3 168 setores, não 429 — e a legenda que contradizia o painel

Dois erros de número achados ao cruzar os dados:

**"429 setores" era o número de polígonos.** O Serviço Geológico recorta cada
setor por nível de perigo: são **168 setores em 429 áreas**, e 156 dos 168
estão partidos em mais de um pedaço. O mapa inflava em 2,5 vezes — e é número
que qualquer um confere na fonte em um minuto. Os dois testes que cobriam a
frase pediam "429" e "77": passaram verdes durante todo o tempo em que a tela
chamava área de setor.

**A legenda anunciava sirene onde o painel dizia que não há.** Com os grupos
virando um `<path>` só (seção 8.2), a caixa do grupo de rotas vai de Miguel
Burnier a Santa Rita Durão — 45 km. Parado em Mariana, a legenda dizia "Sirene"
e "Rota de fuga" na mesma tela em que o painel diz, com razão, que Mariana não
tem nenhuma das duas. Legenda contradizendo o texto ao lado é a primeira coisa
que alguém aponta numa reunião. Agora a pergunta é feição por feição, com as
caixas calculadas uma vez e guardadas.

### 9.4 `true` impresso na cara da pessoa

A ficha gerada tem um modo de falhar que a escrita à mão não tem: um campo
com formato inesperado não quebra a página — ele **imprime**.

`publico` é booleano e `isolado` é a palavra "Sim"/"Não", dois formatos no
mesmo registro. Escritos como se fossem texto, a ficha de Antônio Pereira
saiu dizendo **"— true (fica isolado na emergência)"** nos 27 pontos de
encontro, inclusive nos 33 cujo dado diz "Não". Página sem erro de console,
frase mentirosa sobre para onde correr.

Hoje a ficha separa os **9 pontos do morador** dos **18 de equipe da
mineradora** — distinção que o dado sempre teve e que ninguém estava lendo —
e `testa_lugares.js` recusa `true`, `false`, `null` e `undefined` impressos em
qualquer uma das 23 fichas.

### 9.5 Duas abas, três montagens, um só HTML

O mesmo arquivo serve três lugares com nomes diferentes:

| onde | o mapa se chama | a ficha se chama | como as abas ligam |
|---|---|---|---|
| `site/` e GitHub Pages | `mapa.html` | `index.html` | links normais |
| artefato publicado | `index.html` | `ficha.html` | renomeados na montagem |
| `sinal-verde-offline.html` | — | — | as duas são seções do mesmo documento |

Duas armadilhas, as duas resolvidas no programa que monta e não no HTML:

- **os nomes se cruzam.** No artefato, a aba "Ficha" aponta para `index.html`
  e vira `ficha.html`; a aba "Mapa" aponta para `mapa.html` e vira
  `index.html`. Trocando um depois do outro, a primeira troca vira entrada da
  segunda e as duas abas acabam no mesmo lugar. A troca passa por um marcador.
- **`lugares.js` monta links em tempo de execução.** Quem monta a pasta
  declara o nome (`window.__MAPA__`, `window.__ARQUIVO_UNICO__`); o módulo não
  supõe. No arquivo de pêndrive um `href="mapa.html"` não levanta erro de
  console — só leva quem abriu do pendrive a uma página em branco.

E um terceiro, mais sutil: no arquivo de pêndrive, `lugares.js` é embutido no
corpo da ficha, que entra no documento em `</main>` — **antes** do bloco de
dados, que entra junto com o script do mapa. Guardando `SV.camadas` na entrada
do módulo, ele era `{}` para sempre: 23 lugares no arquivo, zero botão na tela,
e nenhum erro de console para dizer por quê.

## 10. Três pedidos do Wander sobre a foto do mapa de municípios

A foto trazia três regiões verdes — Ouro Preto, Mariana e Catas Altas — e o
pedido vinha em três frases, cada uma um problema de engenharia diferente:

1. *"separe até onde a lama chega por cores diferentes, pq a lama do Bento
   Rodrigues e Antônio Pereira são diferentes"*
2. *"se possível faça todas as ruas e cidades e distritos que cobrem essas 3
   divisões verdes"*
3. *"seria interessante o mapa identificar a cidade que estou vendo, e colocar
   na HUD aquele mostrador de chuva e frio que tem na ficha, e uma informação
   da altitude da cidade dependendo da área, pq Ouro Preto tem área de
   diferença de uns 400 m de altura"*

### 10.1 Uma cor por barragem — e por que a cor nunca é o único sinal

A mancha era **uma** camada vermelha. Ela nunca foi uma coisa só: são seis
geometrias de seis barragens diferentes, e a pergunta do Wander é exata — a
lama que chegaria em Antônio Pereira vem da Doutor e da Timbopeba; a que
chegaria em Bento Rodrigues vem de outra barragem, outro volume, outro tempo
de chegada. Pintar as duas da mesma cor dizia que era a mesma ameaça.

Agora cada barragem tem a sua cor, numa tabela única (`LAMA`, em `mapa.html`)
de onde saem o desenho, o rótulo e a legenda. Seis chaves, cinco cores: a
Dicão Leste tem duas geometrias (a barragem e o dique) e elas compartilham a
cor, porque são a mesma água.

Três decisões que parecem detalhe e não são:

- **A cor nunca viaja sozinha.** O nome da barragem é escrito **em cima** da
  mancha, no vértice mais próximo da média dos vértices dela — não no centro
  da caixa, que para uma mancha que desce um rio cai num morro a 20 km da
  água. Quem é daltônico, quem imprime em preto e branco e quem olha de longe
  leem o nome. A legenda nomeia só o que está **na tela**, feição por feição:
  no Miguel Burnier ela diz Forquilhas e mais nada; em Antônio Pereira diz
  Doutor e Timbopeba.
- **A ZAS continua laranja em todas.** A Zona de Autossalvamento é o tracejado
  laranja, e ela é laranja na Doutor, na Timbopeba e na Forquilhas igualmente.
  Não é a cor da barragem: é a cor de *"aqui não dá tempo de esperar aviso"*.
  Se ela mudasse de cor junto com a mancha, a única informação que vale
  decisão de vida viraria enfeite.
- **Clicar na mancha abre o grupo da barragem.** A cor levanta a pergunta
  ("por que esta é outra?"), e a resposta tem de estar a um toque: volume,
  alteamento, data da declaração de condição de estabilidade.

### 10.2 Os três municípios inteiros — e o paradoxo de ficar mais leve

O pedido anterior tinha sido "o corredor até Antônio Pereira", e eu havia
deixado o leste de Mariana de fora de propósito, por economia. O Wander pediu
de novo, agora com a foto: os três verdes, inteiros. Então são os três
inteiros.

`dados/ruas.py` não coleta mais seis caixas escolhidas a mão. Ele lê a malha
municipal do IBGE, constrói uma **máscara** dos três municípios com duas
células de folga, ladrilha a área em 38 quadrados e, em cada um, joga fora
toda via que não passe dentro da máscara. Essa peneira é o que impede o mapa
de ganhar a malha de Itabirito e de Santa Bárbara de brinde: a API do OSM
devolve a via **inteira** quando um nó dela cai na caixa pedida. Foram 5 170
vias descartadas por esse motivo. As caixas das curvas de nível deixaram de
ser uma segunda lista copiada: `relevo.py` importa `ruas.py` e usa as mesmas.

| | antes | depois |
|---|---|---|
| vias | 3 037 | **6 903** (Ouro Preto 3 732, Mariana 2 317, Catas Altas 530) |
| vértices de via | — | 53 761 |
| curvas de nível | 887 | **6 350** |
| `ruas.json` cru | — | 1 310 KB |
| `curvas.json` cru | 391 KB | 2 694 KB |
| **pacotes somados** | 3 165 KB | **2 402 KB** |
| primeira carga | 48,5 KB | 48,5 KB |

Mais que o dobro das ruas, sete vezes as curvas, e o site ficou **763 KB mais
leve**. Isso não é mágica, são duas medidas, e as duas vieram de medir e não
de supor:

- **O orçamento que eu tinha estava medindo a coisa errada.** O teste de
  desempenho contava **nós** do DOM, porque foi um nó por feição que travou a
  tela do Wander. Dobrar as ruas não mexeu no número de nós — continuou 401 no
  centro, porque cada grupo de estilo é um `<path>` só. O que explodiu foi o
  tamanho do atributo `d`: 2,5 MB → **4 208 KB** de texto de caminho numa
  tela. Um orçamento cego para o que cresceu. Hoje há um segundo teto,
  `TETO_D`, em quilobytes de dado de caminho.
- **Desenhar só o que está perto da tela.** Ruas e curvas agora declaram
  `janela: true`: desenham apenas as feições cuja caixa cruza a tela inflada
  em 100% para cada lado, e redesenham 180 ms depois de a mão parar, e só se a
  vista saiu da janela guardada. Centro: 4 208 KB → **1 479 KB** de caminho.
- **Guardar linha como delta, não como texto.** Um par `[lon, lat]` custa ~20
  caracteres em JSON e 2–3 como delta varint em base64 (o mesmo codec das
  polilinhas do Google, que o mapa já sabia ler). `curvas.js` 2 694 → 458,7
  KB; `ruas.js` 1 310 → 403,3 KB. O programa de empacotamento confere o
  arredondamento item por item: pior erro em todas as camadas, 0,00005 grau
  (~5 m).

### 10.3 A HUD: que lugar é este, que chão é este, que clima é este

Três perguntas, três fontes, uma caixa no canto da tela.

**Que lugar é este.** Resolvido por ponto-dentro-do-polígono, com o contorno
real do município e do distrito (`dados/mapa/contornos.json`, gerado por
`fichas.py`). Não por centro mais próximo — e a diferença aparece exatamente
onde a pergunta importa: **Passagem de Mariana fica a 4 km da sede de Ouro
Preto e pertence a Mariana.** Centro mais próximo erraria ali, na divisa, que
é o único lugar onde alguém de fato precisa saber em que município está.
Quatro distritos não têm polígono no OSM e entram por raio de 4 km em volta
da sede; "dentro do município, fora de distrito mapeado" é resposta legítima e
a HUD a escreve.

**Que chão é este.** O Wander disse "uns 400 m de diferença" e o dado diz mais
que isso. `dados/altimetria.py` varre a grade nativa de relevo (2 816 × 2 304
pixels, em coordenadas Mercator de ladrilho, não lon/lat linear) e guarda uma
grade grossa de 160 × 128 células com o mínimo e o máximo de cada uma,
arredondados para fora, em passos de 10 m — 53 KB, 20 480 células, nenhuma sem
dado. A HUD lê as células que o viewBox cobre e escreve a faixa:

| tela | o chão vai de | a | diferença |
|---|---|---|---|
| centro de Ouro Preto | 1 010 m | 1 460 m | **450 m** |
| Antônio Pereira | 720 m | 1 460 m | **740 m** |
| Mariana | 670 m | 1 340 m | **670 m** |
| Catas Altas | 710 m | 1 250 m | **540 m** |

A verificação compara a célula grossa com a grade **fina** no mesmo ponto, e
não com a cota publicada do levantamento — o modelo digital lê o Itacolomi 17 m
e a Praça Tiradentes 40 m abaixo da cota oficial, por construção. Comparar com
a cota daria "fora" nos dois pontos certos. A cota sai impressa ao lado, como
informação.

**Que clima é este.** `dados/clima.py` busca dez anos de reanálise ERA5
(2015–2024) para o centro de cada distrito e reduz a doze pares — nível de
frio e nível de chuva por mês — na mesma escala de quatro níveis do mostrador
que já existia na ficha, para que a tira da HUD e a tira da ficha sejam a
mesma coisa e não duas parecidas. A frase embaixo é derivada, não escrita:
conta meses de noite fria quase todo dia e meses secos, e por isso muda de
lugar para lugar.

### 10.4 Dois números, três coletas e uma comparação errada

A tira de frio e chuva de Ouro Preto já existia na ficha, escrita à mão da
mesma fonte, e ninguém anotou a regra. A tira nova tinha de reproduzi-la:
duas tiras diferentes da mesma cidade em duas telas, na frente do Fábio, é
pior do que qualquer uma das duas estar errada.

A primeira tentativa de limiar de frio foi `[5, 15, 25]` noites abaixo de
15 °C e errou quatro meses — sempre para menos frio, sempre nos meses de
virada. A segunda, `[3, 12, 24]`, errou os **mesmos** quatro: março, abril,
maio e dezembro. Mudar os números não resolvia, e insistir nisso é como se
descobre que o erro não está neles.

Então a verificação passou a responder outra pergunta. Em vez de "esta
faixa fecha?", ela pergunta **"existe alguma faixa que feche?"** —
`faixa_que_reproduz()` testa exaustivamente todos os trios de limiares
possíveis (um limiar só muda de resultado quando cruza um valor observado,
então basta testar os doze valores observados). A resposta foi um trio só:
`[2,7; 11,8; 23,8]`. Três dos próprios valores observados — ajuste à curva,
não regra. **Regra que precisa de limiar quebrado é sinal de que o erro está
do outro lado da comparação.**

E estava. Março tem 2,8 noites e dezembro 2,7; os dois arredondam para 3, e a
pessoa lê 3. O nível saía da média fracionária e era comparado com o limiar
3, então os dois meses caíam um nível abaixo — **comparando um número que
ninguém vê com um limiar escrito para o número que todos veem.** Uma linha:

```python
"frio": nivel(round(nn), FAIXA_FRIO),   # a noite INTEIRA, a que se lê
```

Com isso os doze meses batem, e `[3, 12, 24]` volta a querer dizer o que está
escrito nele: "houve noite fria", "um terço do mês", "quase todo dia".

Três coletas de rede para ajustar dois números, e a terceira levou 23
minutos antes de desistir. Isso é defeito de processo, e três mudanças o
consertaram:

- **o pedido carregava dado que ninguém usava.** `temperature_2m_max` era
  pedida e jogada fora. A cota da Open-Meteo é medida em volume, e dez anos
  de uma série diária a mais eram um terço do pedido — era isso que estourava
  a cota no meio da coleta. Tirá-la fez a coleta inteira passar de "trava na
  primeira cidade" para 25 lugares em 35 minutos.
- **os números crus ficam no arquivo.** Os limiares são uma função deles e
  não precisam da rede para nada. `clima.py --refaz` reclassifica os 25
  lugares em um segundo, sem um único pedido.
- **`--faltantes` pede só quem faltou.** Um 429 deixava um distrito sem
  clima, e preencher um custava recoletar vinte e cinco. Camargos entrou com
  um pedido e alguns segundos.

E ficou uma coisa melhor do que o planejado: com os números crus no arquivo,
cada quadradinho da tira agora diz, ao toque, **quantas noites e quantos
milímetros** — não só a palavra do nível. Isso importa em lugar baixo, onde
as contagens ficam todas perto de zero e a tira pula: Antônio Pereira tem 2
noites em outubro, 3 em novembro e 0 em dezembro, e com o limiar em 3 isso
vira 0-1-0. Não é defeito, é o dado — mas sem o número ao lado parece
defeito. O nível pinta; o número explica.

Um teste novo em `testa_lugares.js` lê as duas tiras do DOM — a da ficha e a
da HUD — e compara mês a mês, frio e chuva. Ele detectou exatamente os quatro
meses, pela cor renderizada, antes de a correção entrar. É a única checagem
do projeto que compara duas derivações independentes da mesma afirmação sobre
o mesmo lugar, em duas telas diferentes.

### 10.5 A HUD cobria-se com a legenda, e só olhando dava para ver

A HUD e a legenda nasceram as duas absolutas no canto esquerdo do palco —
uma ancorada no topo, a outra no pé. Enquanto a HUD foi curta, ninguém viu.
Quando ela passou a trazer nome do lugar, faixa de altitude, tira de doze
meses e a frase do clima, as duas passaram a competir pelo mesmo canto: em
Antônio Pereira a frase terminava **embaixo** da legenda, cortada no meio —
"Dez anos de" e nada mais.

Nenhum erro de console. Nenhum teste vermelho. Os 122 testes passavam, o
arquivo de pêndrive abria, a HUD respondia certo às três perguntas. Só a
tela estava errada, e só se via olhando para ela.

As duas caixas agora dividem **uma coluna** (`#canto-esquerdo`), com a
legenda empurrada ao pé por `margin-top:auto`. Não podem mais se sobrepor:
quando falta altura, a legenda encolhe e rola, em vez de cobrir. Dois
detalhes que custaram uma segunda volta:

- `justify-content:space-between` na coluna parecia o caminho óbvio, mas com
  a HUD escondida (`display:none`) ela deixa de ser item do flex e a legenda
  sozinha subiria para o topo. `margin-top:auto` na legenda não tem esse
  problema.
- a legenda ganhou `overflow-y:auto` e `pointer-events:auto`. Rolagem sem
  receber ponteiro seria conteúdo escondido em silêncio, que é o defeito
  que este produto existe para não cometer; o preço é não poder começar um
  arrasto do mapa em cima da legenda.

E o teste que entrou por causa disso diz mais sobre testar do que sobre
CSS. Escrito na janela de 1280×820 que o resto da bateria usa, ele passava
**verde sobre o código quebrado**: naquela altura as duas caixas cabiam
folgadas. Foi preciso medir, janela por janela, para achar onde elas de fato
competem — o palco abaixo de uns 520 px, que é um portátil de 1366×768 com
as barras do navegador, e foi a primeira tela em que olhei o artefato
publicado. **Testar na janela larga era testar a folga, não a regra.** O
teste agora abre uma janela de 1200×600 de propósito, e foi conferido nos
dois sentidos: vermelho no layout antigo, verde no novo.

## 11. "Quando dá mt zoom no mapa perde a qualidade"

Esta é a frase inteira do pedido. Não diz o que perde, nem em qual zoom, nem
se é lentidão ou desenho feio. Então a primeira coisa não foi mexer em nada:
foi medir em que escala o mapa chega quando a pessoa aproxima tudo.

`ZOOM_MAX` é 4000 e o viewBox de partida tem 11,00288° de largura. Nas duas
contas, **na aproximação máxima a tela tem 306 m de largura — 0,336 m por
pixel**. Esse é o número contra o qual todo parâmetro de geometria do
projeto tinha de ser julgado, e nenhum deles tinha sido.

### 11.1 Três perdas empilhadas, e só uma era a culpada

Uma linha vetorial perde forma em três lugares independentes, e cada um
sozinho basta para transformar curva em polígono:

| onde | ruas antes | curvas antes | o que valia no zoom máximo |
|---|---|---|---|
| grade de traçado | — | 66 m/px | — |
| simplificação (Douglas-Peucker) | 6 m | — | 6 m = **18 px** de desvio |
| quantização de armazenamento | 4 casas | 4 casas | 11 m = **33 px** de degrau |

As quatro casas decimais eram a culpada principal: um degrau de 11 metros é
33 pixels na tela mais fechada. Não é "um pouco menos detalhe" — é a rua
virar escada. A tolerância de 6 m estava justificada no código contra "uma
tela de 3,6 km", escala do bairro, escrita quando o mapa parava ali.

O que mudou:

- `ruas.py`: `CASAS` 4 → 5 (quantum de 1,1 m = 3,3 px) e `TOLERANCIA_M`
  6 → 2 m. Resultado: as mesmas 6 903 vias, 53 761 → **83 059 vértices**.
- `relevo.py`: `CASAS` 4 → 5, `TOLERANCIA_M` → 8 e `MULT_CURVA` 1 → 2. As
  curvas traçavam numa grade de 66 m/px enquanto as tiles de origem resolvem
  ~33 m: eu estava jogando fora metade do dado que já tinha baixado. As
  mesmas 6 813 curvas, 134 171 → **273 845 vértices**.

A seção [17] do `testa_zoom.js` pergunta à página viva qual é o seu próprio
limite de zoom e lê a geometria do disco, para que os dois não possam
divergir em silêncio: hoje o segmento mediano das ruas é 36,9 m (110 px na
tela mais fechada) e o das curvas 71,2 m (212 px).

### 11.2 A conta chegou: 25,7 → 34,5 ms por quadro

Geometria mais fina custa mais para desenhar. O teste de orçamento de bytes
(`TETO_D`) pegou na hora, e a medição confirmou: em Antônio Pereira o quadro
mediano ao arrastar foi de 25,7 ms para 34,5 ms. **O Wander já tinha
reclamado de travamento uma vez — não valia trocar um defeito por outro.**

### 11.3 Três hipóteses minhas, duas derrubadas pela medição

**Primeira: cortar o caminho numa grade de células**, para o navegador poder
pular as de fora da tela. Não mudou nada (34,5 → 33 ms). A razão: uma curva
de nível é longa e sai da célula, então a caixa de cada pedaço continuava
cobrindo quase a janela inteira, e o descarte é por elemento.

**Segunda: ralear o vértice que a tela não resolve.** Escrevi a função, o
comentário e a invalidação por escala. A medição a derrubou inteira: na tela
do centro histórico (3,74 m/px), ralear a 1 pixel larga **0,1% dos segmentos
de rua e 0% dos das curvas**; mesmo a 4 px, que já corta canto visivelmente,
só 12% e 0,4%. O dado não está superamostrado em escala nenhuma onde essas
camadas aparecem — acima de DISTRITO elas se apagam, e abaixo cada vértice
já vale mais de um pixel. Apaguei a função. Hipótese escrita, medida e
enterrada vale mais do que hipótese escrita e mantida por carinho.

**Terceira, essa certa: o navegador não descarta o que está fora da tela.**
A janela de desenho inflava 100% para cada lado — **nove telas de caminho
rasterizadas a cada quadro, oito delas invisíveis**. Reduzir a janela é a
única alavanca que devolve quadro sem custar qualidade nenhuma, porque o que
ela larga está fora da tela por definição.

### 11.4 O instrumento estava mentindo

A primeira varredura de folga deu 35,7 / 35,3 / 36,3 / 39,8 / 37,3 ms para
cinco valores — ruído puro. Dois erros meus, um atrás do outro:

1. Eu setava `window.FOLGA_JANELA`, mas o script inteiro está em escopo de
   módulo: nunca mexi em nada. O mesmo vale para `C` e `CAMADAS` — sondá-los
   de fora devolve `undefined`.
2. Pior: medir "tempo até o próximo `requestAnimationFrame`" dá valores
   **quantizados no vsync** — 16,7 / 33 / 50 / 66,7 ms são 1, 2, 3 e 4
   quadros. Numa ablação camada a camada, esconder qualquer camadinha
   "poupava 48 ms", porque empurrava o total de 4 quadros para 1. Somar isso
   dá qualquer coisa.

O instrumento certo é contar quadros entregues em 2 s de arrasto contínuo —
que é, aliás, o que a pessoa sente. Toda medição abaixo é essa.

### 11.5 O que foi medido, e o que foi escolhido

Arrastando sem parar por 2 s a 1280×820, com a geometria fina:

| rua / curva | centro | antonio | mariana |
|---|---|---|---|
| 1,0 / 1,0 | 17,3 fps | 25,5 fps | 13,8 fps |
| 0,5 / 0,5 | 22,2 | 40,1 | 21,1 |
| **0,5 / 0,25** | **22,0** | **43,1** | **22,9** |
| 0,35 / 0,2 | 20,5 | 41,7 | 24,3 |
| 0,25 / 0,12 | 21,9 | 54,2 | 25,9 |

Não um número só para as duas camadas: as curvas de nível são o maior
caminho desenhado e são **fundo**; a rua é por onde a pessoa se acha. Se a
mão correr mais que o redesenho, o que falta na beirada por 180 ms tem de
ser uma linha de cota, não a rua. Não fui para 0,25/0,12, que dá mais
quadro: uma janela de 1,5× a tela deixa 320 px de arrasto antes da beirada,
e um gesto comum passa disso. Conferido: 400 px de arrasto em Mariana não
abrem buraco nenhum.

### 11.6 A maior camada do mapa não tinha janela

Apertar a janela não tirava o centro histórico de ~22 fps. A ablação apontou
o que a janela não alcançava: **`deslizamento` desenhava o município inteiro
mesmo numa tela de 3,6 km** — 386 KB de preenchimento translúcido em dez
passadas, a maior camada sem recorte. Na tela do centro, a janela cobre 7 km
de uma camada de 60 km.

Dar-lhe janela expôs dois defeitos reais, nenhum dos quais dá erro de
console:

**O `var` que içou a declaração e não o valor.** `FOLGA_DESLIZE` estava
declarado *depois* do array `CAMADAS`, então `janela:FOLGA_DESLIZE` guardou
`undefined` e a camada nunca se refazia: desenhou uma vez, no meio do voo da
câmera, com a janela num lugar qualquer, e ficou assim. `ruas` e `curvas`
escaparam por escreverem `janela:true`, um literal. As três constantes agora
moram antes de `CAMADAS`, com o aviso escrito ali.

**A janela que nunca era recortada de novo.** Uma camada visível desde a
vista do estado é recortada a primeira vez com a janela do estado inteiro —
e toda vista mais fechada cabe dentro dela. Aproximar nunca saía da janela,
então o município inteiro continuava desenhado para sempre: nenhum erro,
nenhum pixel errado, só o triplo do trabalho a cada quadro. Foi o teste que
me pegou — eu já tinha comemorado os fps, que só eram bons porque o
aquecimento da medição arrastava o bastante para sair da janela. `janelaValida`
agora também invalida por escala (aproximou 2×, recorta de novo).

Teste novo, conferido nos dois sentidos: verde com a correção, vermelho sem
(386 KB → 386 KB em vez de 386 → 125). E a garantia de que janelar não muda
o que se vê não é um argumento, é uma comparação de imagem: quatro vistas,
antes e depois de arrastar, **idênticas pixel a pixel** com e sem janela.

### 11.7 Onde ficou

| vista | publicado antes | agora |
|---|---|---|
| Minas / região / município | 60 / 60 / 58,6 fps | 60 / 60 / 58,6 fps |
| centro histórico | 25,2 fps | 24,2 |
| Antônio Pereira | 36,3 | **40,8** |
| Mariana | 19,4 | **22,5** |

Com a geometria 1,5× (ruas) e 2× (curvas) mais fina, duas das três vistas
pesadas ficaram mais rápidas do que estavam e a terceira empatou dentro do
ruído. O caminho desenhado caiu de ~2 145 KB para ~1 388 KB no pior caso, e
o `TETO_D` do teste foi **apertado** de 2 600 para 1 600 KB — um teto
afrouxado para caber na regressão não é teste, é decoração.

### 11.8 O que fica em aberto

O centro histórico e Mariana estavam em 25 e 19 fps **antes desta mudança** e
seguem em 24 e 22. Isso é anterior ao pedido do Wander e não se resolve com
janela: o custo restante são as camadas pequenas que não recortam, os ícones
e os rótulos do centro. Medi, não consertei, e digo aqui para não parecer
que o mapa está liso onde ele não está.

A saída conhecida, se um dia incomodar, é guardar duas resoluções de cada
camada e escolher pela escala — o que mapas de verdade chamam de níveis de
detalhe. Custa quase o dobro do arquivo e não cabia antes de terça.

## 12. "Faltou também colocar os nomes das cidades e distritos nos mapas"

Faltava mesmo. O mapa nomeava **quatro** lugares — Ouro Preto (sede),
Cachoeira do Campo, Antônio Pereira e Miguel Burnier — dos **25 distritos**
dos três municípios. E não era falta de dado: os 25 já estavam no arquivo,
com nome, município e ponto, carregados na página, usados pela HUD para
responder "que lugar é este". Só não eram desenhados.

A razão é banal e vale registrar: as camadas de nome eram quatro chamadas de
`rotulo()` escritas à mão. Quando o mapa cobria só Ouro Preto isso passava;
quando virou três municípios, a lista escrita à mão não acompanhou. Agora os
nomes saem da lista, e um distrito novo aparece sozinho.

### 12.1 O ponto do rótulo não é o centro do distrito

A primeira decisão foi onde pôr o nome. O dado traz dois candidatos, e a
diferença não é detalhe:

| campo | o que é | fora do próprio distrito |
|---|---|---|
| `centro` | centroide do território | **2 de 21** |
| `ponto` | ponto representativo da relação no OSM | **0 de 21** |

Num distrito côncavo o centroide cai fora dele. Medido, acontece em dois:
Furquim e **Santa Rita Durão — que é o distrito de Bento Rodrigues**, o nome
mais importante deste mapa. O rótulo vai no `ponto`, e o teste lê os dois do
disco e compara, para que a escolha não se perca numa geração futura.

Dito o que o `ponto` **não** é: em 21 dos 25 a relação do OSM é
`boundary=administrative`, então ele está dentro do distrito mas não é
necessariamente o largo da vila. Está escrito no código e aqui, porque é a
diferença entre "o nome marca o distrito" e "o nome marca a praça".

Aproveitando a troca, Miguel Burnier andou 8,8 km: o ponto escrito à mão
estava fora de qualquer referência do dado.

### 12.2 O nome que sumia quando a câmera chegava

O código já tinha este defeito descrito, em comentário, para Antônio
Pereira: *"Com `de:DISTRITO` o rótulo sumia exatamente quando a câmera
chegava em Antônio Pereira."* A mesma armadilha estava de pé para as sedes —
"Mariana (sede)" só existia entre 13 e 80 km, e **a tela de Mariana não
tinha nome nenhum**.

A regra agora é dita pelo que de fato acontece: o nome da sede para em
DISTRITO **só onde o mapa tem pontos de orientação**, porque ali quem nomeia
passa a ser a praça, a igreja, a escola. Hoje é só o centro de Ouro Preto
(ver `dados/pontos_cidade.py`); quando Mariana ganhar esses pontos, entra na
mesma lista. Nos outros, a sede vai até o zoom máximo.

O sufixo "(sede)" fica só nos três distritos cujo nome é igual ao do
município — é ali que "Mariana" pode querer dizer duas coisas. Nos outros 22
o nome não é ambíguo e o sufixo só atrapalha.

### 12.3 Quem some, some por colisão — não por escolha minha

Vinte e cinco nomes numa tela de município cabem porque `descolide` já
existia: cada rótulo declara um peso, os mais pesados entram primeiro e quem
encosta em alguém já aceito fica escondido. Os distritos entram com peso 92,
**acima da barragem (90)**, seguindo a regra que o próprio `descolide` já
escrevia: *"o nome do núcleo vem antes da barragem, que vem antes da praça,
que vem antes da igreja"*. Medido na tela do município: 27 rótulos visíveis,
17 deles distritos, nenhum repetido.

Repetido era um risco real: três nomes existem nas duas listas do projeto —
Antônio Pereira, Camargos e Catas Altas são distrito **e** localidade citada
nos PAEBM. Havia um pulo escrito à mão para um deles; agora a camada de
localidades compara com a lista de distritos, que não envelhece.

### 12.4 Um comentário que o dado não sustentava

A camada dos dois nomes vermelhos dizia: *"os dois pontos por onde a mancha
entra no município"*. Conferido contra a mancha publicada, **nenhum dos dois
pontos cai dentro de mancha nenhuma** — não é isso que eles são.

O que o dado sustenta é outra frase: são dois distritos cujo **território**
uma mancha alcança. E por esse critério são **oito**, não dois:

> Antônio Pereira, Engenheiro Correia, Miguel Burnier, Camargos, Cláudio
> Manuel, Furquim, Monsenhor Horta e **Santa Rita Durão**.

Também medido, e importa: **nenhuma sede de distrito está dentro de mancha
alguma**. A mancha alcança território, não o largo da vila — e as duas
frases são diferentes para quem mora lá.

O vermelho ficou nos dois que já estavam. Não inventei os outros seis nem
apaguei estes: pintar oito nomes de vermelho é promover risco inferido a
alerta, e essa é uma decisão do Wander, não minha. Está anotada no código,
no lugar onde quem mexer vai ler.

### 12.5 Custo

Nenhum. O pacote da HUD cresceu 0,7 KB (79,3 → 80,0 KB) para levar os 25
pontos de rótulo; a primeira carga continua em 48,5 KB. Os 25 rótulos a mais
não mexeram no quadro: centro 24,2 → 24,9 fps, Antônio Pereira 40,8 → 39,3,
Mariana 22,5 → 22,6 — tudo dentro do ruído da medição.

---

## 13. O borrão que sobrou, e que não era do vetor

> *"ainda ao dar zoom perde qualidade"*

A queixa veio com um recorte borrado. A seção 11 tinha acabado de provar
que o vetor aguenta o zoom máximo, então a primeira coisa foi conferir se
aquilo contradizia a medição. Não contradizia: um render nativo no zoom
máximo sai nítido. **O borrão não estava no vetor.**

### A escada que eu acusei errado

No recorte havia uma linha em degraus de ângulo reto, e a hipótese óbvia
era a divisa do município: ela vem do IBGE com 4 casas decimais (11 m, que
no zoom máximo são 33 px) e uma escada de 33 px é exatamente o que se vê.
Uma busca ao vivo na API confirmou a resolução — `qualidade=maxima`
devolve `{2: 16, 3: 136, 4: 1592}` casas decimais, nenhum valor com cinco.

Só que esconder a camada do piloto **não apagou a escada**. Um acerto de
pixel na faixa disse de quem ela era: `ruas / var(--via-pe)` — um caminho
do OpenStreetMap, gravado com 5 casas. A escada é a forma real do traçado:
caminho de mina e cerca de divisa viram ângulo reto no mundo também.

Fica a lição barata: a hipótese tinha número, fonte e aritmética a favor, e
ainda assim era de outro objeto. Dois minutos de `elementsFromPoint` valem
mais que uma página de raciocínio correto sobre a coisa errada.

### O que era

A imagem de sombreado. A conta cabe numa linha:

```
caixa:  0,86° de longitude a 20,3° S  =  89,8 km
imagem: 1 360 px                      =  66 m por pixel
```

E `RELEVO_MIN = 8` deixava essa imagem ligada até a tela ter 8 km de
largura — onde a tela anda a 9,5 m por pixel e **cada pixel da imagem vira
um borrão de 7 px**. Névoa por cima do mapa inteiro.

O mais constrangedor: o comentário das curvas de nível, escrito meses
antes, já tinha previsto isto palavra por palavra —

> *"O sombreado morre quando a tela fica estreita: o dado tem 30 m de passo
> e, numa tela de 3,6 km, um pixel de origem cobre 1% da largura — o
> resultado é borrão, e borrão sobre o mapa faz o mapa inteiro parecer
> desfocado."*

A curva de nível existe exatamente para assumir esse turno. Só que o
limiar do sombreado (8 km) não era o limiar da curva (13 km), e na faixa
entre os dois os dois desenhavam juntos, com a imagem já esticada 5 a 7
vezes. O desenho estava certo no papel e errado numa constante.

### Metade da resolução estava sendo jogada fora

Olhando o gerador, `SAIDA_L = 1360` tinha por cima o comentário:

> *"a saída acompanha para o passo em metros por pixel continuar perto dos
> 30 m que a fonte resolve"*

Não continuava: 89 800 / 1 360 = 66 m, o dobro. As tiles baixadas são z=12,
que nesta latitude dão 33 m por pixel, e a gravação reduzia pela metade. O
`MULT_CURVA = 2` ao lado já usava 33 m para a grade das curvas — a imagem
estava uma oitava atrás do vetor que a acompanha.

Duas mudanças, nenhuma delas um palpite:

| | antes | depois | por quê |
|---|---|---|---|
| `SAIDA_L` | 1 360 (66 m/px) | 2 720 (33 m/px) | é o passo que a fonte resolve; SRTM é 1 arco-segundo (~30 m) e pedir mais seria interpolação |
| `RELEVO_MIN` | 8 km | `DISTRITO` (13 km) | é onde a curva de nível assume; agora a troca de turno é exata, sem faixa de sobreposição |

Medido na tela, 1 px da imagem em px de tela:

| vista | antes (66 m) | depois (33 m) |
|---|---|---|
| 20 km | 3,0 px | 1,5 px |
| 15 km | 4,0 px | 2,0 px |
| 13,5 km | 4,4 px | 2,2 px |
| 10 km | 6,0 px | *apagado — a curva assume* |

**Custo:** o PNG foi de 459 KB para 1 352 KB, e o pacote `relevo.js` de 614
para 1 805 KB. A primeira carga **não mudou** (47,9 KB): o relevo é pacote
preguiçoso. O total do artefato foi de 3,0 para 3,9 MB.

**Teto honesto:** 33 m por pixel é o fim da linha. A fonte é SRTM, de 30 m.
Qualquer número melhor que isso seria encosta inventada, e o mapa já tem um
jeito melhor de contar relevo de perto — a curva de nível, que é vetor e
não tem resolução.

---

## 14. Itabirito, que ficou meses pintado de verde

Caçando o borrão, uma camada chamou atenção por estar no lugar errado. O
destaque verde dos "três municípios do piloto" desenhava um polígono a
**oeste** de Ouro Preto — longitude −43,976..−43,615. Catas Altas fica ao
**norte**, em −43,514..−43,314.

`dados/malhas_ibge.py` ainda pedia `3131901` — Itabirito. Itabirito foi o
terceiro município do piloto enquanto o critério era a ZAS das Forquilhas.
Quando o piloto passou a ser Catas Altas, `ruas.py`, `anm_boletins.py`, as
fichas, a HUD e o painel seguiram. Este arquivo não.

Por que não quebrou nada: a API do IBGE devolve `200` e um polígono válido
para qualquer código de município que exista. O arquivo tem 38 KB nos dois
casos. O mapa abre, o teste de bytes passa, a cor é a mesma. **O erro só
existia como posição**, e nenhum teste perguntava onde o polígono estava.

O código certo é `3115359`. Cuidado com `3115409`: é **Catas Altas da
Noruega**, outro município, a 100 km dali — a mesma armadilha que o
cabeçalho do arquivo já documentava para Itabirito e Ipatinga.

Itabirito continua no projeto, em `municipios-atingidos.json`: ele está na
mancha das Forquilhas. Estar na mancha e ser município do piloto são coisas
diferentes, e aquela lista é a segunda.

O teste novo (`testa_lugares.js` seção 7) pergunta duas coisas que se
cobrem:

- **a lista** sai das mesmas chaves que as fichas, então um município
  trocado na malha fica vermelho mesmo que o rótulo combine com o polígono;
- **a posição** é conferida contra a sede publicada em `contornos.json`,
  então um polígono trocado fica vermelho mesmo que o nome esteja certo.

Vermelho com o dado antigo (`malha: Itabirito, Mariana, Ouro Preto ·
fichas: Catas Altas, Mariana, Ouro Preto`), verde com o novo.

---

## 15. "Vc não corrigiu o problema de dar muito zoom e tudo perder a qualidade"

A seção 13 tinha consertado um borrão real — o sombreado em 66 m/px esticado
sobre o mapa inteiro — e mesmo assim a queixa voltou igual. Então o defeito
era outro, e a lição é a mesma das duas acusações falsas da seção 11:
**medir o que a pessoa vê**, não o que o documento contém.

### 15.1 A medição: contar o que sobra na tela

O instrumento foi a roda do mouse de verdade (`page.mouse.wheel`) sobre o
palco, descendo de Minas até o fundo do zoom, e em cada parada a contagem do
que ficava **dentro** da área do mapa — texto e forma, pela caixa de cada
elemento, não pelo que o documento declara.

Palco de 911 px, vista de Ouro Preto:

| tela | m por pixel | rótulos na tela | formas na tela |
|---|---|---|---|
| 3,00 km | 3,29 | 14 | 42 |
| 0,95 km | 1,04 | 7 | 25 |
| 0,44 km | 0,48 | 1 | 11 |
| 0,31 km | 0,34 | **0** | **11** |

As duas últimas linhas são a resposta. **Do meio quilômetro até o fundo do
zoom o mapa não ganha uma forma sequer: 11 e 11.** O último terço da roda
amplia os mesmos quatro fios, e o nome da cidade já tinha saído da tela.

Não era borrão. Era **vazio**: quem girava até o fim recebia uma folha em
branco com os painéis cheios em volta e nada no meio. Chamar isso de "perder
a qualidade" está certo — o mapa perde justamente a qualidade de ser mapa.

### 15.2 A causa: o limite estava escrito na unidade errada

```js
var ZOOM_MAX = 4000;                        // múltiplo do quadro de Minas
nw >= vbBase.w / ZOOM_MAX
```

O fundo do zoom era **4 000 vezes Minas Gerais**. Duas coisas erradas nisso:

1. **Minas Gerais não tem nada a ver com o que o nosso dado resolve.** O
   número foi escolhido para caber uma rota de fuga na tela, e virou uma
   promessa sobre precisão que ninguém conferiu.
2. **Dava 306 m em qualquer aparelho** — 0,34 m por pixel num monitor e
   0,78 num celular. A mesma trava, dois níveis de mentira diferentes.

### 15.3 O conserto: metro por pixel

```js
var M_POR_PX_MIN = 1;     // um metro de chão por pixel de tela
var M_POR_GRAU = 111320;

function larguraMinVB(){
  var r = svg.getBoundingClientRect();
  if(!r.width || !r.height || !vbAtual || !vbAtual.w || !vbAtual.h) return 0;
  var px = Math.min(r.width, r.height * vbAtual.w / vbAtual.h);
  return M_POR_PX_MIN * px / M_POR_GRAU;
}
```

Um metro por pixel porque é onde o pixel de tela já é mais fino que tudo que
está desenhado:

| o que é desenhado | o que a fonte acerta |
|---|---|
| rua (OSM) | alguns metros |
| curva de nível | grade de 33 m |
| coordenada gravada | 1,1 m (`CASAS = 5`) |

Abaixo de 1 m/px não há o que revelar — há o que inventar. É o mesmo
argumento do `SAIDA_L` da seção 13, aplicado ao vetor em vez da imagem.

`Math.min(r.width, r.height * vbAtual.w / vbAtual.h)` existe por causa do
`preserveAspectRatio="xMidYMid meet"`: o viewBox é encaixado inteiro e sobra
margem num dos eixos, então a largura dele nem sempre ocupa a largura do
palco. Como o zoom multiplica `w` e `h` pelo mesmo fator, essa proporção não
muda e o piso sai de uma conta só, sem recursão.

### 15.4 O que mudou na prática

| palco | fundo do zoom antes | agora |
|---|---|---|
| monitor, 911 px | 306 m (0,34 m/px) | 909 m (1,00 m/px) |
| celular, 390 px | 306 m (0,78 m/px) | 390 m (1,00 m/px) |

O monitor perde profundidade que não mostrava nada; o celular perde quase
nada. Os dois continuam mostrando um ponto de encontro e a rua dele — e
nenhum dos dois promete mais precisão do que o dado tem.

### 15.5 O teste não guarda o número

Como na seção 11, a checagem pergunta à **página** qual é o fundo do zoom
(`SV.nav.larguraMinVB()`, `SV.nav.M_POR_PX_MIN`) em vez de repetir uma
constante. A seção [4] afirma a grandeza certa — *um pixel vale um metro no
fundo do zoom* — e não uma largura de tela, que era exatamente o erro
original. A seção [17], que cruza a tolerância da geometria com a tela mais
fechada, passou a ler o piso da mesma função: baixar `M_POR_PX_MIN` sem
reapertar a simplificação das curvas fica vermelho na hora.

### 15.6 O que continua mole, e não é conserto deste tipo

Entre 25 km e 13 km de tela o sombreado é ampliado até 2,2× — a grade tem
33 m e a tela chega a 15 m por pixel. Isso é o limite da fonte (SRTM, um
arco-segundo), não um parâmetro mal escolhido: abaixo de 13 km a curva de
nível assume e o sombreado some. Ampliar menos exigiria entregar o turno à
curva mais cedo, e a curva de 50 em 50 m numa tela de 20 km vira malha
fechada por cima das camadas de risco. Fica registrado, não consertado.

---

## 16. "Olha como fica com zoom" — a base abaixo do limite de visibilidade

A seção 15 tinha consertado o fundo do zoom: a roda parava onde o dado
acabava, em vez de ampliar folha em branco. A foto seguinte do Wander mostrou
outra coisa na mesma vista — o mapa **não** estava vazio. Estava **lavado**:
dezenas de ruas desenhadas em cinza quase branco, um fio de espessura cada.

### 16.1 Por que a rua some no papel

A rua é desenhada em duas passadas: um contorno `--via-borda` e por cima um
**miolo branco**. É o recorte de qualquer atlas, e funciona porque há fundo
tingido para recortar. Só que:

```js
{id:"ruas",   ..., de:0,          ate:DISTRITO}    // 13 km para baixo
{id:"relevo", ..., de:RELEVO_MIN, ate:ESTADO}      // 13 km para cima
```

**Rua e sombreado nunca dividem a tela.** A base está sempre sobre o papel
claro do piloto — `--surface-2` a 30% sobre `--surface`, que dá `#F8FBF9`.
Miolo branco sobre papel branco é nada, e sobra 1,45 px de fio cinza
clarinho de cada lado.

A própria legenda já tinha percebido metade disso, meses antes:

> *Amostra cinza, não branca: a rua no mapa é miolo branco com fio cinza em
> volta, e miolo branco sobre legenda branca é nada.*

O conserto foi aplicado à legenda e não ao mapa, onde o mesmo acontecia.

### 16.2 A medição

Vista de Antônio Pereira, contraste do traço mais escuro da base contra o
papel, pelo cálculo da WCAG:

| tela | fundo | traço mais escuro | razão |
|---|---|---|---|
| 21,3 km | #CED7C1 (sombreado) | #95A79F | 1,70 |
| 12,0 km | #F8FBF9 (papel) | #A0B1A9 | 2,15 |
| 6,7 km | #F8FBF9 | #9DAFA7 | 2,21 |
| 2,1 km | #F8FBF9 | #B5C2BB | **1,77** |

O mínimo da WCAG para um gráfico que precisa ser visto é **3:1**. E repare na
direção: **piorava ao aproximar**. As vias grossas saem da janela e sobram as
trilhas (`--via-pe`), que são a cor mais clara de todas. Quanto mais perto,
menos se via — exatamente a queixa, e exatamente o contrário do esperado.

### 16.3 Por que estava claro assim, e por que isso não estava errado

O comentário da paleta explica, e continua valendo:

> *Toda a base recuou um tom depois que o mapa foi visto numa tela que não a
> minha: curva, rua e ladeira estavam com o mesmo peso dos setores de risco,
> e a tela virou um emaranhado em que não se identificava nada.*

A decisão estava certa **quando há risco na tela**. Na foto do Wander não
havia: nenhum setor de deslizamento cruzava aquele pedaço de Antônio Pereira.
A base era tudo que existia, e estava abaixo do limite de ser vista.

### 16.4 O conserto: subir até passar do piso, e parar aí

| variável | antes | depois | contra o papel |
|---|---|---|---|
| `--via-borda` | #C3CEC7 | **#71857A** | 1,55 → 3,78 |
| `--via-pe` | #AFBCB4 | **#64796E** | 1,89 → 4,48 |
| `--cota` | #DCD0BC | **#AA8F66** | 1,46 → 2,95 |

Medido na tela depois da troca: 1,77 → **3,25** a 2,1 km, 2,21 → **3,28** a
6,7 km, e parou de piorar ao aproximar.

Duas escolhas que não são arbitrárias:

- **`--via-pe` vai um tom mais escura que `--via-borda`.** A ladeira é
  tracejada de 1,5 px e sem contorno: perde mais na suavização que um fio
  cheio, e precisa de mais folga nominal para chegar ao mesmo lugar na tela.
- **A curva de nível fica de propósito abaixo de 3.** Ela é textura do
  terreno, não o que se lê para achar o caminho. Quem tem de passar do piso é
  a rua, que é por onde se anda. O vermelho do risco está em 4,33 e o verde
  em 4,20: a base subiu e continua embaixo.

### 16.5 O teste não guarda cor nenhuma

`testa_zoom.js` seção [18] lê as variáveis da página, **compõe o papel** a
partir das mesmas duas cores e da mesma `fill-opacity` que a camada `piloto`
declara no DOM, e cruza as duas. Não há `#F8FBF9` escrito no teste: se a
opacidade do piloto mudar, o papel muda e a conta acompanha. Clarear a base
de novo fica vermelho na hora.

---

## 17. "Dei Ctrl+Shift+R e não arrumou. Zoom deixa embaçado, deveria ser vetorizado né"

A frase tem três informações e as três importam:

1. **embaçado** — não é vazio (§15) nem lavado (§16). É borrado.
2. **o recarregamento forçado não mudou nada** — então não é cache.
3. **"deveria ser vetorizado"** — e deveria mesmo. O mapa é SVG; zoom é
   troca de `viewBox`, e `viewBox` redesenha o vetor. Nunca borra.

Se o zoom do mapa não borra e a pessoa vê borrado, **quem está ampliando não
é o mapa**.

### 17.1 A pinça escapava por cima dos painéis

O gesto de pinça — dois dedos no trackpad, dois dedos na tela — chega ao
navegador como **roda com `ctrl`**. O ouvinte de roda morava no `<svg>`:

```js
svg.addEventListener("wheel", function(ev){ ev.preventDefault(); ... });
```

Em cima do mapa, barrado: vira zoom de `viewBox`, sai vetor. Mas o seletor de
camadas, a legenda, a HUD e o bloco da previsão são `<div>` **por cima** do
SVG, e ali o evento nunca chega ao ouvinte.

Medido em 8/12/2026, pondo o ponteiro em cada pedaço e lendo
`defaultPrevented` na bolha:

| ponteiro sobre | barrado pelo mapa |
|---|---|
| o mapa (`path`) | sim |
| rótulo do seletor de camadas (`LABEL`) | **não → o navegador amplia** |

### 17.2 Por que o Ctrl+Shift+R não desfaz

Quando o navegador amplia por pinça, ele não redesenha nada: **estica o
quadro já composto**. É ampliação de bitmap, e por isso borra tudo de uma
vez, texto dos painéis incluído.

E a ampliação por pinça **sobrevive ao recarregamento**. `Ctrl+Shift+R` baixa
o arquivo novo e mantém a lupa. Foi exatamente isso que fez uma correção já
publicada passar por não ter chegado: o arquivo no ar era o certo — conferido
byte a byte contra o repositório — e a tela continuava borrada.

### 17.3 O conserto, e o que de propósito não se conserta

O palco inteiro passa a barrar a pinça e entregá-la ao mapa:

```js
palco.addEventListener("wheel", function(ev){
  if(!ev.ctrlKey || !vbAtual) return;      // roda comum: deixa rolar
  if(svg.contains(ev.target)) return;      // já tratado pelo ouvinte do SVG
  ev.preventDefault();
  ...
}, {passive:false});
```

Três coisas ficam **intocadas**, e cada uma por um motivo:

- **Roda sem `ctrl` nos painéis** continua rolando. Engolir a roda ali
  quebraria a leitura de um painel que não cabe na tela.
- **Zoom de navegador por `Ctrl` + `+`** continua funcionando. Aquele
  redesenha o vetor e sai nítido — não é defeito, é acessibilidade.
- **Pinça na tela do celular** continua ampliando a página. Bloquear isso
  seria trocar um incômodo por uma barreira para quem enxerga pouco.

### 17.4 O aviso, porque o silêncio ensina a conclusão errada

Como a pinça de toque segue permitida, o estado borrado continua possível —
e sem explicação a pessoa conclui que o mapa é de baixa qualidade e tenta
consertar recarregando, que é justamente o que não resolve.

Então, enquanto `visualViewport.scale > 1,05`, o palco mostra uma linha:

> A página está ampliada pelo navegador (1,5×), e por isso o mapa fica
> embaçado: quem amplia é o navegador, esticando o desenho pronto. Junte os
> dedos para voltar ao normal e aproxime pelo próprio mapa — com a roda, ou
> nos botões + e −.

Não bloqueia, não insiste, some sozinho quando a escala volta a 1.

### 17.5 A lição, que é a terceira igual

Três rodadas, três causas diferentes, e nas três a palavra do Wander estava
certa e o meu primeiro palpite estava errado:

| o que ele disse | o que eu achei | o que era |
|---|---|---|
| "perde a qualidade no zoom" | borrão do vetor | sombreado a 66 m/px (§13) |
| "não corrigiu" | nada, já estava certo | folha em branco no fundo do zoom (§15) |
| "olha como fica" | vazio de novo | base a 1,77:1, invisível (§16) |
| "embaçado, dei Ctrl+Shift+R" | cache | pinça escapando para o navegador (§17) |

E a quarta linha tem uma lição a mais: **"não arrumou" também é um dado
medível.** Buscar o arquivo que o servidor está servindo e comparar com o
repositório custou um comando e eliminou de vez a hipótese de cache — o que
obrigou a procurar a causa certa em vez de pedir outro recarregamento.

---

## 18. "Mesmo apertando no + ainda embaça" — era o relevo, e eu tinha anotado isso como "não consertado"

Esta frase fecha a investigação, porque elimina tudo o que estava fora da
página. O botão **+** chama `zoomEm(1/1.6, centro())`, que só troca o
`viewBox`. Não há navegador ampliando, não há lupa de sistema, não há cache.
Se o **+** embaça, a causa está no desenho.

E no desenho só existe **uma** coisa que pode embaçar:

```js
// o mapa inteiro, procurando imagens:
grep 'el("image"' site/mapa.html   →   1 ocorrência
```

O sombreado de relevo. Todo o resto — rua, curva, mancha, rótulo, marcador —
é vetor, e vetor redesenhado sai nítido em qualquer escala.

### 18.1 A medição que eu devia ter feito na §15

Quantos pixels de tela vale um pixel da imagem, descendo o zoom:

| tela | ampliação | |
|---|---|---|
| 56,8 km | 0,53× | nítida (reduzida) |
| 38,7 km | 0,78× | nítida |
| 31,9 km | 0,95× | **o ponto 1:1** |
| 26,4 km | 1,15× | esticada |
| 21,8 km | 1,39× | esticada |
| 14,8 km | 2,04× | esticada |
| 12,2 km | — | desligava aqui |

A faixa de **32 a 13 km** inteira — que é a vista "a cidade", a mais usada —
mostrava uma foto esticada. Numa tela de alta densidade tudo dobra: **4× aos
15 km**.

Na §15.6 eu escrevi isto como *"fica registrado, não consertado"*, com o
argumento de que é o limite do SRTM. O limite do SRTM é real, e a conclusão
estava errada mesmo assim: **não poder deixar a imagem mais nítida não é
razão para mostrá-la esticada.** A saída não era melhorar a imagem — era
parar de desenhá-la onde ela já não tem o que mostrar.

E eu tinha descartado essa saída **sem testar**, supondo que curva de nível
numa tela de 20 km viraria esteira. Testada: 2 451 curvas na janela, 61,3
fps, e legível. A 69 km: 6 294 curvas, 61,3 fps.

### 18.2 O limiar sai da imagem, não de um número

Era `RELEVO_MIN = DISTRITO`. Antes disso era 8. Duas vezes errado, sempre
pela mesma razão: era um **número** onde devia ser uma **relação**.

```js
function trocaRelevoKm(){
  var r = C.relevo;
  if(!r || !r.caixa || !r.px || !r.px[0]) return RELEVO_MIN;
  var t = svg.getBoundingClientRect();
  if(!t.width) return RELEVO_MIN;
  var larguraM = (px(r.caixa.lon1) - px(r.caixa.lon0)) * 111320;
  var mPorPxImagem = larguraM / r.px[0];
  return mPorPxImagem * t.width * (window.devicePixelRatio || 1) / 1000;
}
```

A regra: **a imagem é desenhada enquanto um pixel de tela cobrir pelo menos
tanto chão quanto um pixel dela.** `relevo.json` já publicava
`px: [2720, 2277]`; a caixa dá os metros. Nada escrito à mão.

`ajustaTrocaRelevo()` escreve o mesmo número nos dois limiares — `relevo.de`
e `curvas.ate` — de modo que a troca é exata: nunca os dois na tela, nunca
nenhum. Roda no topo de `atualiza()`, a cada giro da roda, o que faz o
limiar acompanhar de graça o redimensionamento da janela e a troca de
monitor, sem um ouvinte sequer.

### 18.3 Duas propriedades que valem o conserto

- **O limiar acompanha o aparelho.** Palco de 911 px em densidade 1: troca
  aos 30 km. O mesmo palco em densidade 2: aos 60 km — que é onde a imagem
  de fato começa a ser esticada ali. Um número fixo não teria como acertar
  os dois.
- **No ponto de troca, um pixel de tela vale sempre 33 m**, em qualquer
  monitor. Então a curva de 50 em 50 m entra sempre com o mesmo espaçamento
  em pixel, e nunca vira esteira. É por isso que não existe teto: a regra se
  normaliza sozinha.

### 18.4 O que se perde, dito na cara

Na faixa de 32 a 13 km some a **cor por altitude**. É uma perda real: a cor
dá o relevo num relance, e a curva exige leitura. Fica aceitável porque a
HUD continua dizendo, em texto, a faixa de altitude da tela ("nesta tela o
chão vai de 1.050 m a 1.230 m") — e porque a alternativa era mostrar essa
cor **borrada**, que é informação que parece informação e não é.

### 18.5 O teste não guarda limiar

`testa_zoom.js` seção [20] desce o zoom e, em cada parada, mede quantos
pixels **físicos** de tela um pixel da imagem ocupa, lendo `px` do próprio
dado. Duas afirmações:

- se a imagem está na tela, ela **não está esticada** (≤ 1,05×);
- **um dos dois** desenha o terreno, nunca os dois e nunca nenhum.

Nenhum número de limiar aparece no teste. Mudar a resolução da imagem em
`relevo.py` move o limiar e o teste continua valendo.

### 18.6 O caminho até aqui, que é o assunto

| o que ele disse | o que eu achei | o que era |
|---|---|---|
| "perde a qualidade no zoom" | borrão do vetor | sombreado a 66 m/px (§13) |
| "não corrigiu" | já estava certo | folha em branco no fundo do zoom (§15) |
| "olha como fica" | vazio de novo | base a 1,77:1, invisível (§16) |
| "embaçado, dei Ctrl+Shift+R" | cache | pinça escapando (§17) — real, mas não era |
| "mesmo no + ainda embaça" | lupa do sistema | **o relevo esticado (§18)** |

Cinco rodadas. Nas cinco a frase dele estava certa e o meu primeiro palpite
estava errado. E a causa final estava **escrita por mim**, na seção 15.6,
classificada como aceitável — o que é a forma mais cara de errar: não é não
ter visto, é ter visto e arquivado.

O que teria encurtado isto: a pergunta *"o botão **+** também embaça?"* separa
num passo tudo que é externo à página de tudo que é desenho. Foi a primeira
coisa que o Wander respondeu sem eu perguntar, e a última que eu testei.
