# 46 · Bluesky / Jetstream: o teste, o não, e o que ficou

**Link guardado:** <https://bsky.network/docs/jetstream/>
**Testado em:** 30/12/2026 · **Veredito:** não entra como fonte
**Código que ficou:** `dados/websocket_min.py`, `dados/escuta_bluesky.py`

---

## O que o Jetstream é

A API de rede social mais aberta que existe hoje. Entrega o AT
Protocol inteiro — todo post público do Bluesky — como JSON por um
WebSocket, **sem chave, sem cadastro, sem cota**. Filtra por coleção
e por conta. É open source e barato de hospedar.

Tecnicamente, funciona de primeira. A pergunta nunca foi essa.

## A pergunta certa: o que passa por ali serve?

90 segundos do firehose inteiro, sem filtro de assunto:

| | posts | % | por hora |
|---|---:|---:|---:|
| tudo | 4.394 | 100,00% | 175.709 |
| em português | 534 | 12,15% | 21.354 |
| citam um risco | 3 | 0,07% | 120 |
| citam um lugar do banco | 5 | 0,11% | 200 |
| **lugar + risco juntos** | **0** | **0,00%** | **0** |

Os cinco "lugares" eram todos *paris*, e nenhum falava de viagem.

**Vinte e um mil posts em português por hora, e zero sobre o que o app
responde.** Não é pouco dado: é dado do assunto errado.

## As três portas, todas fechadas

| porta | resultado |
|---|---|
| firehose ao vivo | funciona, densidade zero |
| busca no acervo | **403** sem login — quem fecha é o Bluesky, não o proxy daqui (`getProfile` e `searchActors` dão 200) |
| conta oficial | as que importam não existem |

Sobre a terceira, que seria a legítima — feed de órgão é Nível 2, não
boato:

```
inmet.bsky.social               3 posts, o último de 03/09/2024
defesacivilsp.bsky.social      11 posts
defesacivilbra.bsky.social  3.653 posts, ativa até 27/10/2026
Defesa Civil de MG             não existe
Prefeitura de Ouro Preto       não existe
```

O INMET abriu a conta e abandonou em três dias. A única viva é a
Defesa Civil Nacional, e o conteúdo é institucional — convite para
live, prazo de formulário, divulgação de painel. **Não é alerta
operacional por município.**

Isso não é defeito do Jetstream. É tamanho de rede: o Bluesky não é
onde o brasileiro fala de Ouro Preto.

## O que o teste deixou

### 1. WebSocket em stdlib pura

`dados/websocket_min.py` — CONNECT no proxy, TLS, handshake RFC 6455 e
leitura de quadros, sem instalar nada. O repositório inteiro é stdlib
e roda com `python3 -I`. Se amanhã uma fonte oficial publicar por
WebSocket, já está resolvido.

### 2. A prova de que o contrato da escuta aguenta fonte hostil

Post de rede social é a fonte mais perigosa que este projeto pode
tocar: **um feed sobre segurança de bairro é um mapa de crime
construído por boato**, e o `docs/33` proíbe isso desde o primeiro
dia. Então em `escuta_bluesky.py` a lista `_PROIBIDAS` do `docs/42`
H.2 ganhou quatro nomes que ela não precisava ter no autocomplete:

```python
_PROIBIDAS = {"numero", "unidade", "nivel", "validada_por", "licenca",
              "did", "handle", "autor", "texto", "uri", "cid"}
```

O autor e o texto não são guardados **nunca** — nem em memória além
do laço que os lê. Sai contagem e termo. Mais nada.

### 3. O achado que valeu a viagem

Num post da Defesa Civil Nacional:

> *"Alertas oficiais: SMS: CEP para **40199** · WhatsApp: "Olá" para
> **(61) 2034-4611** · Emergência: **193** e **199**"*

O app **não pode** mandar alerta próprio (`docs/41`). Mas pode
**ensinar a pessoa a assinar o alerta oficial** — mesma utilidade,
nenhum dos riscos, e coerente com tudo que o projeto já faz: apontar
para o oficial em vez de competir com ele.

O post foi tratado como **pauta**, não como afirmação, e conferido na
fonte. O [Ministério das Comunicações](https://www.gov.br/mcom/pt-br/noticias/noticias_alt/2026/julho/como-receber-alertas-da-defesa-civil-sobre-situacoes-de-emergencia-no-celular)
e o [Ministério da Integração](https://www.gov.br/mdr/pt-br/assuntos/protecao-e-defesa-civil/alertas-de-desastres)
confirmam: o 40199 é gratuito, aceita vários CEPs, e responde aos
comandos `CONSULTAR`, `SAIR` e `AJUDA`. Há também Telegram. E o **Cell
Broadcast**, que nem cadastro exige: em alerta severo a mensagem toma
a tela mesmo com o aparelho no silencioso, por 4G ou 5G, para quem
está na área.

**Post → pauta → fonte oficial → afirmação.** O ciclo que o `docs/42`
desenhou, rodando de ponta a ponta pela primeira vez — e a fonte que
deu a pista foi justamente a que o veredito reprova.

## Como rodar de novo

```
python3 -I dados/escuta_bluesky.py 60
```
