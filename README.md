# The Color Game

A Stroop effect reaction game where everything on screen, menus and gameplay included, is drawn as ASCII art in a Python window.

The word says **RED**. The ink is blue. Hit the key for the ink, as fast as you can.

**Demo video:** https://youtu.be/X9Uj-Z7xcYY?si=jxdb0u0uSB8NvX1B

CIS 1051 final project, Temple University, Fall 2026. Professor Rosen, TA Bao Huynh.

## The Stroop effect

Your brain reads words faster than it names colors, so when the word and the ink disagree you slow down and make more mistakes. That gap in reaction time is the Stroop effect (Stroop, 1935). The game measures yours: average reaction time on matching words vs mismatched ones.

## Modes

| Mode | What you do |
| --- | --- |
| Classic | Press the key for the ink color, ignore the word |
| Reverse | Press the key for the word, ignore the ink |
| Speed | Classic, but the word hides after 0.7 seconds |
| Head to head | Two players, one keyboard, same words, race for points |

Every run is 30 words, about half matching and half mismatched.

**Keys:** `R` `G` `B` `Y` `P` for red, green, blue, yellow, purple.
Head to head: left player `A S D F G`, right player `H J K L ;`, same color order.
Menu: arrow keys and Enter, type to enter your name. Results: `R` plays again, `M` goes to the menu.

## How it works

The game draws into a 160 x 90 grid of brightness values in Python about 30 times a second. Each value becomes a character from ` .:-=+*#%@` (dark to bright) and gets painted as colored text in a Tkinter window. No images are used anywhere.

It opens with a short cinematic intro: a line of light becomes a ribbon of the five game colors, bursts into sparks, opens into an eye that blinks and looks around, and then dives through the pupil into a starfield with the title. Any key skips it.

After every answer, the trial is saved to `results/trials.csv` (player, mode, word, ink color, matching or not, correct or not, reaction time in ms). The results screen shows mean reaction time, accuracy, and your Stroop effect, and the leaderboard keeps the best runs.

## Run it

Needs Python 3. The game runs on plain Python with Tkinter, which comes with Python.

```bash
git clone https://github.com/shehatetheo/The-Color-Game.git
cd The-Color-Game
pip install -r requirements.txt
python main.py
```

`requirements.txt` only adds extras: `pygame-ce` for sound effects (the game stays silent without it) and `matplotlib` for charts.

Stats and charts from everyone who's played:

```bash
python -m data.analyze
```

Charts are saved to `results/charts/`.

## Project layout

```
main.py         opens the window, runs the game loop, switches scenes
settings.py     every number and color the game uses
sound.py        sound effects
render/         the pixel buffer, drawing, the ASCII font, the window
scenes/         intro, menu, game, head to head, results, leaderboard
core/           trials, checking answers, scoring
data/           CSV logging, stats and charts, leaderboard
sounds/         click, correct and wrong sound effects
```

## Team

| Who | Built |
| --- | --- |
| Theodore King IV | Rendering engine, intro animation, all screens, sound |
| Issaka Coulibaly | Game engine: trials, answer checking, scoring (`core/`) |
| Oliver Sims | Data: CSV logging, stats and charts, leaderboard (`data/`) |

## What was hard

- We started it as a website, then switched to a desktop app so the whole project would be Python.
- Tkinter was slow at first (10 to 20 fps). We sped it up by only redrawing rows that changed and grouping each row by color, and it runs at about 30 fps now.
- Plain `pygame` doesn't install on the newest Python, so we use `pygame-ce`.
- Sound once froze the game on a Mac, so sounds now load in the background.

## What we learned

- How a game loop works: update, draw, repeat about 30 times a second.
- Drawing everything with text characters taught us a lot about grids, nested loops and brightness math.
- Saving every answer to a CSV and turning it into charts and a leaderboard.
- Working as a team on one GitHub repo with branches and pull requests.

## What we enjoyed

- Watching friends lose to the Stroop effect even when they knew the trick.
- Head to head got way more competitive than we expected.
- Getting the intro animation to look smooth after it started at 10 fps.
