# Fulcrum Fuel: GamePix conversion notes

GamePix build: `dist/html5/Fulcrum Fuel/` + upload pack
`dist/gpx-upload/` (zip 4,616,723 bytes, cover 1360x850, icon
256x256, description/instructions/tags). GamePix SDK v3, manual
lifecycle. Fulcrum Fuel has NO GameDistribution portal entry yet
(game_id was PLACEHOLDER; the GD pack in `dist/gd-upload/` is ready
but unlisted), so the GD lane for this game is just the local pack,
untouched here. Converted Dec 19, 2026 (owner authorized Dec 19:
convert, verify, pack, push; dashboard submission is the parent
step, NOT done here). Repo goalxpro26-debug/fulcrum-fuel, GD-era
commit `caa1be2` verified on the remote before conversion.

## What the conversion changed (GamePix SDK v3, no native extension)

- `main/gpx.lua` + `tools/inject_gamepix.py`: copied verbatim from
  Crate Circuit (includes the Player sound toggle handlers below).
  Pure-Lua bridge over `html5.run` (`pcall(require, "html5")`, so
  the game runs fully without the SDK). `loaded()` (once:
  `lifecycle.loading(100)` + `loaded()`, sets
  `window.__gpx_loaded_called=1`), `game_start()` (once, sets
  `window.__gpx_started=1`), `show_interstitial()` (fire-and-forget
  `GamePix.ads.interstitial()`), `happy_moment(kind)` /
  `sad_moment(kind)`, `poll_paused()` (true when `__gpx_paused` or
  `__gpx_hidden` is 1), `poll_sound_off()`, `sdk_present()`.
  All calls guarded.
- `main/game.script`: GD listener block (`gd_ads.init` with the
  SDK_GAME_PAUSE / SDK_GAME_START callbacks) removed; NEW `update()`
  added (the game had none) polling `gpx.poll_paused()` and
  `gpx.poll_sound_off()` once per frame and applying transitions;
  `gpx.show_interstitial()` for the pre-roll on first Play tap and
  on Next Level / NEXT WAVE; `gpx.loaded()` in `show_title`
  (once-only guard inside); `gpx.game_start()` in `start_level`;
  `happy_moment("level_complete")` on `ui_level_won`;
  `sad_moment("game_over")` (endless) / `"level_failed"` (normal)
  on `ui_level_lost`. No message rename was needed: the GUI already
  handles `ad_pause` / `ad_resume`. Audio mute is centralised in
  `apply_mute(self)`: own mute OR ad pause OR user pause OR Player
  sound toggle.
- `main/gui.gui_script`: `set_player_mute` handler added; the
  verify title string now carries `pmuted=`; `player_muted`
  initialised in `init`.
- `main/gd_ads.lua`: deleted (nothing references it after the
  game.script edit).
- `game.project`: `gamedistribution` removed from
  `[library] include_dirs` (now `audio,tweener,ludobits`) and the
  `[gamedistribution] game_id = PLACEHOLDER` section removed.
- `gamedistribution/` folder moved OUT of the project to sibling
  backup `~/workspace/defold/projects/fulcrum-fuel-gd-extension/`
  (Defold discovers extensions by scanning for `ext.manifest`;
  removing the game.project lines alone does NOT stop bob from
  using it). The backup holds the extension contents at its top
  level (`api/`, `ext.manifest`, `include/`, `lib/`, `manifests/`,
  `src/`).
- `tools/inject_gamepix.py`: post-processes the built `index.html`
  and inserts `window.GamePixConfig = { lifecycle: 'manual' }` + the
  SDK script (`https://integration.gamepix.com/sdk/v3/gamepix.sdk.js`)
  + glue JS as the first scripts in `<head>`; glue registers
  pause/resume handlers setting `window.__gpx_paused`, tracks
  visibility in `window.__gpx_hidden`, declares the soundOff /
  soundOn handlers (below), calls `lifecycle.loading(0)`; adds
  `body{touch-action:none}`; verifies SDK present and NO
  GameDistribution residue; idempotent. Run after every rebuild.
- Ads: pre-roll interstitial on first Play tap, interstitial on
  Next Level / NEXT WAVE (level complete). Pause during ads is
  automatic (SDK calls our pause handler before the ad, resume
  after); the game also mutes audio while paused. No rewarded ads
  (no reward flow in the game).

## Player sound toggle (soundOff / soundOn)

Same implementation as Flue Season / Inkweather / Crate Circuit
(first shipped Dec 16, proven in the real Player): the injected
glue declares all three SDK v3 forms (`GamePix.events.on
('soundOff'/'soundOn', fn)`, `GamePix.soundOff = fn` /
`GamePix.soundOn = fn`, `GamePix.on.soundOff` /
`GamePix.on.soundOn`), handlers only set `window.__gpx_sound_off`
(1/0). Lua polls it via `gpx.poll_sound_off()` in `update()` and
applies it as a player mute on top of the game's own mute
(`apply_mute`): it does not flip the game's SOUND label and is not
persisted. Verified headless both ways (pmuted 0 to 1 to 0, own
mute unchanged), no "not declared" warning, still declared after
reload.

## Vendored addons (kept intact, all pure Lua)

- `audio/` (insality/defold-audio): folder MUST stay named
  `audio/`; game sounds live in `sounds/`. Grouped music/SFX,
  fades. Exercised in verify (mute toggles flip state in play;
  audio not auditioned headless, standing gap).
- `tweener/` (insality/defold-tweener): deck/UI animations in
  the GUI, exercised by every launch in verify/sweep.
- `ludobits/` (britzl): util in the GUI; folder untouched, still
  in `include_dirs`.

## Audits: save path, banner, colon functions (already correct)

- Save: ALREADY correct before this conversion (newer game):
  `SAVE_FILE = sys.get_save_file("fulcrum-fuel",
  "fulcrum-fuel.save")` with `pcall(sys.load/sys.save)`. Proven
  across an actual page reload in verify: muted forced to 1, 5s
  IDBFS sync wait, IndexedDB keys `["/data/.Defold",
  "/data/.fulcrum-fuel", "/data/.fulcrum-fuel/fulcrum-fuel.save"]`,
  reload reads muted=1 and unlocked=12. No save fix was needed.
  The GD pack does NOT carry the batch-3 save defect.
- Mission banner: ALREADY fixed. The banner node is tracked as
  `self.banner_node` and deleted directly on timer expiry, paused
  or not. Verify shots confirm no banner mid-level.
- Colon-defined functions: NONE in `main/`
  (`grep 'function [A-Za-z_]*:' main/` empty).

## Build (canonical, proven Nov 24, 2026)

From the project dir, with the egress truststore in
JAVA_TOOL_OPTIONS:

```
export JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true -Djavax.net.ssl.trustStore=$HOME/workspace/tools/egress-truststore.jks -Djavax.net.ssl.trustStorePassword=changeit"
export _JAVA_OPTIONS="-Djava.io.tmpdir=$HOME/workspace/tmp-bob"
~/workspace/defold/run-bob.sh --platform wasm-web --variant release --archive --bundle-output dist/html5 resolve build bundle
python3 tools/inject_gamepix.py "dist/html5/Fulcrum Fuel"
```

No `--build-server` needed (no native extensions in the GamePix
build; the three vendored addons are pure Lua). The
`resolve build bundle` verbs are REQUIRED. `build/`, `.internal/`
and `dist/html5/` were cleaned before the build (extension
removed; bob's incremental build reuses the cached GD template
otherwise). Bundle dir is `dist/html5/Fulcrum Fuel/` (title with
space); engine name for manual load: `FulcrumFuel`.

## Verify: Chrome LNA lesson (Nov 24, 2026)

Headless Chrome blocks navigation to ANY loopback http origin
with `ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS`. The working
route is **file://**: load
`file:///.../dist/html5/Fulcrum%20Fuel/index.html` directly and
call `EngineLoader.load("canvas", "FulcrumFuel")` manually. The
GamePix SDK script loads from file:// (https CDN via the 3129
forwarding proxy). Harness: `verify/verify_gpx.js` (adapted from
the GD `verify.js` plus the GamePix checks: SDK load/API,
soundOff/soundOn declaration + toggle both ways, loaded()/
gameStart() flags, pre-roll on first PLAY, level-complete and
endless NEXT WAVE interstitials observed with sawPause, no GD
residue, save/load across reload with IndexedDB key check), full
12-level sweep in `verify/gpx/sweep_gpx.js`. WebGL policy file in
`verify/gpx/webgl-policy-all.txt`. Screenshots + results in
`verify/gpx/`.

Verify runs 1-2 (Dec 19, 2026): 63/71 and 64/71. Every gameplay
check passed; the fails were all SDK-load dependent (SDK script
request failed with ERR_PROXY_CONNECTION_FAILED, the 3129
forwarding proxy was down at boot; a probe then confirmed the SDK
loads, HTTP 200). Not a game defect. Run 3 (final): **71/71
PASS**, no flakes. GamePix SDK loads, lifecycle/ads/events API,
soundOff/soundOn declared in all forms and toggling pmuted
0 to 1 to 0 with own mute unchanged and no "not declared"
warning, loaded()/gameStart() from Lua, pre-roll + level-complete
(L1 to L2) + endless NEXT WAVE interstitials pause then resume
with sawPause=true, no GD residue, no errors; gameplay: how-to
overlay, tray select, weld/remove/refused slots, pause/resume,
HUD + M mute toggles, R restart, under-balanced deck loses L1,
TRY AGAIN keeps placement, autoplay wins L1 at exact bot score
842 / net 0 / place 1200, mission, 3 stars, NEXT LEVEL, HUD
MENU, level select, U unlock-all, L5/L12 spot checks, L12
over-budget launch refused (cost 57 vs budget 54), CLEAR DECK,
endless wave 1 won by autoplay at exact 808, NEXT WAVE, 3
empty-deck fails end the run, NEW RUN, Enter on title, save/load
across reload (muted 1 to 1, unlocked 12 to 12, IndexedDB
`/data/.fulcrum-fuel/fulcrum-fuel.save`). See
`verify/gpx/results.json` + `verify/gpx/verify-run3.log`.

Sweep: run 1 crashed at browser launch when the service
restarted (Chrome killed, no game code ran). Run 2 (Dec 19,
final build): **12/12 levels won by autoplay at EXACT bot
score/net/placement, all 3 stars, all missions met, 0 errors**:
L1 842, L2 840, L3 840, L4 828, L5 824, L6 763, L7 822, L8 773,
L9 787, L10 787, L11 763, L12 767.
See `verify/gpx/sweep_results.json` + `verify/gpx/sweep-run2.log`.

## Assets (all from real GamePix-build gameplay, verify/gpx/)

- Cover 1360x850 (`dist/gpx-upload/cover_1360x850.jpg`, 187,223
  bytes): shot 04 (L1 deck, Sandbag welded on slot -3, cargo drum
  + crate on the right, scrap bench below). Crop
  (0,40,1024,640) below the HUD; title low at 0.87. Visually
  checked: title fully in frame.
- Icon 256x256 (`dist/gpx-upload/icon_256x256.jpg`, 23,515
  bytes): same shot, crop (180,40,760,620), deck + fulcrum,
  two-line title at scale 0.78. Visually checked.
- Built with `~/workspace/defold/projects/tools/make_gpx_assets.py
  fulcrum-fuel` (scoped run; the fulcrum-fuel job was appended
  to the tool in this conversion).

## Listing (GamePix dashboard)

- Title: Fulcrum Fuel (12 chars, no colon; check not taken
  globally at submission; fallback "Fulcrum Fuel Crossing").
- Description: `dist/gpx-upload/description.txt` (331 chars, no
  em-dashes), reused verbatim from the GD listing copy.
  Instructions: `dist/gpx-upload/instructions.txt` (361 chars),
  also reused verbatim from GD. Tags: `dist/gpx-upload/tags.txt`:
  adventure (main), arcade, casual, brain. All from the proven
  GamePix tag vocabulary; the GD tags (physics, logic, thinking,
  relaxing) do not all exist on GamePix and were dropped.
- Orientation: Landscape (1136x640). Engine: HTML5-JS. SDK
  integration: checked. Desktop + Mobile friendly: both checked.
- "Allow Distribution": ON.
- REVIEW LOCK: submit only the verified final build.
- Owed preview tests: NONE specific to this game. Every
  click-through was verified headless, all three interstitials
  were observed pausing then resuming, and the soundOff/soundOn
  handler path was invoked both ways. The dashboard preview still
  gets its normal play-test, including toggling the Player sound
  button. Headless gaps (standing, all factory games):
  real-browser / real-device input, the live GamePix Player ad
  fill, and audio audition (exercised headless, not heard) are
  not proven by the local SDK simulation.

## Re-enable GameDistribution (GD lane, do NOT do this for GamePix)

1. Copy the contents of
   `~/workspace/defold/projects/fulcrum-fuel-gd-extension/` back
   into the project as `gamedistribution/` (api/, ext.manifest,
   include/, lib/, manifests/, src/).
2. Restore `game.project`: `[library] include_dirs =
   gamedistribution,audio,tweener,ludobits` +
   `[gamedistribution] game_id = PLACEHOLDER` (no GD portal entry
   exists yet; get the real HEX ID from the portal Upload tab
   when one is created).
3. Restore `main/gd_ads.lua` and the GD listener block in
   `main/game.script` from the GD-era code (commit `caa1be2` has
   both; the GamePix edit replaced the `gd_ads.init` block with
   the `update()` poll and deleted gd_ads.lua). The
   `apply_mute` centralisation and the `player_muted` flag are
   GamePix-only; GD pause can reuse `apply_mute` with `ad_paused`.
4. Rebuild with the extender reverse proxy + `--build-server
   http://127.0.0.1:8080` (GD extension needs the extender), verbs
   `resolve build bundle`, then re-zip into `dist/gd-upload/`.
5. The GamePix files (`main/gpx.lua`, injector, verify_gpx.js)
   stay in the repo unused by the GD build.
