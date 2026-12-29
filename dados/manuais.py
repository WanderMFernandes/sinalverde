# -*- coding: utf-8 -*-
"""OS MANUAIS DE SITUAÇÃO — "se você for à praia / à trilha / lá".

O pedido que criou este arquivo, do dono do projeto:

    "seria bom bem na pagina principal ter as principais ideias tipo, a
    praia com simbolo de tubarao PERIGO, trilha COBRA, caso seja picado
    faça isso isso isso, se for na trilha vai de calça grossa, etc"

O formato que ele descreve é: **situação → símbolo → o que fazer**. Não
é uma lista de riscos; é uma lista de respostas, cada uma presa a uma
situação em que a pessoa reconhece que está.

AS REGRAS QUE ESTE ARQUIVO OBEDECE, e que não são negociáveis:

1. **Nenhum passo é invenção nossa.** Cada manual carrega `fonte`, e
   cada passo que é conduta de saúde sai de material do Ministério da
   Saúde. Um app que inventa procedimento em picada de cobra mata.

2. **Todo manual de saúde leva o rodapé** "isto não substitui
   atendimento médico — ligue 192" (docs/44). Está em `rodape` e o
   desenho não pode omiti-lo.

3. **A palavra "seguro" não aparece sobre lugar nenhum**, nem negada
   por engano. Os números dizem o que aconteceu, não o que vai
   acontecer.

4. **O número vem do banco**, não daqui. `numero_de` nomeia a chave em
   telas.json de onde o desenho tira a cifra: assim a página não pode
   mentir um número que o banco corrigiu.

5. **O que o manual NÃO sabe é dito.** Onde há lacuna, ela aparece no
   próprio cartão, no mesmo tamanho do resto.

A ORDEM DOS PASSOS É CONTEÚDO. Em picada de cobra, "lave com água e
sabão" vem antes de "mantenha o membro no alto", que vem antes de
"ligue 192", porque é a ordem da conduta. Reordenar para caber no
desenho seria alterar a orientação médica.
"""
import io
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SITE = os.path.join(RAIZ, "site")

MS = "Ministério da Saúde"
RODAPE_SAUDE = ("Isto não substitui atendimento médico — ligue 192.")

# Palavra inteira, acento incluído. "segurança" NÃO casa, e não deve:
# é substantivo de outra coisa. "seguro" dito de um lugar, sim.
PROIBIDA = re.compile(r"\bsegur[oa]s?\b", re.IGNORECASE)


def manuais():
    """Os quatro manuais de situação, na ordem em que a porta os mostra.

    A ordem é a do reconhecimento, não a da gravidade: praia e trilha
    primeiro porque são as duas situações em que mais gente se põe sem
    pensar que está numa situação.
    """
    return [
        {
            "chave": "praia",
            "mapa": "praia",
            "mapa_diz": "O s\u00edmbolo fica sobre a praia inteira: a s\u00e9rie "
                        "tem ano e atividade, n\u00e3o o ponto de cada caso.",
            "icone": "tubarao",
            "cor": "frio",
            "quando": "Se você for à praia",
            "onde": "Boa Viagem, Recife",
            "titulo": "Tubarão",
            "numero_de": "tubarao.total",
            "numero_diz": "incidentes registrados desde 1992",
            "apoio_de": "tubarao.maior_sequencia_sem.anos",
            "apoio_diz": "anos seguidos sem incidente, de 2014 a 2025",
            "passos": [
                ("Respeite a bandeira e a placa",
                 "O aviso do Comitê está na areia, não no celular."),
                ("Não entre em água turva nem na boca de rio",
                 "São as duas condições que a série concentra."),
                ("Nada de nadar ao amanhecer e ao anoitecer",
                 "A baixa visibilidade é o fator mais citado."),
                ("Tirou sangue? Saia da água",
                 "Corte, menstruação, peixe recém-pescado na mão."),
            ],
            "nunca": None,
            "lacuna": ("Ninguém publica a contagem por horário do dia. "
                       "Temos o ano e a atividade, não a hora."),
            "fonte": "Comitê Estadual de Monitoramento de Incidentes com "
                     "Tubarões (CEMIT) — série de ocorrências",
            "rodape": None,
            "leva_a": "ficha.html",
        },
        {
            "chave": "trilha_roupa",
            "mapa": "trilha",
            "mapa_diz": "Tra\u00e7ado colaborativo do OpenStreetMap \u2014 n\u00e3o \u00e9 "
                        "o mapa oficial do parque.",
            "icone": "bota",
            "cor": "marca",
            "quando": "Se você for à trilha",
            "onde": "Pico do Itacolomi, Ouro Preto",
            "titulo": "Vá de calça e bota",
            "numero_de": "trilha.subida_m",
            "numero_diz": "metros de subida, de 1470 a 1761 m",
            "apoio_de": "trilha.publicado_km",
            "apoio_diz": "km de percurso publicados pelo IEF",
            "passos": [
                ("Calça comprida e grossa, não bermuda",
                 "A perna é onde a maioria das picadas acontece."),
                ("Bota ou tênis de solado firme, cano alto",
                 "Cobre o tornozelo, que é o resto das picadas."),
                ("Olhe onde põe o pé e a mão",
                 "Pedra, tronco caído e fresta: não enfie a mão."),
                ("Saia cedo — e não depois das 11h",
                 "Regra do parque, por questões de segurança."),
            ],
            "nunca": None,
            "lacuna": ("Ninguém publica quais serpentes ocorrem nesta "
                       "trilha. Não vamos inventar a lista."),
            "fonte": "IEF — Parque Estadual do Itacolomi; subida medida "
                     "por nós na grade de elevação",
            "rodape": None,
            "leva_a": "maquete/manuais.html",
        },
        {
            "chave": "picada",
            "mapa": "picada",
            "mapa_diz": "Em azul, os 570 munic\u00edpios de Minas sem unidade "
                        "nenhuma. Apagados, os 172 que tratam.",
            "icone": "cobra",
            "cor": "aviso",
            "quando": "Se você for picado",
            "onde": "Em qualquer lugar do Brasil",
            "titulo": "Quatro coisas, nesta ordem",
            "numero_de": None,
            "numero_diz": None,
            "apoio_de": None,
            "apoio_diz": None,
            "passos": [
                ("Lave com água e sabão",
                 "Só isso. Nada de torniquete, corte ou sucção."),
                ("Mantenha o membro no alto",
                 "Acima do nível do coração, parado."),
                ("Ligue 192 e vá ao soro",
                 "O soro não está em todo hospital."),
                ("Fotografe a cobra de longe",
                 "Só se der para fazer sem risco. Não tente pegar."),
            ],
            "nunca": ("Torniquete, corte, sucção, gelo, café nem folha "
                      "de planta na ferida."),
            "lacuna": None,
            "fonte": "Passos conforme o %s" % MS,
            "rodape": RODAPE_SAUDE,
            "leva_a": "maquete/manuais.html",
        },
        {
            "chave": "barragem",
            "mapa": "barragem",
            "mapa_diz": "A mancha do PAEBM, publicada pela empresa: alcance "
                        "calculado, n\u00e3o previs\u00e3o.",
            "icone": "sirene",
            "cor": "perigo",
            "quando": "Se a sirene tocar",
            "onde": "Antônio Pereira, Ouro Preto",
            "titulo": "Suba. Não pegue o carro",
            # A redação sai do banco, do campo `como_dizer`, e não
            # daqui: docs/41 proíbe transformar "+4 m" em "seguro", e
            # a frase correta já está guardada uma vez só, no dado.
            "numero_de": "barragem.margem.metros",
            "numero_diz_de": "barragem.margem.como_dizer",
            "numero_diz": None,
            "apoio_de": "barragem.sirene.mais_perto_m",
            "apoio_diz": "metros até a sirene mais próxima",
            "passos": [
                ("Vá a pé, para cima, pela rota marcada",
                 "O carro trava a via de quem vem atrás."),
                ("Não volte para buscar nada",
                 "Nem documento, nem animal, nem pessoa — avise."),
                ("Siga a sirene e a Defesa Civil",
                 "O que o celular diz vem depois, não antes."),
                ("Ligue 199 se estiver em risco",
                 "Defesa Civil. O 193 é o Corpo de Bombeiros."),
            ],
            "nunca": None,
            "lacuna": ("Nada aqui foi validado pela Defesa Civil. Em "
                       "emergência real, siga a orientação dela e a sirene."),
            "fonte": "Mancha de inundação do PAEBM, publicada pela "
                     "empresa; altura medida por nós na grade de elevação",
            "rodape": None,
            "leva_a": "mapa.html",
        },
    ]


def confere(ms):
    """Barra o que as regras da casa não deixam passar.

    Não é teste: é a porta. Um manual que não obedece não vira HTML,
    porque um erro aqui é conduta errada na tela de alguém.
    """
    erros = []
    for m in ms:
        onde = m["chave"]
        if not m.get("fonte"):
            erros.append("%s: sem fonte" % onde)
        if not m.get("passos"):
            erros.append("%s: sem passos" % onde)
        texto = " ".join(
            [m.get("titulo", ""), m.get("quando", ""), m.get("lacuna") or ""]
            + [a + " " + b for a, b in m["passos"]])
        # A palavra proibida (docs/41: "seguro" só pode existir sendo
        # negada). Por PALAVRA INTEIRA, com \b: a primeira versão
        # procurava a sequência de letras e reprovou "por questões de
        # segurança", que é citação literal da regra do parque e não
        # afirma coisa alguma sobre o lugar. Um teste que reprova a
        # fonte oficial é um teste que vai ser desligado.
        achada = PROIBIDA.search(texto)
        if achada:
            erros.append("%s: usa a palavra \"%s\"" % (onde, achada.group(0)))
        # Conduta de saúde sem o rodapé é o erro mais caro do conjunto.
        if m["chave"] in ("picada",) and m.get("rodape") != RODAPE_SAUDE:
            erros.append("%s: manual de saúde sem o rodapé do 192" % onde)
    return erros


def resolve(banco, chave):
    """Um caminho com pontos, resolvido no banco. Sem chave, devolve None."""
    if not chave:
        return None
    no = banco
    for parte in chave.split("."):
        if not isinstance(no, dict) or parte not in no:
            raise KeyError("manuais: o banco não tem %r" % chave)
        no = no[parte]
    return no


def monta():
    """Os manuais com os números já resolvidos, prontos para o HTML."""
    caminho = os.path.join(SITE, "maquete", "dados", "telas.json")
    with io.open(caminho, encoding="utf-8") as f:
        banco = json.load(f)

    ms = manuais()
    erros = confere(ms)
    if erros:
        raise SystemExit("manuais barrados:\n  " + "\n  ".join(erros))

    saida = []
    for m in ms:
        copia = dict(m)
        copia["numero"] = resolve(banco, m.get("numero_de"))
        copia["apoio"] = resolve(banco, m.get("apoio_de"))
        # A frase do número também pode vir do banco: é o caso da
        # barragem, onde a redação é obrigatória e já está guardada lá.
        if m.get("numero_diz_de"):
            copia["numero_diz"] = resolve(banco, m["numero_diz_de"])
        saida.append(copia)
    return saida


if __name__ == "__main__":
    for m in monta():
        print("%-14s %-24s %s" % (m["chave"], m["titulo"],
                                  m.get("numero") if m.get("numero") is not None else "—"))
    print("\n%d manuais, todos com fonte." % len(monta()))
