# 20 · Os caminhos possíveis

> Síntese de decisão, escrita em 04/12/2026 depois da análise do PROX.
> **Revisada em 06/12/2026** — ver o bloco abaixo.
> Documento para o time ler junto e escolher. Não é recomendação única — são opções reais,
> com o preço de cada uma.

---

> ## ⚠️ Revisão de 06/12/2026 — a ordem mudou de verdade
>
> O Wander levantou, na reunião: *"como nosso negócio é turismo e segurança, acho que a
> prefeitura com certeza se interessaria."*
>
> **O argumento está certo, e é mais forte do que parece.** O motivo:
>
> **Todo outro comprador compra metade do produto.**
>
> | Comprador | Compra turismo? | Compra segurança? |
> |---|---|---|
> | Mineradora | ❌ Não | ✅ Sim, e paga caro |
> | Fundo/Secretaria de Turismo | ✅ Sim | 🟡 A contragosto — risco atrapalha a vitrine |
> | **Prefeitura (gabinete)** | ✅ Sim | ✅ Sim |
>
> A prefeitura é **o único comprador em que as duas metades do produto caem no mesmo dono de
> orçamento.** Ela tem Secretaria de Turismo *e* Defesa Civil municipal, e é legalmente
> responsável pelas duas coisas: a Lei 12.608/2012 põe a proteção civil no município, e a
> Lei 11.771/2008 põe o turismo também.
>
> E o mecanismo é melhor do que "ela se interessa". É: **o turismo paga a segurança.**
> Prefeito nenhum compra software de alerta de risco — isso é despesa. Prefeito compra
> *"a cidade cuida de quem visita"* — isso é ativo de turismo. A camada de Defesa Civil
> entra junto, no mesmo contrato, porque é o mesmo motor.
>
> **Consequência:** o Caminho C (multirrisco municipal) e o Caminho D (turismo) **eram o
> mesmo caminho vendido por duas portas erradas.** Foram fundidos no novo
> **Caminho D′**, que passa a ser o primeiro contrato pago provável. O Caminho A
> (mineradora) continua sendo o maior ticket, mas passa a ser o **segundo** contrato,
> não o primeiro.

---

## O reenquadramento que organiza tudo

Depois do PROX, a conclusão mais útil não é sobre concorrência. É sobre **o que o produto
realmente é.**

O PROX tem Cemig, IBRAM, Vale, Samarco, governo de MG, sete anos e uma empresa de tecnologia
competente. Chegou a 10 mil+ instalações para 536 barragens. **Software de alerta, sozinho,
não resolve este problema** — e isso já foi provado por quem tinha todo o dinheiro para
provar o contrário.

O que ninguém tem é a resposta à pergunta que a norma faz:

> **"Prove que a população da ZAS sabe o que fazer."**

A Resolução ANM 95/2022 exige simulado prático com a população, exige revisão do PAEBM
quando o simulado indicar, e prevê sistemas complementares quando se comprova ineficiência.
Hoje isso se "prova" com lista de presença.

**O produto não é o bot. É a evidência de preparo.** O software existe para que três pessoas
consigam produzir essa evidência para uma cidade inteira.

E — pela definição de [25 · Definição](25-definicao.md) — o produto também é a outra metade:
**fazer o aviso de risco chegar a quem não o procurou.** As duas metades rodam no mesmo
banco. É isso que faz a prefeitura ser o comprador natural.

---

## Caminho 0 · O diagnóstico — vender antes de construir

**O que é:** um levantamento de campo, feito por vocês, numa comunidade da ZAS.
*"Raio-X do preparo da Zona de Autossalvamento."*

Questionário curto, 100 a 200 moradores, respondendo:
- Você sabe qual é o seu ponto de encontro? *(e aí: acerta ou não acerta)*
- Por onde você sairia? Já percorreu esse caminho?
- Tem o aplicativo PROX instalado?
- Tem WhatsApp?
- Alguém na casa precisa de ajuda para andar?
- Já participou de simulado?

**Por que isto vem antes de tudo:**

| | |
|---|---|
| **Não exige uma linha de código** | É trabalho de ADM: pesquisa, campo, análise. Está no domínio de vocês |
| **É vendável sozinho** | Mineradora precisa avaliar eficácia de simulado; prefeitura precisa saber quem está exposto |
| **Gera a linha de base** | Sem ela, nenhum resultado futuro é demonstrável |
| **Abre a porta da Defesa Civil** | Chegar oferecendo dado é diferente de chegar pedindo PAEBM |
| **É a prova do problema** | *"X% dos moradores da ZAS não sabem o ponto de encontro"* é o primeiro slide de tudo |
| **Testa a hipótese do PROX** | Se a penetração for alta, o diagnóstico de vocês muda — e melhor descobrir agora |
| **Vira TCC e artigo** | Mesmo que o negócio não ande |

**Custo:** alguns sábados e transporte. **Risco:** praticamente zero.
**Ticket possível:** R$ 5.000 a 20.000 se contratado por mineradora ou prefeitura;
R$ 0 se for extensão universitária — e ainda assim vale.

> Este é o único item desta lista que **não tem contra-argumento**. Faça-se ele primeiro,
> independentemente de qual dos caminhos abaixo o time escolher.

**Versão turismo do mesmo diagnóstico** *(nova, 06/12)*: a mesma pesquisa aplicada a
visitantes — *"o que você sabia sobre esta cidade antes de vir?"*, *"alguém te avisou de
ladeira / frio / deslizamento?"*. Custa os mesmos sábados, roda na porta de casa, e é o
primeiro slide da conversa com a prefeitura. As secretarias de Cultura e Turismo de Ouro
Preto já fizeram um levantamento de perfil de visitante em 2024 — ou seja, **existe
precedente e existe interesse declarado nesse tipo de dado.**

---

## Caminho D′ · Prefeitura: o turismo paga, a segurança entrega
**O novo primeiro contrato. Ticket médio, ciclo médio, comprador que quer o produto inteiro.**
*(fusão dos antigos Caminhos C e D)*

Vender à prefeitura **um contrato, duas entregas**:

1. **Ficha pública do lugar** — a página que o visitante encontra quando pesquisa a cidade,
   com clima, ladeira, cultura **e risco**, em frases, não em números.
   É o que já está rodando em [`/site/`](../site/).
2. **Camada Defesa Civil** — setorização do SGB/CPRM já existente, cadastro de quem precisa
   de ajuda para sair, canal de WhatsApp, simulado com check-in.

A primeira entrega é o que o prefeito mostra. A segunda é o que protege a cidade.
**Mesmo banco de dados, mesma equipe, mesmo contrato.**

| | |
|---|---|
| **Quem paga** | Gabinete / Secretaria de Turismo / COMTUR — com a Defesa Civil como co-demandante interna |
| **Ticket** | R$ 24–90 mil/ano (soma dos dois antigos caminhos, porque é um contrato só) |
| **Por que é o primeiro** | É o único comprador que quer as duas metades. Não precisa esconder o risco para vender o turismo, nem esconder o turismo para vender o risco |
| **Por que ganha do Destinos Inteligentes** | Destinos Inteligentes está em 80+ cidades e **não faz risco**. Risco é exatamente o que o município é obrigado por lei a gerenciar e não tem como mostrar |
| **Por que ganha do PROX** | O PROX é centrado em barragem, entra por mineradora, e não serve ao visitante |
| **Caminho de compra** | CPSI (LC 182/2021, teto R$ 1,6 mi) para contrato de inovação; ou **dispensa de licitação** (Lei 14.133/2021, art. 75, II) se o valor couber no teto vigente — ⚠️ o teto é atualizado por decreto todo ano, **conferir o valor de 2027 antes de precificar** |
| **O que trava** | Caixa municipal apertado; pagamento atrasado é regra, não exceção; ciclo de 4 a 12 meses |
| **O que mata** | **Eleição municipal de 2028.** Contrato assinado em 2027 pode morrer em janeiro de 2029 com gestão nova. E 2028 é ano eleitoral — a legislação restringe contratação nova |
| **Janela real** | **2027.** Segundo ano de mandato é o melhor ano para vender a prefeitura: orçamento já é da gestão atual e ainda não há restrição eleitoral. A janela é estreita e é a que vem |
| **Chance realista** | 🟢 Alta de conseguir a conversa · 🟡 Média-alta de virar contrato |

### A objeção que vai aparecer, e a resposta

> *"Vocês querem publicar que minha cidade é perigosa?"*

É a objeção central e tem resposta de uma linha:

**As placas de tubarão de Boa Viagem continuam lá.** Recife não tirou. Publicar o risco é a
postura de cidade que cuida — esconder é a postura que vira processo. Turista que leu o aviso
e foi é turista informado. Turista que se machucou sem nunca ter sido avisado é matéria de
jornal sobre negligência do município.

E o enquadramento que fecha: **a cidade que avisa primeiro parece competente, não perigosa.**

### O argumento específico de Ouro Preto *(06/12/2026)*

A arrecadação de CFEM de Ouro Preto é relevante — a ANM distribuiu **R$ 10.237.678,29** ao
município em um único relatório mensal (agosto/2025) — mas o prefeito atribuiu publicamente
a crise financeira do município à **paralisação da Mina de Fábrica, da Vale.**

Isso corta dos dois lados, e é honesto dizer os dois:

- 🔴 **Contra:** a cidade está com caixa apertado. Contrato novo é difícil.
- 🟢 **A favor:** é exatamente a cidade onde a receita de mineração está caindo e **o turismo
  é o que sobra.** O argumento de venda não é "compre software"; é *"sua CFEM está caindo e
  seu ativo é o turismo — e ele hoje não tem camada de segurança nenhuma."*

---

## Caminho A · Conformidade de simulado para mineradora
**Maior ticket. Passou a ser o SEGUNDO contrato, não o primeiro.**

Vender à mineradora o pacote que a Resolução ANM 95/2022 exige e que ela hoje entrega mal:
cadastro georreferenciado da ZAS, rota individual entregue e confirmada, convocação e
check-in de simulado, relatório de eficácia, e o canal de WhatsApp como sistema complementar.

| | |
|---|---|
| **Quem paga** | Vale, Anglo, CSN, Gerdau, Samarco — área de barragens ou relacionamento com comunidade |
| **Ticket** | R$ 40–90 mil de implantação, R$ 36–120 mil/ano, R$ 15–30 mil por simulado |
| **Por que ganha do PROX** | O PROX não tem operação de campo, não mede memória e não produz evidência de simulado. A própria Cemig diz que ele não substitui o PAEBM |
| **O que trava** | Procurement lento, homologação de fornecedor, exige CNPJ, seguro e LGPD formalizada — **o time não tem nenhum dos três hoje** |
| **O que mata** | *"Já temos o PROX e é de graça"* — respondido com o diagnóstico do Caminho 0 |
| **Por que virou o segundo** *(06/12)* | Um contrato de prefeitura é **referência** para a venda à mineradora. *"A prefeitura de Ouro Preto usa"* abre a porta da Vale muito melhor que um e-mail frio. O inverso não é verdade |
| **Chance realista** | 🟡 Média — alto valor, mas 12 a 18 meses até assinar |

---

## Caminho B · Parceria em vez de concorrência
**O mais rápido, o mais barato de testar, e o menos explorado.**

Procurar **Mining Hub, Venidera ou IBRAM** e se posicionar como a última milha que falta ao
PROX: o canal sem download e a operação de campo.

| | |
|---|---|
| **Custo de descobrir** | Um e-mail e uma reunião |
| **Ganho** | Credibilidade, acesso à indústria inteira, possível contrato ou piloto conjunto |
| **O Mining Hub existe para isso** | É hub de inovação aberta em mineração; recebe projeto externo por definição |
| **Risco** | Virar funcionalidade de outro produto e perder autonomia. Eles podem só copiar a ideia |
| **Mitigação** | Ir com o diagnóstico na mão, não com a ideia. Dado é mais difícil de copiar do que conceito |
| **Chance realista** | 🟢 Alta de conseguir conversa · 🟡 Média de virar algo |

> **Faça este caminho em paralelo a qualquer outro.** O custo é um e-mail e a informação
> que volta — mesmo num "não" — vale meses de especulação.

---

## Caminho C · Multirrisco municipal puro
**🔀 Absorvido pelo Caminho D′ em 06/12/2026. Fica como expansão, não como caminho.**

Era: atacar os **3 em cada 10 municípios sem plano de contingência** vendendo risco.

**Por que saiu da lista:** vender "risco" sozinho a uma prefeitura é vender despesa. Mesmo
comprador, mesma setorização do SGB/CPRM, mesmo ticket — mas pela porta errada. Pela porta
do turismo, é ativo.

**Onde volta a existir:** depois do primeiro contrato, para as **cidades sem turismo** —
município de 8 mil habitantes com setor de risco e sem vocação turística. Aí o produto é só
a camada Defesa Civil, e o argumento de venda é a conformidade com a Lei 12.608/2012.
É o caminho de escala. Não é o caminho de começo.

---

## Caminho E · Acadêmico e de impacto, sem empresa
**O piso. E um piso respeitável — que agora também é a porta de entrada do D′.**

Projeto de extensão da UFOP + TCC + artigo + uma cidade atendida de verdade, sem CNPJ,
sem contrato, sem concorrer com ninguém.

| | |
|---|---|
| **Custo** | Baixo. Bolsa de extensão e IC cobrem |
| **Entrega** | Impacto real numa comunidade, produção acadêmica, currículo, carta da Defesa Civil |
| **O que não entrega** | Renda |
| **Novo papel** *(06/12)* | **A extensão é como se entra na prefeitura sem vender nada.** Projeto de extensão da UFOP em Ouro Preto faz a prefeitura ver o produto funcionando antes de ser cobrada por ele. Quando a conversa de contrato chegar, não é um fornecedor desconhecido — é o projeto que já está lá |
| **Chance realista** | 🟢 Alta |

> **Este caminho não é o prêmio de consolação.** Dos cenários em
> [09 · Análise crítica](09-analise-critica.md), ele é o desfecho mais provável (~50%), e
> entrega impacto real. O erro seria cair nele sem ter escolhido — e descobrir só no fim.

---

## Comparação (revisada 06/12/2026)

| | Ticket | Velocidade | Risco | Compra o produto inteiro? | Compete com |
|---|---|---|---|---|---|
| **0 · Diagnóstico** | R$ 5–20 mil | ⚡ Semanas | 🟢 Mínimo | — | Ninguém |
| **D′ · Prefeitura** | R$ 24–90 mil/ano | 🏃 4–12 meses | 🟠 Médio *(eleição 2028)* | ✅ **Sim, só ela** | Destinos Inteligentes (metade) |
| **B · Parceria** | ? | ⚡ Semanas p/ testar | 🟢 Baixo | — | — |
| **E · Acadêmico** | R$ 0 | 🏃 Meses | 🟢 Baixo | ✅ Sim, sem pagar | Ninguém |
| **A · Mineradora** | R$ 40–120 mil/ano | 🐢 12–18 meses | 🟠 Médio | ❌ Só segurança | PROX (de lado) |
| **C · Multirrisco puro** | R$ 18–72 mil/ano | 🐢 6–18 meses | 🟠 Médio | ❌ Só segurança | Pouca gente |

---

## A recomendação (revisada)

```
AGORA              MVP demonstrável — JÁ ESTÁ NO AR
(dez – mar)        E · Abrir extensão na UFOP, em OURO PRETO
                   0 · Diagnóstico, versão visitante + versão morador
                            │
                            ▼
COM A DEMO         D′ · Conversa com a prefeitura de Ouro Preto
E O DADO                (Turismo + Defesa Civil na MESMA reunião)
(mar – ago/27)     B · E-mail para Mining Hub / IBRAM em paralelo
                            │
                            ▼
JANELA             D′ · Fechar contrato municipal em 2027
(2027)                  └── CPSI ou dispensa, conferir teto vigente
                   ⚠️ 2028 é ano eleitoral. Depois dele, recomeça
                            │
                            ▼
SEGUNDO            A · Mineradora, usando a prefeitura como referência
CONTRATO           C · Expansão para municípios sem turismo
(2028 +)
```

**O que mudou em relação à versão de 04/12:** antes, turismo era "vitrine de fim de semana"
e mineradora era "o núcleo". Invertido. O turismo não é a vitrine — **é a porta de entrada
do único comprador que quer o produto completo**, e é o que financia a camada que salva vida.

**O que não mudou:** o MVP vem antes de tudo (já veio), a extensão garante o piso, e o
e-mail para o Mining Hub custa um e-mail.

---

## 🔁 A pergunta de cidade-piloto que isso abre

**Barão de Cocais foi escolhida quando a tese era barragem primeiro.** A tese mudou
(ver [25 · Definição](25-definicao.md)). Com a tese nova, Ouro Preto ganha:

| | Ouro Preto | Barão de Cocais |
|---|---|---|
| Custo de deslocamento | **R$ 0 — o time mora e estuda lá** | ~2h de viagem, cada visita |
| É cidade de turismo | ✅ Sim, e vive disso | ❌ Não |
| Risco geológico mapeado | ✅ **Mais áreas de risco mapeadas do Brasil** (SGB 2016: ~313 áreas · PMRR 2023: 184 setores) | 🟡 Barragem, não encosta |
| Recebe CFEM | ✅ Sim (R$ 10,2 mi em um relatório mensal da ANM) | ✅ Sim |
| Universidade | ✅ UFOP na cidade | ❌ |
| Ficha pública | ✅ **Já existe e está no ar** | ❌ |
| Caso de barragem claro | 🟡 Barragens ativas | ✅ **Sul Superior, nível 2, ZAS evacuada** |
| Relação com a comunidade | Nova | Desgastada por anos de litígio |

**Proposta:** Ouro Preto passa a ser **a cidade-piloto**; Barão de Cocais fica como
**o caso de barragem do Caminho A**, para quando a conversa com mineradora chegar.
Não se perde nada — o material de Barão de Cocais em
[16 · Plano de piloto](16-plano-piloto.md) continua sendo o melhor caso de emergência
de barragem que o time tem documentado.

**Isso é decisão de time, não minha.** Está aqui para ser decidida na reunião.

---

## A única coisa que não é caminho

Construir um aplicativo de alerta de risco e esperar que as pessoas baixem.

Isso já foi feito, com Cemig, IBRAM, Vale, Samarco e o governo de Minas atrás, por sete
anos. Deu 10 mil downloads.

---

## Fontes novas desta revisão

- ANM — Relatório de distribuição da CFEM, emitido em 09/09/2025 (arrecadação de ago/2025):
  Ouro Preto, R$ 10.237.678,29 · 2,496% do total daquele relatório.
  [gov.br/anm](https://www.gov.br/anm/pt-br/itens/arquivos/relatorio-de-distribuicao-produtores-arrec-set09)
- Itatiaia — *"Arrecadação de Ouro Preto cresce 9,4%, mas prefeito atribui crise à
  paralisação de mina"*.
  [itatiaia.com.br](https://www.itatiaia.com.br/ouropreto/arrecadacao-de-ouro-preto-cresce-94-mas-prefeito-atribui-crise-a-paralisacao-de-mina/)
- Itatiaia — *"Pesquisa traça perfil dos turistas que visitaram Ouro Preto em 2024"*
  (levantamento das secretarias municipais de Cultura e Turismo).
  [itatiaia.com.br](https://www.itatiaia.com.br/ouropreto/pesquisa-traca-perfil-dos-turistas-que-visitaram-ouro-preto-em-2024/)
- Itatiaia — *"Ouro Preto celebra o Dia Mundial do Turismo com números positivos e novos
  desafios"* (~6 mil pessoas diretamente ligadas ao turismo).
  [itatiaia.com.br](https://www.itatiaia.com.br/ouropreto/ouro-preto-celebra-o-dia-mundial-do-turismo-com-numeros-positivos-e-novos-desafios/)
- MTur — *Relatório individual por destino turístico: Ouro Preto* (2015).
  [gov.br/turismo](https://www.gov.br/turismo/pt-br/centrais-de-conteudo-/publicacoes/estudos-de-competitividade/estudos-de-competitividade/relatorio-individual-por-destino-turistico-2015/ouropreto_ra_2015.pdf)

### ⚠️ O que eu NÃO consegui confirmar

| Dado | Situação |
|---|---|
| **Visitantes/ano em Ouro Preto** | 🔴 Fontes dizem 300 mil, 500 mil, 700 mil, 1,3 mi e 1,5 mi. **Nenhuma é oficial.** Não usar número de visitante em apresentação até achar fonte primária |
| **Orçamento da Secretaria de Turismo de OP** | 🔴 Não encontrado em busca web. Está no Portal da Transparência do município — precisa olhar lá |
| **CFEM anual total de Ouro Preto** | 🟡 Só achei um mês (ago/2025) e um valor de ano indefinido (R$ 62,6 mi, 14º de MG). Fonte certa: painel de dados abertos da ANM |
| **Teto da dispensa de licitação (art. 75, II) vigente** | 🔴 Atualizado por decreto anualmente. **Conferir antes de precificar qualquer proposta** |
