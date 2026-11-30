# Status Report

#### Your name

Theodore King IV, Oliver Sims, Issaka Coulibaly

#### Your section leader's name

Bao Huynh

#### Project title

The Color Game

***

Short answers for the below questions suffice. If you want to alter your plan for your project (and obtain approval for the same), be sure to email your section leader directly!

#### What have you done for your project so far?

The game is playable start to finish. It is a pure Python desktop app (Tkinter for the window, pygame only for sound) and the whole thing is drawn as ASCII art: every frame we draw into a 160 x 90 pixel buffer in Python, turn each pixel into a character from ` .:-=+*#%@`, and paint it as colored monospace text.

- The ASCII renderer, a 5x7 bitmap font, easing functions, and a 30 fps game loop
- The cinematic intro: a line of light becomes a rainbow ribbon, bursts into sparks that form an eye, the eye blinks and looks around, we dive through the pupil into a starfield and the title
- A menu with name entry, and all four modes: Classic, Reverse, Speed, and Head to Head (two players, one keyboard, split screen with a score bar)
- Reaction time measured with `time.perf_counter()`, screen flash on correct, jitter on wrong, sound effects
- A results screen (mean reaction time, accuracy, Stroop effect, a bar per trial) and a leaderboard
- Every trial logged to `results/trials.csv`, and `python -m data.analyze` prints per-player stats and saves two matplotlib charts

That covers everything in our GOOD and BETTER outcomes from the proposal.

#### What have you not done for your project yet?

- The BEST outcomes: running 20+ students through it and answering a real question with the data in a FINDINGS.md, the emotional Stroop variant, and a shareable results card image
- The README still describes the old browser version and needs to be rewritten, and we have not recorded the video yet
- Small teammate items marked `# TODO(Issaka)` in `core/` and `# TODO(Oliver)` in `data/` (for example, not repeating the same word twice in a row, and showing only each player's best run on the leaderboard)
- We have only tested on macOS so far; it should run on Windows but we have not tried it

#### What problems, if any, have you encountered?

- We started as a Flask web app and switched to a Tkinter desktop app partway through, so the web version was thrown out and rebuilt.
- Tkinter turned out to be slow at redrawing large areas and at drawing many separate pieces of colored text, so the first version ran at 10 to 20 fps. We measured what was slow and fixed it: a slightly smaller default window, titles striped in color along rows instead of per letter, a starfield that only updates 8 times a second, and repainting only the rows that changed. It now holds about 30 fps.
- Regular pygame will not build on Python 3.14, so we use `pygame-ce`, which is the same `import pygame`.
- macOS audio hung once during testing, which would have frozen the game before the window opened, so sound now loads on a background thread and the game just stays silent if audio is unavailable.
