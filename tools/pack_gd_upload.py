#!/usr/bin/env python3
"""Fulcrum Fuel (Game 30) - GameDistribution pack.

Writes listing copy into dist/gd-upload/ (description.txt,
description-long.txt, instructions.txt, tags.txt, activation.txt)
and zips the HTML5 bundle as dist/gd-upload/FulcrumFuel-gd-upload.zip
(index.html at zip root, verified with testzip; .gitattributes
excluded). Thumbnails come from tools/make_thumbnails.py. Zero em
dashes and zero en dashes in all listing copy: asserted by scanning
every file written.
Usage: python3 tools/pack_gd_upload.py
"""
import os
import zipfile

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PROJ, "dist", "gd-upload")
ZIP_OUT = os.path.join(OUT_DIR, "FulcrumFuel-gd-upload.zip")

# Portal-verified predefined tags only.
TAGS = ["physics", "logic", "thinking", "arcade", "relaxing"]

DESCRIPTION = (
    "At a remote highland fuel station, every delivery crosses the "
    "gorge on a long pivot deck. The fuel cargo is lashed down and "
    "cannot move, so you weld scrap counterweights onto the free "
    "slots to balance the tilt against the wind. Far slots pull "
    "harder, edge planks hold less, and scrap is never free. "
    "12 crossings plus endless waves."
)

DESCRIPTION_LONG = """Fulcrum Fuel is a balance-building adventure set at a remote fuel station in the Ethiopian highlands. There is no bridge over the gorge. Instead, the station keeper built a long deck on a single central pivot, and every fuel delivery swings across on it.

The catch: the cargo is lashed down before you arrive. Fuel drums, crates, grain sacks and jerry cans sit where the villagers loaded them, and they cannot move. Your job is the other side of the equation. From a bench of scrap - boulders, sandbags, old tyres, car batteries, iron stacks and one very heavy gear - you weld counterweights onto the free slots of the deck until the tilt needle settles inside the green safe zone.

Every load pulls by weight times distance from the centre, so a light sandbag on the far edge can out-pull a heavy iron stack near the middle. But the edge planks are weak: the outermost slots hold at most 6, the next at most 8, and rotten planks hold nothing at all. Wind adds its own pull, changing from crossing to crossing, and every piece of scrap costs from a tight budget.

Tap LAUNCH and the deck swings. Level enough, and the cargo crosses to cheers from the village. Too far out, and the whole deck tips. Your score rewards a level deck, fewer pieces and unspent scrap, with a mission bonus on every crossing: use fewer counterweights, spend less, or land the tilt almost perfectly.

Features:
- 12 hand-designed crossings, from the First Crossing to the Fulcrum Cup
- Fixed cargo, free counterweights: every level is a torque puzzle
- Wind, rotten planks and weak edge slots change the answer
- A mission, star rating and saved progress on every level
- Endless waves: seeded decks and wind, three tipped crossings end the run
- Original art drawn in code and synthesized music and sound, made for this game
- Mouse, touch and keyboard controls

Balance it. Weld it. Swing it across."""

INSTRUCTIONS = (
    "The cargo cannot move. Tap a scrap piece on the bench, then tap "
    "a free slot on the deck to weld it there. Tap a placed piece to "
    "remove it. Loads pull by weight times distance: far slots pull "
    "harder, but edge slots hold at most 6. Watch the wind, keep the "
    "tilt needle in the green, stay in budget, then tap LAUNCH. "
    "Keys: Enter launch, P pause, M mute, R restart."
)

ACTIVATION = """GameDistribution activation checklist for Fulcrum Fuel
Title: Fulcrum Fuel
Category: Adventure
Sub Type: Javascript
Language: English
Age Group: all five (select every age group)
Intended Target Audience: Male and Female
HTTPS Ready: checked
game_id: PLACEHOLDER in game.project [gamedistribution] - replace
  with the HEX Game ID from the portal Upload tab before upload,
  rebuild, and re-verify. Do NOT use the numeric entry number.
Description: see description.txt (200-500 chars)
Instructions: see instructions.txt (200-500 chars)
Tags (predefined only, verify each in the portal picker):
  physics, logic, thinking, arcade, relaxing
Thumbnails: thumb-512x384.jpg, thumb-512x512.jpg, thumb-200x120.jpg
  (plus 1280x720 and 1280x550 in the same folder)
Upload: FulcrumFuel-gd-upload.zip (index.html at zip root)
Before Request Activation:
  1. SAVE on the Edit page before navigating to Assets.
  2. Check HTTPS Ready, open the iframe preview, play a crossing.
  3. Watch a complete ad in the portal iframe player.
  4. Re-read Age Group and Intended Target Audience from the
     saved edit page (the portal silently drops them) and re-set
     Language English, all five Age Groups, Male and Female.
  5. Request Activation with Automatic publication. If the weekly
     limit of 2 submissions is reached, record the game as ready,
     activation pending reset, and retry next window.
Change Log (v1.0.0): First release. 12 counterweight-balancing
  crossings plus endless waves. Weld scrap counterweights onto a
  pivot deck to balance fixed fuel cargo against the wind and
  swing it across the gorge.
"""


def check_copy(name, text, lo=None, hi=None):
    assert "\u2014" not in text, name + " contains an em dash"
    assert "\u2013" not in text, name + " contains an en dash"
    if lo is not None:
        assert lo <= len(text) <= hi, \
            "%s is %d chars, need %d-%d" % (name, len(text), lo, hi)
    print(name, len(text), "chars, dash scan clean")


def find_bundle():
    base = os.path.join(PROJ, "dist", "html5")
    candidates = [os.path.join(base, "Fulcrum Fuel"), base]
    if os.path.isdir(base):
        for d in sorted(os.listdir(base)):
            candidates.append(os.path.join(base, d))
    for c in candidates:
        if os.path.exists(os.path.join(c, "index.html")):
            return c
    return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    check_copy("description.txt", DESCRIPTION, 200, 500)
    check_copy("description-long.txt", DESCRIPTION_LONG)
    check_copy("instructions.txt", INSTRUCTIONS, 200, 500)
    check_copy("activation.txt", ACTIVATION)
    files = {
        "description.txt": DESCRIPTION + "\n",
        "description-long.txt": DESCRIPTION_LONG + "\n",
        "instructions.txt": INSTRUCTIONS + "\n",
        "tags.txt": "\n".join(TAGS) + "\n",
        "activation.txt": ACTIVATION,
    }
    for name, text in files.items():
        with open(os.path.join(OUT_DIR, name), "w") as f:
            f.write(text)
        print("wrote", name)
    bundle = find_bundle()
    if not bundle:
        print("no HTML5 bundle found; zip skipped (build first)")
        return
    count = 0
    with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, names in os.walk(bundle):
            dirs.sort()
            for name in sorted(names):
                if name == ".gitattributes":
                    continue
                full = os.path.join(root, name)
                arc = os.path.relpath(full, bundle)
                z.write(full, arc)
                count += 1
    with zipfile.ZipFile(ZIP_OUT) as z:
        bad = z.testzip()
        names = z.namelist()
    assert bad is None, "testzip failed on " + str(bad)
    assert "index.html" in names, "index.html not at zip root"
    print("zip", ZIP_OUT, os.path.getsize(ZIP_OUT), "bytes,",
          count, "files, testzip clean, index.html at root")


if __name__ == "__main__":
    main()
