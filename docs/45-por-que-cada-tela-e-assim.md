# Por que cada tela da maquete é assim

Estas são as notas de desenho que viviam DENTRO das cinco páginas
`site/maquete/{fluxo,dados,mapas,manuais,referencia}.html`, uma embaixo
de cada tela.

Saíram de lá por um motivo medido, não por gosto. O teste
`testes/testa_duas_linhas.js` abriu as páginas num navegador, mediu a
altura real de cada parágrafo e mostrou que aquelas cinco tinham blocos
de quatro, cinco e seis linhas de texto corrido -- e a regra do projeto,
dada pelo dono dele com estas palavras ("eu só quero que vc faça de forma
que fique mais VISUAL do que texto pra ler"), é no máximo duas.

O site é a demonstração do aplicativo. A explicação do desenho é trabalho
interno, e trabalho interno mora aqui. Nada foi reescrito: é o texto como
estava.


## fluxo.html — o caminho de quem usa

### 1 · Pra onde você vai?

A sugestão já traz o número da tela que ela abre. Um app que lista “Ouro Preto, MG” é igual a qualquer outro; um que lista “30 das 31 noites de julho abaixo de 15 °C” já respondeu antes de ser aberto.

### 2 · Quando você vai?

As doze colunas são o dado, não um enfeite de calendário: a altura de cada mês é quantas noites dele ficam abaixo de 15 °C. Escolher a data já muda a mala, na mesma tela.

### 11 · Se precisar de médico

A única tela de lugar sem mapa, e de propósito: quatro das onze unidades têm o ponto errado no próprio cadastro do Ministério. Desenhar os onze alfinetes mandaria quatro pessoas para o lugar errado com cara de certeza — a tela dá o endereço, que o cadastro acerta.

### 24 · Emergência

A única tela que, se estiver errada, mata — e por isso a única que mostra a citação literal da página oficial. 190 e 193 não achamos escritos em lugar nenhum oficial: a tela diz isso, em vez de completar de memória.

### 25 · O que não sabemos

A tela que nenhum concorrente tem. O azul ocupa mais que o verde, e é de propósito: um produto que sabe o tamanho da própria ignorância é o único em que dá para confiar no resto.

### 26 · A aula

O que separa isto de uma cartilha é uma coisa só: o mapa é o da cidade do aluno e os números são os dela. “Uma barragem pode romper” é matéria de jornal; “a sirene está a 293 m da sua rua” é aula.


## dados.html — as telas de dado

### 5 · O frio, mês a mês

“Faz frio em Ouro Preto” é folclore. “Em julho, 30 das 31 noites ficam abaixo de 15 °C” é a mesma frase com um número — e é essa que muda a mala. O dado é público e de graça há anos.

### 4 · O que levar na mala

Item sem número não entra. “Leve casaco” é opinião; “julho teve 30 das 31 noites abaixo de 15 °C” é dado — e quem decide sobre o casaco é quem lê. A lista muda com o mês porque o banco tem os doze.

### 6 · A ladeira, em metros

Ia ser “sola certa × sola errada”. Não existe recomendação oficial de calçado publicada para o calçamento de Ouro Preto — então a tela mostra o que a rua é, medido por nós, e diz que não sabe o resto.

### 10 · O histórico, sem pânico

As duas metades da frase na mesma tela: 17 incidentes nos anos 90, 1 nos anos 2020 — e o de junho de 2026, depois de treze anos sem nenhum. O registro oficial dá os dois; esconder qualquer um seria propaganda.

### 14 · O que levar na trilha

Cinco itens, e a etiqueta de cada um diz de onde veio o número: três são do IEF, um é nosso, um cruza os dois. A regra das 11h abre a tela porque é ela que decide se dá para ir hoje.

### 17 · O que a gente sabe daqui

O “cartão que acalma” não acalma com folga: os 4 m nunca viram “seguro”, e a frase inteira vem montada do Python. O que acalma é o plano existir e dizer para onde ir — e é a única tela desta leva com bloco vermelho.

### 20 · A sirene

As duas perguntas do plano tinham resposta publicada: o teste é no primeiro sábado, às 10h, e toca música instrumental. A terceira — como soa o toque de verdade — não tinha, e a tela diz isso em vez de inventar.

### 23 · A condição de hoje

Em 8 de janeiro de 2022 o alerta de chuva forte já tinha saído e não chegou a quem estava no barco. Esta tela não dá veredito de aberto/fechado — ninguém publica isso. Ela põe o aviso que existe na frente de quem vai embarcar.


## mapas.html — os mapas

### 16 · Onde estão as barragens

A tela mais difícil da maquete. O lugar está dentro da mancha de duas barragens, e o banco diz isso. A tarja de cima é âmbar, não verde: o verde fica embaixo, onde mora a resposta.

### 19 · O ponto de encontro

Esta tela achou um defeito no nosso próprio dado: o relatório media até um ponto interno da mina, onde o morador não entra. Consertado, 0,2 km virou 0,6 km.

### 7 · Como são as ladeiras

Nenhuma cor foi escolhida no olho: a rampa de cada uma das ' + rl.trechos + ' ruas foi calculada sobre a grade de elevação. E o rodapé diz o que a conta não alcança.

### 12 · Dá tempo de subir?

A regra das 11h é do parque, não nossa, e é o que decide o dia. As curvas de nível respondem a pergunta no olho; o “+357 m” é a mesma coisa em algarismo. Em azul, o quanto desse caminho o mapa colaborativo não tem.

### 15 · Onde tem soro

A lacuna que estava aberta desde a primeira ficha. “Tem hospital” e “trata picada de cobra” não são a mesma coisa — e só a lista oficial diz qual é qual, num PDF de 21 páginas por estado.

### 21 · Os cânions

A tela que mais precisou de contenção: sem bloco vermelho, de propósito. Existe geólogo diário, convênio de contenção e rede de órgãos — e não existe distância mínima publicada entre lancha e paredão. Por isso não há zona desenhada.
