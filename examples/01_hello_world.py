# examples/01_hello_world.py
"""源师兄 L1 第一个示例：Hello World。

做两件事：
  1. 通过串口打印一行字（用 mpremote / REPL 能看到）。
  2. 在 OLED 第一行显示 "Hello, World!"。

运行方式（任选其一）：
  - mpremote run examples/01_hello_world.py
  - 打开 115200 串口进 REPL，把本文件内容粘进去
  - 先上传再运行：
      mpremote fs cp examples/01_hello_world.py :01_hello_world.py
      mpremote run 01_hello_world.py
"""

import ohcode

print("Hello, World!")

ohcode.oled.clear()
ohcode.oled.show_by_line("Hello, World!", 0)
ohcode.oled.flush()
