# 37 — Do mapa de barragem ao mapa de risco: como mesclar as 5 categorias

**Data:** 07/12/2026
**Pedido:** *"eu não quero que seja só um mapa para as barragens… quero que esse
mapa junto da ficha mescle TODAS categorias que criamos para riscos e na cidade
mostre local de cada uma delas"*
**Estado do plano 31:** isto **não estava** no plano. O plano 31 tinha "riscos
menores" como item 5 da Fase 2 e como **primeira coisa a cortar** se o tempo
apertasse. Foi cortado. Este documento repõe o item no lugar certo — que não é
"riscos menores", é a arquitetura do produto.

---

## 1. O diagnóstico, em números

A taxonomia (doc [33](33-taxonomia-de-riscos.md)) descreve **43 riscos em 5
categorias**. O mapa desenha **4**. Todos os 4 são da mesma categoria.

| Situação | Riscos | O que é |
|---|---:|---|
| **Está no mapa** | 4 | barragem, deslizamento, queda de blocos, fluxo de detritos |
| **Caberia no mapa, falta o dado** | 16 | grão certo, fonte conhecida, não baixada ou não calculada |
| **Só existe se alguém relatar** | 8 | não há fonte no mundo; nasce quando abrirmos o canal |
| **Só na ficha, por grão do dado** | 11 | a fonte é por município ou região; desenhar seria inventar |
| **Nunca público** | 1 | dificuldade de locomoção na ZAS |
| **Ninguém registra** | 1 | desaparecimento em trilha |
| **Não ocorre aqui** | 1 | animal marinho (fica pronto para o litoral) |
| **Fora por decisão nossa** | 1 | violência contra a mulher — é canal, não mapa |
| | **43** | |

Esses números são **calculados**, não escritos à mão: `dados/cobertura.py`
cruza a taxonomia com os arquivos que existem no disco e falha se os baldes
não somarem 43. Um número que não fecha numa reunião custa a credibilidade de
todo o resto.

> Ao escrever esse cruzamento, ele achou na hora um erro que estava no dado:
> **`serpente` tinha `exibir_no_mapa: true` com `alcance: regiao`.** O GBIF
> tem coordenada de *Bothrops* perto de Ouro Preto — 20 registros. Plotar
> aquilo seria mapear **onde um biólogo passou**, não onde há cobra. Corrigido,
> e a regra virou código (seção 3).

---

## 2. A inversão: a taxonomia vira a espinha da interface

Hoje a taxonomia é um documento, e a tela é escrita à mão. Por isso o mapa só
sabe de barragem: alguém digitou barragem.

A partir daqui **a tela é gerada da taxonomia**. Cada risco já tem no JSON os
campos que decidem tudo: `categoria`, `regime`, `alcance`, `procedencia`,
`sensivel`, `camadas`, `exibir_no_mapa`, `exibir_na_ficha`. Acrescentar um
risco novo passa a ser acrescentar um objeto, não escrever tela.

Consequência prática: **a ausência também é gerada.** Um risco sem dado não
some da interface — aparece com a sua situação e o seu próximo passo. É o
mesmo princípio da tela 4 (a Água Fria sem PAEBM): a lacuna é o produto.

---

## 3. As três regras que viram código

### Regra do alcance — decide **se pode** desenhar

```
alcance ∈ {ponto, trecho, area}   → pode virar desenho no mapa
alcance ∈ {municipio, regiao}     → NUNCA. Vai para a ficha, em número e frase
```

O dado de roubo da SEJUSP é por **município e por mês**. O de escorpião, por
município. O de serpente, por região. Pintar um bairro com um número municipal
é inventar precisão que a fonte não tem — e, no caso de crime, é estigma com
cara de dado oficial (doc 33, "por que o Sinal Verde não tem mapa de crime").

São **11 dos 43**. Não é limitação técnica: é a regra que impede o produto de
mentir com mapa. Ela está em `dados/cobertura.py` e quebra o build se alguém
marcar `exibir_no_mapa: true` num risco de grão grosso.

### Regra da procedência — decide **com que tarja**

`procedencia != oficial_validado` ⇒ a tarja de não-validação é obrigatória.
Não é escolha de quem desenha a tela: é consequência do dado.

### Regra do regime — decide **a forma na tela**

| Regime | Na tela |
|---|---|
| `emergencia` | toma a tela inteira: um verbo, uma seta, um destino |
| `episodico` | faixa no topo, com validade; some sozinha quando vence |
| `sazonal` | aviso de contexto ao abrir a cidade na época |
| `permanente` | camada do mapa, que a pessoa consulta |
| `cronico` | ficha e número: é informação para cobrar, não para correr |

**Barragem é `permanente` e `emergencia` ao mesmo tempo** — duas coisas na
tela, da mesma fonte. Isso já estava no doc 33 e agora tem efeito.

---

## 4. O que muda na tela

### 4.1 As cinco categorias, com a conta à vista

*(Um filtro que liga e desliga categorias no mapa só fará sentido quando mais
de uma categoria tiver o que desenhar. Hoje seriam quatro interruptores
mortos. O que existe é a conta, que é o que carrega o argumento.)*

Cada categoria mostra `desenhados/total`:

> ambiental 4/13 · clima 0/5 · social 0/6 · animal 0/9 · urbano 0/10

Esses zeros são desconfortáveis, e é de propósito. Eles são a conversa com a
prefeitura: *"a sua cidade tem 43 riscos catalogados e o sistema oficial
publica mapa de um."*

### 4.2 A escala do município: **A cidade inteira**

É o que o pedido descreve: a cidade, com o lugar de cada risco. Não é uma
vista separada — é **o que o mesmo mapa mostra quando a tela tem menos de
80 km de largura**: o município inteiro de Ouro Preto, com os 429 setores de
perigo geológico dentro dele e as manchas de barragem entrando pelas bordas.
Chega-se lá pelo atalho *Ir para → Ouro Preto* ou rolando o mouse.

> **"A barragem chega às bordas. A cidade tem outro risco."**

Três riscos distintos da taxonomia dividem a tela, com verbos diferentes:
deslizamento planar (420 setores, *não entrar*), queda de blocos (5, *não
entrar*) e fluxo de detritos (4, *sair*). O mapa antigo pintava os três do
mesmo marrom.

> **Duas versões erradas antes desta, e as duas valem registro.**
>
> A primeira enquadrava só a sede e desenhava os 429 setores assim mesmo: 352
> ficavam fora da tela e, com o limite de afastamento do zoom, inalcançáveis.
>
> A segunda enquadrava os setores e dava um vazio branco sem referência
> nenhuma — e o painel dizia *"o vermelho entra pelo nordeste e para em
> Antônio Pereira"*. **Estava errado.** Havia mancha no oeste também. Medindo
> em vez de olhar: **quatro** manchas entram em Ouro Preto — Doutor (9,5 km da
> Praça Tiradentes), Timbopeba (9,7 km), Xingu (23,8 km, dois vértices) e
> Forquilhas (30,4 km, em Miguel Burnier). Afirmar de olho sai errado, e sai
> errado de um jeito que o Fábio conferiria no Google Maps em dez segundos.
>
> A distância de 9,5 km agora é **medida pelo próprio código** a cada desenho,
> não digitada no texto: se a geometria mudar, a frase muda junto.
>
> E houve uma terceira, já com o mapa único: o painel contava os setores com
> o que estivesse carregado no instante em que a faixa de zoom mudava. Quem
> abrisse o mapa direto nessa escala lia **"0 setores de perigo geológico"**
> — número falso, que é pior que número ausente. Hoje cada faixa declara os
> pacotes que o texto dela usa e o painel se repinta quando o dado chega.

### 4.3 Painel de cobertura

Na escala do município, a lista das 5 categorias com os 43 riscos e, para cada um
que não está no mapa, **uma frase dizendo por quê** — não um silêncio:

| | |
|---|---|
| Cabeça d'água | dá para calcular — falta calcular |
| Onde tem soro antiveneno | fonte identificada (CNES) — falta baixar |
| Buraco na via | só existe se alguém relatar — falta abrir o canal |
| Roubo e furto | o dado é por município: desenhar mais fino seria inventar |
| Violência contra a mulher | não é mapa. É canal: DEAM, 180, 190 |

### 4.4 Ficha: uma seção por categoria

A ficha deixa de ser uma lista de cartões escritos à mão e passa a ter as 5
categorias, cada uma com o que se sabe hoje e o que falta. Cada risco
desenhável vira botão que abre o mapa no lugar — como os 3 botões que já
existem.

---

## 5. O que dá para entregar antes de terça, e o que não

Ordenado por valor ÷ esforço, com a restrição real: **o ambiente de rede
bloqueia Overpass, a API do OpenStreetMap e o CNES/DATASUS.** Isso derruba de
uma vez hospital, delegacia, bombeiro, farmácia e escadaria — que eram a via
mais curta para "pontos na cidade". Nominatim responde, mas é geocodificador,
não catálogo: pedir "hospital, Ouro Preto" devolveu um heliponto em BH.

### Entra até terça

| | O que | Por que vale | Risco |
|---|---|---|---|
| 1 | **Espinha + balanço de cobertura** | sem isso o resto não existe | ✅ feito |
| 2 | **Painel de cobertura, no mapa e na ficha** | é literalmente o pedido: todas as categorias na tela | ✅ feito |
| 3 | **Vista "A cidade inteira"** | "na cidade mostre o local de cada uma" | ✅ feito |
| 4 | **Inventário na ficha** | fecha o par mapa ↔ ficha | ✅ feito |
| 5 | **Cabeça d'água calculada** | doc 33 já elegeu: *prova que calculamos o que ninguém entrega*. Open-Meteo funciona, a coordenada da Pinguela está em mão | pendente, médio |
| 6 | **Frio em trilha** | mesmo motor, mesmo ponto, quase de graça depois do 5 | pendente, baixo |

Os quatro primeiros estão no ar, com `testes/testa_cobertura.js` travando as
invariantes — em especial a regra do alcance, que já quebrou uma vez sozinha.

### Fica para depois, com o motivo

| O que | Por que não agora |
|---|---|
| Onde pedir ajuda · Onde tem soro | CNES e Overpass bloqueados na rede deste ambiente. **Resolve-se liberando um host**, não programando |
| Ladeira íngreme | precisa de modelo de elevação + malha viária; as duas fontes estão bloqueadas |
| Inundação e enxurrada | SGB está acessível (`rigeo.sgb.gov.br`); é a melhor candidata a **primeira camada nova depois de terça** |
| Cavidade e subsidência | Ouro Preto tem 300 anos de galeria embaixo. Fonte no SGB, acessível. Alto valor, não cabe no prazo |
| Qualidade da água de contato | IGAM acessível (`idesisema`), ~600 estações em MG. Fica para a semana seguinte |
| Os 8 de relato | não é questão de dado: é o canal de relato, que é outro produto (e é o que a prefeitura compra) |

---

## 6. O roteiro que isso cria para a conversa com o Fábio

A sequência da apresentação (doc [35](35-roteiro-da-apresentacao.md)) ganha um
momento na escala do município, e ele muda o que o projeto parece ser:

> *"Até aqui a gente falou de barragem, porque é o dado que existe pronto. Mas
> o morador de Ouro Preto não acorda com medo de barragem — ele acorda com medo
> da encosta atrás da casa, e o que machuca o turista é o pé de moleque
> molhado. A gente catalogou 43 riscos em 5 categorias. O sistema oficial
> publica mapa de um."*

E então o painel de cobertura, com os zeros à mostra.

**O que esse momento compra:** tira o projeto da caixa "mais um mapa de
barragem", que é uma caixa com concorrente grande dentro, e põe na caixa
"inventário de risco municipal", onde o comprador é a prefeitura e não existe
concorrente. É o argumento do doc [20](20-caminhos.md), agora com tela.

**O que ele custa:** mostra 39 lacunas. Isso é um risco de apresentação real, e
a defesa tem que estar pronta: *as lacunas estão catalogadas, cada uma com
fonte e próximo passo — o que é o oposto de não saber que elas existem.*

---

## 7. O que NÃO fazemos, por mais que caiba na tela

Repetido aqui porque agora a tela comporta tudo e a tentação aumenta:

1. **Nada de ponto de crime.** Nem de cobra. O grão do dado não permite.
2. **Nada de ocorrência do GBIF como risco.** Mapeia biólogo, não bicho.
3. **Nada de camada de pessoa com dificuldade de locomoção em público.**
4. **Nada de risco inferido virando alerta.**
5. **Nenhuma categoria entra sem passar as 5 perguntas** do doc 33 §"Como abrir
   uma categoria nova".

---

## 8. Arquivos

| Arquivo | Papel |
|---|---|
| `dados/riscos/taxonomia.json` | a fonte da verdade: 43 riscos, 5 eixos |
| `dados/cobertura.py` | cruza taxonomia × disco, aplica a regra do alcance, falha se os baldes não fecharem |
| `dados/mapa/cobertura-riscos.json` | o que a interface consome |
| `site/cobertura.js` · `.css` | o componente do inventário, **compartilhado** pelo mapa e pela ficha: eram dois renderizadores e viraram um, porque dois significam esquecer de consertar o segundo |
| `site/mapa.html` | a vista *A cidade inteira* e o painel |
| `site/index.html` | a seção *Tudo que a gente cataloga* |
| `testes/testa_cobertura.js` | trava a regra do alcance, a lacuna silenciosa e as contas |

Uma nota de empacotamento: `dados/arquivo_unico.py` passou a embutir também
`<script src>` e `<link rel=stylesheet>` locais, não só `dados/*.js`. Sem isso
o arquivo de pendrive pediria um vizinho que não existe — exatamente o que
aquele arquivo existe para evitar.
