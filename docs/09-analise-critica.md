# 09 · Análise crítica

> A pergunta foi: *"analise a ideia do app e se faz sentido, tem propósito, quem usaria."*
> Este documento responde isso sem diplomacia. O resto da documentação argumenta a favor do
> projeto; aqui o papel é tentar derrubá-lo.

---

## Veredito em um parágrafo

**O Rota Segura faz sentido e tem propósito real.** O problema existe, é documentado, tem
obrigação legal associada, tem orçamento identificável e não tem solução dominante no Brasil.
A escolha do WhatsApp como canal é acertada e é a decisão mais inteligente do projeto.
**Mas o projeto não é um produto de software — é uma operação de campo com software junto.**
O maior risco não é técnico nem de mercado: é o time subestimar o trabalho humano de
cadastrar, treinar e manter a confiança de uma comunidade, e construir um bot bonito que
ninguém usa. A viabilidade depende quase inteiramente de conseguir **uma** cidade funcionando
de verdade, com números medidos. Tudo o mais é consequência disso.

---

## O que está genuinamente forte

**1. O problema é real, específico e verificável.**
Não é um problema inventado para justificar um app. A definição legal de ZAS — *"não há tempo
suficiente para intervenção da autoridade"* — é uma confissão normativa de que a pessoa está
sozinha. E em Brumadinho, o aviso noturno foi um alto-falante dizendo "procurem o ponto mais
alto da cidade".

**2. A escolha de canal é a decisão certa.**
93,9% dos internautas brasileiros usam WhatsApp. App de desastre tem um defeito fatal: é
baixado **depois** do desastre. Ao eliminar o download, o projeto elimina a maior causa de
morte de produtos desse tipo. Muita gente boa erra isso; o time acertou de primeira.

**3. O custo marginal é absurdamente baixo.**
Mensagem *utility* no WhatsApp custa R$ 0,0350, com desconto por volume. Atender 10 mil
pessoas com 4 mensagens por mês custa cerca de **R$ 1.400/mês**. Isso muda a natureza do
negócio: dá para rodar um piloto inteiro com dinheiro de bolso.

**4. O encaixe regulatório é limpo.**
Não depende de mudança de lei nem de convencer ninguém de que o problema existe. A Resolução
ANM 95/2022 já exige sistema de alerta, rota sinalizada, ponto de encontro e simulado com a
população — e prevê sistemas complementares quando o simulado mostra ineficiência.

**5. O time está no lugar certo.** UFOP, Mariana, Quadrilátero Ferrífero. Proximidade física
do problema e acesso institucional via universidade valem mais do que parecem.

**6. O material do hackathon é bom de verdade.** O guia de 6 páginas, o cartaz e o mascote
têm qualidade de execução acima do que normalmente sai de 5 horas. São ativos reutilizáveis,
não rascunho.

---

## O que está fraco

### 🔴 1. Risco de responsabilidade: o produto pode matar alguém
**É o risco mais grave e precisa ser tratado antes de qualquer linha de código.**

Se o Rota Segura mandar uma pessoa por uma rota errada, ou a mensagem não chegar porque a
rede caiu, ou o morador confiar nele em vez da sirene, o projeto não terá "um bug". Terá
uma morte e um processo. E o fato de serem estudantes de boa-fé não protege ninguém.

**Mitigações obrigatórias, não opcionais:**
- As rotas vêm **sempre** do PAEBM e são validadas pela Defesa Civil. Nunca de roteamento
  automático livre. Roteador genérico otimiza distância e manda a pessoa pela margem do rio.
- Toda comunicação repete: *"Na sirene, saia imediatamente. Não espere mensagem."*
  O Rota Segura é preparação, não gatilho.
- Contrato com cláusula explícita de que o serviço é **complementar** e não substitui o
  sistema de alerta oficial. Responsabilidade pela rota é de quem a define (mineradora/PAEBM).
- Nada de IA generativa respondendo livremente ao morador sobre o que fazer. Respostas vêm
  de modelos aprovados.
- Seguro de responsabilidade civil antes do primeiro contrato remunerado.

### 🔴 2. O projeto é 70% campo e 30% software
Cadastrar milhares de domicílios em área de risco não é um fluxo de onboarding — é ir de casa
em casa, falar em reunião de bairro, ganhar a confiança de quem já foi enganado antes.
Em Barão de Cocais, a relação da comunidade com a mineradora é litigiosa: há acordo judicial,
auxílio emergencial, centenas de pessoas removidas de casa desde 2019.

Nesse contexto, chegar com "baixe nosso bot" não funciona. Só funciona com a Defesa Civil,
a paróquia, a associação de moradores e a escola junto.

**Implicação:** o cronograma precisa prever **meses de trabalho de campo**, não semanas de
desenvolvimento. E o time precisa decidir quem faz isso. Esta é a atividade que mais
determina o sucesso e a que menos aparece nos planos.

### 🔴 3. Existe um concorrente institucional que eu não tinha visto: o PROX
**Adicionado em 04/12/2026.** O PROX — Cemig + IBRAM + Mining Hub, com Vale e Samarco,
536 barragens e parceria com a Defesa Civil estadual de MG — ocupa quase exatamente o
posicionamento original do Rota Segura. Análise completa em [18 · PROX](18-prox-analise.md).

**O que isso mata:** a ideia de construir "um app de alerta de risco". Esse espaço tem dono,
é gratuito e tem a indústria inteira atrás.

**O que isso não mata, e na verdade fortalece:** a tese da última milha. O PROX chegou a
**10 mil+ instalações em sete anos para 536 barragens**, e seus usuários relatam que ele
*não disparou* durante chuva forte em BH. **O ator mais bem financiado do mercado provou, às
próprias custas, que o canal app não resolve esse problema.**

**Implicação prática:** toda proposta comercial precisa responder à pergunta *"e o PROX?"*
antes que ela seja feita. A resposta está pronta no documento 18 — e é melhor com números
do que com opinião.

### 🟠 4. Não há dev de verdade no time
O time declarou capacidade de "alguém programa um pouco". O MVP descrito é factível
(ver [15 · Arquitetura](15-arquitetura.md)), mas apertado. O risco concreto não é não
conseguir construir — é **construir e não conseguir manter**: um bot que quebra silenciosamente
num sábado de chuva é pior do que não ter bot.

**Mitigação:** recrutar um estudante de Computação/Sistemas da UFOP como cofundador técnico
ou bolsista. Oferecer participação societária, bolsa de edital ou TCC. Não terceirizar: o
sistema precisa ter dono.

### 🟠 5. Ciclo de venda pública é brutal
Prefeitura leva de 6 a 18 meses. Mineradora exige homologação de fornecedor. Isso é
incompatível com a energia de um time pós-hackathon.

**Mitigação:** não depender de receita no ano 1. Rodar o piloto com edital, extensão
universitária ou patrocínio, e tratar a venda como consequência do piloto, não como
pré-requisito dele.

### 🟠 6. Dependência de plataforma de terceiro
O produto inteiro roda sobre WhatsApp, que é da Meta. Mudança de política, de preço ou de
regra de template pode quebrar o modelo. O preço de *utility* já mudou em 2025 e muda de novo.
E há precedente de contas bloqueadas por classificação errada de conteúdo.

**Mitigação:** manter SMS e a página web como alternativas desde o começo; não acoplar o
modelo de dados ao WhatsApp; ter o cartão de rota em PNG e em papel como camada independente
de plataforma.

### 🟠 7. O cadastro envelhece sozinho
Gente muda de casa, troca de número, morre. Uma base de 2027 consultada em 2030 é perigosa
porque **parece** atualizada. Sem rotina de revalidação — e o quiz periódico é justamente
isso — o ativo mais valioso do projeto apodrece.

### 🟡 8. Risco político e de descontinuidade
Troca de prefeito derruba contrato. Mineradora reduz orçamento de ESG em ano de lucro baixo.
Barragem descaracterizada (a Sul Superior está prevista para 2029) **elimina o cliente**:
o sucesso da política pública é a extinção do mercado daquela cidade.

**Implicação estratégica relevante:** o mercado de barragem é grande, mas tem data de
validade. Isso **reforça** a necessidade de ir para multirrisco (Fase 3) antes do que o
entusiasmo com barragem sugere.

### 🟡 9. Risco de captura pela mineradora
Se o Rota Segura for percebido como ferramenta de marketing da mineradora, a comunidade
rejeita. E se o contrato for com a mineradora, há pressão implícita para suavizar mensagem.

**Mitigação:** marca visível é da Defesa Civil municipal / do projeto. Mineradora aparece
como financiadora, no rodapé. E cláusula contratual de **independência editorial** sobre o
conteúdo de segurança. Isso precisa ser inegociável desde a primeira conversa comercial.

### 🟡 10. Grupos de bairro são um passivo de moderação
Grupo de WhatsApp com 200 moradores em dia de emergência vira boato, pânico e desinformação.
Moderação em crise é trabalho especializado e ninguém no time fez isso.

**Mitigação:** no MVP, **grupos só de avisos (somente administradores postam)**. Grupo com
interação bidirecional entra depois, com moderadores formados e protocolo escrito.

### 🟡 11. Segurança do canal é requisito, não melhoria
Em junho de 2026 um ataque com mensagens falsas derrubou a plataforma oficial de alerta.
Um canal que diz para onde correr é alvo óbvio. Quem pode disparar, com qual autenticação e
com qual trilha de auditoria **são decisões de MVP**.

---

## Os três cenários

### 🟢 Cenário bom (~25%)
Piloto em Barão de Cocais sai em 2027 com apoio da Defesa Civil e de edital. Cobertura de 40%
da ZAS, quiz com 70% de acerto, um simulado medido. Carta de recomendação na mão. Em 2028,
2 a 4 cidades e o primeiro contrato com mineradora. Em 2029, multirrisco e 10 a 15 cidades.
Vira uma empresa pequena, lucrativa e de impacto comprovado — ou é adquirida por quem vende
software para o setor.

### 🟡 Cenário realista (~50%)
O piloto acontece parcialmente. Cadastro chega a 15–25%, não 40%. O time se forma, alguém sai,
o ritmo cai. O projeto vira TCC, artigo e caso de extensão da UFOP, com uma cidade atendida de
verdade. **Não é fracasso** — é um projeto social relevante que não virou negócio. Mas é bom
que o time saiba que este é o desfecho mais provável, e decida se aceita.

### 🔴 Cenário ruim (~25%)
Ninguém assume o trabalho de campo. O time constrói o bot, faz uma demo bonita, ganha um
prêmio, e o projeto morre na primeira dificuldade burocrática. Em 2028 restam o repositório e
um PDF.

**A variável que separa os três cenários não é a qualidade do produto. É se alguém do time
vai, fisicamente, para a cidade, repetidamente, por meses.**

---

## As cinco perguntas que o time precisa responder

Honestamente, entre vocês, antes de seguir:

1. **Quem vai a campo?** Nome. Com que frequência. Por quanto tempo. Se a resposta for
   "a gente se organiza", o projeto está no cenário vermelho.
2. **Quem é o dono do código?** Se não houver nome, recrutar é a tarefa número um —
   antes de qualquer outra.
3. **Vocês aceitam que isso leva 2 a 3 anos para gerar renda?** Se alguém precisa de renda
   em 12 meses, isso precisa estar dito agora, não descoberto depois.
4. **O que acontece quando o primeiro de vocês se formar e receber proposta de emprego?**
5. **Se, em 12 meses, houver uma cidade atendida mas nenhum real de receita, isso é
   sucesso ou fracasso para vocês?** Não há resposta errada — mas as duas respostas levam a
   projetos diferentes, e é melhor saber qual é o de vocês.

---

## Recomendação

**Siga. Mas mude o enquadramento mental.**

Pare de pensar "vamos desenvolver um aplicativo". Comece a pensar **"vamos fazer uma cidade
inteira saber para onde correr, e vamos usar software para isso ser possível com três pessoas"**.

Essa troca de enquadramento muda tudo: o que se constrói primeiro, quem se recruta, com quem
se fala, o que se mede e o que se promete. E é a diferença entre os cenários verde e vermelho.
