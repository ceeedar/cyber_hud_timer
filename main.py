import tkinter as tk
import time
import math
import random
import sys

# ================== 配置 ==================
SIZE = 240
FPS = 60

RING_WIDTH = 7
GLOW_LAYERS = 4

PARTICLE_COUNT = 18
PARTICLE_SPEED = 0.6

if len(sys.argv) > 1:
    TOTAL_HOURS = float(sys.argv[1])
else:
    TOTAL_HOURS = 7.0
# TOTAL_HOURS = float(input("请输入倒计时小时数（例如 7）："))
TOTAL_TIME = TOTAL_HOURS * 3600

TRANSPARENT_COLOR = "#000000"

# ================== 初始化窗口 ==================
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
x = screen_w - SIZE - 30
y = screen_h - SIZE - 80
root.geometry(f"{SIZE}x{SIZE}+{x}+{y}")

canvas = tk.Canvas(
    root,
    width=SIZE,
    height=SIZE,
    bg=TRANSPARENT_COLOR,
    highlightthickness=0
)
canvas.pack()

cx = cy = SIZE // 2
radius = SIZE // 2 - 25

start_time = time.perf_counter()

# ================== 颜色范围控制函数 ==================
def clamp(x, min_v=0, max_v=255):
    return max(min_v, min(max_v, int(x)))

# ================== 颜色呼吸函数 ==================
def cyber_color(t):
    r = clamp(80  + 60 * math.sin(t * 1.3))
    g = clamp(180 + 50 * math.sin(t * 1.7 + 2))
    b = clamp(220 + 35 * math.sin(t * 1.1 + 4))
    return f"#{r:02x}{g:02x}{b:02x}"


# ================== 粒子初始化 ==================
particles = []
for i in range(PARTICLE_COUNT):
    particles.append({
        "angle": random.uniform(0, 360),
        "speed": PARTICLE_SPEED * random.uniform(0.6, 1.4),
        "size": random.randint(2, 4)
    })

# ================== 绘制 ==================
def draw(progress, t):
    canvas.delete("all")

    angle_extent = progress * 360
    color = cyber_color(t)

    # ---- 发光进度环 ----
    for i in range(GLOW_LAYERS, 0, -1):
        canvas.create_arc(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            start=90,
            extent=-angle_extent,
            style="arc",
            outline=color,
            width=RING_WIDTH + i * 3
        )

    canvas.create_arc(
        cx - radius,
        cy - radius,
        cx + radius,
        cy + radius,
        start=90,
        extent=-angle_extent,
        style="arc",
        outline=color,
        width=RING_WIDTH
    )

    # ---- 粒子流 ----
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
