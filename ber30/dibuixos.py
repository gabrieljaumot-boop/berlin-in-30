"""Which drawing explains this line? (1 Jan 2027)
python -m ber30.dibuixos "Cash only, no photos, bring earplugs"   -> the best sets, with what they show
python -m ber30.dibuixos                                          -> the whole list by theme
Options of each set: its docstring (python -m ber30.dibuixos --doc portal). GENERIC = old sets that could be any city: avoid them."""
import re, sys
B = {  # set: (what it explains, words that call it)
 # lists, prices, numbers
 "portal": ("a list of up to 4 words on the letter gate of the city library", "library card borrow list free films games tools book"),
 "karaoke": ("one short answer (€0, SOLD) spelled by a crowd with cards, Mauerpark", "free zero price sold answer karaoke mauerpark sunday crowd"),
 "torre": ("prices that climb over the years on the TV tower", "price rise year inflation more expensive climbs went up since"),
 "barres": ("2-4 values compared, the Brandenburg Gate turns into bars", "compare most least average percent number bigger cheapest districts"),
 "linia": ("3-5 steps as stations of a U-Bahn line", "steps first then next how to process order anmeldung"),
 "tuberia": ("X goes in, less comes out: pink pipes", "gross net salary tax deducted after leaves left of money in out weeks wait"),
 "reaccio": ("a price change on somebody's face", "price now was before cost shock"),
 "nevera": ("prices or notes on food, shared fridge", "groceries food supermarket cheese milk flatmate wg shared flat prices"),
 "caixa": ("a supermarket total", "supermarket total checkout aldi lidl card cash"),
 "nomina": ("the payslip as a cake", "payslip salary net gross tax minimum wage"),
 "cartera": ("empty or full wallet", "broke wallet cash save money"),
 "etiquetes": None, "pfand": ("bottle deposit", "pfand deposit bottles recycle"),
 "gots3": ("a quiz with 3 options: Bärli shuffles three cups at the Wall", "guess quiz which one how much three options do you know"),
 "semafor": ("a rule everybody breaks: waiting at the red light at 3 am", "rule fine red light cross street forbidden allowed law illegal wait obey police"),
 # rules, offices, waiting
 "finestreta": ("papers accepted or rejected at the Bürgeramt counter", "documents papers bürgeramt anmeldung office bring need passport form missing visa registration"),
 "espera": ("waiting for an appointment through the seasons", "wait appointment months weeks bürgeramt number"),
 "bustia": ("a letter with bad or good news", "letter mail fine bill rundfunkbeitrag post"),
 "cubells": ("which bin", "bin recycling rubbish waste trash yellow"),
 "altbau": ("quiet hours in the house", "noise quiet hours neighbours ruhezeit sunday drill party"),
 "diumenge": ("shops closed, one open", "sunday shops closed open holiday"),
 "escolta": ("a secret the city does not tell you, Teufelsberg", "secret locals nobody tells know hidden trick psst insider"),
 # housing
 "casting": ("flatshare interview", "wg room interview casting flatmate"), "espiell": ("flat viewing", "flat viewing queue rent apartment landlord"),
 "wannsee": ("anything offered as a 'flat', long queue", "rent flat room price warm queue summer beach lake"), "sofa": ("moving house without a lift", "moving move floor lift stairs furniture"), "finestres": ("rents or people behind 12 windows of one block", "rent neighbours block house building tenants"), "hof": ("neighbours shout into the courtyard", "courtyard parcel neighbour package"),
 "homes": ("an argument between three, Molecule Men", "argue both sides versus debate spree river flatmates"),
 # transport
 "portes": ("just missed the train", "u-bahn doors missed train minutes last"), "sev": ("replacement bus during a closure", "closure closed replacement bus works line construction ersatzverkehr"), "kotti": ("a station sign that turns into the message", "station u-bahn sign free price line"), "panell": ("departure board, delays", "departure train delay cancelled timetable s-bahn regional"),
 "ring": ("round trip on the Ringbahn", "ring s-bahn loop minutes round"), "bus100": ("sights from bus 100", "bus 100 sightseeing tour ticket cheap"), "viaducte": ("you can't hear anything under the U1", "u1 loud noise kreuzberg train"), "trabi": ("breakdown or trip in a Trabi", "trabi car east ddr road trip"), "manillar": ("cycling risks and fines", "bike cycling fine lane door"), "candau": ("bike theft", "bike lock stolen theft"), "taxi": ("taxi against night bus", "taxi night bus fare home"), "vago6": ("the U-Bahn at 6 am", "morning after night u-bahn 24h weekend"),
 "finestra": ("heating money flies out of the tilted window, then wide open for 5 minutes", "heating bill winter window air mould open cold radiator energy lüften stoßlüften warm"),
 "verschenken": ("free furniture on the pavement: zu verschenken", "free furniture sofa stuff pavement give away second hand flat furnish kleinanzeigen zero"),
 # food, tickets
 "taules": ("up to 3 dishes with prices on a beer table on the pavement, a sparrow steals the last bite", "eat dinner dishes food restaurant share plates noodles dumplings menu price cheap eats soup"),
 "entrades": ("online tickets: queue number falls, then €0 / SOLD OUT / NO SIGNAL", "tickets book online queue sold release free ticket website phone app refresh"),
 # 1 Jan evening (ciutattoons)
 "tram": ("a list of 3 (hour + place) in the door and windows of the yellow tram", "tram m10 hours open until late night schedule evening plan stops route line catch"),
 "vaga": ("strike or closure day: a board says what runs and what doesn't, everybody rolls past", "strike runs not running cancelled bvg warning works closed today s-bahn tram bus alternative"),
 "funkturm": ("a price that falls at a certain hour, trade fair under the radio tower, a cow", "cheaper after hour afternoon price drop fair messe grüne woche ticket discount evening funkturm"),
 "cartell": ("up to 3 dates, plans or prices pasted on a Litfaß column", "events dates calendar plans list free concerts museums exhibition what's on poster programme"),
 "canal": ("cheap evening on the bridge over the canal, until the neighbour shouts at 10 pm", "canal bridge beer evening summer kreuzberg admiralbrücke friends outside quiet landwehrkanal boat"),
 "vaixell": ("a museum that sets sail with a flag (€0)", "museum museums island art free entry bode sail culture exhibition"),
 "clau": ("locked out: the locksmith's bill against the neighbour's spare key", "locked out key keys locksmith schlüsseldienst door neighbour emergency spare"),
 "hbf": ("three trains on three floors, one price each, the winner lights up", "train trains station hauptbahnhof ice regional ticket deutschlandticket travel trip paris hamburg potsdam compare suitcase"),
 "coloms": ("three short facts or rumours told by pigeons on a U-Bahn sign", "rumour heard news gossip true nobody tells facts did you know kottbusser"),
 # nights
 "club": ("a club in an S-Bahn arch, the train is the best drop", "club party dance dj music night techno bass s-bahn arch"),
 "passadis": ("club rules one by one while we walk in", "club rules photos cash earplugs door inside entry"), "central": ("the queue of the old power station", "berghain queue door bouncer hours rejected"), "davant": ("the bouncer decides", "bouncer door no yes entry"), "cupula": ("three outfits, which one gets in", "wear outfit dress code clothes black layers"), "ronyo": ("what you may bring", "bring bag allowed forbidden search"), "objectiu": ("sticker on the camera", "photos camera phone sticker"), "mans": ("two stamps, two prices", "stamp re-entry price ticket two clubs"), "vinil": ("hours of a party", "hours party long marathon non-stop"), "mescla": ("two options, one wins", "versus which club or ticket cheaper"), "tipus": ("types of Berliners or neighbourhoods", "types people kind of districts kiez"),
 # out and about
 "feld": ("freedom on the old runway", "tempelhof field park runway free outside spring"), "llac": ("winter swim", "lake swim cold ice water degrees"), "sol": ("the sun comes out for a moment", "sun grey winter weather light hours"), "sauna": ("sauna and snow", "sauna spa heat naked"), "rellotge": ("waiting for a late friend, world clock", "late meet time clock hours snow alexanderplatz new year"), "spree": ("boat against rubber ring", "boat spree tour river"), "mercat": ("flea market price falls", "flea market sunday haggle second hand"), "museu": ("museum turns free", "museum free ticket gallery art"), "spaeti": ("the Späti at night", "späti beer night shop open drink"), "currywurst": ("sausage stand", "currywurst sausage snack imbiss"), "doner": ("döner price", "döner kebab price"), "tambor": ("something important in the washing machine", "forgot lost washing laundry contract"), "grafit": ("the message sprayed on a wall", "graffiti wall message free entry street art"),
}
B = {k: x for k, x in B.items() if x}
GENERIC = ("boles", "calendari", "piscina", "sabates", "mobil", "got", "olla", "taverna", "peixera", "plom", "marato", "compartir", "roda")
STOP = set("the a an and or of to in on at is are it its you your for with no not be by this that from as berlin what".split())
def words(s): return {re.sub(r"(ies|es|s)$", "", w) for w in re.findall(r"[a-zäöüß0-9€]+", s.lower())} - STOP
def suggest(text, n=5):
    q = words(text); R = [(len(q & words(tags)) + .3 * len(q & words(what)), k) for k, (what, tags) in B.items()]; return [(k, B[k][0], round(s, 1)) for s, k in sorted(R, key=lambda z: -z[0]) if s >= .9][:n]
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--doc"]:
        from . import cartoon; cartoon._load(); print("\n".join(f"{k}: {cartoon.SETS[k].__doc__}" for k in a[1:]))
    elif a: [print(f"{k:11} {w}") for k, w, _ in suggest(" ".join(a))] or print("nothing fits: a real photo is probably better")
    else: [print(f"{k:11} {w}") for k, (w, _) in B.items()]
