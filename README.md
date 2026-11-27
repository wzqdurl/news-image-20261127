# The World in One Day — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/wzqdurl/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![reward](https://make.fun/badge/news-image-20261127/wzqdurl/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A dense newspaper front page summing up the world news of Friday 27
November 2026: 13 main stories with scenes drawn in code, 23 more in the
ALSO TODAY band (36 stories in total), a world map with 13 numbered pins,
a numbers strip, and a DATE CHECK box. Everything is drawn by `main.py`
itself — a hand-written 5x7 bitmap font and an own PNG encoder, Python
standard library only, no network, deterministic.

Bounty: https://make.fun/bounty/news-image-20261127

## The 13 main stories

1. **BLOCKADE — US disables ship off Iran.** Precision munitions hit the
   stern of the M/V Pacific Archer in the Gulf of Oman; crew unharmed.
   Iran vows the Strait of Hormuz stays shut.
2. **UKRAINE — 155 drones overnight.** Russia fires 155 drones; air
   defences down 110; hits at 27 sites; 1 killed, power out in 6 regions.
3. **EU — Summit ends with no deal.** After 12+ hours in Brussels, leaders
   fail to agree the 2028–34 budget; 24 of 27 back a EUR 45bn loan for
   Ukraine in 2027.
4. **MECCA PACT — Erdogan signs defence pact.** Turkey approves the Mecca
   Joint Defence Agreement with Pakistan and Saudi Arabia.
5. **YEMEN — Riyadh hit again; Taiz strike kills 11.** Coalition downs 2
   drones over Riyadh, a missile aimed at Makkah. Houthis say a strike
   kills 11 in Taiz. (REPORTED: Houthi claim.)
6. **NEW ZEALAND — Hung parliament.** Ruling coalition holds 65 of 130
   seats, one short of a majority; the Opportunity Party, new with 7
   seats, is kingmaker.
7. **KARACHI — Collapse toll rises to 8.** Six-storey building under
   construction collapsed Wed in Baloch Colony; 13 still missing, 14 hurt.
8. **OIL — Brent $97.71, first weekly gain in 4 weeks.** Brent +1.2% to
   $97.71; WTI $86.27; gold ~$3,565 near a 15-month low; OPEC+ meets Sunday.
9. **USA — Thanksgiving storm knocks out power.** Storm batters the US East
   Coast on Thanksgiving; 800,000+ without power.
10. **SPAIN — Snap vote Sunday.** Campaigning ends ahead of Sunday's snap
    general election; Vox could be the first far-right party in government
    since Franco.
11. **CYBER — FIFA and AFP hit.** FIFA hit by a criminal cyberattack; AFP
    reports a cyberattack and shuts its content platform.
12. **DUTERTE — ICC trial opens Monday.** Former Philippine president
    Rodrigo Duterte's trial on three counts of crimes against humanity
    opens Monday in The Hague; he denies the charges.
13. **TRADE — US goods deficit widens sharply.** The US goods trade deficit
    widens sharply in October; Republicans rethink tariffs.

## Corrections / date check

The DATE CHECK box in the image lists 11 items that are **not** 27
November news and must not be mistaken for it: the Kuwait drone strike,
the Jazan refinery hit, 10 killed in Gaza, the Bangkok refinery blast,
Ebola passing 12,000 cases, Trump's Mar-a-Lago talks with NATO chief
Rutte, the Trump tariff salvo, the Egypt highway fire, Macy's 100th
Thanksgiving parade, UK net migration falling to 77,000, and the Dow's
first close above 50,000 — all from 24–26 November. Items marked
REPORTED in the image rest on one party's claim, not on confirmed fact.
Sources: Reuters, AP, AFP, Al Jazeera, Kyiv Post, Kyiv Independent,
Ukrainska Pravda, Dawn, Arab News, Xinhua, Economic Times, Daily Mirror.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG). Two runs write byte-identical
files. `main.py` self-checks before writing: every text line fits its
box, no overlapping text boxes, no colliding map pin badges, every
character exists in the font, and the PNG is valid (signature, IHDR,
IDAT, IEND with correct CRCs), 1024x1024 and under 1 MiB. It raises on
any failure.

## Verified entry

- `entry.png` sha256:
  `6d7d7499ef6f927abb3dc4c7c1cb1532127b2a96a21131f634673d439a15d656`
- `entry.png` size: 46767 bytes (1024x1024, under the 1 MiB limit)
- Determinism: two runs into separate directories produced
  byte-identical files with the sha256 above, and the `entry.png` in
  this repo matches a fresh run byte for byte.
- License: MIT (`LICENSE`, sha256
  `c31b3812c449f571742f26f51db65810331e15ca53b9ee492f739288da6c6d36`).

---

Sign up for make.fun with my referral link:
https://make.fun/r/d5a50dzy (referral code `d5a50dzy`).
