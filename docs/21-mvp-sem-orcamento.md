# 21 · MVP sem orçamento

> 📈 **Atualização de 04/12/2026 — o site estático não é só vitrine.** 79% dos brasileiros
> começam o planejamento de viagem pelo Google. Uma ficha de lugar publicada como página
> web pública e bem estruturada é, de graça, **canal de distribuição**, não apenas
> demonstração para mostrar a investidor. A mesma peça serve às duas funções. Ver
> [24 · Camada de dados](24-camada-de-dados.md), seção 2. e sem depender de ninguém

> **Criado em 04/12/2026**, a pedido do time: *"não temos orçamento, temos que montar a
> ideia primeiro, não sabemos de quem vamos ter apoio, precisamos montar o MVP independente
> pra mostrar."*
>
> O pedido está certo e corrige um erro meu. Ver [a correção](#correção-de-um-erro-meu).

---

## Correção de um erro meu

No [14 · Roadmap](14-roadmap.md) eu escrevi: *"Se 0.3 falhar, o projeto não avança — não há
produto sem rota oficial."* Pondo o PAEBM da Defesa Civil como bloqueio da Fase 0.

**Isso está errado para um MVP de demonstração.** É verdade para um sistema em operação real,
onde mandar alguém pela rota errada mata. Não é verdade para uma demonstração.

**Várias mineradoras publicam o PAEBM na internet, abertamente:** Samarco, Anglo American,
Hydro, MRN, Gerdau e Mosaic têm relatórios em PDF públicos, com mapa de inundação, ZAS, ZSS,
rotas de fuga e pontos de encontro. O mapa vem como **figura**, não como arquivo
geoespacial — mas georreferenciar uma imagem de mapa é trabalho de uma tarde no QGIS, que
é gratuito.

**Vocês não precisam da permissão de ninguém para construir a demonstração.**

---

## O requisito que o time nomeou e que eu não tinha escrito

> *"Não sabemos de quem vamos ter apoio."*

Isso é um **requisito de projeto**, não um problema: o MVP precisa ser **agnóstico de
patrocinador**.

| Faça | Não faça |
|---|---|
| Marca **Sinal Verde** em tudo | Logo de prefeitura ou mineradora |
| Funciona para qualquer cidade (dados trocáveis) | Código com "Barão de Cocais" chumbado |
| Dados em arquivos separados do código | Dados embutidos no sistema |
| Demonstração que roda no celular de vocês, offline | Dependência de servidor que pode cair na reunião |

Assim a mesma demonstração serve para a Defesa Civil, a mineradora, o edital, o Mining Hub
e a banca da UFOP — sem retrabalho e sem parecer que já tem dono.

---

## O custo real: zero

| Item | Serviço | Custo |
|---|---|---|
| Hospedagem do site | **GitHub Pages** | **R$ 0**, para sempre, sem pausar |
| Mapa | **Leaflet + OpenStreetMap** | R$ 0 |
| Cálculo "ponto dentro do polígono" | **Turf.js**, no navegador | R$ 0 |
| Dados de zona e rota | GeoJSON em arquivo | R$ 0 |
| Georreferenciar o mapa do PAEBM | **QGIS** | R$ 0 |
| Clima | **INMET**, normais 1991–2020 | R$ 0 |
| Cartão de rota em PNG | Canvas, no navegador | R$ 0 |
| Demonstração do bot | Vídeo que vocês já têm + simulação na página | R$ 0 |
| Coleta de respostas | Google Forms | R$ 0 |
| Domínio | `sinalverde.github.io` | **R$ 0** *(um `.com.br` custa ~R$ 40/ano, opcional)* |

**Total: R$ 0,00.**

> **Decisão técnica que viabiliza isso: o MVP não tem backend.** É um site estático com
> arquivos GeoJSON e cálculo no navegador. Sem servidor, sem banco, sem conta paga, nada que
> possa estar fora do ar na hora da reunião, nada que expire.
>
> Isso contraria o [15 · Arquitetura](15-arquitetura.md), que propõe PostGIS e API — e está
> certo para operação real, com milhares de cadastrados. **Para a demonstração, é excesso.**
> Guardem o PostGIS para quando houver primeiro contrato.

---

## O que construir, em ordem

### Peça 1 · O demonstrador de rota ⭐ *a peça central*
Uma página. Mapa de uma cidade real. A pessoa digita o endereço ou toca no mapa e recebe:

- em qual zona está — **ZAS, ZSS ou fora de área**;
- o ponto de encontro dela, com nome real;
- a rota, desenhada no mapa, subindo;
- tempo estimado a pé;
- as duas proibições: *não volte para casa, não vá olhar o rio*;
- o botão **"salvar meu cartão"**.

**É isto que convence em 30 segundos.** Quem vê entende o produto inteiro sem explicação.

**Esforço:** 2 a 3 fins de semana com ajuda de IA.

### Peça 2 · O cartão de rota em PNG
Imagem gerada na hora, salvável e imprimível: ponto de encontro, rua, mini-mapa, tempo,
telefones de emergência.

**Por que vem cedo:** é a peça que demonstra o diferencial frente ao PROX — **funciona com o
celular sem rede e sem bateria para navegar.** E numa reunião, você mostra o papel na mão.

**Esforço:** 1 fim de semana.

### Peça 3 · A conversa do bot, simulada
**Não construam integração real com o WhatsApp agora.** Vocês já têm o vídeo de 20 segundos
da demonstração — ele é suficiente e é bom.

Na página, uma simulação visual da conversa que roda sozinha, no estilo do vídeo.

> Se quiserem o WhatsApp de verdade depois: a Meta dá um **número de teste gratuito** ao
> criar um app de desenvolvedor, sem exigir meio de pagamento. A limitação é que ele só
> envia para **até 5 números verificados** e usa um número americano. **Para demonstrar numa
> reunião, 5 números bastam** — o de cada um de vocês e o do interlocutor. Para operação
> real é que entra verificação de negócio.

**Esforço:** 1 fim de semana (simulação) ou 2 a 3 (WhatsApp de teste real).

### Peça 4 · A ficha de lugar de Ouro Preto
Outra aba do mesmo site. Clima mês a mês com dado do INMET, risco, socorro, o que levar.

**Por que importa:** é a peça que mostra que o projeto é *"uma coisa maior"*, e que não
depende de barragem nem de permissão de ninguém.

**Esforço:** 1 a 2 fins de semana.

### Peça 5 · As três perguntas embutidas
No fim do fluxo, três perguntas:

1. *Você já sabia qual era o seu ponto de encontro?*
2. *Você tem o aplicativo PROX instalado?*
3. *Alguém na sua casa precisa de ajuda para andar?*

**Esforço:** algumas horas.

> **Aqui está a reconciliação com o que discutimos antes.** Vocês têm razão: pesquisa de
> campo separada, com orçamento zero e sem acesso institucional, é peso demais agora.
> **Mas as perguntas não precisam de pesquisa separada — elas moram dentro do produto.**
>
> Cada pessoa que testar a demonstração responde. Quando vocês mostrarem para 20 pessoas
> numa reunião da UFOP, para a turma, para a família em Barão de Cocais, o dado se acumula
> sozinho. Em três meses vocês têm uma amostra sem nunca ter feito "uma pesquisa".
>
> **Custo: zero. Esforço adicional: zero. E é o número que abre todas as portas.**

---

## Qual cidade usar na demonstração

Em ordem de preferência:

1. **Uma cidade cujo PAEBM esteja publicado.** Samarco, Anglo American, Hydro, MRN, Gerdau e
   Mosaic publicam. Procurem "PAEBM" + nome da empresa. Dado real, zero permissão.
2. **Barão de Cocais com os pontos do plano de 2019** — já estão no deck de vocês, e a
   cidade já está modelada. **Marcar explicitamente como ilustrativo**, como o deck faz.
3. **Ouro Preto, pela ficha de lugar** — sem barragem, sem PAEBM, sem dependência nenhuma.

### ⚠️ Regra de segurança inegociável

Toda tela da demonstração, sem exceção, carrega:

> **DEMONSTRAÇÃO — rotas ilustrativas, não validadas pela Defesa Civil.
> Em emergência real, siga a sirene e as placas oficiais.**

Isso não é formalidade jurídica. Se alguém usar a demonstração como rota de verdade e se
machucar, o projeto acaba — e com razão. O aviso sai só quando a Defesa Civil validar,
e aí deixa de ser demonstração.

---

## Cronograma realista

| Quando | Entrega |
|---|---|
| **Dez/2026 – Jan/2027** | Recrutar o integrante técnico · georreferenciar o mapa do PAEBM público no QGIS · gerar os GeoJSON |
| **Fev – Mar/2027** | Peça 1 no ar, no GitHub Pages |
| **Abr/2027** | Peças 2 e 3 · demonstração completa em 2 minutos |
| **Mai/2027** | Peça 4 (Ouro Preto) · Peça 5 (perguntas) |
| **Jun/2027** | Mostrar: Defesa Civil, Mining Hub, mentor Fábio, UFOP, editais |

**Cerca de 6 meses de fins de semana, com R$ 0.** E ao fim disso vocês têm algo que ninguém
pode dizer que é só ideia.

---

## O que muda na estratégia

O [20 · Caminhos](20-caminhos.md) recomendava diagnóstico de campo antes de tudo. **Com a
restrição real de orçamento e acesso, a ordem correta é outra:**

```
ANTES (o que eu propus)          AGORA (com a restrição do time)
─────────────────────────        ───────────────────────────────
0 · Diagnóstico de campo    →    1 · MVP demonstrável (R$ 0, sem permissão)
B · E-mail Mining Hub            2 · Perguntas embutidas coletam o dado sozinhas
A/C · decidir em 6 meses         3 · E-mail Mining Hub COM a demonstração pronta
                                 4 · Extensão UFOP com algo concreto na mão
                                 5 · Decidir A/C/D com demonstração e dado
```

**Por que esta ordem é melhor, e não só mais confortável:**
- demonstração pronta transforma todas as conversas — ninguém marca reunião para ver slide,
  mas marca para ver algo funcionando;
- um e-mail para o Mining Hub **com link de demonstração** tem outra taxa de resposta;
- o dado se coleta sozinho, sem virar um projeto à parte;
- não depende de ninguém dizer "sim" primeiro.

**O que se perde:** a linha de base limpa, medida antes de qualquer intervenção. É uma perda
real, de rigor metodológico. **Mas um time sem orçamento que espera a pesquisa perfeita não
constrói nada** — e uma amostra imperfeita coletada pelo produto vale infinitamente mais do
que uma pesquisa rigorosa que nunca aconteceu.
