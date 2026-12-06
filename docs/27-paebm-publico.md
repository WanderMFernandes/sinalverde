# 27 · Os planos de emergência são públicos?

> Pergunta do time em 06/12/2026: *"os planos das mineradoras das emergências das barragens
> são públicos pras pessoas?"*
>
> **Resposta curta: sim, e mais do que o time imaginava. Baixei dois planos completos
> durante a reunião, sem login, sem cadastro e sem pedir autorização a ninguém.**
>
> **E é exatamente por isso que o projeto existe:** eles são públicos e completamente
> inúteis para um morador.

---

## 1 · O que a lei diz

A **Lei 12.334/2010**, com a redação dada pela **Lei 14.066/2020**, coloca o acesso ao
conteúdo do PAE entre os princípios da Política Nacional de Segurança de Barragens:

> *"a informação e o estímulo à participação direta ou indireta da população nas ações
> preventivas e emergenciais, incluídos a elaboração e a implantação do Plano de Ação de
> Emergência (PAE) **e o acesso ao seu conteúdo, ressalvadas as informações de caráter
> pessoal**"*

⚠️ *O número exato do artigo precisa ser conferido no texto do Planalto — ver lacunas no fim.*

Três coisas que decorrem disso, e que valem destacar:

| O que a lei exige | Por que importa para nós |
|---|---|
| Acesso ao conteúdo do PAE é **princípio**, não favor | Não precisamos de autorização para ler |
| *"ressalvadas as informações de caráter pessoal"* | **A lei desenha exatamente a linha que o nosso projeto já desenhou.** O agregado é público; o cadastro individual não é |
| Representantes da população **devem ser ouvidos** na elaboração do PAE (§ 4º) | Existe um canal formal de entrada que quase ninguém usa |
| O PAE deve conter *"levantamento cadastral e mapeamento atualizado da população existente na ZAS, incluindo a identificação de vulnerabilidades sociais"* (inciso IX) | O dado que queremos **já é obrigatório por lei**. Não estamos inventando uma coleta nova |
| Simulado prático com a população, em periodicidade definida pelo fiscalizador | É o produto do Caminho A |

**O que a lei NÃO diz, pelo que consegui apurar:** não achei na Resolução ANM 95/2022 uma
exigência explícita de **publicar o PAEBM em site**. A norma fala em elaborar, entregar às
autoridades, fazer reuniões com as comunidades, alertar a ZAS e fazer simulado.

**Mas as empresas publicam de todo jeito.** O que vem abaixo é o que eu de fato baixei.

---

## 2 · O que eu baixei (06/12/2026)

| Documento | Empresa | Páginas | Tamanho | Login? | HTTP |
|---|---|---|---|---|---|
| PAEBM Dique de Contenção de Sedimentos 5 — **Seção II** | Anglo American (Sistema Minas-Rio, Conceição do Mato Dentro) | **251** | 88,6 MB | ❌ nenhum | 200 |
| PAEBM Cava de Germano — **Seção I** | Samarco (**Mariana**) | **109** | 5,1 MB | ❌ nenhum | 200 |

Também aparecem publicados, sem login (vistos em resultado de busca, **não baixados**):
ArcelorMittal Serra Azul (Seção II CEDEC, com mapa de PA e ZAS), Anglo American Dique 2
(Seção II, nov/2025), Gerdau e Hydro.

> ### ⚠️ Corrigido em 06/12/2026, mais tarde no mesmo dia
> O time trouxe um **PAEBM da Vale** (Barragem 5 / Mutuca, Nova Lima, abril/2026, **tarjado**).
> O parágrafo abaixo continua verdadeiro sobre o **site** da Vale, mas a conclusão que eu
> tirei dele estava curta: o PAEBM da Vale **chega ao público**, por outro canal e com
> tarjas. Ver [29 · PAEBM da Vale](29-paebm-vale-mutuca.md).
>
> Também estava incompleto dizer que há "seções". São **cinco** — I Caracterização,
> II Defesa Civil, III Ambiental, IV Patrimônio Cultural, V Animais de Produção (esta
> última **só em Minas**). Ninguém publica as cinco.

**A Vale é a exceção visível.** A URL de PAEBM que a busca apontou (`vale.com/paebm1`)
retorna **404**. A página de PAEBM da Vale que existe trata de **agenda de seminários e
audiências públicas**, não de documento para download. O PAEBM da Sul Superior — a barragem
de **Barão de Cocais** — circula publicamente via **The Intercept**, que não é canal oficial
da empresa. 🟡 *Não investiguei a fundo o site da Vale; pode haver outro caminho.*

---

## 3 · O que tem dentro

### Anglo American — Dique 5, Seção II (251 páginas)

Índice: dados básicos sobre barragem/ZAS/ZSS · lista de contatos · níveis de alerta e
emergência · protocolos de ação · sala de controle · sistema de alerta e alarme ·
**evacuação** · **validação das rotas de fuga** · **comunicação de risco voltada às
comunidades** (seminários orientativos, ações com crianças e jovens, eventos de dúvidas) ·
**cadastro da população inserida na ZAS** · **mapas de inundação**.

Dado que está na tabela 2.1, aberta na internet:

- Extensão da ZAS: **10 km**
- População total concernida na ZAS: **255 pessoas**
- Pessoas com necessidades especiais: **6 na ZSS**
- Nome dos municípios e dos córregos atingidos: **listados**
- Revisão 03, de **04/12/2025** — atendendo a comentário técnico nº 165 da **CEDEC**

E o template da Tabela 10.1 — *Perfil da população* — tem exatamente estas colunas:

```
MUNICÍPIO | Nº DE PESSOAS SEM DIFICULDADE DE LOCOMOÇÃO
          | Nº DE PESSOAS COM DIFICULDADE DE LOCOMOÇÃO | TOTAL
```

> **Isso é o nosso campo `precisa_ajuda_locomocao`, publicado, agregado por município.**
> Neste dique específico o valor é "não se aplica" porque não há comunidade na ZAS. Mas o
> formato é público e padronizado — numa barragem com comunidade, esses números estão lá.

### Samarco — Cava de Germano, Seção I (109 páginas, **Mariana**)

Revisão 17, de 10/12/2024. Contém, entre outras coisas:

- Definição da ZAS com o critério: *tempo de chegada da onda de inundação igual a 30
  minutos, ou 10 km*
- Sirenes identificadas por código e local — ex.: `79SR100 – Bento Rodrigues (lado Rio
  Gualaxo)`, `79SR101 – Bento Rodrigues (lado Vila SAMARCO)`
- **Tabela 12.1 — Relação de pontos de encontro e número de pessoas esperadas por ponto de
  encontro na ZAS**, com nome do ponto, população estimada, área em m², e verificação de
  densidade (< 3 pessoas/m²):

| Ponto de encontro | Pessoas | Área (m²) | Pessoas/m² |
|---|---|---|---|
| Ponto 01, Reservatório Cava | 58 | 104,453 | 0,56 |
| Ponto 02, Ombreira Direita Cava | 51 | 749,706 | 0,07 |
| Ponto 03, Ombreira Esquerda Cava | 144 | 136,15 | 1,06 |
| Ponto 04, Pinheirinho | 131 | 142,247 | 0,92 |
| Ponto 20, Crista OE Cava | 17 | 103,956 | 0,16 |
| Ponto 21, Bacia do Chico | 0 | 182,725 | 0,00 |
| Ponto 44, Pé da Cava | 0 | 161,705 | 0,00 |
| **Total** | **401** | | |

- E o rodapé da tabela entrega outra coisa valiosa: a população foi estimada *"como sendo
  equivalente ao total de pessoas que no último simulado (**25/04/2024**) compareceram aos
  pontos de encontro."*

> **Leia esse rodapé duas vezes.** A própria empresa diz que o número de pessoas esperadas
> num ponto de encontro é a quantidade que **apareceu no último simulado**. Ou seja: a
> medida de preparo da população é a lista de presença. **É exatamente a lacuna que o
> Caminho A ataca** — e agora temos a frase da própria Samarco, num documento público,
> dizendo isso.

---

## 4 · As cinco consequências para o projeto

### 4.1 · Não precisamos de autorização para começar
A premissa de que "primeiro precisamos que a mineradora ou a Defesa Civil nos dê o PAEBM"
**está errada**. ZAS, pontos de encontro, rotas de fuga, sirenes e mapas de inundação de
várias barragens estão baixáveis agora. **Inclusive de Mariana.** Isso remove o maior
bloqueio que o time supunha ter.

### 4.2 · A objeção "não publique que minha cidade é perigosa" já está respondida pela indústria
A Anglo American publica, em PDF aberto, quantas pessoas com dificuldade de locomoção estão
na zona de inundação da própria barragem. Se a **mineradora** publica isso, uma prefeitura
não tem como alegar que publicar *"esta trilha costuma ter cobra"* é exposição indevida.

### 4.3 · Isto confirma a tese do produto, com prova
Um PDF de **251 páginas e 88 MB**, revisão 03, tipo de emissão *"PARA CONHECIMENTO"*, com
mapa de simulação hidráulica de propagação de onda, **é juridicamente "acesso ao conteúdo
do PAE".**

Nenhum morador vai ler isso. Nunca.

> **A distância entre "está disponível" e "chegou na pessoa" é a empresa inteira.**
> Ver [25 · Definição](25-definicao.md).

### 4.4 · Ganhamos uma fonte de dados de graça — com uma regra
Dá para montar a camada de barragem do MVP a partir de documento público, sem pedir nada.

🔴 **A regra, que não se negocia:** o **agregado** é público (contagem por município, ponto
de encontro, área, rota). O **cadastro individual** não é — a própria lei ressalva *"as
informações de caráter pessoal"*. Nunca republicar nome, endereço ou condição de saúde de
ninguém. A linha da LGPD e a linha da Lei 14.066 são a mesma linha, e ela já está no
[08 · Riscos e LGPD](08-riscos-lgpd.md).

### 4.5 · "Público" não quer dizer "completo"
A Anglo publicou a **Seção II**. A Samarco publicou a **Seção I**. São seções diferentes de
documentos diferentes. Não há garantia de que o plano inteiro de qualquer barragem esteja
publicado, e um PDF da Gerdau aparece em busca com a marca *"This content is RESTRICTED"* —
publicado e rotulado como restrito ao mesmo tempo. 🟡 *Não verifiquei esse último.*

**Então:** dá para trabalhar com o que está público, mas não dá para prometer cobertura
completa de uma barragem sem conferir caso a caso.

---

## 5 · O que fazer com isso

| Quando | O quê |
|---|---|
| **Esta semana** | Baixar e guardar o PAEBM da Cava de Germano (Mariana) — é o documento da cidade onde o projeto nasceu |
| **Esta semana** | Procurar no site da Vale a seção de Ouro Preto/Catas Altas/Mariana e de Barão de Cocais; a URL de PAEBM que a busca dá está 404 |
| **No MVP** | Testar o fluxo inteiro com uma barragem cujo PAEBM é público: ZAS → ponto de encontro → frase em português → WhatsApp |
| **Na conversa com a Defesa Civil** | Chegar tendo lido o PAEBM. Muda completamente a conversa: não é estudante pedindo dado, é alguém que leu as 109 páginas |
| **Na conversa com a mineradora** | O rodapé da Tabela 12.1 da Samarco é o slide de abertura do Caminho A |

---

## 6 · Lacunas desta pesquisa

| O que não confirmei | Situação |
|---|---|
| Número exato do artigo da Lei 12.334/2010 que traz o acesso ao PAE | 🔴 Conferir no texto do Planalto. A citação do conteúdo está correta; o número do artigo, não checado |
| Se a Resolução ANM 95/2022 exige publicação em site | 🟡 Não achei a exigência. Precisa ler o texto integral da resolução, não um resumo |
| Se a Vale publica PAEBM em canal oficial | 🟡 A URL que a busca aponta dá 404. Não varri o site |
| Se o PAEBM da Sul Superior (Barão de Cocais) tem versão oficial pública | 🔴 O que circula é via The Intercept, não canal da empresa |
| Se o PAEBM completo (todas as seções) de alguma barragem está público | 🔴 Vi seções isoladas de empresas diferentes |
| O que a LAI (Lei 12.527/2011) renderia se pedíssemos o PAEBM à ANM ou à Defesa Civil municipal | 🔴 Não testado. **Vale testar — é de graça e o prazo legal é de 20 dias** |

---

## Fontes

- **Lei 14.066, de 30/09/2020** (altera a Lei 12.334/2010) —
  [planalto.gov.br](http://www.planalto.gov.br/ccivil_03/_Ato2019-2022/2020/Lei/L14066.htm)
- **Lei 12.334, de 20/09/2010** (PNSB) —
  [ANMlegis](https://anmlegis.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&link=S&tipo=LEI&numeroAto=00012334&seqAto=000&valorAno=2010&orgao=NI&cod_modulo=405&cod_menu=6783)
- **Resolução ANM nº 95, de 07/02/2022** (texto oficial) —
  [gov.br/anm](https://www.gov.br/anm/pt-br/assuntos/barragens/legislacao/resolucao-no-95-2022.pdf/@@download/file)
- **PAEBM Dique 5 — Seção II**, Anglo American, rev. 03 de 04/12/2025, 251 p. —
  [brasil.angloamerican.com](https://brasil.angloamerican.com/~/media/Files/A/Anglo-American-Group-v9/Brazil/barragem/paebms/aa-brasil-paebm-dique-5-secao-ii.pdf)
- **PAEBM Cava de Germano — Seção I**, Samarco, rev. 17 de 10/12/2024, 109 p., Mariana —
  [samarco.com](https://www.samarco.com/wp-content/uploads/2025/03/G102600-O-1RT003_R-17Relatorio-PAEBM-Cava-de-Germano.pdf)
- **PAEBM Serra Azul — Seção II CEDEC, mapa de PA e ZAS**, ArcelorMittal —
  [brasil.arcelormittal.com](https://brasil.arcelormittal.com/serra-azul/docs/paebm-secao-ii-cedec-mapa-pa-zas)
- **PAEBM Sul Superior** (Barão de Cocais), hospedado pelo The Intercept — **não é canal
  oficial da Vale** — [theintercept.com](https://theintercept.com/document/paebm/)
