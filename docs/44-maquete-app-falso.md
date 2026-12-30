# 44 · A maquete — o app falso, tela por tela

> Planejamento da peça de venda pedida em 21/12/2026: **não uma apresentação que
> explica o projeto, e sim o produto pronto**, desenhado, como se já existisse.
> A pessoa olha e decide se quer, sem ler nada sobre arquitetura.

**Decisões tomadas:** 26 telas · celular com moldura · vetor plano e limpo · cinco
lugares, um risco dominante cada · entrega em PNG de alta resolução mais uma galeria.

---

## 1 · A regra que manda em tudo

> **Informar para acalmar. Nunca para assustar.**

Isso não é tom de voz, é regra de desenho, e decide cada tela:

| | |
|---|---|
| **Verde** | sabido e endereçado. **É a cor dominante da interface** |
| **Azul** | não sabemos (a lacuna). Calmo de propósito — lacuna não é perigo |
| **Âmbar** | merece atenção na hora, não medo antes |
| **Vermelho** | **só** para o genuinamente urgente. Se aparecer em toda tela, deixa de significar algo |

**Proibido no desenho:** caveira, triângulo de perigo como elemento principal, sirene
piscando, tipografia de pânico, sangue, dentes de tubarão. O risco se comunica pela
informação, não pelo susto.

**Três testes que toda tela precisa passar:**

1. **O teste do herói.** O olho bate primeiro no que acalma, não no que assusta. Na tela
   da praia, o olho vai em *“pode entrar aqui”* — não na barbatana.
2. **O teste da resposta.** Nenhum risco aparece sozinho. Se a tela mostra cobra, mostra
   também onde tem soro. *Risco sem resposta é susto.*
3. **O teste da fonte.** Toda afirmação carrega de onde veio, em letra pequena mas legível.
   É o que separa a gente de um aplicativo que chuta.
4. **O teste das duas linhas.** Um bloco de texto corrido tem no **máximo duas linhas**.
   Se a informação não cabe em duas, ela não era texto — era desenho, ficha ou número
   grande, e estava escrita por preguiça. A ressalva âmbar e a lacuna azul são as
   primeiras a querer quebrar a regra, e são justamente as que **precisam** ser lidas:
   *lacuna de quatro linhas é lacuna escondida.*

   **Este teste agora é código: `testes/testa_duas_linhas.js`.** Ele abre as 18
   páginas num navegador de verdade, mede a altura real de cada parágrafo (que é o
   único jeito de contar linhas: depende da fonte, da largura da caixa e da quebra)
   e reprova quem passa de duas. Na primeira vez que rodou, **3 das 18 páginas
   passavam** — a regra estava escrita aqui havia semanas e tinha sido quebrada em
   quinze páginas sem que nada avisasse. Regra que ninguém mede não é regra, é
   intenção.

   O teste distingue o texto que **explica** do que o produto **entrega**. Ficam de
   fora a afirmação do relatório (*"o cadastro registra 13 barragens em Mariana
   classificadas como de dano potencial alto"* tem três linhas e tem de ter: é o
   produto), a lacuna declarada, o nome da fonte, a citação de documento oficial, o
   conteúdo dentro de uma tela do app e o aviso de que nada foi validado pela Defesa
   Civil — cujo código traz, de uma versão anterior, o comentário *"nao corta
   nunca"*. Aviso de segurança pela metade é pior que aviso nenhum.

   As notas de desenho que viviam embaixo de cada tela nas cinco páginas de
   referência eram o maior infrator: parágrafos de quatro, cinco e seis linhas.
   Foram para `docs/45-por-que-cada-tela-e-assim.md` inteiras, e na página ficou a
   primeira frase com um link *por quê →*. A tela é o produto; a explicação do
   desenho é trabalho interno, e trabalho interno mora em `docs/`.
5. **O teste do mapa anônimo.** Mapa sem um símbolo e sem um nome não é mapa de lugar
   nenhum. Cruz, chapéu de formatura e alfinete são as formas que qualquer pessoa lê
   **sem legenda**, e o pedido sempre foi *“para a pessoa saber se localizar”*. Um quadro
   de 34 km de largura leva o nome dos municípios; o centro de uma cidade leva os
   símbolos dos pontos de orientação.

---

## 2 · Os cinco lugares e por que cada um

| lugar | risco dominante | o que ele prova |
|---|---|---|
| **Ouro Preto, MG** | frio e cidade tombada | que risco não é só catástrofe — é o casaco que faltou |
| **Boa Viagem, Recife** | tubarão | a história que originou o projeto: a placa na areia |
| **Pico do Itacolomi, OP** | cobra e trilha | risco → resposta no caso mais claro que existe |
| **Antônio Pereira, Ouro Preto** | barragem | o caso grave, tratado com calma e com dado real nosso |
| **Capitólio, MG** | cânon e tempo virando | risco que muda por hora, não por estação |

---

## 3 · As 26 telas

### Abertura (3)

| # | tela | o que tem desenhado |
|---|---|---|
| 1 | **Busca** | “Pra onde você vai?”, campo, e três lugares sugeridos com miniatura |
| 2 | **Datas** | calendário curto; ao escolher julho, já aparece o aviso do frio |
| 3 | **Cartão do lugar** ✅ | o selo do bicho que acalma, e 5 cartões de risco com resposta |

### Ouro Preto — frio e cidade tombada (4)

| # | tela | o que tem desenhado |
|---|---|---|
| 4 | **O que levar na mala** | lista com ícones: casaco, calçado fechado, capa de chuva, lanterna |
| 5 | **O frio, mês a mês** | barras dos 12 meses com noites abaixo de 15 °C — julho destacado |
| 6 | **Calçado para ladeira** | corte da pedra pé-de-moleque, sola certa × sola errada |
| 7 | **Mapa das ladeiras** | planta do centro com as ruas mais íngremes em gradiente |

### Boa Viagem — tubarão (4)

| # | tela | o que tem desenhado |
|---|---|---|
| 8 | **Mapa da praia** ✅ | faixa verde protegida, linha dos recifes, barbatanas além |
| 9 | **Manual: entrar no mar** | 4 passos — maré, recife, horário, criança |
| 10 | **O histórico, sem pânico** | linha do tempo 1992→hoje, incidentes por década |
| 11 | **Se precisar de médico** | as 11 unidades do SUS do bairro, por tipo e horário — e sem mapa, porque quatro têm o ponto errado no cadastro (§4.6) |

### Pico do Itacolomi — cobra e trilha (4)

| # | tela | o que tem desenhado |
|---|---|---|
| 12 | **Mapa da trilha** | o percurso, o trecho de mata fechada marcado, símbolo de cobra, horários |
| 13 | **Manual: picada de cobra** | o que fazer em 5 passos **e o bloco vermelho do que NUNCA fazer** |
| 14 | **O que levar na trilha** | bota, calça, água, lanterna, carregador — com o porquê de cada |
| 15 | **Onde tem soro** | mapa com a unidade designada, distância e tempo — não o hospital mais perto |

### Antônio Pereira — barragem (5)

| # | tela | o que tem desenhado |
|---|---|---|
| 16 | **Onde estão as barragens** | as três no mapa, a mancha de cada uma em cor própria, e você |
| 17 | **O cartão que acalma** | a distância, a altura acima da mancha, o número com fonte |
| 18 | **Se a sirene tocar** | 4 passos, rota ao ponto de encontro, o que levar, o que deixar |
| 19 | **O ponto de encontro** | mapa com o ponto público oficial, a 0,6 km, e o caminho a pé |
| 20 | **A sirene** | onde está (293 m), como soa, quando é teste |

### Capitólio — cânon e água (3)

| # | tela | o que tem desenhado |
|---|---|---|
| 21 | **Mapa do cânon** | paredões, zona de aproximação de barco, trecho de desprendimento |
| 22 | **Se o tempo virar** | o que fazer no lago — e o aviso do INMET repassado e atribuído |
| 23 | **Condição de hoje** | aberto/fechado, vento, última atualização |

### Transversais (3)

| # | tela | o que tem desenhado |
|---|---|---|
| 24 | **Emergência** | números gigantes, por país, **funciona sem internet** |
| 25 | **O que não sabemos** | as lacunas do lugar, em azul calmo, cada uma com “conte pra nós” |
| 26 | **A aula** | o produto de escola: uma categoria de risco, com o mapa da cidade dentro |

✅ = já desenhada e aprovada.

---

## 4 · Os mini-manuais, que são o coração

Cada manual é **uma tela, sem rolagem**, com no máximo 5 passos e um bloco do que **nunca**
fazer. São o que a pessoa salva no celular antes de viajar.

**Manual de picada de cobra** — o mais importante, e o que mais contraria senso comum.
O conteúdo abaixo é o do **Ministério da Saúde**, conferido na origem
(`gov.br/saude` → animais peçonhentos → primeiros socorros):

> **Faça:** repouso até chegar ao pronto-socorro · se foi braço ou perna, mantenha essa
> parte **elevada** · tire anéis, pulseiras, fitas amarradas e calçados apertados · lave
> com água e sabão **se isso puder ser feito sem atrasar o atendimento** · se tiver foto
> do animal, mostre à equipe; ou descreva-o.
>
> **NUNCA:** amarrar nem usar torniquete · cortar, queimar, espremer ou tentar sugar a
> peçonha · aplicar pó de café, álcool, terra, folhas ou fezes no local.

> **Regra de responsabilidade:** todo manual com conteúdo de saúde leva, em rodapé fixo,
> a frase *“isto não substitui atendimento médico — ligue 192”*. Nenhum manual inventa
> procedimento: cada passo tem de sair de fonte oficial citada, e os que não saírem
> **não entram**.

### 4.1 · O que conferir na fonte mudou

A regra acima não é enfeite. Aplicada, ela corrigiu três coisas — duas no texto de um
manual e uma no **desenho de uma tela inteira**.

**No manual de cobra, duas correções.** A primeira: eu ia escrever *“não dê bebida
alcoólica”*, que é folclore de primeiros socorros. O texto oficial fala em **não aplicar
álcool no local da picada**, que é outra coisa. A segunda: eu ia escrever *“não mate a
cobra para levar”* como proibição; o oficial resolve isso pelo lado positivo —
**fotografe ou descreva** — e a tela hoje diz, com todas as letras, que não precisa matar.

**Na tela 22, a mudança foi de desenho.** Ela ia ser *“se o tempo virar no lago”*, um
manual de passos. Procurando a fonte, o achado foi que **não existe orientação oficial
publicada de o que fazer se o tempo virar durante um passeio em Capitólio** — e ainda:
em 8 de janeiro de 2022, quando o paredão caiu sobre as lanchas, **o alerta de chuva
forte já tinha saído**. A informação existia e não chegou a quem estava no barco.

Diante disso havia duas saídas: inventar o procedimento, que a regra proíbe, ou mudar a
tela. Mudamos. A tela 22 virou **“Antes do passeio de lancha”** e mostra:

- o que o Estado **efetivamente colocou em pé** — estudo geológico dos cânions concluído,
  **análise diária por geólogo**, obra de contenção, capacete a bordo, restrição de som
  mecânico (vibração abre trinca), Rede Integrada de Proteção ao Turismo nos três
  municípios. Fonte: Agência Minas / Secult-MG, plano “Reviva Capitólio”;
- o **aviso do INMET repassado**, dito na própria tira que é do INMET e não nosso;
- e a **lacuna declarada**: não há regra publicada de distância mínima entre o barco e o
  paredão. Não encontramos esse número, e a tela diz isso.

Essa tela é a melhor prova de que a regra funciona: o produto ficou **mais** convincente
por não ter inventado o passo que faltava.

**Na tela 9, a fonte deu mais do que eu tinha.** O comunicado do **Cemit** publicado pela
Semas-PE traz a lista inteira de condições em que não se deve entrar na água, e o
enquadramento positivo — **piscinas naturais protegidas por recifes, na maré baixa**. A
tela usa a lista dele, item por item, e a maré virou um gráfico, porque em Boa Viagem é a
maré que decide.

Os outros manuais previstos: **se a sirene tocar** (feito), **frio e hipotermia em cidade
serrana**.

### 4.2 · O que a fonte mudou nos mapas

A etapa 2 repetiu o mesmo efeito da etapa 1, agora em desenho: **em três das seis telas,
ir à fonte mudou o que o mapa mostra.**

**Tela 12 — a regra das 11h não era nossa, e é ela que decide o dia.** A tela ia ser
“quanto falta subir”. O IEF publica, na página do Parque Estadual do Itacolomi, que para
a Trilha do Pico é **“permitido saída até as 11hs, por questões de segurança”** — e que o
parque abre das 7h às 17h, com credenciamento até as 16h. Essa frase é mais útil do que
qualquer número nosso, e virou o título do cartão. Os números que o projeto acrescenta
ficam embaixo: **+357 m de subida acumulada**, de 1.470 a 1.761 m, calculados sobre a
grade de elevação.

E aqui apareceu uma **lacuna que a tela declara em vez de esconder**: o IEF diz que a
trilha tem **6 km** a partir do Centro de Visitantes; o mapa colaborativo tem **3.846 m**
traçados. A diferença não é erro de medida — é o mapa que **acaba antes do cume**. A tela
marca o ponto onde o traçado termina, com a frase *“o mapa acaba aqui”*, e diz quanto
falta. Um app que desenhasse a linha até o pico estaria inventando o traçado.

**Tela 15 — a pergunta mudou de “onde é o hospital” para “esse hospital tem o soro”.**
O Ministério da Saúde publica, estado por estado, a lista de **hospitais de referência
para acidentes por animais peçonhentos**, com o soro que cada um tem. Lemos o PDF de
Minas (publicado 03/07/2026, atualizado 24/07/2026) e gravamos em
`dados/mapa/soro-mg.json`: **293 unidades em 288 municípios**, cada uma com CNES,
endereço, telefone e a lista de soros.

Cruzado com a malha do IBGE, o dado diz o seguinte sobre Minas Gerais:

| | |
|---|---|
| municípios do estado | **853** |
| com unidade de referência | **283** |
| **sem nenhuma** | **570 (67%)** |
| que tratam jararaca (têm botrópico) | **172** |
| unidades que **não** tratam jararaca | **112 de 293** |
| unidades que só têm escorpiônico | **94** |

Para os nossos cinco lugares: **Ouro Preto** tem a Santa Casa, com seis soros, a **5,82 km
da portaria do Itacolomi**; **Mariana** tem o Monsenhor Horta, com os mesmos seis;
**Capitólio** tem a Santa Casa da Caridade, mas **só com escorpiônico**; e **Catas Altas
não tem nenhuma unidade**. Nenhum desses quatro fatos aparece num mapa de hospitais
comum — todos aparecem nesta tela.

**Erro na fonte, registrado e não corrigido em silêncio.** O PDF do Ministério escreve
“João Molevade”, “Martinho Campo”, “Ipaiçu”, “São José de Safira”, entre outros. O
registro guarda **as duas grafias** (`municipio`, como está na fonte, e `municipio_ibge`,
como o IBGE escreve) e marca `suspeito` o que não bateu — **20 dos 293**. Publicar um
registro “limpo” que a fonte não tem seria inventar conferência.

**Tela 21 — a lacuna virou o motivo de não desenhar.** Em Capitólio não existe **distância
mínima publicada entre a lancha e o paredão**. A tela podia desenhar uma faixa de
aproximação “de segurança” e ficaria bonita; desenhá-la daria a um palpite nosso cara de
norma. **Não há zona nenhuma desenhada ali**, e a tira azul diz por quê. É a mesma decisão
da tela 22, agora em geometria.

E o desenho também declara de onde vem: **a margem do lago é nossa**, traçada a 763 m na
grade de elevação, e o rodapé diz isso — não é o contorno oficial do reservatório. (A
primeira tentativa, a 761 m, saiu um rabisco retilíneo no braço leste: a curva passava no
meio da lâmina, porque a grade lê de 759 a 762 m ali. 763 m é a primeira cota acima de
toda a faixa de ruído. Está anotado em `NIVEL_FURNAS`, em `dados/maquete_geo.py`.)

**O que não mudou, e é bom que não tenha mudado.** As telas 16, 19 e 7 saíram do banco que
já existia — mancha do PAEBM por barragem, ponto de encontro **público** a 0,6 km, e as
614 ladeiras de Ouro Preto com mediana de 9,7% de inclinação. A etapa 2 não precisou
captar nada novo para elas.

### 4.3 · O que a fonte mudou nos dados

A etapa 3 é a das listas e dos gráficos — teoricamente a mais rápida, a que só
“formata o que já temos”. Foi a que mais mudou de conteúdo depois de ir à fonte, e por
um motivo que vale registrar: **número sem fonte é fácil de escrever, e é por isso que
ele se escreve sozinho.** Três itens de lista caíram nesta etapa por não terem número
próprio, e um achado novo reescreveu uma tela inteira.

**A série oficial de incidentes com tubarão existe, planilha por planilha — e ninguém
a mostra assim.** A tela 10 ia usar o número que o projeto já trazia de fonte
secundária (“25 incidentes desde 1992”). A página do **Cemit** (Comitê Estadual de
Monitoramento de Incidentes com Tubarões, da Semas-PE) linka, em “Dados de Incidentes”,
uma pasta com **as planilhas do registro inteiro**, incidente a incidente. Baixadas e
lidas (`dados/tubaroes_cemit.py`, só biblioteca padrão), elas dizem:

| | |
|---|---|
| Pernambuco, desde 1992 | **84 incidentes, 27 mortes** |
| todas as 27 mortes | **na Região Metropolitana do Recife** |
| Boa Viagem | **25 incidentes, 11 mortes** |
| Boa Viagem por década | **1990s 17 · 2000s 5 · 2010s 2 · 2020s 1** |
| anos **sem nenhum** incidente em Boa Viagem | **20 dos 35** |
| último em Boa Viagem | **1º de junho de 2026 — banhista, 19 anos, sobreviveu** |
| Pernambuco em 2026 (até 01/06) | **4 — o ano anterior tão cheio foi 2006** |

A tela mostra **as duas metades**. Contar só a queda venderia tranquilidade; contar só o
incidente de junho venderia medo. O gráfico é **por ano e não por década** justamente
para os anos vazios aparecerem como traço no chão: *“20 dos 35 anos sem nenhum”* é a
frase mais tranquilizadora da tela, e ela só se enxerga se o zero for desenhado.

**O que foi apagado de propósito.** A planilha do Cemit traz **nome da vítima** e
**descrição da lesão**. Nenhum dos dois entra no nosso banco: iniciais com data e praia
identificam uma pessoa, e descrição de lesão é gráfica — quebraria “informar para
acalmar” na primeira linha. O arquivo `dados/mapa/tubaroes-pe.json` guarda os 84
registros com as duas colunas marcadas `NOME_NAO_GUARDADO` e `LESAO_NAO_GUARDADA`, e a
tela diz ao leitor que elas existem e que não as guardamos.

**Tela 6 — a norma que não se aplica ficou de fora, e isso mudou a tela.** A tela ia ser
“sola certa × sola errada”. Procurando a fonte, o achado foi que **não existe
recomendação oficial publicada de calçado para o calçamento de pedra de Ouro Preto** —
nem do IPHAN, nem da prefeitura, nem do Ministério do Turismo. Pela regra do projeto
isso tira o desenho da tela: desenhar a sola “certa” seria inventar norma.

Havia a saída fácil de usar a **NBR 9050** como régua (ela limita rampa a 8,33%). **Foi
recusada:** a norma trata de *rampa*, não da inclinação longitudinal de uma rua — a
própria cartilha de calçadas da Prefeitura de São Paulo diz que a faixa livre acompanha
a rua “independentemente de sua inclinação”. Citá-la faria o leitor concluir que Ouro
Preto descumpre uma regra que não se aplica a ela.

O que sobrou é melhor do que o que ia ser: **o que a rua é**, medido por nós, traduzido
para a unidade que o corpo entende. A mediana de 9,7% virou **“sobe 0,97 m a cada 10 m
que você anda”**; a mais íngreme, **5,9 m a cada 10**. O desenho da rampa está **em
escala de verdade** — o ângulo na tela é o ângulo da rua — e o calçamento aparece
**visto de cima**, que é como quem anda o vê, porque é a junta aberta entre uma pedra e
outra que torce o tornozelo. E a lacuna fica escrita: *“não dizemos qual calçado usar”*.

**Tela 20 — a sirene tinha resposta publicada, e era melhor que a nossa.** As duas
perguntas do plano (“quando é teste” e “como soa”) estão respondidas em comunicado da
própria operadora: o teste é no **primeiro sábado do mês, às 10h**, toca **música
instrumental**, e *“antes do toque é emitida uma mensagem reforçando que se trata de um
teste”* — com a frase explícita de que *“não é necessária nenhuma ação por parte dos
moradores da região ou por quem escutar o sinal sonoro”*. Isso é exatamente o oposto do
susto que uma sirene no mapa costuma causar, e virou o selo do bicho no topo da tela.

A terceira pergunta **não tem resposta publicada**: como soa o toque de verdade. A
empresa descreve o comissionamento de sirene nova como *“som real de emergência”* de
cerca de sete minutos, e não descreve o som. A tela diz isso, em vez de descrever de
memória.

**Tela 23 — a tela que responde ao achado da 22.** Em 8 de janeiro de 2022, em Capitólio,
o alerta de chuva forte **já tinha saído** e não chegou a quem estava no barco. A tela 23
não dá veredito de “cânions abertos ou fechados” — **ninguém publica isso**, e inventar
um semáforo seria assumir uma decisão que é do condutor da embarcação. Ela faz a única
coisa que faltava: põe o aviso que existe na frente de quem vai embarcar, **com o nome
do INMET, na cor que o próprio INMET publica, e com a hora da captura**. No dia em que
foi capturada (21/12/2026, 17:10 UTC) havia aviso de **Tempestade / Perigo**, das 12h às
23h59, com ventos de 60 a 100 km/h.

**Três itens de lista caíram por não terem número próprio.** “Remédio de uso contínuo”,
justificado por “169 noites frias por ano” — número real, assunto nenhum a ver. “Calça
comprida contra picada de cobra”, que é recomendação de saúde e **não achamos a fonte
oficial publicada**; virou *“saber onde está o soro, antes de subir”*, com os 5,8 km da
portaria do Itacolomi até a Santa Casa, que tem os seis soros. E “capa de chuva”, que
estava justificada com a chuva de **dezembro** numa mala de **julho**.

Esse último caso virou o melhor item da etapa. Em julho chovem **9 mm**; em dezembro,
**249 mm**. Então a capa de chuva entra na lista **do lado contrário**: *“capa de chuva
pode ficar em casa”*, em cinza, com o número do mês escolhido. **Dizer o que não é
preciso levar é informação tão útil quanto a outra** — e é o que prova, na tela, que a
lista foi calculada para a data da viagem e não escrita uma vez.

**Um empate que quase foi escondido, duas vezes.** Julho e agosto empatam em **30 noites
abaixo de 15 °C**; o desempate é a mínima média (11,3 °C em julho). O gráfico rotula
**os dois**, e a frase explica o desempate. Em Boa Viagem, 1994 e 1998 empatam em quatro
incidentes, e os dois são rotulados pelo mesmo motivo. Rotular só um faria o empate
desaparecer — e o empate é parte do dado.

**Onde os números moram.** Nenhum número é digitado nas telas. `dados/maquete_dados.py`
lê o banco e escreve `site/maquete/dados/telas.json`; `site/maquete/dados.html` só
formata. Durante a escrita, um cartão chegou a dizer “sirene a 400 m” contra os “293 m”
do mapa da etapa 2 — a tela de dados tinha **refeito a conta de distância** a partir de
uma âncora diferente. A correção não foi ajustar a conta: foi **a tela de dados passar a
ler as distâncias que o mapa já mediu**, em `site/maquete/geo/ap-ponto.json`. Dois
lugares calculando a mesma coisa é um lugar a mais para divergir.

**E uma correção no banco, achada por causa de uma tela.** Montando a tela 20 (“quantas
sirenes há aqui?”), o banco respondeu **25 em Antônio Pereira**, onde há **13**. O
consolidador do PAEBM não deduplicava: a mesma sirene física aparece no plano de mais de
uma barragem, e cada aparição virava uma feição. Corrigido em
`dados/consolida_paebm.py`: o total do projeto caiu de **61 para 41 sirenes**, Santa Rita
Durão de 13 para 7, e os pontos de encontro de 35 para 28. **Uma sirene é uma sirene,
mesmo aparecendo em dois planos.**

---

### 4.4 · A revisão visual, e o que ela derrubou

Passagem por **todas** as telas já feitas, atrás de parágrafo que podia virar desenho.
O que saiu e o que entrou no lugar:

| tela | saiu | entrou |
|---|---|---|
| 5 · frio | parágrafo de três linhas | **31 pontos**, 30 cheios e 1 vazio, e três fichas |
| 6 · ladeira | ressalva e lacuna coladas num bloco de cinco linhas | dois blocos de duas linhas, âmbar e azul |
| 7 · ladeiras (mapa) | um balão de nome solto, 30 px fora do lugar | **8 símbolos** de orientação + o nome dentro do `<svg>` |
| 10 · tubarão | grade de 35 pontos que lia ao contrário | colchete anotado sobre o próprio gráfico |
| 17 · barragem | ficha de três linhas | **o corte do vale desenhado**, mostrando que 4 m é pouco |
| 20 · sirene | “primeiro sábado, 10h” em prosa | **mini-calendário** com o sábado marcado |
| 21 · cânion | mapa bonito e anônimo | **nome dos três municípios** dentro do contorno |
| 1 · cartão | — | a **fileira de cinco sinais**, do produto de verdade |
| 2 · praia | **três** barbatanas | **uma** barbatana, e a fonte corrigida para o Cemit/Semas-PE |
| 9, 13, 18, 22 · manuais | quatro lacunas de quatro linhas | as mesmas lacunas em duas |

Duas coisas mudaram de verdade, e não só de forma:

- **A fileira de sinais (tela 1)** é a peça que dá *a resposta antes da explicação*:
  `Frio · CASACO`, `Barragem · LONGE`, `Cobra · NÃO SABEMOS`. O azul da lacuna vem na
  **mesma fileira** que os outros, e não escondido no rodapé. É a peça do produto de
  verdade (`.sinais`, em `site/index.html`), trazida para a maquete.
- **As três barbatanas viraram uma.** Três barbatanas na água não são símbolo de mapa:
  são a cena do filme. Além de assustar — o que o item 1 desta seção proíbe —, mentiam
  sobre o dado que a própria maquete publica na tela 10: 25 registros em 35 anos, 20
  deles sem nenhum.

E uma correção de enquadramento que valia a pena registrar: a cena do mapa das ladeiras
era centrada na Praça Tiradentes, o que jogava a praça e as sete igrejas e museus em
volta para **trás do cartão flutuante**. O mapa mostrava o mato do alto do morro e
escondia a cidade. A câmera desceu 390 m; o centro histórico inteiro passou a cair na
faixa que a pessoa vê.

### 4.5 · A entrada e a saída, e o que elas obrigaram a mudar

As cinco telas desta etapa não mostram risco nenhum. São a porta (1 e 2) e o que o
produto é quando ninguém está olhando um risco específico (24, 25, 26) — e, por isso
mesmo, foram as que mais exigiram decisão.

| tela | o que mudou, e por quê |
|---|---|
| **1 · Pra onde você vai?** | A sugestão não lista nome de cidade: lista o **número** da tela que ela abre, na cor da marca e em fonte de título, com o nome em cinza por cima. Um app que sugere "Ouro Preto, MG" é igual a todos; um que sugere "30 das 31 noites de julho abaixo de 15 °C" já respondeu antes de ser aberto. |
| **2 · Quando você vai?** | As doze colunas **são** o gráfico e o seletor ao mesmo tempo: a altura de cada mês é quantas noites dele ficam abaixo de 15 °C. Escolher a data muda a mala na mesma tela. |
| **24 · Emergência** | É a única tela que, se estiver errada, mata — e por isso a única que mostra a **citação literal** da página oficial, e não só o nome da fonte. Quem desconfia confere a frase sem sair da tela. |
| **25 · O que não sabemos** | Uma barra só, com os 43 riscos do catálogo repartidos. O azul (o que falta) ocupa mais que o âmbar (o que entregamos), e é de propósito. |
| **26 · A aula** | O que separa isto de uma cartilha é uma coisa só: o mapa é o da cidade do aluno e os números são os dela. |

**O que a etapa derrubou:**

- **"12 a 18 de julho · 6 dias"** saiu da tela 2. Era invenção em dois sentidos: a semana
  não sai de fonte nenhuma, e 12 a 18 são sete dias, não seis. O seletor passou a ser
  mensal, porque o dado é mensal, e o número de dias vem do banco.
- **O símbolo de trilha** era um triângulo com uma barra atravessada — a forma exata do
  aviso de perigo de estrada, que a §1 proíbe como elemento principal. Virou duas
  montanhas com um vale.
- **Três lacunas gastavam três linhas** (as telas 1, 24 e 26). Lacuna de três linhas é
  lacuna escondida: foram reescritas no banco, não no HTML, e agora cabem em duas.
- **O rodapé da tela 25** citava o caminho de um arquivo do repositório. Isso é nota de
  quem escreve o código, não de quem lê a tela.
- **O mapa da aula** não tinha símbolo nem nome: falhava no teste 5 da §1. Ganhou uma
  chave de três formas e três palavras, e a câmera foi centrada no ponto do aluno, que
  antes raspava a borda de baixo.

**Uma pendência que se resolveu sozinha:** `cobertura-riscos.json` parecia desatualizado —
lista `onde-tem-soro` e `ladeira-ingreme` como "caberia no mapa, falta o dado" depois de
as duas terem virado tela. Regerado, dá exatamente o mesmo resultado, e está certo: as
duas viraram tela **da maquete**, não camada do mapa de produção. O balanço da tela 25
conta o produto, não o protótipo.

**A lacuna que esta etapa não fechou — e que a etapa seguinte fechou pela metade:** no dia
21/12 os números 190 e 193 continuavam sem citação literal em página oficial, e a tela 24
publicava só o 192. Ver §4.6.

### 4.6 · A tela 11, e os dois números que entraram no banco

Esta seção fecha a maquete: com a tela 11, as 26 telas existem.

**O que destravou.** O CNES e cinco sites estaduais de PM e Bombeiros estavam fora do
alcance da rede desta sessão. Liberados em 22/12, duas coisas que estavam paradas saíram
no mesmo dia.

**190, 193 e 197 entraram no banco.** A frase apareceu em três páginas oficiais:

| fonte | o que diz, literalmente |
|---|---|
| PMPE | "EMERGÊNCIA POLICIAL LIGUE 190" |
| CBMMG | "Em caso de emergência ligue 193. O CBMMG atua 24h em todo o estado de Minas Gerais." |
| Governo de MG | "Acionamento central do 190 ( Polícia Militar ), 197 ( Polícia Civil ) e 193 ( Corpo de Bombeiros Militar ) pela internet." |

Ficou a terceira, por duas razões. Ela atribui os três de uma vez, numa citação só, então
nenhum número pode sair da tela sem o serviço junto. E as duas primeiras, embora usem o
verbo que a tela usa — "ligue" —, são de estados diferentes: publicar o 190 de Ouro Preto
citando a Polícia Militar de Pernambuco seria estranho na cara de quem lê.

**A lacuna encolheu; não sumiu.** A fonte é estadual, e 190, 193 e 197 são números
nacionais. Isso basta para publicar — página oficial, citação literal, número dentro da
citação — e não basta para calar. A tela 24 agora mostra os quatro números do Brasil e
diz, em azul, que os três últimos vieram do portal de Minas e não de uma página federal.
Com isso a contradição com as telas 9 e 22, que imprimem "Emergência: 193" no rodapé dos
manuais, está resolvida: agora o 193 tem citação.

**A tela 11 é a única tela de lugar sem mapa, e é de propósito.** O CNES traz latitude e
longitude. Em Boa Viagem, de 11 unidades do SUS, uma não tem coordenada nenhuma e três
caem a quilômetros do bairro que o próprio cadastro declara — uma delas a 20 km, em outro
município. O campo `bairro` diz BOA VIAGEM; o par lat/lon diz outra coisa.

Desenhar os onze alfinetes mandaria quatro pessoas para o lugar errado com cara de
certeza. Esconder as quatro seria mentir por omissão. A tela dá o **endereço**, que o
cadastro acerta, marca as quatro com "sem ponto no mapa", e diz o número na lacuna azul.

Duas decisões menores que valem o registro:

- **A lista não é dos cinco primeiros.** A ordem do captador põe urgência antes de tudo, e
  cortar os cinco primeiros daria dois hospitais, uma ambulância e um centro de saúde
  mental — nenhum posto de saúde. Para quem mora no bairro o posto é a resposta mais
  provável, e ficaria de fora por ser o que menos urge. A tela escolhe por **tipo**: quem
  atende sem hora marcada, mais os postos. Os outros seis viram uma linha de contagem.
- **Os nomes ficam sem acento, como o Ministério grava.** "Gracas", "Anizio". Acentuar
  seria adivinhar nome próprio alheio, e é o nome da placa da porta que a pessoa procura.

**Licença:** o portal do CNES não declara licença, termos de uso nem aviso de direitos em
página nenhuma — conferido na origem. Vale o mesmo raciocínio já aplicado à lista de
hospitais de referência para animais peçonhentos: ato administrativo publicado, logo
`FATO_PUBLICADO`. A linha que não atravessamos: não baixamos o cadastro inteiro, não o
redistribuímos, não o oferecemos como base. Onze linhas de um bairro, com o nome do órgão
em cima, é citação de registro público.

**O que ficou mesmo de fora:** a distância de cada unidade até a areia. Os três espelhos
do Overpass e o Nominatim estavam fora do ar, e sem um ponto de referência de fonte
confiável a distância seria número inventado. A tela não tem "a 1,2 km" — tem o endereço.

### 4.7 · A galeria, e os cinco números que ela pegou mentindo

A galeria (`site/maquete/index.html`) é a peça de venda: rola de cima a baixo, põe as 26
telas em sete fileiras na ordem em que a pessoa as encontra, e termina em três provas e
quatro recusas. Obedece à regra das duas linhas como as telas obedecem, e **não escreve
número nenhum** — a barra do topo, os cinco cartões de lugar e as três provas saem todos
de `telas.json`.

Ela fez uma coisa que nenhuma etapa anterior tinha feito: **pôs as telas lado a lado.** E
lado a lado, cinco números que estavam escritos à mão na tela 3 apareceram errados — a
tela de vitrine, a primeira que o cliente olha, a única que ninguém tinha mexido desde a
etapa 0.

| o que a tela 3 dizia | o que a fonte diz | por que estava errado |
|---|---|---|
| `12 a 18 de julho · 6 dias` | `Julho` | a semana não saía de fonte nenhuma, e 12 a 18 são **sete** dias |
| `24 das 31 noites` · `normal de 1991–2020` | `30 das 31` · `2015-2024` | a série de clima mudou e o HTML não soube |
| `Socorro a 8 minutos` · `a 1,4 km` | `Hospital aberto 24 horas` · `2,5 km` | os quatro números estavam debaixo de "CNES · Ministério da Saúde" e **nenhum saiu do CNES** |
| `Duas farmácias até meia-noite` | *(removido)* | não há fonte |
| `3 barragens num raio de 25 km` | `4 barragens` | escrito antes de a quarta (Xingu, 24,5 km) entrar no banco |

**A causa é uma só, e vale anotar:** `referencia.html` foi a primeira tela da maquete e
nasceu com os números no HTML, antes de `maquete_dados.py` existir. Todas as telas feitas
depois leem o banco; essa continuou escrevendo de memória. Não foi corrigida trocando 24
por 30 — foi corrigida **tirando os números de lá**: as cinco linhas agora leem
`telas.json` pelas classes `r-frio`, `r-socorro-*`, `r-soro` e `r-barr`, e o valor antigo
fica no HTML só como o que se vê abrindo o arquivo sem servidor.

**O que entrou no banco por causa disso:**

- `dados/mapa/socorro-ouro-preto.json` — a Santa Casa pelo CNES, captada com o modo novo
  `postos_cnes.py --unidade <id> --ref "lat,lon,nome"`. Ele confere uma unidade sozinha
  contra um ponto que já temos de outra fonte, porque uma unidade não tem mediana de
  bairro para comparar. **O CNES põe a Santa Casa a 33,9 km de onde o OpenStreetMap a
  põe** — o mesmo defeito de cadastro da §4.6, agora medido numa unidade só.
- `maquete_dados.py` ganhou `socorro()` (junta o fato do CNES ao lugar do OSM),
  `barragens_perto()` (conta as estruturas do banco a 25 km da Praça Tiradentes) e
  `_km_entre()`. `frio()` ganhou `mes_mais_frio.longo` e `limiar_c`, para que "julho" e
  "15 °C" também parem de ser digitados.

**As duas decisões de redação:**

- A distância sai **em linha reta, e a tela diz isso**. Em Ouro Preto não é preciosismo:
  2,5 km de linha reta e 2,5 km de ladeira são experiências diferentes, e quem sobe sabe
  disso melhor do que nós.
- O manual de cobra (tela 13) **perdeu a distância em vez de ganhar a certa**. Quem lê
  aquele manual está na trilha do Itacolomi, não na Praça Tiradentes; dar os 2,5 km ali
  seria trocar um número inventado por um número certo no lugar errado. Ficou "o soro fica
  na Santa Casa de Ouro Preto", e a tela 15 dá o resto.

**O que a galeria ligou:** o site ganhou uma terceira aba, **"O que vem aí"**, em
`index.html` e `mapa.html`. O rótulo não é "Maquete" porque quem chega não sabe o que é
uma maquete; "o que vem aí" diz a mesma coisa e avisa que aquilo ainda não funciona.

**Dívida que fica anotada:** `manuais.html` ainda tem marés e janela de chuva escritas à
mão nas telas 9 e 22 (ilustrativas de "hoje"), e `referencia.html` tem o selo "nenhuma
mancha oficial alcança o centro histórico", que é a tese do `docs/41` e não foi recalculada
aqui. Nenhuma das duas está em conflito visível com outra tela — foi só isso que esta
etapa resolveu.

---

## 5 · Como as imagens são feitas

Cada tela é desenhada em vetor, renderizada num navegador de verdade e exportada em PNG a
**2× (780 × 1688 px)**. A saída é imagem — o desenho preciso é só o jeito de conseguir
qualidade e consistência em 26 peças.

- `site/maquete/base.css` — a linguagem visual: moldura, cores, tipos, componentes
- `site/maquete/*.html` — as telas
- `site/maquete/telas/*.png` — a entrega
- `site/maquete/index.html` — a galeria para apresentar (§4.7)

**Dado nas telas:** sempre que existir no banco, é real (altitude, mancha, sirene a 293 m,
ponto de encontro a 0,6 km, telefones). O que ainda não captamos entra como **ilustrativo
e marcado como tal no documento** — nunca apresentado ao cliente como medido.

---

## 6 · Ordem de produção

| etapa | telas | estado |
|---|---|---|
| **0 · Referência** | 3, 8 | ✅ feitas e aprovadas |
| **1 · Os manuais** | 13, 18, 9, 22 | ✅ feitas — 22 redesenhada, ver §4.1 |
| **2 · Os mapas** | 12, 16, 19, 21, 7, 15 | ✅ feitas — três mudaram na fonte, ver §4.2 |
| **3 · Os dados** | 4, 5, 6, 10, 14, 17, 20, 23 | ✅ feitas — a série do Cemit e três itens derrubados, ver §4.3 |
| **3b · Revisão visual** | todas as feitas | ✅ feita — menos prosa, mais desenho; ver §4.4 |
| **4 · Entrada e saída** | 1, 2, 24, 25, 26 | ✅ feitas — ver §4.5 |
| **4b · Postos e atendimento** | 11 | ✅ feita — ver §4.6. As 26 telas estão prontas |
| **5 · Galeria** | todas | ✅ feita — e pegou cinco números errados na tela 3; ver §4.7 |

---

## 7 · O que esta maquete não é

- **Não é protótipo clicável.** É imagem. Ninguém aperta nada.
- **Não promete prazo de produto.** São 26 telas de venda, não 26 telas construídas.
- **Não substitui o banco.** O que a maquete desenha, a captação ainda tem que ir buscar —
  e a conta de quanto custa cada lugar continua sendo a pergunta de janeiro (`docs/43`).

> O risco desta peça é exatamente o que ela cura: ela faz o produto parecer pronto.
> Ao mostrar, dizer a frase: **“isto é o que vamos entregar; hoje temos cinco lugares e o
> motor que gera isso.”**


---

## O seletor nu, e por que uma folha única é perigosa

**28/12/2026.** Ao transformar o site inteiro na linguagem da maquete, a folha
`site/app.css` passou a ser carregada pelas dezenove páginas. Ela trazia esta
regra:

```css
h2 { font-size: 12px; letter-spacing: .2em; text-transform: uppercase }
```

Um seletor de elemento sem escopo, numa folha compartilhada, é uma **afirmação
sobre páginas que você não leu**. Esta alcançou os `<h2>` que já existiam, e
transformou

> `<h2>Onde fica a sua casa?</h2>`

— o título da primeira decisão do cenário de emergência de Antônio Pereira —
num rótulo de 12 px em caixa alta: **ONDE FICA A SUA CASA?**

A página não quebrou. Nada apareceu no console. A olho, num site de dezenove
páginas, isso passa. Quem pegou foi `testa_cenario.js`, que lê o `innerText` do
painel e procura a frase — e o `innerText` devolve o texto **já transformado**
pelo CSS, então o teste viu a caixa alta que o olho deixaria passar.

Dois aprendizados que ficam:

1. **Toda regra da folha compartilhada vive dentro de `.pag`**, que é o corpo
   das páginas que ela desenha. Os três seletores nus que sobraram — `body`,
   `img` e `a` — são deliberados e foram conferidos um a um.
2. **Teste que lê texto renderizado pega erro de CSS.** Não era essa a intenção
   de `testa_cenario.js`, e foi o que ele fez. Vale mais um teste que abre a
   página de verdade do que dez que leem o arquivo.

Na mesma passagem, outros três estragos do mesmo tipo:

| o que quebrou | por quê | conserto |
|---|---|---|
| duas folhas da ficha paga com 1175 e 1164 px, onde A4 comporta 1123 | o `app.css` troca família e corpo, e a folha era calibrada para papel | páginas de impressão não recebem a folha nem a barra |
| oito testes abrindo `index.html` à procura da ficha | a porta virou o app e a ficha ficou sem endereço | a ficha voltou como `site/ficha.html`, com aba própria na barra |
| `#22C55E` reprovado em 2,28:1 contra branco | o teste media `--verde` como cor de texto, e ele virou cor de preenchimento | o teste passou a medir as duas funções: quem escreve (`--verde-escuro`, 5,0:1) e o par tinta-sobre-verde |


---

## A troca de paleta: o verde sai, 28/12/2026

O dono do projeto pediu: *"faça um redesign e retire essa estética de cor
verde"*. Três direções foram montadas na peça de verdade — a barra, o
cartaz, os três tipos de cartão e os selos — e fotografadas lado a lado,
porque **descrever cor em texto não decide nada**: a paleta que soa bem
escrita pode ficar fria na tela. Ele escolheu **ardósia e âmbar**.

### O que a troca não podia mexer

Duas cores do app não são estética, são a chave de leitura:

| cor | o que diz | por que não muda |
|---|---|---|
| **azul** `#E0F2FE` | a lacuna — *o que ninguém respondeu* | é o diferencial do produto, e precisa ser reconhecível de longe |
| **vermelho** `#FEE2E2` | a emergência, e só ela | um vermelho que também significasse outra coisa custaria caro no único momento em que a tela importa |

Por isso a cor nova tinha de ficar **longe das duas**. Foi o que eliminou
a direção "coral e carvão", que na amostra deixou o cartão de dado
parecido com o de emergência.

### A paleta

| papel | cor | nota |
|---|---|---|
| preenchimento (selo, aba ativa, botão) | `#F59E0B` | **nunca escreve**: 2,33:1 sobre branco |
| a cor que escreve | `#B45309` | 5,02:1 no branco, 4,81 no papel, 4,51 no creme |
| fundo do cartão de dado | `#FEF3C7` | |
| a tinta por cima do âmbar | `#452006` | 6,69:1 — branco sobre âmbar dá 2,15:1 e reprova |
| base escura (barra, cartaz) | `#1E293B` | branco 14,63:1, âmbar 6,81:1 |
| o claro que escreve sobre ela | `#FDE68A` | 11,75:1 |

### O método, que é a parte reaproveitável

**A luminosidade foi preservada.** Trocar 456 cores à mão erra, porque o
que importa não é só o matiz: é quanto a cor contrasta com o que está
atrás. O conversor mexeu no matiz e na saturação e **deixou a
luminosidade onde estava** — um texto que passava continua passando, uma
linha discreta continua discreta. As cores da marca antiga tiveram
destino escrito à mão, para caírem exatamente nas da nova.

### Dois defeitos que a cor escura revelou

1. **O nome na barra estava azul de link.** `.barra .nome` é um `<a>` com
   `href` e nunca teve `color` próprio: o estilo do navegador pinta todo
   link de `#0000EE` por cima do que a barra herda. Medido:
   `rgb(0, 0, 238)`. Sobre a barra verde passava despercebido; sobre a
   ardósia gritou. O bug era **anterior** à troca.
2. **Dois cartões ficaram idênticos.** Com o verde fora, `.carta.verde`
   herdou o creme `#FEF3C7` — que já era o fundo de `.carta.amarela`.
   Dois tipos de cartão com o mesmo desenho não são dois tipos. As
   classes passaram a se chamar pelo que significam: `.carta.marca` (o
   dado) e `.carta.atencao` (o aviso, agora em laranja `#FFEDD5`).

### E as telas que ninguém tinha regerado

Quatro páginas ainda exibiam telas do **primeiro lote**, feitas em 22/12
e nunca refeitas — continuavam verdes, no desenho que o próprio dono do
projeto chamou de *"sem sal"*. Vinte e uma referências passaram para a
tela nova **do mesmo assunto**, com o `alt` junto: dois deles descreviam
*"o selo verde"*, que não existe mais. A única que ficou está no par
**antes e depois** de `redesenho.html`, onde só faz sentido sendo a
antiga — e o rótulo "hoje" virou "antes", porque hoje já não é.


---

## O que a troca de cor descobriu

A paleta nova mudou a aparência do site. O que ela fez de mais útil,
porém, foi obrigar a **medir** — e a medição achou defeitos que não
tinham nada a ver com o verde, e que estavam lá havia semanas.

`testes/testa_contraste.js`, escrito no mesmo dia, abre as dezenove
páginas, lê a cor computada de cada bloco de texto e a do primeiro
ancestral com fundo opaco, e aplica os limites da WCAG: 4,5:1 para
texto normal, 3:1 para texto grande. Na primeira execução:

| | |
|---|---|
| passaram | 1 322 |
| **falharam** | **479** |

Depois de consertar, **1 801 passaram e nenhum falhou**.

### Os quatro defeitos que não eram meus

1. **A fonte de cada número era ilegível.** `--tinta3` dava 2,52:1 com o
   verde e 2,56:1 com o âmbar. É a cor de *"Open-Meteo · normal de
   2015-2024"*, *"CNES · Ministério da Saúde"* — o crédito que a regra
   da casa exige embaixo de todo número. **Uma fonte que ninguém
   consegue ler não cumpre a regra, só parece cumprir.** Agora é
   `#5B6676`, 5,23:1.

2. **`--marca` significava coisas opostas em dois lugares.** No
   `app.css` era a cor que PREENCHE; nas páginas, herdado de quando cada
   uma era uma ilha, era a cor que ESCREVE. As duas folhas chegam na
   mesma página, e a última a definir ganha. Um elemento que pedia
   preenchimento recebia a cor de escrever e vice-versa.

3. **O nome na barra estava azul de link.** `.barra .nome` é um `<a>` e
   nunca teve `color` próprio; o estilo do navegador pinta todo link de
   `#0000EE` por cima do que a barra herda. Medido: `rgb(0, 0, 238)`.

4. **A folha do sistema vinha por último e ganhava de todas as
   páginas.** Em `relatorio.html`, que abre em tema escuro, o
   `body{color:var(--tinta)}` do sistema vencia o `body{color:var(--ink)}`
   da página: texto quase preto sobre fundo quase preto, **1,02:1**. A
   página inteira ilegível, e ninguém tinha visto. Uma folha base vai
   primeiro; cada página especializa.

### A regra que custou quatro tentativas

Quatro vezes nesta sessão eu troquei um "cinza claro demais" por um
escuro e tive de desfazer, porque o cinza estava sobre fundo escuro e
funcionava. **Não existe "a cor certa"; existe o par.** A mesma marca
tem duas pontas:

| | no claro | no escuro |
|---|---|---|
| neutro | `#5B6676` | `#C6CACF` |
| marca | `#B45309` | `#FBBF24` |
| laranja | `#9A4607` | `#FDBA74` |

E uma cor no meio da escala não serve para nada: o azul `#257DE0`
levava branco a 4,13:1 e tinta escura a 3,73:1 — **nenhuma das duas
passa, e não há tinta que resolva**. Foi substituído por `#1B5FAC`.

### Por que isto importa num produto de risco

O texto que estava ilegível não era decoração. Era a fonte de cada
número — a coisa que separa este app de um boato. Dizer *"4 m acima da
mancha"* sem que ninguém consiga ler *"PAEBM · classe H5"* embaixo é
pedir confiança sem mostrar de onde ela vem.


---

## A galeria aponta para o redesenho

Abrindo o site depois da troca de paleta, a galeria principal ainda
mostrava as **30 telas do primeiro lote, em verde**. O site estava
metade numa cor e metade na outra.

Os programas que desenhavam aquelas telas não existem mais — foram
substituídos pelos do redesenho (`telas_redesenho*.js`). Não havia como
regerá-las na paleta nova, e refazê-las seria refazer um desenho que já
foi refeito.

As 49 do redesenho cobrem tudo o que as antigas mostravam **e mais**:
oito lugares fora do Brasil, os mapas de cada risco, o deslizamento de
Petrópolis, a onda de calor de Manaus. Então a galeria passou a apontar
para elas, em **onze jornadas**:

| jornada | telas |
|---|---|
| A porta | 4 |
| Ouro Preto, MG | 6 |
| Boa Viagem, Recife | 4 |
| Pico do Itacolomi | 5 |
| Antônio Pereira, Ouro Preto | 6 |
| Capitólio, MG | 2 |
| Petrópolis, RJ | 4 |
| Fora do Brasil | 8 |
| Manaus, AM | 2 |
| Em qualquer lugar | 5 |
| O que sustenta tudo isso | 3 |

As 30 antigas ficam no único lugar onde ainda fazem sentido: o par
**antes e depois** da página do redesenho.

Dois rótulos tiveram de mudar junto, e é um lembrete de como texto
digitado envelhece: o título dizia *"As 26 telas"* e o contador dizia
*"jornadas, de cinco lugares"*. O título agora sai da conta
(`total`), não de um número escrito à mão.


---

## O degrau, e o teste que mentia

O dono do projeto abriu a porta do site e disse uma palavra:
**"desalinhado"**. Os dois celulares do cartaz estavam em degrau — o
segundo 26 px mais baixo que o primeiro.

O degrau era de propósito, para dar profundidade. Mas não funciona
aqui: são **duas telas do mesmo app, lado a lado, para comparar**. A
comparação se faz pela linha — a barra de status de uma na altura da
outra, a barra de abas de uma na altura da outra. O degrau quebra as
duas linhas de uma vez, e o olho lê erro, não estilo.

Alinhados: topo 129, base 570, nos dois. O mesmo degrau existia em
`apresentacao.html`, em três regras (46 px, 34 px, 68 px); saiu
também.

### O teste que passava por acidente

Ao rodar a suíte depois disso, `testa_duas_linhas.js` deu **0/18** com
`ERR_CONNECTION_REFUSED` em todas as páginas. O relatório dizia
*"0/18 páginas dentro da regra"*, que soa como dezoito defeitos de
texto, e era um servidor ausente.

O teste lia `http://localhost:8742` **e não subia nada**. Passava
porque eu tinha deixado um servidor nessa porta rodando, de uma
conferência anterior. Em máquina limpa, ou depois de um `pkill`, ele
sempre falharia.

**Um teste que depende de estado que ele não cria não está testando: está
reportando o que havia na máquina.** Agora ele sobe o próprio servidor
numa porta livre, espera subir, e o derruba no fim. Era o único da
suíte com essa dependência — os outros 26 leem os arquivos ou usam
`file://`.


---

## O papagaio-do-mar, e a viagem que faltava

Dois pedidos do dono do projeto no mesmo dia, e o segundo é o mais
importante dos dois.

### O bico é o bicho

*"animal papagaio do mar tá estranho, refaça-o"*. Estava. Era a quarta
tentativa que o bicho exigiu, e cada uma errou uma coisa diferente:

| tentativa | o que saiu |
|---|---|
| 1ª | idêntica ao pinguim de Ushuaia |
| 2ª | o bico com metade da cara: máscara |
| 3ª | *(a publicada)* remendo colorido colado sob os olhos, com uma diagonal vermelha atravessando |
| 4ª | esta |

Quatro coisas definem o bico, e eu errei cada uma pelo menos uma vez:

- **alto, não largo.** Desce até o peito; 21 de largura contra 44 de
  rosto. Largo demais lê como máscara.
- **anéis curvos.** Acompanham a curva do bico. Faixas retas e
  horizontais fazem o conjunto ler como **copo**.
- **laranja domina.** O cinza é só onde encosta na cara, um quarto.
- **ponta redonda.** Nem agulha nem quadrado.

Sem o bico certo, isto é um pinguim pintado.

### A viagem: a pergunta que o app respondia sem mostrar

*"quero que deixe evidente o 'planejando viagem pra tal lugar',
demonstrando"*.

O app tinha **vinte telas respondendo a uma viagem e nenhuma mostrando
a viagem**. O comentário de `datas()` já falava do *"12 a 18 de julho
das outras telas"*, mas isso nunca foi dado: era combinado entre quem
desenhava e ele mesmo. Quem abria a maquete via respostas ótimas para
uma pergunta que não estava na tela.

*"30 das 31 noites abaixo de 15 °C"* é um número bonito.
*"30 das 31 noites abaixo de 15 °C, e você vai dia 12 de julho"* é uma
**resposta**.

Duas coisas entraram:

1. **A viagem virou dado**, com `cenario: true` dizendo no próprio
   registro que as datas são demonstração. O mês **não** é: sai de
   `mes_mais_frio`, o mesmo que a tela das datas destaca.
2. **Uma faixa âmbar** entre a barra de status e o título — `✈ Ouro
   Preto, MG · 12-18 jul` — nas telas que respondem a essa viagem. Não
   nas gerais (emergência, lacunas, a aula): ali não há viagem, e uma
   faixa que aparece sempre deixa de dizer coisa alguma.
3. **A tela `n50-sua-viagem`**, que mostra a viagem montada e o que o
   app já fez com ela: o que levar, que calçado, onde tem socorro, o
   que ninguém publica. Os quatro números saem do banco.

A frase que a tela fecha é o produto em uma linha: **a data não é
filtro de calendário, é o que decide o que vai na mala.**

---

## A apresentação, revista contra o que o mercado faz (29/12/2026)

Pedido: *"vamos melhorar ainda mais a apresentação desse app, faça uma
pesquisa sobre similares e o que podemos melhorar"*.

### O que a pesquisa achou

Quatro buscas: apps de risco de viagem, padrões de página de produto
em 2026, apps de viagem com desenho elogiado, e o caso Duolingo. Quase
tudo que voltou é material de fornecedor — blogs de agência e páginas
de venda. Trato os números deles como posicionamento, não evidência.
Um estudo de caso específico (Vigilo, app que resume 239 países num
número de risco) não abriu: o domínio não resolve desta máquina.

O que é aproveitável, e o que já fazíamos:

| O que o mercado faz | Nós |
|---|---|
| **Manter dado alarmante calmo** — evitar o banner vermelho e a sirene, e escolher o que ganha ênfase | Já era regra: o vermelho é só emergência, o azul só lacuna |
| **Nota de risco por país** (1–5) | **Não fazemos, e não vamos.** Uma nota de país esconde o risco de rua, e não tem como ser auditada |
| Crítica recorrente: a nota **esconde o nível de cidade**, e raramente diz **quando foi atualizada** | Cada afirmação carrega fonte e data de leitura |
| **Demo interativo no hero** — saiu de baixo da dobra para o topo entre 2025 e 2026 | **Faltava.** Entrou agora |
| **Tela do app em HTML, viva, em vez de foto** | Parcial: imagem que troca, com legenda |
| Resguardo para **movimento reduzido**, e alternativa estática | Entrou junto |
| Polarsteps: **mapa primeiro**, pinos que convidam ao toque | Temos o mapa; a capa não mostrava |
| Duolingo: **mascote com personalidade consistente** | Os bichos; estavam só dentro das telas |
| Duolingo, a crítica: **culpa tem teto** — a cobrança de um personagem cansa | Nenhum streak, nenhuma notificação de cobrança |

A conclusão que importa: **o que o mercado chama de diferencial —
a nota de risco — é justamente o que decidimos não ter.** Um número
de 1 a 5 por país é fácil de mostrar e impossível de conferir. O
nosso caminho contrário (um número por afirmação, com fonte e data,
e a lacuna dita) é mais difícil de vender numa tela e é a única
coisa que um órgão público pode citar.

### Os quatro defeitos que a revisão mediu

Não foram achados olhando. Foram medidos.

| Defeito | Medida | Conserto |
|---|---|---|
| **Celulares sangrando pela direita** | 2 cortados e rolagem horizontal a 1180px; nenhum a 1440 | `min-width:0` e `flex:1 1 0`. A largura mais comum de notebook era a quebrada, e a minha janela de teste não era |
| **471px de vazio** na seção do banco | quase uma tela em branco | A fileira dos 14 bichos, lida de `bichos.js` |
| **"As 30 telas"** no fecho | eram 50 | Sai de `placar.telas_novas` |
| **460px de vazio** no fecho | a última coisa que a pessoa vê | A tira das 50 telas, lida de `placar.tira` |

O primeiro é o mais instrutivo: `.duo` é um item de grade, e um item
de grade tem `min-width:auto` — não encolhe abaixo do conteúdo. Dois
celulares de 310 px mais o vão não cabiam na coluna de 533 px, e em
vez de encolherem, empurravam a página inteira.

### O hero agora toca a jornada

Seis passos, 2,6 s cada, na ordem real de uso:

| | tela | o que a legenda diz |
|---|---|---|
| 1 | busca | Você digita para onde vai. |
| 2 | sua viagem | O app monta a viagem — e já responde quatro coisas. |
| 3 | o cartão | O cartão do lugar: cada risco com a sua resposta. |
| 4 | a mala | O que levar, com o porquê de cada item. |
| 5 | as barragens | O mapa: onde é a cidade, onde são as barragens. |
| 6 | onde tem soro | E onde tem socorro, se precisar. |

A legenda diz **o que a pessoa acabou de fazer**, não o que o app
"oferece": é a diferença entre demonstrar e descrever.

Três cuidados: o rodízio só anda enquanto a capa está na tela; clicar
num traço da barrinha vai ao passo e **para** o rodízio, porque quem
clicou quer olhar; e com `prefers-reduced-motion` nada se move — a
legenda avisa que as telas estão na galeria.

### A fileira de bichos diz o que falta

14 selos, e a frase **"14 dos 25 lugares já têm bicho. Os outros 11
têm ficha, e ainda não têm cara."** A conta é do banco: entra o
décimo quinto, a frase se corrige sozinha.

Dizer 14 de 25 na cara vale mais que insinuar 25 — é a mesma regra
que faz o produto declarar lacuna.

### O demo na porta também, e em arquivo próprio

A porta de entrada tinha dois celulares parados lado a lado. Um app
que não se move na capa parece um folheto, e a capa é a primeira
coisa que a pessoa vê do produto.

**Um celular, não dois.** Duas telas andando ao mesmo tempo disputam o
olho e nenhuma é lida.

O rodízio saiu do `<style>`/`<script>` da apresentação e virou
`site/demo.css` + `site/demo.js`, no mesmo padrão de `ampliar.js`. O
motivo não é arrumação: **a jornada é conteúdo**. A ordem dos seis
passos é a ordem real de uso do produto, e as duas páginas que mostram
o demo têm de contar a mesma história. Com o código em dois lugares,
elas divergem na primeira vez que um passo muda.

A página que quiser o demo declara a raiz das telas em `data-raiz`,
porque a porta e a apresentação estão na raiz do site mas uma página
dentro de `maquete/` precisaria de `../`.

### `testa_demo.js` — 49 checagens

O demo é a primeira coisa que a pessoa vê em duas páginas, e é o tipo
de peça que quebra calada: um PNG renomeado e a capa passa a mostrar
um ícone de imagem partida para todo mundo que entra.

O teste lê os passos de `demo.js` **como texto**, não de uma cópia
escrita nele: uma cópia é uma segunda fonte da verdade, que concorda
no dia em que é escrita e diverge calada depois.

O que ele garante:

| | por quê |
|---|---|
| os seis PNGs existem | um passo apontando para arquivo que sumiu só aparece ao vivo |
| o rodízio anda sozinho | sem isso o demo é uma foto cara |
| **clicar PARA o rodízio** | sem isso a pessoa clica para ler e a tela foge |
| o primeiro passo está no HTML | sem JS a capa mostra o passo 1, não um buraco |
| movimento reduzido | nada se move, e a legenda diz onde ver o resto |
| a legenda acompanha a tela | dessincronizada, ela mente sobre o que está à vista |
| começa na busca, termina no socorro | a ordem é a afirmação que a capa faz |

O último é o que mais importa e o menos óbvio: a capa, ao tocar
aquela sequência, está afirmando que é assim que se usa o produto.
Começar pelo mapa e terminar na busca seria uma afirmação diferente,
e falsa.

---

## O papagaio-do-mar, quinta tentativa

*"arruma o papagaio do mar"*. A quarta ainda estava errada.

**As quatro anteriores erraram a mesma coisa de quatro jeitos.** Todas
trataram o bico como algo que **pende** da cara:

| | o que saiu |
|---|---|
| 1ª | idêntica ao pinguim de Ushuaia |
| 2ª | bico com metade da cara: máscara cirúrgica |
| 3ª | base reta e faixas horizontais: copo |
| 4ª | babador laranja pendurado abaixo do queixo, olhos boiando acima |

A frase que resolveu o bicho: **o bico do puffin não pende — ele é
parte da cara.** Nasce no meio dela, na altura dos olhos, e termina na
linha do queixo, *dentro* do contorno da cabeça. Quatro versões ruins
são a prova de que isso não era óbvio.

E uma armadilha no caminho: na rodada em que o bico finalmente ficou
certo, **a cara sumiu**. A base larga virou uma sobrancelha cinza que
engolia os olhos. A medida é 13,6 de base contra 38 de cara — mais
que isso e o bicho perde o rosto.

Testada também a marca cinza que o puffin real tem atrás do olho: num
desenho chapado ela lê como lágrima. Fora.

**O método foi fotografar.** Cada rodada saiu lado a lado com o
pinguim de Ushuaia e com a versão anterior, em três tamanhos: 180 px,
46 px e 30 px. Um bicho que só funciona grande não serve — ele vive
num selo.

---

## "Se você for…" — os manuais na porta de entrada

Pedido, verbatim:

> *"seria bom bem na pagina principal ter as principais ideias tipo, a
> praia com simbolo de tubarao PERIGO, trilha COBRA, caso seja picado
> faça isso isso isso, se for na trilha vai de calça grossa, etc"*

O formato que ele descreve é **situação → símbolo → o que fazer**. Não
é uma lista de riscos: é uma lista de **respostas**, cada uma presa a
uma situação em que a pessoa se reconhece. E a seção vem logo depois
da capa, antes de qualquer explicação do produto — quem chega vê
primeiro o que o app faz por ela, e só depois o que o app é.

| situação | símbolo | o que diz |
|---|---|---|
| Se você for à praia | barbatana na água | 25 incidentes desde 1992 · 12 anos seguidos sem |
| Se você for à trilha | bota | 357 m de subida · calça comprida e grossa, bota de cano alto |
| Se você for picado | cobra | os quatro passos, e o **NUNCA** |
| Se a sirene tocar | sirene | 4 m acima da mancha · suba a pé, não pegue o carro |

### Os manuais são dado, não texto

`dados/manuais.py` guarda os quatro, e **barra** o que as regras da
casa não deixam passar antes de virar HTML — não é teste, é a porta:

- **nenhum passo é invenção nossa**: cada manual carrega `fonte`, e a
  conduta de saúde sai do Ministério da Saúde;
- **o manual de saúde leva o rodapé do 192**, verificado no código;
- **a palavra "seguro" não aparece** sobre lugar nenhum;
- **o número vem do banco**: `numero_de` nomeia a chave em
  `telas.json`, resolvida na geração. Se a chave sumir, o site não é
  gerado — em vez de mostrar um buraco.

Três chaves que inventei de cabeça não existiam (`barragem.acima_m`
entre elas) e o gerador parou em cada uma. É o comportamento certo.

### O que a própria porta pegou

A checagem da palavra "seguro" reprovou **"por questões de
segurança"** — que é citação literal da regra do parque e não afirma
coisa alguma sobre o lugar. A primeira versão procurava a sequência
de letras; agora procura a palavra inteira (`\bsegur[oa]s?\b`).

Um teste que reprova a fonte oficial é um teste que vai ser desligado.

### A barbatana, não o tubarão

Desenhadas três versões do bicho inteiro, e as três saíram peixe
genérico: num quadrado de 24 o corpo some e sobra um golfinho.

A dorsal rompendo a água lê na hora, até a 40 px — e diz a coisa
certa. **O app não mostra o animal, mostra a presença dele.** É um
aviso, não uma ilustração.

### O que cada cartão admite não saber

Dois dos quatro trazem lacuna, no mesmo tamanho do resto:

- praia: *"Ninguém publica a contagem por horário do dia. Temos o ano
  e a atividade, não a hora."*
- trilha: *"Ninguém publica quais serpentes ocorrem nesta trilha. Não
  vamos inventar a lista."*

E o da barragem traz o aviso que nunca se encurta: *"Nada aqui foi
validado pela Defesa Civil."*

---

## O replanejamento: mapa de jogo, perigo de verdade

Dois pedidos, no mesmo dia, que são o mesmo pedido:

> *"mas eu quero tipo um minimapa com a cidade ai a praia, ai o simbolo
> do tubarao em cima da agua da praia igual como é em video game estilo
> gta 6 sabe os simbolos no mapa"*

> *"faça um replanejamento nesse estilo como se fosse algo de videogame
> alertando os perigos do game, mas na verdade é na vida real, tem uma
> cara mais atrativa e realmente informa"*

### O que o mapa de jogo acerta, e que o mapa de órgão público erra

| | mapa de jogo | mapa de órgão público |
|---|---|---|
| o símbolo | **maior que o lugar**; salta | menor que a legenda; some |
| a base | calma, rebaixada, serve de fundo | disputa com o dado |
| o que diz | **o que fazer ali** | o que existe ali |
| quem lê | qualquer um, em meio segundo | quem já sabe ler mapa temático |

As três primeiras linhas são de graça e nós não as estávamos usando. A
quarta é o produto inteiro.

### O que não se pega do jogo

**O jogo pode inventar onde está o perigo. Nós não podemos.**

Isso não é uma ressalva no rodapé — é o que decide cada pin:

- **Tubarão:** fica sobre a água da **praia inteira**, não sobre um
  ponto. A série do CEMIT tem ano e atividade, não coordenada. Um pin
  sobre um trecho diria "o ataque foi aqui", e isso nós não sabemos.
- **Sirene:** fica sobre a **mancha da simulação do PAEBM**, que é dado
  publicado, e a legenda diz de quem é a simulação e que ela é alcance
  calculado, não previsão.
- **Bota:** sobre o traçado da trilha no OSM, com a legenda dizendo que
  é colaborativo e não é o mapa oficial do parque.
- **Cobra:** sobre o centro de Minas, onde o azul da falta é mais denso.

E **nenhuma barra de vida, nenhum "nível de perigo 3/5"** — que é
justamente o que o mercado chama de diferencial e nós decidimos não ter.

### A geometria é real, e foi preciso captar uma

Três das quatro cenas já estavam no banco. Boa Viagem não — então
`dados/boa_viagem_osm.py` capta a linha de costa, a areia e as vias no
OSM. Desenhar uma curva que "parece" Boa Viagem seria o que este
projeto acusa os outros de fazer, e logo no cartão do tubarão, onde a
posição da água **é** o conteúdo.

### O erro que o próprio mapa denunciou

O mapa do soro passou por três cores, e a segunda foi a lição:

1. **verde** nos 172 municípios que tratam — verde saiu do produto de
   propósito; "verde" dito de um lugar é a promessa que não fazemos;
2. **âmbar** nos mesmos 172 — e o mapa passou a dizer *"tem soro em
   toda Minas"*. Não era mentira do desenho: é armadilha do dado. Os
   municípios que tratam são os **grandes**, porque é onde há hospital.
   Em área Minas parece bem servida; em contagem, **570 dos 853 não têm
   unidade nenhuma**. Mapa coroplético sempre conta área, nunca
   contagem — e aqui a área mentia na direção perigosa.
3. **azul nos 570 que não têm.** Azul é a cor da lacuna em todo o
   produto. O mapa passou a responder a pergunta do cartão — *onde não
   tem soro?* — em vez de tranquilizar com área.

É o mesmo mapa, a mesma geometria e o mesmo número. Só a cor mudou, e
a afirmação se inverteu.

### O peso, e por que o mapa saiu do HTML

Os quatro SVG inline levaram a porta de **25 KB para 201 KB**. Numa
página que é a primeira coisa que alguém vê, isso é tela branca — e o
mapa não é a primeira coisa a ler, é a quarta.

Em arquivo próprio (`site/mapas/*.svg`, com o pin e a animação dentro)
eles descem em paralelo, ficam em cache, e o HTML voltou a **23 KB**.
O ralador de caminhos tirou mais 210 KB antes disso: num retângulo de
300×190, ponto que não move meio pixel não desenha nada.

---

## A vibe de jogo, e os três celulares

Dois pedidos no mesmo turno:

> *"comecei a gostar mas coloca aquela vibe de app site que tinha
> referencia com os 3 celulares lembra"*

> *"crie um design que passe a vibe que gameficamos o planejamento de
> viagens e os riscos dos lugares e como lidar com eles, como se a
> vida real fosse um mapa de um jogo"*

### Os três celulares

A capa tinha um aparelho só — o demo que toca a jornada. Agora ele fica
no meio, na frente, com dois atrás em leque.

Três decisões que a medição tomou, não o gosto:

- **ângulo de 7°, não 15.** A 15 o aparelho de trás vira ilustração de
  banco de imagem; a 7 lê como mais um celular do **mesmo app**.
- **laterais a 29%, não 23.** A 23 apareciam 20 px de cada um: não era
  leque, era um celular com orelhas.
- **central a 236 px, não 286.** A tela é 390×844; a 286 a capa passava
  de 700 px de altura. A 236 fica em 640.

Os dois de trás são decoração, e o código diz isso: `alt=""`,
`aria-hidden`, `loading="lazy"`. Quem usa leitor de tela ouviria
"imagem, imagem" antes do que importa, que é o demo. Abaixo de 1040 px
eles somem — leque apertado não é leque.

### "A viagem vira um mapa": o planejamento em seis fases

| o que o jogo dá de graça | como aparece aqui |
|---|---|
| tem caminho | os seis passos vêm em ordem, um leva ao outro |
| tem onde estou | dá para ver o que já foi e o que falta |
| tem fim | a viagem acontece, e o bicho é o carimbo dela |

Gamificar não é pôr pontos em cima de uma lista: é dar ao trabalho
chato uma **forma que a pessoa já sabe ler**. Planejar viagem com risco
em vista é, hoje, seis abas de navegador e nenhuma ordem.

**As seis fases saem do demo da capa**, lidas de `demo.js` como texto.
Se o demo mudar de passo e a trilha continuar a antiga, a página passa
a contar duas histórias — então `dados/trilha.py` falha em vez de
desenhar um passo que não conhece.

### O que não se pega do jogo

- **Sem nota de risco de 1 a 5.** Um mapa de fases é o lugar mais fácil
  do mundo para ela entrar sem pedir licença. É o que decidimos não ter.
- **Sem fase bloqueada.** Ninguém fica sem ver onde tem soro porque
  "ainda não chegou nessa fase". A forma é de jogo; o acesso não é.
- **Sem placar entre pessoas.** Preparo de viagem não é competição.

A seção diz isso no rodapé dela, em vez de deixar implícito.

### O álbum: a coleção precisava do vazio

"Um bicho de cada lugar" já era uma coleção e estava desenhada como
grade plana. O que faltava era **o buraco**: 14 bichos e **11 slots
vazios**, um por lugar que já tem ficha e número e ainda não tem cara.

É a parte do jogo que cabe aqui sem truque — a coleção é real, os
lugares existem, e o que falta é trabalho nosso, não uma caixa a
comprar. A conta sai do placar; os slots vazios são
`25 − 14`, calculados na página.

## A moldura, a carta topográfica e o que fazer no calor (29/12/2026)

> "mais vibe de jogo e na tela inicial faltou a moldura do celular em
> volta" · "e no aviso de onda de calor ja coloca do lado as
> prevenções protetor, beber agua essas coisas ja deixa como lidar" ·
> "faça uma melhora nos simbolos, do tubarao, da bota, coloque eles
> de uma forma melhor nos mapas"

### A moldura

A tela era uma imagem com canto arredondado, e boiava: lia como
*print*, não como celular. Três coisas fazem o aparelho, nesta ordem
de importância:

1. **o corpo escuro** em volta, com 9px de bisel. Sem ele não há
   aparelho nenhum.
2. **o brilho na borda** — um filete claro por dentro, a luz pegando
   no metal. É o que separa o corpo do fundo escuro da capa, onde um
   preto sobre ardósia some.
3. **os botões laterais**, pequenos, e só três.

O raio de fora (34) é maior que o de dentro (25) pela espessura do
bisel. Com os dois iguais o canto sai errado e o olho percebe, sem
saber o porquê.

Os dois de trás levam a moldura em `box-shadow`, não em `<div>`: são
menores e ficam meio escondidos, e botão de 2px a 178px de largura
vira sujeira.

### A capa virou carta topográfica

E as curvas de nível são as de verdade — do Itacolomi, as mesmas que
o minimapa da trilha desenha. Podia ser um padrão gerado: ninguém
notaria. Mas o projeto inteiro se sustenta em *o desenho não é
inventado*, e abrir exceção na primeira coisa que a pessoa vê é o
pior lugar possível para abrir. Fica a 5%: quem olha de perto vê
serra, quem passa o olho vê textura.

### Os símbolos, e como eles pousam

**O tubarão.** Um triângulo reto na água é "barbatana". O que faz o
olho dizer TUBARÃO são duas coisas que o triângulo não tem: a borda
de trás **côncava** e o ápice jogado para o terço de trás da base. E
a base tem de ser **estreita** — com base de 13 contra 12 de altura o
triângulo fica isósceles e lê como vela de barco, por mais côncava
que seja a borda. Tentei ainda pôr uma esteira em V atrás, para dizer
"está se movendo": com a dorsal em cima, virou barco a vela completo.
Fora.

**A bota.** A antiga era cano reto com sola lisa: lia como galocha, e
galocha é o contrário do que o manual manda calçar. O que faz a bota
de trilha não é o cano — são os **tacos** na sola (a assinatura, e o
que agarra), a **gola** acolchoada e os **cadarços em X**.

**O pin.** Era um disco com sombra oval, e o disco pairava: dava para
ver que o risco estava "por ali", não ONDE. Agora é a gota de mapa,
com a ponta na coordenada. A geometria não é chutada: o círculo fica
a 1,75 r acima da ponta e as duas retas saem **tangentes** a ele —
ligar a ponta a um ponto qualquer do círculo faz uma quina, e a quina
aparece: é a diferença entre uma gota e um sorvete.

### O aviso não vem mais sozinho

O app mostrava "Onda de Calor · Grande Perigo · risco à saúde" e
parava ali. Dizer que há perigo e não dizer o que fazer é a metade
pior do trabalho: assusta sem ajudar.

O campo `instrucoes` do próprio INMET traz só *"Contate a Defesa
Civil (telefone: 199)"*. Útil, e não é o que a pessoa precisa às duas
da tarde. Então as quatro prevenções saem da OMS, da ficha *Climate
change, heat and health*, cada uma com **a citação no original
guardada ao lado** em `dados/calor.py` — numero traduzido errado é
número errado, e "1 cup per hour" só vira "um copo por hora" porque
alguém conferiu.

Ficam **ao lado** do aviso, no mesmo cartão, não num bloco mais
abaixo: quem lê o aviso e fecha a página é justamente o caso que
importa. O vermelho continua sendo só da emergência.

### Quatro defeitos que a medição achou

| | |
|---|---|
| ícones fora do disco | `.agora span` (0,1,1) vencia `.pv-i` (0,1,0) e impunha `display:block` — o `place-items:center` nunca rodou |
| "r e p a s s a" | `.agora b` pegava o `<b>` da frase, não só a etiqueta. Agora é `> b` |
| crédito da OMS a 3,76:1 | abaixo do mínimo sobre o `#FFF8EC` do painel; `#7D5608` dá 6,14:1 |
| o teste media o padding | um parágrafo de duas linhas com 16px de `padding-top` media 2,9 e era reprovado. A correção seria tirar o respiro, que não é o que a regra quer — então foi o teste que mudou |

## A primeira dobra que convence (29/12/2026)

> "o site precisa ser a primeira impressão ou seja a primeira pagina
> ja mostra oq o consumidor vai encontrar, convença ele que o app é
> bom, convença que o app faz sentido pra ele usar"

A capa dizia **o que o produto é** — *"O risco do lugar, em tela e em
mapa"* — e deixava a pessoa descobrir sozinha por que isso importa
para ela. Descrição não convence ninguém. Um fato que ela não sabia,
sim.

**Agora a capa abre pelo buraco:** *"Hotel, passeio, comida. E se
acontecer alguma coisa?"* — porque é verdade que ela pesquisa os três
primeiros e nenhum dos outros.

E logo abaixo, três provas. Cada uma é um **par**, e o par é o
produto inteiro em miniatura:

| o que ninguém conta | o que impede de virar pânico |
|---|---|
| 25 registros de ataque em Boa Viagem desde 1992 | e 12 anos seguidos sem nenhum, de 2014 a 2025 |
| 570 municípios de Minas sem unidade de soro | e os 172 que tratam, no mapa, antes de você subir |
| 4 m acima da mancha da barragem | e a simulação é da própria empresa, classe H5 |

O primeiro número é o gancho; o segundo é o contexto. *"não para
deixar com medo mas para TRANQUILIZAR AS PESSOAS"* — e o jeito de
tranquilizar não é omitir o número, é dar o contexto junto, **na
mesma linha**. Cada prova leva a fonte embaixo.

Nenhum dos números é digitado: saem de `telas.json` e do pacote do
mapa, pelas mesmas chaves que as telas usam. Se uma sumir, a geração
para.

### A fonte saiu como URL. Outra vez.

O campo `fonte` do pacote do soro guarda o endereço, e **endereço não
é crédito**: ninguém lê `gov.br/saude/pt-br/assuntos/...` e fica
sabendo de quem é o número. Já tinha acontecido no canto do minimapa.
Agora `_creditada()` barra a URL e exige o nome — e de quebra resolve
o caso oposto: *"Cemit — Comitê Estadual de Monitoramento de
Incidentes com Tubarões, Semas-PE"* não cabe num crédito de 10,5px, e
cortado no travessão vira "Cemit", que não diz de quem é. Sigla mais
órgão — *"Cemit — Semas-PE"* — diz, e cabe.

### Os celulares, outra vez

Duas medições deram razão ao que ele viu:

- **os de trás estavam a 66%** da tela do central. Não eram outros
  dois celulares, eram miniaturas. Foram para 87%, que é a diferença
  que a perspectiva de um leque justifica — coube porque a coluna da
  capa passou de 420 para 520.
- **a moldura do central tinha o brilho só em `inset`**, então o
  corpo escuro encostava no fundo escuro da capa sem linha nenhuma
  entre os dois: via-se a moldura dos dois de trás, que têm o anel
  por fora, e não a do maior, que está na frente. O anel foi para
  fora, e o bisel de 9 para 11px.

### "Risco" virou "precaução" — onde fala com a pessoa

> "ao inves de falar risco melhor falar 'quais precauções devo tomar
> ao ir em tal lugar' nosso objetivo nunca é impor medo e sim
> tranquilizar"

Ele está certo sobre a gramática da coisa. **Risco nomeia a ameaça;
precaução nomeia o que a pessoa faz.** Quem lê a primeira fica com o
problema; quem lê a segunda fica com a saída. É a mesma informação, e
a diferença entre assustar e preparar.

Trocado em tudo que fala com a pessoa:

| antes | agora |
|---|---|
| `<title>` o app que mostra o risco do lugar | as precauções de cada lugar |
| Hotel, passeio, comida. **E se acontecer alguma coisa?** | **E as precauções?** |
| Onde é o risco, o que fazer, onde tem socorro | O que levar, o que fazer, e onde tem socorro |
| Cada lugar tem o risco dele | Cada lugar pede uma precaução |
| Uma aula, um risco | Uma aula, uma precaução |
| fase 3: Os riscos | O que cuidar |
| fase 5: Onde é a cidade, onde é o risco | Onde fica a cidade, e onde fica o quê |

**Mantido onde não é tom, é conteúdo:**

- *"Só se der para fazer sem risco. Não tente pegar."* e *"Ligue 199
  se estiver em risco"* — conduta de emergência não se reescreve por
  motivo de estilo.
- o campo `riscos` do aviso do INMET — é texto dele, e a gente não
  reescreve o que repassa.
- classe de risco, mancha, categoria — termo do dado.

### O corte que escondia o tubarão

> "agora n ta dando p ver direit os icones de tubarao e outros"

O SVG estava certo — o pin ia de y=33 a y=98 dentro de um quadro de
190. **Quem cortava era o CSS**, e o diagnóstico só apareceu medindo:

| | |
|---|---|
| o slot | 505 × 168 — proporção 3:1 |
| o desenho | 300 × 190 — proporção 1,6:1 |
| `object-fit: cover` | amplia o SVG 1,68× para cobrir a largura… |
| …e corta | 76px em cima e 76 embaixo, **bem onde fica a cabeça do pin** |

Com o disco antigo, centrado na coordenada, o corte não pegava. A
gota sobe 40px acima da ponta, e caiu fora.

**Esticar o slot não resolveria**: a escala do `cover` depende da
largura da janela, então o corte muda de tamanho em cada tela — o
pin apareceria num monitor e sumiria noutro. O que resolve é o
desenho ter a mesma forma do lugar onde ele aparece. Os quatro mapas
passaram a **360 × 120**, e o slot a `aspect-ratio: 3/1`: corte
medido, zero, em qualquer largura.

A mudança de forma mexeu no enquadramento — o quadro ficou mais
largo e mais baixo — então as quatro coordenadas de pin foram
refeitas e o quadro da barragem recentrado 1.281 m a leste, porque a
mancha tinha ido toda para a direita.

**E a cadeia tem uma ordem que eu errei no meio do caminho**:
`maquete_geo.py` grava as cenas, `minimapa.py` só calcula e imprime,
e **quem grava os `.svg` é `porta.py`**. Rodar os dois primeiros e
conferir a tela mostra o desenho anterior.

### O nome do arquivo carrega o conteúdo

> "meu n atualizou ainda ta cortando"

E não estava: o desenho novo já estava publicado. **O navegador dele
é que continuava servindo o de ontem**, porque o endereço não tinha
mudado. Um arquivo que muda de desenho e não muda de nome fica velho
na máquina de quem já visitou — e ninguém fora daqui sabe apertar
recarregar-forçado para ver o conserto.

Agora os cinco SVG levam seis dígitos do resumo do conteúdo no nome
(`praia.3b81c3.svg`): o endereço muda quando o desenho muda, e só
então.

Também caiu uma regra que eu tinha deixado para trás: `.mm
img{height:150px}` dentro da media query do telefone. `height` mata o
`aspect-ratio`, e o `object-fit` voltava a cortar o pin abaixo de
760px — exatamente onde a maioria vai ver. Corte medido depois, a
390, 768, 1100 e 1440: **zero em todas**.

### A bota, terceira versão

> "o simbolo da bota ta esquisita"

Os cadarços em X. Pareciam boa ideia desenhados grandes; a 16px
viram uma **mancha riscada** no meio do cano, e dentro do pin, a
24px, viram sujeira cinza. Comparei as duas lado a lado no tamanho de
uso e não houve dúvida: a bota sem cadarço lê como bota, com cadarço
lê como borrão. O que diz "trilha" continua sendo a sola com tacos.

## O plano do MVP, e o erro de fato que valia corrigir cedo

> "o objetivo da reuniao é ter o plano pra começar a montar nosso MVP
> […] Site funcional como app + app pra celular baixavel pelo site pra
> android e ios / site e app ter varias linguas"

A direção está quase toda certa, e tem **um erro de fato**: *baixável
pelo site* **não existe no iPhone**. A Apple não permite instalar fora
da App Store (salvo marketplaces alternativos na UE, que exigem
entidade lá). No Android dá, por APK, mas o aparelho mostra "fonte
desconhecida" — e espanta exatamente o usuário leigo que queremos.

O que ele descreveu tem nome e funciona nos dois: **PWA**. Vira ícone
na tela, abre sem barra de navegador, roda sem internet e recebe push
(iOS 16.4+). Ou seja: a direção se cumpre, pelo caminho que existe — e
o mesmo código vira app de loja depois, sem reescrever.

**A trava que não se negocia.** O push liberado pelo iOS é tentador, e
barragem é o primeiro lugar onde alguém vai querer usá-lo. Não vai: o
docs/41 proíbe alerta de evacuação próprio. Push só repassa o INMET,
dito como dele. A página diz isso em vermelho, no meio do plano.

A conta está inteira, com a data em que cada preço foi lido na fonte —
e com o achado que muda a parte cara: a Apple isenta instituição de
ensino credenciada, **e nós somos UFOP**.

### A página nova ficava fora dos testes

`testa_duas_linhas`, `testa_contraste` e `testa_decisoes` têm a lista
de páginas **escrita à mão**. Uma página nova não entra sozinha: ela
nasce sem teste nenhum e ninguém percebe. Pus `plano.html` nas três, e
o teste reprovou na hora — dois cartões medidos como texto corrido,
porque o ícone era `grid` e a etiqueta `inline-block`, e o teste só
desconta `block` e `flex`. Ajustei o CSS, não o teste.
