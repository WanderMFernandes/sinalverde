---
name: captacao-de-afirmacao
description: Capta um dado de risco sobre um lugar e devolve um registro de `afirmacao` pronto para o banco — com número, fonte, data, nível de cobertura e licença — ou devolve a recusa explícita quando a fonte não dá número. Use sempre que alguém pedir para levantar, pesquisar, captar, conferir ou atualizar risco de um lugar (barragem, deslizamento, sismo, vulcão, clima, doença, trânsito, socorro), para preencher o banco de um município, distrito ou destino turístico, ou para checar se uma afirmação que já está no banco continua de pé. Use também quando o pedido não disser "afirmação" nem "banco de dados": "o que a gente sabe de risco em Tiradentes?", "levanta os dados de Capitólio", "tem barragem perto de Cusco?" e "confere se aquele número da mancha ainda vale" são exatamente este trabalho.
---

# Captação de afirmação

## Por que esta skill existe

O banco do projeto não guarda "cidade → riscos". Guarda **afirmações verificáveis**: uma
frase que carrega o próprio número, a própria fonte, o próprio nível de cobertura e a
própria licença. O motivo está em `docs/42`: o escopo é mundial, e tratar cobertura como
sim/não ou deixa o mundo inteiro de fora ou enche o relatório de linguiça.

Preencher isso à mão não escala para o planeta. Esta skill é o trabalhador que preenche —
e, mais importante, **o trabalhador que sabe voltar de mãos vazias.**

## A regra que vale mais que todas as outras

> **Voltar sem número é resultado. Voltar com número inventado é defeito que só aparece
> quando alguém se machuca.**

Vale a pena entender por quê, porque isso muda o jeito de trabalhar. O produto existe para
**tranquilizar** quem ia deixar de viajar por medo. Um número que não está em fonte nenhuma
vira uma frase que diz que o lugar está bem — e ninguém depois de você consegue distinguir
essa frase de uma verdadeira. O relatório não mostra de onde veio a sua confiança; mostra o
número e a fonte que você escreveu.

E a lacuna não é fracasso: o produto **publica o que não sabe** e pede ajuda ("não sabemos
X em Tiradentes; se você souber, conte para nós"). Uma recusa bem registrada vira conteúdo.
Um número inventado vira processo.

## O caminho

### 1. Entenda o pedido: lugar + categoria

Lugar é coordenada, não nome. Se vier só o nome, geocodifique antes (o projeto usa
Nominatim, com o User-Agent genérico `sinal-verde-mapa-de-risco/1.0` — nunca o e-mail de
ninguém). Categoria tem que ser uma das de `dados/afirmacao.py`: `barragem`, `terreno`,
`clima`, `sismo`, `vulcao`, `socorro`, `doenca`, `transito`, `deslizamento`.

Se o pedido for amplo ("o que a gente sabe de Capitólio?"), quebre em uma afirmação por
categoria e trabalhe uma de cada vez. Uma afirmação que tenta falar de duas coisas não é
verificável.

### 2. Ache a fonte primária

`references/fontes.md` lista o que o projeto já usa, por categoria e por nível. Comece por
lá — é mais rápido e mantém as fontes consistentes entre lugares.

**Um blog, um jornal ou um LLM citando um número oficial não é a fonte.** É uma pista. Vá
ao documento original. Se você só conseguir chegar à pista, isso não vira afirmação: vira
anotação de "onde procurar", e você devolve a lacuna.

Por que tanto rigor: o número que importa aqui é o que alguém vai conferir. Se a pessoa
clicar na fonte e não achar o número, o produto inteiro perde a credibilidade que é a sua
única vantagem sobre um chatbot.

### 3. Extraia a **citação** que contém o número

Não basta ler e anotar. Copie o trecho da fonte onde o número aparece, e guarde no campo
`nota`. Se você não consegue citar, você não tem o número — tem uma lembrança.

Isso também protege de um erro comum e silencioso: a fonte dá um número **parecido** com o
que foi pedido (altura da barragem onde se queria profundidade da mancha, população do
município onde se queria população da ZAS). Com a citação ao lado, quem revisa percebe.

### 4. Decida o nível pela regra, não pela sensação

| Nível | Quando | Teste |
|---|---|---|
| **1 · mundial calculado** | Você calculou de uma fonte que cobre o planeta inteiro | A mesma conta roda em Kyoto e em Catas Altas sem ninguém ter ido lá? |
| **2 · nacional oficial** | Um órgão de um país publicou | Existe porque aquele país abriu o dado. Em outro país, não existiria |
| **3 · campo nosso** | Alguém do time foi lá, ou consolidou documento que ninguém mais consolidou | Se a gente sumir, esse dado some |

Na dúvida entre 1 e 2, pergunte: *funcionaria em outro continente?* Se não, é 2.

### 5. Leia a licença **na origem**

Este é o campo que o resto do mundo esquece e que para nós decide se dá para vender.
Abra a página de termos da fonte e leia. Não deduza, não copie de outra skill, não suponha
que "dado público" quer dizer "dado revendível".

- Achou e entendeu → escreva a licença por extenso, com a URL.
- Não achou, ou não é claro → **deixe `licenca` nulo**. A afirmação entra no banco e **não
  vai para a tela** — é o `publicavel()` fazendo o trabalho dele.
- **É um número que o órgão divulga para que as pessoas saibam** — telefone de emergência é
  o caso puro → use `afirmacao.FATO_PUBLICADO`. Direito autoral protege a expressão, não o
  fato, e a frase é do nosso molde. **Não vale para compilação**: a base do OSM continua sob
  ODbL, porque ali copiaríamos o banco deles. Veja `references/esquema.md` antes de usar —
  há guarda, e ela recusa citação que não contenha o número.

Já sabemos de uma armadilha: o OpenStreetMap é ODbL, que tem **compartilhamento pela mesma
licença**. Banco derivado que a gente distribua pode ter de sair sob ODbL. Registre a
ressalva por extenso em vez de escrever só "aberta".

### 6. Escolha o molde. Não escreva prosa

`dados/moldes.py` tem os moldes. A afirmação guarda **molde + valores**, nunca a frase —
é assim que três idiomas custam três linhas em vez de três revisores.

- Molde existe → use, e preencha os `valores` que ele pede.
- Nenhum molde serve → **não invente um texto solto.** Proponha o molde novo nos três
  idiomas, marque como `molde_proposto: true`, e deixe para revisão humana.

Ao propor molde, duas armadilhas já medidas:

1. **Nenhum artigo com gênero ao lado de um encaixe.** `"O {equipamento} mais próximo"` com
   `{equipamento}="farmácia"` imprime *"O farmácia mais próximo"*. Inglês não tem gênero,
   então o defeito passa por quem revisa o inglês. A concordância mora **dentro** do valor
   traduzível, que é a locução inteira. `moldes.sem_genero_junto_do_encaixe()` recusa.
2. **A palavra "seguro" não entra em molde nenhum, em idioma nenhum** — nem "safe", nem
   "a salvo". `moldes.sem_a_palavra_proibida()` recusa.

### 7. Monte o registro e **confira com o script**

```bash
python3 -I .claude/skills/captacao-de-afirmacao/scripts/confere.py registro.json
```

Ele valida contra o `dados/afirmacao.py` de verdade — categoria, nível, fonte, molde,
idiomas, e se a afirmação é publicável. Rodar o script é mais rápido e mais confiável que
reler o próprio trabalho, e ele pega o erro que você não procuraria.

## Quando recusar, e como recusar bem

Recuse o número quando:

- a fonte não dá número, só adjetivo ("área de risco elevado", sem quantidade);
- a fonte dá número para **outra coisa** parecida;
- a fonte é secundária e você não chegou à primária;
- a fonte é de data que não dá para determinar;
- a fonte contradiz outra fonte e você não sabe qual vale.

A recusa vira um registro de **lacuna**, que é conteúdo de primeira classe:

```json
{"lugar": "Tiradentes", "categoria": "doenca", "molde": "lacuna_doenca",
 "lacuna": true, "valores": {"lugar": "Tiradentes"},
 "nota": "SINAN tem o dado por município mas não achei recorte por localidade; procurar na Secretaria de Saúde de MG"}
```

No último caso — duas fontes se contradizendo — registre **as duas** afirmações e aponte
uma para a outra com `conflito_com`. Contradição entre fontes oficiais é informação, e
esconder a mais inconveniente é a forma mais fácil de o banco ficar bonito e errado.

## O que nunca fazer

- **Nunca escrever que um lugar é seguro.** Nem como conclusão sua, nem citando. A regra
  governa a nossa voz; texto oficial de terceiro, quando precisa aparecer, vai entre aspas
  e atribuído, nunca na frase de molde.
- **Nunca preencher `numero` de memória.** Se você "sabe" a altitude de Cusco, isso não é
  fonte. Meça ou cite.
- **Nunca preencher `validada_por`.** Esse campo é de quem foi em campo. As 606 rotas de
  fuga do PAEBM têm `validada_por: null` desde o começo e por isso nenhuma é apresentada
  como oficial. Uma skill não valida nada.
- **Nunca promover risco inferido a alerta.** Repassar aviso do INMET, atribuído ao INMET,
  é permitido e não é inferência. Concluir sozinho que vai dar enchente, não.
- **Nunca mapear crime em grão fino**, e nunca tornar público `dificuldade_locomocao` —
  são as duas categorias fechadas em `dados/afirmacao.py`.

## O formato de saída

Devolva **JSON**, uma lista de registros, e nada mais no arquivo:

```json
[
  {
    "lugar": "Tiradentes",
    "categoria": "terreno",
    "molde": "altitude",
    "valores": {"lugar": "Tiradentes"},
    "numero": 927,
    "unidade": "m",
    "nivel": 1,
    "fonte": {"nome": "ladrilhos de elevação terrarium (SRTM/NASA e outras)",
              "url": "https://github.com/tilezen/joerd", "data": "contínuo"},
    "licenca": "dado público; ver https://github.com/tilezen/joerd",
    "validada_por": null,
    "nota": "amostrado em -44.1719, -21.1103; z=13",
    "conflito_com": null
  }
]
```

Depois de gravar, rode o `confere.py` e **cole a saída dele** na sua resposta. Em seguida
diga, em uma linha por item: o que entrou, o que virou lacuna, e o que ficou barrado por
licença. Essas três contas são o que a pessoa precisa saber para decidir o próximo passo.

## Leituras

- `references/esquema.md` — cada campo do registro, o que aceita e por quê.
- `references/fontes.md` — as fontes por categoria e por nível, com o que cada uma dá e o
  que cada uma não dá. **Leia antes de sair procurando**: metade do trabalho já está feita.
