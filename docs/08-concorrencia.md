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
Relevantes só para a Camada 2. Todos **B2B**: vendem a empresas que precisam proteger
funcionários em viagem. Nenhum vende assinatura relevante a turista individual.
Confirma a leitura de [05 · Inteligência de lugar](05-inteligencia-de-lugar.md).

---

## 4. Concorrentes indiretos (Camada 2)

| Produto | Por que ameaça | Por que não resolve |
|---|---|---|
| **Google Maps** | Universal, gratuito, tem clima, horário e trajeto | Não dá conselho local acionável nem orientação de risco |
| **TripAdvisor / blogs** | Conteúdo rico de viagem | Não é por coordenada, não é sobre segurança, não é oficial |
| **Guia de turismo local** | Insuperável em contexto | Não escala, custa, não está no bolso na hora |
| **Grupos de Facebook/WhatsApp de cidade** | Conhecimento real da comunidade | Não estruturado, não consultável, cheio de ruído |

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
      ● Cell broadcast     │     ● Apps de Defesa Civil
      ● Sirene             │     ● FEMA App
      ● Placa na rua       │
                           │
                           ▼
                    AVISO GENÉRICO
```

**O quadrante superior esquerdo — instrução individual sem exigir instalação — está vazio
no Brasil.** É onde o Rota Segura joga, e é uma posição defensável porque decorre de uma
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
