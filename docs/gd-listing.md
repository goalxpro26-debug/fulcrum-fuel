# Fulcrum Fuel - GameDistribution listing

Generated copy lives in `dist/gd-upload/` (run
`python3 tools/pack_gd_upload.py` and
`python3 tools/make_thumbnails.py`). This file is the human record.

- Title: Fulcrum Fuel
- Category: Adventure
- Sub Type: Javascript (required; empty blocks saving)
- Language: English
- Age Group: all five
- Intended Target Audience: Male and Female
- Tags (predefined only, portal-verified): physics, logic,
  thinking, arcade, relaxing. Never type custom tags (empty chip).
- Description: `dist/gd-upload/description.txt` (200-500 chars,
  portal limit is characters, not words)
- Long description: `dist/gd-upload/description-long.txt`
- Instructions: `dist/gd-upload/instructions.txt` (200-500 chars)
- Thumbnails: 512x384, 512x512, 200x120 (portal sizes) plus
  1280x720 and 1280x550, all JPG from real gameplay screenshots;
  title text only on the three large sizes, none on 200x120 or
  1280x550.
- Upload zip: `dist/gd-upload/FulcrumFuel-gd-upload.zip`,
  index.html at zip root, testzip clean.
- game_id: PLACEHOLDER. Replace with the HEX Game ID from the
  portal Upload tab (not the numeric entry number), rebuild,
  re-verify, re-pack before uploading.

## Activation order

1. SAVE on the Edit page before navigating to Assets (navigation
   discards unsaved fields).
2. Check "HTTPS Ready" before the iframe preview.
3. Play a crossing in the preview; watch a complete ad in the
   portal iframe player.
4. Re-read Age Group and Intended Target Audience from the saved
   edit page (portal silently drops them); re-set Language
   English, all five Age Groups, Male and Female.
5. Request Activation, Automatic publication. Weekly limit is 2
   submissions; on refusal record "ready, activation pending
   reset" and retry next window. Uploading, listing and preview
   do not consume a slot.
6. If the Revision URL returns S3 AccessDenied after upload,
   re-upload the same zip once.

Change Log v1.0.0: First release. 12 counterweight-balancing
crossings plus endless waves. Weld scrap counterweights onto a
pivot deck to balance fixed fuel cargo against the wind and swing
it across the gorge.
