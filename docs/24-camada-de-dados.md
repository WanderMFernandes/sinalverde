# 24 · A camada de dados abrangentes

> Pesquisa feita em 04/12/2026 a pedido do Wander: *"pesquise também essa ideia de dados
> abrangentes que seria bom ter no app, que seria atrativo para o público geral e o app ser
> reconhecido por eficiência — clima, cultura, como disse."*
>
> **Esta não é uma lista de ideias. É um teste.** Chamei as APIs, puxei os dados, montei
> uma ficha de lugar funcionando e anotei o que quebrou. O script está em
> [`../dados/ficha_demo.py`](../dados/ficha_demo.py) e roda com Python puro, sem instalar nada.

---

## 1 · A resposta curta

A ideia **funciona e os dados existem** — mais do que eu esperava, de graça, sem cadastro.
Montei em uma tarde uma ficha de Ouro Preto com clima histórico de 10 anos, previsão de 5
dias e fauna de risco documentada.

Mas a pesquisa achou três coisas que mudam a estratégia:

1. **O concorrente da camada pública não é o PROX. É o Google.** 79% dos brasileiros começam
   o planejamento de viagem pelo Google. Competir com ele em amplitude é perder.
2. **Dado de API pública não é diferencial** — é commodity. Se o app inteiro for feito de
   fonte aberta, qualquer um reproduz num fim de semana. O que não se copia é o dado que
   vocês criam.
3. **A informação mais valiosa é a hiperlocal, e é justamente a que nenhuma API tem.**
   Foi aí que achei o argumento mais forte do projeto — está na seção 4.

---

## 2 · Onde o público geral busca hoje (e por que isso importa)

| Fonte | Número | Pesquisa |
|---|---|---|
| **Google** como ponto de partida | **79%** | State of Search Brasil 6 · 4.157 pessoas, jun–jul/2025 |
| Redes sociais como fonte relevante | 49% (63% entre 16–24 anos) | MTur + Nexus |
| Instagram como principal inspiração | 1º lugar absoluto | TRVL Lab, 2025 |
| Já quiseram ir a um destino depois de viralizar | 76,9% | Imaginadora |

> ⚠️ Metodologias diferentes: a primeira mede **canal de busca**, a segunda **relevância na
> decisão**, a terceira **inspiração**. Não são comparáveis. Confira na fonte antes de usar
> em pitch.

### A consequência estratégica

Isso **não** significa "faça um perfil no Instagram". Significa duas coisas mais úteis:

**(a) Não dispute com o Google. Seja o resultado que ele devolve.**
Se a ficha de lugar for uma página web pública, estática e bem estruturada, ela aparece na
busca por *"faz frio em Ouro Preto"*. Isso transforma o MVP de orçamento zero do
[doc 21](21-mvp-sem-orcamento.md) — site estático no GitHub Pages — de "demonstração para
mostrar a investidor" em **canal de distribuição real, de graça**. A mesma peça serve às
duas funções. É o achado de melhor custo-benefício desta pesquisa.

**(b) Esteja onde o Google não chega: sem sinal.**
Nas enchentes do RS em maio/2024, a rede móvel foi afetada em **226 municípios**; a Claro
ficou sem serviço em **55 cidades** no pior dia; a recuperação da maior parte dos serviços
levou **mais de 120 dias**. Um estudo da UFRGS indica que a ausência de 2G e 3G teria
piorado as comunicações nas áreas atingidas.

> **Funcionar offline não é refinamento de produto. É requisito de segurança.** Isso vale
> para o morador na ZAS e para o turista na trilha sem sinal — e é a única vantagem que o
> Google estruturalmente não tem.

---

## 3 · O que testei de verdade

Chamadas reais, em 04/12/2026, de dentro deste repositório:

| Fonte | Endpoint | Resultado | Serve para |
|---|---|---|---|
| **IBGE Localidades** | `servicodados.ibge.gov.br/api/v1/localidades` | 🟢 200 | Código, nome, UF, malha territorial. A chave que amarra tudo |
| **Open-Meteo Archive** | `archive-api.open-meteo.com/v1/archive` | 🟢 200 | Clima histórico diário, reanálise ERA5, sem chave |
| **INMET Previsão** | `apiprevmet3.inmet.gov.br/previsao/<cod_ibge>` | 🟢 200 | Previsão 5 dias por município + nascer/pôr do sol |
| **GBIF** | `api.gbif.org/v1/occurrence/search` | 🟢 200 | Registros de fauna georreferenciados |
| **Mapas Culturais** | `mapas.cultura.gov.br/api/*/find` | 🔴 **403** | Bloqueado. Ver seção 5 |
| **Overpass / OSM** | `overpass-api.de/api/interpreter` | 🟡 instável | Conexão caiu nas tentativas. Usar extrato baixado |
| **Open-Meteo** (uso intenso) | — | 🟡 limite de taxa | Travou depois de ~15 chamadas seguidas. Exige cache |

**Lição operacional:** toda chamada precisa de retry com backoff e de cache. O script já
faz as duas coisas — não por elegância, mas porque sem elas ele quebrou na minha mão.

---

## 4 · O achado mais forte: o dado municipal não basta

Rodei o mesmo script em três cidades vizinhas:

| Cidade | Noites < 15 °C por ano | Noites < 10 °C | Mínima em 10 anos | Mín. média de julho |
|---|---|---|---|---|
| **Ouro Preto** | **168** | 20 | **4,2 °C** | 11,3 °C |
| Barão de Cocais | 116 | 9 | 6,7 °C | 12,2 °C |
| Mariana | 101 | 6 | 7,3 °C | 13,0 °C |

> **Ouro Preto e Mariana ficam a 12 km uma da outra e têm 67 noites frias de diferença
> por ano.**

Esse número único justifica a camada inteira. A intuição da Leyene — *"Ouro Preto é uma
cidade que faz frio p krl e às vezes um turista não teria essa informação"* — não é
impressão: são **168 noites por ano abaixo de 15 °C**, quase metade do ano, numa cidade a
1.179 m de altitude que o visitante associa a "Minas, calor".

E é informação que o app de previsão do celular **não** entrega, porque ele responde "o que
vai acontecer amanhã", não **"o que esperar deste lugar"**. São perguntas diferentes.

As fontes de turismo confirmam o padrão pelo lado qualitativo — e se contradizem, o que
reforça o ponto: um guia diz "temperaturas amenas o ano todo", outro diz "invernos secos e
frios, médias entre 10 °C e 25 °C". **Quem só lê blog não sabe o que levar na mala.** Uma
ficha com dado datado e fonte citada resolve isso.

### O que mais aparece como queixa real de visitante

Levantado em guias e relatos (fonte secundária, mas consistente entre si):

| Queixa | O dado que responde |
|---|---|
| Ladeira de pedra, "sobe e desce que rouba a energia do mais atlético" | Declividade (modelo de elevação) + tipo de pavimento (OSM) |
| Frio à noite mesmo com dia quente | **Amplitude térmica: 10,9 °C em setembro** (dado medido) |
| Igrejas fechadas na hora que o turista chega | Horário de funcionamento — **não existe em API** |
| Ruas estreitas, difícil dirigir e estacionar | OSM + regra local de trânsito |
| Chuva forte de outubro a março | **Dez: 249 mm · jul: 9 mm** (dado medido) |
| Mochila pesada, dor nas costas | Consequência da declividade |

Repare na linha do meio. **O horário da igreja é a informação mais pedida e a única que
nenhuma fonte aberta tem.** Isso vale para quase tudo que é realmente útil: horário, preço
de entrada, se aceita cartão, se tem banheiro, se a rampa funciona, se o ponto de ônibus
mudou de lugar.

> **É aí que está o fosso competitivo.** O clima, a fauna e o patrimônio são commodity —
> qualquer um puxa das mesmas APIs que eu puxei. O horário da igreja de Ouro Preto, só quem
> for até lá. E é exatamente o mesmo tipo de trabalho que o núcleo exige: cadastro porta a
> porta na ZAS. **A mesma disciplina de campo sustenta as duas camadas.**

---

## 5 · Catálogo: o que existe, por tema

### 🌦 Clima — 🟢 resolvido
| Fonte | Acesso | O que dá |
|---|---|---|
| Open-Meteo Archive (ERA5) | 🟢 API aberta, sem chave | Série diária desde 1940. Com isso se calcula qualquer indicador local |
| INMET apiprevmet3 | 🟢 API aberta | Previsão 5 dias por código IBGE, nascer/pôr do sol, umidade, vento |
| INMET Normais 1991–2020 | 🟡 planilha / shapefile | Oficial. Não achei API; há espelho em shapefile/KML no geoportal da SEMAD-MG |
| INMET dados históricos | 🟡 CSV por estação | Estação real, não grade. Melhor onde existe estação perto |

**Ressalva honesta:** a reanálise ERA5 é uma grade de modelo, não um termômetro. Em região
montanhosa como o Quadrilátero Ferrífero, a célula da grade pode suavizar o relevo — Ouro
Preto real, a 1.179 m, provavelmente é **mais fria** que os 4,2 °C mínimos que o modelo
devolveu. Para o app, isso é aceitável como ordem de grandeza. Para publicar número exato,
confira contra a normal do INMET.

### 🏛 Cultura e patrimônio — 🟡 existe, mas o acesso é ruim
| Fonte | Acesso | Observação |
|---|---|---|
| Mapas Culturais / Mapa da Cultura | 🔴 **403 nos meus testes** | Software livre do Instituto TIM, instalado em muitos estados e municípios; o federal agrega as instâncias. A arquitetura v7 documenta API REST e há endpoints no padrão `/api/<entidade>/find`, mas a instância federal recusou minhas chamadas |
| IPHAN — SICG bens tombados | 🟡 diretório `dados.iphan.gov.br/dados/SICG/` | Última atualização conhecida: **março/2020**. Pode estar defasado |
| IPHAN GeoServer | 🟡 `portal.iphan.gov.br/geoserver` | Caminho mais provável para WFS/WMS; não confirmei as camadas |
| dados.gov.br | 🟢 catálogo | Onde os conjuntos do MinC e do IPHAN são catalogados |

**Limitação conhecida da literatura:** quando as listas de bens tombados são
disponibilizadas, costumam trazer pouca informação — nome, endereço e resolução de
tombamento. Sem geolocalização precisa e sem horário.

> **Veredito da cultura:** é a camada mais atraente para o público e a **pior servida por
> dado aberto**. Não é bloqueio — é aviso de que aqui o trabalho é manual, e que o
> resultado é, por isso mesmo, defensável.

### 🐍 Fauna de interesse em saúde — 🟢 dados, 🔴 interpretação
Teste real na região de Ouro Preto/Mariana:

| Gênero | Registros GBIF | Espécies |
|---|---|---|
| *Bothrops* (jararaca) | **117** | *B. neuwiedi*, *B. jararaca*, *B. marmoratus* |
| *Phoneutria* (armadeira) | 7 | *P. nigriventer*, *P. pertyi* |
| *Loxosceles* (aranha-marrom) | 4 | *L. laeta*, *L. gaucho* |
| *Crotalus*, *Micrurus*, *Tityus* | **0** | — |

**Zero registros de escorpião não significa que não há escorpião.** O GBIF mede **esforço
de coleta científica**, não risco. E escorpião é justamente o animal que mais acidenta no
Brasil: em 2023 o SINAN registrou **344.138 notificações** de acidentes por animais
peçonhentos, e os escorpiônicos foram **58,9%** do total.

> **Regra de produto:** fauna no app vem do **SINAN** (notificação de acidente — quem foi
> ao hospital), não do GBIF (quem foi coletado por biólogo). O GBIF serve para dizer *qual
> espécie* existe na região; o SINAN diz *qual risco* existe. **Trocar um pelo outro é o
> tipo de erro que destrói a credibilidade de um app de segurança.**

| Fonte | Acesso |
|---|---|
| SINAN animais peçonhentos | 🟢 DataSUS dados abertos — município é o menor nível de desagregação |
| Boletim MS 2010–2024 | 🟢 PDF, número especial dez/2025 |
| CNES | 🟢 onde há soro antiofídico — **a informação que salva** |

### ♿ Acessibilidade e entorno — 🟢 subaproveitada
IBGE, *Características Urbanísticas do Entorno dos Domicílios*, Censo 2022, divulgado em
**17/04/2025**, em **5.568 municípios**, com 10 quesitos: pavimentação, bueiro, iluminação
pública, ponto de ônibus, ciclovia sinalizada, calçada, **obstáculo na calçada**, **rampa
para cadeirante**, arborização, capacidade da via. Obstáculo e ponto de ônibus são novidade
de 2022. Tabelas no SIDRA, até nível de município.

Números nacionais: 97,5% em vias com iluminação pública; 84,0% em vias com calçada. Em
dados por face de quadra, 49,1% apresentavam obstáculo e apenas 12,3% tinham rampa para
cadeirante *(esse par só apareceu em fonte secundária — confira no SIDRA antes de usar)*.

> **Por que isso é importante para as DUAS camadas:** para o turista, responde "dá para ir
> com carrinho de bebê?". Para a ZAS, responde **"quem desta rua não consegue correr?"** —
> que é a pergunta mais importante de um plano de evacuação, e a que o
> [doc 11](11-modelo-de-dados.md) já trata como dado sensível.

### 📡 Conectividade — 🟡 útil, com ressalva da própria Anatel
Painel de cobertura móvel da Anatel por município, e painel de antenas licenciadas por
tecnologia. A Anatel avisa: *"por tratarem de uma estimativa, podem eventualmente não
representar com exatidão a cobertura móvel real."* Referências: 4G em 100% das sedes
municipais; 5G em 2.019 municípios / ~64,9% da população; quase 8 mil localidades não-sede
ainda sem 4G ou 5G.

Uso no produto: marcar **onde não pega sinal** — e é onde o modo offline deixa de ser
recurso e passa a ser o produto.

### 🦟 Saúde pública sazonal — 🟡 a confirmar
InfoDengue (Fiocruz) produz relatório semanal de risco para **todo município e distrito do
Brasil**; projeta ~1,7 milhão de casos de dengue em 2027. **Não confirmei se existe API
pública** — a via é escrever para `alerta_dengue@fiocruz.br`. Fica como pendência honesta.

### 🗺 Lugares e rotas — 🟡
OpenStreetMap via Overpass (instável nos meus testes — usar extrato `.osm.pbf` baixado e
processado localmente). Nominatim para geocodificação, com política de uso restrita.

---

## 6 · As quatro armadilhas

### 🪤 1 · Identificador trocado não dá erro
**Errei isso nesta própria pesquisa.** Usei `3105608` achando que era Barão de Cocais. É
Barbacena. O script não quebrou: devolveu uma ficha **plausível, bem formatada e errada** —
porque o clima vinha das coordenadas certas e o nome vinha do código errado.

Num app de segurança, esse é o erro mais perigoso que existe: ninguém percebe. O script
agora tem uma trava que compara o nome que o IBGE devolve com o esperado e recusa a ficha
se divergirem. **Toda a camada precisa dessa checagem, em cada junção de fonte.**

### 🪤 2 · Ausência de dado lida como ausência de risco
Zero registros de escorpião no GBIF virando "não há escorpião aqui". Já tratado acima.
**Regra:** o app nunca afirma ausência. Diz "não há registro", que é outra coisa — ou não
diz nada.

### 🪤 3 · Dado velho apresentado como atual
SICG do IPHAN com atualização de 2020. Normais climatológicas que terminam em 2020. Censo
de 2022 divulgado em 2025. **Toda ficha precisa mostrar a data da fonte na tela**, não
escondida num rodapé. Isso é o oposto do que um app bonito quer fazer — e é exatamente o
que faz um app ser confiável.

### 🪤 4 · Amplitude virando inutilidade
Aqui tenho que ser honesto sobre a qualidade da evidência: procurei pesquisa sobre
"aplicativo-guia que faz tudo" e **o que existe é material de agência de marketing, com
números sem fonte.** Não vou citar como dado.

O que dá para afirmar com segurança é um fato de plataforma: a **Apple já rejeitou** um
conjunto de apps-guia quase idênticos, um por cidade, tratando como spam. Isso fecha a saída
"um app por cidade".

E dá para afirmar um raciocínio, não um dado: cada camada adicionada é mais conteúdo para
manter atualizado. Clima se atualiza sozinho via API. **Horário de igreja não.** Dez camadas
desatualizadas valem menos que duas corretas — e um app de segurança que erra um dado perde
a autoridade de acertar os outros.

---

## 7 · O que isso significa para o produto

### O banco é interno. O público lê frases.

**Correção de rumo, 04/12/2026.** O primeiro protótipo da ficha mostrava o dado:
números grandes, gráfico de 12 meses, fonte e data em cada campo. O Wander cortou,
e com razão — *"o banco de dados é nosso, o público só vê informação interessante"*.

Isso não diminui a camada de dados. Inverte quem ela serve:

```
BANCO (interno)          clima diario, fauna, setorizacao, censo
      ↓
REGRA (interno)          "quase metade das noites < 15 C"  →  "traga casaco"
      ↓
FICHA (publico)          oito frases uteis, nenhum numero solto
```

E tem uma consequência estratégica boa. Na seção 1 eu escrevi que dado de API
pública é commodity. **A frase não é.** Ela depende do banco e do critério que
decide o que vira aviso — e esse critério é trabalho de produto, não download.
A página fica fácil de ler e difícil de copiar.

### A promessa que dá para cumprir
Não "o app que sabe tudo sobre qualquer lugar". Isso é o Google, e o Google ganha.

**"Uma tela com o que você precisava saber deste lugar, com a fonte e a data de cada
informação, que funciona sem sinal."**

Essa é a "eficiência" que você quis dizer, e ela é mensurável:

| Promessa | Como se mede |
|---|---|
| Uma tela | Nº de toques até a resposta: **meta ≤ 2** |
| Com fonte e data | 100% dos campos com origem declarada |
| Sem sinal | Ficha completa acessível em modo avião |
| Sem anúncio | Zero |
| Rápido | Ficha abre em < 2 s em 3G |

### A camada que ninguém copia
```
COMMODITY  (puxa de API, qualquer um faz em um fim de semana)
  clima · fauna · patrimônio federal · censo · cobertura · relevo
        ↓
DIFERENCIAL  (só quem vai a campo tem)
  horário real · rota validada pela Defesa Civil · ponto de encontro
  conferido · quem na rua não consegue correr · o que o morador respondeu
```
A camada de cima atrai o público e serve de vitrine. **A de baixo é o negócio.**
E as duas se constroem com a mesma ida a campo.

### O que entra no MVP de orçamento zero
Reordenando o [doc 21](21-mvp-sem-orcamento.md) com o que foi testado:

| # | Peça | Dado | Custo |
|---|---|---|---|
| 1 | Ficha de Ouro Preto como **página web pública** | IBGE + Open-Meteo + INMET + GBIF/SINAN | R$ 0 — já roda |
| 2 | Headline *"168 noites por ano abaixo de 15 °C"* | medido | R$ 0 |
| 3 | Mapa de declividade das ladeiras | modelo de elevação aberto | R$ 0 |
| 4 | Ficha funcionando **em modo avião** | JSON estático | R$ 0 |
| 5 | Dez horários de igreja conferidos a pé | **campo** | uma tarde |

A peça 5 é a mais barata e a mais importante. **É a única que prova que o time vai a campo
— que é a dúvida real sobre um projeto de estudantes, e o que o PROX, com sete anos e todo
o dinheiro, não conseguiu fazer.**

---

## 8 · O que eu não consegui responder

Declarado, para não parecer mais completo do que é:

1. **Mapas Culturais** devolveu 403 em três endpoints. Não sei se é bloqueio de WAF, se
   exige cabeçalho específico ou se a instância federal fechou a API. Resolve-se testando
   a instância de MG ou abrindo issue no repositório do projeto.
2. **InfoDengue** — não confirmei existência de API pública.
3. **IPHAN GeoServer** — não confirmei quais camadas expõe nem se há bens tombados com
   geometria.
4. **Overpass** caiu nas tentativas; não sei se é a rede deste ambiente ou a instância.
5. **Horário de funcionamento** de igreja, museu e mina: não achei nenhuma fonte aberta.
   Suspeito que não exista. Se existir, muda o cálculo do esforço de campo.
6. Os percentuais de **rampa (12,3%) e obstáculo (49,1%)** vieram de fonte secundária.
7. Os números de **comportamento de viajante** vêm de pesquisas com metodologias diferentes.

---

## 9 · Fontes

Clima e previsão — [INMET Normais Climatológicas](https://portal.inmet.gov.br/servicos/normais-climatol%C3%B3gicas) ·
[INMET dados históricos](https://portal.inmet.gov.br/dadoshistoricos) ·
[Normais 1991-2020 em shapefile, SEMAD-MG](https://idesisema.meioambiente.mg.gov.br/geonetwork/srv/api/records/ada7e050-b097-4b62-9c17-c1d70f20197a) ·
`archive-api.open-meteo.com` · `apiprevmet3.inmet.gov.br/previsao/<cod>`

Cultura e patrimônio — [MinC dados abertos](https://www.gov.br/cultura/pt-br/acesso-a-informacao/dados-abertos-1) ·
[SNIIC](https://www.gov.br/cultura/pt-br/assuntos/acoes-programas-e-politicas/sniic) ·
[Cadastrar espaço no Mapa da Cultura](https://www.gov.br/pt-br/servicos/cadastrar-espaco-cultural-na-plataforma-mapas-da-cultura) ·
[Arquitetura Mapas v7](https://labcdbr.github.io/docs/Arquitetura/MINC_MAPASv7_DAS.pdf) ·
[Manual de devs Rede das Artes](https://manual.rededasartes.funarte.gov.br/docs/devs/development/hooks) ·
[Consultar bens tombados, IPHAN](https://www.gov.br/pt-br/servicos/consultar-banco-de-dados-de-bens-culturais-tombados) ·
[PDA IPHAN](https://www.gov.br/iphan/pt-br/acesso-a-informacao/dados-abertos/PDAIPHAN2017.pdf)

Saúde — [Boletim de morbimortalidade por animais peçonhentos 2010–2024, dez/2025](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/boletins/epidemiologicos/especiais/2025/boletim-epidemiologico-de-morbimortalidade-por-animais-peconhentos-no-brasil-2010-2024-numero-especial-dez-2025.pdf) ·
[MS agravos de notificação](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/agravos-de-notificacoes) ·
[Pathfinder InfoDengue](https://media.tghn.org/medialibrary/2026/01/Pathfinder_InfoDengue.pdf)

Entorno e acessibilidade — [IBGE · Características urbanísticas do entorno](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/tipologias-do-territorio/24702-caracteristicas-urbanisticas-do-entorno-dos-domicilios.html) ·
[Censo 2022: 88,5% em vias pavimentadas](https://educa.ibge.gov.br/jovens/materias-especiais/22746-censo-2022-revela-que-88-5-dos-moradores-moravam-em-vias-pavimentadas.html) ·
[Melhorias na infraestrutura urbana](https://agenciagov.ebc.com.br/noticias/202504/censo-2022-retrata-melhorias-na-infraestrutura-urbana-no-intervalo-de-uma-decada) ·
[Cidades com calçadas menos acessíveis](https://istoedinheiro.com.br/quais-as-cidades-com-calcadas-menos-acessiveis-no-brasil)

Conectividade e resiliência — [Anatel · mapa de cobertura](https://www.gov.br/anatel/pt-br/dados/qualidade/qualidade-dos-servicos/mapa-cobertura) ·
[Anatel · cobertura da telefonia móvel](https://www.gov.br/anatel/pt-br/dados/qualidade/qualidade-dos-servicos/cobertura-da-telefonia-movel) ·
[Quase 8 mil localidades sem 4G/5G](https://teletime.com.br/02/07/2025/quase-8-mil-localidades-nao-sede-ainda-esperam-4g-ou-5g/) ·
[Legacy mobile networks e a enchente do Sul, arXiv](https://arxiv.org/html/2509.08595v1) ·
[Chuvas afetam telecomunicações no RS](https://www.folhape.com.br/noticias/chuvas-afetam-telecomunicacoes-dificultando-resgates-no-rs/333367/) ·
[Teles abrem redes no RS](https://www.mobiletime.com.br/noticias/08/05/2024/teles-abrem-suas-redes-no-rs-para-garantir-conectividade/)

Comportamento do viajante — [State of Search Brasil 6: Google em 79%](https://www.panrotas.com.br/mercado/pesquisas-e-estatisticas/2025/12/interesse-por-viagens-aumenta-no-brasil-e-busca-ocorre-mais-pelo-celular-diz-pesquisa_223969.html) ·
[MTur/Nexus: 49% nas redes](https://www.mercadoeeventos.com.br/?p=647764) ·
[Redes influenciam 49% dos brasileiros](https://brasilturis.com.br/2025/09/09/redes-sociais-ja-influenciam-49-dos-brasileiros-na-hora-de-viajar/) ·
[Destinos virais](https://catracalivre.com.br/viagem-livre/destinos-virais-nas-redes-influenciam-viagens-de-brasileiros/) ·
[TRVL Lab: Instagram lidera inspiração](https://www.panrotas.com.br/mercado/pesquisas-e-estatisticas/2025/05/redes-sociais-moldam-o-novo-viajante-espontaneo-digital-e-influente_217681.html)

Experiência do visitante em Ouro Preto — [Melhores Destinos · dicas](https://guia.melhoresdestinos.com.br/dicas-de-ouro-preto-206-2659-p.html) ·
[Melhores Destinos · locomoção](https://guia.melhoresdestinos.com.br/como-se-locomover-em-ouro-preto-206-2666-p.html) ·
[Catraca Livre](https://catracalivre.com.br/viagem-livre/ouro-preto-muito-alem-das-igrejas-historicas/) ·
[Estado de Minas · roteiro](https://em.com.br/turismo/2025/04/7108038-o-que-fazer-em-ouro-preto-turismo-restaurantes-e-historia.html) ·
[1.179 m de altitude e as ladeiras](https://monitordomercado.com.br/noticias/358360-cidade-do-interior-de-mg-situada-a-1-179-metros-de-altitude-tem-ladeiras-historicas-que-desafiam-os-turistas-em-todo-o-centro/) ·
[Relato Mochileiros](https://www.mochileiros.com/algumas-cidades-historicas-de-mg-parte-1-ouro-preto-t77847.html)

Restrição de plataforma — [Apple Developer Forums · apps quase idênticos](https://developer.apple.com/forums/thread/46910?page=2)

Dados gerados pelo script em 04/12/2026: [`../dados/exemplo-ouro-preto.json`](../dados/exemplo-ouro-preto.json)
