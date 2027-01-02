# Berlin in 30 — daily Instagram Reel

Instagram account **Berlin in 30** (owner: Skip). Daily ~30-second Reels in **English** for **young internationals in Berlin**
(students, Erasmus, expats, remote workers, people who just moved). Presenter: **Bärli**, an animated Berlin bear (brown, red-white scarf, red sneakers).
Voice: Gemini TTS `en-us-podcaster-5` (story `"tts": "barli"`, see **Voice** below). Goal: the best Berlin account on Instagram — videos people watch to the end, rewatch, save and send to friends.
Sister project of BCN in 30 (same engine, same rules; only the city, mascot and pronunciation change).

## Breakout checklist (read first; 87 reels, 3-19 Dec 2026, details below)
1. **Topic**: a place + its price, a free plan, a BEST OF food list or money news for everyone (50-83% broke out). Rules, housing,
   German words, culture facts and the season itself rarely break out (20-38%): only with a money/plan angle. One resident secret
   every 2-3 days for follows. Score candidates first: `python -m ber30.ideas "hook" --series "..." --topic ...` (tier A broke out
   68%, C 26% in the back-test); make A ideas, B only with a strong picture. **Food is now the strongest series** (20 Dec: BEST OF
   food 3 of 3 since the v4 look; Indian Part 2 = 2,463 views, the record, sends 1.6%, saves 1.7%): make food reels as Part 1 + Part 2.
   Story `"part": [1, 2]` does the packaging: sticker "BEST OF BERLIN · PART 1/2", caption "PART 1/2 · ...", pill "FOLLOW FOR PART 2",
   posting notes in caption.txt; the QA wants Part 1 to say what Part 2 brings. **Follows** (Metricool, 11-19 Dec): resident-secret days
   7-8 new followers per 1,000 views, food and sight days 2-3: reach comes from food/TvL, followers from LOCALS DON'T TELL YOU.
   **Check `ber30/facts.py` first** (out-of-date "facts": the free Museumssonntag ended in Dec 2024; ideas + QA warn) and add every trap you find.
   **Nightlife is the new #1 (21 Dec, rounds 399-418)**: NYE club reels broke out 4 of 5: 82-hour party 11,211 views + 384 shares
   (3.4% sends, the record by far), free re-entry 4,469 (83 shares), Tresor 2,018, Renate 1,304; followers +77 that day (the best day ever).
   Formula: ONE named club + hours / door / re-entry facts + "who are you taking?". Ravers send to their crew: sends beat saves 4:1.
   **Stacking is fine**: 3 NYE reels on 20 Dec all broke out, and Kater (2nd "60 hours" reel in a row, 349 views after 11 h) reached
   1,369 by 25 Dec. Judge a reel after 24 h, never after a few hours. `ideas` scores club hooks at 80%; the season word in a club hook
   costs little (the party IS the season), elsewhere the season-first warning stays.
   **Rounds 419-438 (25 Dec, 24 reels 19-24 Dec)**: nightlife 6 of 7 broke out (Berghain tickets 5,731 views, 66.9% hold, 18 s watch =
   best watch ever; 82 h party now 14,823 / 542 shares, re-entry 6,597); food 4 of 4 on 21-23 Dec (döner 2,833, 58 shares);
   culture/history/TV 0 of 3 (Boxing Day 194, Wall 1963 269, Cinderella 145). **24 December is a dead day**: all 5 reels flopped
   (145-269 views, even 58% hold): Germany is with family. Don't spend good reels on 24 Dec evening or 31 Dec evening; post the NYE
   reels by 30 Dec. Followers 167 → 317 in 5 days (19-24 Dec). **Formula fatigue**: "Berlin's best X isn't Y" opened 6 reels in
   3 days and "...isn't Berghain" 3: the QA now warns when a hook template ran 2+ times within 7 days. Vary the sentence shape.
   **Format rounds 439-458 (25 Dec, voice-clip lengths of the same 24 reels)**: the average viewer leaves at ~10 s (29% of a ~35 s
   reel), during scene 2, so scenes 4-7 reach under a third of viewers. Scene 2 as background (what the name means, a year, "classic":
   Cinderella, Turkish breakfast, Boxing Day, khachapuri) went with 4-7 s watch; scene 2 with the news itself (the name + fact/price/rule)
   with 9-18 s. QA warns on background scene 2s. 37-42 s reels kept 10-24% watch vs 28-43% at 32-36 s: ~75-80 words. Hook length 5-5.4 s
   did not hurt (82 h party): QA now warns only above 5.6 s. Best watch ever (Berghain tickets, 18 s) = a hook that opens a tension
   ("tickets now, but the bouncer can still say no") and scenes that each answer one practical question about it; the flops' hooks
   gave the payoff away in sentence 2 ("It was fish.") and left nothing to stay for. `rank` countdowns flopped again (khachapuri, Turkish).
2. **Hook**: a statement, never a question or a count; the named thing (place, dish, object) in sentence 1; the season not in sentence 1;
   a twist ("isn't", "same", "still", "zero"). Run `python -m ber30.hooks "..."` on 3 drafts, keep the best (aim >= 61).
3. **Hook picture**: the named thing, recognisable in one second, and BRIGHT (dark covers held ~45% vs ~59%; the build lifts dark
   hook shots from 21 Dec, `"hook_lift"`). Cover text 4 words or fewer (52% broke out vs 18% at 7+). A clip only if it shows that thing.
4. **Body**: 6-7 scenes, ~80 words, scene 2 = the comparison (`split` / `versus`) or the new fact, a second still (`photo_b`) on any
   scene over 3.6 s (`python -m ber30.photos suggest story.json` lists library candidates), no quiz unless the answer is a real shock.
5. **End**: verdict stamp, follow pill with a reason, question that loops back into the hook.
6. **Packaging**: **Lots of emojis in every caption (Gabriel, 21 Dec 2026: "always put lots of emojis")**: 1-2 on caption lines 1-2, one leading emoji on every fact line/bullet (🕙 time, 🎧 lineup, 💶/💳 money, 🔞 age, 🎟️ tickets, 📍 place, 👯 who-with, 🐻 follow line); never in on-screen text. "Berlin" + topic in caption line 1, the search phrase in line 2, venues' verified @handles, max 5 hashtags,
   carousel delivered with the reel, hook pose different from the last reel, Bärli dressed for the topic (`outfit` / `prop`; QA suggests one).
   A "who with" line on plans (friends / visitors / "who are you taking?"): sends 1.0% vs 0.4%. caption.txt lists the tagged venues as
   **collab invites** (Instagram: Tag people → Invite collaborator): an accepted invite shows the reel to the venue's followers too.
7. **QA >= 90** (90+ broke out 79%, below that ~30%). Fix every hook warning first. Since the v4 look the 3-s hold is the whole game:
   hold >= 45% broke out 10 of 11, below 45% 1 of 4. Length (24-38 s) and scene pacing made no difference (rounds 99-130, 20 Dec).
8. **Volume**: views per reel stayed ~600-900 whether 1 or 7 reels went out that day, so 2-3 good reels a day = 2-3x the breakouts.
9. **Second chances**: a reel with >= 55% 3-s hold but < 700 views was unlucky: repost it as a Trial reel. A flop locks in within
   ~48 h (+0.4%/day) and won't recover on its own, but breakouts keep growing 2-3%/day (Indian Part 2 2,463 → 2,632 in 2 days); a remake with the same weak hook flops again
   (lights second chance: 180 views, 39% hold).
10. **Every week**: `python -m ber30.insights rows.json` on fresh Metricool data, then update this list.

## Brainstorm of 1 Jan 2027 (97 reels, 10-31 Dec; proposal, waiting for Gabriel's OK and a 2-week test)
- **HOW first**: reels that explain how to do something (get in, get home, which ticket, what time) passed 2,000 reach 12 of 21 times; one-party portraits 1 of 18, food 3 of 16,
  culture 0 of 8. Turn a portrait into a HOW ("this party lasts 33 hours" -> "how to get in after 4 am"). `ideas --kind how|portrait|food|price|culture|list` scores it.
- Openings with "This Berlin..." 2 of 18 vs 15 of 78: avoid (`ideas` warns). Reach goes with average watch (r .76) and shares (.64), not with length.
- Voice, title and captions said the same words three times: one text on screen. Something that advances all reel long (clock, delay, price, "3 ways"). A twist in scene 3-4. Last line leads back to the first.
- **`"one_shot": true`** (`ber30/oneshot.py`, options in its docstring; example `stories/2027-01-08-tunnel-closed`): the reel is ONE flight over the 3D map. Every scene is a `citymap` with `shots`, `lines`,
  `cuts`, `rails`; `trains` (sbahn, ubahn, regio, bus, walk) have Bärli at the wheel, `windows` open photos / video out of their place, story `count` + scene `tick` fill "WAYS AROUND 1 2 3". For transport, routes, areas.
- **`"board": true`** (example `stories/2027-01-09-bvg-taxi`): a stop's LED display is the only headline; scene `"board": [{"at": "@word", "rows": [["NIGHT BUS", "+14 min"]]}]` changes on the spoken word. Real photos or
  drawn sets fill the screen below. For rules, prices, times, deadlines. Every number on it is a fact: check it.
- **`"clean": true`** (any normal reel, off by default): no name, tag, progress bar, teaser, sticker or pavement, logo only after 2.5 s; in `number` / `headline` scenes the big words appear when the voice says them and then
  leave the photo alone (`"hold": true` on a scene keeps them). Compare it in the same test.
- one_shot for the news (`stories/2027-01-02-nye-hour-by-hour`, 2 Jan 2027): scene `"board"` also works inside one_shot (the LED display is the clock of the story), `windows` with `"use": "toon"` open a drawn scene out of its
  place on the map, `"fires"` leave a flame / burst / green tick burning at each place until the end, story `"archive": true` = credits say "Archive photo". Drawn sets `aula` (classroom, windows blown out) and `foguera` (fire at Frankfurter Tor or Kiehlufer).
- one_shot and board: no hook / cta template needed, times are `"@word±s"`, sounds only for things that move (doors, rail, brake, relay). Keep the title until after the vehicle has passed it.
- Plan, January topics and sources: the doc "Berlin in 30: pla per millorar els reels".

## Daily routine (scheduled run)
1. **Setup**: `bash setup.sh` (Python deps, Kokoro voice model, ffmpeg). ~2 min.
2. **Avoid repeats**: list `stories/` and read the last ~10 `story.json`. Never repeat a story or angle from the last 14 days.
3. **Find news** (last 24–48 h, max 3 days old) with WebSearch / WebFetch. Sources, in this order:
   - English: berlin.de (official, has English pages), The Berlin Spectator, Exberliner, The Local Germany, IamExpat, BVG / S-Bahn Berlin for transport.
   - Local (German): rbb24, Berliner Zeitung, Berliner Morgenpost, Tagesspiegel (free articles only), tip Berlin, Mit Vergnügen, Berliner Kurier.
   - RENT WATCH data: Berliner Mietspiegel, IBB Wohnungsmarktbericht, Amt für Statistik Berlin-Brandenburg, as covered by rbb24 / Tagesspiegel.
   - Avoid paywalled articles (Tagesspiegel Plus, Morgenpost+). Never copy text or photos from news sites: rewrite in our own words.
4. **Pick ONE story** using the rules below. Verify every number/date in at least one primary or second source. When sources disagree
   (e.g. opening hour 11 vs 12), say only what all sources agree on ("before 2 pm") or use the official source.
5. **Photos**: `python -m ber30.photos search "<query>"` → Read `cache/search_sheet.jpg`, choose 3–6. Only OK licences (CC0 / PD / CC BY / CC BY-SA).
   Wikimedia sometimes rate-limits: run searches one at a time with `timeout 120`; if a search hangs, kill it and retry with another query.
   Every photo fetched is also copied to `assets/photos/` (image + credit JSON): **commit that folder** so later sessions can rebuild the reel even
   where Wikimedia is blocked (cloud sessions: the network proxy refuses Wikimedia; the build now detects this in one try and continues without photos).
   Without a photo a scene gets the branded night background with the Berlin skyline, which is fine; photos are still better for places and food.
   ALWAYS open the actual photo and check it shows what the scene says. No logos as main subject, no copyrighted characters,
   no recognisable private people in the foreground (crowds from behind are fine). Never the BVG logo, the Ampelmännchen brand, or the Buddy Bär designs.
6. **Write** `stories/YYYY-MM-DD-<slug>/story.json` (schema below; copy an existing story).
7. **Preview**: `python -m ber30.build stories/<dir>/story.json --preview` → check length and Read `preview.jpg`. Fix every `!` warning.
8. **Render**: `python -m ber30.build stories/<dir>/story.json` → `reel.mp4`, `cover.jpg`, `caption.txt`. Grab 2–3 frames with ffmpeg and look at them.
   Fast check of single full-size frames without re-rendering: `python -m ber30.frames stories/<dir>/story.json --scene 2 5` (or times in seconds; `--safe`).
9. **Commit + push** the story folder (reel.mp4 is git-ignored).
10. **Deliver**: SendUserFile `reel.mp4` + `caption.txt` (+ `carousel/` if built), then a short message **in Catalan**: headline, why it was chosen,
    who would send it to whom, sources (links), suggested posting time, what Skip should double-check.

## What to cover (priority order)
**Breadth test first (Dec 2026 data):** would most people living in Berlin care? Median views: money/prices 1,171 · €X vs €0 / free 622 ·
everyday surprises 350 · calendar warnings 235 · paperwork/rules/rent 169. Narrow paperwork (Abmeldung, WBS, Kaution, old tax years) only when
nearly everyone is affected. **Sends**: the most-sent reels (2.3–3.8% of viewers vs 1.0% average) were free or time-limited things to do
with friends (Yeah 27 tickets, ice rink €4, shops closed 4 days): put the date/price on screen.
**v7 data (19 Dec 2026, 25 reels 13-19 Dec, after the v4/v5 look):** once the look was fixed, the TOPIC decides. Broke out (700+ views):
a place to go + its price (€X vs €0, free culture) 7 of 8 · BEST OF BERLIN food 2 of 2 · money news for everyone 1 of 1 · deadlines/rules/bins/
tickets 1 of 5 · culture facts, German words, events 0 of 4 · Christmas-market lists 0 of 2. **Views ≠ follows**: tourist-sight days gave ~2
follows per 1,000 views, resident insider days (library card, Philharmonie lunch concert, Yeah 27 tickets) 7-8 per 1,000.
**Weekly mix**: ~2 TOURIST vs LOCAL / FREE BERLIN place reels (reach) + ~2 LOCALS DON'T TELL YOU resident secrets (follows: things only people
who live here can use: library card, Bürgeramt hacks, lunch concerts, cheap tickets) + 1 BEST OF BERLIN food (multi-part when it fits) +
1 money/news reel that hits everyone. Deadlines, rules and culture facts only with a strong money or plan angle.
1. Housing / rent / WG-hunting / Anmeldung · 2. Transport (U-Bahn, S-Bahn, BVG strikes, closures, Deutschlandticket) · 3. Plans & leisure
(free/cheap things, lakes, parks, flea markets, festivals) · 4. Jobs & money (wages, prices, cost of living, taxes) · 5. Rules & fines that affect you
(Ruhezeit, recycling/Pfand, Rundfunkbeitrag, fare dodging, e-scooters) · 6. City & weather · 7. Viral curiosities.
- **Money-saving / free plans perform best**. On weekends prefer a "save money / plan" video.
- **Sport only for big moments** (Union or Hertha in a huge match, a final in Berlin). Otherwise skip.
- **Avoid**: party politics and elections (unless a measure directly affects young people — then neutral), crime/incidents, contentious labour
  disputes (a BVG strike is covered only as "what runs / what doesn't", never who is right), anything we cannot verify. One neutral sentence per side in a debate.

## Script rules — MAXIMUM ATTENTION (most important section)
Clickbait in framing, never in facts: exaggerate the angle, never invent or distort numbers.

**Scene 1 = the hook (0–3 s) — ALWAYS. The build refuses a story whose first scene is not `hook`.**
- **Hook v4 (analytics pass, 13 Dec 2026, 63 reels in Metricool) — use it on every new reel:** story `"hook_style": "full"`.
  The hook's photo/video plays full-bleed and bright (no pavement, no sunburst, Bärli small in the corner). The hook `say` has TWO short
  sentences: at the start of the second one comes the BEAT (cut to the scene's `"cut": {"video": "File:..", "photo": "File:.."}` shot,
  white flash, punch-in) and `visual.lines2` replaces `lines` (e.g. lines "€15 / TO GET IN?" → lines2 "LOCALS / PAY €0"). Beat by ~2 s.
  `"beat": <seconds>` overrides; `"hook_dim"` (default 0.06) and `"bear_x"` tune it. The cut shot must also show what is said.
- **Say the surprising fact first.** Never open with a question that picks out a group ("Leaving Berlin?", "Sending presents abroad?",
  "Moving out?"): those hooks got median 169 views / 42% 3-s hold vs 382 / 47% for statements. Price questions ("€20 for this view?") are fine.
  Best holds: an odd statement about normal life ("The yellow bin and the orange bin are the same bin" 69%, "Never ask for a Berliner" 65%).
- **Hook picture = the named thing itself (v7, 19 Dec 2026)**: best 3-s holds had a subject you recognise in one second (Teufelsberg domes
  60.7%, the Wall 60.1%, a dosa 66.8%, a taco spit 58.3%, a Trabant clip 57.3%). Generic pictures held worst: mall interiors (vouchers 38.3%,
  shopping Sunday 44.5%), a coffee machine for minimum wage (44.9%), a street of lights (39.0%), a logo (BSR bins 43.0%).
  If the topic has no iconic picture, find the most concrete object in it (the voucher card itself, a payslip, a bin lorry), never a logo.
- **Round 4 (34 hooks matched to their stories, 19 Dec 2026)**: a video hook alone does NOT hold better (median 46% vs 45% for stills):
  pick the clip only when it shows the named thing; an iconic still beats a generic clip. Price QUESTIONS held 28-45% ("Twenty euros for
  this view?" 39.8%, "Fifteen euros to get in here?" 45.4%) vs 52-61% for the statement ("Tourists pay eighteen fifty for the Wall. Locals
  pay zero." 60.1%): say it as a fact. The QA now warns on price-question hooks and generic hook photos (mall interiors, escalators, coffee, gift boxes, office).
- **Don't open with the season (round 15, 87 reels)**: hooks whose first sentence says Christmas / New Year's Eve / Silvester held 40% vs
  47.5% and broke out 25% vs 46% (every account posts the season). Lead with the concrete thing, the date second: "Berlin's shops close for
  four days. From Christmas Eve." The QA warns. Best holds were odd facts about normal life ("the yellow bin and the orange bin are the same
  bin" 68.3%), a named dish/place with a twist ("isn't a curry. It's a giant, crispy dosa." 66.8%) and "Tourists pay X for [named thing]".
- **High hold but few views = bad luck, not a bad reel**: Berlin-Paris (58.6% hold, 278 views) and the BVG monthly (55.4%, 309) held like
  breakouts. Repost such reels as Trial reels (unchanged, or with a fresh first frame) before making a new one on the same topic.
- **Hook checker (v7)**: `python -m ber30.hooks "Your hook line."` rates a draft in a second with the rules above (season, question, count,
  named thing, twist, length) and says what to fix. Write 3 drafts, keep the best. Past hooks: bottom third scored <=45 and broke out 17%,
  top third >=61 and broke out 55-59% (in-sample). The QA prints the score and warns below 46.
- `hook` template: 2–3 short lines, hot words coloured (`hot`), a `sticker` topic tag, optional `icon`. Frame 0 = the cover, hook text big.
- Hook formulas: shocking fact, contrast ("Rents froze… so why is your WG €750?"), money ("€2 vs €0: same Christmas market"), warning
  ("Don't take the S-Bahn on Friday if…"), secret ("Berliners don't tell tourists this"), "you're doing it wrong", numbers that sound impossible.
- Bärli reacts strongly in scene 1 (`emotion`: `shock`, `euro`, `star`), `jump`, `move: shake`.

- **No list openers** (14 Dec 2026 data): "Berlin's ten best Christmas markets" held 23.5% at 3 s (avg watch 3.7 s), "Three Christmas
  markets, one train" 29.7%; one concrete surprise held 45–65% ("Berlin to Paris. No change of train. It's back." 64.7%). Lead with the
  single best item ("Berlin's best Christmas market costs €0."), reveal the list after the beat. The QA warns on count-first hooks.
- **Views are all-or-nothing (71 reels, 3–14 Dec 2026):** a reel either stays at ~150 views (only the first test audience) or breaks out
  to 900–2,300. 22 of 71 broke out (31%). The same ice-rink reel posted twice got 1,734 and 253: there is luck in it, so every reel is
  a ticket. Breakouts had longer watch time (11.2 s vs 8.6 s median) and more sends/saves; the 3-s hold barely differs (48% vs 45%).
  Posting several at once did NOT hurt: batches of 6 averaged 764 views per reel vs 502 for single posts. Days with 6+ reels made
  7–14k views; days with 1 reel made 150–1,500. Fewer reels = fewer breakouts.
- **What the breakouts share** (breakout rate by hook type): warning / "never" statements 60% (n=5), "Tourists pay X. Locals pay Y." 57%
  (n=7), plain surprising statements 42%; audience questions 8% (n=13), count/list openers 0% (n=7). Christmas-market reels 0 of 4
  (saturated topic: every account posts them). Top hooks: "Tourists pay twenty euros for this view. Locals pay zero." · "Warning: at
  Christmas, Berlin's shops close for four days in a row." · "At four in the morning, Berlin's U-Bahn is still running."
- **6–7 scenes, not 8–9**: reels with ≤7 scenes broke out 40% of the time, 8 scenes 12%, 9+ 0% (also within 3–6 Dec alone: 44% vs 0%).
  `rank` countdowns (12% vs 33%) and `map` scenes (20% vs 33%) under-perform; `number` scenes over-perform (36% vs 21%). The QA warns at 8+.

**Look v5 (14 Dec 2026, opt-in: story `"scene_style": "full"`)** — makes the middle of the reel feel like footage, not slides:
- Scenes 2+ show their photo SHARP and full-bleed (no blurred copy + small card): dark shade only behind the title (top) and captions
  (bottom), stronger on bright photos, plus a soft dark halo under all text. Bärli shrinks and steps aside.
- Very bright photos (receipts, documents, white sky: band luminance > 150) keep the framed card automatically; `"full": false` on a scene forces the card.
- **Jump cuts**: every photo scene longer than ~3.4 s re-frames once at a word boundary near its middle (zoom ×1.14 + side shift + punch),
  so the picture changes every ~2 s. `"jumps": false` switches off. Pick photos >= 1200 px: full-bleed shows softness.

**Photo B (v7, 19 Dec 2026)** — zooms are off (Gabriel), so a long scene needs a second picture to keep a new visual every ~2 s:
scene `"photo_b": "File:..."` (+ optional `"focus_b"`, `"b_at"` seconds) = a second still of the same subject; the build cuts to it with a soft
0.2 s cross-fade at a word boundary near the middle of the scene (no zoom, no jump). Works on full-bleed and photo-card scenes (not map/split/
guess/cta). The photo bot downloads it like `photo`; the header credit switches with it. The QA warns when a scene holds one still for over
3.6 s without `photo_b` or `video`. Same rules as any photo: it must show what the scene says, fresh (14 days), >= 1200 px.

**Round 5 (87 reels matched to their stories)**: scene 2 as `versus` or `split` broke out 60-67% (n=14), as a plain `headline` 33% (n=52).
70-80 spoken words broke out 67% (n=6), 80-90 40%, 90+ 36%: aim ~80 words (the QA warns above 88).

**Scene 2 must add something new (v7, to test)**: the hook already gives the payoff ("Locals pay €0"), so scene 2 should not just say it
again. Give the name + the new fact ("Tourist: ten euros for the Teufelsberg. Local: the hill right next to it, open any time."), or keep
one thing back from the hook (the name, the place, the date) and reveal it in scene 2.

**Dark photo in scenes 2+ (22 Dec 2026)**: scene `"lift": 0.42` brightens a dark still like `hook_lift` does for the hook (off by default).

**Split screen for TOURIST vs LOCAL (14 Dec 2026, template `split`)** — the format that breaks out most (57%):
`"visual": {"type": "split", "top": {"label": "Tourist", "place": "DDR Museum", "price": "€13.90"}, "bottom": {"label": "Local",
"place": "Kulturbrauerei", "price": "€0"}}` + scene `"photo"` (top half) and `"photo2"` (bottom half; the bot downloads it).
The tourist price appears, a red strike crosses it (`strike_at`), VS badge on the seam, then the local price pops (`reveal_at`).
Say both prices in that scene's line ("Tourist: thirteen ninety. Local: zero."). `focus` / `focus2` move the crops sideways;
`zoom` / `zoom2` (1-1.5) + `focus_y` / `focus2_y` (0 top, 1 bottom) move them up/down: a wide photo in a half slot can be mostly sky
(the Charlottenburg garden half showed clouds behind "€0", fixed with `"zoom2": 1.5, "focus2_y": 0.9`). Check the split frame every time.

**No sudden zooms (Gabriel, 15 Dec 2026)**: he dislikes the jump-cut re-frames, the hook snap-in and the punch-ins on beats.
For stories dated 2026-12-15 or later the build sets `"jumps": false`, `"snap": false`, `"punches": false` by default (the scene
transition and the slow push-in stay). Don't switch them back on unless Gabriel asks.

**Format v6 (14 Dec 2026, on by default for stories dated 2026-12-15 or later)**: `hook_style`, `scene_style` = "full" and `loop` = true
are set automatically (build + QA); set them to something else in story.json only for a reason.
- **Loop ending**: the last 0.4 s melt into frame 0, so Instagram's replay looks like one continuous video (rewatches = watch time).
  Give the `cta` scene the SAME `"photo"` as the hook (QA counts that as good, not as a repeat) and end on a line that leads back
  into the hook ("Sixteen ninety or zero?" → "Tourists pay sixteen ninety…"). `"loop": false` switches it off.
- **Bärli's verdict** on the `cta`: `"verdict": "GO FOR €0"` (+ optional `"verdict_color"`, `"verdict_at"`): a rubber stamp slams down
  with a thud ("BÄRLI'S VERDICT" under it), then makes room for the follow pill. A recurring payoff: use it on every money/plans reel
  (WORTH IT · SKIP IT · GO FOR €0 · BOOK NOW · GO EARLY). It replaces the bubble.
- **Follow reason (v7)**: the follow pill now says why to follow: "FOLLOW FOR LOCAL PRICES", "FOLLOW FOR BERLIN SECRETS", "FOLLOW FOR MONEY TIPS"
  (`brand.FOLLOW_REASON` per series, else `TOPIC_REASON` per topic). Override with cta `"follow_reason": "PART 2"`; `""` brings back
  "FOLLOW BERLIN IN 30" (the handle stays under the logo). Keep the spoken follow line matching it.
- **Trial reels (v7)**: story `"trial": true` adds a note to caption.txt to post it as an Instagram Trial reel (shown to non-followers
  first). Use it for second-chance remakes and hook tests, so a flop doesn't reach followers twice.
- **Snap-in on still hooks**: a photo hook (no video) zooms in fast during the first 0.6 s (frame 0 = the cover stays unchanged).
  `"snap": false` switches it off. A video hook is still better.
- **Split sync**: the red strike lands when the bottom label ("Local") is said and the €0 pops when its price is said (word timings);
  `strike_at` / `reveal_at` override. Strike = whoosh, reveal = cash + thud.

**Keep them watching**
- Scene 2 opens a loop ("Wait for the three-day market"); story-level `"teaser": {"text","from":1,"to":<scene before the payoff>}`.
- Best fact last, then an easy question tied to the hook + a follow line WITH a reason ("Follow Berlin in thirty for free Berlin, every day!"): 40k views gave only ~90 follows. Ideally the last line flows back into the first.
- One idea per scene, a new visual every 2–4 s, 6–7 scenes (data above: 8+ scenes rarely break out). Change Bärli's emotion often. `zoom` 0.14–0.18, `dim` 0.32–0.38.
- Length: ~30 s is a guide. German names make lines longer: cut filler words, never a good fact or the payoff.
- No engagement bait ("comment YES", "tag 3 friends", "send this to…", "share"). Genuine questions are fine.

**Voice (Gabriel, 14 Dec 2026, after a 3-round voice lab of 40 takes)**: every new story sets `"tts": "barli"` = Google Gemini TTS
(`gemini-3.8-flash-tts`, voice `en-us-podcaster-5`, style `voice.STYLE_BARLI`: clear + brisk creator, understandable for NON-native speakers, hooky).
- Needs `GEMINI_API_KEY` (cloud env var, or the repo secret for the voice bot `.github/workflows/voice-bot.yml`, which renders on push).
  Free tier: 10 takes/day per model, so the whole script is ONE request (`<long pause>` between scenes), cut back into scenes by DTW
  alignment against a Kokoro guide take; at the daily limit it falls back to Flash-Lite (same voice). Clips are cached in
  `stories/<dir>/voice/` (commit them): rebuilding without text changes costs nothing. Without key or clips the build falls back to
  Kokoro and prints `! VOICE`: never deliver such a build.
- **Write ~70 words for ~35 s**: a natural voice speaks ~2.3 words/s (Kokoro was pushed to 2.85, which sounded robotic). Never time-stretch
  the voice (quality drops a lot); long in-line pauses are trimmed automatically (`max_gap` 0.3 s).
- Per-scene `"say_tts"` overrides the spoken text only, for inline Gemini tags: `<short pause>` before a payoff, `<laugh>`, `<sigh>`.
- Gemini pronounces German names itself (Whisper heard "Schloss Charlottenburg" correctly); `german.py` phonemes only apply to Kokoro.
- Voice lab for new experiments: `voicelab/<name>.json` + `python -m ber30.voicelab` (workflow `voice.yml` renders Qwen3-TTS / Chatterbox on
  GitHub runners and scores UTMOS + Whisper WER). Round results live on branch `voice-lab` (assets/voicelab/).

**Pronunciation (Skip's explicit choice)**: German words are pronounced in **real German** inside the English narration.
Write them in proper German spelling in `say` (Weihnachtsmarkt, Glühwein, Pfand, Anmeldung, Bürgeramt, Kreuzberg, Neukölln, Karl-Marx-Straße…),
never respelled in English. `ber30/german.py` detects them from `WORDS` and speaks them with espeak `de` phonemes (+ fixes: ü, -er, uvular r).
New words → add to `WORDS` (or story `"german": ["Teufelsberg"]`); if one sounds wrong, add hand-written IPA to `OVERRIDE`.
Line names (U7, S41) are read "U seven", "S forty-one" automatically. English hacks only for non-German things: "Berlin in thirty".
- Numbers spelled out in `say`, digits in `show`. Mention a day of the week together with its date ("Friday, 4 December").
- Emotions: `shock` `euro` `happy` `star` `heart` `laugh` `cool` `wink` `worried` `sad` `angry` `think`, and since 20 Dec 2026 (Gabriel: more
  expressions, as cute as possible): `yum` (food, tongue out + "YUM!") · `aww` (huge shiny eyes) · `shy` · `party` (confetti + notes, dances) ·
  `smug` (Berliner Schnauze, "told you") · `grumpy` (BVG delays, Bürgeramt) · `sleepy` (Zzz) · `dizzy` (confusing rules) · `cold` (shivers) · `cheeky`.
  Moves: `shake` `hop` `dance` `spin` `peek` `slide` `bounce`.
- **Wardrobe (Gabriel, 20 Dec 2026: Bärli dresses for each video; "adapt it to the particular video")**. Story OR scene keys:
  `"outfit"` clothes: `indian` (kurta + marigold garland) · `party` (black club look, glow sticks, bum bag) · `nye` (party + cone hat) · `chef` ·
  `office` (blazer, tie, glasses: paperwork) · `conductor` (train staff uniform + peaked `cap`: tickets, U-Bahn, S-Bahn, strikes) · `puffer` (orange, + charcoal beanie) · `football` · `xmas` (Christmas jumper) · `tourist` (flower shirt,
  camera, bucket hat: TOURIST vs LOCAL) · `rain` (yellow raincoat + rain hat) · `hiviz` (vest + hard hat: closures, Baustelle) · `pyjamas`
  (+ nightcap: Sundays, Ruhezeit) · `detective` (trench + fedora: secrets, LOCALS DON'T TELL YOU) · `fancy` (tux + top hat: opera, gala) ·
  `hoodie` (students, WG) · `tracksuit` (red/white) · `lake` (striped shirt + straw hat).
  `"hat"`: `santa` `beanie` `summer` `toque` `party` `hardhat` `nightcap` `tophat` `souwester` `bucket` `fedora` `crown` (#1 reveal) `headphones` `cap` `none`.
  `"prop"` (held in his right paw): `doener` `currywurst` `pretzel` `pizza` `coffee` `gluehwein` `icecream` `sparkler` `umbrella` `magnifier`
  `phone` `ticket` `gift` `bag` `book` `money` `balloon` `camera`. `"outfit_colour": [r, g, b]` recolours the clothes for one reel.
  Each outfit brings its own hat, but 1–25 December the Santa hat stays on whatever the clothes (only an explicit `"hat"` replaces it).
  **Nothing Christmassy after Christmas (Gabriel, 26 Dec 2026)**: no Santa hat, no `xmas` jumper, and nothing that only looks like it (red + white hat with a pompom, green + red clothes).
- **85 more outfits + 39 more expressions (Gabriel, 1 Jan 2027: "moltes més expressions i moltíssimes més vestimentes")**. Same keys (`"outfit"`, `"emotion"`), story or scene.
  A reel should use a NEW look: don't repeat an outfit within 7 days, and change the expression every scene. Look at them: `python -m ber30.wardrobe sheet out.jpg [names]` / `faces out.jpg [names]`.
  - Outfits by topic (each brings its own hat; `"hat": "none"` = bare head; `"hat"` also takes any hat name from `wardrobe.HATS`):
    jobs `baker barista kebab firefighter binman doctor judge graduate handyman painter bouncer dj scientist pilot waiter courier` ·
    nights + style `punk raver goth disco rocker hiphop diva glitter denim hipster startup` · home + weather `bathrobe wintercoat flu sauna gardener` ·
    sport `swim diver cyclist runner skater boxer yoga skier hockey basketball tennis hiker sailor` ·
    he IS the thing `doenersuit pretzelsuit berliner asparagus avocado mate tvtower trabi ubahnsuit movingbox dustbin mirrorball` ·
    animals `fox boar raccoon pigeon unicorn dino bee bunny` · festivals `dirndl lederhosen carnival jester pirate vampire ghost witch pumpkin hippie` ·
    characters `superhero astronaut robot ninja king knight wizard groom bride grandma`. Topics of each: `wardrobe.OUT[name]["tags"]`; the QA suggests from them.
  - 68 more (1 Jan 2027, `ber30/closet.py` + `suits.py`): work `postie barber beekeeper mechanic chimneysweep nurse teacher photographer reporter pizzaiolo iceseller bellhop` ·
    stage + style `busker mime ballet maestro clown gamer aerobics dandy flapper spy` (dandy / flapper = 1920s Berlin) · sport `lifeguard referee climber pingpong karate varsity` ·
    home + weather `duvet raincape overslept knit` · he IS Berlin `currywurst sbahn bus gate wall trafficlight litfass` · he IS the thing `parcel letter piggybank receipt washer radiator clock` ·
    food `coffeecup icecream pizza burger egg pineapple mushroom cactus` · animals `crow duck squirrel panda frog owl cat hedgehog` · characters `mummy skeleton alien viking cupid roman`.
    Best for the topic itself: letter = post from the Amt, receipt = prices, radiator = heating bill, piggybank = saving, sbahn / bus = transport news. Big suits are wide: captions cover their lower edge.
  - 26 more expressions (`ber30/faces_more.py`): `facepalm peekaboo salute chefskiss eyeroll sideeye joytears gasp lipbite stuffed brainfreeze dreamy frozen calculating loading melting shrugging
    grinning jealous listening searching yawning squinting spicy bubblegum singing` (calculating = prices, loading = Bürgeramt or slow apps, searching = flats, spicy = food, frozen = cold).
  - Expressions (when to use: `faces.MEANS`): `proud kiss scheming confused suspicious blushing crying furious disgusted sick scared relieved bored tired mindblown drooling munch whistle
    shush determined begging hypnotised ouch hot yay skeptical deadpan nervous sneeze angel devil zen broke idea speechless pout starstruck offended giggle`.
    They move by themselves (tears, steam, blinking) and bring their own gesture (finger on the lips, paws on the head); scene `"gesture": false` keeps the old arms.
  - Glasses of an outfit (diva, disco, startup, cyclist...) hide the eyes: no `crying` / `starstruck` / `broke` with them.
  - In drawn sets: toon `"roba": "punk"` in the sets that have it; in code `bear(p, x, y, size, "shush", wear="ninja")` (arms and hat come by themselves, `hat="none"` = bare).
  - **Arms must never look odd (Gabriel, 1 Jan 2027: "els braços fan formes rares.. aixo no hauria de ser aixi")**: Bärli is a puppet of layers in `mascot.draw_bear(..., hat=, tilt=, lean=, sway=)`. Never bend or warp the finished picture, and pass the hat there too.
  - New outfit: a function with `@outfit(...)` in `ber30/wardrobe.py` / `costumes.py` / `closet.py` / `suits.py`, cloth from `ber30/tailor.py`. No red hat + white pompom, no green with red, no blue with yellow, no sacred or traditional dress as a joke.
  Old `"outfit": "beanie"/"summer"/"santa"` still work (read as hats). NO blue + yellow together (Gabriel: reads as the Ukrainian flag).
  Change outfit/prop per scene when the topic changes inside the reel. New pieces: `mascot.WEAR` / `mascot._prop` / `fx.outfit`.
- **Signature ending** (automatic): jingle, the logo slab slams onto the pavement, Bärli winks and salutes.
- **Cover variety**: frame-0 layout rotates between 6 layouts; vary scene 1's emotion from the previous reel.

## Bärli's character (keep it consistent)
- A Berlin bear who has lived in the city "since before the Wall fell". Classic *Berliner Schnauze*: direct, dry, a bit grumpy, but warm and
  protective of newcomers. Obsessed with saving money, allergic to queues and the Bürgeramt waiting list. Jokes about situations (rents, BVG delays,
  paperwork, the weather), **never about people or groups**.
- Recurring characters (drawn/abstract only, never real people): the €900 WG Room (villain), the Späti (best friend), the Selfie-Stick Tourist (rival).
- Celebrate follower milestones (1k, 5k, 10k) with a short thank-you reel.

## Weekly series calendar (default; news that matters always wins)
| Day | Format | topic |
|---|---|---|
| Mon | Big news of the week | news / housing |
| Tue | RENT WATCH (one Kiez's rent, official data) or BUREAUCRACY HACKS (Anmeldung, Bürgeramt, tax ID, Rundfunkbeitrag, Ausländerbehörde, Schufa) | housing / rules |
| Wed | Useful news (BVG, S-Bahn, rules) with a `guess` quiz | transport / rules |
| Thu | TOURIST vs LOCAL: same plan, two prices ("€2 vs €0") — Bärli vs the Selfie-Stick Tourist | money / plans |
| Fri | SURVIVAL GERMAN: 5 useful words/phrases as a `rank` countdown, Berlinerisch surprise last ("Icke", "Schrippe", "Wat?") | city |
| Sat | FREE BERLIN: free plans, lakes, viewpoints, free museum Sundays, day trips under €10 with the Deutschlandticket | plans |
| Sun | BÄRLI RESPONDS (a real follower comment Skip pastes in; hook `comment`) — if none, LOCALS DON'T TELL YOU | news / city |
Big city events get their own reel without a series: Christmas markets, Silvester, Karneval der Kulturen, Berlinale, Lange Nacht der Museen,
Fête de la Musique, 48 Stunden Neukölln, BVG strikes, big closures. No "MYTH OR TRUE" series. Rotate series (not always FREE BERLIN).
Other formats: WTF GERMANY, ONE STOP AWAY (day trips by S-Bahn/RE: Potsdam, Spreewald, lakes), WEEKEND IN 30.
**December → Christmas focus** (1 Dec – 6 Jan): Weihnachtsmärkte (paid vs free, Alt-Rixdorf), Glühwein + Pfand, Nikolaus (6 Dec, boots),
Adventskalender, shops closing on 24 Dec, Silvester (firework rules, where to watch), Berliner Pfannkuchen at New Year. Verify dates/hours every time.

## Engagement playbook
- **Sends first**: fill `"send_to"` before writing. Never ask for sends on screen.
- **Saves**: practical facts (dates, prices, addresses, free days) → on `plans`/`money` reels the SAVE IT tile appears.
- `"pinned_comment"` (bonus fact / maths + question), `"story_poll"` {q, a, b}, companion carousel for plans/money/rules (post it the next day).
  **Always deliver `carousel/`** with the reel (round 17: none had been delivered). Mosseri (Nov 2026): carousels with music now show in the
  Reels viewer and resurface on their second slide; sends per reach is the key metric for new creators. Post the carousel with music.
- `guess` quiz only when the answer is a real surprise (round 5, 87 reels: reels with a guess broke out 33% vs 50% without; within 3-7 Dec
  alone 30% vs 39%), `"pause": 2.0`; the next scene states the verified answer.
- **No B version** unless Skip asks for an A/B test.
- **Search**: "Berlin" + topic words in the hook/sticker and the caption's first line; max 5 hashtags; alt text filled.
  Instagram search reads captions like a search engine: put the phrase people would type in line 2 ("Free things to do in Berlin",
  "Cheap eats in Berlin", "Berlin with the Deutschlandticket"), written as a normal sentence, not a hashtag list.
- **Grid (v7)**: the build writes `grid.jpg` (the new cover top-left among the last 8): check it does not look like its neighbours
  (same photo type, same price layout three times in a row).
- **Series rotation (v7)**: the QA warns at 4+ episodes of one series in 7 days.
- **Weekly growth check (v7)**: fetch the last 7-14 days from Metricool (IGRE02, IGRE03, IGRE23, IGRE28, IGRE24, IGRE21, IGRE12; captions in
  ~5-day chunks), save the rows as JSON and run `python -m ber30.insights rows.json`: breakout rate by hook type, hook picture, scene 2,
  scene count, words, quiz, series, topic and posting hour, plus high-hold flops to repost as Trial reels. Update these rules from it.
- **Series data (round 6, 87 reels)**: FREE BERLIN broke out 83% (sends 1.0%), TOURIST vs LOCAL 62% (saves 1.2%, sends only 0.4%),
  BEST OF BERLIN 50% (sends 1.0%, saves 1.3%); BUREAUCRACY HACKS 33%, LOCALS DON'T TELL YOU 25% (but best follows), SURVIVAL GERMAN 20%
  (0 sends). Rules/housing topics got ~0 sends. To lift sends on TvL, add the "with friends" plan + a date.
- **Posting time** (Berlin time): ~12:30–13:30 or ~18:00–20:00; weekday evenings are strongest.
  Round 3 (88 reels, 1-19 Dec 2026): posts before 12:00 broke out 28% (9/32), 12-16 h 54% (13/24), after 16 h 41%. Since the v4 look,
  10:00 and evenings both work (3/5, 4/6): the topic matters more than the hour.
- **The 3-s hold is the gate** (88 reels): hold >= 55% broke out 77% (10/13), 45-55% 39%, < 45% 28%; avg watch >= 12 s 67%, < 8 s 17%.
  The first frame and the first sentence decide most of a reel's fate: spend the most time on them.

## Brand identity (automatic)
Berlin granite-slab pavement floor (only on hook + ending by default; `"floor"`: `ends` · `all` · `none`), logo slab (grey granite + red "30") in the header,
**punch transitions** between scenes (zoom-settle + short whip blur + soft whoosh; Gabriel, 14 Dec 2026: no more panot-wall flip; `"transition": "tiles"` brings it back, `"cut"` = hard cut), branded ending, and a **fixed colour per series** (Gabriel, 8 Dec 2026, replaces the rotating 8-colour wheel; `brand.SERIES_COL`):
RENT WATCH red · BUREAUCRACY HACKS blue · TOURIST vs LOCAL orange · SURVIVAL GERMAN yellow · FREE BERLIN / ONE STOP AWAY / WEEKEND IN 30 green ·
LOCALS DON'T TELL YOU / BÄRLI RESPONDS purple · WTF GERMANY pink · BEST OF BERLIN teal. Reels without a series take their topic colour
(transport cyan, housing red, plans green, money orange, rules blue, wtf pink, city purple). New series → add a colour to `SERIES_COL`.
`"colour": [r, g, b]` overrides. Output: `reel.mp4` capped ~9 Mbps (~40 MB) + `reel_preview.mp4` (720p, ~4 MB): always attach the preview.
Since 7 Dec 2026: header = logo slab + "BERLIN IN 30" + a tag pill in the reel colour (series name, else the topic); scenes without a photo get a
night-navy background with a glow in the reel colour and a **Berlin skyline silhouette** (Funkturm, Siegessäule, Brandenburger Tor, Fernsehturm,
Rotes Rathaus, Oberbaumbrücke, a crane) rim-lit in the reel colour; on hook + ending the skyline stands on the pavement horizon. The teaser is a
dark glass pill with a play marker (quieter than the scene kicker). The ending shows the handle **@berlinin30** under the logo.
Set `"topic"` (`housing` · `transport` · `plans` · `money` · `rules` · `wtf` · `city` · `news`) in every story.

## story.json schema
Same as BCN in 30 (see an existing story), with `"german": [...]` instead of `"catalan"`, default voice `am_michael`, default speed 1.2.
Templates: `hook`, `number`, `headline`, `question`, `bars`, `icon_text`, `list`, `myth`, `rank`, `map` (detailed Berlin map from `ber30/citymap.py` + `ber30/geo/berlin.json`: real district borders, Spree/canals/lakes, parks, Ringbahn, S-Bahn stations with names when zoomed in, scale bar, locator inset, drop pins with auto-placed labels; options: `route` (line pin→pin), `cuts` [[i,j]] (red dashed closure, follows the Ringbahn when both pins are on it), `zoom` "city" or a factor; places in PLACES),
`guess`, `versus`, `cta`. Icons: poop bike bolt house euro train calendar alert music sun drop plane ticket people arrow_up arrow_down flag_cl (no poop icon, ever).
`hook` and `cta` also take `"flags": [[x, y, size, rot], ...]` for extra waving flags (`flag_icon`, default `flag_cl`).

## The big Berlin map (`citymap`, 26 Dec 2026)
Full-screen illustrated 3D map like Barcelona's: 440,000 real buildings with height, streets, trees, Spree, lakes, U-Bahn, S-Bahn, 93 Ortsteile, 12 drawn landmarks, flying camera, north up.
Engine `ber30/bigmap.py`, landmarks `ber30/landmarks.py` (drawn from photos), data `ber30/geo/berlin_city.npz`. Example with every option: `stories/2027-01-05-map-demo`. Approved by Gabriel 26 Dec 2026 ("aqurt mapa es la ostia"): use it in every reel where the location matters, without replacing strong photos. No photo needed in that scene.
- One place: `"visual": {"type": "citymap", "kicker": "WHERE?", "pins": [{"place": "berghain", "label": "Berghain", "sub": "Friedrichshain", "icon": "music", "color": "purple"}]}` flies from the whole city down to it.
- `place`: a spot in `PLACES`, any U/S-Bahn station or an Ortsteil; else `lat`/`lon`. `python -m ber30.geodata find "Name"` gives coordinates, but CHECK THE ADDRESS it prints (it lists a false "Berghain" in Mitte) and the street name on the map.
- Several pins: one view with prices in `sub`; `"view": "tour"` flies from one to the next (~2.5 s each); `"numbers": true`; `"route": "walk"` follows real streets (never quote its distance).
- `"areas": [{"name": "Neukölln", "label": "Neukölln", "sub": "€900"}]` lights up Ortsteile (`"bezirk Neukölln"` = the whole district).
- Exact zones (28 Dec 2026, `stories/2026-12-30-fireworks-zones`): an area can be `"streets": [[[lat, lon], [lat, lon]], ...]` (stretches that follow the real street, `"half"` metres each side) or `"poly": [[lat, lon], ...]` instead of `name`.
  In a tour a pin takes its own `"width"` (zoom) and `"go"` (second its flight starts, to land on the spoken name).
- `"lines": ["Ring", {"name": "U8", "closed": ["Moritzplatz"]}]`: U1-U9, S1-S9, S25, S41 / Ring, S46, S47, S75, S8, S9, station by station. It draws the usual stops, not live service: check closures at BVG / S-Bahn.
- Marches / closures (29 Dec 2026, `stories/2026-12-31-two-demos`): `"paths": [{"via": [[lat, lon], ...], "color": "purple", "at": 3.0, "secs": 3.2}]` draws an exact way along real streets with an arrow at its head. Give every corner as a via point.
- Drawn march: toon set `marxa` (`ber30/demotoons.py`), blank placards, no slogans or symbols; mode `relleu` = one march leaves at 22:00, the next arrives. Politics stays neutral: who, when, where, what they say it is about.
- Options: `"theme": "night"` (clubs), `"from"`: `city` | `near` | `none` | a place, `"width"` metres seen (1100), `"view": "city"`, `"landmarks": false`, `"fly"` seconds, pin `"at"`.
- Behind any template (hook, number, cta...): scene `"map": {...same options...}`. On a hook the place lands below the title (`"fy"`); keep Bärli off the label with `"bear_x": 190`. `"after_beat": true` = hook photo first, the map from the beat on.
- The older `map` template stays only for `highlight` (a stretch of a line with a moving train). Quick look: `python -m ber30.bigmap '{"pins": [...]}' out.jpg`.
- **Brandenburg must look exactly like Berlin (Gabriel, 27 Dec 2026)**: buildings, streets, fields and towns are drawn with the same detail and colours from Nauen to Strausberg and from Zossen to Oranienburg (`WIDE` in `geodata.py`). No visible city edge, ever. After a data or theme change, look at a zoomed-out frame, day and night.
- Two places at the same spot: one pin with `"more": [["5. Renate", "60 h"]]` (a second name on its card), never "3 + 5 / NEXT DOOR". Every label names its place and sits by its own pin; `"label_at": [dx, dy]` places it by hand (px from the pin tip).
- The "© OpenStreetMap · Overture Maps" credit on screen and in the caption is automatic and must stay (ODbL).
- Refresh the data once a year: `pip install pyarrow shapely requests && python -m ber30.geodata` (2 min).

## Maps (Skip's rule: always the detailed version)
Whenever a reel has a map, use the detailed `map` template (`ber30/citymap.py`, v2), never a plain schematic. It draws: districts, water, parks,
the **real S-Bahn + U-Bahn network** (U lines in their line colours with U-badges, S-Bahn green, Ringbahn emphasised; `ber30/geo/transit.json`,
VBB open data CC BY 4.0), stations + names near the pins when zoomed in, district names where free, scale bar, locator inset in the emptiest corner,
**numbered pins** (auto when labels start with "#1 ..."; or `"n"` per pin) with smart label placement + leader lines, and a slow push-in.
Options: `route` (white-cased line pin to pin), `cuts` [[i,j]] (red dashed closure, follows the Ringbahn), `zone` (km halo per pin), `time` + `note`
(banner), `zoom` "city" or a factor, `transit: false` to hide the network. Bärli shrinks and steps down on map scenes so the map gets the room.
Keep pins <=4, check a full-size frame of the map scene (labels must not cover pins), keep the "© OpenStreetMap · VBB" credit visible.
**Map v3 (7 Dec 2026)**:
- `"highlight": [{"line": "S1", "from": "Zehlendorf", "to": "Potsdamer Platz"}]` draws the REAL track of that line between two stations
  in the official line colour (S1 pink, S5 orange, U-lines their own colours), drawn on with a glow, a line bullet ("S1") at the middle,
  station markers + name labels at both ends and a train running along it. Optional per line: `"cut": true` (dashed = closed),
  `"labels": false` or `["Alt name A", "Alt name B"]`, `"train": false`. Use it for every transport story instead of bare pins.
- Pins can name a station instead of coordinates: `{"station": "Warschauer Straße", "label": "..."}` (also `place` falls back to stations).
- Camera flies in from the whole city (~0.85 s) before pins/lines appear; `"fly": false` to switch off.
- With `highlight`, the rest of the network is dimmed and U-badges hidden (`"badges": true` to force them).
- Labels sit right next to their own marker and never closer to another marker (no more ambiguous labels).
Known gap: parks and lakes in `geo/berlin.json` are coarse (Wannsee/Müggelsee are rough shapes): replace with an OSM extract when available.

## Real images in every reel (Gabriel's rule, 7 Dec 2026 — not optional)
- **Every scene of every reel has a real photo** (`"photo"` on every scene, map scenes included: it sits blurred behind the map).
  The branded skyline background is only an emergency fallback; a reel without real images is not finished and must not be delivered as final.
- On headline / number / icon_text scenes the photo is also shown sharp as a framed **photo card** in front of a blurred copy
  (automatic; `"card": false` on a scene or story-level `"cards": false` to switch off). Pick photos that read at card size: one clear subject.
- **Cloud sessions cannot reach Wikimedia.** Route: the **photo bot** (`.github/workflows/photos.yml`, GitHub Actions):
  1. Searching: write `photo-requests/<date>-<slug>.txt` (one Commons search query per line), commit + push. The bot answers within ~2–4 min with
     `assets/photo-search/<date>-<slug>/sheet_<k>.jpg` (numbered contact sheet per query) + `results_<k>.json` (exact titles, licences, authors).
     `git pull`, Read the sheets, pick titles (only `ok: true` licences).
  2. Downloading: put the chosen `"photo": "File:..."` titles in story.json, commit + push. The bot downloads every story photo into
     `assets/photos/` (image + credit JSON). `git pull`, then build: `photos.get()` reads `assets/photos/` first.
  3. Open the downloaded images (Read `assets/photos/<file>.jpg`) and check each shows exactly what its scene says.
  Where Wikimedia is reachable (a laptop), `python -m ber30.photos search/get` works directly and also fills `assets/photos/`.
- If the bot cannot deliver, tell Gabriel which scenes lack photos instead of delivering a photo-less reel as final.
- **Photo library first**: `python -m ber30.photos find "tempelhof feld"` searches `assets/photos/` (128+ Berlin photos) and `assets/videos/`;
  if it has a fitting photo, use its title and skip the bot round-trip. Grow it with request lines starting with `+ ` (`+ Mauerpark Flohmarkt`):
  the bot puts the top 4 free photos (>=1200 px) straight into the library.
- **Video B-roll** (moving trains, streets, snow): request lines `video: Berlin S-Bahn` give a contact sheet of still frames from Commons clips.
  Put `"video": "File:....webm"` on a scene: the bot downloads a <=720p derivative, trims it to 12 s, stores H.264 in `assets/videos/`;
  the scene plays it behind everything at 0.75x (`"video_speed"`, `"video_start"` seconds, `"focus"` for the crop). A video scene shows no
  photo card and the header credit reads "Video: ...". Keep `"photo"` on the scene too (fallback + map/card scenes). Best on the hook
  (motion stops the scroll) and 1–2 more scenes; check the clip shows what the scene says.

## Illustrated scenes (`toon`, 26 Dec 2026, ported from BCN in 30)
Gabriel likes BCN in 30's drawn reels and wants Berlin's to look like that. Prototype: `stories/2027-01-04-dog-ticket` (check with him before making it the default).
Animated drawings carry the story and most of the screen time, about 20% stays real photos. In illustrated reels this replaces "every scene has a real photo".
- **BALANCE (Gabriel, 26 Dec 2026, 14:10, the latest rule, overrides the 20% above)**: "Vull que hi hagin mes fotos normals... I fes els dibuixets mes currats... L'objectiu principal ha de ser que aquests videos captin mes l'atencio."
  So: about 60-80% of the screen time is real, bright, full-bleed photos; 2-3 drawn scenes per reel (the second half of the hook + the joke or rule that no photo can show), richly detailed; attention first.
- Rich backgrounds live in `ber30/decor.py` (brick, wet cobbles, rooms, kitchens, restaurants, court, factory, skyline, posters, plants, fairy lights...): build every new set from it, never on a flat wall.
  `cartoon.DEPTH` adds reflections, blurred heads and light per set; people get folds, rim light and accessories from `toonkit.person`. No red hats or pompoms on anyone.
- **MIX in every reel (Gabriel, 26 Dec 2026)**: "si hi ha menjar, que surti menjar de debò, i discos de debò, però fica-hi parts de dibuixets també". Food = real photos of the food, clubs = the real club, the story/joke/rule = drawn. Example: `stories/2026-12-30-burger-toilet-mix` (about half and half; sets `kiosk` and `amt` in `ber30/kiosktoons.py`).
- Scene `"toon": {"set": "...", ...}` draws the whole background (skia; `ber30/cartoon.py` engine, `ber30/berlintoons.py` Berlin cast + sets, `ber30/toonkit.py` shared kit,
  copied unchanged from bcn30). Sets: `ubahn` (mode control / party, `final`) · `automat` · `tasche` · `maulkorb` · `grenze` · `club`. Reusable parts: `dog`, `carrier`,
  `ubahn_side`, `ubahn_front`, `sbahn_side`, `machine`, `_platform`, `_altbau`, `person` (toonkit).
- **RECOGNISABLY BERLIN, AT A GLANCE (Gabriel, 1 Jan 2027, "MOLT important", for both cities)**: "Q els dibuxus tinguin caracteristiques molt propies de bcn i de Berin. Tipus de carrers, edificis propis de cada ciutat i ben adaptats. Q la gent vegi els dibuixos, i sapiga q es bcn (o berlin)". And "millorar moltisim com fas les caricatures".
  Every drawing has a real place behind it and at least three Berlin things, drawn from photos (Commons or `assets/photos`), never from memory.
  - **Pick the drawing by what the line SAYS**: `python -m ber30.dibuixos "Cash only, no photos"` suggests sets, `--doc portal` prints the options. QA warns when a drawing could be any city (`GENERIC`).
  - People = `ber30/caricatura.py`: 20 fixed neighbours (`CAST`: bouncer raver oma spaeti hipster punk student boss inspector dj tourist wg opa amt kurier backer gruender neu kellner gaertnerin), own body, walk, face and thing in the hand (`carestoons.coses`), 21 expressions. Use them by name, always the same ones: followers should recognise them. A face that changes uses `canvi(lt, at, "smile", "shock")` (blink + overshoot), never a hard swap.
  - Places = `ber30/kiez.py` (pump, Litfaß column, orange bin, pink pipes, Wall, Trabi, bus, Achteck toilet, signs) and `ber30/barris.py` (7 quarters as street backgrounds: altbau hochbahn platte allee brauerei kotti oberbaum; toon `"lloc"`, otherwise it changes with the reel seed). Rooms are Altbau flats (`decor.room_wall`, `decor.ofen`).
  - Lists and numbers: `portal` (letter gate of the city library flips into up to 4 words) · `karaoke` (the Mauerpark crowd spells 2-4 characters with cards) · `torre` (prices climb the TV tower) · `barres` (Brandenburg Gate turns into bars) · `linia` (steps as U-Bahn stations) · `tuberia` (pink pipes: gross in, net out) · `gots3` (three cups quiz). Use them instead of plain `bars` / `list` / `guess` scenes.
  - Rules and life: `finestreta` (Bürgeramt from behind the counter, papers ticked, stamp) · `semafor` (red light at 3 am, `multa`) · `nevera` (shared fridge from inside, notes or prices) · `sev` (replacement bus full to the roof) · `hof` · `finestres` · `sofa` · `tambor` · `conversa` · `reaccio` · `tipus` · `desfilada`.
  - Nights: `passadis` (walk down the corridor, rules come towards us one by one, red door) · `cupula` (Reichstag mirrors = three outfits, which one gets in) · `central` (queue to the power station).
  - Places: `escolta` (Teufelsberg ball opens, Bärli tells the secret) · `rellotge` (World Clock) · `homes` (Molecule Men argue) · `wannsee` (beach chair as a flat) · `kotti` (station sign flips to the message) · `feld` · `viaducte` · `portes` · `trabi` · `bus100` · `spree` · `grafit` · `currywurst`.
  - Food, tickets, home, party: `taules` (3 dishes with prices on a beer table on the pavement, a sparrow steals the last bite) · `entrades` (Bärli's paws hold the phone in the U-Bahn: the queue number falls, then €0 / SOLD OUT / NO SIGNAL) · `finestra` (heating money flies out of a tilted window, then wide open for 5 minutes) · `verschenken` (free sofa and lamps on the pavement, two neighbours carry Bärli away on it) · `club` (now a brick S-Bahn arch: the train is the best drop).
  - Shared with Bcnin30 (1 Jan 2027, its files: bcn-en-30-, branch claude/project-thread-gg3bzv, `caricatures.py`, `pelistoons.py`, `angles.py`): every scene has a second beat after the reaction, never a frozen last second; tell numbers with the city itself; use unusual cameras; always test a new set inside a real preview.
  - Numbers in the defaults are placeholders: pass checked ones. Tall drawings need a one-line `headline`. Look at 4 frames inside a real story.
- **LITTLE FILMS: the best drawings, use these first** (`ber30/storytoons.py`, 31 Dec 2026; Gabriel: "vull que facis MOLT brainstorming i milloris molt els dibuixos"). Every set has an unusual camera, people with real
  proportions (`figures.py`) lit by the lamps of the scene (`llum.py`: `lit`, `beam`, `bokeh`), Bärli INSIDE the picture as an actor (his mouth follows the voice; the pasted Bärli goes away by himself, scene `"bear": true` brings him back) and a joke with an ending on a spoken word (`at`).
  - Clubs: `davant` (facing the bouncer over their shoulder: `veu` no/si, `diu`) · `detalls` (close-ups, one cut each: `what` = altaveu, botes, segell, ulleres; `des` = start) · `objectiu` (the phone's own camera gets the sticker) · `ronyo` (a bum bag that eats what you may bring and spits out what you may not: `coses` [[object, si / no, label]], `ats`) · `mans` (two stamped hands, two prices: `a`, `b`, `at`, `at2`) · `vago6` (U-Bahn at 6 am, `alba` sunrise or `control` ticket inspectors) · `taxi` (from the back seat, the meter climbs and the night bus overtakes with its price: `puja`, `bus`, `diu`; needs checked fares) · `mescla` (DJ desk from above, two options and a winner: `a`, `b`, `guanya`, `at`) · `vinil` (a giant record counts the hours of a party: `hores`, `diu`) · `barra` (the bar through a glass: `que`, `preu`).
  - Money: `cartera` (from inside the wallet: `mode` buida / plena) · `pfand` (inside the bottle machine; ends with a flood of bottles, needs ~4 s) · `doner` (counter close-up: `abans`, `ara`) · `bol` (noodle soup from the bottom of the bowl: `preu`, `color`) · `mercat` (flea market, the price falls by the hour: `preus`, `hores`, `cosa`) · `spaeti` (corner shop in the rain: `preu`, `tancat`, `passa`) · `nomina` (the payslip is a cake, hands in suits carry slices off: `brut`, `net`, `trossos`; take the numbers from a gross-net calculator) · `museu` (portraits come alive when the ticket turns €0: `abans`, `ara`).
  - Living here: `espiell` (flat viewing through the peephole: `preu`, `qui`) · `casting` (shared-flat interview from behind the jury, score cards and a stamp: `notes`, `num`, `veu`, `preu`) · `bustia` (from inside the letterbox, the important letter lands last: `carta`, `cartes`, `to` bad / good) · `caixa` (supermarket checkout at light speed, the total climbs: `total`, `diu`) · `espera` (Bürgeramt, four seasons in the window: `num`, `fi`) · `altbau` (house cut open, quiet hours: `soroll` festa / trepant, `rotul`) · `cubells` (three bins with eyes; the wrong one spits it back, the right one says DANKE: `cosa`, `cubells`, `mal`, `be`; check the rule at BSR) · `perduts` (lost-property office, the last lost thing is a sleeping raver: `coses`, `diu`) · `diumenge` (the shops of the street are asleep, one wakes up: `botigues`, `diu`) · `dormir` (bed from the ceiling: `hores`) · `esmorzar` (breakfast from above: `dia`, `diu`).
  - Outdoors: `sol` (grey field, a cloud stands up and the sun is out for a moment: `diu`, `tanca`) · `llac` (winter dip, half under water: `temp`, `gel`) · `manillar` (riding a bike in first person: `porta` = a car door opens, `mobil` = a fine or price) · `candau` (time-lapse of a locked bike that loses one part a day: `dies`, `diu`) · `sauna` (from the stove, hourglass and steam, he ends up in the snow outside; needs ~4 s: `graus`, `fora`, `preu`) · `panell` (split-flap departure board, one row changes, a snail overtakes: `files`, `canvi`; real times and delays only) · `ring` (the Ringbahn as a merry-go-round: `min`, `nit`, `diu`).
  - New set, checklist: which camera has no other set used? where does the light come from? what does Bärli DO? what happens at the end? what rule, price or wait does it explain? Then look at 4 frames inside a real story, not alone: headline y 380-700, captions y 1440-1550 (no faces or prices there), nothing important below y 1600. With `mercat`, `caixa`, `casting`, `mans` use a one-line `headline` (a `versus`, `icon_text` or two-line title covers their prices).
  - Expected prices, hours and names in a drawing are facts like any other: verify them. No real person, no BVG logo.
- **PARTY DRAWINGS MUST NOT LOOK ALIKE (Gabriel, 31 Dec 2026)**: "La part dels dibuixos podria estar mes currada (i no sempre pillar coses tan semblants quan parles de festa)", "MOLT mes currants".
  Never the same drawn set twice within 7 days (QA warns). Pick by what the scene SAYS: a drawing explains a rule, a price, a wait or a joke, never just people dancing.
  `ber30/partytoons.py`: `cabina` (behind the DJ, `mans`) · `boira` (silhouettes in red fog, `ull`) · `cua` (queue from the roof in snow, `temps`, `fora`, `avanca`) · `lavabo` (toilets, `at`, `diu`) · `guarda` (cloakroom, `a` ticket number, `at`, `diu`) · `matinada` (sunrise by the river, `h`).
  The club door `porta` now has 5 places (`lloc`: mao · contenidor · formigo · pati · soterrani; automatic per story seed). `marato` is a roof terrace.
- **People**: `person(..., dance=0..1)` = five ways to dance; `**raver(seed)` = 12 party looks; `with lighting(ambient, key, side):` = the scene's light on everybody. `esquena` = from behind, `dalt` = from above (partytoons). Never everyone in a row facing the camera at the same size.
- **Cues**: any toon value can be `"@word"`, `"@word+0.3"` or `"@beat"` (also inside lists): it becomes the second that caption word (`show` text) is said. Usual hook: real photo first,
  drawing at the beat: `"photo_full": true, "photo_at": -1, "photo_until": "@beat"` (-1 so the cover shows the photo).
- More sets (26 Dec 2026, options in each docstring): `ber30/nighttoons.py` clubs (`club_ext` · `porta` door rules/prices · `marato` hours · `pisos` floors · `punks`),
  `ber30/citytoons.py` city (`tor` · `turo` · `pont` · `alex` · `sbahn_nit` · `tren_vell` · `llit` · `mobil` · `calendari` · `bitllet` · `premsa` · `jutge` · `biblio` · `piscina` · `sabates` · `boles`),
  `ber30/foodtoons.py` (`olla` · `tancat` · `mostassa` · `forn` · `biang` · `compartir` · `taverna` · `plom` · `casino`). Small parts: `ber30/toonparts.py`.
- With `pisos`, `biang`, `biblio` and other tall drawings use a short `headline`: `list` and `icon_text` sit on top of the drawing. Faces change per reel with the story `seed`.
- Real photo inside a drawn scene: scene `"photo"` + toon `"photo_full": true, "photo_at", "photo_until"` (seconds), `"photo_dy"` (moves it down, clear of the headline),
  `"photo_lift"` (brightens), `"focus"`. The credit shows only while the photo does.
- **City things are drawn from a real photo, never from memory** (Gabriel rejected a metro that looked like a commuter train): open the photo first. U-Bahn: yellow, wide double doors.
  S-Bahn 483: ochre body, red skirt, black doors and front. No BVG / S-Bahn logo.
- Every event in the drawing (`at`, `tag`, `nix`...) lands on its spoken word: get the pauses with ffmpeg `silencedetect` on `voice/*.flac` (the clip's leading silence is trimmed).
- Layout: headline y 380-900, feet at y ~1400, captions at y ~1495, nothing important right of x 960 below y 900. Bärli: scene `"bear_x"`, `"bear_size"` (~185).
- Test one set: `python -m ber30.cartoon '{"set": "ubahn"}' out.jpg 0 1.5 3`. New set = a function `(p, lt, dur, v, t, first)` in `SETS`, its sounds in `EVENTS`.
- Wikimedia answers 429 on upload.wikimedia.org; the `thumb.wikimedia.org` address in `results_<k>.json` (change 960px to 1920px) downloads fine from cloud sessions.

## Quality over quantity (Gabriel, 8 Dec 2026 — standing priority)
Fewer, better reels. Time goes into polish, not volume. A reel is delivered only when:
- `python -m ber30.qa stories/<dir>/story.json` (also printed at the end of every build) says **ready: score >= 85, no BLOCKER**.
  It checks hook length, pace (words/s, scene length), repeated layouts/emotions, digits in `say`, weekday without date, German words missing
  from `WORDS`, photo freshness (not used in the last 14 days, no duplicates), photo sharpness, `where` labels, video hook, packaging.
- You watched every scene at full size (`ber30.frames --scene ...`): nothing covers a label, pin, card or caption; every photo/clip shows
  exactly what its scene and its `where` label say.
- **Brand look (automatic)**: every photo and video gets the "Berlin Night" grade (navy shadows, warm street-light highlights, a bit more
  contrast/colour), a soft vignette and fine moving film grain, so every reel looks like the same channel. `"grade": false` only for a reason.
- **No location labels on photos (Gabriel, 8 Dec 2026)**: a wrong place label (a photo captioned "Hauptbahnhof" that wasn't) is worse than none,
  so `"where"` labels are OFF by default and the QA no longer asks for them. Only with story-level `"where_labels": true` AND a photo whose
  Commons title/description proves the place. On card scenes Bärli steps to the side and down so the card stays clear.

## Rules Skip added (7 Dec 2026)
- **Respect cultures**: describe food and traditions for what they are; never reduce them to a comparison (a Chilean completo is NOT "a hot dog").
- **Food series BEST OF BERLIN** (top N restaurants of one cuisine): country flags in the first seconds (`flag_*` icon + hook `flags`), honest count
  (if a city has only 3 places, say so), addresses and prices verified, the ranking is "ours" (say it in the pinned comment).
- **Deliver each reel as soon as it is rendered** (SendUserFile), don't wait for a batch.
- **Avoid repeats across ALL stories of the last 14 days, including ones made earlier the same day** (slang words, places, angles).
- **Publishing via Metricool** (only when Skip asks for a given reel): brand blogId 8652200, Instagram berlinin30, Europe/Berlin. The video needs a
  public URL: commit it to `media/` (force-add) or a public media repo, use the raw.githubusercontent URL, then createScheduledPost (REEL,
  caption = top part of caption.txt, videoThumbnailUrl = cover.jpg, mediaAltText, firstCommentText = pinned comment, isAiGenerated true).
  Skip still pins the comment and does the Story poll himself.

## Notes
- Photo credits must stay (on screen + caption). Narration: Google Gemini TTS (AI voice; keep `isAiGenerated` true); Kokoro fallback is Apache-2.0. Music and SFX are synthesized.
- Skip reviews and posts manually from his phone. Never post anything yourself.
