# 19 · Decisão de canal — app, WhatsApp ou web

> **Documento criado em 04/12/2026**, provocado pela questão do time: *"essa parte do
> WhatsApp talvez não seja a mais essencial, talvez o foco vai ser mais um app pra celular
> mesmo."*
>
> A questão é legítima e merecia ser testada com dado, não com preferência. Este documento
> testa.

---

## A resposta curta

**Para a camada de desastre: WhatsApp e papel. Não app.** A evidência contra o app não é
teórica — é o PROX, documentada em [18 · PROX](18-prox-analise.md).

**Para a camada de turismo: web com QR Code.** App só se os dados de uso justificarem,
e provavelmente como PWA.

**Em nenhuma das duas o app nativo é o ponto de partida.** Mas o motivo é diferente em
cada uma, e vale entender os dois.

---

## A evidência que decide a camada de desastre

O PROX tem tudo o que um app de alerta poderia querer:

- a Cemig financiando;
- o **IBRAM** inteiro — a associação que representa a indústria da mineração;
- o **Mining Hub**;
- **Vale e Samarco** participando;
- termo de cooperação com o **Gabinete Militar do Governador de MG** e a Defesa Civil estadual;
- reconhecimento de boa prática pelo **Governo Federal**;
- **536 barragens** cadastradas;
- desenvolvimento por uma empresa de tecnologia profissional (Venidera);
- **sete anos** de operação, de 2019 a 2026;
- nota **4,8** na Play Store — ou seja, quem usa, gosta;
- app ativo, atualizado em setembro de 2026.

**Resultado: faixa de 10 mil+ instalações no Android, 376 avaliações. O app para gestores
tem 1 avaliação no iOS.**

Divida 10 mil por 536 barragens. Dá algo entre 20 e 90 instalações por estrutura, para
comunidades que somam centenas de milhares de pessoas.

> **Se o ator mais bem financiado e mais bem conectado do mercado brasileiro levou sete anos
> para chegar a isso, o problema não é execução. É o canal.**

E a razão é conhecida e repetidamente observada em gestão de desastre: **app de emergência é
baixado depois da emergência.** Antes dela, a pessoa não tem motivo, não tem espaço no
celular e não lembra. Depois dela, é tarde.

Some-se a isso o que as avaliações do PROX mostram sobre o atrito de um app com esse
público: cadastro que trava, login que valida eternamente, app pesado no 4G, geolocalização
que aponta outra cidade, dado desatualizado há meses.

**Cada uma dessas é uma pessoa a menos protegida.** E nenhuma delas existe num canal onde a
mensagem simplesmente chega.

### O contraste numérico

| | App (PROX) | WhatsApp |
|---|---|---|
| Precisa instalar | ✅ Sim | ❌ Já está instalado |
| Penetração no Brasil | 10 mil+ em 7 anos | **93,9% dos internautas** |
| Precisa cadastro/login | ✅ Sim | Conversa |
| Funciona em celular fraco | ⚠️ Reclamações de peso | ✅ |
| Consome dados | ⚠️ *"pesado pra abrir no 4G"* | Mínimo |
| Custo por mensagem | — | R$ 0,035 |
| Funciona sem rede | ❌ | Cartão PNG salvo na galeria ✅ |

---

## Mas o time está certo em uma coisa

**"App" e "WhatsApp" não são as duas únicas opções, e eu tratei como se fossem.**

O que o time quer — e é um objetivo legítimo — é um produto que seja **maior do que um bot**:
com dados abrangentes, navegável, que a pessoa possa explorar. Isso é real e o WhatsApp
sozinho não entrega.

A resposta certa não é escolher entre app e WhatsApp. É reconhecer que o produto tem
**três superfícies**, cada uma para um momento:

```
   ANTES                      NO MOMENTO                DEPOIS / EXPLORAR
   ─────                      ──────────                ─────────────────
   Cadastro no WhatsApp   →   Mensagem no WhatsApp  →   Página web da cidade
   Cartaz com QR Code         Cartão PNG offline        Ficha de lugar completa
   Guia impresso              Papel na geladeira        Mapa navegável
                                                         (PWA, se fizer sentido)
```

- **WhatsApp** é o canal de **alcance e de urgência**. Chega a quem nunca baixaria nada.
- **Página web** é a superfície de **profundidade**. É onde mora a ficha de lugar com clima,
  fauna, cultura, risco — o "ser uma coisa maior". Abre por link, abre por QR Code,
  é indexada pelo Google, funciona em qualquer celular, não ocupa espaço.
- **Papel e PNG** são a camada que **sobrevive à queda de energia e de rede**.

**Nenhuma delas exige loja de aplicativo.** E as três juntas são maiores do que o PROX é hoje.

---

## Quando o app nativo passa a fazer sentido

Não é "nunca". É "quando houver motivo que só o app resolve". Os motivos reais são três:

| Motivo | Vale app? | Comentário |
|---|---|---|
| **Notificação push sem custo por mensagem** | 🟡 Talvez | A R$ 0,035 por mensagem utility, o WhatsApp é barato o bastante para a escala do projeto. O push só compensa em volume muito alto |
| **Mapa offline navegável de verdade** | 🟢 Sim | É a melhor justificativa técnica. Mas o cartão PNG resolve 90% da necessidade a 1% do custo |
| **Uso recorrente e planejado (turismo)** | 🟡 Talvez | O turista **de fato** baixa app na fase de planejamento. Diferente do morador. Ver abaixo |

**Para o turismo, a objeção do app é mais fraca** — e é justo reconhecer isso. Quem planeja
uma viagem baixa app. Mas há dois contrapesos:

1. O momento de maior valor do produto **não é o planejamento, é a chegada** — na portaria
   da trilha, na entrada da cachoeira, na praça da cidade. Ali, QR Code vence instalação.
2. Os dados de monetização são implacáveis: dos **39.711 apps de viagem no iOS americano**,
   0,8% faturam mais de US$ 1.000/mês, e a categoria lidera cancelamento por
   *"uso insuficiente"*.

**Conclusão para o turismo: web + QR Code primeiro. Se o uso justificar, PWA** — que é
instalável na tela inicial, funciona offline, e **não depende de loja de aplicativo nem de
aprovação da Apple**. Para este caso de uso específico, PWA entrega quase tudo que um app
nativo entregaria, por uma fração do custo e sem a barreira do download.

---

## O que isso muda no roadmap

| Antes | Agora |
|---|---|
| WhatsApp como canal principal, app adiado para a Fase 5 | **Mantido** — e agora com evidência, não com intuição |
| Página web mencionada apenas como landing page | **Promovida a superfície de produto.** É onde vive a ficha de lugar |
| App nativo como objetivo distante | Substituído por **PWA**, e só se o uso justificar |

**Ação concreta para a Fase 0/1:** a landing page (item 0.9 do [roadmap](14-roadmap.md))
deixa de ser um formulário de interesse e passa a ser **a primeira ficha de lugar
navegável** — Ouro Preto. É a peça que mostra ao time, ao mentor e à prefeitura que o
projeto é "uma coisa maior", sem custar um app.

---

## A pergunta que resolve isso em campo, de graça

No primeiro mutirão em Barão de Cocais, ou em qualquer reunião de bairro, perguntem:

> **"Quem aqui tem o aplicativo PROX instalado no celular?"**

A contagem de mãos levantadas numa sala de 40 moradores de ZAS vale mais do que toda esta
análise. Se for alta, o diagnóstico aqui está errado e vocês precisam repensar. Se for
baixa — o que os números das lojas sugerem fortemente —, vocês têm **a prova primária mais
poderosa possível** para colocar no primeiro slide de qualquer proposta:

> *"Visitamos N moradores da Zona de Autossalvamento. X% tinham o aplicativo oficial
> instalado. 100% tinham WhatsApp."*

Essa frase vende o projeto sozinha. E custa um sábado.
