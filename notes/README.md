# 源师兄 青少年开发版 资料汇编

研究对象：**源师兄（信创版 / L1）** 青少年编程教育开发板，由润和软件（HopeRun，hoperun.com）推出。

> **整理时间**：2026-11-14；**最近更新**：2026-11-30。官方页面核对时间同整理时间。
> **资料主要来源**：hoperun.com 产品页、源师兄官网 w2.oh-code.com、Gitee Open-Brother 开源组织、GitCode 项目页、海思 / 润和 WS63 SDK 文档、社区实践。

## 阅读前必看：本套资料分三类，可信度不同

| 类别 | 文件 | 性质 | 使用建议 |
| --- | --- | --- | --- |
| **官方摘录** | 01–06 | 照录官方页面，可逐条回查 | 可直接当事实引用。官方页面之间自相矛盾处，已就地加注说明 |
| **工程推断** | 07–08 | 官方文档 + 社区实践 + 本人推断混合；命令多转述自他处文档 | **执行前先看 ⬜ / 🔶 标记**，🔶 的条目按"待验证"对待 |
| **实测** | 09 | 在 Arch 系 Linux 上真跑过的结果 | 可直接信；换机器需重测 |

标记约定：⬜ 已核实（有出处或实测）｜🔶 待实测 / 待确认｜💥 已知陷阱

一处事实改了不止动一处——同一内容可能在两个文件里各写一遍，见文末「重复维护点」。

## 目录

| 文件 | 性质 | 内容 |
| --- | --- | --- |
| [01-product-overview.md](./01-product-overview.md) | 摘录 | 项目背景、产品定位、生态与发起方、芯片国产化清单 |
| [02-hardware-specifications.md](./02-hardware-specifications.md) | 摘录 | 完整参数表、传感器/通信规格、L0/L1 对比 |
| [03-features-and-examples.md](./03-features-and-examples.md) | 摘录 | 各模块说明 + 对应官方示例 |
| [04-pinout-and-notes.md](./04-pinout-and-notes.md) | 摘录 | GPIO/ADC/PWM/I2C/UART 引脚分配与冲突说明 |
| [05-software-and-programming.md](./05-software-and-programming.md) | 摘录 | OHCode、microPython、C、固件与驱动、烧录 |
| [06-resource-links.md](./06-resource-links.md) | 摘录 | 官网、开源仓库、下载、社区入口（**链接的单一来源**） |
| [07-linux-development-guide.md](./07-linux-development-guide.md) | 推断 | 在 Linux 上编程/编译/烧录的完整方案、命令与坑 |
| [08-archlinux-environment-setup.md](./08-archlinux-environment-setup.md) | 推断 | Arch 专用：Docker/Distrobox 与原生环境、Python 3.8/3.9、烧录 |
| [09-local-environment-setup.md](./09-local-environment-setup.md) | **实测** | Arch 系 Linux 实测基线、三层路线取舍、源师兄固件为何编不出来、烧录风险 |
| [examples/](../examples/) | 示例 | 跑在板载 microPython 上的示例代码（`01_hello_world.py` 起） |

> 07–08 是转述，**09 是实测**。三者冲突时以 09 为准；09 §2 列了全部五处出入。

## 一句话总结

源师兄是一款面向中小学信息科技/AI 教育的国产自主可控微型计算机：海思 WS63 + OpenHarmony 4.1，板载 OLED、六轴陀螺仪、地磁、光感、麦克风、蜂鸣器、3 颗 RGB 灯，支持 WiFi-6、BLE、星闪（NearLink），可用图形化 / Python / C 编程。

## 版本区分

- **源师兄 L0（大师兄）**：海思 Hi3861V100，4.5 × 5.16 cm，集成离线语音识别、温湿度、OLED、光感，配 PZstudio 图形化/Python 软件。
- **源师兄 L1（信创版，本资料重点）**：海思 WS63，4.2 × 5.1 cm，升级 WiFi-6、星闪、更完善的 microPython，官方编程软件 OHCode。

> 详细逐项对比见 [02-hardware-specifications.md](./02-hardware-specifications.md) 末尾表格。本节只是速览，**改数字时两处都要动**。

## 待核实 / 待补清单

| # | 事项 | 现状 | 位置 |
| --- | --- | --- | --- |
| 1 | PWM 到底是 5 路还是 6 路 | 官方正文写 5 路、引脚表列 6 个，冲突未解 | [04](./04-pinout-and-notes.md) 注 1 |
| 2 | ~~I2C SCL 是否为 P19~~ | ~~推为 P19~~ **已销案**：原理图 KEY-PAD 明确 `I2C1/SCL → P19 → GPIO16` | [09](./09-local-environment-setup.md) §7.1 |
| 3 | GPIO 11 路 vs 产品页"9 个 GPIO" | 两个官方页面口径不同，已取 11 路（9 路非复用） | [02](./02-hardware-specifications.md) ※ |
| 4 | 麒麟 / 统信离线版是否真能拿到 | 官网承诺、下载页无，需走客服渠道 | [05](./05-software-and-programming.md) |
| 5 | "家用温湿度计"示例归属 | L1 无温湿度传感器，疑为 L0 或首页混排 | [06](./06-resource-links.md) |
| 6 | 烧录工具能否烧源师兄官方固件 | 两条链路（`ws63flash` / 海思 `hsflash`）均只验证过 WS63 LiteOS `.fwpkg`；**且无出厂包可回退** | [09](./09-local-environment-setup.md) §8 |
| 7 | ~~源师兄 BSP 与 NearLink DK 3863 是否一致~~ | ~~未确认~~ **已确认为"不一致，且不存在"**：公开仓 4.1 分支无 WS63 板级，源师兄板级未发布 | [09](./09-local-environment-setup.md) §6 |
| 8 | 完整引脚图 / 金手指定义 | **部分**：`ws63_hw` 里就有原理图 PDF（KEY-PAD 25 脚）。已读出 3 条（I2C、A/B 键、WS2812），全表需人眼看图 | [09](./09-local-environment-setup.md) §7 |
| 9 | microPython 库与 API 文档入口 | REPL **已实测可用**（115200，MicroPython v1.22.2）；官方 API 文档入口仍**缺**，但已用 `help()` / `dir()` 实测出板载外设调用清单 | [09](./09-local-environment-setup.md) §4.2、§4.4 |
| 10 | IO 扩展板引脚定义、整机功耗 | **缺** | 待补 |
| 11 | 海思 fbb SDK 的固件能否在源师兄上启动 | **实用结论已明确：不要试**。默认分区表寻址到 ~6 MB，源师兄 Flash 仅 4 MB，地址上就装不进去 | [09](./09-local-environment-setup.md) §8.1、§A.5 |

## 重复维护点（改一处会漂移）

- **L0/L1 对比**：本节 ＋ [02](./02-hardware-specifications.md) 末尾表格
- **官方示例链接**：[03](./03-features-and-examples.md) 正文 ＋ [06](./06-resource-links.md)，以 06 为准
- **I2C / 串口 / GPIO 引脚号**：[02](./02-hardware-specifications.md) 接口资源表 ＋ [04](./04-pinout-and-notes.md)，以 04 为准（原理图见 09 §7）
- **"官方烧录仅 Windows"**：[07](./07-linux-development-guide.md) §0 表 ＋ §5 ＋ [08](./08-archlinux-environment-setup.md) §4.4。**注意要拆成两句**：源师兄官方工具（OHCode/BurnTool）确实只有 Windows；海思 fbb 链路的 `hsflash` 是 Linux 原生。见 [09](./09-local-environment-setup.md) §2
- **串口用户组**：[07](./07-linux-development-guide.md) §1.1、§3.1 ＋ [08](./08-archlinux-environment-setup.md) §4.2。Debian 系 `dialout`、Arch 系 `uucp`，别写成一个
- **串口设备号**：[07](./07-linux-development-guide.md) §1.1、§3.1 ＋ [08](./08-archlinux-environment-setup.md) §4.2 ＋ [09](./09-local-environment-setup.md) §4.2。端口号会变，别写死 `/dev/ttyUSB0`
- **Python 3.8 是否为硬门槛**：只对润和 OH-SDK + `hb` 成立，fbb 路线不成立。见 [07](./07-linux-development-guide.md) §5、[08](./08-archlinux-environment-setup.md) §6
- **仓库 slug**：[06](./06-resource-links.md) 是唯一来源；实际无 `ws63_` 前缀、`oh4ob` 小写
