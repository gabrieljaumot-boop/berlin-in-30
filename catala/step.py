"""Step 1: list the voices (no TTS quota used)."""
import json, os, urllib.request, urllib.parse
key = os.environ["GEMINI_API_KEY"]; voices, tok = [], ""
for _ in range(60):
    u = "https://generativelanguage.googleapis.com/v1beta/voices?pageSize=200" + (f"&pageToken={urllib.parse.quote(tok)}" if tok else "")
    r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"x-goog-api-key": key}), timeout=60))
    voices += next((v for v in r.values() if isinstance(v, list)), []); tok = r.get("nextPageToken") or r.get("next_page_token") or ""
    if not tok: break
print(len(voices), json.dumps(voices[:2]))
json.dump({"total": len(voices), "sample": voices[:3], "ca": [v for v in voices if "ca-es" in json.dumps(v).lower() or "catal" in json.dumps(v).lower()],
           "es": [v for v in voices if "es-es" in json.dumps(v).lower()][:40]}, open("catala/voices.json", "w"), indent=1, ensure_ascii=False)
