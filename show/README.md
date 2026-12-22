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
