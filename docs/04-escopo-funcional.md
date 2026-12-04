# 04 · Escopo funcional

Organizado por fase. A regra de corte: **entra no MVP só o que é necessário para provar que
morador cadastra, lembra e age.** Todo o resto espera.

---

## MVP (Fase 1) — "uma cidade, uma zona, funcionando de verdade"

### F1. Cadastro do morador via WhatsApp
Conversa guiada, sem app, sem senha.
- Entrada: nome, endereço (texto ou localização), bairro.
- Pergunta-chave: *"Tem alguém na casa que precisa de ajuda para andar?"*
- Saída: confirmação com a zona identificada (ZAS / ZSS / fora de área).
- Opt-in explícito para receber avisos, com texto de LGPD em linguagem simples.

**Por que primeiro:** sem base cadastrada, nada mais funciona, e o cadastro é o ativo que
nenhum concorrente tem.

### F2. Rota personalizada
Dado o endereço, devolver em até 30 segundos:
- ponto de encontro designado para aquele bairro/setor (fonte: PAEBM);
- caminho a pé, subindo, com tempo estimado;
- link de mapa;
- **a mesma coisa em áudio**;
- as duas proibições que mais matam: *não volte para casa, não vá olhar o rio*.

**Restrição de projeto importante:** a rota deve sair de um **conjunto finito de rotas
validadas pela Defesa Civil / PAEBM**, não de roteamento livre. Roteador genérico manda a
pessoa pela margem do rio porque é o caminho mais curto. Ver [15 · Arquitetura](15-arquitetura.md).

### F3. Cartão da rota (offline)
Imagem única, em PNG, que a pessoa salva na galeria e imprime:
ponto de encontro + rua + mapa simples + telefones. Funciona com celular sem rede e sem
bateria sobrando para abrir navegador.

### F4. Guia Sinal Verde distribuído
O guia de 6 páginas já pronto, entregue no cadastro e usado em escola e posto de saúde.

### F5. Disparo segmentado pela Defesa Civil
Painel simples onde o agente escolhe zona ou bairro e dispara uma mensagem a partir de
**modelos pré-aprovados** (simulado, alerta de chuva, mudança de nível de emergência,
informe). Com registro de entrega.

> Atenção regulatória: a mensagem oficial de emergência é do Estado, via IDAP/cell broadcast.
> O disparo do Rota Segura é **complementar e identificado como tal**. Nunca se apresenta
> como alerta oficial.

### F6. Painel de cobertura
Uma tela: quantos cadastrados por bairro, % da população estimada, quantos com mobilidade
reduzida, quantos responderam ao último quiz. É o que o Seu Jorge mostra para o prefeito e
o que entra no relatório do piloto.

### F7. Cartaz com QR Code
Já desenhado. Produção e instalação em praça, escola, posto, ponto de ônibus.

---

## Fase 2 — "memória e prova"

### F8. Quiz de memória
Mensagem periódica (mensal ou bimestral): *"Qual é o seu ponto de encontro?"* com 3 opções.
Errou → recebe a rota de novo. Acertou → reforço positivo.

**É a funcionalidade mais subestimada do projeto.** Ela transforma um cadastro morto em
conhecimento vivo e produz a métrica que vende: *"78% dos moradores da ZAS sabem o ponto de
encontro, contra 31% antes".*

### F9. Módulo de simulado
Antes: convocação segmentada por bairro, com data e hora.
Durante: check-in do morador no ponto de encontro (botão no WhatsApp ou QR Code no local).
Depois: relatório com taxa de comparecimento por bairro e tempo médio — exatamente o tipo de
evidência que a Resolução ANM 95/2022 exige e que a mineradora precisa arquivar.

**Este é o módulo que fecha o contrato com a mineradora.** Prioridade comercial alta.

### F10. Relatos da comunidade
Morador manda foto: *"a rua da rota está interditada por obra"*. Vai para o moderador do
bairro e para a Defesa Civil. Resolve o problema de rota desatualizada e dá papel ativo à
comunidade.

### F11. Grupos de bairro com moderação
Estrutura da comunidade WhatsApp já desenhada no hackathon, com formação dos moderadores.

---

## Fase 3 — "mais riscos, mesma cidade"

### F12. Multirrisco municipal
Deslizamento e enchente, usando os setores de risco do SGB/CPRM e os dados do CEMADEN,
com a mesma mecânica: zona → ponto seguro → rota → guia.

Salto de mercado relevante: sai de ~200 municípios com barragem crítica para
**qualquer município com área de risco mapeada**.

### F13. Gatilho automático por chuva
Monitorar pluviômetro do CEMADEN; ao cruzar limiar, sugerir à Defesa Civil o disparo
(sempre com humano aprovando — nunca automático direto para a população).

### F14. Integração com IDAP
Quando o município lança a ocorrência no IDAP para disparar o cell broadcast, o Rota Segura
complementa o alerta genérico com a instrução individual. **Integração mais estratégica do
roadmap:** encaixa o produto exatamente no fluxo que o agente já usa.

---

## Trilha paralela — turismo e inteligência de lugar

Funcionalidades leves, sem dado pessoal e sem responsabilidade de emergência, que correm em
paralelo a partir de 2027. Ver [05 · Camada de inteligência de lugar](05-inteligencia-de-lugar.md)
e a trilha T no [14 · Roadmap](14-roadmap.md).

| # | Funcionalidade |
|---|---|
| T1 | **Ficha de lugar** publicada como página web, por município |
| T2 | Bloco de clima automatizado (normais do INMET) |
| T3 | Bloco de fauna e socorro (SINAN, CNES) |
| T4 | **Canal de WhatsApp de evento**: o que abre, onde é o posto, o que fazer se chover |
| T5 | QR Code de entrada da cidade e de ponto turístico |
| T6 | Curadoria local com validação (extensão UFOP, guias do Cadastur) |

---

## Fora de escopo (decisão consciente)

| Item | Por que não |
|---|---|
| Monitoramento de barragem / sensores | Responsabilidade técnica e jurídica que o time não sustenta |
| Previsão de rompimento | Idem, elevado ao quadrado |
| App nativo no MVP | Barreira de download antes do desastre; WhatsApp resolve melhor |
| Chat com IA aberta para o morador | Risco de alucinar rota. Em emergência, resposta errada mata |
| Rede social / feed | Não resolve job nenhum e gera moderação cara |
| Marketplace de turismo | Outro negócio, outro time |
| Venda de dados pessoais | Inegociável. Ver [12 · Monetização](12-monetizacao.md) |

## Critério de "pronto" do MVP

O MVP está pronto quando, numa cidade:

1. **≥ 40% dos domicílios da ZAS** estão cadastrados;
2. **≥ 70% dos cadastrados** acertam o ponto de encontro no quiz;
3. a Defesa Civil disparou pelo menos **3 comunicados reais** pelo painel;
4. houve **1 simulado** com relatório de comparecimento entregue;
5. existe **uma carta de recomendação** assinada pela Defesa Civil municipal.

Os itens 1, 2 e 5 são os que valem em edital, em proposta para mineradora e na segunda cidade.
