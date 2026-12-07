"""German words inside the English narration are pronounced with real German phonetics (espeak-ng 'de', with fixes),
the rest of the sentence with English phonetics; both are fed to Kokoro as phonemes. Skip's choice."""
import re

# Longest first. Add new names here (or per story with "german": [...]).
WORDS = sorted(set("""
Weihnachtsmarkt|Weihnachtsmärkte|Weihnachtszauber|Weihnachten|Glühwein|Pfand|Flohmarkt|Späti|Spätis|Kiez|Kneipe|Biergarten|Currywurst|Döner|Bratwurst|Stollen|Lebkuchen|Feuerzangenbowle|Gemütlichkeit|Feierabend|
Anmeldung|Bürgeramt|Ausländerbehörde|Finanzamt|Rundfunkbeitrag|Schufa|Wohnungsbesichtigung|WG|Mietpreisbremse|Kaltmiete|Warmmiete|Nebenkosten|Hausverwaltung|Ordnungsamt|Deutschlandticket|
Gendarmenmarkt|Alexanderplatz|Potsdamer Platz|Breitscheidplatz|Kurfürstendamm|Ku'damm|Unter den Linden|Brandenburger Tor|Rotes Rathaus|Humboldt Forum|Museumsinsel|Fernsehturm|Gedächtniskirche|
Tempelhofer Feld|Tempelhof|Görlitzer Park|Mauerpark|Treptower Park|Tiergarten|Schlachtensee|Wannsee|Müggelsee|Teufelsberg|Spree|Oberbaumbrücke|Warschauer Straße|Hackescher Markt|Hauptbahnhof|Ostkreuz|Südkreuz|
Mitte|Kreuzberg|Friedrichshain|Neukölln|Prenzlauer Berg|Schöneberg|Charlottenburg|Wedding|Moabit|Pankow|Lichtenberg|Treptow|Köpenick|Spandau|Steglitz|Zehlendorf|Marzahn|Hellersdorf|Reinickendorf|Wilmersdorf|
Alt-Rixdorf|Rixdorf|Richardplatz|Karl-Marx-Straße|Böhmisches Dorf|Schloss Charlottenburg|Berliner|Potsdam|Brandenburg|
U-Bahn|S-Bahn|Ringbahn|Tram|BVG|Bärli|
Schrippe|Schrippen|Icke|Pfannkuchen|Eierkuchen|Nikolaus|Nikolaustag|Stiefel|Vier-Fahrten-Karte|Umweltkarte|Kurzstrecke|Wohnungsgeberbestätigung|Meldebestätigung|Steuer-ID|BAföG|Adlershof|Oberschöneweide|VBB|BundID|
Halensee|Westend|Beusselstraße|Schöneweide|Babelsberg|Böhmischer Weihnachtsmarkt|Potsdamer Weihnachtszauber|Brandenburger Straße|Reichstag|Reichstagskuppel|Bundestag|Beitragsservice|Beitragsnummer|Einweg|Mehrweg|Pfandbon|Pfandautomat|Pfandflasche|Pfandflaschen|KaDeWe|verkaufsoffener Sonntag|Ladenschluss|Ersatzverkehr|
Mietspiegel|Mietpreisprüfstelle|Mindestlohn|Minijob|Heiligabend|Weihnachtsfeiertag|Adventskalender|Plätzchen|Bescherung|Glascontainer|Altglas|Ruhezeit|Mittagsruhe|Sonntagsruhe|Topographie des Terrors|Gedenkstätte Berliner Mauer|Bernauer Straße|East Side Gallery|Mietpreisbremse|
BER|Flughafen|Kaution|Nordmanntanne|Blaufichte|Rotfichte|Böller|Feuerwerk|Wunderkerzen|Straße des 17. Juni|Platz des 18. März|Jüdisches Museum|Wohnberechtigungsschein|Steuererklärung|Elster|Fahrplanwechsel|Stadtbahn|Friedrichstraße|Ostbahnhof|Kurzfilmtag|Sozialwohnung|Bezirksamt|WBS|Silvester|Sonnenallee|Steinmetzkiez|Admiralbrücke|BonitätsCheck|Datenkopie|Kladow|Alt-Kladow|Prost|Zahlen, bitte|Zusammen oder getrennt|Machen Sie fünfzehn|Stimmt so|Eisstadion|Hohenschönhausen|Flensburg|Horst-Dohm|Werkstudent|Senf|Krapfen|Kreppel|Wertstofftonne|Restmüll|Biotonne|Nollendorfplatz|RAW-Gelände|Stulle|Keule|janz weit draußen|JWD|Nachtbus|Kottbusser Tor|Dit|Altglas-Container|Botanischer Garten|Tierpark|Tauentzienstraße|Stoßlüften|Kipplüften|Warnemünde|Rostock|Teepott|Krankschreibung|Krankmeldung|gelber Schein|Kündigung|Berliner Schnauze|Schnauze|Imbiss|Wintermarkt|Schlossplatz|Kontrolleure|Lichtenberg|Columbiadamm|Bergmannstraße|Boxhagener Straße|Knesebeckstraße|Freienwalder Straße|Stasi
""".replace("\n", "").split("|")), key=len, reverse=True)
WORDS = [w.strip() for w in WORDS if w.strip()]
# Words English listeners already know in English form: keep them English unless the story asks.
KEEP_ENGLISH = {"Berliner", "Potsdam", "Brandenburg", "Tram", "Wedding"}

# Hand-checked phonemes where espeak 'de' is wrong (ʏ is not in Kokoro's vocab -> y; -er -> ɐ; no h in Weihnacht).
OVERRIDE = {
    "JWD": "jˌɔtveːdˈeː", "RAW-Gelände": "ˌɛʁʔaːvˈeː ɡəlˈɛndə", "janz weit draußen": "jˈants vˈaɪt dʁˈaʊsn̩", "Dit": "dˈɪt", "Keule": "kˈɔølə", "Stulle": "ʃtˈʊlə", "Nachtbus": "nˈaxtbʊs",
    "BER": "bˌeːʔeːˈɛʁ", "WBS": "vˌeːbeːˈʔɛs", "BonitätsCheck": "bonitˈɛːtstʃˌɛk", "Datenkopie": "dˈaːtn̩kopˌiː", "Kladow": "klˈaːdoː", "Alt-Kladow": "ˈalt klˈaːdoː", "Eisstadion": "ˈaɪsʃtˌaːdiɔn", "Flensburg": "flˈɛnsbʊʁk", "Bürgeramt": "bˈyʁɡɐʔˌamt", "Rotes Rathaus": "ʁˈoːtəs ʁˈaːthaʊs", "Kurfürstendamm": "kˈuːɐfyʁstn̩dˌam",
    "Weihnachten": "vˈaɪnaxtn", "BVG": "bˌeːfaʊɡˈeː", "U-Bahn": "ˈuːbaːn", "S-Bahn": "ˈɛsbaːn", "WG": "vˌeːɡˈeː",
    "Ku'damm": "kˈuːdam", "Alt-Rixdorf": "ˈalt ʁˈɪksdɔʁf", "Karl-Marx-Straße": "kˈaʁl mˈaʁks ʃtʁˈaːsə",
    "Bärli": "bˈɛːɐli", "BAföG": "bˈaːfœk", "VBB": "fˌaʊbeːbˈeː", "Steuer-ID": "ʃtˈɔøɐ ʔiːdˈeː", "Icke": "ˈɪkə", "Dit is Berlin": "dˈɪt ɪs bɛʁlˈiːn", "BundID": "bˈʊnt ʔiːdˈeː", "KaDeWe": "kˌaːdeːvˈeː", "Reichstag": "ʁˈaɪçstaːk", "Westend": "vˈɛstʔɛnt", "Schöneweide": "ʃˈøːnəvˌaɪdə", "Reichstagskuppel": "ʁˈaɪçstaːkskˌʊpəl", "Beitragsservice": "bˈaɪtʁaːkszɛʁvˌiːs", "Pfandbon": "pfˈantbɔŋ", "Beusselstraße": "bˈɔøsəlʃtʁˌaːsə", "Mietpreisprüfstelle": "mˈiːtpʁaɪspʁˌyːfʃtɛlə", "Ruhezeit": "ʁˈuːətsˌaɪt", "Glascontainer": "ɡlˈaːskɔntˌeːnɐ", "Minijob": "mˈɪnidʒɔp", "Kiez": "kˈiːts", "Spree": "ʃpʁˈeː", "Pfand": "pfˈant", "Gendarmenmarkt": "ʒandˈaʁmənmˌaʁkt", "Richardplatz": "ʁˈɪçaʁtplˌats",
}

def fix(p):
    p = re.sub(r"\([a-z]{2,3}\)", "", p)                 # espeak language-switch markers
    p = p.replace("ʏ", "y").replace("ɜ", "ɐ")
    p = re.sub(r"aɪh(?=n)", "aɪ", p)                   # Weihnacht- : silent h
    p = re.sub(r"(?<![ˈˌ\s])ɾ(?=[\sˌ]|$)", "ɐ", p)     # vocalised final r (…berg keeps ɾk)
    p = p.replace("ɾ", "ʁ").replace("r", "ʁ")             # other r = uvular
    return p

def phonemes(text, extra=()):
    from kokoro_onnx.tokenizer import Tokenizer, DEFAULT_VOCAB
    global _tok
    try: _tok
    except NameError: _tok = Tokenizer()
    lines = re.findall(r"(?<![\w'])[US]\d{1,2}(?![\w])", text)       # U7, S41: German letter + English number
    for ln in lines:
        if ln not in OVERRIDE:
            OVERRIDE[ln] = ("ˈuː " if ln[0] == "U" else "ˈɛs ") + _tok.phonemize(ln[1:], "en-us")
    words = [w for w in list(extra) + WORDS + lines if w not in KEEP_ENGLISH or w in extra]
    words = sorted(set(words), key=len, reverse=True)
    pat = re.compile(r"(?<![\w'])(" + "|".join(re.escape(w) for w in words) + r")(?![\w])")
    out, pos, hit = [], 0, False
    for m in pat.finditer(text):
        if m.start() > pos: out.append(_tok.phonemize(text[pos:m.start()], "en-us"))
        w = m.group(0)
        if w in OVERRIDE: out.append(OVERRIDE[w])
        else:
            from kokoro_onnx.tokenizer import phonemizer
            raw = phonemizer.phonemize(w, "de", preserve_punctuation=True, with_stress=True)
            out.append(fix(raw.strip()))
        pos = m.end(); hit = True
    if not hit: return None
    if pos < len(text): out.append(_tok.phonemize(text[pos:], "en-us"))
    p = " ".join(s.strip() for s in out if s.strip())
    p = re.sub(r"\s+([,.!?;:])", r"\1", p)
    return "".join(ch for ch in p if ch in DEFAULT_VOCAB or ch == " ")
