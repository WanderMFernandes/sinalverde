# 10 · Fontes de dados

> *"Como conseguir os dados para preencher o app?"* — esta é a resposta.

Boa notícia: **a maior parte do dado já existe, é público e é gratuito.** O trabalho não é
coletar — é *integrar, limpar e manter atualizado*. Má notícia: o dado mais crítico do MVP
(as rotas e pontos de encontro do PAEBM) **não está em nenhuma API**. Ele se consegue
conversando.

Legenda de acesso: 🟢 fácil · 🟡 trabalhoso · 🔴 depende de relacionamento

> 🔬 **Este documento é o catálogo. Os testes reais estão em
> [24 · Camada de dados](24-camada-de-dados.md)** — quais endpoints responderam, quais
> deram 403, quais limitaram a taxa, e um script que roda. Em caso de divergência entre os
> dois, vale o doc 24: ali os números foram chamados, não citados.

---

## 1. Risco de barragem

### SNISB — Sistema Nacional de Informações sobre Segurança de Barragens 🟢
**O quê:** cadastro nacional (29.761 barragens), com classificação de dano potencial
associado (DPA), categoria de risco (CRI), empreendedor, localização e órgão fiscalizador.
**Onde:** `snisb.gov.br` / `snirh.gov.br/portal/snisb` — tem consulta e download.
**Uso no produto:** prospecção comercial, ficha da barragem, contexto para o morador.

### ANM — boletim mensal de barragens de mineração 🟢
**O quê:** PDF mensal com os níveis de emergência (1, 2, 3) de cada estrutura.
**Onde:** `gov.br/anm` → Assuntos → Barragens → Boletim mensal.
**Uso:** **lista de prospecção atualizada mensalmente** e gatilho de conteúdo. Barragem que
sobe de nível é cidade que precisa do produto agora.
**Dica:** automatizar a leitura desse PDF é um projeto de um fim de semana e dá vantagem real.

### SIGBM — Sistema Integrado de Gestão de Barragens de Mineração 🟡
Declarações dos empreendedores à ANM. Parte é pública via portal.

### PAEBM — mapas de inundação, ZAS/ZSS, rotas de fuga, pontos de encontro 🔴
**O dado mais importante do MVP, e o único que não se baixa.**

Cada barragem tem PAEBM com mancha de inundação, delimitação de ZAS e ZSS, rotas de fuga e
pontos de encontro. Várias mineradoras publicam os relatórios de PAEBM na internet
(Samarco, Anglo American, Hydro, MRN, Gerdau, Mosaic publicam PDFs), mas geralmente **sem o
dado geoespacial** — o mapa vem como figura, não como shapefile.

**Como obter:**
1. **Pela Defesa Civil municipal** — ela tem cópia do PAEBM e é a porta mais natural.
2. **Pela mineradora**, no contexto de uma parceria formal.
3. **Pela ANM**, via Lei de Acesso à Informação (Lei 12.527/2011).
4. **Digitalizando o PDF público** — georreferenciar a imagem do mapa. Viável para um piloto,
   com a ressalva de que **o resultado precisa ser validado pela Defesa Civil antes de virar
   rota para morador**. Nunca use mapa digitalizado por conta própria como fonte de verdade.

> **Distinção importante, acrescentada em 04/12/2026:**
>
> - **Para a demonstração / MVP:** o PAEBM público em PDF + georreferenciamento no QGIS
>   **basta**, desde que toda tela diga que as rotas são ilustrativas e não validadas.
>   Não depende de permissão de ninguém. Ver [21 · MVP sem orçamento](21-mvp-sem-orcamento.md).
> - **Para operação real com morador:** só serve rota validada pela Defesa Civil. Sem isso,
>   não se publica nada para ninguém. É a regra do campo `validada_por` em
>   [11 · Modelo de dados](11-modelo-de-dados.md), e ela não tem exceção.

---

## 2. Risco geológico e hidrológico

### SGB/CPRM — Setorização de Risco Geológico 🟢
**O quê:** polígonos de setores de risco alto e muito alto de deslizamento, enxurrada e
inundação, com relatório técnico por município. Cobre apenas áreas com ocupação humana
(casas, escolas, hospitais, comércio).
**Escala:** mandato original de 821 municípios; compilação de terceiros aponta ~1.600
municípios e ~18.890 feições na camada nacional.
**Onde:** geoportal do SGB (`geoservicos.sgb.gov.br`, catálogo GeoNetwork), com camada servida
por **ArcGIS REST**; relatórios no repositório **RIGEO**.
**Uso:** é a **base inteira da Fase 3 (multirrisco)** — já pronta, gratuita e georreferenciada.

### CEMADEN 🟡
**O quê:** rede de pluviômetros, alertas vigentes de movimento de massa e hidrológicos,
histórico.
**Onde e como:**
- Painel de alertas: `www2.cemaden.gov.br/painelalertas/`
- **Não há API oficial documentada de alertas vigentes** — há resposta formal via LAI
  confirmando a ausência.
- A comunidade consome endpoints internos (camada WFS `alertas_vigentes_siaden` no GeoServer,
  e o endpoint do painel). **Não documentados, podem quebrar sem aviso.**
- Dados de pluviômetro têm API pública por UF.

**Recomendação:** usar pluviômetro (estável) para a Fase 3, e tratar alerta vigente como
*best effort*, com degradação graciosa. Para um sistema que fala com morador, depender de
endpoint não documentado é inaceitável como caminho único — por isso o humano da Defesa Civil
sempre aprova o disparo.

### S2iD — Sistema Integrado de Informações sobre Desastres 🟢
Registros oficiais de desastre por município (decretos de emergência, danos, prejuízos).
Histórico excelente para fundamentar proposta: *"este município decretou emergência N vezes
em 10 anos"*.

### IDAP 🔴
Plataforma do MIDR onde o município cadastra a ocorrência que dispara o cell broadcast.
Integração estratégica (F14), exige articulação institucional com MIDR/SEDEC. Não é
autoatendimento.

---

## 3. População e território

### IBGE 🟢
- **Censo 2022**: população, domicílios, setores censitários (malha geográfica).
- **CNEFE 2022**: cadastro de endereços — permite estimar domicílios dentro de um polígono
  de risco. Foi o que um estudo acadêmico usou para estimar 3,85 milhões de pessoas em área
  de risco.
- **Cidades e Estados**: ficha por município.
- **APIs**: `servicodados.ibge.gov.br/api/docs` — boas e estáveis.

### Base IBGE + CEMADEN de população em área de risco 🟡
População exposta por município. Versão vigente é do **Censo 2010** (8,27 milhões em 872
municípios). Atualização com Censo 2022 **estava atrasada** por adequação de sigilo.
Acompanhar: quando sair, é um dado novo e forte para o pitch.

### OpenStreetMap 🟢
Ruas, escolas, hospitais, praças, altimetria indireta. Licença ODbL (permite uso comercial
com atribuição). Base do roteamento a pé e dos pontos de referência.
**Contrapartida interessante:** mapear os pontos de encontro no OSM devolve valor à comunidade
e aumenta a legitimidade do projeto.

---

## 4. Clima (Camada 2 — e é o bloco mais fácil)

### INMET 🟢
- **Normais climatológicas 1991–2020** por estação: temperatura média, mínima, máxima,
  precipitação, umidade — **mês a mês**.
- Dados horários e diários de estações automáticas.
- Onde: `portal.inmet.gov.br` (há download direto e API).

**É literalmente o caso de uso da Leyene, resolvido com dado público e gratuito:**
"Ouro Preto, julho: mínima média de X°C" sai de uma tabela do INMET.

### CPTEC/INPE 🟢
Previsão por município, API pública.

---

## 5. Fauna e saúde (Camada 2)

### SINAN / DATASUS — acidentes por animais peçonhentos 🟢
Notificação compulsória, com série histórica **por município**.
- Acesso: TABNET do DATASUS e portal do SINAN (`portalsinan.saude.gov.br`).
- Boletins do Ministério da Saúde consolidam 2010–2024.
- **Cuidado metodológico documentado:** os campos de município (ocorrência, notificação,
  residência) têm imprecisões. Defina qual variável usa e declare.

### Instituto Butantan 🟡
Material de referência sobre espécies, primeiros socorros e distribuição de soro.

### CNES — Cadastro Nacional de Estabelecimentos de Saúde 🟢
Hospitais e postos georreferenciados. Essencial para "onde é o socorro mais próximo" e para
"onde tem soro antiofídico".

### GBIF / SpeciesLink 🟡
Ocorrência de espécies por coordenada. Útil para fauna, mas é dado de pesquisa com viés de
coleta — **não confundir "onde foi coletado" com "onde existe"**. Usar com cautela e nunca
como única base de uma afirmação sobre risco.

---

## 6. Cultura e turismo (Camada 2)

| Fonte | O que dá | Acesso |
|---|---|---|
| **Mapa do Turismo Brasileiro** (MTur) | Municípios turísticos categorizados | 🟢 |
| **Cadastur** | Guias, agências e meios de hospedagem cadastrados | 🟢 |
| **IPHAN** | Patrimônio tombado, material e imaterial | 🟢 |
| **Observatório do Turismo de MG / Secult-MG** | Fluxo turístico estadual | 🟡 |
| **Wikidata / Wikipédia** | Dado estruturado de lugares | 🟢 |
| **Curadoria local** | O que nenhuma base tem: o conselho real | 🔴 — e é o diferencial |

---

## 7. O resumo que importa

| Bloco | Dado existe? | É público? | Dá para automatizar? |
|---|:---:|:---:|:---:|
| Barragem (cadastro, nível) | ✅ | ✅ | ✅ |
| **ZAS / rota / ponto de encontro** | ✅ | ⚠️ parcial | ❌ **relacionamento** |
| Setor de risco geológico | ✅ | ✅ | ✅ |
| Chuva e alerta meteorológico | ✅ | ✅ | 🟡 |
| População e endereços | ✅ | ✅ | ✅ |
| Clima histórico | ✅ | ✅ | ✅ |
| Fauna peçonhenta | ✅ | ✅ | ✅ |
| Saúde e socorro | ✅ | ✅ | ✅ |
| Cultura e conselho local | ❌ | — | ❌ **curadoria** |

**Conclusão:** dos nove blocos, sete são automatizáveis com dado público gratuito. Os dois que
não são — rotas do PAEBM e curadoria local — **são exatamente os que criam a barreira de
entrada**. Isso é uma boa notícia, não um problema: se tudo fosse API, qualquer um faria.
