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

### Os limites de zoom, e por que esses números

`ZOOM_MAX = 200`, `ZOOM_MIN = 1.6`, relativos ao enquadramento de cada
vista. O teto foi medido:

| vista | enquadramento | a 200× |
|---|---|---|
| Minas Gerais | 1 225 km | 6 km |
| Ouro Preto e Mariana | 97 km | 486 m |
| Antônio Pereira | 6,3 km | 31 m |

Acima de 200× a vista de Antônio Pereira cai **dentro de um único segmento
de reta** entre dois vértices do PAEBM. Continua correto e deixa de
informar. O piso de afastamento é 1,6× porque enquadrar mais longe só
mostra fundo vazio.

### O canto superior direito

O seletor de camadas e os controles de zoom moram na mesma pilha
(`#canto`). Eles já disputaram o mesmo `right`/`top` e se sobrepuseram na
vista de deslizamento, a única em que os dois aparecem juntos.

---

## 4. A bateria de testes

`./testes/roda.sh` roda tudo; `node testes/testa_zoom.js` roda um. Antes de
rodar `testa_pendrive` ou `testa_aviso`, reconstrua o arquivo único com
`python3 -I dados/arquivo_unico.py`.

Cada arquivo existe por causa de um bug que aconteceu de verdade:

| arquivo | o que guarda |
|---|---|
| `testa_zoom.js` | zoom ancorado, marcadores que não incham, arrasto que não vira clique |
| `testa_pendrive.js` | o arquivo único copiado para uma pasta **vazia**: no pendrive não há `site/dados/` ao lado |
| `testa_grupos.js` | sete barramentos das Forquilhas a 0,004° roubavam o clique uns dos outros |
| `testa_aviso.js` | o aviso de não-validação some se o painel for reescrito |
| `testa_camadas.js` | o botão de deslizamento da ficha e o liga/desliga das camadas |
| `testa_ficha.js` | os três botões "ver no mapa" e a volta |
| `testa_mapa.js` | as quatro vistas, no celular e no desktop |
| `testa_cobertura.js` | a regra do alcance, a lacuna silenciosa e as contas do inventário |

Dois deles passaram **mentindo** antes de serem consertados, e isso é o que
vale lembrar: o `testa_pendrive` abria o arquivo de dentro do repositório,
onde um `<script src>` esquecido acharia o vizinho; e o `testa_zoom` media
um círculo decorativo, sem clique, numa asserção que dizia "o painel não
mudou". Teste que não pode falhar não é teste.
