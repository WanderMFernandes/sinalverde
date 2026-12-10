# Fontes, por categoria e por nível

Leia antes de sair procurando: metade do trabalho já está feita, e usar a mesma fonte entre
lugares é o que torna os números comparáveis.

> **Rede.** Este ambiente só alcança os hosts liberados na configuração. Se um host for
> recusado (403 do proxy), isso é configuração, não ausência de dado: registre a lacuna
> dizendo qual host faltou, para alguém liberar. Não procure o mesmo dado num host espelho.

## Nível 1 — mundial calculado

| Categoria | Fonte | Dá | **Não** dá |
|---|---|---|---|
| `terreno` | ladrilhos terrarium `s3.amazonaws.com/elevation-tiles-prod` | altitude, inclinação, altura acima do fundo de vale | nada abaixo de ~18 m/px; não enxerga prédio nem muro |
| `clima` | Open-Meteo (`api.open-meteo.com`, `archive-api.open-meteo.com`) | previsão e histórico por coordenada | aviso oficial — isso é o INMET, nível 2 |
| `sismo` | catálogo USGS (`earthquake.usgs.gov/fdsnws/event/1/`) | contagem, magnitude, data e distância por raio | risco sísmico futuro; é histórico, não previsão |
| `socorro` (telefone de emergência) | portal oficial do país: gov.br, gob.pe, JNTO… | o número por **serviço** — não existe um número por país | lista multinacional pronta; é país a país, e nenhum dos três lidos em 10/12/2026 concede licença (usa-se `FATO_PUBLICADO`) |
| `socorro` | OpenStreetMap (`api.openstreetmap.org`; Overpass quando estiver de pé) | distância a hospital, farmácia, polícia, água potável | se o equipamento **existe** — dá se está **mapeado**, e a frase tem de dizer isso |
| `vulcao` | Smithsonian Global Volcanism Program | vulcões ativos e distância | *(ainda não usado pelo projeto; confira licença na origem)* |
| — | avisos consulares (Itamaraty, US State Dept, UK FCDO) | texto oficial por país | número; é texto. Cite entre aspas e atribua |

**Armadilha do nível 1:** as grades globais de multirrisco (NASA/SEDAC e parentes) têm
~4,6 km de resolução e camadas de 2000. Isso é maior que a sede de Mariana. Servem de pano
de fundo; **não servem como o número** de um relatório de viagem.

## Nível 2 — nacional oficial (hoje, Brasil)

| Categoria | Fonte | Dá | **Não** dá |
|---|---|---|---|
| `barragem` | ANM/SIGBM (`dados.anm.gov.br`, `app.anm.gov.br`), SNISB, PAEBM das mineradoras | barragem, nível de emergência, mancha, ZAS, ZSS | garantia de atualização; confira a data do boletim |
| `deslizamento` | Serviço Geológico do Brasil (`rigeo.sgb.gov.br`, `www.sgb.gov.br`) | setores de risco por nível | grão de lote; é setor |
| `clima` | INMET (`apiprevmet3.inmet.gov.br`, `apitempo.inmet.gov.br`) | aviso oficial, estação | — |
| `doenca` | SINAN / DATASUS | notificação por município | recorte por localidade dentro do município, em geral |
| `transito` | PRF (federais), DER-MG (estaduais) | acidente por trecho | via municipal |
| — | IBGE (`servicodados.ibge.gov.br`) | malha, população, divisão | risco |
| — | INPE (`terrabrasilis.dpi.inpe.br`, `dataserver-coids.inpe.br`) | queimada, focos | — |

**Fora do Brasil o nível 2 ainda não existe para nós.** Isso não é defeito a esconder: é
exatamente o que a lacuna `lacuna_barragem` declara na tela ("fora do Brasil ainda não
lemos esse dado").

## Nível 3 — campo nosso

Está no repositório, em `dados/mapa/`: 606 rotas de fuga (todas `validada_por: null`), 70
sirenes, 95 pontos de encontro, 8 ZAS, 10 manchas, 168 setores de deslizamento, 35
localidades. Consolidado de documento que ninguém mais consolidou.

Só cresce com trabalho de campo ou com contribuição validada. **Uma skill não cria nível 3.**
