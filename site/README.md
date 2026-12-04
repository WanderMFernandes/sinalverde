# site/

Protótipo da **ficha de lugar** — a página pública do projeto.
`index.html` é a ficha de Ouro Preto. Um arquivo só, sem build, sem dependência.

```bash
python3 -m http.server -d site 8000
```

## A premissa, decidida em 04/12/2026

> **O banco de dados é interno. O público lê frases.**

A primeira versão desta página era um painel: números grandes, gráfico de 12 meses,
tabela, fonte e data em cada campo. Estava errada. O visitante não quer saber que
Ouro Preto tem 168 noites por ano abaixo de 15 °C — quer saber que **precisa trazer
casaco até em janeiro**.

O dado continua existindo, e é ele que sustenta a frase. Ele só não aparece.

| Camada | Quem vê | O que é |
|---|---|---|
| **Banco** | a equipe | clima diário, registros de fauna, setorização de risco, censo. Mantido por [`../dados/`](../dados/) |
| **Regra** | a equipe | o que transforma dado em frase: "quase metade das noites abaixo de 15 °C" → *"traga casaco"* |
| **Ficha** | o público | oito frases úteis, sem número solto |

Isso também é a defesa do projeto: a frase é fácil de ler e **difícil de copiar**,
porque depende do banco e do critério por trás dela.

## Outras decisões embutidas

| Decisão | Por quê |
|---|---|
| **Zero requisição externa** | Nenhuma fonte, biblioteca ou imagem de fora. Funciona em modo avião depois de aberta uma vez — requisito de segurança, não refinamento |
| Níveis, não valores, no script | O JavaScript recebe `frio: 0–3` e `chuva: 0–3`, nunca os graus e os milímetros. O número não chega ao navegador |
| Tarja colorida com rótulo em texto | Regra de semáforo da marca: vermelho só para perigo. E nunca comunicar só por cor — por isso "PERIGO" e "ATENÇÃO" aparecem escritos |
| Coleta por **WhatsApp** | Sem servidor e sem orçamento. Preencha a constante `ZAP` no script com o número em formato internacional (ex.: `5531900000000`) e os botões viram link direto. Vazia, o botão copia a mensagem pronta |
| Nenhuma rota publicada | Regra do projeto: nada de rota sem validação da Defesa Civil. A página diz isso na cara |

## Publicar no GitHub Pages

Settings → Pages → Source: `Deploy from a branch` → pasta `/site`.

> **PROTÓTIPO.** As orientações de risco não foram validadas pela Defesa Civil.
> Em emergência real, siga a sirene e as placas oficiais.
