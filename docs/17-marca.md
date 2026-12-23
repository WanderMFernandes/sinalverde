# 17 · Marca e identidade

> A marca do hackathon é boa. Este documento registra o que já existe e resolve a única
> decisão de arquitetura de marca que está em aberto.

> ## ⚠ REVISTO EM 23/12/2026 — a arquitetura abaixo não sobrevive à norma do produto
>
> Este documento recomenda **Sinal Verde** como marca-mãe e **Rota Segura** como produto
> de evacuação. Depois dele, o `docs/41` fixou a regra que governa toda peça que
> publicamos: **a palavra "seguro" só pode existir sendo negada.**
>
> Ou seja: a ficha paga, a aula e o relatório são proibidos de dizer "seguro", e o produto
> se chama **Rota Segura**. "Sinal Verde" tem a versão silenciosa do mesmo problema —
> sinal verde quer dizer *pode ir*, que é promessa de segurança por outro caminho.
>
> **Não há nome substituto ainda.** Três propostas (COTA, MARCO, MIRA) foram desenhadas em
> 23/12/2026, estão em `site/marca.html` e foram recusadas; a conversa inteira está na
> **PARTE Q do `docs/42`**. O problema do nome segue aberto — o mascote e a palheta não são
> afetados.
>
> O que continua valendo deste documento: a recomendação de **registrar no INPI** (classes
> 9, 41 e 42) e de **fazer busca de anterioridade antes de qualquer papelaria**.

---

## Arquitetura de marca — a decisão

Hoje há dois nomes em uso e a relação entre eles não está definida. Recomendação:

```
SINAL VERDE  ← marca-mãe · o time, a organização, o guarda-chuva
     │
     ├── ROTA SEGURA      · produto de alerta e evacuação (Camada 1)
     ├── GUIA SINAL VERDE · material educativo
     └── [futuro]         · camada de inteligência de lugar (Camada 2)
```

**Por que assim:**
- "Rota Segura" descreve bem evacuação e **mal** qualquer outra coisa. Não comporta clima,
  cultura ou fauna.
- "Sinal Verde" é mais amplo, tem duplo sentido bom (sinal de alerta / permissão para
  seguir) e já nomeia o guia e a equipe.
- "Rota Segura" é um nome **genérico demais para registrar com exclusividade** — há usos
  anteriores prováveis em trânsito e logística.

**Ação prática:** registrar **Sinal Verde** no INPI (classes 09 — software; 42 — serviços de
tecnologia; 41 — educação). Manter "Rota Segura" como nome de produto, sem depender dele
juridicamente. Fazer busca de anterioridade no INPI antes de investir em papelaria.

---

## Verdinho — o mascote

Personagem verde arredondado, com capacete amarelo de minerador, braços e pernas finos,
expressão amigável, bochechas rosadas.

**Bordão:** *"Oi, eu sou o Verdinho! No perigo, vá para o ALTO!"*

### Por que funciona
- **Reduz a carga emocional de um tema aterrorizante.** Falar de rompimento de barragem com
  quem já foi removido de casa é delicado; o mascote cria distância segura.
- **Funciona com criança**, que é o melhor canal de penetração em casa. Criança que aprende
  na escola ensina a avó.
- **Baixa alfabetização não é barreira**: o personagem comunica antes do texto.
- O **capacete de minerador** é um acerto fino — ancora na identidade da região sem
  glorificar a mineradora.

### Onde usar e onde não usar
| Usar | Não usar |
|---|---|
| Guia, cartaz, escola, redes, onboarding do bot | **Mensagem de emergência real** |
| Quiz, conteúdo educativo, material para criança | Relatório para a mineradora, proposta comercial |
| Avatar do bot em conversa normal | Comunicado de mudança de nível de emergência |

> **Regra:** em alerta real, a comunicação é seca, direta e sem personagem. Mascote em
> mensagem de emergência reduz a percepção de gravidade. Essa separação deve estar escrita
> no manual de marca e respeitada no código (modelos de mensagem de emergência não
> carregam o Verdinho).

### Desenvolvimentos possíveis
- Variações de pose: apontando, correndo, com mochila, alertando.
- Verdinho idoso / cadeirante — representatividade de quem mais precisa de rota acessível.
- Versão em adesivo e em figurinha de WhatsApp (**distribuição viral praticamente de graça,
  e totalmente alinhada ao canal do produto**).
- Fantasia para evento e simulado.

---

## Paleta

Extraída das peças existentes:

| Cor | Hex aproximado | Uso |
|---|---|---|
| Verde institucional | `#1F8A4C` | Fundo principal, marca |
| Verde escuro | `#143D2B` | Texto sobre claro, bordas |
| Verde claro | `#4FBF7F` | Verdinho, destaques |
| Amarelo | `#F5C542` | Capacete, destaque, atenção |
| Vermelho | `#E03131` | **Exclusivo para perigo e proibição** |
| Laranja | `#F08C2E` | Alerta severo, nível intermediário |
| Off-white | `#F2F7F2` | Fundo de página |

**Regra de semáforo:** vermelho **só** para perigo e proibição; amarelo para atenção e
preparação; verde para segurança e orientação. Nunca usar vermelho decorativo — se o
vermelho aparece em contexto neutro, ele perde o poder de parar o olho quando importa.

> Nota de acessibilidade: a combinação verde/vermelho é a mais problemática para daltonismo
> (deuteranopia e protanopia afetam cerca de 8% dos homens). **Nunca comunicar apenas por
> cor** — sempre com ícone (✓ / ✕ / ⚠) e texto, como o guia já faz corretamente.

---

## Tipografia e tom visual

As peças existentes usam uma sans-serif geométrica pesada em títulos, caixa alta em
destaques, e cartões brancos arredondados sobre fundo colorido. Ilustrações planas, sem
gradiente, com formas simples.

**Funciona.** Mantenham. É legível a distância (importante no cartaz), reproduz bem em
impressão barata e sobrevive à compressão do WhatsApp.

---

## Tom de voz

| Situação | Tom | Exemplo |
|---|---|---|
| **Emergência** | Imperativo, curto, sem rodeio | *"Saia agora. Suba a Rua São José até a Praça José Furtado."* |
| **Preparação** | Direto e acolhedor | *"Este é o seu ponto de encontro. Guarde esta imagem no celular."* |
| **Educativo** | Simples, concreto, com o Verdinho | *"Viu rachadura na parede? Saia e avise os vizinhos."* |
| **Institucional** | Técnico e sóbrio | *"Relatório de cobertura — ZAS Barragem Sul Superior, outubro/2027."* |

### Regras de escrita
1. **Frases curtas.** Uma ideia por frase.
2. **Voz ativa e verbo no imperativo** em instrução.
3. **Nome de rua e de lugar sempre por extenso.** Nada de "siga para o PE-06".
4. **Números em algarismo**: "8 minutos", não "oito minutos".
5. **Nunca usar jargão** — "ZAS", "PAEBM", "DPA" não aparecem para o morador.
   Escreva "área de risco", "plano de emergência".
6. **Sempre dizer o que fazer, nunca só o que não fazer.**
7. **Áudio em toda instrução crítica.** Nem todo mundo lê com facilidade, e ninguém lê bem
   correndo.

### O que o guia já faz muito bem (manter)
- Numeração visual dos 4 passos.
- Par **"faça ✓ / não faça ✕"** lado a lado — formato de altíssima retenção.
- Proibições específicas e concretas: *"não volte para casa", "não vá olhar o rio"*.
  São exatamente os dois comportamentos que matam em rompimento, e nomeá-los é melhor do
  que qualquer orientação genérica.
- Telefones grandes, coloridos, memorizáveis.

---

## Aplicações existentes

| Peça | Estado | Observação |
|---|---|---|
| Guia Sinal Verde, 6 páginas | ✅ Pronto | Melhor ativo do projeto. Imprimir |
| Cartaz com QR Code | ✅ Pronto | Produzir em material resistente a sol e chuva |
| Deck de pitch | ✅ Pronto | Atualizar com os dados desta documentação |
| Arte comparativa "sem/com conhecimento" | ✅ Pronta | Boa para redes e para abertura de pitch |
| Vídeo demo do bot (20s) | ✅ Pronto | Bom para WhatsApp e para reunião |
| Manual de marca | ❌ Falta | Uma página basta por enquanto |
| Figurinhas de WhatsApp | ❌ Falta | Alto impacto, baixo custo |
| Versão do guia em áudio | ❌ Falta | Acessibilidade. Prioridade real |

**Próxima peça a produzir, em ordem:** figurinhas → guia em áudio → manual de marca de
uma página.
