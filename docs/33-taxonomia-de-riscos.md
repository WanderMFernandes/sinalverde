# 33 — A taxonomia de riscos: o que o Sinal Verde cobre, e como abrir categoria nova

**Data:** 06/12/2026
**Decide:** o que entra no app, com que cara na tela, e o que não entra de jeito nenhum
**Versão da taxonomia:** 1.0 · forma legível por máquina em `dados/riscos/taxonomia.json`

---

## Por que taxonomia e não lista

Uma lista de riscos — barragem, assalto, cobra, buraco — não ajuda a construir nada,
porque os quatro não cabem na mesma tela. Barragem em nível 3 é alarme. Buraco na rua
é reclamação. Cobra é precaução sazonal. Assalto não deveria virar mapa nenhum.

O que separa os quatro **não é a categoria**. É *o que a pessoa tem que fazer, e em
quanto tempo*. Então todo risco no Sinal Verde carrega cinco atributos, e são eles,
não a categoria, que decidem o comportamento da interface.

### Os cinco atributos

| Atributo | Para que serve | Valores |
|---|---|---|
| **categoria** | agrupar, filtrar, dar ícone, achar fonte | `ambiental` `clima` `social` `animal` `urbano` + abertas |
| **regime** | **decide a interface** | `emergencia` `episodico` `sazonal` `permanente` `cronico` |
| **alcance** | decide como desenha no mapa | `ponto` `trecho` `area` `municipio` `regiao` |
| **procedência** | decide **se mostra** e com que aviso | `oficial_validado` `oficial_bruto` `medido` `relatado` `inferido` |
| **alvo** | quem corre o risco | `pessoa` `patrimonio` `ambiente` `animal` |

Uma categoria contém itens de regimes diferentes. Barragem é `permanente` (você está
na ZAS) **e** `emergencia` (nível 3 agora). São duas coisas na tela, da mesma fonte.

### Regime → interface

| Regime | Quanto tempo | O que a tela faz |
|---|---|---|
| `emergencia` | segundos a minutos | **Toma a tela inteira.** Um verbo, uma seta, um destino. Sem menu |
| `episodico` | horas a dias | Faixa no topo, com validade. Some sozinha quando vence |
| `sazonal` | semanas a meses | Aviso de contexto ao abrir a cidade na época |
| `permanente` | não muda | Camada do mapa. A pessoa consulta, não é avisada |
| `cronico` | meses a anos | Ficha e número. É informação para cobrar, não para correr |

### Procedência → o que pode aparecer

| Procedência | O que é | Como aparece |
|---|---|---|
| `oficial_validado` | documento oficial **conferido pela Defesa Civil municipal** | Normal, com a fonte |
| `oficial_bruto` | documento oficial que ninguém conferiu com o município | Mostra, **com a tarja** "não validado pela Defesa Civil" |
| `medido` | medimos ou calculamos (chuva, distância, tempo a pé) | Mostra, com o método declarado |
| `relatado` | morador ou visitante relatou | Mostra **como relato**, com data e contagem. Nunca como fato |
| `inferido` | nosso modelo deduziu | Só dentro do app, nunca como alerta |

> **A regra que não se negocia, de [31](31-plano-ate-terca.md):** rota com
> `validada_por` nulo **nunca** sai como orientação oficial. Os 503 trechos que
> baixamos do PAEBM são `oficial_bruto` até a Defesa Civil de Ouro Preto olhar.

### O verbo

Interface de risco boa cabe num verbo. O Sinal Verde tem **nove**, e só nove:

`SAIR` · `SUBIR` · `NÃO ENTRAR` · `EVITAR AGORA` · `NÃO BEBER` · `NÃO TOCAR`
`OLHAR ONDE PISA` · `AFASTE-SE` · `PROCURAR AJUDA` · (`SABER ANTES`, quando não há ação)

Risco que não cabe em nenhum desses dez provavelmente não é risco que o app consegue
tratar. É uma boa trava contra inventar categoria por empolgação.

---

## O catálogo

Legenda da coluna **Dado**: ✅ em mão, no repositório · 🟡 fonte identificada, falta
baixar · 🔴 não existe fonte aberta, depende de relato ou de convênio.

### 1 · `ambiental` — o chão, a água e a lama

| Risco | Regime | Alcance | Verbo | Fonte | Dado |
|---|---|---|---|---|---|
| **Rompimento de barragem** | `permanente` + `emergencia` | área | SAIR | PAEBM (Vale), SNISB, SIGBM | ✅ 4 barragens, ZAS, 503 rotas, 75 pontos |
| **Deslizamento planar** | `permanente` + `sazonal` | área | NÃO ENTRAR | SGB-CPRM, carta de perigo | ✅ **420 setores em Ouro Preto** |
| **Queda de blocos** | `permanente` | área | NÃO ENTRAR | SGB-CPRM | ✅ 5 setores |
| **Fluxo de detritos** | `permanente` | área | SAIR | SGB-CPRM | ✅ 4 setores |
| **Inundação e enxurrada** | `episodico` | trecho | SUBIR | SGB-CPRM carta de suscetibilidade · CEMADEN | 🟡 |
| **Alagamento de via** | `episodico` | ponto | EVITAR AGORA | relato + histórico de chuva | 🔴 relato |
| ⭐ **Cabeça d'água** | `episodico` + `sazonal` | ponto | SUBIR | Defesa Civil MG e Bombeiros · chuva a montante (Open-Meteo, INMET) | 🟡 **calculável** |
| **Qualidade da água de consumo** | `cronico` | município | NÃO BEBER | SISAGUA / Vigiágua, Ministério da Saúde | 🟡 |
| **Qualidade da água de contato** | `cronico` + `episodico` | ponto/trecho | NÃO TOCAR | IGAM Águas de Minas (IQA + CT), IDE-Sisema | 🟡 ~600 pontos em MG |
| **Incêndio florestal** | `sazonal` | área | NÃO ENTRAR | INPE Queimadas | 🟡 |
| **Cavidade e subsidência** | `permanente` | ponto | NÃO ENTRAR | sítios espeleológicos do PAEBM · SGB | 🟡 Ouro Preto tem 300 anos de galeria embaixo |
| **Qualidade do ar / poeira** | `cronico` | área | SABER ANTES | FEAM/IGAM | 🟡 |

### 2 · `clima` — o gatilho

Clima é categoria **e** gatilho: é a chuva que dispara deslizamento, enxurrada e cabeça
d'água. No modelo de dados, um item de clima pode apontar para os riscos que ele aciona
(`aciona: ["deslizamento", "cabeca-dagua"]`).

| Risco | Regime | Alcance | Verbo | Fonte | Dado |
|---|---|---|---|---|---|
| **Chuva intensa** | `episodico` | município | EVITAR AGORA | INMET avisos · Open-Meteo · CEMADEN | ✅ funcionando |
| **Raio** | `episodico` | área | NÃO ENTRAR | INMET · ELAT/INPE | 🟡 mata em trilha de serra |
| **Vendaval e granizo** | `episodico` | município | SABER ANTES | INMET | ✅ |
| **Calor extremo e seca** | `sazonal` | município | SABER ANTES | INMET · Open-Meteo | ✅ |
| **Frio / hipotermia em trilha** | `episodico` | ponto | SABER ANTES | Open-Meteo | ✅ |

### 3 · `social` — leia a seção 5 antes de implementar

| Risco | Regime | Alcance | Verbo | Fonte | Dado |
|---|---|---|---|---|---|
| **Onde pedir ajuda** (DEAM, CRAM, 180, 190, delegacia 24h, Bombeiro) | `permanente` | ponto | PROCURAR AJUDA | prefeitura · SEJUSP · IBGE CNEFE | 🟡 **é o item mais importante da categoria** |
| **Roubo e furto, em grão grosso** | `cronico` | **município** | SABER ANTES | SEJUSP-MG dados abertos (mês × município) | 🟡 nunca por rua |
| **Violência contra a mulher** | — | — | PROCURAR AJUDA | — | ⛔ **não é mapa.** Só canal. Seção 5 |
| **Golpe ao visitante** | `permanente` | município | SABER ANTES | relato · Procon · prefeitura | 🔴 relato |
| **Desaparecimento em trilha** | `permanente` | trecho | SABER ANTES | — | 🔴 **lacuna real: ninguém registra quem entrou** |
| **Dificuldade de locomoção na ZAS** | `permanente` | ponto | PROCURAR AJUDA | cadastro municipal | ⛔ dado sensível, acesso auditado, nunca público |

### 4 · `animal`

| Risco | Regime | Alcance | Verbo | Fonte | Dado |
|---|---|---|---|---|---|
| **Serpente peçonhenta** | `sazonal` | região | AFASTE-SE | SINAN (acidentes por município/mês) · GBIF (espécie) | 🟡 |
| **Escorpião amarelo** | `sazonal` | município | AFASTE-SE | SINAN · vigilância municipal | 🟡 **mata criança em MG** |
| **Aranha** (armadeira, marrom) | `sazonal` | município | AFASTE-SE | SINAN | 🟡 |
| **Abelha africanizada** | `sazonal` | ponto | AFASTE-SE | SINAN · Bombeiros | 🟡 ataque em massa mata |
| ⭐ **Onde tem soro antiveneno** | `permanente` | ponto | PROCURAR AJUDA | CNES · Ministério da Saúde | 🟡 **nem todo hospital tem. Numa picada na trilha, é isso que decide** |
| **Morcego e raiva** | `permanente` | município | NÃO TOCAR | vigilância municipal | 🟡 |
| **Leptospirose após alagamento** | `episodico` | trecho | NÃO TOCAR | SINAN + camada de alagamento | 🟡 encadeado |
| **Fauna em rodovia** | `permanente` | trecho | SABER ANTES | DER-MG · PAEBM Seção III | 🟡 |
| **Animal marinho** (tubarão, água-viva) | `sazonal` | trecho | NÃO ENTRAR | CEMIT (PE) · Marinha | — não existe em Ouro Preto; **a categoria fica pronta para o litoral** |

### 5 · `urbano` — a infraestrutura

Esta categoria **quase não tem dado oficial aberto**. É aqui que a procedência
`relatado` manda, e é aqui que o app vira útil para a prefeitura: cada relato é uma
ordem de serviço com foto, coordenada e data.

| Risco | Regime | Alcance | Verbo | Fonte | Dado |
|---|---|---|---|---|---|
| **Buraco na via** | `cronico` | ponto | OLHAR ONDE PISA | relato · ouvidoria 156 | 🔴 relato |
| ⭐ **Piso escorregadio** (pé de moleque molhado) | `episodico` | trecho | OLHAR ONDE PISA | relato + chuva | 🔴 **a fratura clássica do turista em Ouro Preto** |
| **Calçada e escada sem corrimão** | `cronico` | trecho | OLHAR ONDE PISA | relato · acessibilidade | 🔴 |
| **Ladeira íngreme** | `permanente` | trecho | SABER ANTES | modelo digital de elevação | 🟡 calculável |
| **Iluminação apagada** | `cronico` | trecho | EVITAR AGORA | relato · concessionária | 🔴 |
| **Falta de sinalização de rota de fuga** | `cronico` | trecho | — | campo do PLANCON: *HÁ PLACAS DE SINALIZAÇÃO: ROTAS DE FUGA ( ) SIM ( ) NÃO* | ✅ o formulário oficial já pergunta |
| **Travessia perigosa / curva cega** | `permanente` | ponto | OLHAR ONDE PISA | DER-MG · relato | 🟡 MG-129 |
| **Fio exposto, poste, queda de energia** | `episodico` | ponto | AFASTE-SE | relato · concessionária | 🔴 |
| **Esgoto aberto, boca de lobo sem tampa** | `cronico` | ponto | NÃO TOCAR | relato | 🔴 |
| **Obra e escavação** | `episodico` | ponto | NÃO ENTRAR | prefeitura | 🔴 |

---

## Onde entra a qualidade da água

Você perguntou isso explicitamente, e a resposta é limpa quando se separa categoria de
regime: **qualidade da água é `ambiental`, regime `cronico`.**

Ela não manda ninguém correr. Ela muda em meses, não em minutos. O verbo dela é
`NÃO BEBER` ou `NÃO TOCAR`, nunca `SAIR`. Então ela **não é alerta: é ficha e número.**

E ela se parte em **três coisas diferentes**, que não devem compartilhar a mesma tela:

| | O que é | Fonte | Regime | Verbo |
|---|---|---|---|---|
| **Água de consumo** | o que sai da torneira | SISAGUA / Vigiágua (Ministério da Saúde) | `cronico` | NÃO BEBER |
| **Água de contato** | o rio, a cachoeira, a represa | IGAM Águas de Minas — IQA e Contaminação por Tóxicos, ~600 pontos, campanha trimestral | `cronico` | NÃO TOCAR |
| **Evento de contaminação** | rompimento, vazamento, mortandade de peixe | Defesa Civil · IGAM · PAEBM Seção III (plano de proteção de captação) | `episodico` | NÃO BEBER agora |

A terceira é a que liga de volta na barragem: o PAEBM tem uma Seção III inteira de
*Diagnóstico de Abastecimento*, com plano de proteção de captação de água por município.
No arquivo do Doutor estão os mapas de Barra Longa e Belo Oriente. **Em rompimento de
barragem, a cidade a 200 km não se afoga — ela fica sem água.** Esse é um risco
`episodico` de categoria `ambiental` que o mapa de mancha não mostra, e que atinge 25
municípios enquanto a ZAS atinge três distritos.

É um ótimo segundo produto, e é argumento para prefeitura rio abaixo: Ponte Nova,
Rio Doce e Santa Cruz do Escalvado estão na mancha de duas barragens e o risco real
delas é a captação, não a lama.

---

## O caso difícil: por que o Sinal Verde não tem mapa de crime

Essa é a decisão mais delicada do documento, então vai explicada.

**1. O dado não existe no grão que um mapa exige.** A SEJUSP-MG publica crime violento
por **município e por mês**. Não por rua, não por quadra. Qualquer mancha vermelha em
cima de um bairro seria invenção nossa vestida de dado oficial.

**2. Mapa de crime estigmatiza, e o estigma cai sempre no mesmo lugar.** Em cidade
brasileira, mapa de crime por bairro é mapa de renda e de cor. Pinta de vermelho o
bairro onde a pessoa mora, derruba o valor do imóvel dela, encarece o seguro dela e
não a protege de nada. O morador do bairro vermelho é vítima duas vezes.

**3. Nenhuma prefeitura compra.** Nosso comprador é a prefeitura ([20](20-caminhos.md)).
Um produto que pinta a própria cidade de vermelho não passa da primeira reunião — e com
razão.

**4. Feminicídio não pode ser mapa, por natureza do crime.** Feminicídio acontece
dentro de casa, por alguém conhecido. Um mapa de calor de feminicídio é um mapa de onde
as mulheres moram. Não diz nada acionável à mulher em risco e expõe quem já está exposta.

### O que fazemos em vez disso

| Em vez de | Fazemos |
|---|---|
| Mapa de assalto por rua | Nada no mapa. Na ficha, o número oficial do município, com mês e fonte |
| Mapa de feminicídio | **Camada de canal:** DEAM, Centro de Referência, Casa da Mulher, 180, 190, delegacia 24h — com endereço, horário e telefone. E a medida protetiva explicada em palavra de gente |
| "Bairro perigoso" | "Esta rua não tem iluminação" (`urbano`, `relatado`, verificável, e a prefeitura pode consertar) |

Note o que a terceira linha faz: **troca um julgamento sobre pessoas por um fato sobre
infraestrutura.** O fato é verificável, é consertável, e consertá-lo reduz o risco de
verdade. É a mesma informação útil sem a parte que machuca.

A categoria `social`, no Sinal Verde, é **majoritariamente uma camada de ajuda, não de
ameaça.** Onde ligar, onde ir, quem atende às três da manhã.

---

## O que o app não mostra, em nenhuma versão

1. **Mapa de criminalidade em grão fino** — seção acima.
2. **Dado pessoal de morador.** Nome, CPF, composição familiar. Nunca. LGPD e decência.
3. **`precisa_ajuda_locomocao` em público.** Dado de saúde, acesso auditado, só para
   Defesa Civil e SAMU. Publicar isso é entregar uma lista de quem não consegue correr.
4. **Rota com `validada_por` nulo apresentada como oficial.** Mostra como
   `oficial_bruto`, com tarja, ou não mostra.
5. **Nível de emergência de barragem inventado ou inferido.** Só o que o SIGBM disser,
   com data. `NIVEL_PERIGO` do SNISB vem vazio para todas, e `POSSUI_PAE` vazio
   significa "não declarado", não "não tem plano" ([30](30-barragens-ouro-preto.md)).
6. **Risco removido porque alguém pagou.** Nenhum cliente, mineradora ou prefeitura,
   compra a retirada de um aviso. Está em [20](20-caminhos.md) e é cláusula de contrato.
7. **Previsão nossa vestida de alerta oficial.** `inferido` não vira notificação.

---

## Como abrir uma categoria nova

A taxonomia é aberta de propósito — mas aberta com portaria. Uma categoria candidata
entra quando responde **cinco** perguntas. Falhando uma, vai para o backlog, não para
o app.

1. **Fonte com nome e data.** Quem publica, quando atualiza, como se baixa. "A internet
   diz" não é fonte.
2. **Verbo.** Cabe num dos dez? Se o melhor que se consegue é "tome cuidado", não é
   risco acionável — é ansiedade.
3. **Grão que o dado aguenta.** O dado é por rua, por bairro ou por cidade? Desenhar
   mais fino do que a fonte permite é mentir com mapa.
4. **Teste de dano.** Publicar isso machuca alguém? Estigmatiza lugar, expõe vítima,
   entrega lista de vulnerável? Se sim, ou vira camada de ajuda, ou não entra.
5. **Quem valida.** Qual órgão assina. Sem isso, nasce `oficial_bruto` ou `relatado`,
   e a tarja vem junto.

### Candidatas já na fila

| Candidata | Por que interessa | O que falta |
|---|---|---|
| `saude` — arbovirose, surto | SINAN publica por município e semana. Dengue é real em Ouro Preto | verbo e grão |
| `patrimonio` — risco ao bem tombado | **É o risco de Ouro Preto.** 29 bens materiais só na mancha do Doutor, mais o Núcleo Histórico de Bento Rodrigues e a Igreja de São Bento em ruínas. Alvo `patrimonio`, não `pessoa` | quem valida: IPHAN ou IEPHA |
| `multidao` — evento e aglomeração | Carnaval de Ouro Preto são centenas de milhares de pessoas em ladeira de pedra. Comprador óbvio: a prefeitura, antes do carnaval | fonte de capacidade e fluxo |
| `transito` — acidente em rodovia | MG-129 e BR-356 atravessam a ZAS | DER-MG e PRF |

> **Por que `alvo` existe:** a Resolução ANM 95/2022 divide o PAEBM em cinco seções
> justamente por quem corre risco — II pessoas, III ambiental, IV patrimônio cultural,
> V animais de produção. Nosso eixo `alvo` é o mesmo. **Não inventamos esquema: adotamos
> o que a norma já usa.** Isso vale ouro numa reunião de prefeitura.

---

## Esquema de dados

```json
{
  "id": "deslizamento-planar",
  "categoria": "ambiental",
  "rotulo": "Deslizamento",
  "regime": ["permanente", "sazonal"],
  "alcance": "area",
  "alvo": ["pessoa", "patrimonio"],
  "verbo": "NAO_ENTRAR",
  "aciona_por": ["chuva-intensa"],
  "fonte": {
    "nome": "SGB-CPRM — Cartas de perigo a movimentos gravitacionais de massa",
    "url": "https://rigeo.sgb.gov.br/handle/doc/23423",
    "levantamento": "2021",
    "atualizacao": "irregular"
  },
  "procedencia": "oficial_bruto",
  "validada_por": null,
  "camada": "dados/mapa/perigo-deslizamento-ouro-preto.geojson",
  "classes": ["Muito alto", "Alto", "Médio", "Baixo"],
  "sensivel": false,
  "exibir_no_mapa": true,
  "exibir_na_ficha": true
}
```

`validada_por: null` + `procedencia: "oficial_bruto"` ⇒ a interface **obriga** a tarja.
Não é escolha de quem desenha a tela: é consequência do dado.

---

## O que entra na demo de terça

A taxonomia tem 5 categorias e cerca de 45 riscos. A demo mostra **quatro**, escolhidos
para provar que o modelo funciona em regimes diferentes:

| # | Risco | Categoria | Regime | Prova o quê |
|---|---|---|---|---|
| 1 | Rompimento de barragem | `ambiental` | `permanente` + `emergencia` | Dado oficial, geometria, rota, ponto de encontro |
| 2 | Deslizamento | `ambiental` | `permanente` | 429 setores: a cidade tem risco maior que a barragem, e mapeado |
| 3 | **Cabeça d'água** | `ambiental` | `episodico` | **Que a gente calcula algo que ninguém entrega** |
| 4 | Buraco / piso escorregadio | `urbano` | `cronico` | Que `relatado` vira ordem de serviço para a prefeitura |

### A tela que convence o Fábio

**Uma trilha, dois riscos, o mesmo gesto.**

A Cachoeira do Pinguela é o **único** ponto de público flutuante declarado nos PAEBM de
Ouro Preto ([32](32-geodados-paebm.md)). Ela está dentro da ZAS da barragem Doutor,
classe H6, com ponto de encontro próprio (OUPPE008, 30 pessoas) e sirene a 500 metros.

E ela está num curso d'água, sujeita a **cabeça d'água** — a elevação súbita por chuva
na cabeceira, que a Defesa Civil de Minas e o Corpo de Bombeiros alertam todo verão e
que matou em Capitólio em 2021.

Dois riscos, origens diferentes, probabilidades muito diferentes:

| | Rompimento de barragem | Cabeça d'água |
|---|---|---|
| Frequência | raríssima | **todo verão** |
| Aviso | sirene | nenhum |
| Previsível? | não | **sim, pela chuva a montante** |
| Está no plano oficial? | sim | não |
| O que fazer | SUBIR | SUBIR |
| Para onde | OUPPE008 | o mesmo lugar |

**O mesmo ponto de encontro serve para os dois.** O plano oficial cobre o risco que
quase nunca acontece. O que acontece todo verão não tem plano — e é calculável com
dado de chuva que a gente já tem funcionando.

Essa é a tese do projeto numa tela: não substituímos o plano da mineradora. Cobrimos
o que ele não tem como alcançar — **quem passa.**

---

## Fontes

Barragem: PAEBM Vale (`vale.com/esg/paebm`), SNISB, SIGBM — [32](32-geodados-paebm.md)
Deslizamento: [SGB-CPRM, Cartas de perigo, Ouro Preto](https://rigeo.sgb.gov.br/handle/doc/23423) · [Carta de suscetibilidade 1:25.000, 2014](https://rigeo.sgb.gov.br/handle/doc/14972)
Qualidade da água de consumo: [SISAGUA / Vigiágua](https://goias.gov.br/saude/?p=15778) (manual de operação) · Portal Brasileiro de Dados Abertos
Qualidade da água de contato: [IGAM — acessar dados primários](https://www.mg.gov.br/servico/acessar-dados-primarios-de-qualidade-das-aguas) · [IDE-Sisema, IQA por estação](https://idesisema.meioambiente.mg.gov.br/geonetwork/srv/api/records/e1683bdd-8df3-49db-bf5a-4be9f05244ce)
Cabeça d'água: [Defesa Civil MG — alerta de chuvas com possibilidade de cabeça d'água](https://www.agenciaminas.mg.gov.br/noticia/defesa-civil-estadual-alerta-para-chuvas-intensas-com-possibilidade-de-cabeca-d-agua-em-minas-115085) · [Bombeiros MG — risco no verão](https://www.agenciaminas.mg.gov.br/noticia/corpo-de-bombeiros-de-minas-gerais-alerta-para-o-risco-de-cabeca-d-agua-no-verao)
Crime: [SEJUSP-MG, dados abertos](https://www.seguranca.mg.gov.br/) · [dados.mg.gov.br](https://dados.mg.gov.br/) · [anuário de segurança pública de MG](https://www.agenciaminas.mg.gov.br/noticia/estado-publica-anuario-detalhado-com-informacoes-da-seguranca-publica-de-minas-123459)
Chuva e clima: INMET, Open-Meteo, [CEMADEN — municípios monitorados](https://www.gov.br/cemaden/pt-br/paginas/municipios-monitorados) (1.133 municípios)
