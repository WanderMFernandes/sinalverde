# -*- coding: utf-8 -*-
"""Escuta no Bluesky: o teste, o veredito e o código que fica.

O LINK QUE O DONO MANDOU GUARDAR
    https://bsky.network/docs/jetstream/

O Jetstream entrega o AT Protocol inteiro como JSON por um WebSocket,
sem chave e sem cadastro. É a API de rede social mais aberta que
existe hoje. A pergunta não era se dá para ler -- era se o que passa
por ali serve ao Sinal Verde.

O QUE FOI MEDIDO, EM 30/12/2026, NESTE AMBIENTE
-----------------------------------------------
90 segundos do firehose inteiro, sem filtro de assunto:

    posts                      4.394    100,00%    175.709/h
    em português                 534     12,15%     21.354/h
    citam um risco                 3      0,07%        120/h
    citam um lugar do banco        5      0,11%        200/h
    LUGAR + RISCO juntos           0      0,00%          0/h

Os cinco "lugares" eram todos *paris*, e nenhum falava de viagem.

E a porta de trás, que seria a certa para acervo em vez de evento ao
vivo: `app.bsky.feed.searchPosts` responde **403** sem autenticação,
com página de bloqueio. `getProfile` e `searchActors` respondem 200 --
quem fecha a busca é o Bluesky, não o proxy daqui.

AS CONTAS OFICIAIS, QUE SERIAM O USO LEGÍTIMO
----------------------------------------------
O Jetstream filtra por conta (`wantedDids`), então um feed de órgão
oficial seria Nível 2, não boato. Procurei:

    inmet.bsky.social              3 posts, o último de 03/09/2024
    defesacivilsp.bsky.social     11 posts
    defesacivilbra.bsky.social  3.653 posts, ativa até 27/10/2026
    (Defesa Civil de MG)        não existe
    (Prefeitura de Ouro Preto)  não existe

O INMET abriu a conta e abandonou em três dias. A única viva é a
Defesa Civil Nacional -- e o conteúdo dela é institucional: convite
para live, prazo de formulário, divulgação de painel. **Não é alerta
operacional por município**, que é o que o app precisaria.

O VEREDITO
----------
**Não entra como fonte.** Nem ao vivo (densidade zero), nem por
acervo (403), nem por conta oficial (as que importam não existem).
Isso não é defeito do Jetstream: é tamanho de rede. O Bluesky não é
onde o brasileiro fala de Ouro Preto.

E ISSO NÃO FOI TEMPO PERDIDO -- O TESTE DEU TRÊS COISAS
--------------------------------------------------------
1. `dados/websocket_min.py`: WebSocket em stdlib pura, atravessando o
   proxy. O repositório inteiro é stdlib e roda com `python3 -I`; se
   amanhã uma fonte oficial publicar por WebSocket, já está resolvido.

2. A prova de que o contrato da escuta funciona com fonte hostil. Ver
   `_PROIBIDAS` abaixo: aqui o autor e o texto não são guardados nunca
   -- nem em memória além do laço. Post de rede social é a fonte mais
   perigosa que existe para este projeto, porque um feed sobre
   segurança de bairro é um mapa de crime construído por boato, e o
   `docs/33` proíbe isso desde o primeiro dia.

3. O ACHADO QUE VALEU A VIAGEM. Num post da Defesa Civil Nacional:

       "Alertas oficiais: SMS: CEP para 40199 ·
        WhatsApp: 'Olá' para (61) 2034-4611 · Emergência: 193 e 199"

   O app não pode mandar alerta próprio (docs/41). Mas pode ENSINAR a
   pessoa a assinar o alerta oficial -- que é a mesma utilidade sem
   nenhum dos riscos. O post foi tratado como PAUTA e conferido na
   fonte: gov.br/mcom confirma o 40199, o WhatsApp, os comandos
   CONSULTAR/SAIR/AJUDA, e o Cell Broadcast que nem cadastro exige.

   Post -> pauta -> fonte oficial -> afirmação. O ciclo que o docs/42
   desenhou, rodando pela primeira vez de ponta a ponta.

COMO RODAR DE NOVO
    python3 -I dados/escuta_bluesky.py [segundos]
"""

import collections
import json
import os
import re
import sys
import time
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import websocket_min as WS

HOST = "jetstream1.us-east.bsky.network"
CAMINHO = ("/xrpc/network.bsky.jetstream.subscribeEvents"
           "?collections=app.bsky.feed.post&kinds=commit")

# A TRAVA, igual à de escuta.py e pelo mesmo motivo (docs/42 H.2).
# Aqui ela é mais estreita ainda: numa rede social o autor é uma
# pessoa, então `did`, `handle` e `texto` entram na lista. O que sai
# deste módulo é contagem e termo -- nunca quem disse, nunca o que
# disse com as palavras dele.
_PROIBIDAS = {"numero", "unidade", "nivel", "validada_por", "licenca",
              "did", "handle", "autor", "texto", "uri", "cid"}

LUGARES = ["ouro preto", "mariana", "catas altas", "boa viagem",
           "capitolio", "brumadinho", "petropolis", "manaus", "kyoto",
           "cusco", "reykjavik", "bangkok", "marrakech", "ushuaia"]

RISCOS = {
    "barragem": ["barragem", "rejeito", "sirene", "dique"],
    "calor": ["onda de calor", "sensacao termica"],
    "chuva": ["alagou", "alagamento", "enchente", "deslizamento",
              "desabou", "temporal", "chuva forte"],
    "bicho": ["cobra", "tubarao", "escorpiao"],
    "trilha": ["trilha", "cachoeira", "travessia"],
}

_PT = re.compile(r"\b(que|nao|uma|com|para|voce|mais|muito|hoje|gente"
                 r"|ainda|porque|tambem|quando|sobre)\b")


def sem_acento(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def confere(saida):
    """Para o script se algum campo proibido tiver entrado."""
    sobra = set(saida) & _PROIBIDAS
    if sobra:
        raise SystemExit("campo proibido na saida da escuta: %s"
                         % ", ".join(sorted(sobra)))
    return saida


def escuta(segundos=60):
    """Conta. Só conta. O texto morre dentro do laço."""
    c = collections.Counter()
    termos = collections.Counter()
    lugares = collections.Counter()
    s, sobra = WS.conecta(HOST, CAMINHO)
    t0 = time.time()
    try:
        for quadro in WS.quadros(s, sobra, segundos):
            try:
                ev = json.loads(quadro).get("payload") or {}
            except ValueError:
                continue
            if ev.get("operation") != "create":
                continue
            c["posts"] += 1
            reg = ev.get("record") or {}
            texto = reg.get("text") or ""
            if not texto:
                continue
            t = sem_acento(texto)
            idiomas = reg.get("langs") or []
            if any(str(x).lower().startswith("pt") for x in idiomas) \
                    or _PT.search(t):
                c["portugues"] += 1
            achou_l = [L for L in LUGARES if L in t]
            achou_r = [p for ps in RISCOS.values() for p in ps if p in t]
            if achou_l:
                c["com_lugar"] += 1
                for L in achou_l:
                    lugares[L] += 1
            if achou_r:
                c["com_risco"] += 1
                for p in achou_r:
                    termos[p] += 1
            if achou_l and achou_r:
                c["lugar_e_risco"] += 1
            # `texto`, `reg` e `ev` saem de escopo aqui. Nada deles fica.
    finally:
        s.close()
    return confere({
        "segundos": round(time.time() - t0, 1),
        "contagem": dict(c),
        "termos_de_risco": dict(termos.most_common(10)),
        "lugares_citados": dict(lugares.most_common(10)),
        "fonte": "Jetstream (AT Protocol), firehose publico, agregado",
        "capturado_em": time.strftime("%Y-%m-%d"),
    })


if __name__ == "__main__":
    seg = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    d = escuta(seg)
    print(json.dumps(d, ensure_ascii=False, indent=1))
    n = d["contagem"].get("posts", 0)
    cruz = d["contagem"].get("lugar_e_risco", 0)
    print("\n-> %d posts em %.0f s; %d cruzamentos lugar+risco."
          % (n, d["segundos"], cruz))
    if not cruz:
        print("   Confirma o veredito do cabecalho: densidade zero.")
