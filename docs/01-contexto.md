# 01 · Contexto e origem

## O evento

**Hackathon de Mineração · II SIMPEI · Unidade EMBRAPII UFOP** — Mariana/MG, 2026.
Tema: mineração. Duração útil de trabalho do time: aproximadamente 5 horas.

**Equipe Sinal Verde:**

- Laura Miranda Nascimento *(deixou o time após o evento)*
- Leyene Sherly Araujo Silva
- Wander Marcos Fernandes
- Wiliam Pereira Papa

**Mentor que provocou a expansão:** Fábio.

> Nota sobre créditos: Laura participou da criação do que está no acervo. Mesmo tendo saído,
> o material do hackathon deve continuar creditando os quatro nomes. O que vier a ser
> construído depois credita quem construir. Isso é higiene, não formalidade — e evita
> problema se o projeto virar empresa.

## O problema que o time atacou

Em Minas Gerais, comunidades inteiras vivem dentro da **Zona de Autossalvamento (ZAS)** de
barragens de mineração. ZAS, pela definição legal, é o trecho do vale a jusante da barragem
em que **não há tempo para a autoridade chegar**. Quem está lá dentro tem que se salvar sozinho.

A infraestrutura de aviso existe e funciona cada vez melhor:

- sirenes instaladas pelas mineradoras, obrigatórias na ZAS;
- o sistema **Defesa Civil Alerta** (cell broadcast), que faz o celular tocar como sirene
  mesmo no silencioso, sem cadastro e sem crédito, desde novembro de 2024.

Mas o aviso diz **que** há perigo. Não diz **para onde a pessoa deve ir**.

O morador ouve a sirene e precisa, naquele minuto, lembrar de um ponto de encontro que ele
viu numa placa há oito meses. Em Brumadinho, dois dias após o rompimento, o alerta noturno
foi um alto-falante dizendo *"procurem o ponto mais alto da cidade"* — orientação genérica,
para 39 mil pessoas, sem rota.

**A lacuna é a última milha: do alerta genérico até a instrução pessoal.** É nela que o
Rota Segura opera.

## O que foi construído no hackathon

### 1. Comunidade de WhatsApp por cidade
Estrutura: um grupo de **Avisos** (só Defesa Civil, prefeitura e mineradora postam), **grupos
por bairro** com moderador local, e um grupo de **Relatos e dúvidas**. Exemplo modelado:
*Rota Segura – Barão de Cocais*, com 6 grupos.

### 2. Bot de rota personalizada
O morador manda o endereço uma vez. O bot:
1. geocodifica o endereço e verifica se está em ZAS ou ZSS;
2. encontra o ponto de encontro do bairro dele;
3. devolve **a rota dele** — texto, áudio de 30 segundos e link do mapa, com tempo
   estimado a pé subindo.

O cadastro também registra se alguém da casa tem dificuldade de locomoção.
Um quiz mensal confere se a pessoa ainda lembra.

> *"Endereços diferentes, rotas diferentes. Ninguém recebe um mapa genérico."*

### 3. Guia Sinal Verde (6 páginas, formato celular)
Manual visual cobrindo **barragem, deslizamento e enchente**. Conteúdo: como o alerta soa no
celular, os 4 passos (largue tudo → saia já → suba para o alto → fique no ponto de encontro),
sinais de deslizamento iminente, o que não fazer em enchente, mochila de emergência e
telefones (199, 193, 190, 192).
Baseado em orientações da Defesa Civil e na cartilha *"Alerta de desastres em barragens"* (Pinto, 2022).

### 4. Cartaz com QR Code
Para praças, escolas, postos de saúde, pontos de ônibus e perto das placas de rota de fuga.
Aponta a câmera → entra na comunidade da cidade + baixa o manual.

### 5. Mascote Verdinho
Personagem verde com capacete amarelo de minerador. Bordão: *"No perigo, vá para o ALTO!"*

## A provocação do mentor Fábio

Ampliar para além de barragem: o app leria a **localização** e diria quais são as
peculiaridades e os riscos daquele lugar — enchente, deslizamento, rompimento de barragem,
cobras venenosas na região, entre outros — e **como lidar com cada um**, antes que aconteça.

## A extensão da Leyene

> *"A gente tinha falado de riscos como às vezes um local é comum ter cobras etc.
> A gente poderia abranger mais esse banco de dados com informações que vão além do risco,
> como clima, cultura. Por exemplo, Ouro Preto é uma cidade que faz frio pra caramba e às
> vezes um turista não teria essa informação."*

É o salto conceitual mais importante que o projeto deu desde o hackathon: de **sistema de
alerta** para **ficha informativa de um lugar**, em que o risco é um dos blocos.
Tratado em [05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md).

## Acervo

Os originais estão em [`acervo/hackathon-2026/`](../acervo/hackathon-2026/):

| Arquivo | O que é |
|---|---|
| `pitch-rota-segura.pdf` | Deck de 6 slides apresentado no hackathon |
| `guia-sinal-verde.pdf` | Guia de segurança, 6 páginas, formato celular |
| `demo-bot-rota-segura.mp4` | Vídeo de 20s demonstrando o fluxo do bot |
| `cartaz-qrcode.jpg` | Arte do cartaz para instalação na cidade |
| `arte-comparativo-conhecimento.jpg` | Arte "sem conhecimento × com conhecimento de como agir" |

**Este acervo é ativo, não lembrança.** O deck e o guia são material de venda pronto para
prefeitura, mineradora e edital. O guia, em particular, é a peça mais reaproveitável:
funciona impresso, em PDF no WhatsApp e como conteúdo do app.
