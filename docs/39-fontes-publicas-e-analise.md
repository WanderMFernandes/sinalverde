# 39 · Fontes públicas por risco, e o que melhorar na ficha e no mapa

*Levantamento de 7 de dezembro de 2026. Tudo que está marcado como
**verificado** foi buscado ao vivo nesta data e o que voltou está citado. O
que não foi verificado está dito como não verificado — a diferença entre as
duas coisas é o que dá valor ao resto.*

---

## Parte 1 · O catálogo contra o que existe de dado público

O catálogo tem 43 riscos. A contagem de hoje:

| situação | n |
|---|---|
| **Está no mapa** | 4 |
| **Caberia no mapa, falta o dado** | **16** |
| Só na ficha: o dado é grosso demais para desenhar | 11 |
| Só existe se alguém relatar | 8 |
| Nunca público / lacuna / não se aplica / fora por decisão | 4 |

Os 16 do meio são o alvo. O que segue é o resultado de bater cada um contra
a fonte que o próprio catálogo aponta.

### 1.1 · Pronto para construir — fonte verificada, dado de ponto

**Incêndio florestal → INPE Programa Queimadas.** Verificado. O servidor
publica um CSV por dia, e o de hoje estava lá. O cabeçalho é:

```
id, lat, lon, data_hora_gmt, satelite, municipio, estado, pais,
municipio_id, estado_id, pais_id, numero_dias_sem_chuva,
precipitacao, risco_fogo, bioma, frp
```

Isto é melhor do que o catálogo supunha. Não é só "onde pegou fogo": vem
`risco_fogo` (índice de 0 a 1), `numero_dias_sem_chuva` e `frp` (potência
radiativa do fogo, que separa foco de capim de foco de mata). `lat`/`lon`
por foco, e `municipio_id` é o código IBGE, que já é a chave do projeto.

Dá para fazer **duas camadas de naturezas diferentes**, e é importante não
misturar: os focos dos últimos *n* dias são **observação** (ponto, data), e
o `risco_fogo` é **previsão** (área, probabilidade). A regra do projeto —
risco inferido nunca vira alerta — vale para a segunda, não para a primeira.

Época importa: dezembro é estação de chuva e o arquivo de hoje tem pouco.
O valor aparece de junho a setembro, que é quando Ouro Preto queima.

**Raio e tempestade → INMET, avisos meteorológicos.** Verificado: resposta
de 416 KB. Os avisos vêm com identificador no padrão CAP
(`urn:oid:2.49.0.0.76.0.2026.28835.1`), que é o formato internacional de
alerta público — ou seja, é a mesma coisa que alimenta alerta de celular,
não um resumo de site. Cobre o risco "Raio" e, de quebra, abre um canal de
**alerta em tempo real** que o projeto ainda não tem.

**Previsão de tempo por município → INMET.** Verificado: 275 KB só para
Ouro Preto (3146107), com manhã/tarde/noite, mínima, máxima e um resumo em
português (`"Muitas nuvens com pancadas de chuva"`). Isto resolve o risco
"Frio e hipotermia em trilha" e muda o patamar da ficha inteira (ver 2.4).

> Os três hosts do INMET e do INPE que faltavam foram adicionados ao
> ambiente desta sessão em 7/12/2026: `dataserver-coids.inpe.br`,
> `terrabrasilis.dpi.inpe.br`, `apitempo.inmet.gov.br`.
> `apiprevmet3.inmet.gov.br` já estava liberado.

### 1.2 · Pronto para construir — sem baixar nada

**Ladeira íngreme → declividade calculada do nosso próprio relevo.** O
modelo de elevação já está em mão, a 33 m por pixel (ver doc 38 §13). A
declividade é uma derivada dele: já calculamos exatamente isso para o
sombreado, em `relevo.py`, e jogamos o número fora depois de usar. Guardar
o `decl` em vez de descartar resolve o risco sem uma requisição de rede.

Cuidado de honestidade: 33 m por pixel é o passo da fonte. Uma ladeira de
Ouro Preto tem 50 m de comprimento. O dado serve para dizer *"este bairro é
íngreme"*, não *"esta calçada tem 18%"*. A ficha já fala nessa escala
("a cidade inteira é ladeira de pedra irregular"), então o mapa pode falar
também — desde que não finja precisão de calçada.

**Cabeça d'água → calculável, mas não como alerta.** Com o relevo em mão dá
para calcular a bacia de contribuição de cada trecho de córrego e marcar os
vales encaixados que concentram água depressa. Isso é **forma do terreno**,
e é publicável. O que não é publicável é a palavra "vai dar cabeça d'água
hoje": seria risco inferido promovido a alerta, que o projeto proíbe. A
camada honesta chama-se *"vale que concentra água"*, não *"alerta"*.

### 1.3 · Fonte existe, mas a granularidade derruba o desenho

Este bloco é o achado mais útil do levantamento, porque **corrige o próprio
catálogo**.

**Abelha africanizada e leptospirose → SINAN.** O SINAN é notificação
compulsória agregada **por município de residência**. Pela regra do próprio
projeto — `alcance ∈ {municipio, regiao}` nunca vira desenho — estes dois
não são "desenhável sem dado": são **ficha, por grão**. Estão classificados
errado hoje, e classificá-los certo é mais valioso que baixar o dado, porque
impede que alguém no futuro pinte um município inteiro de vermelho por causa
de doze notificações.

E há um erro de apontamento a corrigir: a ficha de **leptospirose** aponta
hoje para *"SINAN — notificação de acidente por animal peçonhento"*. São
agravos diferentes, com fichas de notificação diferentes.

**Qualidade do ar e poeira → aponta para a fonte errada.** O catálogo manda
para o IGAM / Águas de Minas, que mede **água**. Qualidade do ar em MG é
outra rede (estações da FEAM). Não verifiquei se há série aberta; até lá, o
risco deve voltar para "fonte identificada: não".

### 1.4 · Fonte provável, não verificada — precisa de uma sessão própria

| risco | fonte | situação em 7/12/2026 |
|---|---|---|
| Inundação e enxurrada | SGB-CPRM, carta de suscetibilidade 1:25.000 | `rigeo.sgb.gov.br` responde (repositório de documentos). O serviço geográfico `geosgb` não está liberado no ambiente. **Caminho existe, falta achar o endereço do geosserviço.** |
| Cavidade e subsidência | SGB-CPRM, cartas de perigo | idem |
| Qualidade da água de contato | IGAM / IDE-Sisema | host liberado, mas `/server/rest` e `/webgis/rest` deram 404 e 301. **O ArcGIS existe; o caminho que eu tentei está errado.** |
| Onde tem soro antiveneno | CNES / DATASUS | O CNES tem latitude e longitude por estabelecimento. O próprio Ministério avisa que a coordenada só é confiável com **5 casas decimais** — exatamente o critério que o mapa já usa. Host não liberado ainda. |
| Fauna em rodovia · Travessia perigosa | DER-MG | **Não achei acervo geográfico aberto.** `dados.mg.gov.br` tem só 106 conjuntos, quase todos administrativos; os dois de trânsito (`acidentes-terrestres-transito`, `sejusp_vitimas_acidentes_transito`) são da SEJUSP e falta conferir se trazem coordenada. |
| Onde pedir ajuda | Prefeitura de Ouro Preto | não há base pública; é levantamento de campo ou LAI. |
| Falta de sinalização de rota de fuga | nosso próprio levantamento | o dado está em mão: falta desenhar. |

### 1.5 · Para o lado do turismo

**Cadastur (Ministério do Turismo).** Há CSV por categoria de prestador em
`dados.turismo.gov.br`, sob licença ODbL. **Ressalva séria:** as páginas que
a busca devolveu marcam última atualização em **outubro de 2021**. Guia de
turismo cadastrado é dado que envelhece rápido, e publicar um guia que saiu
do cadastro há cinco anos é pior que não publicar. Verificar a data antes de
usar, e carimbar a data na tela.

Há também uma API oficial no catálogo Conecta gov.br, mas o acesso é
destinado a órgão público federal — não serve para nós.

---

## Parte 2 · A ficha

### 2.1 · O que está bom, e por quê

A página tem 4 869 px de altura e ~5 000 caracteres, e mesmo assim se lê.
Três coisas sustentam isso:

- **Os seis símbolos do topo com verbo embaixo** (`Frio · LEVE CASACO`,
  `Deslizamento · PERIGO`, `Sirene? Suba · EMERGÊNCIA`). É a melhor peça da
  interface inteira: dá a resposta antes da explicação.
- **O aviso de protótipo em amarelo, acima de tudo.** Diz em três linhas que
  não é validado pela Defesa Civil e manda seguir a sirene. Isso é o que
  separa o projeto de um panfleto bonito.
- **A linguagem.** *"Leve capa de chuva em vez de guarda-chuva: você vai
  precisar das duas mãos para subir ladeira."* Não há como escrever isso sem
  ter subido a ladeira.

### 2.2 · ~~Defeito: o título não troca~~ — eu estava errado

**Esta seção acusava um defeito que não existe.** Na primeira redação eu
afirmei que o `<h1>` continuava escrito "Ouro Preto" ao escolher Mariana.

Não continua. O título troca certo: Mariana e Catas Altas têm `h1` próprio,
e o bloco escrito à mão de Ouro Preto se esconde como deve
(`escrita.hidden = !escritaVale`, em `site/lugares.js`).

O erro foi meu e foi de método: eu li o `h1` com `document.querySelector`,
que **encontra elemento escondido**. Medi o atributo errado e confundi
"está no DOM" com "está na tela".

Fica registrado em vez de apagado porque é a segunda vez na mesma semana que
a mesma classe de engano aparece: na doc 38 §13 eu acusei a divisa do
município por uma escada que era de um caminho do OSM. Nos dois casos a
hipótese tinha aritmética a favor e era sobre o objeto errado. A lição não é
"medir mais" — é **medir o que a pessoa vê**, não o que o documento contém.

### 2.3 · Defeito: só Ouro Preto tem ficha de verdade

Contando os blocos visíveis depois de cada clique:

| | blocos visíveis | o que são |
|---|---|---|
| Ouro Preto | **11** | casaco, sapato, chuva, o ano em um olhar, distâncias, horário de igreja, 4 riscos |
| Mariana | **4** | *"Nenhuma mancha alcança"*, *"Não temos o levantamento"*, faixa de altitude, o que temos e o que não temos |
| Catas Altas | **6** | zona de autossalvamento, *"Não temos o levantamento"*, PAEBM, altitude, idem |

Mariana e Catas Altas **não têm** "ANTES DE ARRUMAR A MALA", não têm "O ano
em um olhar", não têm "ANDANDO POR AÍ". Têm só o painel de dado e as frases
de ausência. Na prática o projeto tem **uma ficha e dois esqueletos**.

Isto não é falta de dado: o clima dos 25 lugares está em `clima.json`, e a
altimetria também. É falta de **texto**, e texto é o que a ficha é.

### 2.4 · Os três links "Ver no mapa" são fixos no HTML

```
site/index.html:392  mapa.html?camada=deslizamento#cidade
site/index.html:412  mapa.html#regiao
site/index.html:423  mapa.html#antonio
```

Não saem do dado. E o mapa tem sete vistas nomeadas — `aguafria`,
`antonio`, `centro`, `cidade`, `mariana`, `minas`, `regiao` — **nenhuma
delas é Catas Altas**. Resultado verificado: na ficha de Catas Altas, os
três links levam para `#antonio`, que é distrito de **Ouro Preto**.

É o mesmo defeito do Itabirito: o link funciona, não dá erro, e vai para o
lugar errado.

**Medido**, para não repetir o engano de 2.2: o quadro `antonio` tem 6,7 km
e termina na latitude **−20,265**. A sede de Catas Altas está em
**−20,0748** — **21 km ao norte**, fora da tela. O comentário no código
justificava a escolha com *"a sede dela fica ao norte de Antônio Pereira, no
mesmo vale da Dicão e da Xingu"*: verdade geográfica que não sobrevive à
medição, porque "ao norte" e "dentro do quadro" são coisas diferentes.

**Corrigido em 7/12/2026.** Catas Altas ganhou quadro próprio — um que
contém os dois lugares do município, a sede e Morro D'Água Quente, 4,3 km ao
sul — botão na barra do mapa, painel próprio e entrada no `ORDEM_LUGAR`, de
modo que a HUD também passa a nomear o lugar. O teste novo
(`testa_lugares.js` seção 8) pergunta de cada atalho de câmera a única coisa
que importa: *depois de clicar, o lugar prometido está dentro da tela?*
Vermelho com o quadro antigo, verde com o novo.

### 2.5 · A ficha não sabe que dia é hoje

Ela lê igual em 3 de janeiro e em 3 de julho. *"De outubro a março, chove
forte"* é normal climática. Com a previsão do INMET verificada em 1.1, o
mesmo cartão pode dizer *"Hoje: muitas nuvens com pancadas de chuva.
Mínima 17°."* — e o símbolo de chuva no topo pode acender.

Essa é, na minha leitura, **a maior alavanca de impacto do projeto inteiro**,
porque transforma a ficha de "coisa que se lê antes de viajar" em "coisa que
se abre durante a viagem".

### 2.6 · O painel de cobertura fala com o Fábio, não com o turista

*"Ambiental 4/13 no mapa · Clima 0/5 · Social 0/6 · Animal 0/9 · Urbano
0/10"*. Para um avaliador isso é honestidade rara e é um dos pontos mais
fortes da apresentação. Para quem veio ver igreja, é um boletim de notas
ruins de uma prova que ele não ia fazer.

Sugestão: manter exatamente como está, mas atrás de um `<details>` chamado
*"O que este mapa ainda não sabe"* — a honestidade preservada, o peso tirado
da primeira leitura.

---

## Parte 3 · O mapa

### 3.1 · O que está bom

- Vai do estado a 306 m de tela sem perder nitidez (doc 38 §11 e §13).
- Cada mancha com a cor da sua barragem, e **o nome escrito em cima** — cor
  nunca é o único sinal. É acessibilidade feita sem alarde.
- 144 checagens automáticas, várias delas prendendo decisões que não dão
  erro de console quando quebram.
- Funciona sem rede, em arquivo único de pendrive.

### 3.2 · O que mais rende melhorar

1. **Pontos de orientação só existem em Ouro Preto** — 22 lá, **0 em
   Mariana, 0 em Catas Altas** (contado nos dados hoje). No zoom fundo em
   Ouro Preto o mapa diz "Praça Tiradentes"; em Mariana ele emudece. É o
   mesmo buraco da ficha, na outra aba.
2. **Não existe vista de Catas Altas** (§2.4). Três meses de dado de Catas
   Altas e nenhum botão que leve até lá.
3. **"Estou aqui" não existe.** O mapa sabe desenhar; não sabe onde a pessoa
   está. `geolocation` é uma API de navegador, sem rede e sem servidor, e o
   projeto já é todo estático. É a diferença entre um mapa e um guia.
4. **Nada é imprimível nem compartilhável.** Não há "salvar esta vista",
   "imprimir a rota de fuga do meu distrito", nem imagem para WhatsApp.
5. Dívida conhecida: rótulos cortados na borda; 22–25 fps no centro e em
   Mariana contra ~40 no resto.

---

## Parte 4 · Impacto: segurança e turismo

O projeto hoje é um site que alguém precisa decidir abrir. Quase todo o
ganho de impacto está em **ir até onde a pessoa já está**, e em dar ao dado
uma forma que outra pessoa possa carregar adiante.

### 4.1 · Segurança: o que falta é o tempo presente

- **Alerta vindo do INMET.** Verificado e disponível hoje, em formato CAP.
  Um aviso de tempestade severa para Ouro Preto acende o símbolo de chuva na
  ficha e pinta o município no mapa. Nada é inferido por nós: é repasse de
  alerta oficial, que o projeto pode fazer sem violar a própria regra.
- **A época de fogo.** De junho a setembro os focos do INPE desenham, dia a
  dia, onde a trilha não deve passar. Dado observado, não previsto.
- **O cartão de bolso do distrito.** Uma página por distrito, A5, que
  imprime em preto e branco: para onde subir, onde é o ponto de encontro, o
  número da Defesa Civil. Pendrive já existe; papel ainda não, e é o formato
  que sobrevive sem bateria e sem sinal — que é exatamente a condição de uma
  emergência.
- **Validação.** Nenhuma rota tem `validada_por`. Uma única rota validada
  pela Defesa Civil de Ouro Preto muda o projeto de categoria: deixa de ser
  uma demonstração e passa a ser uma fonte. É o item de maior retorno por
  esforço na lista inteira, e não depende de código nenhum.

### 4.2 · Turismo: o risco bem contado é atrativo, não repelente

A tese que sustenta o projeto está certa e vale escrever: **ninguém deixa de
ir a Ouro Preto por saber que chove de outubro a março.** As pessoas deixam
de aproveitar por *não* saber. Informação de risco bem dada reduz
arrependimento, e arrependimento é o que a pousada lê como nota baixa.

- **Pousada e guia como canal.** Um QR na recepção vale mais que qualquer
  anúncio: a pessoa já chegou, já está com o celular na mão, e a dúvida dela
  ("dá para subir até a igreja hoje?") é exatamente a que a ficha responde.
  Guias de turismo cadastrados são o segundo canal — e são uma comunidade
  pequena e organizada em Ouro Preto.
- **Inglês e espanhol.** O centro histórico é Patrimônio Mundial. A ficha
  inteira tem ~5 000 caracteres: traduzir é barato e multiplica o público.
- **O calendário é a porta de entrada.** "O ano em um olhar" é a peça que
  um turista procura sozinho. Ela pode ser a página pública que atrai, e o
  risco entra por dentro dela, no mês certo — em vez de ser a tela que
  assusta na primeira visita.
- **Dado aberto como produto.** O repositório já reúne PAEBM, SIGBM,
  setorização do CPRM e malha do OSM num formato único e testado. Isso não
  existe pronto em lugar nenhum. Publicar os GeoJSON com licença clara faz
  outras pessoas construírem em cima — e cada uma delas vira prova de uso.

### 4.3 · Ordem sugerida

| # | o quê | custo | por que primeiro |
|---|---|---|---|
| 1 | ~~`<h1>`~~ (não era defeito) e o quadro de Catas Altas | **feito em 7/12** | era defeito visível, e o Fábio pode clicar |
| 2 | Escrever a ficha de Mariana e a de Catas Altas | médio, é texto | hoje o projeto tem uma ficha e dois esqueletos |
| 3 | Previsão do INMET na ficha e na HUD | baixo, fonte verificada | tira a ficha do tempo verbal errado |
| 4 | Vista de Catas Altas + pontos de orientação de Mariana | médio | fecha o mesmo buraco na outra aba |
| 5 | Focos do INPE | baixo, fonte verificada | primeiro risco novo no mapa desde a lama |
| 6 | Declividade do relevo que já temos | baixo | risco novo sem uma requisição de rede |
| 7 | Corrigir as três classificações erradas do catálogo | muito baixo | impede desenho indevido no futuro |
| 8 | Uma rota validada pela Defesa Civil | fora do código | muda a categoria do projeto |

---

## Fontes consultadas em 7/12/2026

- INPE, Programa Queimadas — [obter dados de queimadas](https://www.gov.br/pt-br/servicos/obter-dados-de-queimadas) · [servidor de focos](https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/Brasil/) *(verificado: CSV diário, cabeçalho citado em 1.1)*
- INPE, [metadado dos dados de queimadas](https://data.inpe.br/geonetwork/geonetwork/api/records/c4b6504f-5d54-4b61-a745-4123fae873ec)
- INMET — `apiprevmet3.inmet.gov.br/previsao/3146107` e `/avisos/ativos` *(verificados: 200, 275 KB e 416 KB)*
- CNES / DATASUS — [como acessar o cadastro](https://www.gov.br/saude/pt-br/acesso-a-informacao/faq/estabelecimentos-de-saude/como-acessar-o-cadastro-nacional) · [importação do CNES no OpenStreetMap](https://wiki.openstreetmap.org/wiki/Import_of_the_Brazilian_National_Register_of_Health_Facilities) *(nota das 5 casas decimais)* · [pacote healthbR](https://cran.r-project.org/web/packages/healthbR/vignettes/cnes-health-facilities.html)
- Cadastur — [prestadores no portal de dados do MTur](https://dados.turismo.gov.br/dataset/agencia-de-turismo) · [API no catálogo Conecta](https://www.gov.br/conecta/catalogo/apis/cadastur-cadastro-de-prestadores-de-servicos-turisticos) *(atenção: recursos com última atualização em 2021)*
- `dados.mg.gov.br` — `api/3/action/package_list` *(verificado: 106 conjuntos)*
- IBGE, [Anuário Estatístico 2023, turismo](https://anuario.ibge.gov.br/images/aeb/2023/s5/2_pdf/s5t4202.pdf)

---

## Parte 5 · O que foi feito em 7/12/2026

### 5.1 · Catas Altas ganhou quadro próprio

O problema está medido em 2.4. O que entrou:

- `ALVOS.catasaltas` — um quadro que contém **os dois** lugares do
  município, a sede e Morro D'Água Quente, 4,3 km ao sul. Não só a sede:
  um quadro que mostrasse um e cortasse o outro teria o mesmo defeito que
  veio consertar.
- Botão **Catas Altas** na barra do mapa — eram sete vistas e nenhuma delas
  chegava ao terceiro município do piloto.
- Entrada em `ORDEM_LUGAR`, então a **HUD também passa a nomear** o lugar.
- Painel próprio em `TEXTOS`, com o fato desta tela: *das três sedes do
  piloto, só Catas Altas está **dentro** de uma zona de autossalvamento.*
  Medido nas fichas — Ouro Preto a 9,6 km da mancha e Mariana a 9,9 km, as
  duas com zero sirene e zero rota; Catas Altas com 3 sirenes e 33 rotas,
  porque está dentro. O nível de emergência da barragem é **lido do dado a
  cada pintura**, nunca escrito no texto: número de emergência escrito à
  mão envelhece calado.
- `testa_lugares.js` seção 8 pergunta de cada atalho a única coisa que
  importa: *depois de clicar, o lugar prometido está dentro da tela?*

### 5.2 · A ficha e a HUD passaram a saber que dia é hoje

Era o item 2.5. O que entrou: `dados/previsao.py`, `site/previsao.js`, um
pacote `previsao.js` de **8 KB**, um bloco na ficha e duas linhas na HUD.

**Por que é captura na construção e não chamada ao vivo.** Medido: a
resposta do INMET **não traz cabeçalho `Access-Control-Allow-Origin`**. Um
navegador em `wandermfernandes.github.io` não consegue chamar
`apiprevmet3.inmet.gov.br` — o CORS barra antes de sair. Chamada ao vivo
exigiria um servidor nosso no meio, e o projeto inteiro é estático e roda de
pendrive sem rede.

**A validade que se apaga sozinha.** Previsão velha é *pior* que nenhuma
previsão: "pancadas de chuva à tarde" lido três dias depois é uma frase que
mente com cara de dado. Então o arquivo grava `obtido_em` e `validade_h`, e
passada a validade o módulo **não desenha nada** — não desenha cinza, não
desenha "dado antigo", não desenha caixa vazia. Some, e a normal climática
de dez anos, que nunca envelhece, fica sozinha como era antes.

Um pendrive guardado na gaveta por um mês abre sem previsão nenhuma. É
exatamente o certo, e a seção 9 do teste adianta o relógio em cem dias para
exigir que aconteça.

**Por que isto não quebra a regra do projeto.** A regra diz que risco
inferido por nós nunca vira alerta. O aviso do INMET não é inferência nossa:
é **alerta oficial de outro órgão**, repassado com o nome do órgão em cima e
com a frase *"em emergência, a sirene e a Defesa Civil mandam mais que esta
tela"* colada embaixo.

**Dois tropeços que a fonte cobrou:**

1. O INMET **muda de forma no meio da resposta**. Os dois primeiros dias vêm
   partidos em manhã/tarde/noite; os três seguintes vêm chapados. Ler só o
   primeiro formato não dá erro — dá um arquivo com dois dias em vez de
   cinco, calado.
2. `riscos` e `instrucoes` vêm ora como lista, ora como texto, no mesmo
   endereço e no mesmo dia.

E um de desenho: a primeira versão abria os três avisos como três cartões, e
deu **900 px de aviso antes do nome da cidade** — numa página cuja razão de
existir é a primeira impressão. O texto de instrução do INMET é idêntico nos
três. Três cópias do mesmo parágrafo não avisam três vezes mais: avisam
menos, porque a pessoa aprende a pular. Agora o aviso de hoje aparece com o
risco em uma frase, a instrução fica atrás de um `<details>`, e os avisos
futuros viram uma linha só.

**Peso:** o pacote tem 8 KB porque os ícones em base64 do INMET são
descartados — a resposta crua tem 275 KB para **um** município. A primeira
carga da página não mudou: 47,9 KB.

### 5.3 · O que isto já mostra

Capturado em 7/12/2026, para os três municípios:

| | |
|---|---|
| hoje | Chuvas Intensas · Perigo Potencial · 09h–23h59 |
| 8/12 | **Tempestade** · Perigo Potencial |
| 9/12 | Tempestade · Perigo Potencial |

O dia 8 é o da apresentação.
