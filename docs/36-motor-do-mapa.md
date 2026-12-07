# 36 — O motor do mapa: espaço, zoom e o que quebra em silêncio

Este documento é para quem for mexer em `site/mapa.html`. Ele não descreve
os dados (isso é o doc 32) nem o discurso (doc 35). Descreve as três ou
quatro decisões do desenho que, se forem desfeitas sem querer, produzem um
mapa que **continua abrindo, continua sem erro no console, e está errado**.

---

## 1. Um espaço de coordenadas só

Todo o mapa vive num único plano:

```
x = lon · cos(19°)
y = −lat
```

O `cos(19°)` corrige o achatamento dos meridianos na latitude de Minas. É
uma constante, não uma função da latitude: entre o centro do estado (−19) e
Ouro Preto (−20,3) a distorção é de 0,8%, invisível na tela. Em troca,
qualquer camada pode ser desenhada junto com qualquer outra sem reprojetar.

**`py()` inverte a latitude.** Logo a latitude *norte* dá o `y` *menor*. Um
*bounding box* montado do sul para o norte produz altura negativa no
`viewBox` — e o SVG simplesmente não desenha nada, sem reclamar. Já caímos
nessa uma vez. Toda bbox se escreve norte primeiro.

Dar zoom é mudar o `viewBox` e nada mais. Nenhuma camada é redesenhada: o
desenho é vetor, então fica nítido em qualquer aproximação.

---

## 2. A regra: todo tamanho se declara em PIXEL

Esta é a regra que mais importa.

O `viewBox` muda a cada giro da roda do mouse. Qualquer tamanho calculado
uma vez, na hora de desenhar, e gravado em unidades do `viewBox` vira uma
bolha gigante ou um ponto invisível três gestos depois. Isso vale para
raios de círculo, corpo de fonte, espessura de traço e deslocamento
vertical de rótulo.

Então **não se escreve `r`, `font-size`, `stroke-width` nem `y` direto**.
Escreve-se o alvo em pixel, num `data-`:

| atributo | chave | o que é |
|---|---|---|
| `r` | `data-rpx` | raio do círculo, em px na tela |
| `font-size` | `data-fpx` | corpo da fonte, em px na tela |
| `stroke-width` | `data-spx` | espessura do traço, em px na tela |
| `y` | `data-lat` + `data-dypx` | latitude âncora + deslocamento em px |

A conversão acontece em **um lugar só**, `dimensiona()`, e `reescala()`
reaplica em todos os elementos marcados a cada mudança de `viewBox`. Custa
entre 0,1 e 0,65 ms por vista — medido, não estimado.

Exceção: `vector-effect="non-scaling-stroke"` já resolve a espessura de
traço dos `path`. Círculos e textos **não** têm esse recurso; por isso a
tabela acima existe.

Se você acrescentar um elemento novo com `r` ou `font-size` fixo, ele vai
parecer certo no enquadramento inicial e errado em todo o resto. O
`testa_zoom.js` pega isso.

---

## 3. Navegação

| gesto | efeito |
|---|---|
| roda do mouse | aproxima/afasta **ancorado no ponteiro** |
| arrastar | move |
| dois dedos | pinça, ancorada no meio dos dedos |
| duplo clique | aproxima 2× no ponto clicado |
| `+` `−` `0` | aproxima, afasta, reenquadra |
| setas | movem |

**Ancorar no ponteiro** é o que faz parecer mapa de verdade: o ponto sob o
cursor fica parado. Sem isso o mapa escorrega para longe do que a pessoa
está olhando.

Dois detalhes que custaram tempo:

- **A captura do ponteiro é tardia.** `setPointerCapture()` no
  `pointerdown` faz o navegador entregar o `click` ao elemento que capturou
  — o SVG — e **nenhum marcador abre mais a ficha**, sem erro nenhum. A
  captura só entra quando o gesto passa de 4 px e deixa de poder ser
  clique.
- **4 px de folga** antes de considerar arrasto. Sem isso o tremor do dedo
  no celular vira arrasto e come o toque.

- **Um voo de câmera se cancela.** Clicar num atalho *Ir para* anima o
  `viewBox` por 700 ms. Enquanto a animação corre, ela escreve no `viewBox`
  a cada quadro — então quem girasse a roda no meio do caminho tinha o
  gesto **apagado pelo quadro seguinte**, sem erro nenhum no console: o mapa
  só parecia não obedecer. Agora quem toca na câmera assume a câmera
  (`cancelaVoo()` em `zoomEm`, `moveEm`, `voltaEnquadramento` e no
  `pointerdown`). Quem denunciou isso foi um teste de pinça, não o olho.

### Os limites de zoom, e por que esses números

Com um mapa só, o enquadramento base é **Minas Gerais inteira (1 225 km de
largura)**. O piso de afastamento é relativo a ele — `ZOOM_MIN = 1.6`,
porque enquadrar mais longe que Minas só mostra fundo vazio.

O **fundo do zoom não é relativo a ele**, e esse foi um conserto de
7/12/2026. Era `ZOOM_MAX = 4000`, isto é, 306 m de tela em qualquer
aparelho — o que num palco de 911 px dá 0,34 m por pixel e num celular de
390 px dá 0,78. A mesma promessa, dois números diferentes, e nenhum dos
dois dizia respeito ao que o dado resolve. Hoje:

```js
var M_POR_PX_MIN = 1;    // um metro de chão por pixel de tela
function larguraMinVB(){ ... }   // converte isso em largura de viewBox
```

| zoom | largura da tela | o que ainda se lê |
|---|---|---|
| 1× | 1 225 km | o estado |
| 15× | 82 km | o município |
| 190× | 6,4 km | o distrito |
| fundo | **tantos metros quantos o palco tem pixels** | o quarteirão, a pinguela |

Um metro por pixel porque ali o pixel de tela já é mais fino que tudo que
está desenhado: a rua do OSM acerta em alguns metros, a curva de nível vem
de uma grade de 33 m, e a coordenada gravada tem passo de 1,1 m (5 casas).
Abaixo disso o mapa parava de ganhar informação e passava a ampliar — a
contagem está em `docs/38`, §15.

### O canto superior direito

O seletor de camadas e os controles de zoom moram na mesma pilha
(`#canto`). Eles já disputaram o mesmo `right`/`top` e se sobrepuseram na
vista de deslizamento, a única em que os dois aparecem juntos.

---

## 4. O nível de detalhe: um mapa, não quatro telas

O mapa é **uma cena só**, de Minas até a rua. Não existem vistas que se
substituem: existe um `viewBox` e uma lista de camadas, cada uma com a
**faixa de largura de tela** em que ela aparece.

```js
var ESTADO = 250, MUNIC = 80, DISTRITO = 13;   // km de largura de tela
{id:"rotas", liga:"fuga", pacote:"barragens", de:0, ate:DISTRITO, ...}
```

A medida é **km de largura de tela**, não "nível de zoom". A diferença é
que "a rota de fuga aparece quando a tela mostra menos de 13 km" é uma
afirmação que se confere com uma régua, e "aparece no nível 14" não é.

| largura | entra | sai |
|---|---|---|
| > 250 km | contorno de MG, recorte verde, **uma bolha por complexo** | — |
| < 250 km | os nove marcadores, mancha, zona de autossalvamento | a bolha |
| < 80 km | 429 setores de deslizamento, localidades do PAEBM, rótulos de núcleo | o verde do recorte |
| < 13 km | rotas, 10 sirenes, 95 pontos de encontro, a pinguela | — |

Três decisões que isso forçou, e cada uma veio de um defeito visto na tela:

- **O verde do recorte é destaque, não chão.** Na escala do estado ele diz
  "o recorte é aqui"; na escala da rua ele não destaca nada, porque tudo que
  se vê está dentro dele — só pinta a tela inteira de verde. São duas
  camadas sobre a mesma geometria: `piloto` (chão neutro, sempre) e
  `piloto_destaque` (verde, só acima de 80 km).
- **O mesmo ponto muda de nome com a escala.** De longe,
  −43,5035/−20,3856 marca o *município* de Ouro Preto; de perto, com o
  município maior que a tela, marca a *sede* — a Praça Tiradentes, de onde
  sai a conta dos 9,5 km até a mancha. Chamar os dois de "Ouro Preto" perde
  justamente a distinção que o painel tenta explicar.
- **A legenda nomeia só o que está DENTRO DA TELA**, não o que está ligado.
  Parado em Antônio Pereira a legenda anunciava três tipos de deslizamento
  — e não há um único setor de deslizamento em Antônio Pereira: os 429
  estão na sede e em Cachoeira do Campo. O teste é a caixa envolvente do
  grupo contra o `viewBox`, conservador de propósito (erra para mostrar a
  mais, nunca a menos).

  E a pergunta vale **por entrada, não por camada**: as duas cores de
  barragem moram no mesmo grupo, e em Antônio Pereira a legenda dizia que
  laranja é *"barragem sem mapa"* quando o único ponto laranja na tela era a
  **Cachoeira do Pinguela**, que é uma trilha. A Água Fria está a 25 km dali.
  Legenda que *renomeia* o que está na tela é pior que legenda faltando.

- **O mapa ocupa a janela; quem rola é o painel.** Na largura de desktop o
  painel do município — que traz o inventário dos 43 riscos — esticava a
  coluna, levava o mapa junto e empurrava a legenda para baixo da dobra. Na
  escala da cidade a legenda ficava cortada pela borda inferior da tela.
  Mapa que some quando o texto cresce não é mapa.

### Zoom decide o que cabe; interruptor decide o que se quer

São dois níveis separados. O zoom decide o que cabe na tela sem virar
borrão; o **interruptor** decide o que a pessoa quer ver entre o que cabe.
Com cinco categorias no mesmo mapa, isolar uma é justamente como se lê um
mapa multirrisco. Um interruptor só aparece quando alguma camada que ele
comanda cabe na escala atual — interruptor para camada que nem caberia na
tela é ruído. Várias camadas podem obedecer ao mesmo: rotas, sirenes e
pontos de encontro são um *plano de fuga* só.

### O texto do painel também tem pacote

O painel do município **conta** 429 setores e lista os 43 riscos do balanço.
Como só as camadas declaravam dependência de dados, quem abrisse o mapa
direto em `#cidade` lia *"0 setores de perigo geológico"* — número falso, que
é pior que número ausente. Agora cada faixa declara os pacotes que o texto
dela usa (`PACOTE_TEXTO`) e o painel se repinta quando o dado chega, a não
ser que a pessoa tenha aberto uma ficha enquanto esperava.

---

## 5. A bateria de testes

`./testes/roda.sh` roda tudo; `node testes/testa_zoom.js` roda um. Antes de
rodar `testa_pendrive` ou `testa_aviso`, reconstrua o arquivo único com
`python3 -I dados/arquivo_unico.py`.

Cada arquivo existe por causa de um bug que aconteceu de verdade:

| arquivo | o que guarda |
|---|---|
| `testa_zoom.js` | zoom ancorado, marcadores que não incham, arrasto que não vira clique, os limiares do nível de detalhe |
| `testa_pendrive.js` | o arquivo único copiado para uma pasta **vazia**: no pendrive não há `site/dados/` ao lado |
| `testa_grupos.js` | sete barramentos das Forquilhas a 0,004° roubavam o clique uns dos outros |
| `testa_aviso.js` | o aviso de não-validação some se o painel for reescrito |
| `testa_camadas.js` | o botão de deslizamento da ficha e o liga/desliga das camadas |
| `testa_ficha.js` | os três botões "ver no mapa" e a volta |
| `testa_mapa.js` | os atalhos de câmera, no celular e no desktop |
| `testa_cobertura.js` | a regra do alcance, a lacuna silenciosa e as contas do inventário |

Dois deles passaram **mentindo** antes de serem consertados, e isso é o que
vale lembrar: o `testa_pendrive` abria o arquivo de dentro do repositório,
onde um `<script src>` esquecido acharia o vizinho; e o `testa_zoom` media
um círculo decorativo, sem clique, numa asserção que dizia "o painel não
mudou". Teste que não pode falhar não é teste.

A mudança para um mapa só acrescentou uma armadilha nova, e vale escrita:
com as camadas acendendo por faixa de zoom, um `<circle>` pode existir no
DOM dentro de um `<g style="display:none">`. Nesse caso
`getComputedStyle(ele).cursor` **ainda responde `pointer`** e
`getBoundingClientRect()` responde 0×0 — então o teste escolhia uma bolha
invisível e clicava em (0,0). `checkVisibility()`, que olha os ancestrais,
mais um retângulo maior que zero: é o que o olho faz.

Os limiares não são copiados para dentro do teste. O mapa os expõe
(`SV.nav.limiares()`, `SV.nav.km()`, `SV.nav.faixa()`, `SV.nav.camadas()`) e
o teste mede a regra — se alguém mudar `MUNIC` de 80 para 60, o teste
continua medindo a coisa certa em vez de brigar com ela.
