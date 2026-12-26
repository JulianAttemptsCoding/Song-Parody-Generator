# Song Parody Generator: instructions for agents

Goal: finish "Tibo Baby", a "Santa Baby" parody asking Tibo for a usage reset. The owner judges by ear. Previous work was done by an agent that could **not** hear audio and relied on measurements. **You can listen, so listen first and trust your ears over the scores.**

## Hearing audio

Tested with Codex CLI 0.180.0 and `gpt-6.3-astra`. CLI 0.172.0 silently dropped audio ("omitted 1 audio items"). If you see that message, or have no `audio()` helper, say you cannot hear. Never describe sound you did not hear.

1. Cut a short MP3 clip (about 10-25 s). Don't attach whole songs or WAVs.
2. Read the file as base64 and pass it to the helper:

```js
const f = await tools.exec_command({cmd: "[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path 'pipeline/clips/a.mp3').Path))", max_output_tokens: 1000000});
audio("data:audio/mpeg;base64," + f.output.trim());
```

`clip.py out.mp3 start end file [file2 ...]` cuts clips. With several files it plays the same passage from each, loudness-matched, for A/B. Listen in both orders before choosing, and say what you heard separately from what you measured.

In ChatGPT (no local tools): upload the MP3 from `song/` and read this file and `song/lyrics.txt`. You can review by ear and suggest changes, but not rebuild the song.

## Running things

Scripts are Bash and Python, run from `pipeline/`. On Windows use Git Bash, not WSL. From PowerShell:

```powershell
& 'C:\Program Files\Git\bin\bash.exe' -c 'cd pipeline && source env.sh && "$PY" clip.py clips/a.mp3 125 148 "../song/Tibo Baby.mp3"'
```

| Task | Command (in `pipeline/`, after `source env.sh`) |
|---|---|
| Rebuild the mix (about 100 s, CPU) | `bash remix.sh NAME [plan.json]` -> `songs/NAME.mp3` |
| Rebuild the current song | `bash astra_rebuild.sh` -> `songs/astra_final.mp3` (`remix.sh` with `plan_astra.json`, then the timed fixes in `astra_finish.py`) |
| Mix settings | env vars for `remix.sh`: `WOBBLE` 0.2 (vibrato calming, 0-1), `LOUD` 0.6, `HALL` -18 (echo dB), `SEC` 1.7, `CLEAN` 6, `AIR` 0 |
| Sing new takes (GPU) | `bash run_takes.sh V6:81:3.0:0.5:r1m-lg16` = section:seed:guidance:shift:mode-voice |
| Score takes | `bash scoreall.sh takes/V6_81*.wav && "$PY" linepick.py V6_81` |
| Use a take | edit `plan.json` (one take name per line of each section), then `remix.sh` |
| All checks (about 4 min) | `bash checkall.sh NAME` |
| Re-voice with Seed-VC (GPU) | `svc.py`, see its docstring |

Edited `segs.py`, `syl.py` or `ipa.json`? Run `"$PY" syl.py` (must print `mismatches 0`) and `"$PY" pins.py`.

Sections: V1 0:14, V2 0:38, BR1 1:00, V3 1:22, V4 1:45, V5 2:08, BR2 2:30, V6 2:54, OUT 3:12. "Teebo" in the scripts is the spelling that makes the singer say "Tibo".

`build.py` has hard-coded fixes (hum gates, verse 1 reusing verse 2's opening, a muted second "yippee"). Re-check those spots by ear if you swap takes in V1, V2, V3 or V6.

## Owner's feedback so far, oldest first

1. First version: not a parody (it had its own tune).
2. Words were gibberish.
3. Not recognisably Santa Baby any more.
4. Robotic, "like a grandma".
5. "Dario" said "dear-io"; "script" sung twice; Altman must be one word; syllables must match the song.
6. Bad mic sound; wants it more angelic.
7. Static buzz, whooshing/horns in the background, raspy.
8. Low-quality mic, sore throat.
9. Still hoarse, too much autotune.
10. "Sounds like a wave" (pitch wobble and volume pulsing).

`song/Tibo Baby (previous).mp3` was the answer to 10. The owner then asked for GPT-6.3 Astra to finish the song by ear, comparing it with the original cover. `song/Tibo Baby.mp3` is that result. The owner has not judged it yet.

Blind test (a fresh Astra, 11 clips, cover as reference, versions unlabelled and in mixed order): current version 6 wins, previous 0, 5 ties.

## Known weak spots

- Throaty, breathy lead with rough low notes, worst around "way too high", "noon"/"soon" and "I smile". Heard in the blind test in both versions.
- Audible pitch smoothing and wavy held vowels ("tweet", 2:19-2:21).
- About 3:19: the last spoken line is the cover singer's own voice, so the singer changes there.
- 1:13 "I'd touch" sounds like "I touch"; 1:26-1:31 is flatter than the tune.
- 2:31 "Altman": ambiguous. Two of three speech models accept it, one hears "old man".
- 2:54-3:12 (V6): follows the tune least closely, about 37% of notes.
- 1:22-1:44 (V3): about 47% of notes.
- The voice sits on flat pitches 64% of the time against 53% for the cover's singer, so it may sound autotuned.

First listen by GPT-6.3 Astra (2:08-2:24 only, one pass):
- Previous version: sweet, airy and clear, but slightly wavy on held vowels ("tweet"), with some audible autotune and robotic smoothness. Very little hoarseness.
- Re-voiced alternate: warmer, fuller, more natural, less robotic. Slightly husky and grainy ("I smile"), still a little wavy.

## What was learned

- The cover's backing voices matter most. Missing or replaced ones ("hoo-hoo", hollow gaps) were the biggest faults in the blind test. `astra_finish.py` puts them back.
- The singer copies its voice sample, faults included. Fix the sample, not the mix.
- Boosting highs, widening, doubling and choirs caused the buzz, whooshing and rasp. Keep the cover's own band untouched.
- Correcting every note sounds autotuned. Nudge whole phrases only.
- Seed-VC moves more naturally but adds rasp.
- Stray notes in the melody guide become repeated words.
- Don't grade takes with the same speech model that chose them.

## Rules

- Keep the tune, timing and backing of the cover. Lyrics are in `song/lyrics.txt`.
- One GPU job at a time (RTX 2060, 6 GB). Stay under 80% CPU (`half.py` does this) and pause if the GPU passes 80C.
- This repo is **public**. Never commit the source cover, `stems/`, `takes/`, `songs/`, the original lyrics, or personal paths. They are git-ignored.
- Keep the old MP3 when you replace `song/Tibo Baby.mp3`. Push only when the owner asks.
- Say plainly what you heard, what you only measured, and what you didn't check.
