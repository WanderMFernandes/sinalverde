# 15 · Arquitetura técnica

> Premissa: **"alguém programa um pouco"**, com ajuda de IA, sem dev sênior e sem orçamento.
> Tudo abaixo respeita isso. Onde há um atalho honesto, ele está marcado 🩹.

Regra central: **boring technology**. Nada de microsserviço, Kubernetes, fila distribuída ou
arquitetura de evento. Um servidor, um banco, um bot.

---

## Visão geral

```
                      ┌──────────────────┐
   Morador ──────────►│  WhatsApp Cloud  │
   (WhatsApp)         │       API        │
                      └────────┬─────────┘
                               │ webhook
                      ┌────────▼─────────┐
                      │   API Rota Segura│  Python/FastAPI ou Node
                      │  • cadastro      │
                      │  • geocode       │
                      │  • consulta zona │
                      │  • envia rota    │
                      └────────┬─────────┘
                               │
                      ┌────────▼─────────┐        ┌──────────────────┐
                      │ PostgreSQL+PostGIS│◄──────│ Painel do gestor │
                      │  zonas, rotas,    │       │  (Defesa Civil)  │
                      │  moradores, log   │       └──────────────────┘
                      └────────┬─────────┘
                               │ importação periódica (não em tempo real)
                      ┌────────▼─────────┐
                      │ SGB · CEMADEN ·  │
                      │ IBGE · INMET     │
                      └──────────────────┘
```

**Decisão de projeto:** camadas externas são **importadas**, nunca consultadas em tempo de
resposta. Internet de terceiro cai exatamente durante o desastre.

---

## Stack recomendada

| Camada | Escolha | Por quê |
|---|---|---|
| **Banco** | PostgreSQL + **PostGIS** | "Este ponto está em qual polígono?" é uma linha de SQL. Insubstituível aqui |
| **Backend** | Python + FastAPI | Ecossistema geo maduro (GeoPandas, Shapely), fácil de aprender, IA ajuda bem |
| **WhatsApp** | **Cloud API da Meta** (direto) ou um BSP | Direto é mais barato; BSP é mais fácil. Ver abaixo |
| **Geocodificação** | Nominatim auto-hospedado, com fallback para localização do WhatsApp | Evita custo e dependência |
| **Roteamento** | OSRM perfil pedestre — **só como sugestão ao validador** | Nunca publica direto |
| **Painel** | Metabase ou Retool no começo 🩹 | Não construam painel do zero na Fase 1 |
| **Hospedagem** | VPS única (Hetzner, DigitalOcean, Contabo) | R$ 100–250/mês resolve o piloto inteiro |
| **Arquivos** | S3 compatível (Cloudflare R2 / Backblaze) | Áudios, PNGs dos cartões |
| **Monitoramento** | UptimeRobot + alerta no Telegram do time | Bot que cai silenciosamente é o pior cenário |

### Sobre a escolha do canal WhatsApp

| Caminho | Prós | Contras |
|---|---|---|
| **Cloud API direto da Meta** | Mais barato, controle total | Exige verificação de negócio (CNPJ), curva de aprendizado |
| **BSP** (Z-API, Twilio, 360dialog, Gupshup...) | Começa em dias, abstrai complexidade | Mensalidade ou markup |
| ❌ Bibliotecas não oficiais (`whatsapp-web.js`, Baileys) | Grátis, rápido | **Violam os termos. Conta banida.** Para um serviço de emergência, inaceitável |

**Recomendação:** começar com um BSP na Fase 1 (velocidade importa mais que custo nessa
etapa) e avaliar migração para Cloud API direto na Fase 3, quando houver CNPJ e volume.

---

## Os três pontos técnicos que realmente importam

### 1. Consulta de zona — o coração do sistema
```sql
SELECT cr.id, cr.tipo_risco, cr.severidade, ps.nome AS ponto_encontro, r.*
FROM camada_risco cr
JOIN ponto_seguro ps ON ps.camada_risco_id = cr.id
JOIN rota r ON r.ponto_seguro_id = ps.id
WHERE ST_Contains(cr.geometria::geometry, ST_SetSRID(ST_MakePoint($lon, $lat), 4326))
  AND cr.vigente_ate IS NULL
  AND r.validada_por IS NOT NULL      -- ← regra de segurança, não de negócio
  AND r.status = 'ativa'
ORDER BY cr.severidade;
```
Com índice GiST na geometria, responde em milissegundos. **É isso.** O "algoritmo" do
produto cabe numa consulta SQL — a dificuldade do projeto nunca foi técnica.

### 2. Rotas pré-calculadas, não geradas na hora
Para cada par (bairro/setor → ponto de encontro), **uma rota validada por humano**,
armazenada pronta: traçado, texto, áudio e PNG.

Por quê:
- resposta instantânea, sem depender de serviço externo no pior momento;
- **roteamento automático é perigoso** — otimiza distância e pode mandar a pessoa pela
  margem do rio, que é exatamente o caminho da lama;
- o número de rotas é pequeno (dezenas, não milhares) porque o destino é o ponto de
  encontro do setor, não a casa de cada um.

### 3. Geração do cartão offline
PNG único com ponto de encontro, rua, mini-mapa, tempo a pé e telefones.
Gerado com Pillow sobre um template, ou renderizando HTML com Playwright 🩹.
**É a funcionalidade com melhor relação valor/esforço do projeto inteiro** — funciona sem
rede, sem bateria para navegar, e imprime.

---

## Segurança — requisitos de MVP, não melhorias

Um canal que diz para onde correr é alvo. Em junho de 2026, um ataque com mensagens falsas
derrubou a plataforma oficial de alerta brasileira.

| Requisito | Implementação mínima |
|---|---|
| Só pessoa autorizada dispara | Autenticação com 2FA no painel. Sem exceção |
| Toda mensagem em massa é registrada | Tabela `evento`: quem, quando, para quem, qual modelo |
| Mensagem só a partir de modelo aprovado | Sem campo de texto livre para disparo em massa |
| Morador consegue verificar autenticidade | Número verificado, identidade visual consistente, frase-chave |
| Dado sensível protegido | `precisa_ajuda_locomocao` com acesso restrito e log de leitura |
| Backup | Diário, testado. Backup não testado não é backup |

---

## Custo de infraestrutura

### Piloto (1 cidade, até 1.000 cadastrados)
| Item | R$/mês |
|---|---|
| VPS (4 vCPU, 8 GB) | 120 – 250 |
| Banco (no mesmo VPS) | 0 |
| Storage de áudio/imagem | 10 – 30 |
| WhatsApp (4.000 msg utility) | ~140 |
| Domínio e TLS | ~10 |
| **Total** | **≈ R$ 280 – 430/mês** |

### Operação (5 cidades, 20.000 cadastrados)
| Item | R$/mês |
|---|---|
| VPS maior ou dois | 300 – 600 |
| Banco gerenciado | 150 – 300 |
| Storage + CDN | 50 – 100 |
| WhatsApp (80.000 msg utility, com desconto) | 2.100 – 2.800 |
| Monitoramento e backup | 50 |
| **Total** | **≈ R$ 2.650 – 3.850/mês** |

**Leitura:** a infraestrutura é irrelevante no custo. O custo do negócio é **mensagem e
trabalho humano** — e a mensagem é barata. Ninguém vai quebrar por causa de servidor.

---

## Caminho de implementação sugerido

```
Semana 1–2   PostGIS no ar. Carregar ZAS, pontos e rotas do PAEBM.
             Validar a query de "ponto dentro do polígono". ← só isso já prova o conceito
Semana 3–4   Bot: recebe mensagem, cadastra, geocodifica, responde a rota.
Semana 5–6   Gerador de cartão PNG + áudio (TTS ou gravado por humano).
Semana 7–8   Painel (Metabase) e disparo segmentado por modelo.
Semana 9–10  Testes com 10 pessoas conhecidas. Corrigir o que quebrar.
Semana 11+   Mutirão de cadastro em campo.
```

**Dez semanas de trabalho parcial para um MVP funcional.** É factível para quem "programa
um pouco", com ajuda de IA, **desde que o PAEBM já esteja em mãos na semana 1.**

---

## Decisões a NÃO tomar agora

| Tentação | Adie até |
|---|---|
| App nativo (React Native, Flutter) | Fase 5, se houver demanda comprovada |
| Microsserviços | Nunca, provavelmente |
| Kubernetes | Nunca, provavelmente |
| IA generativa respondendo ao morador | Não antes de resolver o risco de alucinação de rota |
| Multi-tenant elaborado | Fase 3, com a terceira cidade |
| Offline-first com sincronização | Fase 4. O cartão PNG resolve 90% da necessidade por enquanto |

**O inimigo desta fase é arquitetura demais.** O sistema que salva vidas aqui é um
banco geoespacial bem carregado e um bot que responde. O resto é vaidade de engenharia.
