# 源师兄 L1 资料汇编

研究对象：**源师兄（信创版 / L1）** 青少年编程教育开发板 —— 海思 WS63（= Hi3863V100）+ OpenHarmony 4.1，由润和软件（HopeRun）推出。

本仓是**资料汇编**，不是固件仓、也不是代码仓。目标：把散在官网、开源仓、SDK 文档和社区实践里的信息，按可信度分层整理成一套可回查、可实测的笔记。**内容以 Linux 为主线**：07 是通用 Linux 方案，08 是 Arch 系细节，09 是实测基线。

## 先读这三个

| 文件 | 作用 |
| --- | --- |
| [notes/README.md](notes/README.md) | 总索引：文件地图、可信度分层、待核实清单、重复维护点 |
| [notes/09-local-environment-setup.md](notes/09-local-environment-setup.md) | Linux（Arch 系）实测基线与方案 |
| [AGENTS.md](AGENTS.md) | 给 AI 助手的编辑约定与红线 |

## 文件地图

| 文件 | 性质 | 内容 |
| --- | --- | --- |
| [01](notes/01-product-overview.md) – [06](notes/06-resource-links.md) | **官方摘录** | 产品、参数、功能、引脚、软件、资源链接；可逐条回查 |
| [07](notes/07-linux-development-guide.md)、[08](notes/08-archlinux-environment-setup.md) | **工程推断** | Linux / Arch 上的环境搭建、编译、烧录 |
| [09](notes/09-local-environment-setup.md) | **实测** | Arch 系 Linux 上真跑过的基线、编译/烧录链路、板载外设 API、风险与缺口 |
| [examples/](examples/) | **示例代码** | 跑在板载 microPython 上，如 [01_hello_world.py](examples/01_hello_world.py) |

## 标记约定

⬜ 已核实（有出处或实测）｜🔶 待实测 / 待确认｜💥 已知陷阱。

**三类资料冲突时以 `09` 为准**，分层理由见 [notes/README.md](notes/README.md)。

## 一句话现状

**Linux 是 WS63 开发的主力平台。** 在 Arch 系 Linux 上（实测基线见 [09](notes/09-local-environment-setup.md)），WS63 开发链路已经可用：`fbb` 1.3.0 + `fbb_ws63` 1.10.108 编译通过；源师兄板子接上后串口 REPL 可访问（115200，`MicroPython v1.22.2`）。

但**源师兄自己的固件（板级 + 外设驱动 + microPython 适配）没有公开**，所以这块板子还不是一台「源师兄开发机」。详见 [09 §6](notes/09-local-environment-setup.md)。

板载传感器（SC7112 六轴、MMC5983M 地磁、LTR553 光感、麦克风）与 OLED / RGB / 蜂鸣器的调用 API 已实测整理在 [09 §4.4](notes/09-local-environment-setup.md)。

> ⚠️ **烧录风险**：海思 fbb 的默认分区表寻址到约 6 MB，而源师兄 Flash 只有 4 MB，且**没有公开的恢复包**。拿到可恢复的出厂固件之前，不要拿源师兄当 WS63 开发板烧。见 [09 §8](notes/09-local-environment-setup.md)。

## 资源链接

以 [notes/06-resource-links.md](notes/06-resource-links.md) 为**单一来源**（官网、Gitee / GitCode 仓库、官方示例、下载页）。其他文件只引用、不复制。

## License

以 [GNU General Public License v3.0](LICENSE)（GPL-3.0-or-later）发布。
