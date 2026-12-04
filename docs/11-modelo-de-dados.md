# 11 · Modelo de dados

> A decisão mais importante deste documento: **não hardcodar "barragem" em lugar nenhum.**
> O esquema abaixo serve ao MVP de barragem e, sem reescrita, à camada de inteligência de
> lugar. É o que torna a Fase 4 uma adição de conteúdo em vez de um projeto novo.

---

## Conceitos centrais

```
   LUGAR  ──────contido em──────►  CAMADA DE RISCO  ──────tem──────►  FICHA
     │                                    │                              │
     │                                    │                              ├─ O que é
     │                                    ├─ tipo (barragem, desliz.,    ├─ Sinais de alerta
     │                                    │        enchente, fauna,      ├─ O que FAZER
     │                                    │        clima, cultura)       ├─ O que NÃO fazer
     │                                    ├─ severidade                  └─ Quem acionar
     │                                    └─ geometria (polígono)
     │
     └──atribuído a──►  PONTO SEGURO  ◄──destino de──  ROTA
                             │                           │
                             ├─ tipo (ponto de encontro, ├─ origem (zona/bairro)
                             │        abrigo, local alto)├─ caminho (linha)
                             ├─ capacidade               ├─ tempo a pé
                             └─ acessibilidade           ├─ acessível a cadeirante?
                                                         └─ VALIDADA POR (obrigatório)
```

---

## Entidades

### `lugar`
Qualquer ponto ou área consultável: um endereço, um bairro, um município, uma trilha.

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `tipo` | enum | `endereco`, `bairro`, `municipio`, `area`, `trilha`, `ponto` |
| `nome` | text | |
| `geometria` | geography | ponto ou polígono (PostGIS, SRID 4326) |
| `codigo_ibge` | text | quando aplicável |
| `altitude_m` | int | útil para "suba para o alto" e para clima |

### `camada_risco`
Um polígono com um risco associado. **Genérica por design.**

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `tipo_risco` | enum | `barragem_zas`, `barragem_zss`, `deslizamento`, `inundacao`, `enxurrada`, `fauna`, `clima`, `outro` |
| `severidade` | enum | `muito_alto`, `alto`, `medio`, `baixo`, `informativo` |
| `geometria` | geography | polígono |
| `fonte` | text | `PAEBM Barragem X`, `SGB/CPRM 2023`, `Defesa Civil Municipal` |
| `fonte_url` | text | |
| `vigente_desde` / `vigente_ate` | date | **nível de emergência muda; a camada precisa de validade** |
| `validado_por` | text | quem assinou embaixo |
| `validado_em` | date | |

> Os campos `fonte`, `validado_por` e `validado_em` **não são metadados decorativos**.
> São a diferença entre uma rota defensável e um risco jurídico. Ver
> [09 · Análise crítica](09-analise-critica.md).

### `ponto_seguro`

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `tipo` | enum | `ponto_encontro`, `abrigo`, `local_alto`, `hospital` |
| `nome` | text | "Praça de Eventos José Furtado" |
| `geometria` | geography | ponto |
| `capacidade_pessoas` | int | |
| `tem_cobertura` / `tem_agua` / `acessivel_cadeirante` | bool | |
| `camada_risco_id` | fk | a qual zona atende |

### `rota`
**A entidade mais sensível do sistema.**

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `origem_zona_id` | fk | bairro ou setor de origem |
| `ponto_seguro_id` | fk | destino |
| `caminho` | geography(LineString) | traçado |
| `distancia_m` / `tempo_pe_min` | int | |
| `subida` | bool | deve ser sempre `true` para barragem |
| `acessivel` | bool | |
| `instrucao_texto` | text | "Suba a Rua São José até a Praça José Furtado" |
| `instrucao_audio_url` | text | |
| `cartao_png_url` | text | imagem offline |
| **`validada_por`** | text | **obrigatório. Sem isso, a rota não é publicável** |
| **`validada_em`** | date | **obrigatório** |
| `status` | enum | `ativa`, `interditada`, `em_revisao` |

**Regra de negócio inegociável:** nenhuma rota com `validada_por` nulo pode ser enviada a um
morador. O sistema deve recusar, não avisar.

### `morador` (dado pessoal — LGPD)

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `telefone_hash` | text | **hash, não o número em claro, no armazenamento analítico** |
| `nome` | text | |
| `endereco_texto` | text | |
| `geometria` | geography | ponto geocodificado |
| `bairro` / `camada_risco_id` / `rota_id` | fk | |
| `precisa_ajuda_locomocao` | bool | ⚠️ **dado sensível** — acesso restrito e auditado |
| `consentimento_em` | timestamp | |
| `consentimento_texto_versao` | text | qual versão do termo ele aceitou |
| `ultima_confirmacao_em` | date | revalidação |
| `canal` | enum | `whatsapp`, `sms`, `presencial`, `web` |

**Minimização:** não coletar CPF, renda, composição familiar detalhada, nem nada que não
seja usado para entregar a rota. Cada campo a mais é risco a mais e perda de conversão.

### `ficha` — o conteúdo acionável
É o que a Camada 2 explode em volume, e já existe no MVP.

| Campo | Tipo | Nota |
|---|---|---|
| `id` | uuid | |
| `tipo_risco` | enum | liga com `camada_risco.tipo_risco` |
| `escopo` | enum | `nacional`, `estadual`, `municipal`, `local` |
| `lugar_id` | fk nullable | nulo = conteúdo genérico |
| `titulo` | text | "Deslizamento" |
| `o_que_e` | text | |
| `sinais_de_alerta` | text[] | "rachadura na parede", "árvore entortando" |
| `fazer` | text[] | |
| `nao_fazer` | text[] | |
| `acionar` | text[] | "199 Defesa Civil", "193 Bombeiros" |
| `audio_url` / `imagem_url` | text | |
| `fonte` / `revisado_por` / `revisado_em` | text/date | |

> **O Guia Sinal Verde já é, na prática, três fichas preenchidas** (barragem, deslizamento,
> enchente). Transcrever o guia para esse esquema é a primeira carga de conteúdo do sistema,
> e dá para fazer num dia.

### `evento` — auditoria
Toda ação registrada: cadastro, envio, entrega, leitura, resposta de quiz, check-in de
simulado, disparo da Defesa Civil (com **qual operador** e **qual modelo**).
É o que produz relatório, prova de entrega e rastro em caso de incidente.

---

## Como a Camada 2 reaproveita tudo isso

Nenhuma tabela nova é necessária. Apenas novos valores em `tipo_risco` e novas `ficha`s:

| Caso da Camada 2 | Como entra |
|---|---|
| "Ouro Preto faz frio em julho" | `camada_risco` tipo `clima`, escopo municipal, severidade `informativo`, ficha com "o que levar" |
| "Tem jararaca nesta trilha" | `camada_risco` tipo `fauna`, polígono da trilha, ficha com prevenção e onde tem soro |
| "Esta festa fecha o centro no dia X" | `ficha` tipo `cultura` ligada ao `lugar` do município |
| "Hospital mais próximo" | `ponto_seguro` tipo `hospital`, carregado do CNES |

**Esse é o teste do modelo:** se a Camada 2 exigir reescrita de esquema, o modelo estava errado.

---

## Stack de dados sugerida

- **PostgreSQL + PostGIS.** Não há discussão razoável aqui: tudo é geoespacial, e PostGIS
  resolve "este ponto está dentro de qual polígono?" em uma linha de SQL.
- **Geocodificação:** Nominatim (OSM) auto-hospedado ou Google Geocoding. Endereço rural
  brasileiro é difícil; prever **fallback para localização compartilhada pelo WhatsApp**,
  que resolve a maior parte dos casos ruins.
- **Roteamento:** OSRM ou Valhalla em perfil pedestre, **apenas como sugestão para o
  validador humano** — nunca publicando direto para morador.
- **Camadas externas:** importar shapefile/GeoJSON do SGB e do CEMADEN em tabelas próprias,
  com data de importação. Não consultar fonte externa em tempo de resposta ao morador.

---

## Princípios

1. **Toda rota e toda camada de risco carregam fonte, validador e data.** Sem exceção.
2. **O sistema nunca inventa rota.** Ele distribui rota validada por humano competente.
3. **Dado sensível tem acesso restrito e auditado** (`precisa_ajuda_locomocao`).
4. **Camada externa é copiada, não consultada ao vivo.** Internet cai justamente no desastre.
5. **Tudo tem validade.** Nível de emergência muda, obra interdita rua, morador se muda.
   Dado sem data de validade é dado que vai mentir em algum momento.
