import tkinter as tk
import time
import math
import random
import datetime

# ================== 工作时间配置 ==================
WORK_START = (9, 0)
LUNCH_START = (12, 0)
LUNCH_END = (13, 0)
WORK_END = (18, 0)

SIZE = 260
FPS = 60
RING_WIDTH = 6
GLOW_LAYERS = 6
PARTICLE_COUNT = 40

TRANSPARENT_COLOR = "#000000"

# ================== 窗口初始化 ==================
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)

canvas = tk.Canvas(
    root,
    bg=TRANSPARENT_COLOR,
    highlightthickness=0
)
canvas.pack(fill="both", expand=True)

# 默认位置
root.geometry(f"{SIZE}x{SIZE}+1200+500")

# ================== 拖动功能 ==================
def start_move(event):
    root.x = event.x
    root.y = event.y

def do_move(event):
    x = root.winfo_pointerx() - root.x
    y = root.winfo_pointery() - root.y
    root.geometry(f"+{x}+{y}")

canvas.bind("<Button-1>", start_move)
canvas.bind("<B1-Motion>", do_move)

# ================== 缩放功能 ==================
def resize(event):
    size = max(150, event.width)
    canvas.config(width=size, height=size)

root.bind("<Configure>", resize)

# ================== 时间计算 ==================
def seconds_between(t1, t2):
    return (t2 - t1).total_seconds()

def get_work_remaining():
    now = datetime.datetime.now()

    today = now.date()

    start = datetime.datetime.combine(today, datetime.time(*WORK_START))
    lunch_s = datetime.datetime.combine(today, datetime.time(*LUNCH_START))
    lunch_e = datetime.datetime.combine(today, datetime.time(*LUNCH_END))
    end = datetime.datetime.combine(today, datetime.time(*WORK_END))

    if now >= end:
        return 0, 1

    total_work = seconds_between(start, lunch_s) + seconds_between(lunch_e, end)

    if now < lunch_s:
        passed = seconds_between(start, now)
    elif lunch_s <= now <= lunch_e:
        passed = seconds_between(start, lunch_s)
    else:
        passed = seconds_between(start, lunch_s) + seconds_between(lunch_e, now)

    remaining = max(total_work - passed, 0)
    progress = passed / total_work

    return remaining, progress


# ================== 颜色 ==================
def clamp(x):
    return max(0, min(255, int(x)))

def cyber_color(t):
    r = clamp(80 + 70 * math.sin(t * 1.2))
    g = clamp(180 + 60 * math.sin(t * 1.5 + 2))
    b = clamp(220 + 50 * math.sin(t * 1.1 + 4))
    return f"#{r:02x}{g:02x}{b:02x}"

# ================== 粒子 ==================
particles = []

def init_particles(radius):
    global particles
    particles = []
    for _ in range(PARTICLE_COUNT):
        particles.append({
            "angle": random.uniform(0, 360),
            "speed": random.uniform(0.5, 1.2),
            "size": random.randint(2, 4),
            "alpha": 0
        })

# ================== 绘制 ==================
flash_phase = 0

def draw(progress, t):
    global flash_phase

    canvas.delete("all")
    size = canvas.winfo_width()
    cx = cy = size // 2
    radius = size // 2 - 30

    color = cyber_color(t)

    # -------- 液体波动效果 --------
    wave = 4 * math.sin(t * 3)

    extent = progress * 360

    # -------- 发光阴影 --------
    for i in range(GLOW_LAYERS, 0, -1):
        canvas.create_arc(
            cx - radius - i,
            cy - radius - i,
            cx + radius + i,
            cy + radius + i,
            start=90 + wave,
            extent=-extent,
            style="arc",
            outline=color,
            width=RING_WIDTH + i * 2
        )

    # 主环
    canvas.create_arc(
        cx - radius,
        cy - radius,
        cx + radius,
        cy + radius,
        start=90 + wave,
        extent=-extent,
        style="arc",
        outline=color,
        width=RING_WIDTH
    )

    # -------- 粒子渐入 --------
    for p in particles:
        if p["alpha"] < 1:
            p["alpha"] += 0.01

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

    # -------- 显示时间 --------
    remaining, _ = get_work_remaining()
    h = int(remaining // 3600)
    m = int((remaining % 3600) // 60)
    s = int(remaining % 60)

    canvas.create_text(
        cx,
        cy,
        text=f"{h:02}:{m:02}:{s:02}",
        fill=color,
        font=("Consolas", int(size * 0.12), "bold")
    )

    # -------- 结束闪烁 --------
    if remaining == 0:
        flash_phase += 0.2
        if int(flash_phase) % 2 == 0:
            canvas.create_oval(
                10, 10, size-10, size-10,
                outline=color,
                width=6
            )


# ================== 右键菜单 ==================
menu = tk.Menu(root, tearoff=0)
menu.add_command(label="退出", command=root.destroy)

def show_menu(event):
    menu.post(event.x_root, event.y_root)

canvas.bind("<Button-3>", show_menu)

# ================== 主循环 ==================
init_particles(100)

def update():
    now = time.perf_counter()
    remaining, progress = get_work_remaining()

    draw(progress, now)

    root.after(int(1000 / FPS), update)

update()
root.mainloop()
