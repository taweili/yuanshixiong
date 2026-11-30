# examples/02_sensor_dashboard.py
"""源师兄 L1 传感器仪表盘：在 OLED 上轮播显示全部板载传感器数据。

页面（自动每 2 秒切换）：
  0 IMU       加速度 XYZ + 陀螺仪 XYZ
  1 Compass   地磁 XYZ + 航向角
  2 Light/Mic 环境光 / 距离 / 麦克风
  3 System    按键状态 / 运行时长 / 页码

按键（上升沿触发）：
  A = 下一页
  B = 暂停 / 继续自动轮播

运行：
  mpremote run examples/02_sensor_dashboard.py
"""

import time

import ohcode

REFRESH_MS = 300      # 屏幕刷新间隔
PAGE_MS = 2000        # 自动翻页间隔
PAGES = 4
WIDTH = 21            # OLED 每行约 21 个 ASCII 字符

accel = ohcode.accelerometer()
compass = ohcode.compass()
light = ohcode.light()
mic = ohcode.mic()
btn_a = ohcode.button(1)   # A 键
btn_b = ohcode.button(2)   # B 键

# 上一次有效值：某次读取失败时沿用
last = {
    "accel": (0.0, 0.0, 0.0),
    "gyro": (0.0, 0.0, 0.0),
    "mag": (0.0, 0.0, 0.0),
    "heading": 0.0,
    "light": 0,
    "dist": 0,
    "mic": 0,
    "a": False,
    "b": False,
}


def safe(fn, fallback):
    """执行 fn；出错时返回 fallback，不中断仪表盘。"""
    try:
        return fn()
    except Exception:
        return fallback


def read_sensors():
    # SC7112 六轴：get_value() -> (ax, ay, az, gx, gy, gz)
    v = safe(accel.get_value, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
    last["accel"] = v[0:3]
    last["gyro"] = v[3:6]
    last["mag"] = (safe(compass.get_x, 0.0),
                   safe(compass.get_y, 0.0),
                   safe(compass.get_z, 0.0))
    last["heading"] = safe(compass.heading, 0.0)
    last["light"] = safe(light.read, 0)
    last["dist"] = safe(light.read_dis, 0)
    last["mic"] = safe(mic.value, 0)
    last["a"] = safe(btn_a.is_pressed, False)
    last["b"] = safe(btn_b.is_pressed, False)


def row(text):
    """补齐到固定宽度，避免残影。"""
    return "{:<{w}}".format(text, w=WIDTH)


def draw(page, uptime_s, paused):
    if page == 0:
        lines = [
            "== IMU ==",
            "AX {:6.1f} AY {:6.1f}".format(last["accel"][0], last["accel"][1]),
            "AZ {:6.1f}".format(last["accel"][2]),
            "GX {:5.1f} GY {:5.1f}".format(last["gyro"][0], last["gyro"][1]),
            "GZ {:5.1f}".format(last["gyro"][2]),
        ]
    elif page == 1:
        lines = [
            "== Compass ==",
            "MX {:6.0f} MY {:6.0f}".format(last["mag"][0], last["mag"][1]),
            "MZ {:6.0f}".format(last["mag"][2]),
            "Heading {:6.1f} deg".format(last["heading"]),
            "",
        ]
    elif page == 2:
        lines = [
            "== Light/Mic ==",
            "Light {:5d}".format(int(last["light"])),
            "Dist  {:5d}".format(int(last["dist"])),
            "Mic   {:5d}".format(int(last["mic"])),
            "",
        ]
    else:
        lines = [
            "== System ==",
            "A [{}]  B [{}]".format("*" if last["a"] else "-",
                                    "*" if last["b"] else "-"),
            "Up {}s".format(uptime_s),
            "Page {}/{}".format(page + 1, PAGES),
            "Paused" if paused else "Auto",
        ]

    oled = ohcode.oled
    for i, text in enumerate(lines):
        oled.show_by_line(row(text), i)
    oled.flush()


def main():
    page = 0
    paused = False
    start = time.ticks_ms()
    last_switch = start
    prev_a = prev_b = False
    drawn_page = None

    while True:
        read_sensors()

        # 按键：上升沿触发
        a, b = last["a"], last["b"]
        if a and not prev_a:
            page = (page + 1) % PAGES
            last_switch = time.ticks_ms()
        if b and not prev_b:
            paused = not paused
        prev_a, prev_b = a, b

        # 自动翻页
        if not paused and time.ticks_diff(time.ticks_ms(), last_switch) >= PAGE_MS:
            page = (page + 1) % PAGES
            last_switch = time.ticks_ms()

        # 只在换页时清屏，减少闪烁
        if page != drawn_page:
            ohcode.oled.clear()
            drawn_page = page

        draw(page, time.ticks_diff(time.ticks_ms(), start) // 1000, paused)
        time.sleep_ms(REFRESH_MS)


main()
