# 38 — O mapa legível: base de orientação, relevo e a mancha como opção

> Pedido de 07/12, relido item por item. Apresentação é **amanhã à tarde**,
> 08/12. Este documento é plano e corte: o que entra, o que fica, e o que
> não dá — com o motivo, não com desculpa.

---

## 1. O que foi pedido, item por item

| # | Pedido (palavras do Wander) | Situação | Veredito |
|---|---|---|---|
| 1 | "mapa de fácil visibilidade assim como google maps e waze" | o mapa hoje é polígono sobre polígono, sem base de orientação | **entra** |
| 2 | "conforme a pessoa dê zoom mostra as áreas dos menores riscos" | já funciona (doc 36, seção 4) | **mantém** |
| 3 | "que fique claro onde tem barragem" | hoje o marcador some debaixo da mancha | **entra** |
| 4 | "não precisa mostrar o rastro da lama, tem q ser opção extra, não pode estragar a visibilidade" | hoje a mancha nasce ligada e domina a tela | **entra, primeiro** |
| 5 | "mapa mais detalhado usando google earth, as regiões, as altitudes" | ver seção 2 — parte dá, parte não | **entra em parte** |
| 6 | "categorias de todos os riscos, exatamente os locais onde acontece" | 32 dos 43 têm local; 11 não têm **na fonte** | **entra com a verdade junto** |
| 7 | "locais exatos das barragens" | as 9 coordenadas já são do SIGBM/ANM | **mantém e destaca** |
| 8 | "tudo junto da ficha, que é a primeira impressão" | a ficha já é a porta de entrada | **mantém, reforça** |
| 9 | "mostre a cidade, igrejas, UFOP, para a pessoa se localizar" | não existe nada disso no mapa hoje | **entra** |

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

### 2.2 Ruas: o poço secou, sobrou o balde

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
| 8 | rótulos sem colisão (hoje "São Gonçalo" e "Engenheiro Corrêa" se cruzam) |
| 9 | ícone próprio por tipo de ponto |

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
