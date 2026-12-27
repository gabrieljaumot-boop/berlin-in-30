"""Build ber30/geo/berlin_city.npz, the data behind the big illustrated Berlin map (ber30/bigmap.py).
Only needed to refresh the data; daily reels just read the .npz.
Source: Overture Maps (buildings, base, transportation: mostly OpenStreetMap, ODbL), read straight from its public S3 bucket. U-Bahn and S-Bahn: ber30/geo/transit.json (VBB).
Usage:  pip install pyarrow shapely requests && python -m ber30.geodata [release, e.g. 2026-12-16.0]
        python -m ber30.geodata find "Berghain"      -> coordinates of any named place in Berlin"""
import concurrent.futures as cf, heapq, io, math, os, re, sys, unicodedata
import numpy as np
from .common import ROOT, CACHE

OUT = os.path.join(ROOT, "ber30/geo/berlin_city.npz")
S3 = "https://overturemaps-us-west-2.s3.amazonaws.com/"
CITY = (13.12, 52.41, 13.64, 52.61)      # full detail: trees, footpaths
WIDE = (12.80, 52.08, 14.00, 52.93)   # Brandenburg around it: every street, building, lake and field too, only drawn a little simpler (Gabriel, 27 Dec 2026: no visible difference to Berlin)
LON0, LAT0 = 13.40, 52.515
KX, KY = 111320 * math.cos(math.radians(LAT0)), 111270.0      # metres per degree
Q = 0.5                                                       # coordinates are stored in half metres

BEZIRK, ORTSTEIL = "locality", "macrohood"                    # how Overture files Berlin's 12 districts and 96 localities
_RW = "Südkreuz|Schöneberg|Innsbrucker Platz|Bundesplatz|Heidelberger Platz|Hohenzollerndamm|Halensee|Westkreuz|Messe Nord/ZOB|Westend"
_RE = "Ostkreuz|Frankfurter Allee|Storkower Straße|Landsberger Allee|Greifswalder Straße|Prenzlauer Allee|Schönhauser Allee"
_TUN = "Yorckstraße|Anhalter Bahnhof|Potsdamer Platz|Brandenburger Tor|Friedrichstraße|Oranienburger Straße|Nordbahnhof|Humboldthain|Gesundbrunnen|Bornholmer Straße"
_STB = "Westkreuz|Charlottenburg|Savignyplatz|Zoologischer Garten|Tiergarten|Bellevue|Hauptbahnhof|Friedrichstraße|Hackescher Markt|Alexanderplatz|Jannowitzbrücke|Ostbahnhof|Warschauer Straße|Ostkreuz"
_SPA = "Spandau|Stresow|Pichelsberg|Olympiastadion|Heerstraße|Messe Süd"; _KU = "Wittenbergplatz|Nollendorfplatz|Kurfürstenstraße|Gleisdreieck|Möckernbrücke|Hallesches Tor|Prinzenstraße|Kottbusser Tor|Görlitzer Bahnhof|Schlesisches Tor|Warschauer Straße"
METRO = {   # line colours and stations in order (branch services S26, S42, S45, S85 share these tracks)
    "U1": ((125, 173, 76), "Uhlandstraße|Kurfürstendamm|" + _KU),
    "U2": ((218, 66, 30), "Pankow|Vinetastraße|Schönhauser Allee|Eberswalder Straße|Senefelderplatz|Rosa-Luxemburg-Platz|Alexanderplatz|Klosterstraße|Märkisches Museum|Spittelmarkt|Hausvogteiplatz|Stadtmitte|Anton-Wilhelm-Amo-Straße|Potsdamer Platz|Mendelssohn-Bartholdy-Park|Gleisdreieck|Bülowstraße|Nollendorfplatz|Wittenbergplatz|Zoologischer Garten|Ernst-Reuter-Platz|Deutsche Oper|Bismarckstraße|Sophie-Charlotte-Platz|Kaiserdamm|Theodor-Heuss-Platz|Neu-Westend|Olympia-Stadion|Ruhleben"),
    "U3": ((22, 104, 61), "Krumme Lanke|Onkel Toms Hütte|Oskar-Helene-Heim|Freie Universität|Dahlem-Dorf|Podbielskiallee|Breitenbachplatz|Rüdesheimer Platz|Heidelberger Platz|Fehrbelliner Platz|Hohenzollernplatz|Spichernstraße|Augsburger Straße|" + _KU),
    "U4": ((240, 215, 34), "Nollendorfplatz|Viktoria-Luise-Platz|Bayerischer Platz|Rathaus Schöneberg|Innsbrucker Platz"),
    "U5": ((126, 83, 48), "Hauptbahnhof|Bundestag|Brandenburger Tor|Unter den Linden|Museumsinsel|Rotes Rathaus|Alexanderplatz|Schillingstraße|Strausberger Platz|Weberwiese|Frankfurter Tor|Samariterstraße|Frankfurter Allee|Magdalenenstraße|Lichtenberg|Friedrichsfelde|Tierpark|Biesdorf-Süd|Elsterwerdaer Platz|Wuhletal|Kaulsdorf-Nord|Kienberg|Cottbusser Platz|Hellersdorf|Louis-Lewin-Straße|Hönow"),
    "U6": ((140, 109, 171), "Alt-Tegel|Borsigwerke|Holzhauser Straße|Otisstraße|Scharnweberstraße|Kurt-Schumacher-Platz|Afrikanische Straße|Rehberge|Seestraße|Leopoldplatz|Wedding|Reinickendorfer Straße|Schwartzkopffstraße|Naturkundemuseum|Oranienburger Tor|Friedrichstraße|Unter den Linden|Stadtmitte|Kochstraße/Checkpoint Charlie|Hallesches Tor|Mehringdamm|Platz der Luftbrücke|Paradestraße|Tempelhof|Alt-Tempelhof|Kaiserin-Augusta-Straße|Ullsteinstraße|Westphalweg|Alt-Mariendorf"),
    "U7": ((82, 141, 186), "Rathaus Spandau|Altstadt Spandau|Zitadelle|Haselhorst|Paulsternstraße|Rohrdamm|Siemensdamm|Halemweg|Jakob-Kaiser-Platz|Jungfernheide|Mierendorffplatz|Richard-Wagner-Platz|Bismarckstraße|Wilmersdorfer Straße|Adenauerplatz|Konstanzer Straße|Fehrbelliner Platz|Blissestraße|Berliner Straße|Bayerischer Platz|Eisenacher Straße|Kleistpark|Yorckstraße|Möckernbrücke|Mehringdamm|Gneisenaustraße|Südstern|Hermannplatz|Rathaus Neukölln|Karl-Marx-Straße|Neukölln|Grenzallee|Blaschkoallee|Parchimer Allee|Britz-Süd|Johannisthaler Chaussee|Lipschitzallee|Wutzkyallee|Zwickauer Damm|Rudow"),
    "U8": ((34, 79, 134), "Wittenau|Rathaus Reinickendorf|Karl-Bonhoeffer-Nervenklinik|Lindauer Allee|Paracelsus-Bad|Residenzstraße|Franz-Neumann-Platz|Osloer Straße|Pankstraße|Gesundbrunnen|Voltastraße|Bernauer Straße|Rosenthaler Platz|Weinmeisterstraße|Alexanderplatz|Jannowitzbrücke|Heinrich-Heine-Straße|Moritzplatz|Kottbusser Tor|Schönleinstraße|Hermannplatz|Boddinstraße|Leinestraße|Hermannstraße"),
    "U9": ((243, 121, 29), "Osloer Straße|Nauener Platz|Leopoldplatz|Amrumer Straße|Westhafen|Birkenstraße|Turmstraße|Hansaplatz|Zoologischer Garten|Kurfürstendamm|Spichernstraße|Güntzelstraße|Berliner Straße|Bundesplatz|Friedrich-Wilhelm-Platz|Walther-Schreiber-Platz|Schloßstraße|Rathaus Steglitz"),
    "S41": ((162, 59, 30), _RW + "|Jungfernheide|Beusselstraße|Westhafen|Wedding|Gesundbrunnen|" + "|".join(_RE.split("|")[::-1]) + "|Treptower Park|Sonnenallee|Neukölln|Hermannstraße|Tempelhof|Südkreuz"),
    "S1": ((222, 77, 164), "Wannsee|Nikolassee|Schlachtensee|Mexikoplatz|Zehlendorf|Sundgauer Straße|Lichterfelde West|Botanischer Garten|Rathaus Steglitz|Feuerbachstraße|Friedenau|Schöneberg|Julius-Leber-Brücke|" + _TUN + "|Wollankstraße|Schönholz|Wilhelmsruh|Wittenau|Waidmannslust|Hermsdorf|Frohnau|Hohen Neuendorf|Birkenwerder|Borgsdorf|Lehnitz|Oranienburg"),
    "S2": ((0, 115, 52), "Blankenfelde|Mahlow|Lichtenrade|Schichauweg|Buckower Chaussee|Marienfelde|Attilastraße|Priesterweg|Südkreuz|" + _TUN + "|Pankow|Pankow-Heinersdorf|Blankenburg|Karow|Buch|Röntgental|Zepernick|Bernau-Friedenstal|Bernau"),
    "S25": ((0, 115, 52), "Teltow Stadt|Lichterfelde Süd|Osdorfer Straße|Lichterfelde Ost|Lankwitz|Südende|Priesterweg|Südkreuz|" + _TUN + "|Wollankstraße|Schönholz|Alt-Reinickendorf|Karl-Bonhoeffer-Nervenklinik|Eichborndamm|Tegel|Schulzendorf|Heiligensee|Hennigsdorf"),
    "S3": ((10, 76, 153), _SPA + "|" + _STB + "|Rummelsburg|Betriebsbahnhof Rummelsburg|Karlshorst|Wuhlheide|Köpenick|Hirschgarten|Friedrichshagen|Rahnsdorf|Wilhelmshagen|Erkner"),
    "S5": ((255, 89, 0), _STB + "|Nöldnerplatz|Lichtenberg|Friedrichsfelde Ost|Biesdorf|Wuhletal|Kaulsdorf|Mahlsdorf|Birkenstein|Hoppegarten|Neuenhagen|Fredersdorf|Petershagen Nord|Strausberg"),
    "S7": ((111, 78, 156), "Potsdam Hauptbahnhof|Babelsberg|Griebnitzsee|Wannsee|Nikolassee|Grunewald|" + _STB + "|Nöldnerplatz|Lichtenberg|Friedrichsfelde Ost|Springpfuhl|Poelchaustraße|Marzahn|Raoul-Wallenberg-Straße|Mehrower Allee|Ahrensfelde"),
    "S75": ((111, 78, 156), "Ostbahnhof|Warschauer Straße|Ostkreuz|Nöldnerplatz|Lichtenberg|Friedrichsfelde Ost|Springpfuhl|Gehrenseestraße|Hohenschönhausen|Wartenberg"),
    "S8": ((85, 168, 34), "Wildau|Zeuthen|Eichwalde|Grünau|Adlershof|Johannisthal|Schöneweide|Baumschulenweg|Plänterwald|Treptower Park|" + _RE + "|Bornholmer Straße|Pankow|Pankow-Heinersdorf|Blankenburg|Mühlenbeck-Mönchmühle|Schönfließ|Bergfelde|Hohen Neuendorf|Birkenwerder"),
    "S9": ((153, 39, 70), "Flughafen BER|Waßmannsdorf|Schönefeld|Grünbergallee|Altglienicke|Adlershof|Johannisthal|Schöneweide|Baumschulenweg|Plänterwald|Treptower Park|" + "|".join(_STB.split("|")[::-1][1:]) + "|" + "|".join(_SPA.split("|")[::-1])),
    "S46": ((195, 135, 55), "Königs Wusterhausen|Wildau|Zeuthen|Eichwalde|Grünau|Adlershof|Johannisthal|Schöneweide|Baumschulenweg|Köllnische Heide|Neukölln|Hermannstraße|Tempelhof|" + _RW),
    "S47": ((195, 135, 55), "Spindlersfeld|Oberspree|Schöneweide|Baumschulenweg|Köllnische Heide|Neukölln|Hermannstraße"),
}
ROAD = {"motorway": 0, "trunk": 0, "primary": 1, "secondary": 2, "tertiary": 3, "residential": 4, "living_street": 4, "unclassified": 4,
        "pedestrian": 5, "service": 6, "footway": 7, "path": 7, "steps": 7, "cycleway": 7, "track": 7}
AREA = {}   # (subtype or class) -> area kind
for kind, names in {"urban": "residential developed construction education medical transportation religious commercial retail industrial military",
                    "green": "park managed horticulture grass golf cemetery village_green", "forest": "forest shrub", "farm": "agriculture",
                    "sand": "sand", "plaza": "pedestrian plaza", "pitch": "pitch track stadium playground recreation_ground recreation"}.items():
    for n in names.split(): AREA[n] = kind
KINDS = ["urban", "farm", "forest", "green", "sand", "plaza", "pitch"]

def stop(s):
    """Station name without operator prefixes, brackets and "Berlin": "Berlin Südkreuz (Ringbahn)" -> "sudkreuz"."""
    s = re.sub(r"\s*\(.*?\)", "", s or "").strip(); s = re.sub(r"^(S\+U|S|U)\s+", "", s); s = re.sub(r"^(Berlin[ -]|Bahnhof )", "", s)
    return norm(re.sub(r"^Olympia-Stadion", "Olympiastadion", s)).replace("ß", "ss").replace("strasse", "str").replace("str.", "str")

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("’", "'"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

# ------------------------------------------------------------------ Overture download (only the row groups inside the box)
def _session():
    import requests
    s = requests.Session(); s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=64, max_retries=4)); return s

def fetch(theme, typ, bb, rel, columns=None):
    import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    S = _session(); files, tok = [], None
    while True:
        p = {"list-type": "2", "prefix": f"release/{rel}/theme={theme}/type={typ}/"}
        if tok: p["continuation-token"] = tok
        r = S.get(S3, params=p).text
        files += [(k, int(n)) for k, n in re.findall(r"<Key>(.*?)</Key>.*?<Size>(\d+)</Size>", r)]
        m = re.search(r"<NextContinuationToken>(.*?)</", r)
        if not m: break
        tok = m[1]
    if not files: sys.exit(f"No data for release {rel} (Overture keeps only the last two releases; see https://docs.overturemaps.org)")
    class Remote(io.RawIOBase):
        def __init__(s, k, n): s.k, s.n, s.p = k, n, 0
        def seekable(s): return True
        def readable(s): return True
        def tell(s): return s.p
        def seek(s, o, w=0): s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
        def read(s, n=-1):
            if n < 0: n = s.n - s.p
            if n == 0: return b""
            r = S.get(S3 + s.k, headers={"Range": f"bytes={s.p}-{s.p + n - 1}"}); r.raise_for_status()
            s.p += len(r.content); return r.content
        def readinto(s, b): d = s.read(len(b)); b[:len(d)] = d; return len(d)
    def one(a):
        f = pq.ParquetFile(Remote(*a)); md = f.metadata
        col = {md.schema.column(i).path: i for i in range(md.num_columns)}; rg = []
        for g in range(md.num_row_groups):
            st = {c: md.row_group(g).column(col["bbox." + c]).statistics for c in ("xmin", "xmax", "ymin", "ymax")}
            if st["xmin"].min <= bb[2] and st["xmax"].max >= bb[0] and st["ymin"].min <= bb[3] and st["ymax"].max >= bb[1]: rg.append(g)
        if not rg: return None
        t = f.read_row_groups(rg, columns=(columns + ["bbox"]) if columns else None); b = t["bbox"]; fld = lambda n: pc.struct_field(b, n)
        return t.filter(pc.and_(pc.and_(pc.less_equal(fld("xmin"), bb[2]), pc.greater_equal(fld("xmax"), bb[0])),
                                pc.and_(pc.less_equal(fld("ymin"), bb[3]), pc.greater_equal(fld("ymax"), bb[1]))))
    with cf.ThreadPoolExecutor(24) as ex: parts = [x for x in ex.map(one, files) if x is not None and len(x)]
    print(f"  {typ}: {sum(map(len, parts))}", flush=True)
    return (r for x in parts for b in x.to_batches(max_chunksize=5000) for r in b.to_pylist())

def latest_release():
    r = _session().get(S3, params={"list-type": "2", "prefix": "release/", "delimiter": "/"}).text
    return sorted(re.findall(r"<Prefix>release/([\d.-]+)/</Prefix>", r))[-1]

def name_of(r): return ((r.get("names") or {}).get("primary") or "")

def find(q, limit=8):
    """Named places / buildings in the city whose name contains q: [(name, category, address, lat, lon)]."""
    import json, shapely
    f = os.path.join(CACHE, "berlin_places.json")
    if not os.path.exists(f):
        rel = latest_release(); out = []
        for theme, typ, cols in (("places", "place", ["names", "categories", "addresses", "geometry"]), ("buildings", "building", ["names", "class", "geometry"]),
                                 ("base", "land_use", ["names", "class", "geometry"])):
            for r in fetch(theme, typ, CITY, rel, cols):
                if not name_of(r): continue
                p = shapely.from_wkb(r["geometry"]).centroid; ad = (r.get("addresses") or [{}])[0] or {}
                out.append([name_of(r), ((r.get("categories") or {}).get("primary") or r.get("class") or typ), ad.get("freeform") or "", round(p.y, 5), round(p.x, 5)])
        os.makedirs(CACHE, exist_ok=True); json.dump(out, open(f, "w"))
    k = norm(q); hits = [r for r in json.load(open(f)) if k in norm(r[0])]
    return sorted(hits, key=lambda r: (norm(r[0]) != k, len(r[0])))[:limit]

# ------------------------------------------------------------------ build
def build(rel, CITY=CITY, WIDE=WIDE, OUT=OUT):
    import shapely
    from shapely import affinity
    from shapely.geometry import box as sbox
    def G(r):
        g = shapely.from_wkb(r["geometry"])
        return affinity.affine_transform(g, [KX, 0, 0, KY, -LON0 * KX, -LAT0 * KY])
    def bbox_m(b): return sbox((b[0] - LON0) * KX, (b[1] - LAT0) * KY, (b[2] - LON0) * KX, (b[3] - LAT0) * KY)
    city, wide = bbox_m(CITY), bbox_m(WIDE); out = {}
    def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]
    def lines(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString" and len(p.coords) > 1]
    class Bag:                                            # flat arrays: all points, points per ring, rings per shape, attributes
        def __init__(s): s.xy, s.n, s.r, s.at = [], [], [], []
        def poly(s, p, *at):
            rs = [p.exterior] + [h for h in p.interiors if shapely.Polygon(h).area > 60]
            for r in rs: c = np.asarray(r.coords)[:-1, :2]; s.xy.append(c); s.n.append(len(c))
            s.r.append(len(rs)); s.at.append(at)
        def line(s, l, *at): c = np.asarray(l.coords)[:, :2]; s.xy.append(c); s.n.append(len(c)); s.r.append(1); s.at.append(at)
        def save(s, key):
            q = np.round(np.concatenate(s.xy or [np.zeros((0, 2))]) / Q).astype(np.int32)
            out[key + "_xy"] = np.diff(q, axis=0, prepend=np.zeros((1, 2), np.int32)).T.copy()     # deltas compress far better
            out[key + "_n"] = np.array(s.n, np.int32); out[key + "_r"] = np.array(s.r, np.int16); out[key + "_at"] = np.array(s.at, np.int32 if key == "road" else np.int16)
            print(f"  -> {key}: {len(s.r)} shapes, {len(q)} points")
    def clean(g, tol, clip):
        g = shapely.make_valid(g); g = g.intersection(clip) if not clip.contains(g) else g
        return g.simplify(tol) if tol else g
    # --- water
    W = Bag(); sea = []
    for r in fetch("base", "water", WIDE, rel, ["names", "subtype", "class", "geometry"]):
        g = G(r)
        if g.area == 0 or r["class"] in ("swimming_pool", "wastewater", "sewage", "water_storage", "ditch", "drain") or (g.area < 150): continue
        salt = r["subtype"] in ("ocean", "physical") and g.area > 1e6
        for p in polys(clean(g, 4 if not city.intersects(g) else 1, wide)):
            if p.area > (150 if city.intersects(p) else 1500): (sea.append(p) if salt else W.poly(p, 1))
    for p in (polys(shapely.union_all(sea)) if sea else []): W.poly(p, 0)
    # --- land use / land cover
    A = Bag()
    rows = [(r, True) for r in fetch("base", "land_use", WIDE, rel, ["names", "subtype", "class", "geometry"])] + [(r, False) for r in fetch("base", "land", WIDE, rel, ["names", "subtype", "class", "geometry"])]
    trees = []; items = []
    for r, lu in rows:
        g = G(r)
        if r["class"] == "tree" and g.geom_type == "Point":
            if city.contains(g): trees.append((g.x, g.y))
            continue
        k = AREA.get(r["class"]) or AREA.get(r["subtype"])
        if r["class"] in ("bunker", "fairway", "rough"): k = "green"
        if not k or g.area < 200: continue
        inside = city.intersects(g)
        if not inside and g.area < 2500: continue
        for p in polys(clean(g, 1.2 if inside else 5, wide)):
            if p.area > 200: items.append((KINDS.index(k), p))
    for k, p in sorted(items, key=lambda q: (q[0], -q[1].area)): A.poly(p, k)
    A.save("area"); W.save("water")
    out["trees"] = np.diff(np.round(np.array(sorted(trees)).reshape(-1, 2) / Q).astype(np.int32), axis=0, prepend=np.zeros((1, 2), np.int32)).T.copy()
    # --- roads, rail
    def joints(g, cons):
        """Simplify a street but keep its junction points, so that walking routes can turn there."""
        c = np.asarray(g.coords)[:, :2]; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
        ix = sorted({0, len(c) - 1} | {int(np.argmin(np.abs(L / max(L[-1], 1e-9) - k["at"]))) for k in cons or []}); o = [c[:1]]
        for a, b in zip(ix, ix[1:]): o.append(np.asarray(shapely.LineString(c[a:b + 1]).simplify(1).coords)[1:])
        return shapely.LineString(np.concatenate(o))
    R = Bag(); names = [""]; idx = {"": 0}; rail = Bag(); tracks = {"U": [], "S": []}
    for r in fetch("transportation", "segment", WIDE, rel, ["names", "subtype", "class", "subclass", "road_flags", "rail_flags", "connectors", "geometry"]):
        g = G(r); inside = city.intersects(g)
        if r["subtype"] == "rail":
            if r["class"] in ("subway", "light_rail"): tracks["U" if r["class"] == "subway" else "S"] += lines(g)
            under = any("is_tunnel" in (f.get("values") or []) for f in (r.get("rail_flags") or []))
            if r["class"] in ("standard_gauge", "narrow_gauge", "tram", "light_rail", "subway") and not under:
                for l in lines(clean(g, 2, wide)): rail.line(l, {"tram": 1, "light_rail": 2}.get(r["class"], 0))
            continue
        c = ROAD.get(r["class"])
        if c is None or (c > 5 and not inside) or r.get("subclass") in ("sidewalk", "crosswalk", "parking_aisle", "driveway"): continue
        fl = [f for f in (r.get("road_flags") or []) if "is_tunnel" in (f.get("values") or [])]
        if any(not f.get("between") for f in fl): continue                                  # fully underground
        for l in lines(joints(g, r["connectors"]) if inside and g.geom_type == "LineString" else clean(g, 3, wide)):
            for f in fl:                                                                     # cut out the tunnel part
                a, b = f["between"]; l = [shapely.ops.substring(l, 0, a, True), shapely.ops.substring(l, b, 1, True)][0 if a > 1 - b else 1]
            if l.geom_type != "LineString" or l.length < 3: continue
            nm = name_of(r) if c <= 5 else ""
            if nm not in idx: idx[nm] = len(names); names.append(nm)
            R.line(l, c, idx[nm])
    R.save("road"); rail.save("rail"); out["road_names"] = np.array(names)
    # --- buildings: footprint + height
    B = Bag()
    for r in fetch("buildings", "building", WIDE, rel, ["height", "num_floors", "geometry"]):
        g = G(r); inside = city.intersects(g)
        if g.area < (25 if inside else 45): continue
        h = r["height"] or (r["num_floors"] or 0) * 3.2 or (5 if g.area < 90 else 10)
        for p in polys(clean(g, 0.8 if inside else 1.6, wide)):
            if p.area > 25: B.poly(p, int(min(300, h) * 10))
    B.save("bldg")
    # --- piers
    P = Bag()
    for r in fetch("base", "infrastructure", WIDE, rel, ["names", "subtype", "class", "geometry"]):
        if r["class"] in ("pier", "breakwater"):
            g = G(r); g = g.buffer(3) if g.geom_type.endswith("LineString") else g
            for p in polys(clean(g, 1, city)): P.poly(p, 0)
        elif r["class"] in ("subway_station", "railway_station", "railway_halt"): items.append(("st", name_of(r), G(r).centroid))
    P.save("pier")
    # --- Ortsteile and Bezirke
    N = Bag(); bz, ot = [], []
    for r in fetch("divisions", "division_area", CITY, rel, ["names", "subtype", "class", "region", "geometry"]):
        if r["region"] == "DE-BE": (bz if r["subtype"] == BEZIRK else ot if r["subtype"] == ORTSTEIL else []).append((name_of(r), G(r)))
    dn = sorted(n for n, _ in bz); bn = []
    for n, g in sorted(ot, key=lambda q: q[0]):
        c = g.representative_point(); di = next((dn.index(m) for m, b in bz if b.contains(c)), None)
        if di is None: print("  ! no Bezirk for", n); continue
        if n not in bn: bn.append(n)
        for p in polys(shapely.make_valid(g).simplify(4)):
            if p.area > 5000: N.poly(p, bn.index(n), di)
    print(len(dn), "Bezirke,", len(bn), "Ortsteile"); N.save("barri"); out["barri_names"], out["district_names"] = np.array(bn), np.array(dn)
    # --- metro: follow the real tracks between consecutive stations
    st = {}
    for it in items:
        if it[0] == "st": st.setdefault(stop(it[1]), []).append((it[2].x, it[2].y))
    key = lambda p: (round(p[0]), round(p[1])); NET = {}
    for net, ls in tracks.items():
        adj = {}
        for l in ls:
            c = [key(p) for p in l.segmentize(40).coords]
            for a, b in zip(c, c[1:]):
                if a != b: w = math.dist(a, b); adj.setdefault(a, []).append((b, w)); adj.setdefault(b, []).append((a, w))
        NET[net] = adj, np.array(list(adj))
    def path(p, q, net):
        adj, nodes = NET[net]; near = lambda p, r=260: [tuple(nodes[i]) for i in np.where(np.hypot(*(nodes - p).T) < r)[0]]
        src, dst = near(p), set(near(q))
        D = {s: 1.5 * math.dist(s, p) for s in src}; prev = {}; h = [(d, s) for s, d in D.items()]; heapq.heapify(h); best = (1e9, None); lim = 2.0 * math.dist(p, q) + 700
        while h:
            d, u = heapq.heappop(h)
            if d > D[u]: continue
            if d > min(best[0], lim): break
            if u in dst: best = min(best, (d + 1.5 * math.dist(u, q), u))
            for v, w in adj[u]:
                if d + w < D.get(v, 1e9): D[v] = d + w; prev[v] = u; heapq.heappush(h, (d + w, v))
        if best[1] is None: return None
        o = [best[1]]
        while o[-1] in prev: o.append(prev[o[-1]])
        return o[::-1]
    M = Bag(); ln, lc, sn, sxy, sl = [], [], [], [], []
    for name, (col, seq) in METRO.items():
        S = [s for s in seq.split("|")]; C = [st.get(stop(s)) or [q for k, v in st.items() if k.startswith(stop(s)) for q in v] for s in S]
        miss = [s for s, c in zip(S, C) if not c]
        if miss: print("  ! stations not found:", name, miss)
        S, C = zip(*[(s, c) for s, c in zip(S, C) if c])
        cost = [(0, [c]) for c in C[0]]                                        # interchange names repeat: choose the shortest chain
        for c in C[1:]: cost = [min(((d + math.dist(ch[-1], q), ch + [q]) for d, ch in cost), key=lambda z: z[0]) for q in c]
        ch = min(cost, key=lambda z: z[0])[1]; pts = []; bad = 0
        for a, b in zip(ch, ch[1:]):
            sg = path(a, b, name[0])
            if sg is None: bad += 1; sg = [a, b]
            pts += sg
        # smooth out platform zigzags
        l = shapely.LineString([p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]).simplify(12)
        print(f"  {name}: {len(S)} stations, {l.length / 1000:.1f} km" + (f", {bad} straight links" if bad else ""))
        M.line(l, len(ln)); ln.append(name); lc.append(col)
        for s, p in zip(S, ch):
            q = l.interpolate(l.project(shapely.Point(p))); sn.append(s); sxy.append((q.x, q.y)); sl.append(len(ln) - 1)
    M.save("metro"); out.update(metro_names=np.array(ln), metro_col=np.array(lc, np.uint8), station_names=np.array(sn), station_xy=np.array(sxy, np.float32), station_line=np.array(sl, np.int16))
    out["release"] = np.array(rel)
    np.savez_compressed(OUT, **out); print(f"wrote {OUT}: {os.path.getsize(OUT) / 1e6:.1f} MB")

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "find":
        for n, c, a, la, lo in find(" ".join(sys.argv[2:])): print(f"{n}  [{c}]  {a}  ->  \"lat\": {la}, \"lon\": {lo}")
    else:
        import shapely.ops
        build(sys.argv[1] if len(sys.argv) > 1 else latest_release())
