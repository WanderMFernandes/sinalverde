# O registro de `afirmacao`, campo a campo

A fonte da verdade é `dados/afirmacao.py`. Este arquivo explica o **porquê** de cada campo,
que é o que o código não consegue dizer.

## `lugar`
O nome como vai aparecer na frase. Entra como nome próprio nos moldes, então escreva do
jeito que o leitor reconhece: *"Mariana (sede)"*, não *"mariana_sede"*.

## `categoria`
Uma das de `CATEGORIAS`: `barragem`, `terreno`, `clima`, `sismo`, `vulcao`, `socorro`,
`doenca`, `transito`, `deslizamento`. A lista é fechada de propósito — categoria nova entra
no código com a decisão escrita, não por digitação distraída.

Duas estão em `CATEGORIAS_FECHADAS` e **não aceitam afirmação nem contribuição**: `crime`
(mapa de crime em grão fino é proibido desde `docs/33`) e `dificuldade_locomocao` (dado
sensível, acesso auditado, nunca público).

## `molde` e `valores`
O molde é a frase; os valores são o que entra nos encaixes. **O texto não é guardado.**
Um valor pode ser traduzível ele mesmo — um dicionário com `pt`, `en` e `es` — e aí ele
carrega artigo e concordância inteiros ("a farmácia mais próxima").

## `numero` e `unidade`
O número **que está na fonte** ou que você calculou dela. Molde com `exige_numero` não
publica sem ele. `unidade` é texto livre curto (`m`, `km`, `mm`, `graus`, `sismos`) e serve
para conferência humana, não para conversão automática.

## `nivel`
1 mundial calculado, 2 nacional oficial, 3 campo nosso. É o campo que deixa "mundial" ser
honesto: o relatório mostra em que nível cada frase está, e um lugar só com nível 1 recebe
um relatório mais fino **e diz isso**.

## `fonte`
`{nome, url, data}`. `data` é a data da publicação da fonte quando ela tem uma, ou da nossa
coleta quando a fonte é contínua (uma API, por exemplo) — e aí escreva `"contínuo"` ou a
data de hoje, nunca uma data inventada de "atualização".

## `licenca`
**Nulo barra a publicação.** Esse é o ponto. Escreva por extenso, com a URL dos termos, e
inclua a ressalva quando houver (a ODbL do OSM tem compartilhamento pela mesma licença).
"Dado público" não é licença: é adjetivo.

**Três estados, não dois** (decidido em 10/12/2026; `docs/42`, PARTE L):

1. **licença lida e escrita por extenso** — o caso normal.
2. **nulo** — não achou os termos, ou eles não são claros. Barra.
3. **`afirmacao.FATO_PUBLICADO`** — o número que um órgão oficial divulga *justamente para
   que as pessoas saibam*: telefone de emergência, por exemplo. Direito autoral protege a
   expressão, não o fato; a frase que vai para a tela é nossa, montada do molde.

O estado 3 **não é passe livre**, e a linha que o separa do 1 é **compilação contra fato**:
a base do OpenStreetMap continua sob ODbL, porque ali copiaríamos o banco deles. Um telefone
não é um banco.

E ele tem guarda própria em `publicavel()`, que recusa se faltar qualquer uma:

- `fonte.url` — alguém tem de poder conferir;
- citação literal na `nota`;
- **o número tem de aparecer dentro da citação.** Citação que não contém o número não prova
  nada — é o erro do passo 3 da skill, "se você não consegue citar, você tem uma lembrança".

## `validada_por`
Quem **foi lá** e conferiu. Nenhuma skill, nenhum script e nenhum LLM preenche isto. As 606
rotas de fuga do PAEBM estão com `null` desde o começo, e é por isso que o produto não as
apresenta como oficiais.

## `nota`
Onde vai a **citação** da fonte que contém o número, e o método quando houver
(`"amostrado em -44.1719, -21.1103; z=13"`). É o campo que permite a outra pessoa refazer o
seu trabalho sem repetir a sua busca.

## `conflito_com`
Quando duas fontes dizem coisas diferentes, registre as duas e aponte uma para a outra.
Contradição entre fontes oficiais é informação. Esconder a mais inconveniente é a forma mais
fácil de o banco ficar bonito e errado.

## `lacuna: true`
O registro de que **não sabemos**. Tem molde (`lacuna_*`), não tem número e não tem nível.
É publicável sempre, porque publicar a pergunta é o que alimenta a caixa de contribuição do
produto — onde o usuário **envia** informação nova, sem mexer no que já está lá.
