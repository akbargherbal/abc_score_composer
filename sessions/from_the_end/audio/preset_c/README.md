# preset C renders (abc2audio)

Source: `round1/demo_{a,b}/04_song.abc` (v0.2.20, 164 bars, 89 BPM, Dm).
Tool: https://github.com/akbargherbal/abc2audio at `97de313`.

Command (identical for both):

```
python3 abc2audio.py <song>.abc -o <song>_presetC.mp3 \
  --preset C --fx --no-chords --keep-midi
```

Preset C in `remix.py` (the code, not the README table):

| layer | source | GM program | octave | volume |
|---|---|---|---|---|
| Violin | voice 0 (Vocal) | 40 | 0 | 100 |
| Oud2 | voice 1 (Ins) | 24 | 0 | 100 |
| Organ | voice 0 (Vocal) | 19 | -1 | 55 |

Both files: 222.576 s, 48 kHz, mean -24.9 / -25.1 dB, same SoundFont
(`GeneralUser-GS.sf2`). The only difference is the composition.

`clean/` holds the untouched pair for listening/reference. The blind upload
variants (different lead/tail silence and encoding, same music) are in
`sessions/from_the_end/blind_preset_c/`.
