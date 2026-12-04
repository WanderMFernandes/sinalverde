# dados/

Scripts de prova de conceito da camada de dados do Sinal Verde.
Tudo aqui usa **APIs públicas, gratuitas e sem chave de acesso**.

## `ficha_demo.py`

Monta uma "ficha de lugar" para um município brasileiro a partir de quatro fontes
públicas: IBGE (identificação), Open-Meteo (clima histórico), INMET (previsão) e
GBIF (fauna de interesse em saúde).

```bash
python3 ficha_demo.py 3146107          # Ouro Preto
python3 ficha_demo.py 3140001          # Mariana
python3 ficha_demo.py 3105400          # Barão de Cocais
python3 ficha_demo.py 3146107 --json   # saída estruturada
```

Só dependência: Python 3 da biblioteca padrão. Sem `pip install`.

`exemplo-ouro-preto.json` é a saída gravada em 04/12/2026, para quem quiser ver o
formato sem rodar nada.

A análise do que esses dados significam — e do que **não** dá para tirar deles —
está em [`../docs/24-camada-de-dados.md`](../docs/24-camada-de-dados.md).

> As rotas e informações geradas aqui são **demonstração**. Não foram validadas pela
> Defesa Civil. Em emergência real, siga a sirene e as placas oficiais.
