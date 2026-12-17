# Fulcrum Fuel - spec

Adventure / DIY. Defold 1.14.0, HTML5 wasm-web, 1136x640 stretch.
12 levels + endless. Addons (pure Lua, vendored): tweener, audio,
ludobits. GD SDK vendored in gamedistribution/, game_id PLACEHOLDER.

## Mechanic

- Deck slots pos -4..4. Cargo is fixed (kind, pos, weight) and
  cannot move. Bench counterweights (stone 4/6, sand 5/8, tyre 6/9,
  battery 7/13, iron 8/15, gear 10/20 weight/scrap) are placed on
  free slots: not cargo, not blocked (rotten), distinct, slot max
  weight |pos|=4 -> 6, |pos|=3 -> 8, else 99. The centre
  pivot slot (pos 0) holds no scrap and refuses taps.
- net = sum(cargo weight*pos) + wind + sum(bench weight*pos).
- Win: |net| <= limit and cost <= budget. Launch refused over
  budget. Score (win): 700 - 8*|net| - 15*used - 2*cost
  + 200 mission. Stars: s2 = 80% of bot score, s3 = 95%.
- Missions rotate: perfect (tilt at most thr), few (at most thr
  counterweights), cheap (at most thr scrap); endless also noedge.
- Endless: Park-Miller seeded deck/wind/bench/blocked; limit,
  mission and stars derived in model.lua from the best achievable
  placement so a winning mission placement always exists. Three
  tipped waves end the run.
- Bot (A key): recursion over bench order, options unused then free
  slots ascending, legal only, mission-satisfying preferred, max
  score, first wins ties. tools/gen_levels.py mirrors it exactly
  and validates: bot wins all 12 with mission, empty deck and
  cheapest-piece-only lose all 12, use-everything never beats the
  bot, endless waves 1-20 bot-winnable.

## Controls

Tap bench piece then slot to place; tap placed piece to remove;
CLEAR DECK; LAUNCH. Keys: Enter primary/launch, P/Esc pause,
M mute, R restart. QA: U unlock all (title), A autoplay bot,
X latch bot off. Save via sys.get_save_file("fulcrum-fuel", ...).

## State channel

document.title: FULCRUM|screen|level|phase|net|limit|cost|budget|
score|used|missionok|place|selected|stars|paused|muted|unlocked|
endless|wave|fails|auto|dbg. place is encoded pos+5 per bench
piece (0 unused).

## Layout (GUI coords, y up)

Title PLAY 400,268; LEVELS 255,178; ENDLESS 545,178; HOWTO
400,106. Slots x = 568 + pos*108, y 432. Tray cards x = 133 +
(i-1)*174, y 92. LAUNCH 1000,252; CLEAR 136,252. HUD mute 918,
pause 982, menu 1062 at y 616.
