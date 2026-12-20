"""Weekly growth check: join Metricool reel metrics with the story files and show what breaks out.

Usage:
    python -m ber30.insights metrics.json [--since 2026-12-15] [--breakout 700]

metrics.json = the saved feature rows (list of dicts with ts/name/v/h/w/sh/sv), or Metricool getAnalyticsDataByMetrics output (or just its "rows") for the metrics
    ["IGRE02", "IGRE03", "IGRE23", "IGRE28", "IGRE24", "IGRE21", "IGRE12"]
    (date, caption, views, 3-s hold %, avg watch s, shares, saves). Ask for the caption (IGRE03) in chunks of
    ~5 days: the Metricool answer has a size limit. Rows can be concatenated across calls.

Each reel is matched to stories/<dir>/caption.txt by its caption's first line, then compared by hook type, hook
picture, scene 2 template, scene count, word count, series, topic and posting hour. Views are all-or-nothing on this
account (a reel stays at ~150 or breaks out to 900-2,300), so the main number is the breakout rate.
"""
import argparse, collections, glob, json, os, re, statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERIC = r"einkaufszentrum|shopping cent|\bmall\b|playce|rolltreppe|escalator|barista|espresso|coffee|gifts|home office|logo"


def load_rows(path):
    d = json.load(open(path))
    if isinstance(d, dict): d = d.get("rows", [])
    out = []
    for r in d:
        if isinstance(r, dict):      # saved feature rows (/mnt/project-files/analytics/*-with-story-features.json)
            out.append(dict(ts=str(r["ts"]), cap="", name=r.get("name", ""), v=int(r["v"]), h=float(r["h"]), w=float(r["w"]),
                            sh=int(r.get("sh", 0)), sv=int(r.get("sv", 0))))
            continue
        if len(r) < 7: continue
        ts, cap, v, h, w, sh, sv = r[:7]
        out.append(dict(ts=str(ts), cap=cap or "", v=int(float(v or 0)), h=float(h or 0), w=float(w or 0),
                        sh=int(float(sh or 0)), sv=int(float(sv or 0))))
    return out


def stories():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "stories", "*", "story.json"))):
        d = os.path.dirname(f); cp = os.path.join(d, "caption.txt")
        if not os.path.exists(cp): continue
        try: out.append((os.path.basename(d), json.load(open(f)), open(cp).readline().strip()))
        except Exception: pass
    return out


def hook_kind(say):
    first = re.split(r"(?<=[.?!…])\s", say.strip())[0]
    if re.match(r"(?i)^(berlin's\s+)?(the\s+)?(top\s+)?(two|three|four|five|six|seven|eight|nine|ten|\d+)\s+", first): return "count first"
    if first.endswith("?"): return "price question" if re.search(r"(?i)euro|€|\d|zero|free", first) else "audience question"
    if re.search(r"(?i)tourists pay", say): return "tourists pay / locals pay"
    if re.search(r"(?i)^(never|warning|don't)", first): return "warning / never"
    return "statement"


def features(name, s, m):
    sc = s["scenes"]; types = [x.get("visual", {}).get("type") for x in sc]
    h0 = (sc[0].get("photo") or "").lower()
    return dict(m, name=name, n=len(sc), words=sum(len(re.findall(r"\w+", x.get("say", ""))) for x in sc),
                hook=hook_kind(sc[0].get("say", "")), video_hook=bool(sc[0].get("video")),
                generic_pic=bool(re.search(GENERIC, h0)), s2=types[1] if len(types) > 1 else "-",
                guess="guess" in types, series=s.get("series") or "-", topic=s.get("topic") or "-",
                hour=(int(m["ts"][8:10]) + 1) % 24 if len(m["ts"]) >= 10 else -1)


def table(R, key, bo, title=None):
    groups = collections.defaultdict(list)
    for x in R: groups[key(x)].append(x)
    print(f"\n{title or ''}")
    for k, xs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        b = sum(x["v"] >= bo for x in xs)
        print(f"  {str(k):28} n={len(xs):3}  breakout {100 * b / len(xs):3.0f}%  views {st.median([x['v'] for x in xs]):6.0f}"
              f"  hold {st.median([x['h'] for x in xs]):4.1f}%  watch {st.median([x['w'] for x in xs]):4.1f}s"
              f"  sends {st.median([100 * x['sh'] / max(1, x['v']) for x in xs]):.2f}%  saves {st.median([100 * x['sv'] / max(1, x['v']) for x in xs]):.2f}%")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("metrics"); ap.add_argument("--since", default=""); ap.add_argument("--breakout", type=int, default=700)
    a = ap.parse_args()
    S = stories(); R = []; miss = []
    for m in load_rows(a.metrics):
        if a.since and m["ts"][:8] < a.since.replace("-", ""): continue
        fl = m["cap"].split("\n")[0].strip()[:22]
        hit = [x for x in S if (fl and x[2].startswith(fl)) or (m.get("name") and x[0] == m["name"])]
        if not hit: miss.append(fl or m.get("name")); continue
        R.append(features(hit[-1][0], hit[-1][1], m))
    print(f"{len(R)} reels matched to stories" + (f", {len(miss)} not matched: {miss[:5]}" if miss else ""))
    if not R: return
    bo = a.breakout
    table(R, lambda x: x["hook"], bo, "HOOK TYPE")
    table(R, lambda x: "generic" if x["generic_pic"] else "named thing / other", bo, "HOOK PICTURE")
    table(R, lambda x: "video" if x["video_hook"] else "still", bo, "HOOK MOTION")
    table(R, lambda x: "hold >=55%" if x["h"] >= 55 else "hold 45-55%" if x["h"] >= 45 else "hold <45%", bo, "3-S HOLD")
    table(R, lambda x: x["s2"], bo, "SCENE 2 TEMPLATE")
    table(R, lambda x: "<=7 scenes" if x["n"] <= 7 else "8+ scenes", bo, "SCENES")
    table(R, lambda x: "<=80 words" if x["words"] <= 80 else "81-90" if x["words"] <= 90 else "90+", bo, "SPOKEN WORDS")
    table(R, lambda x: "with guess" if x["guess"] else "no guess", bo, "QUIZ")
    table(R, lambda x: x["series"], bo, "SERIES")
    table(R, lambda x: x["topic"], bo, "TOPIC")
    table(R, lambda x: "before 12" if x["hour"] < 12 else "12-16" if x["hour"] < 16 else "16+", bo, "POSTING HOUR (Berlin)")
    for lab, xs in (("breakouts", [x for x in R if x["v"] >= bo]), ("the rest", [x for x in R if x["v"] < bo])):
        V = max(1, sum(x["v"] for x in xs))
        print(f"\nSends / saves per view, {lab}: {100 * sum(x['sh'] for x in xs) / V:.2f}% / {100 * sum(x['sv'] for x in xs) / V:.2f}%")
    print("\nHigh hold, few views (repost as a Trial reel):")
    for x in sorted(R, key=lambda x: -x["h"]):
        if x["h"] >= 55 and x["v"] < bo: print(f"  {x['name']}: {x['h']}% hold, {x['v']} views")


if __name__ == "__main__":
    main()
