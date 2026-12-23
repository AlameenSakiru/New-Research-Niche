# United Mistakes: cartoon engine

Every frame, letter, sound and tune is made from code, so there is nothing to license except two free fonts (their licences are in `fonts/`). State outlines come from the US Census Bureau.

```bash
cd show && npm install && pip install numpy scipy
```

```bash
./render.sh sample.js sample.mp4
```

```bash
node still.js sample.js frames.png 1 5 12
```

```bash
node thumb.js thumbnail.png
```

- `sample.js` is an episode: a list of beats in order (`S.say('TX','...')`, `spell`, `walk`, `fall`). Copy it to start a new one.
- `lib/draw.js` holds the 50 states plus D.C., their faces and hats, and the letters.
- `lib/show.js` holds the timeline, the lava canyon, speech bubbles and the scoreboard.
- `sound.py` makes the voices, effects and music. To use a real voice, put recordings named after the line number (`1.wav`, `2.wav`, ...) in a folder and add it as the third argument to `render.sh`.

## AI voices

- `python3 show/voices.py "videos/video 1" plan` shows who says what and what is still missing.
- `python3 show/voices.py "videos/video 1" record` records the missing lines, and `check` has a second AI compare them with the script. The Google key is saved in the workspace, never here.
- `python3 show/readthrough.py "videos/video 1" out.mp4` makes a simple video for listening to the voices before anything is animated.

## Video 1

The episode is `show/video1.js`. It uses `lib/world.js` (sets, acting, camera, cards), `score.py` (the music, written as notes), `mix.py` (effects and the mix) and `lips.py` (timing and lip movement from the recorded voices). The picture stretches itself to fit the voices.

Finish it like this:

1. `cd show && npm install`, `pip install numpy scipy pillow`, `apt-get install -y fluidsynth musescore-general-soundfont`
2. `python3 show/voices.py "videos/video 1" record`, then `check`. All 114 lines must exist in `videos/video 1/voices`.
3. Look before rendering: `cd show && VOICE="$PWD/../videos/video 1/voices" node sheet.js video1.js sheet.png 0 60 30 6` shows 30 moments between second 0 and second 60. `pick.js` shows chosen moments larger.
4. Quick draft with sound, about one minute: `SCALE=0.3333333 PRESET=ultrafast ./render.sh video1.js draft.mp4 "../videos/video 1/voices"`
5. Full size, captions and chapter times, about five minutes, so run it in the background: `./finish.sh video1.js "../videos/video 1"`. The result is in `videos/video 1/final`.
6. Put the chapter times into `videos/video 1/step 5 - upload.md` where it says `{{CHAPTERS}}`.

`video1.js` speaks its lines in script order. If a line is added to the script, add it at the same place in the episode.
