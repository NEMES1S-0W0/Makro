import os
import subprocess
import tempfile
import time

from PIL import Image


def wait(timer):
    time.sleep(timer)


def clicking():
    wait(0.3)
    subprocess.run(["ydotool", "click", "0xC0"])


def movement(num_x, num_y):
    num_x = num_x // 2 * 1.05
    num_y = num_y // 2
    subprocess.run(["ydotool", "mousemove", "-x", f"{num_x}", "-y", f"{num_y}"])
    wait(0.5)


def reset():
    subprocess.run(["ydotool", "mousemove", "--absolute", "-x", "0", "-y", "0"])
    wait(0.3)


def get_cursor_pos():
    """Asks KDE KWin for your current (x, y) cursor coordinates."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".js", delete=False) as f:
        f.write(
            "print('CURSOR_POS:' + workspace.cursorPos.x + ',' + workspace.cursorPos.y);"
        )
        script_path = f.name

    try:
        res = subprocess.run(
            [
                "qdbus6",
                "org.kde.KWin",
                "/Scripting",
                "org.kde.kwin.Scripting.loadScript",
                script_path,
            ],
            capture_output=True,
            text=True,
        )
        script_id = res.stdout.strip()
        subprocess.run(
            [
                "qdbus6",
                "org.kde.KWin",
                f"/Scripting/Script{script_id}",
                "org.kde.kwin.Script.run",
            ]
        )
        time.sleep(0.05)

        log = subprocess.run(
            ["journalctl", "--user", "-n", "10", "--no-pager"],
            capture_output=True,
            text=True,
        ).stdout
        for line in reversed(log.splitlines()):
            if "CURSOR_POS:" in line:
                coords = line.split("CURSOR_POS:")[1].strip().split(",")
                return int(float(coords[0])), int(float(coords[1]))
    finally:
        subprocess.run(
            [
                "qdbus6",
                "org.kde.KWin",
                "/Scripting",
                "org.kde.kwin.Scripting.unloadScript",
                script_path,
            ],
            capture_output=True,
        )
        os.remove(script_path)


def get_pixel_color(x, y):
    """Takes a silent screenshot and returns the (R, G, B) color at (x, y)."""
    temp_img = "/tmp/wait_check.png"
    subprocess.run(["spectacle", "-b", "-n", "-f", "-o", temp_img])

    with Image.open(temp_img) as img:
        rgb = img.convert("RGB").getpixel((x, y))

    os.remove(temp_img)
    return rgb


def is_color_close(c1, c2, tolerance=10):
    """Returns True if two RGB colors match within a slight tolerance."""
    return all(abs(a - b) <= tolerance for a, b in zip(c1, c2))


# --- SETTINGS ---
target_color = (0, 60, 118)  # Replace with your button's ready RGB color
max_wait_seconds = 60  # Safety timeout so it doesn't run forever if something fail
on_off = 1

counter = 0

while on_off == 1:
    reset()

    wait(5)
    # move to 10 min
    movement(100, 100)
    clicking()
    reset()

    movement(130, 22)
    clicking()
    reset()

    # click new
    movement(980, 280)
    clicking()
    reset()

    # click yes
    movement(1220, 570)
    clicking()
    reset()

    # copy
    movement(805, 210)
    wait(0.1)
    clicking()
    reset()

    # click on site
    movement(100, 50)
    clicking()
    reset()

    # click refresh
    movement(130, 22)
    clicking()
    reset()
    wait(1)
    reset()

    # click on give vote
    movement(1480, 1005)
    clicking()
    reset()

    # click on input field and paste
    movement(656, 450)
    clicking()
    subprocess.run(["ydotool", "key", "29:1", "47:1", "47:0", "29:0"])
    wait(1)
    reset()

    # click to agree
    movement(490, 500)
    clicking()
    reset()

    # click to prove not robot
    movement(490, 770)
    clicking()
    reset()

    movement(740, 820)

    x, y = get_cursor_pos()
    print(f"Watching spot ({x}, {y}) until it turns {target_color}...")

    start_time = time.time()
    while True:
        current_color = get_pixel_color(x, y)

        if is_color_close(current_color, target_color):
            print(f"Target color detected ({current_color})! Clicking and pasting...")
            clicking()
            time.sleep(0.1)
            break

        # Stop waiting if it takes longer than max_wait_seconds
        if time.time() - start_time > max_wait_seconds:
            print("Timed out waiting for button color.")
            break

        # Wait 0.25 seconds before checking again (keeps CPU usage low)
        time.sleep(0.25)
    reset()

    # move to 10 min
    movement(100, 100)
    clicking()
    reset()

    # click refresh
    movement(130, 22)
    clicking()
    reset()
    wait(0.5)

    # click email
    movement(1350, 435)
    clicking()
    reset()

    # click bestätigen
    movement(890, 590)
    clicking()
    reset()

    # tab close
    wait(1)
    movement(222, 150)
    clicking()
    reset()

    counter +=1

    print(counter)
