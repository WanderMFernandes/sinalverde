# 02 · Visão e posicionamento

## A tese

> Alertar é um problema resolvido. **Instruir não é.**

O Brasil montou, em dois anos, uma infraestrutura de alerta de massa que funciona: o
Defesa Civil Alerta (cell broadcast) saiu de 398 avisos no primeiro semestre de 2025 para
1.768 no primeiro semestre de 2026, alcançando 2.779 municípios, com 7,1 bilhões de
mensagens entregues desde a criação. Nas áreas de barragem, a Lei 14.066/2020 e a Resolução
ANM 95/2022 obrigam sirene na ZAS e simulado prático anual com a população.

O aviso chega. O que não chega é a resposta individual: **esta pessoa, nesta casa, nesta
hora, deve ir por este caminho até este ponto.**

Essa lacuna é estrutural e não se fecha com mais um canal de alerta. Ela se fecha com
**conhecimento prévio** distribuído e memorizado antes do evento, e com **instrução
personalizada** no momento do evento.

## Posicionamento

**Rota Segura é a camada de última milha entre o alerta oficial e a ação da pessoa.**

Não competimos com a Defesa Civil, com a Anatel nem com a mineradora. Somos complemento
e, em termos comerciais, **fornecedor de quem tem a obrigação legal de fazer isso bem feito**.

```
┌─────────────────────────────────────────────────────────────┐
│  DETECÇÃO          ALERTA              AÇÃO                 │
│  ─────────         ──────              ────                 │
│  Monitoramento  →  Cell broadcast  →   ???                  │
│  da barragem       Sirene              ↑                    │
│  CEMADEN           IDAP                │                    │
│  Pluviômetro                           │                    │
│                                   ROTA SEGURA               │
│  (mineradora,      (Defesa Civil,      (ninguém hoje)       │
│   ANM, CEMADEN)     Anatel)                                 │
└─────────────────────────────────────────────────────────────┘
```

## O que o Rota Segura é

1. **Um cadastro georreferenciado de moradores por zona de risco**, com o ponto de encontro
   e a rota de cada endereço pré-calculados — incluindo quem precisa de ajuda para se locomover.
2. **Um canal de entrega no WhatsApp**, onde a pessoa já está, sem exigir download de app.
3. **Um programa de memória**: guia visual, quiz periódico, apoio aos simulados obrigatórios,
   sinalização física com QR Code.
4. **Um painel para a Defesa Civil municipal e para a mineradora**: quem está cadastrado,
   quem confirmou que leu, quem respondeu ao simulado, quais bairros estão descobertos.

## O que o Rota Segura não é

- **Não é sistema de detecção.** Não monitora barragem, não lê sensor, não prevê chuva.
  Quem faz isso é a mineradora, a ANM, o CEMADEN. Entrar nisso é assumir
  responsabilidade técnica e jurídica que o time não tem como sustentar.
- **Não é o alerta oficial.** Não substitui sirene nem cell broadcast. Se alguém
  confiar no Rota Segura em vez da sirene, o projeto piorou a situação. Ver
  [09 · Análise crítica](09-analise-critica.md).
- **Não é rede social.** Grupo de bairro com moderação é mecanismo de confiança e correção
  de dados, não feed.

## A estratégia de duas camadas

A decisão estratégica do projeto é **não escolher** entre o Rota Segura (B2G, barragem) e a
ideia da "inteligência de lugar" (consumo, turista) — e sim **ordená-las**.

### Camada 1 — Rota Segura (núcleo, agora)
Risco de desastre em zona delimitada, com obrigação legal, orçamento identificado e
comprador nomeável: **prefeitura e mineradora**.

Por que começa aqui:
- **Há obrigação legal.** A mineradora é obrigada a ter PAEBM, sirene na ZAS, rotas de fuga
  sinalizadas, pontos de encontro e simulado prático anual com a população. Produto que
  ajuda a cumprir obrigação se vende melhor do que produto que é bom ter.
- **Há dinheiro no lugar certo.** Minas arrecadou cerca de R$ 3,6 bilhões de CFEM em 2025.
  A Fundação Vale aplicou R$ 88,9 milhões em projetos sociais em 43 municípios no mesmo ano.
- **O dado mais caro já existe e é de outro.** Os mapas de inundação, as ZAS, as rotas de
  fuga e os pontos de encontro são produzidos pela mineradora dentro do PAEBM. Não
  precisamos levantá-los — precisamos **operacionalizá-los**.
- **O impacto é verificável.** Dá para medir cobertura de cadastro, taxa de acerto no quiz,
  tempo de deslocamento no simulado. Métrica de impacto fecha edital e fecha contrato.

### Camada 2 — Inteligência de lugar (expansão, depois)
Mesmo motor — *"o que eu preciso saber sobre onde estou?"* — aplicado a qualquer lugar e a
qualquer risco, com clima, fauna e cultura. Público amplo, inclusive turista.

Por que vem depois: não tem obrigação legal, não tem comprador óbvio, concorre com Google
Maps e exige um banco de dados nacional que custa caro para montar. É um bom produto
**em cima de uma base instalada**, não a partir do zero. Detalhado em
[05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md).

### A ponte entre as duas
O que a Camada 1 constrói e a Camada 2 herda:

| Ativo construído na Camada 1 | Como a Camada 2 usa |
|---|---|
| Modelo de dados "ficha de lugar + ficha de risco" | É o mesmo esquema, só muda o tipo de risco |
| Motor de rota a pé até ponto seguro | Vira "rota até abrigo/saída" para qualquer evento |
| Relacionamento com Defesa Civil municipal | Vira canal de dado oficial em escala |
| Conteúdo pedagógico (guia, quiz) | Vira biblioteca de "como agir" por tipo de risco |
| Marca Sinal Verde associada a segurança | Vira credibilidade para o público amplo |
| Base de moradores cadastrados | Vira os primeiros usuários e os validadores locais |

## Princípios de produto

1. **Funciona no celular que a pessoa tem.** WhatsApp primeiro. App nativo é consequência,
   não ponto de partida — e um app que precisa ser baixado antes do desastre é um app que
   não vai estar instalado na hora do desastre.
2. **Uma instrução, não um menu.** Em emergência, a pessoa não navega. Ela recebe uma frase:
   *"Suba a Rua São José até a Praça José Furtado. 8 minutos a pé."*
3. **O dado oficial manda.** A fonte de verdade é o PAEBM e a Defesa Civil. O Rota Segura
   distribui e explica; não inventa rota.
4. **Offline é requisito, não feature.** Energia e rede caem em desastre. A rota tem que
   existir no celular e no papel antes do evento.
5. **Acessibilidade é segurança.** Áudio para quem não lê bem. Letra grande. Linguagem de
   quinta série. Cadastro de quem precisa de ajuda para andar.
6. **Nunca ser o único canal.** Ver [09 · Análise crítica](09-analise-critica.md).

## Objetivo declarado (horizonte de 12 meses)

Definido com o time em dezembro de 2026:

- **Startup / MVP real** — construir e operar em pelo menos uma cidade.
- **Impacto social / parceria pública** — chegar na Defesa Civil e na comunidade de verdade.

A meta de 12 meses, portanto, não é faturamento: é **um piloto real, medido, com carta de
recomendação de uma Defesa Civil municipal na mão**. É isso que destrava edital, contrato
e a segunda cidade.
