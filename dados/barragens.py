#!/usr/bin/env python3
"""Barragens de Ouro Preto e Mariana, do SNISB (ANA).

Fonte: servico ArcGIS publico da Agencia Nacional de Aguas.
  portal1.snirh.gov.br/server/rest/services/SNISB/Barragens_SNISB/MapServer/0

Sem chave, sem cadastro. So biblioteca padrao.

ARMADILHAS DESTA FONTE, aprendidas na marra:

1. DESCRICAOUF vem como "Minas Gerais", nao "MINAS GERAIS". Um WHERE com
   igualdade em caixa alta devolve ZERO sem dar erro. Por isso UPPER() em tudo.

2. ING_NM_MUNICIPIO aparece em DUAS caixas no mesmo banco -- "OURO PRETO" e
   "Ouro Preto" sao registros diferentes. Sem UPPER() voce perde metade.

3. Varios nomes vem com tabulacao no fim ("NATIVIDADE\t\t"). Sempre .strip().

4. NIVEL_PERIGO esta VAZIO para todas as barragens. O nivel de emergencia
   (NE1/NE2/NE3) NAO esta aqui -- esta no SIGBM da ANM. Nao confundir com
   CATEGORIA_RISCO, que e outra coisa.

5. POSSUI_PAE vazio significa "nao declarado no SNISB", e NAO
   "nao tem plano". Dizer a segunda coisa seria acusacao sem prova.
"""
import json
import time
import urllib.parse
import urllib.request

BASE = ("https://portal1.snirh.gov.br/server/rest/services"
        "/SNISB/Barragens_SNISB/MapServer/0/query")

# UPPER() nos dois lados: ver armadilhas 1 e 2 no topo.
WHERE = ("(UPPER(ING_NM_MUNICIPIO)='OURO PRETO' "
         "OR UPPER(ING_NM_MUNICIPIO)='MARIANA') "
         "AND UPPER(DESCRICAOUF)='MINAS GERAIS'")

CAMPOS = [
    "BAR_NM_NOME", "ING_NM_MUNICIPIO", "NM_EMPREENDEDOR", "USO_PRINCIPAL",
    "TIPO_MATERIAL", "FASE_DE_VIDA", "CATEGORIA_RISCO", "DANO_POTENCIAL",
    "BAR_DS_CLASSE", "POSSUI_PAE", "POSSUI_PLANO_SEGURANCA",
    "REGULADA_PELO_PNSB", "BAR_NU_ALT_MAX_BASE_FUNDACAO",
    "BAR_NU_CAP_TOTAL_RESERV", "ORG_NM_ORGANIZACAO", "ING_NM_CORPOHIDRICO",
]


def get(url, tentativas=3):
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if n == tentativas - 1:
                raise
            time.sleep(2 ** n)


def baixar():
    q = urllib.parse.urlencode({
        "where": WHERE,
        "outFields": ",".join(CAMPOS),
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    })
    return get(BASE + "?" + q)


def limpar(bruto):
    """Normaliza e descarta o que nao tem coordenada."""
    saida = []
    for f in bruto.get("features", []):
        g = f.get("geometry") or {}
        c = g.get("coordinates")
        if not c or len(c) != 2:
            continue
        p = f["properties"]
        d = {}
        for k, v in p.items():
            d[k] = v.strip() if isinstance(v, str) else v   # armadilha 3
        d["lon"], d["lat"] = round(c[0], 6), round(c[1], 6)
        saida.append(d)
    # Mesmo nome e mesma coordenada = registro duplicado da fonte.
    vistos, unicos = set(), []
    for d in saida:
        chave = (d.get("BAR_NM_NOME"), d["lon"], d["lat"])
        if chave in vistos:
            continue
        vistos.add(chave)
        unicos.append(d)
    unicos.sort(key=lambda d: (d.get("ING_NM_MUNICIPIO", "").upper(),
                               d.get("BAR_NM_NOME") or ""))
    return unicos


if __name__ == "__main__":
    dados = limpar(baixar())
    print(f"{len(dados)} barragens")
    alto = [d for d in dados if d.get("DANO_POTENCIAL") == "Alto"]
    print(f"  {len(alto)} com dano potencial ALTO")
    print(f"  {len([d for d in alto if d.get('POSSUI_PAE') != 'Sim'])} "
          f"destas sem PAE declarado no SNISB")
    with open("barragens-op-mariana.json", "w", encoding="utf-8") as fh:
        json.dump(dados, fh, ensure_ascii=False, indent=1)
    print("-> dados/barragens-op-mariana.json")
