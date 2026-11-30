# AGENTS.md

给在本仓工作的 AI 助手：这里的文件是**资料笔记**，不是产品代码。请按下面的约定读写。

## 这个仓是什么

源师兄 L1（海思 WS63 + OpenHarmony 4.1）的资料汇编。所有事实分三级，**可信度不同**：

| 级别 | 文件 | 怎么对待 |
| --- | --- | --- |
| 官方摘录 | `notes/01` – `notes/06` | 照录官方页面，可当事实引用；官方自相矛盾处就地加注 |
| 工程推断 | `notes/07` – `notes/08` | 官方文档 + 社区实践 + 推断混合；执行前先看标记 |
| 本机实测 | `notes/09` | 在 `omarchy-titan` 上真跑过；可直接信 |

**三者冲突时以 `notes/09` 为准。** 标记：⬜ 已核实｜🔶 待实测｜💥 已知陷阱。

## 编辑约定

1. **不要凭记忆改数字。** 参数、引脚、链接一律回查官方页或实测；不确定就标 🔶，不要写成肯定句。
2. **改一处会漂移。** 同一内容常在两处各写一遍（L0/L1 对比、I2C/串口/GPIO 引脚号、官方示例链接、「烧录仅 Windows」、串口用户组名、仓库 slug……）。**先读 [notes/README.md](notes/README.md) 的「重复维护点」清单**，一次改全。
3. **链接以 `notes/06` 为唯一来源。** 其他文件只引用 06，别复制粘贴 URL。
4. **仓库 slug 按实际核对**：`Open-Brother` 下是 `device_soc_hisilicon`、`vendor_hihope`、`device_board_hihope`、`oh4ob`（小写）、`ws63_hw`、`hiviewdfx_hiview_lite`，**没有 `ws63_` 前缀**。
5. **「官方烧录仅 Windows」要拆成两句**：源师兄 OHCode / BurnTool 确实只有 Windows；海思 fbb 的 `hsflash` 是 Linux 原生。别混为一谈。
6. **串口用户组**：Arch / Omarchy 是 `uucp`，Debian / Ubuntu 才是 `dialout`。本机甚至不存在 `dialout` 组。
7. **WS63 = Hi3863** 是同一颗芯片的两种叫法，搜资料时两个词都要试。
8. 语言用**中文**，保持现有表格与「注」的写法；**别把推断写成官方口吻**。

## 硬件访问（本机实测）

- 板子插上后是**沁恒 CH340/CH341**，枚举为 `/dev/ttyUSB*`；**端口号会变**（本机同时插了两只，板子这次是 `/dev/ttyUSB1`）。别写死，用「哪个口回 `>>>`」判断，或 `mpremote connect list`。
- REPL：115200 8N1，发 `\r\n` 或 `\x03` 回 `>>>`。固件 `MicroPython v1.22.2`，`sys.platform='ws63'`。
- 可用模块：`openbrother`、`ohcode`、`machine`、`network`、`sle` 等；传感器实读通过（`ohcode.light()`、`ohcode.accelerometer()`）。
- **板载外设 API 已实测整理在 [`notes/09`](notes/09-local-environment-setup.md) §4.4**（传感器、OLED、RGB、蜂鸣器）。写示例时以它为准。
- 💥 `ohcode.oled.show_by_line(text, line)` 参数顺序是**文本在前、行号在后**；写反会报 `TypeError`。
- 探测保持**只读**即可。

## 红线（不要做）

- 🚫 **不要对源师兄执行 `fbb flash` / `hsflash write` / `ws63flash`。** 默认分区表寻址约 6 MB > 源师兄 4 MB Flash，且**无公开恢复包**，一次失败可能返厂。详见 [09 §8](notes/09-local-environment-setup.md)。
- 🚫 不要擅自改系统配置、装/删软件、动 `~/.config` 或 `/etc`。
- 🚫 不要把未实测的东西标成 ⬜。

## 收尾

- 本仓没有构建 / 测试，改动都是文档。**提交前重读 diff**，确认与 07 / 08 / 09 不矛盾、没引入新的重复维护点。
- 需要记结论就更新 `notes/09` 或 `.workbuddy/memory/`（后者已被 gitignore）。
