# render/screen.py - the tkinter window. paints rows of colored characters.
#
# buffer_to_rows gives us each row as a few "layers" (one per color). every
# layer is one text item on a tkinter canvas, and stacking them gives one row
# with lots of colors in it. we use a canvas instead of a text box because we
# can space the rows however we want: the same distance as the characters are
# wide, so each cell is a square and circles come out round.

import tkinter
import tkinter.font

import settings

FONT_CHOICES = ["Menlo", "Consolas", "DejaVu Sans Mono", "Courier New", "Courier"]


def open_window():
    root = tkinter.Tk()
    root.title("The Color Game")
    root.geometry(settings.WINDOW_SIZE)
    root.minsize(640, 360)
    root.configure(bg=settings.BACKGROUND)
    canvas = tkinter.Canvas(root, bg=settings.BACKGROUND, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    # use the first monospace font this computer has
    family = "Courier"
    for choice in FONT_CHOICES:
        if choice in tkinter.font.families():
            family = choice
            break

    screen = {
        "root": root,
        "canvas": canvas,
        "font": tkinter.font.Font(family=family, size=-12),
        "items": {},        # "row 5 red bright" -> the canvas text item
        "texts": {},        # same keys -> what that item says right now
        "starts": {},       # same keys -> what column it starts at
        "shown": [],        # what every row looked like last frame
        "colors": {},       # "red dim" -> "#rrggbb"
        "cell": 8.0,
        "left": 0.0,
        "top": 0.0,
        "lift": 0.0,
    }
    for row in range(settings.GRID_H):
        screen["shown"].append({})
    root.update()            # so the canvas knows how big it really is
    fit(screen)
    canvas.bind("<Configure>", lambda event: fit(screen))
    return screen


def fit(screen):
    # pick the biggest font size where the whole 160x90 grid still fits in the window
    canvas = screen["canvas"]
    font = screen["font"]
    width = canvas.winfo_width()
    height = canvas.winfo_height()

    # how wide one character is compared to the font size (about 0.6)
    font.configure(size=-100)
    ratio = font.measure("@" * 100) / 100 / 100
    size = int(min(width / settings.GRID_W, height / settings.GRID_H) / ratio)
    if size < 4:
        size = 4
    font.configure(size=-size)

    cell = font.measure("@" * settings.GRID_W) / settings.GRID_W
    screen["cell"] = cell
    screen["left"] = (width - cell * settings.GRID_W) / 2     # center the picture
    screen["top"] = (height - cell * settings.GRID_H) / 2
    # a text item is placed by the top of its line but the character sits lower
    # than that, so lift each row a bit to land the character in the middle of its cell
    screen["lift"] = font.metrics("ascent") - size * 0.33 - cell / 2

    # move everything that's already on the canvas
    for name in screen["items"]:
        row = int(name.split(" ")[1])
        canvas.coords(screen["items"][name], screen["left"] + screen["starts"][name] * cell, row_y(screen, row))


def row_y(screen, row):
    return screen["top"] + row * screen["cell"] - screen["lift"]


def layer_color(screen, layer):
    # "red dim" -> a real hex color. dim colors are mixed halfway toward the background
    if layer not in screen["colors"]:
        tag, shade = layer.split(" ")
        strength = 1.0
        if shade == "dim":
            strength = 0.5
        full = settings.COLOR_HEX[tag]
        back = settings.BACKGROUND
        mixed = "#"
        for i in [1, 3, 5]:                        # the red, green and blue parts of #rrggbb
            a = int(full[i:i + 2], 16)
            b = int(back[i:i + 2], 16)
            mixed += "%02x" % int(b + (a - b) * strength)
        screen["colors"][layer] = mixed
    return screen["colors"][layer]


def paint(screen, rows):
    # show one frame. tkinter is slow at redrawing, so we only touch rows that changed
    for row in range(len(rows)):
        if rows[row] != screen["shown"][row]:
            paint_row(screen, row, rows[row])
            screen["shown"][row] = rows[row]


def paint_row(screen, row, layers):
    canvas = screen["canvas"]

    for layer in layers:
        # a layer is mostly spaces. cut them off both ends and move the text item
        # to the first real character, so tkinter has less to draw
        text = layers[layer].rstrip()
        start = len(text)
        text = text.lstrip()
        start = start - len(text)

        name = f"row {row} {layer}"
        x = screen["left"] + start * screen["cell"]
        if name not in screen["items"]:
            screen["items"][name] = canvas.create_text(
                x, row_y(screen, row), text=text, anchor="nw",
                font=screen["font"], fill=layer_color(screen, layer))
            screen["texts"][name] = text
            screen["starts"][name] = start
            continue
        if screen["texts"][name] != text:
            canvas.itemconfigure(screen["items"][name], text=text)
            screen["texts"][name] = text
        if screen["starts"][name] != start:
            canvas.coords(screen["items"][name], x, row_y(screen, row))
            screen["starts"][name] = start

    # a layer this row had last frame but not anymore has to be blanked out
    for layer in screen["shown"][row]:
        name = f"row {row} {layer}"
        if layer not in layers and screen["texts"][name] != "":
            canvas.itemconfigure(screen["items"][name], text="")
            screen["texts"][name] = ""


def key_name(event):
    # a short lowercase name for the key that was pressed
    name = event.keysym.lower()
    if name == "semicolon":
        return ";"
    if name == "return" or name == "kp_enter":
        return "enter"
    if name == "space":
        return " "
    return name
