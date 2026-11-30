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

The game is playable. You run main.py, watch the intro, pick a mode, type your name, play 30 words and get your results. The whole screen is ascii art, we draw into a grid in python and turn each cell into a character and print it in a tkinter window.

- intro animation (the eye thing)
- 4 modes: classic, reverse, speed, head to head
- reaction time, flash when right, shake when wrong, sounds
- results screen and leaderboard
- saves every trial to a csv and a script that prints stats and makes charts

#### What have you not done for your project yet?

- testing it on a bunch of people and writing up the data
- the emotional stroop version
- update the README and record the video
- a few small todos for Issaka and Oliver
- only tested on mac

#### What problems, if any, have you encountered?

- we started it as a website then switched to a desktop app so we redid a lot
- tkinter was really slow, like 10-20 fps. had to figure out what was slow and work around it, its about 30 fps now
- pygame doesnt install on python 3.14 so we use pygame-ce
- mac audio froze once and hung the game, so sound loads in the background now
