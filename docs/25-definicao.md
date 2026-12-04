# 25 · A definição do projeto

> **"Fazer a informação dos riscos de lugares chegar a pessoas que nem a procuram."**
> — Wander, 04/12/2026

Esta é a definição do Sinal Verde. Substitui as anteriores. Este documento explica
por que ela é melhor, o que ela prova e o que ela muda no produto.

---

## 1 · A ideia

A pessoa pesquisa **"praia tal"** e recebe o que procurava — como chegar, onde comer,
qual o melhor horário — **e junto vem o risco**: *"esta praia tem histórico de ataque
de tubarão; não entre no mar além da linha dos recifes."*

A pessoa pesquisa **"trilha tal"** e recebe o percurso, a duração, a dificuldade — **e
junto vem**: *"nesta trilha aparece cobra venenosa; vá de calça comprida e bota."*

Ela não procurou o risco. Procurou outra coisa do lugar. **E o risco chegou junto.**

---

## 2 · Por que isso é melhor do que estava escrito aqui

Até hoje, a documentação descrevia o projeto como *"a última milha do alerta"* — o
governo avisa que o perigo existe, nós respondemos "e eu, para onde vou?". Não está
errado, mas é pequeno demais: descreve o que o produto faz **depois** que a pessoa já
sabe que corre perigo.

A definição nova descreve o problema anterior a esse, que é maior e menos óbvio:
**a informação de risco só alcança quem já estava preocupado.**

| | Definição antiga | Definição nova |
|---|---|---|
| O problema | A pessoa sabe do perigo, mas não sabe o que fazer | A pessoa **não sabe que há perigo**, e não vai procurar |
| Quem alcança | Quem já busca | Quem **não** busca |
| O canal | Alerta, sirene, cell broadcast | A informação que a pessoa já ia consumir |
| A camada de turismo era | Um negócio paralelo que também dá dinheiro | **O veículo da missão principal** |

Essa última linha é a mudança mais importante. A ficha de lugar deixa de ser "a outra
frente do projeto" e passa a ser **como o risco viaja**. As duas camadas descritas em
[05 · Inteligência de lugar](05-inteligencia-de-lugar.md) viram uma só coisa.

---

## 3 · O que essa definição explica

### Por que o PROX parou em 10 mil downloads

[O doc 18](18-prox-analise.md) mostrou o número e concluiu que o problema era o canal:
ninguém instala app para emergência que talvez nunca aconteça. **A definição nova dá a
razão de fundo:** o PROX é um app *de risco*. Para chegar até ele, a pessoa precisa
primeiro admitir que corre risco, depois procurar uma solução, depois instalar.

> Sete anos, 536 barragens, Cemig, IBRAM, Vale e Samarco — e 10 mil downloads. Não é
> falha de execução. **É o que acontece com qualquer produto que só alcança quem já
> estava procurando.**

### Por que o Google importa tanto

79% dos brasileiros começam a planejar viagem pelo Google ([24 · Camada de dados](24-camada-de-dados.md)).
Eu tinha tratado isso como tática de distribuição: *"não dispute com o Google, seja o
resultado que ele devolve."* Com a definição nova, isso deixa de ser tática e vira
**a tese**. A busca por "o que fazer em Ouro Preto" é o momento exato em que o risco
pode alcançar alguém que não o procurava.

---

## 4 · A prova: as placas já existem, no lugar errado

Em Boa Viagem, no Recife, **há placas de aviso ao longo de toda a extensão da praia** —
e em Piedade, em Jaboatão, também. A informação existe, é oficial, está publicada.

E mesmo assim:

| | |
|---|---|
| Incidentes com tubarão em Pernambuco desde 1992 | **84** *(Cemit, jun/2026)* |
| No Grande Recife | 70 |
| Só em Boa Viagem | 25 — a praia que lidera |
| Em Piedade | 24 |
| Mortes confirmadas | cerca de 27 |

A letalidade fica perto de um terço. *(Cálculo nosso a partir dos números acima. A
definição de "incidente" varia entre fontes — confira antes de usar em apresentação.)*

**O problema não é ausência de informação. É posicionamento.** A placa está na areia.
Quem a lê já viajou mil quilômetros, já pagou a hospedagem, já está de roupa de banho
e já tem filho correndo para a água. Nesse ponto, a informação quase não muda
comportamento — só gera culpa.

A mesma frase, lida três semanas antes, na hora de escolher a praia, muda tudo: muda a
praia, muda o horário, muda se a criança entra no mar.

> ### A reformulação
> **Hoje a informação de risco é colocada no ponto de exposição. Ela precisa estar no
> ponto de decisão.**
>
> Essa é a frase para levar à reunião e à chamada com o Fábio.

O mesmo padrão aparece em trilha. Na morte de um turista canadense na Trilha do Primata,
no Parque Nacional da Tijuca, a perícia da Polícia Civil registrou que *"o local não
possui nenhum tipo de sinalização ou estrutura de segurança"*, enquanto o ICMBio afirmou
que a trilha **tem** sinalização sobre os riscos. As duas coisas podem ser verdadeiras ao
mesmo tempo: a placa existe em algum ponto, e não estava onde e quando decidiria algo.

---

## 5 · O que muda no produto

### 5.1 · O risco nunca é uma seção separada
Nada de aba "Riscos". O risco entra **no meio da informação que a pessoa foi buscar**,
com o mesmo peso visual do resto. Na [ficha de Ouro Preto](https://wandermfernandes.github.io/sinalverde/site/),
o deslizamento aparece na mesma lista do casaco e do sapato — é por isso que ele é lido.

### 5.2 · A primeira tela carrega o risco
Os seis símbolos acima da dobra existem por causa desta definição: quem abriu e fechou
a página em dois segundos **já levou o risco junto**, sem ter rolado nada.

### 5.3 · Todo risco vira ação, nunca só constatação
*"Tem cobra"* não serve. *"Vá de calça comprida e bota, e não ponha a mão embaixo de
pedra"* serve. Informação que não diz o que fazer vira ansiedade, e ansiedade a pessoa
desliga.

### 5.4 · O conteúdo precisa ser bom o suficiente para ser procurado
Esta é a contrapartida dura. O risco só pega carona se **a carona existir**. Se a ficha
não for a melhor resposta disponível para "o que saber sobre Ouro Preto", ninguém chega
nela — e o risco não viaja. **A qualidade do conteúdo de turismo é requisito de
segurança.** Não é enfeite para atrair audiência; é o que faz o aviso chegar.

### 5.5 · Serve igual para o morador
O morador da ZAS também não procura "rota de evacuação". Ele está num grupo de WhatsApp
do bairro falando de outra coisa. O risco chega ali, no meio do que ele já lê —
exatamente o mesmo mecanismo, em outro canal.

---

## 6 · O que muda na conversa de venda

Antes, a proposta para uma prefeitura era *"ajudamos vocês a cumprir a obrigação legal"*.
Agora tem uma anterior, mais fácil de aceitar:

> **"Vocês já avisam. A placa está lá, vocês pagaram por ela. A gente entrega esse mesmo
> aviso onde ele ainda muda o que a pessoa vai fazer."**

Isso importa porque desarma a objeção mais provável: *"falar de risco espanta turista"*.
A resposta é que **o município já decidiu avisar** — Recife e Jaboatão colocaram as
placas. O que está em discussão não é se avisa, é onde o aviso é lido.

### A tensão honesta, que não dá para esconder
Parte de quem paga — prefeitura, fundo de turismo, operadora — **pode não querer** o
risco visível. É um conflito real entre o cliente e a missão, e ele vai aparecer na
primeira negociação.

A posição do projeto precisa estar decidida antes disso, não durante:

- O risco é descrito **com o que fazer**, nunca como "não venha".
- A fonte é sempre oficial e datada. Não inventamos risco, repetimos o que o órgão
  competente já reconheceu.
- **Um cliente não pode comprar a remoção de um aviso.** Se isso for aceito uma vez, o
  produto vira folheto e perde a única coisa que o torna útil.

> Essa é uma das decisões para a [reunião de domingo](22-reuniao-domingo.md).

---

## 7 · Como saber se está funcionando

A métrica que mede esta definição não é download nem visita. É:

> **Quantas pessoas receberam uma informação de risco que não estavam procurando.**

Na prática, no MVP sem orçamento:

| Sinal | Como medir |
|---|---|
| Chegou quem não procurava risco | Busca de origem: quantos chegaram por "o que fazer em…" e não por "risco em…" |
| O risco foi visto | Toques nos símbolos vermelhos da primeira tela |
| O risco virou ação | Pergunta no fim: *"você mudou alguma coisa no que ia fazer?"* |

---

## 8 · O que isso não é

**Não é alarmismo.** Se toda ficha gritar perigo, as pessoas param de ler — e o aviso
que importa morre junto com os outros. Risco entra quando é real, documentado e
acionável. Em Ouro Preto são dois símbolos vermelhos de seis; numa cidade sem risco
relevante, podem ser zero.

**Não é opinião.** Só entra risco que um órgão competente já reconheceu — Defesa Civil,
Serviço Geológico, Ministério da Saúde, ICMBio, capitania. Risco que a gente deduziu
não vai para a tela.

**Não substitui o alerta oficial.** Sirene, cell broadcast e Defesa Civil continuam
sendo o sistema. Isto é o que existe antes deles.

---

## Fontes

- [Band · PE tem 83 incidentes com tubarões desde 1992](https://www.band.com.br/noticias/pe-tem-83-incidentes-com-tubaroes-desde-1992-24-foram-na-praia-de-piedade-202606011101)
- [Folha PE · Piedade soma 24 incidentes, mesmo número de Boa Viagem](https://www.folhape.com.br/noticias/piedade-soma-24-incidentes-com-tubarao-desde-1992-mesmo-numero-de-boa/491008/)
- [CNN Brasil · O que sabemos sobre os ataques em praias de Pernambuco](https://www.cnnbrasil.com.br/nacional/nordeste/pe/o-que-sabemos-sobre-os-ataques-de-tubaroes-em-praias-de-pernambuco/)
- [National Geographic Brasil · Praias com mais ataques de tubarão no Brasil](https://www.nationalgeographicbrasil.com/meio-ambiente/2024/02/quais-sao-as-praias-com-mais-ataques-de-tubarao-no-brasil)
- [Estado de Minas · Por que Boa Viagem tem tantos tubarões](https://www.em.com.br/trends/2026/06/7436329-por-que-a-praia-de-boa-viagem-em-recife-tem-tantos-tubaroes.html)
- [Morte na Trilha do Primata: polícia investiga falta de sinalização](https://noticias-do-brasil.news/brasil/seguranca/morte-de-canadense-na-trilha-do-primata-polcia-investiga.html)
- [MTur · Consumidor Turista nº 5: turismo seguro em ambientes naturais](https://www.gov.br/turismo/pt-br/centrais-de-conteudo-/publicacoes/consumidor-turista/consumidor-turista-no-5-turismo-seguro-em-ambientes-naturais.pdf)
- [Correio 24h · Muito turista para pouco guia: acidentes no Vale do Pati](https://www.correio24horas.com.br/bahia/muito-turista-para-pouco-guia-o-que-esta-por-tras-dos-acidentes-graves-em-trilhas-no-vale-do-pati-0725)
