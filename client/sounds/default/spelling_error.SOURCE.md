# Spelling error sound

- Bundled file: `spelling_error.ogg`.
- Made for this project: synthesized, not a recording, so no third-party sound
  or licence is involved. It replaces `textError.ogg`, which was NVDA's
  `waves/textError.wav`, the file NVDA plays for its own spelling error alert
  (`source/speech/speech.py`, `source/NVDAObjects/behaviors.py`), transcoded to
  Ogg Vorbis: 0.996 correlation against the file in the NVDA repository, same
  0.10 s and same spectrum. With NVDA's alert on, the reader and the app played
  the same buzz at the same moment and neither was understandable.
- The cue: two descending notes, 349 Hz then 262 Hz, 70 ms each, 14 ms of
  silence between them (154 ms in all), a 5 ms attack and a 6 ms release per
  note, and a second harmonic 18 dB down. Peak amplitude 0.30, RMS 0.11.
- Chosen to stay clear of the rest of the pack: it is the lowest cue there and
  the only descending two-note one below 400 Hz. `error.ogg` alternates 400 and
  540 Hz for 0.9 s and `sync_complete.ogg` holds 520 Hz, so this cue sits below
  both; the other short cues sit at 660 Hz and above, apart from
  `call_ended.ogg`, whose sweep ends at 260 Hz. The old file's energy reached
  8 kHz.
- OGG SHA-256: `c8c1663997c2c4673492a706717de7e38589ee2a4947a35534e96e285be0cbb9`.
  Encoded with FFmpeg (`-map_metadata -1 -vn -c:a libvorbis -q:a 5`), 44.1 kHz
  stereo like the rest of the pack.
