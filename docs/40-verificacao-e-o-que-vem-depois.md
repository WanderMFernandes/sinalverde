# 40 · Verificação do app, e o que dá para fazer além do mapa e da ficha

Feito em 8/12/2026, a pedido do Wander. Tudo o que está escrito como
"medido" foi medido hoje, no código que está no ar.

---

## Parte 1 · O que está sólido

Quatro combinações de página e tamanho, com o navegador reportando erro:

| página | tamanho | erros de console | rolagem horizontal | `lang` |
|---|---|---|---|---|
| ficha | 1280×860 | nenhum | não | pt-BR |
| ficha | 390×844 | nenhum | não | pt-BR |
| mapa | 1280×860 | nenhum | não | pt-BR |
| mapa | 390×844 | nenhum | não | pt-BR |

**Desempenho: 61,3 fps em todas as sete vistas**, em celular de 390×844 com
densidade 3 — o pior caso realista.

| vista | tela | nós desenhados | fps |
|---|---|---|---|
| minas | 1 224,8 km | 10 | 61,3 |
| regiao | 94,1 km | 26 | 61,3 |
| cidade | 68,8 km | 129 | 61,3 |
| centro | 3,6 km | 351 | 61,3 |
| antonio | 6,7 km | 342 | 61,3 |
| mariana | 5,5 km | 342 | 61,3 |
| catasaltas | 11,8 km | 342 | 61,3 |

A nota antiga de "22–25 fps em centro e Mariana" está **vencida** — a janela
por camada e o `<path>` único resolveram.

Também medido: zero alvos de toque menores que 24 px; zero `<img>` sem
`alt`; o arquivo de pendrive abre com **zero requisições de rede**; e o
conteúdo das fichas é mais fundo do que o doc 39 registrava.

| ficha | blocos na tela | palavras |
|---|---|---|
| Ouro Preto | 44 | 809 |
| Catas Altas | 39 | 641 |
| Antônio Pereira | 40 | 608 |
| Santa Rita Durão | 38 | 589 |
| Mariana | 25 | 437 |
| Passagem de Mariana | 25 | 431 |
| Morro D'Água Quente | 25 | 428 |

O doc 39 §2.3 dizia "só Ouro Preto tem ficha de verdade". **Isso envelheceu:**
as fichas calculadas entregam de 428 a 641 palavras. Fica corrigido aqui.

---

## Parte 2 · O que está errado, por ordem de gravidade

### 2.1 · CONSERTADO HOJE — três fichas apontavam a saída errada

O link "ver **este** lugar no mapa" levava para outro lugar em três das
24 fichas. Medido contra o ponto publicado em `contornos.json`, que é a
mesma fonte que o mapa usa para nomear o distrito:

| ficha | levava para | erro |
|---|---|---|
| Passagem de Mariana | `centro` | 3,6 km fora |
| Santa Rita Durão | `antonio` | **7,2 km fora, e noutro município** |
| Camargos | `mariana` | 9,0 km fora |

Os três são distritos de **Mariana**, e nenhum cabe no quadro da sede de
Mariana (5,5 km). Nenhum quadro estreito os contém. Eram exceções escritas à
mão a uma regra geral que estava certa — a mesma regra que já manda os
outros 22 distritos para um quadro amplo que de fato os contém. As exceções
saíram e nada tomou o lugar delas.

**Por que isto é o item mais grave da lista:** numa ficha que mostra rota de
fuga e ponto de encontro, pousar noutro lugar não é imprecisão de
enquadramento — é apontar a saída errada.

É a terceira vez que esta falha aparece (Catas Altas em dezembro, e agora
três). O teste escrito para a primeira (`testa_lugares` [8]) não pegou estas
porque testava **os botões de vista**, não o link da ficha. Agora há a seção
[10], que faz o percurso do usuário: abre a ficha, lê o `href` que está na
tela, voa para onde ele manda e pergunta se o lugar prometido está na tela.
Conferido vermelho com o dado antigo (`Santa Rita Durão -> "antonio" (7.2 km
fora)`) e verde com o novo.

### 2.2 · No celular, 6 dos 8 botões de vista ficam fora da tela

Medido em 390 px: o painel tem 390 px, o conteúdo tem **1 081 px**, e o
`overflow-x: auto` rola sem nenhum sinal visual de que há mais coisa.

Ficam fora sem rolar: *Ouro Preto · Centro histórico · Antônio Pereira ·
Mariana · Catas Altas · O que o morador acha* — ou seja, **os seis mais
úteis**. Sobram na tela os dois mais amplos.

Não é defeito de correção, é de descoberta: no aparelho que a maior parte
das pessoas vai usar, quase todo o mapa fica atrás de um gesto que ninguém
indica. Conserto possível: quebrar em duas linhas, ou pôr um degradê na
borda direita, ou ordenar do mais usado para o menos.

### 2.3 · O mapa não tem `<h1>`, e o SVG não tem nome acessível

`mapa.html` tem **zero** `<h1>`, e o `<svg id="mapa">` não tem `aria-label`
nem `<title>`. Para quem usa leitor de tela, a página inteira é um gráfico
sem nome. A ficha tem seis SVGs na mesma situação — e são justamente os seis
símbolos da primeira tela, que são a primeira impressão da ficha.

Nada disso aparece para quem enxerga, e por isso passou. É barato de
consertar e é o tipo de coisa que um avaliador institucional olha.

### 2.4 · Mariana é a ficha mais magra dos três municípios

437 palavras — menos que o distrito Santa Rita Durão (589). A sede do
município onde Fundão rompeu é a ficha com menos texto escrito. Não é
defeito técnico; é lacuna de conteúdo, e é a mais visível das três.

### 2.5 · A previsão vence amanhã às 10h UTC

Capturada em 7/12 às 22h02, validade de 36 h. Passou disso, o bloco **some**
da ficha — que é o comportamento projetado (previsão velha é pior que
nenhuma), mas é bom saber antes de abrir numa sala.

---

## Parte 3 · O que dá para fazer além do mapa e da ficha

O critério usado para ordenar: **impacto por esforço, com o dado que já
existe**. Nada aqui depende de coletar fonte nova, salvo onde está dito.

### 3.1 · A folha de parede — uma página A4 por distrito, para imprimir

A coisa de maior alcance e menor custo da lista. Uma página, para pregar na
escola, na igreja, na pousada, no posto de saúde:

- onde fica a sirene e o que ela significa;
- o ponto de encontro, com o endereço que o PAEBM escreveu;
- o desenho da rota, em preto e branco, que sobrevive a fotocópia;
- quanto se sobe até lá;
- três linhas do que fazer.

**Por que vem primeiro:** alcança quem não tem celular, quem está sem
bateria e quem está sem sinal — que é exatamente a situação de uma
emergência. E todo o dado já está no projeto; é um alvo de renderização
novo, não um dado novo.

### 3.2 · "Ouvi a sirene. E agora?" — uma tela só, três passos

O mapa é para **planejar**; a ficha é para **entender**. Falta a tela do
**minuto**: letras grandes, sem mapa, sem rolagem, funcionando offline.

> Você está na zona de autossalvamento? → **Suba agora para [ponto], [N] m
> acima** → Não pegue o carro. Não volte para buscar nada.

O dado existe (ZAS, rota, ponto de encontro, cota). O que falta é a decisão
de desenho: uma tela que não tenta ensinar nada, só manda.

### 3.3 · Perfil de subida até o ponto de encontro

Temos o modelo de elevação. Numa ruptura de barragem o número que decide é
**quanto você sobe e em quantos metros de caminhada** — e isso não está
publicado em lugar nenhum, nem no PAEBM. Dá para calcular do dado que já
está no repositório, e vira tanto um gráfico na ficha quanto uma linha na
folha de parede ("são 320 m de caminho e 40 m de subida").

### 3.4 · Placa com QR no ponto de encontro

Um gerador de placa: QR que abre o mapa já centrado naquele ponto, com o
nome do lugar e a rota acesa. Custa pouco e faz o projeto existir **na rua**,
não só na tela — que é o argumento mais forte numa conversa com prefeitura
ou Defesa Civil.

### 3.5 · O pacote de dado aberto

O ativo real do projeto não é o desenho: é a **normalização**. Hoje há 33
arquivos em `dados/mapa/` que juntam ANM, IBGE, OSM, INMET, INPE e PAEBM em
chaves que conversam entre si. Publicar isso como um pacote documentado —
GeoJSON com dicionário de campos e procedência por campo — transforma o
projeto de *página* em *infraestrutura*: a Defesa Civil, o pessoal da UFOP e
qualquer outro app passam a construir em cima.

### 3.6 · O painel de cobertura vira painel de cobrança

Já existe um painel que diz o que o projeto cobre. O passo seguinte é dizer
o que **o poder público** não cobre, com fonte e data:

- quais barragens estão sem declaração de estabilidade publicada;
- quais distritos em ZAS estão sem PAEBM acessível;
- quais sirenes não têm data de teste divulgada.

Isso conversa diretamente com os pedidos de LAI já protocolados, e é o tipo
de material que ganha atenção institucional — e imprensa.

### 3.7 · Turismo: a ficha de trilha

O pedido de "ajudar o turismo" tem uma resposta que não é publicidade:
**risco bem contado é motivo de confiança, não de medo.** Uma ficha por
trilha (Caminho dos Diamantes, Serra do Caraça, os caminhos de Antônio
Pereira), com:

- perfil de altimetria, do nosso próprio modelo;
- travessias de água, da camada de pinguela que já existe;
- o mês em que chove, da normal climática de dez anos;
- o que fazer se começar a chover no meio.

Nenhum dado novo. É o mesmo acervo, recortado para quem chega de fora.

### 3.8 · Aviso por distrito — e o que ele custa

Repassar o aviso oficial do INMET, atribuído ao INMET, por distrito, para
quem pedir. É permitido pelas regras do projeto (repassar aviso oficial não
é inferir risco).

**Mas é o único item da lista que quebra a arquitetura:** exige servidor,
cadastro de gente e responsabilidade por entrega. Hoje tudo é estático e
funciona de pendrive. Vale discutir antes de prometer — um aviso que não
chega é pior que nenhum.

---

## Parte 4 · O que continua proibido, e por quê

Vale repetir junto com a lista de ideias, porque ideia boa esbarra nisto:

- **nada de mapa fino de criminalidade** — estigmatiza bairro e não protege
  ninguém;
- **risco de grão municipal nunca vira desenho** — pintar um município
  inteiro de vermelho por um número municipal é mentira cartográfica;
- **ocorrência de espécie não é mapa de risco** — presença de bicho não é
  perigo de bicho;
- **`dificuldade_locomocao` não é público**;
- **rota com `validada_por: null` não é apresentada como oficial**;
- **risco inferido nunca vira alerta.**
