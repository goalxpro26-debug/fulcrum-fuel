# Fulcrum Fuel

Game 30 of the GameDistribution game factory. Adventure (DIY lane).

At a remote Ethiopian highland fuel station, fixed fuel cargo sits
on a long pivot deck over a gorge. The player welds scrap
counterweights onto the free slots to cancel the cargo torque plus
the wind, inside a scrap budget, then launches the swing. The build
is the game: choose which scrap, and where. 12 crossings plus
endless seeded waves.

## Build

Infra (once per VM boot): the extender reverse proxy on
127.0.0.1:8080 and the egress forwarder on 127.0.0.1:3129 must be
running (GD native extension needs the extender).

```bash
setsid nohup python3 ~/workspace/tools/extender-reverse-proxy.py \
  >/tmp/extender-rproxy.log 2>&1 &
setsid nohup python3 ~/workspace/tools/egress-proxy-forward.py \
  >/tmp/egress-forward.log 2>&1 &
cd ~/workspace/defold/projects/fulcrum-fuel
export JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true \
  -Djavax.net.ssl.trustStore=$HOME/workspace/tools/egress-truststore.jks \
  -Djavax.net.ssl.trustStorePassword=changeit"
~/workspace/defold/run-bob.sh --build-server http://127.0.0.1:8080 \
  --platform wasm-web --variant release --archive \
  --bundle-output dist/html5 resolve build bundle
# -> dist/html5/Fulcrum Fuel/
```

HTML5 platform is `wasm-web` (not `js-web`). Engine artifacts are
pre-seeded in `~/workspace/defold/bob-root/wasm_pthread-web/`.
Defold 1.14.0 via `~/workspace/defold/run-bob.sh` (portable Temurin
JDK 25). Display 1136x640 stretch.

## Regenerate content

```bash
python3 tools/gen_levels.py    # main/levels.lua + validation
python3 tools/make_art.py      # art/*.png + art/atlas.atlas
python3 tools/synth_audio.py   # sounds/wav/*.wav + .sound + sounds.go
```

All art is original and drawn in code with PIL. All audio is
procedurally synthesized with numpy. No AI-generated images, text
or audio, no copied assets.

## Verify

```bash
node verify/verify.js        # full flow, screenshots, results.json
node verify/sweep_levels.js  # bot wins all 12, sweep_results.json
```

Both auto-serve `dist/html5` on plain http://localhost and drive
headless Chromium (SwiftShader). State is reported in
`document.title` as `FULCRUM|screen=...|level=...|phase=...|...`.

## Pack

```bash
python3 tools/make_thumbnails.py   # 5 JPGs from verify screenshots
python3 tools/pack_gd_upload.py    # copy + zip in dist/gd-upload/
```

See `docs/gd-listing.md` for listing copy and
`docs/gamedistribution.md` for SDK wiring, QA aids and known
defects. `game_id` is still PLACEHOLDER: replace with the HEX Game
ID from the portal Upload tab, rebuild and re-verify before upload.
