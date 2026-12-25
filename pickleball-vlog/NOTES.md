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
