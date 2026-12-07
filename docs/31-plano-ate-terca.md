# 31 · Plano até terça, 08/12, à tarde

> Escrito domingo, 06/12/2026. **Alvo: apresentação para o Fábio na terça à tarde.**
> Janela real: domingo à noite, segunda inteira, terça de manhã.


> **Atualização de 06/12:** a Fase 0 fechou, e três coisas mudaram este plano.
> (1) A geometria oficial do risco está no repositório — ZAS, 606 rotas de fuga, 95
> pontos de encontro, 429 setores de deslizamento: ver [32](32-geodados-paebm.md).
> (3) O escopo virou **seis barragens**, e o estado oficial delas é mais forte do que
> esperávamos: seis de seis em alerta ou emergência em 02/12/2026, e **cinco das seis
> na lista da ANM de barragens sem estabilidade declarada** na campanha de setembro de
> 2026 — 5 das 14 de todo o estado de Minas. Ver
> [34 · O estado oficial das seis barragens](34-estado-oficial-das-barragens.md). Isso
> acrescenta **duas telas candidatas**: a linha do tempo dos boletins mensais (a camada
> que ninguém mantém) e a Água Fria (mesma criticidade das outras, mapa vazio porque o
> plano não é alcançável). A segunda provavelmente é a tela mais forte da apresentação.
> (2) Os riscos que a demo mostra estão definidos e categorizados em
> [33 · A taxonomia de riscos](33-taxonomia-de-riscos.md): a demo leva **quatro**,
> um por regime — barragem (`emergencia`), deslizamento (`permanente`), cabeça
> d'água (`episodico`) e buraco/piso escorregadio (`cronico`). A tela que fecha a
> apresentação é a Cachoeira do Pinguela: uma trilha, dois riscos, o mesmo gesto.

---

> **Nota de 07/12.** O plano previa quatro telas e listava "riscos menores"
> como a primeira coisa a cortar. Foi cortada — e isso estava errado, não de
> execução mas de leitura do produto: o que o plano chamava de "risco menor" é
> a maior parte do inventário. Entrou uma quinta tela, *A cidade inteira*, e a
> taxonomia virou a espinha da interface. Ver [37](37-mapa-multirrisco.md).

> **Nota de 07/12, mais tarde.** "Telas" também saiu do vocabulário. O plano
> previa telas que se substituem, e o que existe agora é **um mapa só**, de
> Minas Gerais até a rua, em que o zoom decide o nível de detalhe — os botões
> movem a câmera, não trocam de mapa. Os cinco momentos da apresentação
> continuam os mesmos; o que mudou é que são cinco lugares do mesmo mapa, e
> dá para ir de um ao outro rolando o mouse. Ver
> [36](36-motor-do-mapa.md), seção 4.

## O alvo: quatro telas

Apresentação para mentor não se ganha com cobertura. Se ganha com **três ou quatro telas que
não deixam resposta.** Tudo neste plano serve a estas quatro:

| # | Tela | O que prova |
|---|---|---|
| **1** | **O que a pessoa vê** — a ficha de Ouro Preto no celular, primeira tela, sem rolar | Que o produto existe e é simples |
| **2** | **Onde isso está** — mapa de Minas, as barragens, o recorte de Ouro Preto e Mariana | A escala do problema |
| **3** | **Um lugar de verdade** — zoom em Antônio Pereira e em Bento Rodrigues | Que não é maquete: é gente e endereço |
| **4** | ⭐ **O que o sistema oficial diz a um morador** — os vazios do mapa | **O argumento.** É esta que ganha a reunião |

**A tela 4 é a tese.** Depois da decisão de só desenhar o que está nos manuais, os espaços em
branco do mapa deixam de ser falha nossa e viram a prova: *isto é tudo que o sistema oficial
entrega a quem mora lá.*

---

## As quatro decisões tomadas (06/12)

| | Decisão |
|---|---|
| **Rotas** | **Só o que está nos manuais**, com fonte citada. Onde o PAEBM não diz, o mapa mostra o vazio e a frase *"o caminho não está publicado"* |
| **Base do mapa** | **Desenhada por nós, em vetor.** Geometria real do IBGE e do OSM, renderizada em SVG no estilo da marca. **Zero requisição externa** |
| **Escopo** | **Ouro Preto + Mariana.** Distritos: Antônio Pereira, Miguel Burnier, Lavras Novas, Santa Rita · Bento Rodrigues, Paracatu, Santa Rita Durão |
| **Ocasião** | Apresentação para o Fábio → acabamento nas quatro telas, resto pode ficar pela metade |

---

## ⚠️ O risco número 1, dito antes de tudo

**Eu ainda não tenho um único PAEBM de Ouro Preto ou de Mariana com ponto de encontro de
comunidade.** O que tenho é:

| Documento | Serve para Ouro Preto / Mariana? |
|---|---|
| Samarco, **Cava de Germano** (Mariana) | 🟡 Tem a Tabela 12.1 com 7 pontos de encontro — **mas todos dentro da área industrial.** São pontos de trabalhador, não de comunidade |
| Anglo, Dique 5 | ❌ Conceição do Mato Dentro. E sem comunidade na ZAS |
| Vale, Barragem 5 (Mutuca) | ❌ Nova Lima. É Seção I — pontos de encontro estão na Seção II, que não temos |

**Então o plano inteiro passa por um portão: a Fase 0.** Se não achar PAEBM com ponto de
encontro de comunidade em Ouro Preto ou Mariana, as telas 3 e 4 mudam de forma — ver o
Plano B.

---

## Fase 0 · O portão — domingo à noite

**Tudo depende disto. Se travar aqui, o resto do plano muda.**

| | Tarefa | Saída esperada |
|---|---|---|
| 0.1 | **SIGBM / ANM**: todas as barragens de Ouro Preto e Mariana — coordenada, nível de emergência, DPA, categoria de risco, empreendedor | Tabela verificada. **Fecha também a pendência do [30 · Barragens de Ouro Preto](30-barragens-ouro-preto.md)** |
| 0.2 | **Caçar PAEBM** de Forquilha I/II/III, Doutor, e das estruturas de Mariana | Site da Vale por região, site da Samarco, acervo da ALMG |
| 0.3 | **IBGE malhas**: contorno de MG, dos 853 municípios, e dos distritos de Ouro Preto e Mariana | GeoJSON, simplificado |
| 0.4 | **OSM**: vias principais, manchas urbanas e nomes de lugar dos distritos | Via Overpass |
| 0.5 | **Setores de risco geológico** de Ouro Preto (SGB/PMRR): existe geometria ou só PDF? | Decide se o deslizamento vira camada ou só texto |

> **Ponto de decisão no fim da Fase 0.** Se 0.2 vier vazio, eu aviso na hora e ajusto o plano
> antes de construir qualquer coisa em cima de areia.

---

## Fase 1 · O motor do mapa — domingo tarde da noite / segunda de manhã

Sem isso não há tela 2, 3 nem 4.

- Pipeline de geometria: baixar → simplificar (Douglas-Peucker) → quantizar coordenada →
  embutir. **Orçamento de tamanho: até ~600 KB no total**, servido do mesmo domínio
- Renderizador SVG com três níveis de zoom: **Minas → município → distrito**
- Navegação: clicar entra, voltar sai. Funciona no dedo, em celular
- Estilo: a paleta da marca que já passou na validação de contraste, claro e escuro

**Critério de pronto:** abre em 1 segundo num celular, sem internet, e dá para navegar de
Minas até Antônio Pereira com o dedo.

---

## Fase 2 · As camadas de risco — segunda

Ordem de construção, da mais certa para a mais incerta:

| Ordem | Camada | Fonte | Confiança |
|---|---|---|---|
| 1 | **Barragens** — ponto, nome, empreendedor, nível | SIGBM | 🟢 Alta |
| 2 | **Mancha de inundação / ZAS** | PAEBM. Se só houver imagem no PDF, traço aproximado **e digo que é aproximado** | 🟡 Depende da Fase 0 |
| 3 | **Pontos de encontro** | PAEBM, literal | 🔴 Depende da Fase 0 |
| 4 | **Setores de risco geológico** | SGB / PMRR | 🟡 Depende de 0.5 |
| 5 | **Riscos menores** — ladeira, trilha, ponto de fauna | Nossos, marcados como nossos | 🟢 |

**Separação que você pediu:**
- **Riscos gerais** → aparecem na ficha. Clicar abre o mapa no lugar certo, com mais informação
- **Riscos menores** → só no mapa, aparecem conforme o zoom

### Bento Rodrigues entra diferente — e isso não é detalhe

Fundão **rompeu em 2015** e Bento Rodrigues foi destruído. **Não é ZAS ativa.** Mostrar Bento
com rota de fuga seria errado e desrespeitoso.

> Bento entra como **memória**: a mancha do que aconteceu, a distância que o rejeito
> percorreu, e o que existia ali. É a tela que explica por que o resto importa.

---

## Fase 3 · A ficha nova e a ligação ficha ↔ mapa — segunda à noite

- Revisar os riscos de Ouro Preto com o que a Fase 0 confirmar — *"os riscos certos"*
- Acrescentar a camada barragem à ficha, em frase: nada de número
- **Cada risco geral da ficha vira botão** → abre o mapa no lugar, com a informação
- Ficha de Mariana, a partir do mesmo motor
- A regra de dezembro continua valendo: **o público lê frase, não tabela.** O banco é nosso

---

## Fase 4 · As quatro telas e o polimento — terça de manhã

- Montar e ensaiar a sequência das quatro telas
- **Construir a tela 4**, que é a que ganha: o que o sistema oficial entrega a um morador
- Rodar no celular de verdade, não no navegador do computador
- Conferir contraste em claro e escuro
- Publicar e testar o link em rede móvel, não no WiFi

---

## O que corta primeiro, se o tempo apertar

Em ordem. O que está embaixo cai antes.

| | |
|---|---|
| 1 | Riscos menores no mapa |
| 2 | Ficha de Mariana *(o mapa de Mariana fica; a ficha cai)* |
| 3 | Setores de risco geológico como camada → vira texto |
| 4 | Modo escuro do mapa |
| 5 | Distritos além de Antônio Pereira e Bento Rodrigues |

**Não corta nunca:** as quatro telas, o aviso de não-validação, e a citação de fonte em cada
camada.

---

## Plano B, se a Fase 0 não achar ponto de encontro

Não é derrota — é outra tela, e possivelmente melhor.

O mapa mostra **o que existe**: barragem localizada, nível de emergência, município na ZAS.
E mostra **o que não existe**: nenhum ponto de encontro publicado, nenhuma rota, nenhuma
placa registrada.

> A tela 4 então diz: *"Procuramos em documento público, no site das empresas e no acervo da
> Assembleia. Isto é tudo que um morador de Antônio Pereira consegue achar sobre para onde
> correr."*
>
> **Se a resposta for "quase nada", isso é mais forte que qualquer rota desenhada.** E é
> honesto, que é a única coisa que não podemos perder.

---

## O que eu preciso de vocês

| | Quem | O quê |
|---|---|---|
| 🟢 **Vale muito, custa pouco** | Quem puder | **Uma foto de placa de rota de fuga ou de sirene**, em Antônio Pereira ou onde houver. Com o celular mesmo. Uma foto real numa apresentação vale mais que dez telas |
| 🟡 Se der | Qualquer um | Se alguém conhecer morador de Antônio Pereira ou de Miguel Burnier: *"você sabe onde é o ponto de encontro?"*. Uma resposta já é dado |
| 🔵 Decisão | Time | Confirmar Ouro Preto como cidade-piloto — está em aberto desde a reunião de hoje ([20 · Caminhos](20-caminhos.md)) |

---

## Linha do tempo

```
DOM 06/12  noite      FASE 0 · o portão          ← começo agora
           madrugada  FASE 1 · motor do mapa
SEG 07/12  manhã      FASE 1 · termina
           tarde      FASE 2 · camadas de risco
           noite      FASE 3 · ficha + ligação
TER 08/12  manhã      FASE 4 · as 4 telas, celular, publicar
           TARDE      ▶ FÁBIO
```

**Próximo aviso:** no fim da Fase 0, com o resultado do portão — se achei PAEBM de Ouro
Preto e Mariana, ou não. É o que decide o resto.
