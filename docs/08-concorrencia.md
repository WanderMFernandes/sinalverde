# 08 · Concorrência

A pergunta que importa não é "quem faz algo parecido", e sim **"o que o morador usaria se o
Rota Segura não existisse?"** A resposta honesta, hoje, é: *uma placa na rua e a memória.*

---

## 1. O status quo (o concorrente real)

| Alternativa atual | Força | Falha |
|---|---|---|
| **Sirene na ZAS** | Obrigatória, alta penetração, funciona sem celular | Diz "corra", não diz para onde. Ambígua para quem não participou de simulado |
| **Placa de rota de fuga** | Permanente, offline, barata | Só serve se você já estiver na rua e souber lê-la. Não é pessoal |
| **Cell broadcast (Defesa Civil Alerta)** | Chega a todos, sem cadastro, trava a tela | Mensagem curta e genérica por área da antena. Sem instrução individual |
| **Simulado anual** | Obrigatório, treina de verdade | Uma vez por ano. Baixa adesão. Esquecimento |
| **Grupo de WhatsApp informal do bairro** | Já existe, confiança alta | Sem dado oficial, sem moderação, vetor de boato |
| **Ligar para 199 / 193** | Último recurso | Congestiona no pior momento |

**Conclusão:** o espaço não está ocupado por um produto. Está ocupado por um **vazio** entre
o aviso e a ação. Isso é bom (não há incumbente a derrubar) e é ruim (não há orçamento já
alocado — é preciso criar a linha).

---

## 2. Concorrentes institucionais (Brasil)

### Defesa Civil Alerta / IDAP — MIDR + Anatel
**Não é concorrente. É a plataforma sobre a qual o Rota Segura se apoia.**
Risco estratégico real, porém: se o governo federal decidir incluir instrução individualizada
por endereço no próprio sistema oficial, o espaço do Rota Segura encolhe muito.

*Mitigação:* o que é difícil não é o disparo — é o **cadastro georreferenciado por domicílio,
a validação local das rotas e o relacionamento com a comunidade**. O Estado faz broadcast
bem; faz última milha mal, porque última milha é trabalho de campo, não de software.
É nesse trabalho que o fosso se constrói.

### Apps estaduais e municipais de Defesa Civil
Exemplos: "Cidadão – Defesa Civil AM" (Amazonas, 2026), com alertas, nível de rios e registro
de ocorrência; ferramentas internas como a usada em Angra dos Reis, desenvolvida pelo PRODERJ.

| Força | Fraqueza |
|---|---|
| Legitimidade oficial, gratuidade, integração com o órgão | **Exigem download.** Um app de desastre é baixado depois do desastre, não antes |
| | Construídos por estado/município isolado, sem reuso entre entes |
| | Raramente têm rota individual por endereço |

**O ponto em que o Rota Segura ganha é o canal.** 93,9% dos internautas brasileiros usam
WhatsApp. Nenhum app de Defesa Civil chega perto disso. Não exigir instalação não é
conveniência — é a diferença entre estar e não estar no celular na hora do evento.

### 🔴 PROX — Cemig + IBRAM + Mining Hub
**O concorrente direto. Análise completa em [18 · PROX](18-prox-analise.md).**

App gratuito de alerta de risco com rotas de fuga, pontos de encontro, manchas de inundação
e perfil para a Defesa Civil municipal. **536 barragens cadastradas**, 14 empresas
(incluindo Vale e Samarco), termo de cooperação com o Gabinete Militar do Governador de MG,
reconhecimento federal, sete anos de operação, nota 4,8.

| Força | Fraqueza |
|---|---|
| IBRAM = acesso a toda a indústria de mineração de uma vez | **Faixa de 10 mil+ instalações em 7 anos, para 536 barragens** |
| Gratuito, com orçamento da Cemig atrás | Dado desatualizado: *"não marca desde 09/04/24"* |
| Bem construído e bem avaliado por quem usa | **Não disparou em chuva forte em BH** — relato de usuário |
| Parceria com Defesa Civil estadual de MG | Pesado no 4G; cadastro e login travam; falha no período chuvoso |
| Multirrisco e nacional | O PROX Gestor, para municípios, tem **1 avaliação no iOS** |
| | A própria Cemig declara que **não substitui o PAEBM** — é "redundância da comunicação" |

**Conclusão:** não competir de frente construindo outro app. O PROX prova que o mercado é
real (14 empresas o alimentam) **e** que o canal app não entrega a última milha. O espaço
livre é exatamente o que ele não faz: chegar sem download, cadastrar casa a casa, dar rota
individual por endereço e medir memória. Há também uma via de **complementaridade** —
Mining Hub e Venidera são interlocutores plausíveis antes de serem adversários.

### Mineradoras (sistemas próprios)
Vale, Anglo American, Samarco e outras mantêm suas estruturas de PAEBM: sirene, placas,
simulado, equipe de relacionamento com comunidade.

**São cliente e são concorrente ao mesmo tempo.** Podem contratar ou podem construir
internamente. O argumento contra o "faço na mão" é:
- custo de equipe própria vs. software;
- o **conflito de confiança**: a comunidade de Barão de Cocais tem relação litigiosa com a
  Vale. Mensagem assinada pela mineradora tem credibilidade menor do que mensagem assinada
  pela Defesa Civil municipal. **Um terceiro neutro entrega melhor do que o responsável pelo risco.**

---

## 3. Concorrentes internacionais (o que olhar e o que copiar)

### Genasys / Zonehaven — EUA
**O comparável mais próximo e a melhor referência do projeto.**

Plataforma SaaS de **evacuação por zonas**: divide o território em zonas nomeadas, pré-planeja
rotas e gatilhos, integra canais de alerta e dá ao gestor um painel para evacuar zona por zona.
Vendido a condados americanos em contratos plurianuais — 13 condados da Califórnia de uma vez,
além de Los Angeles, Riverside e condados de Oregon e Utah. Um registro público de San Mateo
menciona a cifra de US$ 744.106 (escopo exato não confirmado).

**O que isso prova:** existe mercado comprovado, com contrato público recorrente, para
exatamente esta categoria — "software de evacuação por zona para ente público". O Rota Segura
é a versão brasileira, adaptada ao canal e à realidade local.

**O que copiar:**
- o conceito de **zona nomeada** como unidade de comunicação (em vez de endereço solto);
- a entrada pelo gestor público, não pelo cidadão;
- a estratégia de **doar durante a crise e contratar depois** — a Genasys cedeu o Zonehaven
  a condados durante o incêndio Dixie e converteu em contrato. É um caminho de entrada
  diretamente aplicável a Minas.

**O que não copiar:** o canal. Lá se usa app e SMS; aqui o canal é o WhatsApp.

### Everbridge, AlertMedia — EUA/global
Notificação de emergência corporativa e pública, de porte enterprise. Caros, voltados a
grandes organizações. Não competem no município brasileiro de 30 mil habitantes.

### FEMA App, Disaster Alert (PDC) — EUA/global
Agregadores de alerta. Informam o risco, não a rota pessoal. Mesma limitação do cell broadcast.

### what3words
Endereçamento por 3 palavras, usado por serviços de emergência. **Não é concorrente — é
complemento interessante:** poderia nomear pontos de encontro em local sem endereço formal.

### Sitata, GeoSure, Safeture, Riskline, International SOS — travel risk
Relevantes só para a Camada 2. Majoritariamente **B2B**: vendem a empresas que precisam
proteger funcionários em viagem.

> **Corrigido em 11/12/2026.** A frase original dizia "nenhum vende assinatura relevante a
> turista individual", e isso deixou de ser verdade — se é que já era. A **GeoSure** vende
> direto ao consumidor: app principal a **US$ 4,99/mês** e um app separado, **GeoSure AI**,
> com faixas de **US$ 0,99 / 9,99 / 79,99** (listagens da App Store, dezembro de 2026). Ou
> seja: "pagar para conversar com uma IA que conhece o lugar" **já está na loja**. Ver
> `docs/42`, PARTE C.3.

**Conferido no mesmo dia:** o eixo da GeoSure é **ameaça humana**, em seis categorias —
Overall Safety, Women's Safety, LGBTQ+ Safety, Physical Harm, Health & Medical, Political
Freedoms. "Theft" não é categoria nomeada; furto está dentro de "Physical Harm". **Nenhuma
das seis é risco físico do território**: sem barragem, deslizamento, sismo, enchente ou
vulcão. E as notas saem de "800+ news sources", que é precisamente o material que o
`docs/42` PARTE H proíbe de virar número nosso. Detalhamento e leitura estratégica em
`docs/42`, C.3.1.

### Hogarfax — o concorrente mais próximo que existe · conferido em 11/12/2026

**Espanha. Risco do imóvel que você vai comprar, não do lugar que você visita.** Relatório
em PDF por **€ 29,90** avulso, € 79 por cinco, a partir de € 129/mês no B2B; add-on registral
+€ 24,90. Revisado à mão, entregue em horas (máx. 24 h). Desde **março de 2026**, com
**5.094 análises** e **4,7 no Trustpilot** (ambos auto-declarados). Oito mapas temáticos
grátis como isca de SEO — radônio, sismicidade, cheia fluvial, cheia marítima, aterros,
usinas nucleares, incêndio, focos ativos — convertendo para o relatório do endereço
específico. Extensão para o Idealista, app de iPhone em preparo, API sob contrato.

**Por que importa mais que todos os outros juntos:** a metodologia deles é a nossa, escrita
com outras palavras, e chegaram nela sozinhos. *"We don't fill gaps with guesses... the
report says so instead of inventing a value"* é a nossa `lacuna`. *"Never green by default"*
é a nossa proibição da palavra "seguro". *"Each hazard on your plot, not the town average"*
é a nossa regra de `alcance`. *"Never presented as final legal boundaries"* é a regra da
mancha do `docs/41`. E eles cobrem **barragem a montante**, que é a nossa categoria-mãe.

**Onde ganhamos:** fonte nomeada com URL e **data da própria fonte** em cada item. No PDF
deles a coluna SOURCE traz método ("Geospatial analysis with official cartography"), não
fonte; o nome da instituição fica na legenda e no rodapé; e a única data é a de emissão do
relatório, repetida em toda página.

**Onde perdemos:** a classificação deles tem cinco cores, e duas nos faltam — **cinza =
dados insuficientes** (que é a nossa lacuna, e aí empatamos) e **azul = a ser verificado
pelo comprador**, que não existe no nosso banco. Ver `docs/42` PARTE M.4 e a tarefa #50.

**Não é concorrente direto** — objeto diferente (imóvel vs. lugar), geografia diferente
(Espanha), decisão diferente (€ 200 mil vs. uma viagem). Mas é a prova de que o nosso rigor
se vende, e o espelho que mostra que **R$ 9,90 está errado em quase uma ordem de grandeza**.
Análise completa em `docs/42`, PARTE M.

---

## 4. Concorrentes indiretos (Camada 2)

| Produto | Por que ameaça | Por que não resolve |
|---|---|---|
| **Google Maps** | Universal, gratuito, tem clima, horário e trajeto | Não dá conselho local acionável nem orientação de risco |
| **TripAdvisor / blogs** | Conteúdo rico de viagem | Não é por coordenada, não é sobre segurança, não é oficial |
| **Guia de turismo local** | Insuperável em contexto | Não escala, custa, não está no bolso na hora |
| **Grupos de Facebook/WhatsApp de cidade** | Conhecimento real da comunidade | Não estruturado, não consultável, cheio de ruído |

### Destinos Inteligentes — o incumbente da camada de turismo
Govtech de turismo presente em **mais de 80 cidades e 6 estados**, incluindo Minas Gerais.
Oferece painel de gestão para a prefeitura (fluxo de turistas, estudos de demanda) e guia
turístico digital para o visitante, em iOS, Android e desktop, com IA para roteiros
personalizados. Acelerada pelo **EmbraturLab**, com parcerias com SENAC/SP, FATEC-Turismo,
APRECESP e Ministério do Turismo.

**Implicação:** a camada de turismo também tem incumbente, e com tração real. O espaço que
sobra **não é "guia turístico digital"** — esse está ocupado. É a interseção que ninguém
cobre: **informação de risco e segurança para quem não conhece o lugar**, que o Destinos
Inteligentes não faz e o PROX não faz para visitante. Ver
[05 · Inteligência de lugar](05-inteligencia-de-lugar.md).

---

## 5. Matriz de posicionamento

```
                  INSTRUÇÃO INDIVIDUAL
                           ▲
                           │
         Rota Segura ●     │
         (WhatsApp,        │     ● Genasys/Zonehaven
          sem download)    │       (app + SMS, EUA, caro)
                           │
   ◄───────────────────────┼───────────────────────►
   SEM INSTALAÇÃO          │          EXIGE APP/LICENÇA
                           │
      ● Cell broadcast     │     ● PROX  ← 536 barragens,
      ● Sirene             │              10 mil+ downloads
      ● Placa na rua       │     ● Apps de Defesa Civil
                           │     ● FEMA App
                           ▼
                    AVISO GENÉRICO
```

O PROX fica no quadrante direito: tem instrução razoavelmente individual, mas **exige
instalação** — e seus próprios números mostram o custo dessa escolha.

**O quadrante superior esquerdo — instrução individual sem exigir instalação — continua
vazio no Brasil.** É onde o Rota Segura joga, e é uma posição defensável porque decorre de uma
escolha de canal que os concorrentes institucionais não podem copiar facilmente (app próprio
é decisão política, não técnica).

---

## 6. Barreiras de entrada que o projeto pode construir

Em ordem de durabilidade:

1. **Base cadastral georreferenciada por domicílio** 🟢 — demora anos para replicar,
   porque depende de trabalho de campo e confiança local.
2. **Relacionamento institucional com Defesa Civil e carta de recomendação** 🟢 — é o que
   abre a segunda, terceira e décima cidade.
3. **Rotas validadas em conjunto com PAEBM** 🟡 — o dado é da mineradora, mas a validação
   operacional é nossa.
4. **Conteúdo pedagógico (guia, quiz, mascote)** 🟡 — copiável, mas leva tempo e tem
   reconhecimento de marca.
5. **Software** 🔴 — o mais fácil de copiar. Não é fosso. **Não é aqui que o valor está.**

> A lição estratégica: **o projeto não vence por tecnologia.** Vence por estar na cidade,
> com o cadastro feito, com a Defesa Civil junto e com a comunidade confiando. Isso deve
> orientar onde o time gasta tempo.
