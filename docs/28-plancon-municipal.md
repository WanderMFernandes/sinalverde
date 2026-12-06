# 28 · O PLANCON municipal — e o encaixe que ele revela

> Estudo do documento **`plan_con_barragem_-_modelo_final.docx`**, enviado pelo time em
> 06/12/2026 (fonte indicada: portal da ALMG).
>
> **O achado:** o PLANCON é o documento do **município**; o PAEBM é o documento da
> **mineradora**. O modelo diz, em cada seção, que os dados vêm *"fornecidas pelo
> empreendedor"*. Ou seja: **a prefeitura copia à mão, para um formulário Word, dado que a
> mineradora já publica em PDF.** Os dois documentos não conversam.
>
> **Esse é o encaixe.** E, depois de [27 · Os planos são públicos?](27-paebm-publico.md),
> sabemos que o lado do PAEBM está aberto.

---

## 1 · O que o documento é

| | |
|---|---|
| **Nome** | Plano de Contingência Municipal de Proteção e Defesa Civil — PLANCON de barragens |
| **Origem** | Modelo do **Paraná** — CEPDEC-PR. O cabeçalho diz *"município de XXXXXX - PR"* e os telefones de plantão são de Curitiba, (41) |
| **Formato** | **Formulário.** ~35 caixas de marcar, campos de preencher, tabelas vazias |
| **Extensão** | Termina na seção 4.2. Os protocolos de resposta e a estrutura do SCI **não estão desenvolvidos** — é um esqueleto |
| **Uso previsto** | Impressão **colorida**: cada área tem uma cor na borda da página, para manuseio na emergência |

As quatro áreas coloridas:

| Cor | Área | De onde vem o dado |
|---|---|---|
| 🔵 Azul | Caracterização do Cenário (barragem, ZAS, área de impacto direto) | *"informações fornecidas pelo empreendedor"* |
| 🟡 Amarelo | Cadastro de Apoio à População (rotas de fuga, pontos de encontro, abrigos) | *"informações, fornecidas pelo empreendedor"* |
| 🟢 Verde | Cadastro de Recursos (ônibus, ambulância, retroescavadeira, cesta básica) | *"recursos disponibilizados pelo empreendedor"* |
| 🔴 Vermelho | Ativação do Plano (quem aciona, Gabinete Gestor / SCI) | O município |

> **Três das quatro áreas são transcrição do que a mineradora entrega.** O município é
> uma mesa de digitação.

---

## 2 · Os quatro achados que mudam coisa

### 2.1 🔴 A conta que o próprio Estado admite: a ajuda chega depois da onda

O modelo define a ZAS assim:

> *"...a menor das seguintes distâncias: a distância que corresponda a um tempo de chegada
> da onda de inundação igual a **trinta minutos** ou 10 km."*

E nos *Pressupostos do Planejamento*, na mesma página:

> *"É desejável que o tempo de mobilização interna de cada órgão envolvido neste plano seja
> de no máximo **1 (uma) hora**..."*
>
> *"A mobilização dos órgãos estaduais de emergência ocorrerá em até **2 (duas) horas** após
> ser autorizada."*

**30 minutos para a onda. 60 a 120 minutos para a ajuda.**

Isso não é crítica ao plano — é o significado da palavra *autossalvamento*, escrito em
número. **Na ZAS, ninguém vem.** A pessoa precisa **já saber** para onde ir.

> É a justificativa matemática do produto inteiro, dita pelo documento oficial do Estado.
> Vai para o primeiro slide de qualquer conversa.

### 2.2 🟡 O plano oficial supõe que o celular vai funcionar

Nos pressupostos:

> *"Os sistemas de telefonia celular e rádio comunicação **não serão afetados** pelos eventos
> descritos nos cenários acidentais, e caso sejam afetados deverá ser acionado o mais
> rapidamente possível a **REER (Rede Estadual de Emergência de Radioamadores)**..."*

O plano assume que a rede sobrevive, e o plano B é **radioamador**.

Contra o que já está em [10 · Fontes de dados](10-fontes-de-dados.md): no Rio Grande do Sul
em 2024, a Claro ficou fora do ar em 55 cidades e houve mais de 120 dias para restabelecer
serviço em parte da área.

**E isso corta contra nós também — precisa ser dito em voz alta:** nosso canal de WhatsApp
tem o mesmo ponto único de falha que o deles.

> **A resposta honesta, e é a nossa tese:** o valor não está no alerta no minuto zero.
> Está em a pessoa **já saber** para onde ir **antes** de a rede cair. Informação antes,
> não alarme durante. Ver [25 · Definição](25-definicao.md).

### 2.3 🟢 O formulário oficial pergunta se a placa existe

Na seção de Rotas de Fuga e Pontos de Encontro, o campo é literalmente:

```
HÁ PLACAS DE SINALIZAÇÃO:
ROTAS DE FUGA       ( ) SIM   ( ) NÃO
PONTOS DE ENCONTRO  ( ) SIM   ( ) NÃO
```

**A tese de Boa Viagem virou campo de formulário do Estado.** E isso legitima a pergunta no
nosso diagnóstico de campo: não somos estudantes inventando uma métrica — estamos medindo
um campo que o plano oficial já tem.

### 2.4 🔵 A página de assinaturas resolve o nosso maior bloqueio

O PLANCON tem, na seção 1.2:

```
Página de Assinaturas
Nome | Instituição | Assinatura
```

E a finalidade do plano é *"recomendando e padronizando a partir da adesão dos órgãos
signatários"*.

> **Nossa regra mais dura é: nunca publicar rota com `validada_por` nulo.** Até hoje não
> havia caminho claro para preencher esse campo.
>
> **Agora há.** Uma rota que consta de um PLANCON assinado tem validador identificável, com
> nome e instituição. O campo `validada_por` deixa de ser aspiração e passa a ter fonte.

E a manutenção exige mais do que supúnhamos:

> *"...deverão realizar, com a participação do empreendedor, **simulados conjuntos no mínimo
> duas vezes ao ano**... emitindo **relatório ao final de cada exercício**, destacando os
> pontos do Plano de Contingência que merecem alteração..."*

Dois simulados por ano, com relatório obrigatório, por município. **O Caminho A acabou de
ganhar um segundo comprador para o mesmo produto.**

---

## 3 · O encaixe: de onde vem cada campo do PLANCON

Esta é a tabela que vale o documento. À esquerda, o que a prefeitura preenche à mão. À
direita, onde o dado está no PAEBM que eu baixei hoje, de graça, sem login.

| Campo do PLANCON | Onde está no PAEBM público |
|---|---|
| 1.1.2 Órgão fiscalizador · 1.6 Altura, volume, lâmina d'água · 1.7 Rio e bacia | Dados básicos do PAEBM · SIGBM/ANM |
| 1.2.3 Coordenador do PAE — nome, e-mail, cargo, celular | **Lista de contatos** (seção 3 do PAEBM da Anglo) |
| 1.3.1 Coordenadas / KMZ | Mapas de inundação, anexos |
| 2.1.1 Georreferenciamento / polígono da ZAS | **Mapas de inundação** (Anexo A) |
| 2.1.2 Qtde de residências na ZAS | Seção de cadastro da população na ZAS |
| 2.1.3 População afetável na ZAS | **Tabela 2.1 — "População total concernida na ZAS"** |
| 2.1.4 Pontos sensíveis: escolas, hospitais, asilos, pontes | **Tabela 2.2 — "edificações sensíveis na ZAS e na ZSS"** |
| 2.1.5 Característica da população (urbana/rural/sazonal) | Caracterização socioeconômica do PAEBM |
| Rotas de fuga — georreferenciamento e itinerário | **Seção 8 Evacuação + "Validação das rotas de fuga"** |
| Pontos de encontro | **Tabela 12.1 da Samarco** — nome, pessoas esperadas, área em m² |
| Recursos do empreendedor (ônibus, ambulância, 4x4) | Seção de recursos do PAEBM |

**Cobertura estimada: a maior parte do miolo azul e amarelo do PLANCON está no PAEBM
público.** 🟡 *Estimativa de leitura, não medição — precisa ser testada campo a campo numa
barragem real.*

---

## 4 · Onde isso se aplica no projeto

### 4.1 ⭐ Produto novo, vendável, e construível agora
**"Preenchemos o seu PLANCON a partir do PAEBM publicado."**

| | |
|---|---|
| **Quem compra** | Prefeitura — é a metade *Defesa Civil* do Caminho D′ ([20 · Caminhos](20-caminhos.md)) |
| **Por que vende** | O município é obrigado a ter o plano, não tem equipe, e o dado está espalhado num PDF de 251 páginas |
| **Custo de produção** | Perto de zero. O PAEBM é público e o formulário é público |
| **Quem faz** | **É trabalho de ADM:** leitura, extração, organização, redação. Não precisa de programador |
| **O que entrega** | O artefato que a lei exige, pronto, com a fonte citada campo por campo |
| **Bônus** | Vira o Caminho 0 com produto anexado, em vez de só pesquisa |

### 4.2 O diagnóstico de campo ganha perguntas oficiais
Duas perguntas saem direto do formulário do Estado, o que tira delas qualquer ar de
invenção nossa:
- *"Há placa de sinalização de rota de fuga aqui? E de ponto de encontro?"*
- *"Você sabe onde é o seu ponto de encontro?"* — o PLANCON registra quantas pessoas são
  **esperadas** no ponto; o campo mede quantas **sabem**. A diferença é o nosso primeiro
  slide.

### 4.3 A ficha pública ganha a camada que faltava
O campo do PLANCON é *"Descrição do Itinerário com a inserção de pontos de referência"* —
**texto livre**. Já é o formato de frase. É exatamente o que o nosso motor converte em
*"se a sirene tocar, suba pela Rua X até a igreja Y"*.

E agora com validador: rota de PLANCON assinado → `validada_por` preenchido.

### 4.4 Argumento novo para a mineradora (Caminho A)
Todo o dado do PLANCON é do empreendedor. A mineradora tem que entregar isso a **cada
município afetado**, repetidamente, no formato que **cada estado inventa** — o modelo que
estudamos é do Paraná.

> Um produto que gera o PLANCON do município a partir do PAEBM da empresa **economiza
> trabalho dos dois lados.** Dois compradores, um artefato. Isso é melhor que vender para
> um só.

---

## 5 · O que precisa ser verificado antes de prometer qualquer coisa

| | Situação |
|---|---|
| **Portaria SEDEC/MI nº 187, de 26/10/2016** | 🟢 **Achada depois, via [29 · PAEBM da Vale](29-paebm-vale-mutuca.md).** É o *"Caderno de Orientações para Apoio à Elaboração de Planos de Contingência Municipais para Barragens"* — o documento canônico que faltava aqui. **Ler antes de prometer qualquer PLANCON** |
| **Resolução GMG nº 83/2024 (MG)** | 🔴 Citada como vinculante para a Defesa Civil mineira. Não lida |
| **O modelo é do Paraná, não de Minas** | 🔴 Minas tem modelo próprio, na página de Planos e Modelos da Defesa Civil estadual. **Numeração e campos podem ser outros.** Conferir antes de vender |
| **Decreto MG 48.078/2020** | 🟡 O PAEBM da Samarco cita esse decreto, que trata da inclusão de ações de proteção à comunidade. Está no portal da ALMG. **Não consegui abrir** — ver lacuna abaixo |
| **Cobertura real PAEBM → PLANCON** | 🟡 A tabela da seção 3 é leitura comparada, não medição. Testar numa barragem real, campo a campo |
| **Se a prefeitura pode contratar isso** | 🟡 CPSI ou dispensa. Teto da dispensa muda por decreto todo ano — ver [20 · Caminhos](20-caminhos.md) |
| **Se o PLANCON do município é público** | 🔴 Não testado. Vale pedir via LAI à Defesa Civil municipal |

### ⚠️ Lacuna de leitura
O portal da **ALMG recusa conexão automatizada** desta sessão (`ws_closed_mid_exchange`,
em três variantes de protocolo). O encurtador do link redireciona para `www.google.com`,
que não está liberado. **Não consegui ler o segundo documento.** O que está neste arquivo
vem só do `.docx`.

---

## Fontes

- **`plan_con_barragem_-_modelo_final.docx`** — modelo de PLANCON de barragens, CEPDEC-PR,
  enviado pelo time. Fonte indicada: portal da ALMG
- **Defesa Civil de Minas Gerais — Planos e Modelos** (modelo mineiro de plano de
  contingência) — [mg.gov.br/defesacivil](https://www.mg.gov.br/defesacivil/pagina/planos-e-modelos)
- **MDR/SEDEC — Orientações para elaboração de Planos de Contingência** —
  [gov.br/mdr](https://www.gov.br/mdr/pt-br/centrais-de-conteudo/publicacoes/protecao-e-defesa-civil-sedec/orientacoes_planos_contingencia.pdf)
- **Ministério da Saúde — Plano de Contingência para Emergência em Saúde Pública por
  Rompimento de Barragens** —
  [gov.br/saude](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/vigilancia-ambiental/plano-de-contingencia-barragens.pdf)
- **Decreto MG 48.078, de 05/11/2020** (cópia hospedada pelo SNIRH/SNISB, texto da ALMG) —
  [snirh.gov.br](https://www.snirh.gov.br/portal/snisb/Entenda_Mais/legislacao-aplicada/mg-legislacao-mineira-decreto-48078-de-05_11_2020-assembleia-de-minas.pdf)
- **TCE-MG — Rede Integrar, Segurança de Barragens, Relatório Final (2024)** —
  [tce.mg.gov.br](https://www.tce.mg.gov.br/img/PrestaContas/RELATORIOS/2024/TCEMG-Rede-Integrar-Seg-Barragens-RELATORIO-FINAL-Estado-Rev-Final-ass-22.pdf)
- **Estado apresenta plano de segurança para comunidades próximas às barragens** —
  [agenciaminas.mg.gov.br](https://www.agenciaminas.mg.gov.br/noticia/estado-apresenta-plano-de-seguranca-para-as-comunidades-proximas-as-barragens-105729)
