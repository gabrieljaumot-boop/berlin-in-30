"""Refresh parks / forests / lakes in ber30/geo/berlin.json from OpenStreetMap (Overpass API).
Runs where Overpass is reachable (the photo bot on GitHub Actions: it runs this when the file photo-requests/GEO_UPDATE exists).
Usage: python -m ber30.geo_update        (writes ber30/geo/berlin.json keys "green" and "lakes"; © OpenStreetMap contributors, ODbL)"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); GEO = os.path.join(HERE, "geo", "berlin.json")
KX, KY = 67.8, 111.2
Q = """[out:json][timeout:300];
area["name"="Berlin"]["admin_level"="4"]->.b;
( way["natural"="water"](area.b); relation["natural"="water"](area.b);
  way["leisure"="park"](area.b); relation["leisure"="park"](area.b);
  way["landuse"="forest"](area.b); relation["landuse"="forest"](area.b);
  way["natural"="wood"](area.b); relation["natural"="wood"](area.b);
  way["leisure"="garden"]["garden:type"="botanical"](area.b); );
out geom;"""

def area_km2(r):
    a = 0
    for (y0, x0), (y1, x1) in zip(r, r[1:] + r[:1]): a += (x0 * KX) * (y1 * KY) - (x1 * KX) * (y0 * KY)
    return abs(a) / 2

def rdp(pts, eps):
    if len(pts) < 3: return pts
    (ay, ax), (by, bx) = pts[0], pts[-1]; dx, dy = (bx - ax) * KX, (by - ay) * KY; L = math.hypot(dx, dy) or 1e-9
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        py, px = pts[i]; d = abs(dy * (px - ax) * KX - dx * (py - ay) * KY) / L
        if d > dmax: dmax, idx = d, i
    if dmax > eps: return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]

def stitch(ways):
    """Join open member ways of a multipolygon into closed rings."""
    ways = [w[:] for w in ways if len(w) > 1]; rings = []
    while ways:
        cur = ways.pop(0)
        changed = True
        while cur[0] != cur[-1] and changed:
            changed = False
            for k, w in enumerate(ways):
                if w[0] == cur[-1]: cur += w[1:]
                elif w[-1] == cur[-1]: cur += w[::-1][1:]
                elif w[-1] == cur[0]: cur = w[:-1] + cur
                elif w[0] == cur[0]: cur = w[::-1][:-1] + cur
                else: continue
                ways.pop(k); changed = True; break
        if cur[0] == cur[-1] and len(cur) > 3: rings.append(cur)
    return rings

def kind(tags):
    return "lakes" if tags.get("natural") == "water" else "green"

def main():
    d = None
    for url in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
                "https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter"):
        r = subprocess.run(["curl", "-s", "-m", "400", "-A", "BerlinIn30-map/1.0", "--data-urlencode", "data=" + Q, url], capture_output=True)
        try: d = json.loads(r.stdout); break
        except ValueError: print("overpass failed at", url, r.stdout[:200]); import time; time.sleep(20)
    if d is None: raise RuntimeError("all Overpass endpoints failed")
    out = {"green": [], "lakes": []}
    for el in d["elements"]:
        t = el.get("tags", {})
        if el["type"] == "way" and el.get("geometry"):
            g = [(round(p["lat"], 5), round(p["lon"], 5)) for p in el["geometry"]]
            rings = [g] if g[0] == g[-1] else []
        elif el["type"] == "relation":
            mem = [[(round(p["lat"], 5), round(p["lon"], 5)) for p in m.get("geometry", [])] for m in el.get("members", []) if m.get("role") == "outer"]
            rings = stitch(mem)
        else: continue
        for g in rings:
            a = area_km2(g[:-1]); k = kind(t)
            if a < (0.04 if k == "lakes" else 0.12): continue
            s = rdp(g, 0.025)                                   # 25 m tolerance
            if len(s) >= 4: out[k].append((a, [list(p) for p in s[:-1]]))
    geo = json.load(open(GEO))
    for k in out:
        out[k].sort(key=lambda x: -x[0]); geo[k] = [p for _, p in out[k][:400 if k == "green" else 200]]
        print(k, len(geo[k]), "polygons,", sum(len(p) for p in geo[k]), "points")
    geo["credit"] = "Map data © OpenStreetMap contributors (ODbL); districts: Berlin open data"
    json.dump(geo, open(GEO, "w"), separators=(",", ":"))
    print("wrote", GEO, os.path.getsize(GEO) // 1024, "KB")

if __name__ == "__main__":
    main()
