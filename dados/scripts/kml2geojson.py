#!/usr/bin/env python3
"""KML -> GeoJSON por camada, guardando o caminho de pastas.
Uso: kml2geojson.py <doc.kml> <dir_saida> [--index-only]
Streaming (iterparse) porque o doc.kml tem dezenas de MB.
"""
import json, os, re, sys
import xml.etree.ElementTree as ET

KML = "{http://www.opengis.net/kml/2.2}"

def tag(e):
    return e.tag.split("}")[-1]

def coords(text):
    out = []
    for tok in text.split():
        p = tok.split(",")
        if len(p) >= 2:
            try:
                out.append([round(float(p[0]), 6), round(float(p[1]), 6)])
            except ValueError:
                pass
    return out

def geom_of(pm):
    """Retorna (tipo, coordenadas) no formato GeoJSON."""
    polys = []
    for poly in pm.iter(KML + "Polygon"):
        rings = []
        for ob in poly.iter(KML + "outerBoundaryIs"):
            for c in ob.iter(KML + "coordinates"):
                if c.text: rings.append(coords(c.text))
        for ib in poly.iter(KML + "innerBoundaryIs"):
            for c in ib.iter(KML + "coordinates"):
                if c.text: rings.append(coords(c.text))
        rings = [r for r in rings if len(r) >= 4]
        if rings: polys.append(rings)
    if polys:
        if len(polys) == 1: return "Polygon", polys[0]
        return "MultiPolygon", polys

    lines = []
    for ls in pm.iter(KML + "LineString"):
        for c in ls.iter(KML + "coordinates"):
            if c.text:
                cs = coords(c.text)
                if len(cs) >= 2: lines.append(cs)
    if lines:
        if len(lines) == 1: return "LineString", lines[0]
        return "MultiLineString", lines

    pts = []
    for pt in pm.iter(KML + "Point"):
        for c in pt.iter(KML + "coordinates"):
            if c.text:
                cs = coords(c.text)
                if cs: pts.append(cs[0])
    if pts:
        if len(pts) == 1: return "Point", pts[0]
        return "MultiPoint", pts
    return None, None

def desc_fields(pm):
    """A ExtendedData / description do ArcGIS vem como tabela HTML. Extrai pares."""
    d = {}
    for ed in pm.iter(KML + "SimpleData"):
        k = ed.get("name")
        if k and ed.text: d[k] = ed.text.strip()
    for ed in pm.iter(KML + "Data"):
        k = ed.get("name")
        v = ed.find(KML + "value")
        if k and v is not None and v.text: d[k] = v.text.strip()
    if not d:
        de = pm.find(KML + "description")
        if de is not None and de.text:
            for m in re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>\s*<t[dh][^>]*>(.*?)</t[dh]>",
                                 de.text, re.S | re.I):
                k = re.sub(r"<[^>]+>", "", m.group(1)).strip()
                v = re.sub(r"<[^>]+>", "", m.group(2)).strip()
                if k and v and len(k) < 60: d[k] = v
    return d

def slug(s):
    parts = [x.strip() for x in s.split("/")][1:]      # tira o nome do Document
    s = "--".join(parts) if parts else s
    s = s.replace("ã","a").replace("á","a").replace("â","a").replace("é","e")
    s = s.replace("ê","e").replace("í","i").replace("ó","o").replace("õ","o")
    s = s.replace("ú","u").replace("ç","c").replace("Ã","a").replace("É","e")
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:90] or "sem-nome"

def main():
    src, outdir = sys.argv[1], sys.argv[2]
    index_only = "--index-only" in sys.argv
    os.makedirs(outdir, exist_ok=True)

    layers = {}          # caminho -> lista de features
    stack = []           # pilha de nomes de Folder
    pending_name = None

    for ev, el in ET.iterparse(src, events=("start", "end")):
        t = tag(el)
        if ev == "start":
            if t in ("Folder", "Document"):
                stack.append(None)          # nome chega depois
            continue
        # ev == end
        if t == "name":
            # nome do Folder/Document mais recente ainda sem nome
            parent_is_folder = False
            if stack and stack[-1] is None:
                stack[-1] = (el.text or "").strip()
            continue
        if t == "Placemark":
            gt, gc = geom_of(el)
            nm = el.find(KML + "name")
            nm = (nm.text or "").strip() if nm is not None else ""
            path = " / ".join([s for s in stack if s])
            if gt:
                props = {"nome": nm, "camada": path}
                props.update(desc_fields(el))
                layers.setdefault(path, []).append(
                    {"type": "Feature",
                     "properties": props,
                     "geometry": {"type": gt, "coordinates": gc}})
            el.clear()
            continue
        if t in ("Folder", "Document"):
            if stack: stack.pop()
            el.clear()

    idx = []
    for path, feats in sorted(layers.items()):
        kinds = {}
        for f in feats:
            kinds[f["geometry"]["type"]] = kinds.get(f["geometry"]["type"], 0) + 1
        idx.append({"camada": path, "n": len(feats), "geometrias": kinds})
        if not index_only:
            fn = os.path.join(outdir, slug(path) + ".geojson")
            with open(fn, "w", encoding="utf-8") as fh:
                json.dump({"type": "FeatureCollection", "features": feats},
                          fh, ensure_ascii=False)
    with open(os.path.join(outdir, "_indice.json"), "w", encoding="utf-8") as fh:
        json.dump(idx, fh, ensure_ascii=False, indent=1)
    for e in idx:
        print(f'{e["n"]:6d}  {e["geometrias"]}  {e["camada"]}')

main()
