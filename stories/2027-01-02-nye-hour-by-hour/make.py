import json
M={"lat":52.4124,"lon":13.3183}; MP={"lat":52.4990,"lon":13.3917}; KU={"lat":52.4796,"lon":13.4555}; UL={"lat":52.5170,"lon":13.3880}; FT={"place":"Frankfurter Tor"}; RG={"lat":52.5155,"lon":13.4640}; BT={"place":"brandenburger tor"}
def v(*shots,**k): return dict(type="citymap",theme="night",fade=.06,landmarks=True,shots=[dict(s) for s in shots],**k)
def sh(p,w,at=0,secs=1.6): return dict(p,width=w,at=at,secs=secs)
B=dict(bear_x=900,bear_size=215,bear_dy=-110,move="bounce",bear=True)
ZDF="File:ZDF new year TV show Brandenburg gate for 2021 firework from Unter den Linden 31.jpg"
S=[
 dict(say="Someone set off fireworks inside a Berlin primary school. The blast blew the windows out.",visual=v(sh(M,2600,-1,.1),sh(M,5200,.5,3.5)),
  board=[dict(at=0,rows=[["00:10","SCHOOL"]])],toon={"set":"aula","des":-.5,"at":.3},windows=[dict(M,use="toon",at=-1,until="@end-1.0")],fires=[dict(M,at=-1)],emotion="shock"),
 dict(say="Rewind. Friedrichshain, two marches: one is stopped after fireworks keep hitting police.",visual=v(sh(RG,2600,0,2.0)),
  board=[dict(at=0,rows=[["<<","<<"]]),dict(at="@Friedrichshain",rows=[["EVENING","2 MARCHES"]])],photo="File:Polizei Berlin 01.jpg",windows=[dict(RG,use="photo",at="@two",until="@keep",focus=.72)],fires=[dict(RG,at="@keep",kind="hit")],emotion="worried",**B),
 dict(say="Half past eleven: fireworks thrown into a café on Mehringplatz. In Neukölln, three motorbikes burn.",show="Half past eleven: fireworks thrown into a café on Mehringplatz. In Neukölln, 3 motorbikes burn.",visual=v(sh(MP,1500,0,1.7),sh(KU,1900,"@Neukölln-0.5",1.3)),
  board=[dict(at=0,rows=[["23:30","MEHRINGPLATZ"]]),dict(at="@Neukölln-0.2",rows=[["23:30","NEUKÖLLN"]])],toon={"set":"foguera","mode":"motos","at":"@burn+0.1"},windows=[dict(KU,use="toon",at="@Neukölln+0.5")],fires=[dict(MP,at="@fireworks"),dict(KU,at="@Neukölln")],emotion="gasp",**B),
 dict(say="Ten past midnight: the school. Ten minutes later, a rocket hits an officer in the head.",visual=v(sh(M,3600,0,1.6),sh(UL,1700,"@minutes-0.4",1.5)),
  board=[dict(at=0,rows=[["00:10","LICHTERFELDE"]]),dict(at="@later-0.5",rows=[["00:20","UNTER DEN LINDEN"]])],photo=ZDF,windows=[dict(UL,use="photo",at="@rocket-0.15",until="@end-0.5",focus=.62)],fires=[dict(UL,at="@rocket-0.3",kind="hit")],emotion="ouch",**B),
 dict(say="After half past three, Frankfurter Tor: twenty people throw e-scooters into a fire.",show="After half past three, Frankfurter Tor: 20 people throw e-scooters into a fire.",visual=v(sh(FT,1500,0,1.6)),
  board=[dict(at=0,rows=[["03:30+","FRANKFURTER TOR"]])],toon={"set":"foguera","mode":"patinets","des":"@throw","at":"@fire+0.1","n":4},windows=[dict(FT,use="toon",at="@Frankfurter+0.5")],fires=[dict(FT,at=.5)],emotion="facepalm",**B),
 dict(say="By morning: four hundred and nine arrests, twenty-eight officers hurt, over six hundred fires.",show="By morning: 409 arrests, 28 officers hurt, over 600 fires.",visual=v(dict(at=0,secs=2.6,fit=[RG,KU,M,UL],head=560,foot=130)),
  board=[dict(at=0,rows=[["06:00","THE BALANCE"]]),dict(at="@409",rows=[["ARRESTS","409"]]),dict(at="@28",rows=[["ARRESTS","409"],["POLICE HURT","28"]]),dict(at="@over",rows=[["ARRESTS","409"],["POLICE HURT","28"],["FIRES","600+"]])],emotion="sad",**B),
 dict(say="A record? No. Last year had more arrests, and two hundred more fire brigade calls.",show="A record? No. Last year had more arrests, and 200 more fire brigade calls.",visual=v(dict(at=0,secs=3.0,fit=[RG,KU,MP,UL],head=420,foot=130)),
  board=[dict(at=0,rows=[["RECORD?",""]]),dict(at="@No",rows=[["RECORD?","NO"]],hot=0),dict(at="@Last",rows=[["LAST YEAR","420+ ARRESTS"],["THIS YEAR","409"]]),dict(at="@200",rows=[["LAST YEAR","1,830 CALLS"],["THIS YEAR","1,611"]])],photo="File:LHF 20-12 im Einsatz 20140926 5.jpg",windows=[dict(MP,use="photo",at="@200-0.2",focus=.55)],emotion="relieved",**B),
 dict(say="And at Brandenburg Gate, twenty thousand people partied without trouble. Same city, same night.",show="And at Brandenburg Gate, 20,000 people partied without trouble. Same city, same night.",visual=v(sh(BT,1100,0,1.8),sh(M,2600,"@same-0.1",1.5)),
  board=[dict(at=0,rows=[["00:00","BRANDENBURG GATE"]]),dict(at="@same",rows=[["SAME CITY",""]]),dict(at="@same+1.0",rows=[["SAME NIGHT",""]])],photo="File:Brandenburger Tor from Pariser Platz at night 2023-02-25 02.jpg",windows=[dict(BT,use="photo",at="@partied-0.3",until="@same-0.3",focus=.5)],fires=[dict(BT,at="@20,000-0.2",kind="ok")],emotion="party",pill=dict(text="FOLLOW  @BERLININ30",at="@same"),**B)]
for s in S: s.setdefault("show",s["say"])
import sys
st=dict(one_shot=True,archive=True,loop=True,tts="barli",slug="nye-hour-by-hour",topic="news",seed=417,outfit="reporter",
 german=["Friedrichshain","Mehringplatz","Neukölln","Frankfurter Tor","Lichterfelde"],scenes=S,
 send_to="Someone who heard the sirens and wants to know what happened",
 pinned_comment="Numbers are preliminary (Berlin police, interior ministry and fire brigade, 1 January). What did you hear or see in your street?",
 story_poll=dict(q="New Year's Eve in your street?",a="Chaos",b="Quiet"),
 caption=dict(text="""Berlin New Year's Eve 2026/27: what happened, hour by hour 🎆🚨
What happened in Berlin on New Year's Eve? The night in times and numbers 🕙

🪧 Evening: two marches in Friedrichshain, up to 350 people each. One was limited to a rally after repeated pyrotechnics
☕ 23:30 Mehringplatz: café windows broken, fireworks thrown inside. Nobody hurt
🏍️ 23:30 Neukölln: a bin and three motorbikes set on fire
🏫 00:10 Lichterfelde: fireworks set off in a primary school, a classroom window front blown out
🎇 00:20 Unter den Linden: a rocket hit an officer in the back of the head. He had burns and stayed on duty
🛴 After 03:30 Frankfurter Tor: about 20 people threw e-scooters into a fire

🔢 409 arrests and detentions (last year: more than 420)
👮 28 police officers hurt in the operation, 11 more on regular duty
🚒 647 fires, 1,611 fire brigade calls (last year: 1,830)
🏥 One hospital alone treated more than 30 people for firework injuries, some only 12 years old
🎉 Around 20,000 people celebrated at Brandenburg Gate

📝 Figures are preliminary (1 January). Drawings are illustrations, photos are from the archive 📷

👯 Who in your group slept through all of it? 😴

🐻 Follow @berlinin30 for Berlin, explained.""",
 alt_text="Animated Berlin bear as a reporter over a night map of Berlin. An LED clock goes through New Year's Eve: 23:30 Mehringplatz and Neukölln, 00:10 a primary school in Lichterfelde, 00:20 Unter den Linden, after 03:30 Frankfurter Tor. 409 arrests, 28 officers hurt.",
 hashtags=["berlin","silvester","berlinnews"]),
 sources=[dict(name="Polizei Berlin, press release 0009, 1 Jan 2027",url="https://www.berlin.de/polizei/polizeimeldungen/2027/pressemitteilung.1757361.php"),
  dict(name="Senatsverwaltung für Inneres und Sport, 1 Jan 2027",url="https://www.berlin.de/sen/inneres/presse/pressemitteilungen/2027/pressemitteilung.1757355.php"),
  dict(name="Tagesspiegel / dpa, 1 Jan 2027",url="https://www.tagesspiegel.de/berlin/dpa-jahreswechsel-silvester-bilanz-400-festnahmen-rund-30-boller-verletzte-16473517.html"),
  dict(name="Berlin Echo, fire brigade numbers compared",url="https://berlinecho.de/silvester-bilanz-berlin/")])
json.dump(st,open("stories/2027-01-02-nye-hour-by-hour/story.json","w"),ensure_ascii=False,indent=1)
print(sum(len(s["say"].split()) for s in S))
