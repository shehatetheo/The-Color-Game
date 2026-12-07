# main.py - opens the window and runs the game loop
#
# The Color Game - our CIS 1051 final project (Theo, Oliver, Issaka)
# It's a Stroop test. A color word shows up in some ink color and you have to
# press the key for the INK color as fast as you can.
#
# The game is drawn as ascii art. 30 times a second we:
#   1. clear a little grid of brightness numbers (160 wide, 90 tall)
#   2. let the current screen (we call them scenes) draw into the grid
#   3. turn every number into a character and put the rows in the window
#
# Every scene is a file in scenes/ with 3 functions:
#   start(app)                     makes a dict with the scene's variables
#   on_key(scene, app, key, when)  returns the name of the next scene, or None
#   draw(scene, app, buffer, now)  returns the name of the next scene, or None
#
# run it with:  python main.py

import time

import settings
import sound
from render import screen
from render.buffer import make_buffer, clear, dim, buffer_to_rows
from render.easing import progress
from scenes import backdrop, intro, menu, game, duel, results, leaderboard

SCENES = {"intro": intro, "menu": menu, "game": game, "duel": duel, "results": results, "leaderboard": leaderboard}

# stuff every scene can see and change
app = {
    "player": "",
    "mode": "classic",
    "menu_choice": 0,       # so the menu remembers what line you were on
    "last_run": None,       # the results scene reads the finished game from here
    "scene_name": "",
    "scene": None,
    "held": [],             # keys that are pressed down right now
    "sky": backdrop.make_sky(),   # the night valley behind every screen
    "next": None,           # the scene we are fading out to, if any
    "leaving_at": 0,
    "entered_at": 0,
}


def switch(name):
    app["scene_name"] = name
    app["scene"] = SCENES[name].start(app)


def go(name, now):
    # start fading out. the actual switch happens in frame() once the screen is dark
    if app["next"] is None:
        app["next"] = name
        app["leaving_at"] = now


def key_down(event):
    when = time.perf_counter()   # grab the time first, before doing anything else
    key = screen.key_name(event)
    if key in app["held"]:
        return                   # holding a key down repeats it, we only want the first press
    app["held"].append(key)
    if app["next"] is not None:
        return                   # already on the way to another screen
    next_scene = SCENES[app["scene_name"]].on_key(app["scene"], app, key, when)
    if next_scene is not None:
        go(next_scene, when)


def key_up(event):
    key = screen.key_name(event)
    if key in app["held"]:
        app["held"].remove(key)


def lost_focus(event):
    app["held"] = []


def frame():
    started = time.perf_counter()
    buffer = app["buffer"]
    scene = app["scene"]
    root = app["screen"]["root"]

    clear(buffer)
    next_scene = SCENES[app["scene_name"]].draw(scene, app, buffer, started)
    if next_scene is not None:
        go(next_scene, started)

    # fade out on the way to the next screen, fade in when we get there
    if app["next"] is not None:
        left = 1 - progress(started, app["leaving_at"], settings.FADE_SECONDS)
        dim(buffer, left)
        if left <= 0:
            switch(app["next"])
            app["next"] = None
            app["entered_at"] = started
    else:
        arrived = progress(started, app["entered_at"], settings.FADE_SECONDS)
        if arrived < 1:
            dim(buffer, arrived)
    screen.paint(app["screen"], buffer_to_rows(buffer))

    # the reaction timer should start when the word is actually on the screen,
    # so we make the window finish drawing first and then write down the time
    root.update_idletasks()
    if scene.get("stamp_after_paint"):
        scene["shown_at"] = time.perf_counter()
        scene["stamp_after_paint"] = False

    # wait out the rest of this frame's 1/30 of a second, then do it again
    spent = (time.perf_counter() - started) * 1000
    wait = int(1000 / settings.FPS - spent)
    if wait < 1:
        wait = 1
    root.after(wait, frame)


def open_game():
    sound.load_sounds()
    app["screen"] = screen.open_window()
    app["buffer"] = make_buffer(settings.GRID_W, settings.GRID_H)
    root = app["screen"]["root"]
    root.bind("<KeyPress>", key_down)
    root.bind("<KeyRelease>", key_up)
    root.bind("<FocusOut>", lost_focus)

    # bring the window to the front so you don't have to click it first
    root.lift()
    root.focus_force()

    switch("intro")
    frame()


if __name__ == "__main__":
    open_game()
    app["screen"]["root"].mainloop()
