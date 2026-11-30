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

The game works start to finish. You run `python main.py`, it plays the intro, you pick a mode and type your name, play 30 words, and get a results screen. Everything on screen is ASCII art. We keep a 160x90 grid of brightness values in a list, turn every cell into a character like `.` `:` `+` `#` `@`, and print it as colored text in a Tkinter window about 30 times a second.

Stuff that's in:

- the intro (a line of light turns into a rainbow ribbon, explodes into sparks, the sparks form an eye, the eye blinks and looks around, then you fall into the pupil and the title shows up)
- menu, name entry, and 4 modes: classic, reverse, speed, and head to head (2 players on one keyboard, split screen)
- reaction time with `time.perf_counter()`, screen flashes when you're right and shakes when you're wrong, sound effects
- results screen with mean reaction time, accuracy, Stroop effect and a little bar chart of every trial, plus a leaderboard
- every trial gets saved to `results/trials.csv`, and `python -m data.analyze` prints stats per player and makes 2 charts with matplotlib

So the "good" and "better" lists from our proposal are done.

#### What have you not done for your project yet?

- the "best" stuff: actually running a bunch of people through it and writing up what the data says, the emotional Stroop version, and a results card you can share
- the README still talks about the old browser version, needs a rewrite. haven't recorded the video either
- some small TODOs for Issaka in `core/` and Oliver in `data/` (like not showing the same word twice in a row, and only counting each person's best run on the leaderboard)
- only tested on Mac so far

#### What problems, if any, have you encountered?

- we originally started making it as a Flask website and switched to a desktop app halfway, so a lot of the first version got thrown out
- Tkinter is really slow at redrawing big chunks of the window and at drawing lots of separate colored strings. first version was like 10-20 fps. we had to figure out what exactly was slow and work around it (smaller default window, color stripes across the title instead of each letter being its own color, the stars only update 8 times a second, only redraw rows that changed). it's around 30 fps now
- normal pygame doesn't install on python 3.14 so we're using pygame-ce, which is the same import
- the mac audio froze once while testing and that would've hung the game before the window even opened, so sound loads on a separate thread now and it just stays quiet if audio is broken
