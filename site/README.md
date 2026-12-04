# site/

Protótipo da **ficha de lugar** — a página pública que serve, ao mesmo tempo, de
demonstração e de canal de distribuição (ver [`../docs/24-camada-de-dados.md`](../docs/24-camada-de-dados.md), seção 2).

`index.html` é a ficha de Ouro Preto. Um arquivo só, sem build, sem dependência.

```bash
python3 -m http.server -d site 8000
```

## Decisões embutidas

| Decisão | Por quê |
|---|---|
| **Zero requisição externa** | Nenhuma fonte, biblioteca ou imagem de fora. A página funciona em modo avião depois de aberta uma vez — o que é requisito de segurança, não refinamento |
| Dados do clima **embutidos no HTML** | Gerados por [`../dados/ficha_demo.py`](../dados/ficha_demo.py) em 04/12/2026 e colados. Sem backend |
| Rampa **azul** para dado quantitativo | A regra de semáforo da marca reserva vermelho, laranja e amarelo para risco. Azul não compete com ela |
| Coleta por **WhatsApp** | Sem servidor e sem orçamento. Preencha a constante `ZAP` no script com o número em formato internacional (ex.: `5531900000000`) e os botões viram link direto. Enquanto estiver vazia, o botão copia a mensagem pronta |
| Campos vazios **ficam visíveis** | "em coleta" é informação. Esconder o que falta é o que faz a ficha parecer pronta e não ser |

## Publicar no GitHub Pages

Settings → Pages → Source: `Deploy from a branch` → pasta `/site`.

> **DEMONSTRAÇÃO.** As orientações de risco não foram validadas pela Defesa Civil.
> Em emergência real, siga a sirene e as placas oficiais.
