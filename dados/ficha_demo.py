#!/usr/bin/env python3
"""
Monta uma "ficha de lugar" a partir de APIs publicas gratuitas, sem chave de acesso.
Prova de conceito da camada de dados do Sinal Verde.

Uso:  python3 ficha_demo.py 3146107          # codigo IBGE do municipio
      python3 ficha_demo.py 3146107 --json   # saida crua

Fontes (todas publicas, sem cadastro):
  IBGE Localidades      https://servicodados.ibge.gov.br/api/v1/localidades
  Open-Meteo Archive    https://archive-api.open-meteo.com   (reanalise ERA5)
  INMET Previsao        https://apiprevmet3.inmet.gov.br
  GBIF Occurrence       https://api.gbif.org
"""
import json, sys, urllib.request, urllib.parse, collections, statistics

UA = {"User-Agent": "sinalverde-ficha-demo/0.1 (projeto academico UFOP)"}
TIMEOUT = 60

def get(url, tentativas=3):
    """APIs publicas falham por limite de taxa e instabilidade. Sempre com retry."""
    import time
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=TIMEOUT))
        except Exception:
            if n == tentativas - 1:
                raise
            time.sleep(2 ** n)

MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

# fauna de interesse em saude publica -> nome que o morador usa
FAUNA = {
    "Bothrops":   "jararaca",
    "Crotalus":   "cascavel",
    "Micrurus":   "coral verdadeira",
    "Lachesis":   "surucucu",
    "Tityus":     "escorpiao amarelo/marrom",
    "Loxosceles": "aranha-marrom",
    "Phoneutria": "aranha-armadeira",
}

def municipio(cod):
    d = get(f"https://servicodados.ibge.gov.br/api/v1/localidades/municipios/{cod}")
    return {
        "codigo_ibge": d["id"],
        "nome": d["nome"],
        "uf": d["microrregiao"]["mesorregiao"]["UF"]["sigla"],
        "mesorregiao": d["microrregiao"]["mesorregiao"]["nome"],
    }

def clima(lat, lon, anos=10):
    """Normais locais calculadas da reanalise ERA5. Nao substitui a estacao do INMET."""
    fim = 2024; ini = fim - anos + 1
    u = ("https://archive-api.open-meteo.com/v1/archive"
         f"?latitude={lat}&longitude={lon}"
         f"&start_date={ini}-01-01&end_date={fim}-12-31"
         "&daily=temperature_2m_min,temperature_2m_max,precipitation_sum"
         "&timezone=America%2FSao_Paulo")
    dd = get(u)["daily"]
    mn, mx, pr = (collections.defaultdict(list) for _ in range(3))
    frio15 = collections.Counter(); frio10 = collections.Counter()
    for t, a, b, p in zip(dd["time"], dd["temperature_2m_min"],
                          dd["temperature_2m_max"], dd["precipitation_sum"]):
        m = int(t[5:7])
        if a is not None:
            mn[m].append(a)
            if a < 15: frio15[m] += 1
            if a < 10: frio10[m] += 1
        if b is not None: mx[m].append(b)
        if p is not None: pr[m].append(p)
    meses = []
    for m in range(1, 13):
        meses.append({
            "mes": MESES[m-1],
            "min_media": round(statistics.mean(mn[m]), 1),
            "max_media": round(statistics.mean(mx[m]), 1),
            "chuva_mm": round(sum(pr[m]) / anos),
            "noites_abaixo_15": round(frio15[m] / anos),
            "noites_abaixo_10": round(frio10[m] / anos, 1),
        })
    secos = [x["mes"] for x in meses if x["chuva_mm"] < 50]
    chuvosos = [x["mes"] for x in meses if x["chuva_mm"] >= 150]
    return {
        "periodo": f"{ini}-{fim}",
        "fonte": "Open-Meteo / reanalise ERA5",
        "minima_absoluta": round(min(v for v in dd["temperature_2m_min"] if v is not None), 1),
        "noites_abaixo_15_por_ano": sum(frio15.values()) // anos,
        "noites_abaixo_10_por_ano": sum(frio10.values()) // anos,
        "mes_mais_frio": min(meses, key=lambda x: x["min_media"])["mes"],
        "mes_mais_chuvoso": max(meses, key=lambda x: x["chuva_mm"])["mes"],
        "meses_secos": secos,
        "meses_chuvosos": chuvosos,
        "mensal": meses,
    }

def previsao(cod):
    """ATENCAO: a API do INMET muda de formato dentro da mesma resposta.
    Os dois primeiros dias vem divididos em manha/tarde/noite; do terceiro
    em diante vem um bloco unico. Qualquer parser tem que tratar os dois."""
    d = get(f"https://apiprevmet3.inmet.gov.br/previsao/{cod}")
    dias = d.get(str(cod), {})
    out = []
    for data, bloco in list(dias.items())[:5]:
        p = bloco.get("manha", bloco) if isinstance(bloco, dict) else {}
        if "resumo" not in p and isinstance(bloco, dict):
            p = next((v for v in bloco.values() if isinstance(v, dict)), {})
        out.append({"data": data, "resumo": p.get("resumo"),
                    "min": p.get("temp_min"), "max": p.get("temp_max"),
                    "nascer_do_sol": p.get("nascer"), "poente": p.get("ocaso")})
    return {"fonte": "INMET apiprevmet3", "dias": out}

def fauna(lat, lon, raio_graus=0.35):
    bb = (f"&decimalLatitude={lat-raio_graus},{lat+raio_graus}"
          f"&decimalLongitude={lon-raio_graus},{lon+raio_graus}")
    achados = []
    for genero, popular in FAUNA.items():
        u = (f"https://api.gbif.org/v1/occurrence/search?scientificName={genero}"
             f"&limit=300&hasCoordinate=true{bb}")
        try:
            d = get(u)
        except Exception:
            continue
        if d["count"] == 0:
            continue
        sp = collections.Counter(r.get("species") for r in d["results"] if r.get("species"))
        achados.append({"genero": genero, "nome_popular": popular,
                        "registros": d["count"],
                        "especies": [k for k, _ in sp.most_common(3)]})
    return {
        "fonte": "GBIF (registros de coleta cientifica)",
        "aviso": ("Ausencia de registro NAO significa ausencia do animal: mede esforco de "
                  "coleta, nao risco. Para risco real, usar notificacoes do SINAN."),
        "encontrados": sorted(achados, key=lambda x: -x["registros"]),
    }

# Provisorio: substituir pela malha territorial do IBGE (servicodados /malhas).
# ATENCAO: codigo errado aqui NAO da erro -- devolve dado plausivel da cidade
# errada. Conferir sempre contra /localidades/municipios/<cod> antes de usar.
CENTROIDES = {
    3146107: (-20.3856, -43.5035),  # Ouro Preto
    3140001: (-20.3778, -43.4160),  # Mariana
    3105400: (-19.9480, -43.4810),  # Barao de Cocais
}

ESPERADO = {3146107: "Ouro Preto", 3140001: "Mariana", 3105400: "Barao de Cocais"}

def _simples(txt):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", txt.lower())
                   if unicodedata.category(c) != "Mn")

def ficha(cod):
    cod = int(cod)
    m = municipio(cod)
    lat, lon = CENTROIDES.get(cod, (None, None))
    if lat is None:
        return {"municipio": m,
                "erro": f"centroide de {m['nome']} ({cod}) nao cadastrado neste demo"}
    # Trava contra o erro mais perigoso desta camada: um codigo trocado nao
    # levanta excecao -- devolve dado plausivel da cidade errada.
    esperado = ESPERADO.get(cod)
    if esperado and _simples(esperado) != _simples(m["nome"]):
        return {"municipio": m,
                "erro": (f"INCOERENCIA: o codigo {cod} e de '{m['nome']}', mas o "
                         f"centroide cadastrado para ele e de '{esperado}'")}
    f = {"municipio": m, "coordenadas": {"lat": lat, "lon": lon}}
    f["clima"] = clima(lat, lon)
    try:    f["previsao"] = previsao(cod)
    except Exception as e: f["previsao"] = {"erro": str(e)}
    f["fauna"] = fauna(lat, lon)
    return f

def imprimir(f):
    m = f["municipio"]; c = f["clima"]
    print(f"\n{'='*64}\n  FICHA DE LUGAR · {m['nome']} ({m['uf']})\n{'='*64}")
    print(f"\n[CLIMA]  {c['periodo']} · {c['fonte']}")
    print(f"  Mes mais frio: {c['mes_mais_frio']}  |  mais chuvoso: {c['mes_mais_chuvoso']}")
    print(f"  Noites abaixo de 15 C por ano: {c['noites_abaixo_15_por_ano']}")
    print(f"  Noites abaixo de 10 C por ano: {c['noites_abaixo_10_por_ano']}")
    print(f"  Minima registrada no periodo: {c['minima_absoluta']} C")
    print(f"  Estacao seca: {', '.join(c['meses_secos']) or '-'}")
    print(f"  Estacao chuvosa: {', '.join(c['meses_chuvosos']) or '-'}")
    print(f"\n  {'mes':<5}{'min':>7}{'max':>7}{'chuva':>8}{'<15C':>7}{'<10C':>7}")
    for x in c["mensal"]:
        print(f"  {x['mes']:<5}{x['min_media']:>6.1f}°{x['max_media']:>6.1f}°"
              f"{x['chuva_mm']:>6}mm{x['noites_abaixo_15']:>7}{x['noites_abaixo_10']:>7}")
    p = f.get("previsao", {})
    if p.get("dias"):
        print(f"\n[PREVISAO]  {p['fonte']}")
        for d in p["dias"]:
            sol = f"  (sol {d['nascer_do_sol']}-{d['poente']})" if d.get("nascer_do_sol") else ""
            print(f"  {d['data']}  {str(d['min']):>3}-{str(d['max']):<3}C  {d['resumo']}{sol}")
    fa = f["fauna"]
    print(f"\n[FAUNA DE INTERESSE EM SAUDE]  {fa['fonte']}")
    if fa["encontrados"]:
        for a in fa["encontrados"]:
            print(f"  {a['nome_popular']:<26} {a['registros']:>4} reg.  {', '.join(a['especies'])}")
    else:
        print("  nenhum registro na area")
    print(f"\n  ! {fa['aviso']}")
    print(f"\n{'-'*64}\n  DEMONSTRACAO · dados de fontes publicas, nao validados")
    print(f"  pela Defesa Civil. Em emergencia real, siga a sirene e as")
    print(f"  placas oficiais.\n{'-'*64}\n")

if __name__ == "__main__":
    cod = sys.argv[1] if len(sys.argv) > 1 else "3146107"
    f = ficha(cod)
    if "erro" in f:
        sys.exit(f"\n  x {f['erro']}\n")
    if "--json" in sys.argv:
        print(json.dumps(f, ensure_ascii=False, indent=2))
    else:
        imprimir(f)
