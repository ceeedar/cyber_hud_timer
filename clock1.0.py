from datetime import datetime, timedelta, timezone
import tkinter as tk
from tkinter import messagebox
import time
import math
import random
from collections import deque
import sys

# ================== 配置 ==================
SIZE = 260
FPS = 60

RING_WIDTH = 8
GLOW_LAYERS = 5

PARTICLE_COUNT = 18
PARTICLE_SPEED = 0.6
TRAIL_LENGTH = 8

DRAG_DATA = {"x": 0, "y": 0}

FLASH_DURATION = 10        # 闪烁秒数
FLASH_INTERVAL = 0.5       # 闪烁频率
end_time = None
flash_visible = True


# ================== 启动参数时间计算 ==================
# 用法：
#   cyber_timer.exe 7      → 倒计时7小时
#   cyber_timer.exe        → 自动计算到北京时间18:00

if len(sys.argv) > 1:
    try:
        TOTAL_HOURS = float(sys.argv[1])
        TOTAL_TIME = TOTAL_HOURS * 3600
    except ValueError:
        print("参数必须是数字（小时）")
        sys.exit(1)

else:
    # 北京时间（UTC+8）
    beijing_tz = timezone(timedelta(hours=8))
    now = datetime.now(beijing_tz)

    off_work_time = now.replace(hour=18, minute=0, second=0, microsecond=0)

    if now >= off_work_time:
        off_work_time += timedelta(days=1)

    delta = off_work_time - now
    TOTAL_TIME = delta.total_seconds()


# ================== 智能时间计算 ==================
# user_input = input("请输入倒计时小时数（例如 7），直接回车默认计算到18:00：").strip()
# if user_input == "":
#     # 北京时间（UTC+8）
#     beijing_tz = timezone(timedelta(hours=8))
#     now = datetime.now(beijing_tz)
#
#     # 今天18:00
#     off_work_time = now.replace(hour=18, minute=0, second=0, microsecond=0)
#
#     # 如果已经超过18:00，则计算到明天18:00
#     if now >= off_work_time:
#         off_work_time += timedelta(days=1)
#
#     delta = off_work_time - now
#     TOTAL_TIME = delta.total_seconds()
#
#     print(f"当前北京时间：{now.strftime('%H:%M:%S')}")
#     print(f"距离下班还有：{int(TOTAL_TIME // 3600)}小时"
#           f"{int((TOTAL_TIME % 3600) // 60)}分钟")
#
# else:
#     TOTAL_HOURS = float(user_input)
#     TOTAL_TIME = TOTAL_HOURS * 3600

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

# ================== 拖动窗口功能 ==================
def start_drag(event):
    DRAG_DATA["x"] = event.x
    DRAG_DATA["y"] = event.y

def do_drag(event):
    x = root.winfo_x() + (event.x - DRAG_DATA["x"])
    y = root.winfo_y() + (event.y - DRAG_DATA["y"])
    root.geometry(f"+{x}+{y}")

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
def draw(progress, t, flashing=False):
    canvas.delete("all")
    color = cyber_color(t * 0.6)

    extent = progress * 360

    # ====== 结束闪烁阶段 ======
    if flashing:
        if flash_visible:
            for i in range(GLOW_LAYERS, 0, -1):
                canvas.create_oval(
                    cx - radius,
                    cy - radius,
                    cx + radius,
                    cy + radius,
                    outline=color,
                    width=RING_WIDTH + i * 2
                )
        return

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
        # ====== 发光主环 ======
        for i in range(GLOW_LAYERS, 0, -1):
            canvas.create_arc(
                cx - radius, cy - radius,
                cx + radius, cy + radius,
                start=90,
                extent=-extent,
                style="arc",
                outline=color,
                width=RING_WIDTH + i * 2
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

# ================== 双击确认退出 ==================
def confirm_exit(event=None):
    result = messagebox.askyesno("确认退出", "是否终止倒计时程序？")
    if result:
        root.destroy()

# ================== 主循环 ==================
def update():
    global end_time, flash_visible

    now = time.perf_counter()
    elapsed = now - start_time
    progress = min(elapsed / TOTAL_TIME, 1.0)

    # ====== 倒计时阶段 ======
    if progress < 1:
        draw(progress, now)
        root.after(int(1000 / FPS), update)

    # ====== 刚结束 ======
    else:
        if end_time is None:
            end_time = now

        flash_elapsed = now - end_time

        # 控制闪烁开关
        if int(flash_elapsed / FLASH_INTERVAL) % 2 == 0:
            flash_visible = True
        else:
            flash_visible = False

        draw(1.0, now, flashing=True)

        if flash_elapsed < FLASH_DURATION:
            root.after(int(1000 / FPS), update)
        else:
            root.destroy()

root.bind("<Escape>", lambda e: root.destroy())  # ESC直接退出（保留）
root.bind("<Double-Button-1>", confirm_exit)    # 双击窗口确认退出
root.bind("<Button-1>", start_drag)    #左键拖动窗口
root.bind("<B1-Motion>", do_drag)
update()
root.mainloop()
