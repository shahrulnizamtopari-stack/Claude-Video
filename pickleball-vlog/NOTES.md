# Pickleball Session: cinematic vlog, 9:16, 25.5 s, 30 fps

- `python3 tools/music.py && python3 tools/edit.py` makes both files in `renders/`: with music (-14 LUFS) and `-tanpa-muzik` (court sound only).
- `python3 tools/edit.py --still 60,238,580` saves a contact sheet to `$TMPDIR/stills.jpg`.
- Needs numpy, scipy, opencv-python-headless, pillow. Source clips go in `assets/footage/<nr>.mp4`, photos in `assets/photos/<nr>.jpg` (not in git: family media).
- Grid: 100 BPM = 18 frames a beat. Beat 0 is the first paddle hit (frame 22), the drop on beat 12 is the serve hit in clip 743.
- Order: 739 + title, photos 752/753, 757, 740 | rally 743, 742, 741, photo 756, 744 | photos 751, 736, clip 738, photo 737.
- Transitions: cuts on the beat, 3 whip pans (`WHIP`), dissolves only in the outro (`FADE`).
- Grade: `look()`, warm highlights, small S-curve, calmer court blue/green; exposure matched per clip in `G`.
- Sound: original court audio per shot. Hits that were faint are layered with hits recorded in the same footage (`H`).
- Music: original, synthesised in `tools/music.py`. Font: Instrument Serif Italic (OFL).

## Version with a real song (`python3 tools/song.py && python3 tools/edit.py --song`)
- "Ocean Breeze" by HoliznaCC0, album "Public Domain Lofi", CC0 1.0 (no credit needed):
  https://freemusicarchive.org/music/holiznacc0/public-domain-lofi/ocean-breeze-lofi-ukulele-peaceful-mp3/ -> `assets/audio/ocean-breeze-src.mp3`
- 85 BPM sped up to 94.7 (19 frames a beat). Song beat 4 = first hit, so the song's own drop (beat 16) lands on the serve hit.
- `--audio-only` remixes the sound without rendering the picture again.

## v2, upbeat (`python3 tools/track.py && python3 tools/song2.py && python3 tools/edit2.py`), 24.2 s
- "Love Train" by Loyalty Freak Music, album "POSITIVE ATTITUDE!", CC0 1.0 (no credit needed):
  https://archive.org/download/LoyaltyFreakMusicPOSITIVEATTITUDE20170920175908839/Loyalty_Freak_Music_-_03_-_Love_Train.mp3 -> `assets/audio/love-train-src.mp3`
- 120 BPM = 15 frames a beat. Song starts at bar 5 so its drop is the serve hit on beat 12. Own drums and transition sounds are added in `song2.py`.
- `track.py` writes `assets/track.json`: camera homographies (floor title, trail) and ball positions (seeds in `ball-seeds.json`; the serve in 743 is keyed by hand in `flights()`).
- Title is painted on the court (`TEXT` = its rectangle in feet). Font: Shrikhand (OFL).
- Transitions: `BALL` ball through the lens, `WHIP`, `ZOOM`, `CUTZ` punch; `HITS` = ring + colour split. Then `STRIP` split screen and `CARDS` photo prints.
- Checks: `--still f1,f2` (contact sheet `$TMPDIR/still2.jpg`), `--audio-only` (reuses `$TMPDIR/video2.mp4`).
- **The baby's face must never show in full** (family's wish): `cover()` puts a small bear sticker (`bear()`, drawn in code) over the eyes and nose in photos 736/737 (`FACE`) and clip 738 (`K738`). They tried a full ball (too funny) and a blur first. `--faces` writes every 738 frame with a see-through sticker to `$TMPDIR/faces.jpg` to check it. v1 (`edit.py`) and the first v2 render show the face.
