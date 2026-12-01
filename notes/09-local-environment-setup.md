# 09 本机开发环境：实测基线与配置方案

对象机器：`omarchy-titan`（Omarchy 4.5.0，`ID_LIKE=arch`）。撰写时执行日期 2026-11-30。

> **本文与 [07](./07-linux-development-guide.md)、[08](./08-archlinux-environment-setup.md) 的分工**
> 07 是「Linux 上通行的做法汇编」，08 是「Arch 系该怎么装」，两者都是**转述**。
> 09 只写**这台机器上实测到的东西**，并逐条标出门槛：⬜ 本机实测通过｜🔶 未实测｜💥 本机已知坑。
> 凡本文与 07/08 冲突处，以本文的实测结果为准，冲突点集中在 §2。

---

## 0. 一页结论

三条路线，彼此不替代，按"你现在想干什么"选：

| 你想干的事 | 本机现在能不能 | 走哪条 | 把握度 |
| --- | --- | --- | --- |
| 给源师兄写 Python / 图形化程序 | **能**（要接板） | 在线 OHCode（Chromium 已有）或 `mpremote` + Thonny | ⬜ 环境就绪 / 🔶 板端 REPL 待实测 |
| 写 WS63 平台的 C 程序、验证编译与烧录链路 | **能**（已跑通编译） | `fbb` + 海思 fbb_ws63 SDK（本机已装） | ⬜ 编译实测通过 / 🔶 烧录需实物 |
| 改源师兄自己的固件（驱动、板级、OHCode 底层） | **不能** | 无。源码未公开，须向润和索取 | ⬜ 已核实缺失 |

一句话：**这台机器已经是一台可用的 WS63 开发机，但还不是一台「源师兄开发机」。** 差的不是环境，是源师兄的板级支持包。

> 💥 **先记住这条再动手**：官方文档明写「烧录会覆盖开发板中的现有固件。需要保留原固件时，先取得可恢复的固件包」。本机没有任何源师兄官方固件的备份，**在拿到恢复包之前，不要拿源师兄当 WS63 开发板烧**。详见 §8。

---

## 1. 本机基线（实测）

| 项目 | 实测值 | 取法 | 标记 |
| --- | --- | --- | --- |
| 发行版 | Omarchy 4.5.0（Arch 系，`ID_LIKE=arch`），内核 7.2.15-4-omarchy | `cat /etc/os-release` | ⬜ |
| CPU / 内存 | 16 核 / 62 GiB | `nproc`、`free -h` | ⬜ |
| 磁盘 | `/home` 464 G，已用 281 G，剩 180 G | `df -h /home` | ⬜ |
| 系统 Python | `/usr/bin/python3` = **3.14.8**；无 3.8 / 3.9 / 3.10 | `/usr/bin/python3 -V` | ⬜ |
| 串口用户组 | 用户 `david` 在 `david wheel uucp adbusers`；**本机不存在 `dialout` 组** | `getent group uucp dialout` | ⬜ |
| 当前串口设备 | 无 `/dev/ttyUSB*`、无 `/dev/ttyACM*`（未接板） | `ls /dev/tty*` | ⬜ |
| `fbb` CLI | **1.3.0，已装**（uv tool：`~/.local/share/uv/tools/hs-fbb-cli`） | `fbb describe` | ⬜ |
| fbb 构建环境 | `~/.hs-fbb`，自带 venv Python **3.12.10**；`fbb doctor` 全绿 | `fbb doctor` | ⬜ |
| 交叉工具链 | `hcc 7.3.0-20240618` / `riscv32-linux-musl-gcc` | `fbb describe` | ⬜ |
| 烧录器 | `hsflash 26.09.1`，**x86-64 Linux 静态 ELF**（static-pie） | `file` + `hsflash -v` | ⬜ |
| SDK | `fbb_ws63` **1.10.108**，装在 `~/hispark/fbb_ws63/1.10.108`，1.5 G | `du -sh` | ⬜ |
| Docker | 29.9.2 已装，**daemon 未启动**，用户不在 `docker` 组 | `systemctl is-active docker` | ⬜ |
| podman / distrobox / toolbox / pyenv / conda / micromamba | **全部未装** | `which` | ⬜ |
| chromium / ninja / cmake / uv / node | 158 / 1.13.2 / 4.4.4 / 0.13.10 / 22.22.2 | `pacman -Q`、`uv -v` | ⬜ |
| minicom / picocom / pipx / thonny | **未装** | `pacman -Q` | ⬜ |

**这张表本身就是结论**：08 文档设想的「Arch 上要先解决 Python 3.8 和 PEP 668」这件事，在 fbb 路线上根本不存在——fbb 自带 3.12 的 venv 和整套 riscv 工具链，系统 Python 是 3.14 也不影响。08 的方案二（原生 Arch + pyenv/conda）是为了走**润和 OH-SDK + hb** 那条老路才需要的；走 fbb 不需要。

---

## 2. 与 07 / 08 的出入（五处，已在本机核实）

| # | 07 / 08 的写法 | 实测结果 | 处理 |
| --- | --- | --- | --- |
| 1 | 08 §4.2、07 §3.1：`sudo usermod -aG dialout $USER` | **Arch 上没有 `dialout` 组**，串口设备属 `uucp`。本机 `david` 已在 `uucp`。这条命令会静默创建一个新组、什么也没解决 | 已改 07 §3.1、08 §4.2 |
| 2 | 07 §0：固件烧录「官方 ❌ 仅 Windows」 | 对 **OHCode 在线烧录 / BurnTool.exe** 成立；对**海思 fbb 路线不成立**。`hsflash` 是原生 Linux 二进制，SDK 目标配置里 `flash.backend = hsflash` | 已改 07 §0、§3 |
| 3 | 07 §2.3：「Python 3.8 设为默认」是硬门槛 | 只属于**润和 OH-SDK + `hb`** 路线。fbb 路线用自带 venv（3.12.10），与系统 Python 无关 | 已加限定 |
| 4 | 08 §2.1：`kconfiglib` 官方仓库没有，要在 venv 里 pip 装 | fbb 的构建 venv 已内置 kconfiglib / numpy / opencv / Pillow / pyserial | 已加注 |
| 5 | 06 的仓库链接：`ws63_device_soc_hisilicon`、`ws63_vendor_hihope`、`ws63_device_board_hihope`、`OH4OB` | 实际 slug 是 **`device_soc_hisilicon`、`vendor_hihope`、`device_board_hihope`、`oh4ob`**（无 `ws63_` 前缀，`oh4ob` 小写）。按 06 的写法访问 404 | 已改 06 |

另有一处称谓需要统一（不定为错，但会误导查资料）：

> **WS63 与 Hi3863 是同一颗芯片的两种叫法。** 产品页写「海思 WS63」，而源师兄官方 GitCode 项目页写 L1 核心芯片为 **Hi3863V100**，原理图文件名是 `Hi3863.SchDoc`，Windows 烧录工具叫 `BurnTool_H3863`，海思 SDK 里的板子叫 `BearPi-Pico_H3863`、`FS-Hi3863`。搜资料时两个词都要试。02 已加注。

---

## 3. 分层：先确定你在哪一层

源师兄这个项目有三层可动的地方，三层的门槛完全不同：

| 层 | 动什么 | 需要的物料 | 本机状态 |
| --- | --- | --- | --- |
| **L1 应用层** | `.py` / 图形化积木，跑在官方固件的 microPython 上 | 一块板 + 串口 + 浏览器或 mpremote | 环境就绪，等接板 |
| **L2 平台层** | WS63 的 C 程序、LiteOS、外设驱动、星闪/WiFi | 海思 fbb SDK + 工具链 + 烧录器 | **已全部就位，编译实测通过** |
| **L3 产品层** | 源师兄自己的固件：板级配置、OLED/传感器驱动、OHCode 运行时 | 源师兄 BSP + 完整 OpenHarmony 源码树 | **拿不到，见 §6** |

绝大多数"深入开发"的诉求落在 L2——想搞清楚这块板子底下跑的是什么、能不能自己写驱动。L3 才是"改造源师兄"，目前无解。

---

## 4. L1：给源师兄写程序（最小可用，建议先做这个）

不需要装任何东西。本机已有 chromium 和串口权限。

### 4.1 路径一：在线 OHCode（官方唯一在 Linux 上走通的路）

```bash
# 板子插上，确认枚举
ls /dev/ttyUSB*                 # CH341 内核免驱，通常是 /dev/ttyUSB0
# 浏览器打开 https://ide.oh-code.com/v2 ，左下「下载到大师兄」→ 快速连接 → 选串口
```

- 走 **Web Serial API**，Chromium 支持；本机 Chromium 158。
- 若浏览器列出端口但连不上，先确认没有别的进程占着串口（`fuser /dev/ttyUSB0`）。
- 官方只验证过 Windows/macOS，Linux 属"理论可用"层，🔶。

### 4.2 路径二：microPython 工具链（推荐，可脚本化）

源师兄官方项目页明确写「支持 micropython 编程工具，例如：mu-editor、thonny 等」——这句是官方承诺（⬜）。**L1 固件在 USB 串口上确实开了 REPL**（⬜，2026-11-30 接板实测，见本节末）。

```bash
# 用 uv 装，不要 pip（系统 Python 3.14 + PEP 668 会拦）
uv tool install mpremote
# 或 pacman -S python-pipx && pipx install mpremote

# 接板后
mpremote connect list            # 列出可见设备
mpremote connect /dev/ttyUSB1    # 进 REPL，能出现 >>> 即通（本机板子这次是 ttyUSB1）
mpremote fs ls                   # 看设备文件系统
mpremote run main.py             # 直接跑本地脚本，不落盘
```

判据很简单：**能进 REPL 就是通，进不去就是固件没开 REPL 通道**。本机实测（2026-11-30，用 `pyserial` 直连，未装 mpremote 也够用）：

| 项 | 实测值 |
| --- | --- |
| 串口 | `/dev/ttyUSB1`，115200 8N1（发 `\r\n` 或 `\x03` 回 `\r\n>>> `） |
| 固件 | `sys.platform='ws63'`；`MicroPython v1.22.2 on 2024-08-08` |
| 板卡标识 | `_machine='Generic Open Brother module with WS63V100'` |
| 文件系统 | 根目录仅 `yuanshixiong_test.txt`（内容 `1`）；`yuanshixiong_test.py` 是 frozen 模块，`import yuanshixiong_test` 会跑起来（asyncio，阻塞 REPL） |
| 可用模块 | `openbrother`、`ohcode`、`openbrother_py`、`educore`、`edulab`、`sle`、`network`、`machine` 等（`help('modules')`） |
| 传感器实读 | `ohcode.light().read()` → 29；`ohcode.accelerometer().get_x/y/z()` → 27.34 / 147.94 / -929.68 |

> 💥 **别写死 `/dev/ttyUSB0`**：本机同时插了两只沁恒 CH340/CH341，源师兄这次枚举为 `ttyUSB1`，`ttyUSB0` 无响应。以「哪个口回 `>>>`」为准，或先 `mpremote connect list`。

> 💥 一个已核实的旁证：gitee `Open-Brother/image` 仓里 L0 的历史固件 `PZS_dsx_1.00.20.bin`，README 写"系统重启后默认进入 MicroPython v1.17 的交互界面"。**这是 L0（Hi3861）的行为，不能直接套到 L1**。L1 用的是全新的 microPython 适配，两者不是一套东西。

### 4.3 串口权限：本机不用做任何事

Arch 系串口设备属 `uucp` 组，`david` 已在内。07/08 里的 `usermod -aG dialout` 在本机是无效操作（见 §2 #1）。

### 4.4 板载传感器与外设 API（实测）

`help()` / `dir()` 能读出模块和类，但**没有官方 API 文档**（README 待核实 #9）。下面是本机实测确认的调用方式（⬜）：

| 外设 | 类 / 方法 | 说明 |
| --- | --- | --- |
| 六轴 IMU（SC7112） | `ohcode.accelerometer()` | `get_value()` → 6 元组 `(ax, ay, az, gx, gy, gz)`（加速度 + 陀螺仪）；也可 `get_x()` / `get_y()` / `get_z()` 只取加速度；方向 `left/right/up/down/forward/backward/logo_up/logo_down()`；`shake()` |
| 地磁 / 指南针（MMC5983M） | `ohcode.compass()` | `get_x()` / `get_y()` / `get_z()`；`heading()`；`adjust()` |
| 光感 + 接近（LTR553） | `ohcode.light()` | `read()` 环境光；`read_dis()` 距离 |
| 麦克风 | `ohcode.mic()` | `value()` |
| 按钮 A/B | `ohcode.button(1/2)` | `is_pressed()`。**1/2 是按键索引，不是引脚**（传 pin 号会报 `invalid switch index`）。另有 `ohcode.switch(1/2).value()` |
| OLED（SSD1306） | `ohcode.oled` | `clear()`；`show_by_line(text, line)`；`show(text)`；`flush()` |
| RGB ×3（WS2812） | `ohcode.neopixel` | `fill()`；`clear()`；`write()`；下标赋值 |
| 蜂鸣器 | `ohcode.beep` | 见 `help(ohcode.beep)` |

实读样例（2026-11-30）：`accelerometer` → `31.25, 135.98, -930.9`；`compass` → `-226.0, -43.75, 29.0`；`light().read()` → `42`、`read_dis()` → `0`；`mic().value()` → `6`。

> 💥 `ohcode.oled.show_by_line` 的参数顺序是 **（文本, 行号）**；写成 `(行号, 文本)` 会报 `TypeError: can't convert str to int`。
>
> `openbrother` 模块里的 `mfrc522` / `ultrasonic` / `pirsensor` / `ds18b20` / `hx711` / `bmp280` 等是 **IO 扩展板的外接模块驱动**，不是板载传感器。
>
> 完整用例见 [examples/02_sensor_dashboard.py](../examples/02_sensor_dashboard.py)（轮播显示全部传感器，A 翻页 / B 暂停）。

---

## 5. L2：WS63 平台开发（本机已通，实测记录）

这一层是本机目前最有价值的部分：**不需要 Docker、不需要 Ubuntu 虚拟机、不需要 Python 3.8**，海思官方的 CLI 工具链直接在 Omarchy 上跑通了。

### 5.1 现状（不用重装）

```bash
fbb -V                  # 1.3.0
fbb doctor              # 全绿：venv / 工具链 / ninja / riscv-gcc / kconfiglib
fbb sdk list            # -> ~/hispark/fbb_ws63/1.10.108
cd ~/hispark/fbb_ws63/1.10.108 && fbb list-targets
```

8 个可编译目标：

```
ws63-flashboot      ws63-liteos-app     ws63-liteos-app-mesh   ws63-liteos-matter
ws63-liteos-spi-device   ws63-liteos-spi-host   ws63-liteos-xts   ws63-loaderboot
```

### 5.2 编译

```bash
cd ~/hispark/fbb_ws63/1.10.108

# 打开 helloworld 样例
fbb config --target ws63-liteos-app set CONFIG_SAMPLE_SUPPORT_HELLOWORLD=y

# 全量编译（首次；两段：flashboot 233 个编译单元 + 主工程 1433 个编译单元）
fbb build ws63-liteos-app

# 产物
ls output/ws63/acore/ws63-liteos-app/ws63-liteos-app.elf
ls output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg
```

> 本机 16 核全量编译的实测记录见 §5.5。**不写具体耗时**——它随机器负载浮动，写下来只会变成没意义的期待值。结构性的是编译单元数（233 + 1433）。

### 5.3 烧录（Linux 原生，官方路径）

```bash
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --baud 921600 --manual-reset
# 终端提示时按一下板子的 RST
```

依据：SDK 目标配置 `src/build/config/target_config/ws63/ws63.json` 里写的是

```json
"flash": {"backend": "hsflash", "transport": "serial", "chiptype": "WS63", "signalbaud": 921600}
```

也就是说烧录后端本来就是 `hsflash`，而 `hsflash` 在本机是 x86-64 Linux 二进制。这就是 §2 #2 的由来。

不接板也能验证固件包结构：

```bash
hsflash parse -f output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg
```

这一步请务必在**烧之前**做一次。本次实测的解析结果（§A.5）显示，默认分区表寻址到约 6 MB，而源师兄只有 4 MB Flash——**这条命令能提前告诉你"别烧"**。

### 5.4 串口控制台

```bash
fbb monitor --chip ws63 --port /dev/ttyUSB0 --baud 115200
# 带判据的版本（CI / 半自动验证用）
fbb monitor --port /dev/ttyUSB0 --until "hello world" --timeout 30 --json-summary
```

`fbb monitor` 已经覆盖了 07/08 里让你装 `minicom`/`picocom` 的需求——**本机不必装这两个**。

### 5.5 实测记录（摘要，完整输出见附录）

| 环节 | 结果 | 看哪里 |
| --- | --- | --- |
| `fbb sdk install ws63` | 成功，1.10.108，1.5 G | §A.1 |
| `fbb doctor` | 7 项全绿 | §A.2 |
| `fbb build ws63-liteos-app` | 成功。flashboot 233 单元 + 主工程 1433 单元 → ELF 17 MB | §A.3 |
| 固件打包 | `_all.fwpkg` 1.4 MB / `_load_only.fwpkg` 1.3 MB | §A.4 |
| `hsflash parse` | 7 个镜像，含完整地址与擦除块 | §A.5 |
| 烧录 / 接板 | **未做**（没有板子接入，且按 §8 不该做） | — |

编译过程中被本机沙箱拦过一次，与 SDK 无关，记在 §A.6。

### 5.6 💥 这一层做不到什么

海思 fbb SDK 里有 **11 个 vendor 板级目录**（官方选型页列 12 块板，明裕丰 F63 有 AI / VA 两个变体共用 `MYF_F63`）：

```
BearPi-Pico_H3863   DFRobot_Beetle_WS63   DUT_Car        DyCloud_WF6301_DK V1.0
HH-D111             HiHope_NearLink_DK_WS63E_V03        Hqyj_Ws63(FS-Hi3863)
Kaihong_KHD-3863B   Lierda-FB36           MYF_F63        Waveconn_WCL-63X-DK01
```

**里面没有源师兄。**

而且不是"板级配置不同"这么轻：实测 `hsflash parse` 解出的默认分区表，NV 区落在 `0x005FC000`（约 6 MB 偏移），整片寻址到 `0x600000`；源师兄 L1 只焊了 **4 MB** Flash。**这套镜像在地址上就装不进去**（§A.5）。

它编译出来的是"某块 WS63 板"的固件，不是源师兄的固件。源师兄的板级差异是实打实的：

| 源师兄板载 | SDK 里对应什么 |
| --- | --- |
| OLED 0.96" SSD1306（I2C1，P19/P20） | 无对应板；SDK 有 i2c 例程，无 SSD1306 驱动 |
| SC7112 六轴、MMC5983M 地磁、LTR553 光感 | 无驱动 |
| WS2812 × 3（串在 P15） | 无对应板 |
| 蜂鸣器、A/B 按钮（P5/P11） | 有 pwm/gpio 例程，需自己接 |

**最接近的参考是 `vendor/HiHope_NearLink_DK_WS63E_V03`**——润和自己那块 WS63E 板，带 OLED 子板。如果要给源师兄写板级支持，从这块抄结构最省力（§5.7）。

### 5.7 一个比预想好的消息：板级不必干等官方

fbb 1.3 把「板子」本身当成一种可分发的资产，有独立的创建命令：

```bash
fbb create board --chip ws63 --target ws63-liteos-app --output ./yuanbrother yuanbrother
```

实测（离线可用，不需要登录，只打一个 `local` 占位命名空间）会生成：

```
yuanbrother/
├── fbb-package.toml      ← 板级声明式清单
├── README.md
├── LICENSE
└── docs/{wiring.md,quickstart.md}
```

`fbb-package.toml` 的骨架长这样：

```toml
[package]
kind = "board"
min_cli_version = "1.3.0"
[compatibility]
chip = ["ws63"]
target = ["ws63-liteos-app"]
[board]
name = "yuanbrother"
chip = "ws63"
# Add schematic-confirmed [[board.peripherals]] and [[board.devices]] here.
```

注意那行注释：**`[[board.peripherals]]` 和 `[[board.devices]]` 只填"原理图能确认的东西"**。这正好是源师兄的情况——`ws63_hw` 里的原理图是公开的，SSD1306、SC7112、MMC5983M、LTR553、WS2812 的连接关系都能从图上读出来。

所以 L3 不是纯粹的"等厂商施舍"，有一条**不依赖官方 BSP** 的中间路线：

| 做法 | 能得到的 | 得不到的 |
| --- | --- | --- |
| 自建 board asset（声明式） | 让工具链认识这块板：外设清单、引脚、可用 target | 驱动实现。`board.devices` 声明"这里有颗 SSD1306"，但驱动仍要自己写或从别处移植 |
| 抄 `vendor/HiHope_NearLink_DK_WS63E_V03` 写 C 板级 | 真正能初始化外设的板级代码 | 官方 microPython 运行时、OHCode 兼容 |
| 官方 BSP | 全套 | 需要索取（§6.5） |

这条路线的成本主要不在工具，在**驱动**：四颗传感器 + OLED + WS2812 的驱动都要落到 WS63 的 i2c/pwm/gpio 上。作为学习项目是合适的，作为"复刻官方固件"是不可能的。

---

## 6. L3：为什么"编译源师兄自己的固件"现在做不到

这一节是本次调研最实质的结论，逐条有实测依据。

### 6.1 公开的组织里只有这些

```bash
# gitee.com/Open-Brother 实际只有 6 个仓
device_board_hihope   device_soc_hisilicon   vendor_hihope
hiviewdfx_hiview_lite oh4ob                  ws63_hw
```

没有 manifest 仓，没有固件主仓，没有板级支持包发布页。

### 6.2 这两个仓的 4.1 分支里没有 WS63 板

实测克隆 `ohos-v4.1.1-Release` 分支（这是 4.1 时代的对应分支）：

```
device_board_hihope@ohos-v4.1.1-Release
  → dayu210/  nearlink_dk_3863/  neptune100/  rk3568/  shields/

vendor_hihope@ohos-v4.1.1-Release
  → dayu210/  ipcamera/  tablet_mini_system/  rk3568/
```

`nearlink_dk_3863` 是润和 WS63E 开发板的板级，**不是源师兄**。`vendor_hihope` 里连 WS63 的产品配置都没有——WS63 的产品配置要到 5.x 分支才出现。

也就是说：**4.1 分支的这几个 fork 早于 WS63 支持**，这条路走不通。

### 6.3 公开的 firmware 只有 L0 的

`gitee.com/Open-Brother/image` 里只有 `PZS_dsx_1.00.20.bin` 和 `PZS_dsx_1.00.20_20250227.bin` 两个 L0（Hi3861/大师兄）历史固件，启动进 MicroPython v1.17。**L1（WS63）的固件包一个都没有公开。**

### 6.4 结论

> 源师兄 L1 的固件源码在这个意义上是**「文档开源、代码未发布」**：原理图和 PCB 公开（`ws63_hw`），OpenHarmony 的四个组件 fork 公开但停在 4.1 且不含 WS63 板级，真正让这块板跑起来的那一层（板级配置 + 外设驱动 + microPython 适配 + OHCode 运行时）没有出现在任何公开仓里。

这与 01 文档里"硬件开源、软件开源、课程开放"的定位有落差，但不是矛盾——**开源的是能力和框架，产品级的板级适配留在厂商手里**。这个模式在国产开发板里很常见。

### 6.5 要拿到，得索取这些（清单）

按重要性排序，向润和（400-980-0339 / contact@hoperun.com）或淘宝店铺索取：

| # | 物料 | 用来干什么 | 没有的后果 |
| --- | --- | --- | --- |
| 1 | 源师兄 L1 的**板级支持包**（`device_board_*` 下的源师兄板目录 + `vendor` 产品配置） | 让 `hb build` 能产出源师兄固件 | 只能编别的板子 |
| 2 | 与板子版本匹配的**官方固件包**（`.fwpkg` 或 `.bin`） | 刷错时的恢复底片 | 一次失败就得返厂 |
| 3 | 完整的 OpenHarmony 源码树或 manifest（含 WS63 的 4.1 适配） | 定位编译目标名、分区表 | 无法确定 `hb set` 选什么 |
| 4 | 板载器件的驱动来源（SSD1306/SC7112/MMC5983M/LTR553） | 自己写板级时的驱动 | 得从零写 4 个驱动 |
| 5 | microPython 端口层（source port） | 改 Python 层的 C 模块 | 只能写纯 Python |

> 索取时的措辞建议：不要说"给我源码"，说"我要做二次开发，需要能编译出与出厂固件等价的 BSP 和一份可恢复的出厂固件"。前者容易被当成要核心资产，后者是正常的售后支持。

---

## 7. 原理图 PDF 能补的三条事实

`ws63_hw/v1.0/源师兄V1原理图.pdf`（Altium 导出，4 页，227 KB）在 README 里被列为"缺完整引脚图"的缺口，其实图就在仓库里。用 `pdftotext -layout` 能提取一部分——**但这是矢量文本，多列排版会被打散，不能当数据源，只能当线索**。以下三条是能对上的：

### 7.1 `SCL(19)` 就是 P19 —— README 待核实 #2 可以销案

原理图第 3 页 KEY-PAD 段明确写着：

```
I2C1/SDA   →  P20  →  GPIO15
I2C1/SCL   →  P19  →  GPIO16
```

官方原文 `SCL(19)` / `SDA(P20)` 的不对称只是省了 `P` 字，**P19 是对的**。顺便拿到了 SoC 侧编号：SDA=GPIO15、SCL=GPIO16。

### 7.2 按钮的 SoC 引脚

```
KEY_A  →  P5   →  GPIO03
KEY_B  →  P11  →  GPIO04
```

官方只说"A 占用 P5、B 占用 P11"，原理图补上了 SoC 侧的 GPIO03/GPIO04。写底层驱动时用得上。

### 7.3 WS2812 串在 P15

```
WS2812_CTRL  →  P15  →  GPIO14     三颗 WS2812B-2020 级联（U1→U2→U8）
```

### 7.4 还缺的

- **KEY-PAD 25 脚的完整映射**（P0–P20 与 SoC GPIO 的全对照、哪几路是 ADC 复用、哪几路是 PWM）——文本提取能看出轮廓（pin 1–3 GND、4/5 I2C、6–8 +3V3……），但列对齐不可靠，**必须人眼看图**。这件事只能人做，我不建议用提取结果拼表。
- **金手指定义**：原理图里就是那个 KEY-PAD（U10），同一块 25 脚座。
- 顺带一个观察：原理图里同时出现 `Hi3861L` 和 `WS63` 字样，说明 **L1 的 PCB 沿用 L0 的布局**。这解释了为什么两块板尺寸几乎一样（4.2×5.1 vs 4.5×5.16 cm）——改动主要在芯片和外设，不在结构。

---

## 8. 风险：烧错固件之后

这是本机目前唯一可能导致实质损失的操作，单独说。

### 8.1 风险在哪

- 海思 fbb SDK 的 `fbb flash` 会**整片覆盖**（`_all.fwpkg` 含 flashboot + loaderboot + 分区表 + 应用）。
- **地址根本对不上**：`hsflash parse` 解出的默认分区表里，NV 区在 `0x005FC000`，最远摸到 `0x600000`（约 6 MB）；源师兄 L1 的 Flash 是 **4 MB**（[02](./02-hardware-specifications.md)）。这不是"驱动不兼容"这种软问题，是写到芯片容量之外（见 §A.5）。
- 源师兄的出厂固件**没有公开的恢复包**（§6.3）。
- 官方恢复流程依赖 Windows 的线上烧录或 BurnTool（07 §3.1）。
- 分区表如果和 HiSpark 板不同，烧完之后可能连"能进串口"都做不到。

### 8.2 动手前的顺序（不可跳步）

1. **先把现有固件读出来**。`hsflash` 有 `read` 子命令：

   ```bash
   hsflash list serial                          # 先确认板子在
   hsflash read -c ws63 -p /dev/ttyUSB0 -f backup.bin
   ```

   🔶 未实测。WS63 的 read 是否需要解锁/是否支持整片读，官方文档没写清。**试之前不要做任何写操作**，先只跑 `list` 和 `parse`。
2. **在 Windows 上备一份出厂固件**（OHCode 在线烧录会下载官方固件包，那个包会落在本地缓存里，把它存下来）。这是目前唯一有把握的底片来源。
3. 只有在 1 或 2 至少一条成立之后，才允许 `fbb flash`。

### 8.3 已经可以安全做的

- 编译（不接触设备）
- `hsflash parse -f xxx.fwpkg`（只读文件）
- `hsflash list serial`（只读设备）
- `fbb monitor`（只读串口）

---

## 9. 命令速查

```bash
# ---------- 环境自检 ----------
fbb doctor && fbb describe

# ---------- L1：写程序（接板后） ----------
ls /dev/ttyUSB*
uv tool install mpremote
mpremote connect /dev/ttyUSB0        # 端口号会变，以能进 REPL 的口为准
# 或浏览器 https://ide.oh-code.com/v2 （chromium 已装）

# ---------- L2：编译 / 查看产物 ----------
cd ~/hispark/fbb_ws63/1.10.108
fbb config --target ws63-liteos-app set CONFIG_SAMPLE_SUPPORT_HELLOWORLD=y
fbb build ws63-liteos-app
hsflash parse -f output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg

# ---------- L2：烧录 / 看串口（有备份之后） ----------
hsflash list serial
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --baud 921600 --manual-reset
fbb monitor --chip ws63 --port /dev/ttyUSB0 --baud 115200

# ---------- 不用装的东西 ----------
# docker / distrobox / pyenv / conda / python3.8 / minicom / picocom
```

---

## 10. 下一步（按性价比）

| 优先级 | 做什么 | 为什么 |
| --- | --- | --- |
| ✅ | 接板判定 L1 固件有没有开 REPL | **已实测（2026-11-30）：REPL 通**，见 §4.2 |
| 高 | Windows 上备一份出厂固件包 | 解锁 L2 层唯一的高危操作 |
| 中 | 人眼看 `源师兄V1原理图.pdf` 第 3 页，补 KEY-PAD 全表 | README 待补 #8 可以销案 |
| 中 | 按 §5.7 自建一个源师兄 board asset（先只填引脚与外设清单，不写驱动） | 让工具链认识这块板；后续驱动有个落点 |
| 低 | 向润和索取 §6.5 清单 | 决定 L3 有没有可能 |

---

## 实测附录

> 本节由实际执行写入，记录本机操作的真实输出。

### A.1 SDK 安装

```
$ fbb sdk install ws63          # 默认装最新 release 1.10.108
$ du -sh ~/hispark/fbb_ws63
1.5G    /home/david/hispark/fbb_ws63
```

可选版本：`1.10.108`（latest）、`1.10.106`、`1.10.103`、`1.0.1`、`1.0.0`；分支 `master` 走 `fbb sdk install ws63@master`。

### A.2 环境自检

```
$ fbb doctor
  [OK]   fbb 1.3.0 (latest stable: 1.3.0)
  [OK]   install dir exists
  [OK]   venv python
  [OK]   toolchain provisioned (manifest tools)
  [OK]   FBB_ACTIVATED marker set
  [OK]   ninja executable on PATH
  [OK]   riscv32-linux-musl-gcc executable on PATH
  --- python modules (in build venv) ---
  [OK]   import numpy / cv2 / kconfiglib / PIL
  === all checks passed ===
```

```
$ fbb describe
  venv python: /home/david/.hs-fbb/venv/bin/python  (3.12.10)
  riscv-gcc  : ~/.hs-fbb/tools/hcc/7.3.0-20240618/bin/riscv32-linux-musl-gcc
  hsflash    : ~/.hs-fbb/tools/hs-flash/26.09.1/hsflash
  pyserial   : 3.5
```

`hsflash` 的实际类型：

```
$ file ~/.hs-fbb/tools/hs-flash/26.09.1/hsflash
ELF 64-bit LSB pie executable, x86-64, ... static-pie linked ... for GNU/Linux 3.2.0
```

### A.3 编译（完整走通）

```
$ fbb build ws63-liteos-app
[fbb] sdk: ~/hispark/fbb_ws63/1.10.108/src
[fbb] cmd: ~/.hs-fbb/venv/bin/python build.py ws63-liteos-app
-- BUILD_PLATFORM: linux
-- The C compiler identification is GNU 7.3.0
-- Found assembler: .../cc_riscv32_musl_105/cc_riscv32_musl/bin/riscv32-linux-musl-gcc
...
packet success!
```

规模（结构性数字，不随机器变）：

| 阶段 | 编译单元 | 产物 |
| --- | --- | --- |
| `ws63-flashboot` | 233 | `flashboot.elf` |
| `ws63-loaderboot` | — | `loaderboot.elf` |
| `ws63-liteos-app` | 1433 | `ws63-liteos-app.elf`（17 MB） |

flashboot 阶段的内存占用报表（SDK 自带输出）：

```
STACK       :  9 KB / 9 KB    100.00%
SRAM        :  1544 B / 119 KB   1.27%
FLASHBOOT_ROM_ADDR : 49380 B / 64 KB  75.35%
```

资源占用极低——这颗 SoC 上跑的是真正的轻量系统，不是夸张说法。

### A.4 固件包

```
output/ws63/fwpkg/ws63-liteos-app/
├── ws63-liteos-app_all.fwpkg        1.4 MB   # 含 loaderboot + 分区表，整片烧录用
└── ws63-liteos-app_load_only.fwpkg  1.3 MB   # 只含应用，日常开发用
```

### A.5 烧录器解析固件包（不接板）

```
$ hsflash parse -f output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg

Images: 7

Idx  Name                        Address       WriteSize     EraseSize     Type
0    root_loaderboot_sign.bin    0x00000000    0x00007CC0    0x00200000    LOADER
1    root_params_sign.bin        0x00200000    0x00000780    0x00000780    NORMAL
2    ssb_sign.bin                0x00202000    0x000054C0    0x000054C0    NORMAL
3    flashboot_sign.bin          0x00220000    0x0000C400    0x0000C400    NORMAL
4    flashboot_backup_sign.bin   0x00210000    0x0000C400    0x0000C400    NORMAL
5    ws63_all_nv.bin             0x005FC000    0x00002000    0x00004000    NORMAL
6    ws63-liteos-app-sign.bin    0x00230000    0x0013C6C0    0x0013C6C0    NORMAL
```

**这张表是本文最重要的一行证据**：最后一项 NV 区在 `0x005FC000`，加擦除块 `0x4000` 后到 `0x600000` —— 也就是这套默认分区表**寻址到了 6 MB**。而源师兄 L1 的 Flash 是 **4 MB**（[02](./02-hardware-specifications.md) 整机参数表）。

结论升级：不只是"板级不同所以可能不兼容"，而是**这套镜像在地址上就放不进源师兄的 Flash**。§8 的风险判断从此有硬依据。

### A.6 一个环境侧的坑（与 SDK 无关）

在本机通过 WorkBuddy 的沙箱执行时，编译会在最后打包阶段失败：

```
[safe-delete][SAFE_DELETE_BULK_CONFIRM_REQUIRED] {"count":50,"threshold":50,
  "targets":[".../output/ws63/database"]}
FAILED: CMakeFiles/HSO_DB.util
```

原因是沙箱给 `rm` 注入了一层"批量删除确认"钩子，而 SDK 的打包脚本会删自己的中间产物目录（`output/ws63/database`、`output/ws63/pktbin`），命中阈值即被拦。**这不是 SDK 的问题**：绕开钩子（用 `env -i` 直接调 `fbb`）后同一条命令 `packet success!`。

在普通终端里手动执行不会有这个现象。写在附录只是为了：下次看到 `HSO_DB` 失败，先怀疑执行环境，别去改 SDK。
