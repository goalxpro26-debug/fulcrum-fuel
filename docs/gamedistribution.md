# Fulcrum Fuel - GameDistribution integration

Game 30, Adventure. Defold 1.14.0, HTML5 `wasm-web`, 1136x640
stretch. Skeleton cloned from Crate Circuit (vendored gd-defold
SDK in `gamedistribution/`, tweener, audio addon, ludobits).

## SDK wiring

- `game.project`: `[gamedistribution] game_id = PLACEHOLDER`,
  `include_dirs = gamedistribution,audio,tweener,ludobits`.
  Replace PLACEHOLDER with the HEX Game ID from the portal Upload
  tab before upload, then rebuild and re-verify.
- `main/gd_ads.lua`: all `gdsdk` calls pcall-guarded. Pre-roll
  only on the first Play tap; interstitial only on Next (level
  complete / next wave). Ads fire only as an immediate reaction
  to user input, never on load or a timer.
- SDK_GAME_PAUSE: pause + mute + block gameplay input.
  SDK_GAME_START / CONTENT_RESUME_REQUESTED: resume.
  SDK_ERROR / AD_ERROR / AD_SDK_CANCELED: resume if ad-paused,
  so a failed ad can never freeze the game.
- `show_play` resets user_paused; `show_title` resets paused and
  user_paused. Mission banner is deleted directly on expiry,
  even while paused.
- No external links, no non-GD ads, English only, no violence or
  other banned content. All art original PIL-drawn, all audio
  numpy-synthesized, no AI-generated assets.

## Rebuild

Extender reverse proxy on 127.0.0.1:8080 and egress forwarder on
127.0.0.1:3129 must be running; exact command in README.md.
Verify serves the bundle on plain http://localhost (not
COOP/COEP) so the GD SDK script loads; SDK presence is checked
4/4 (window.gdsdk, GD_OPTIONS gameId PLACEHOLDER,
GD_DEFOLD.onEvent, SDK_READY).

## QA aids (hidden, documented)

- A: autoplay bot (enumerates legal counterweight placements,
  best score, mission-satisfying if possible, places and launches).
- U on title: unlock all levels. X: latch bot off.
- State in document.title: `FULCRUM|screen=...|dbg=...` (SPEC.md).

## Verification

See verify/results.json and verify/sweep_results.json for the
shipped-build runs. Full-gameplay rule: sweep drives the bot
through all 12 levels (win, mission, 3 stars, exact bot
score/net/placement); verify drives title, how-to, select/place/
remove, cargo refusal, over-budget refusal, clear deck, tipped
lose path, try-again with placement kept, pause/resume, mute,
next level, level select, unlock, L5/L12 spot checks, endless
win, endless pause/mute, endless 3 fails to run-over to new run,
Enter primary, and GD SDK presence.

## Known defects / notes

- game_id is PLACEHOLDER until the portal entry exists; with a
  placeholder id every ad errors instantly (handled: resume).
- Launch animation is wall-clock driven (2.2s); at very low
  frame rates the deck steps rather than glides, but the result
  is always exact.
- Star pop-in on the win panel can look small in slow-headless
  screenshots (animation timing), cosmetic only.
- Headless verify under heavy VM load can drop polled input;
  the harness holds clicks until state changes and refocuses the
  canvas before key taps. That is a test-harness property, not a
  game defect.
- Real-browser click-through still owed at portal preview time.
