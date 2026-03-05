import sys
import tkinter as tk
import time
import math
import random
from collections import deque

# ================== 配置 ==================
SIZE = 260
FPS = 60

RING_WIDTH = 8
GLOW_LAYERS = 5

PARTICLE_COUNT = 18
PARTICLE_SPEED = 0.6
TRAIL_LENGTH = 8

# if len(sys.argv) > 1:
#     TOTAL_HOURS = float(sys.argv[1])
# else:
#     TOTAL_HOURS = 7.0
TOTAL_HOURS = float(input("请输入倒计时小时数（例如 7）："))
TOTAL_TIME = TOTAL_HOURS * 3600

TRANSPARENT_COLOR = "#000000"

# ================== 颜色范围控制和颜色呼吸 ==================
def clamp(x, a=0, b=255):
    return max(a, min(b, int(x)))

def cyber_color(t):
    r = clamp(80  + 60 * math.sin(t * 1.1))
    g = clamp(180 + 50 * math.sin(t * 1.4 + 2))
    b = clamp(220 + 35 * math.sin(t * 0.9 + 4))
    return f"#{r:02x}{g:02x}{b:02x}"

# ================== 窗口 ==================
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)

sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{SIZE}x{SIZE}+{sw-SIZE-30}+{sh-SIZE-80}")

canvas = tk.Canvas(
    root,
    bg=TRANSPARENT_COLOR,
    width=SIZE, height=SIZE,
    highlightthickness=0
)
canvas.pack()

cx = cy = SIZE // 2
radius = SIZE // 2 - 28

start_time = time.perf_counter()

# ================== 粒子 ==================
particles = []
for _ in range(PARTICLE_COUNT):
    particles.append({
        "angle": random.uniform(0, 360),
        "speed": PARTICLE_SPEED * random.uniform(0.7, 1.3),
        "trail": deque(maxlen=TRAIL_LENGTH),
        "size": random.randint(2, 4)
    })

# ================== 绘制 ==================
def draw(progress, t):
    canvas.delete("all")
    color = cyber_color(t * 0.6)

    extent = progress * 360

    # ====== 启动圆点 → 圆环 ======
    if progress < 0.01:
        pulse = 6 + 4

        px = cx
        py = cy - radius

        canvas.create_oval(
            px - pulse, py - pulse,
            px + pulse, py + pulse,
            fill=color,
            outline=""
        )
    else:

        # ---- 发光主环 ----
        for i in range(GLOW_LAYERS, 0, -1):
            canvas.create_arc(
                cx-radius, cy-radius,
                cx+radius, cy+radius,
                start=90,
                extent=-extent,
                style="arc",
                outline=color,
                width=RING_WIDTH + i*2
            )

    # ====== 粒子 ======
    for p in particles:
        p["angle"] += p["speed"]
        rad = math.radians(p["angle"])

        px = cx + math.cos(rad) * radius
        py = cy - math.sin(rad) * radius

        canvas.create_oval(
            px - p["size"],
            py - p["size"],
            px + p["size"],
            py + p["size"],
            fill=color,
            outline=""
        )

# ================== 主循环 ==================
def update():
    now = time.perf_counter()
    elapsed = now - start_time
    progress = min(elapsed / TOTAL_TIME, 1.0)

    draw(progress, now)

    if progress < 1:
        root.after(int(1000 / FPS), update)
    else:
        root.destroy()

root.bind("<Escape>", lambda e: root.destroy())
update()
root.mainloop()
