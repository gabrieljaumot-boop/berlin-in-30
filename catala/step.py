"""Step 2: four Catalan takes in parallel, one request each."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import soundfile as sf
sys.path.insert(0, "."); from ber30.voicelab import gemini_tts
TEXT = ("Saps quin és el dia més bonic de l'any a Barcelona? <short pause> No és Nadal. És Sant Jordi! "
        "Cada vint-i-tres d'abril, els carrers s'omplen de roses i de llibres. "
        "Passeja per la Rambla de Catalunya, tria una novel·la, i regala-la a algú que estimis. "
        "I un consell: vés-hi al matí, que a la tarda no s'hi pot ni caminar!")
STYLE = ("Native Catalan speaker from Barcelona, speaking Central Catalan (català central), NOT Spanish: neutral vowels (vocal neutra), "
         "open and closed e and o, voiced s, Catalan ll and ny. Friendly local hosting an Instagram reel, brisk, warm, a smile in the voice, every word clear.")
F, L = "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"
V = [("1-veu-del-barli", "en-us-podcaster-5", F), ("2-achird-home", "achird", F), ("3-sulafat-dona", "sulafat", L), ("4-locutor-castella", "es-es-podcaster-7", L)]
def go(v):
    if os.path.exists(f"catala/{v[0]}.flac"): return v[0], "done before"
    try: a, sr = gemini_tts(TEXT, v[1], STYLE, v[2]); sf.write(f"catala/{v[0]}.flac", a, sr); return v[0], v[2], round(len(a) / sr, 1)
    except Exception as e: return v[0], v[2], "FAILED " + str(e)
res = list(ThreadPoolExecutor(4).map(go, V)); print(res)
json.dump({"text": TEXT, "style": STYLE, "takes": res}, open("catala/takes.json", "w"), indent=1, ensure_ascii=False)
