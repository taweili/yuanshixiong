# 示例

跑在源师兄 L1 板载 microPython（`ohcode` / `openbrother` 模块）上的示例代码。

| 文件 | 说明 |
| --- | --- |
| [01_hello_world.py](./01_hello_world.py) | 串口打印一行字 + OLED 第一行显示 `Hello, World!` |
| [02_sensor_dashboard.py](./02_sensor_dashboard.py) | 轮播显示全部传感器（IMU / 指南针 / 光感 / 麦克风 / 按键）；A 键翻页、B 键暂停 |

## 运行

```bash
mpremote run examples/01_hello_world.py
```

也可以把文件内容直接粘进 115200 8N1 的串口 REPL。

板载传感器与外设的调用 API（实测）见 [notes/09 §4.4](../notes/09-local-environment-setup.md)。
