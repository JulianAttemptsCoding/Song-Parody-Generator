# Song Parody Generator

Puts new lyrics on an existing song: same tune, timing and backing track, new words, AI singer.

First song: **"Tibo Baby"**, a parody of "Santa Baby" that asks Tibo for a usage reset.

- [`song/Tibo Baby.mp3`](song/Tibo%20Baby.mp3): best version
- [`song/Tibo Baby (previous).mp3`](song/Tibo%20Baby%20(previous).mp3): the version before GPT-6.3 Astra's fixes by ear
- [`song/Tibo Baby (re-voiced alternate).mp3`](song/Tibo%20Baby%20(re-voiced%20alternate).mp3): the previous version, voice rebuilt with Seed-VC
- [`song/lyrics.txt`](song/lyrics.txt)

Everything ran on Windows with an RTX 2060 (6 GB).

## How it works

| Step | Script | What it does |
|---|---|---|
| 1. Split | `sep.py` | Separates the source cover into singer and band |
| 2. Fit the lyrics | `syl.py`, `pins.py` | Checks every new line has the same syllable count as the original, then pins each phrase to its note |
| 3. Make a singer | `newvoice.py`, `mkref.py` | Generates clean voices with ACE-Step and cuts a short voice sample |
| 4. Sing | `ying.py`, `run_takes.sh` | Sings each section on the cover's melody with YingMusic-Singer-Plus, several takes each |
| 5. Pick takes | `scoreall.sh`, `linepick.py`, `tunetake.py`, `tuned.py` | Ranks each line by words, tune, autotune and hoarseness |
| 6. Join | `joinraw.py`, `build.py` | Joins the best lines at the breaths, removes stray hums, tunes whole phrases |
| 7. Calm the voice | `steady.py` | Reduces heavy vibrato and loudness pulsing without resynthesis |
| 8. Mix | `studio2.py`, `export.py` | Puts the voice over the cover's own band with a light echo |
| 9. Check | `checkall.sh`, `wave.py` | Runs all the checks on the finished MP3 |
| Optional | `svc.py` | Rebuilds the voice with Seed-VC |

## Setup

These are separate projects with their own licences, and none of their code or models is included here:

- [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5)
- [YingMusic-Singer-Plus](https://github.com/ASLP-lab/YingMusic-Singer-Plus)
- [Seed-VC](https://github.com/Plachtaa/seed-vc) (optional)
- Python packages: `torch torchaudio faster-whisper praat-parselmouth librosa soundfile scipy phonemizer espeakng-loader psutil joblib`

Put YingMusic-Singer-Plus in `$WORK/ying` and its model files in `$WORK/yck`. Then, from `pipeline/` in Git Bash:

```bash
export WORK=/path/to/tools PY=/path/to/python COVER=/path/to/your_cover.wav
mkdir -p songs stems takes
$PY sep.py "$WORK" "$COVER=stems/cover"           # -> stems/cover_voc.wav, stems/cover_band.wav
$PY syl.py                                        # must say "mismatches 0"
bash run_takes.sh encode
bash run_takes.sh V1:71:3.0:0.5:r1m-lg16 ...      # section:seed:guidance:shift:mode-voice
bash scoreall.sh takes/*-lg16.wav && $PY linepick.py lg16
$PY build.py plan.json songs/lead_raw.wav 0.5 0   # plan.json lists the chosen take for each line
$PY steady.py songs/lead_raw.wav songs/lead.wav 0.2 0.6
HALL=-18 SEC=1.7 CLEAN=6 AIR=0 $PY studio2.py songs/lead.wav songs/final.wav
$PY export.py songs/final.wav songs/final.mp3
bash checkall.sh final
```

`bash astra_rebuild.sh` rebuilds the current "Tibo Baby" as `songs/astra_final.mp3`: it runs `remix.sh` with `plan_astra.json`, then `astra_finish.py` applies the hand-timed fixes.

`bash remix.sh final` runs the build, calm, mix and export steps in one go. `env.sh` sets the variables if the tools are in `tools/` or `~/song-parody-tools`.

Using Codex or ChatGPT? Start with [AGENTS.md](AGENTS.md).

## Making a different parody

The timings are specific to this cover, so a new song needs new data:

- `segs.py`: section windows and line start times
- `syl.py`: syllables per original word, and the new lines
- `onsets.json`, `fa_old_*.json`: line and word times in the cover
- `ipa.json`: exact sounds for tricky words, such as `tʰ iː _ b oʊ oʊ` for "Tibo"
- `plan.json`, and the fixed times inside `build.py` and `ying.py`

This is a working project folder tidied up, not a one-click tool.

## Things learned the hard way

- The singer clones its voice sample, bad mic and sore throat included. Start with a clean one.
- Use a voice sample whose words you know, taken from a different part of the song than the melody. Otherwise old lyrics leak in.
- Don't judge takes with the same speech model that picked them. Speech models can turn mush into real words.
- Stray notes in the melody guide become repeated words.
- Compare pitch movement with a real singer. Too flat sounds like autotune, too much sounds wavy.
- Boosting, widening and doubling added buzz and rasp. Less processing sounded better.

## Not included

The source cover, its separated tracks and the original lyrics are left out. "Santa Baby" belongs to its rights holders.
