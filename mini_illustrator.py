import time
import turtle
from datetime import datetime

# Canvas and layout settings
bg_color = "#f6f7f9"
bar_color = "#e5e9f0"
text_color = "#1f2933"
hint_color = "#52606d"

log_filename = "drawing_log.txt"
step = 20
min_size = 1
max_size = 25
hold_delay = 0.25
hold_interval = 0.06

# Preset colors: key -> (label, hex)
palette = {
    "1": ("Teal", "#0d9488"),
    "2": ("Coral", "#e11d48"),
    "3": ("Amber", "#d97706"),
    "4": ("Indigo", "#4f46e5"),
    "5": ("Forest", "#15803d"),
}

screen = turtle.Screen()
screen.setup(900, 640)
screen.title("Mini Illustrator")
screen.bgcolor(bg_color)
# Turn off auto-redraw so HUD updates don't flicker
screen.tracer(0)

pen = turtle.Turtle()
pen.shape("circle")
pen.shapesize(0.55)
pen.speed(0)
pen.pensize(3)
pen.color(palette["1"][1])

# Separate turtles so clearing the drawing doesn't erase the text
hud_writer = turtle.Turtle()
hud_writer.hideturtle()
hud_writer.penup()
hud_writer.speed(0)

hud_drawer = turtle.Turtle()
hud_drawer.hideturtle()
hud_drawer.penup()
hud_drawer.speed(0)

color_name, color_hex = palette["1"]
pen_size = 3
drawing = True
held_keys = {}
key_actions = {}
status = "Arrows: move/draw | Space: pen up/down | 1-5: color | +/-: size | C: clear | S: save log"
logs = []


def limit(val, low, high):
    if val < low:
        return low
    if val > high:
        return high
    return val


def add_log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    entry = f"[{timestamp}] {msg}"
    logs.append(entry)
    print(entry)


def set_status(msg):
    global status
    status = msg
    redraw()


def draw_panel(x, y, w, h):
    hud_drawer.goto(x, y)
    hud_drawer.fillcolor(bar_color)
    hud_drawer.pencolor("#cbd2d9")
    hud_drawer.pensize(1)
    hud_drawer.begin_fill()
    for _ in range(2):
        hud_drawer.forward(w)
        hud_drawer.left(90)
        hud_drawer.forward(h)
        hud_drawer.left(90)
    hud_drawer.end_fill()


def draw_ui():
    hud_drawer.clear()
    hud_writer.clear()

    draw_panel(-430, 260, 860, 40)
    draw_panel(-430, -300, 860, 36)

    pen_state = "DOWN" if drawing else "UP"
    hud_writer.pencolor(text_color)
    hud_writer.goto(-415, 273)
    hud_writer.write(
        f"Color: {color_name} ({color_hex})   |   Size: {pen_size}px   |   Pen: {pen_state}",
        font=("Arial", 10, "bold"),
    )

    # Color dots on the right side of the top bar
    for idx, (_, hex_val) in enumerate(palette.values()):
        dot_x = 260 + idx * 24
        hud_drawer.goto(dot_x, 280)
        hud_drawer.dot(14, hex_val)
        if hex_val == color_hex:
            hud_drawer.pencolor(text_color)
            hud_drawer.pensize(2)
            hud_drawer.dot(19)
            hud_drawer.dot(14, hex_val)

    hud_writer.pencolor(palette["4"][1])
    hud_writer.goto(-415, 236)
    hud_writer.write(status, font=("Arial", 10, "italic"))

    hud_writer.pencolor(hint_color)
    hud_writer.goto(-415, -287)
    hud_writer.write(
        "Arrows: Move   Space: Pen Up/Down   1-5: Color   +/-: Size   C: Clear   S: Save",
        font=("Arial", 9, "normal"),
    )


def redraw():
    draw_ui()
    screen.update()


def step_turtle(angle, label):
    start_x, start_y = pen.pos()
    pen.setheading(angle)
    pen.forward(step)

    clamped_x = limit(pen.xcor(), -420, 420)
    clamped_y = limit(pen.ycor(), -250, 220)
    if (clamped_x, clamped_y) != (pen.xcor(), pen.ycor()):
        pen.penup()
        pen.goto(clamped_x, clamped_y)
        if drawing:
            pen.pendown()

    end_x, end_y = pen.pos()
    if drawing:
        add_log(f"Drew {label} from ({start_x:.0f}, {start_y:.0f}) to ({end_x:.0f}, {end_y:.0f})")
        set_status(f"Drew {label} with {color_name} ({pen_size}px)")
    else:
        add_log(f"Moved {label} (pen up) to ({end_x:.0f}, {end_y:.0f})")
        set_status(f"Moved {label} (pen up)")


def go_up():
    step_turtle(90, "UP")


def go_down():
    step_turtle(270, "DOWN")


def go_left():
    step_turtle(180, "LEFT")


def go_right():
    step_turtle(0, "RIGHT")


def press_direction(name):
    # Step once on initial press, then let the timer handle held repeats
    if name not in held_keys:
        key_actions[name]()
        held_keys[name] = time.time() + hold_delay


def release_direction(name):
    held_keys.pop(name, None)


def movement_tick():
    now = time.time()
    for name, next_time in list(held_keys.items()):
        if now >= next_time:
            key_actions[name]()
            held_keys[name] = now + hold_interval
    screen.ontimer(movement_tick, 10)


def toggle_pen():
    global drawing
    drawing = not drawing
    if drawing:
        pen.pendown()
        add_log("Pen down")
        set_status("Pen is down.")
    else:
        pen.penup()
        add_log("Pen up")
        set_status("Pen is up.")


def pick_color(key):
    global color_name, color_hex
    if key in palette:
        color_name, color_hex = palette[key]
        pen.color(color_hex)
        add_log(f"Switched color to {color_name} ({color_hex})")
        set_status(f"Selected {color_name}.")


def adjust_size(change):
    global pen_size
    pen_size = limit(pen_size + change, min_size, max_size)
    pen.pensize(pen_size)
    add_log(f"Changed pen size to {pen_size}px")
    set_status(f"Pen size: {pen_size}px")


def bigger_pen():
    adjust_size(2)


def smaller_pen():
    adjust_size(-2)


def clear_canvas():
    pen.clear()
    add_log("Cleared canvas")
    set_status("Canvas cleared.")


def export_log():
    try:
        with open(log_filename, "w", encoding="utf-8") as f:
            for item in logs:
                f.write(item + "\n")
        add_log(f"Saved {len(logs)} entries to {log_filename}")
        set_status(f"Saved log to {log_filename}")
    except OSError as err:
        set_status(f"Error saving log: {err}")


def bind_keys():
    screen.listen()
    key_actions.update(
        {
            "Up": go_up,
            "Down": go_down,
            "Left": go_left,
            "Right": go_right,
        }
    )
    for name in key_actions:
        screen.onkeypress(lambda n=name: press_direction(n), name)
        screen.onkeyrelease(lambda n=name: release_direction(n), name)

    screen.onkey(toggle_pen, "space")

    for k in palette:
        screen.onkey(lambda key=k: pick_color(key), k)

    screen.onkey(bigger_pen, "plus")
    screen.onkey(bigger_pen, "equal")
    screen.onkey(smaller_pen, "minus")
    screen.onkey(clear_canvas, "c")
    screen.onkey(clear_canvas, "C")
    screen.onkey(export_log, "s")
    screen.onkey(export_log, "S")


add_log("Started program")
bind_keys()
redraw()
movement_tick()
screen.mainloop()