# 03 功能特点与官方示例

来源：w2.oh-code.com/features/

> 本文每个模块只配 1–2 个代表性示例；**完整链接清单以 [06-resource-links.md](./06-resource-links.md) 为准**（新增/改名时只改 06，再回来对齐这里）。

## OLED 屏（0.96 寸）

- 可显示 5 行，每行 10 个汉字 / 21 个字母（不分大小写；中文标点占 1 个汉字位置，空格占 1 个字母位置）。
- 示例：
  - 您好，中国：https://w2.oh-code.com/hello-china/
  - 小徽章：https://w2.oh-code.com/xiao-wei-zhang/

## 按钮

- OLED 屏左右各有 A 键、B 键，可检测只按一个按钮或两个按钮同时按下。
- 示例：门铃 https://w2.oh-code.com/men-ling/

## RGB 灯

- 3 颗可编程 RGB 灯（WS2812），修改 R/G/B 色值实现幻彩效果。
- 示例：可爱的夜灯 https://w2.oh-code.com/ke-ai-ye-deng/

## 麦克风

- 作为传感器测量环境音量。
- 示例：声控灯 https://w2.oh-code.com/sound-light/

## 光线传感器（LTR553）

- 测环境光强度，也可测距（前方障碍物到传感器距离）。
- 示例：光感路灯 https://w2.oh-code.com/auto-road-light/

## 蜂鸣器

- 播放音效/音乐或提示音。
- 示例：安全报警器 https://w2.oh-code.com/anquan_baojingqi/ ；门铃 https://w2.oh-code.com/men-ling/

## 六轴陀螺仪（SC7112）

- 位于背面左侧，检测姿态及加速度，实现振动、朝向、旋转方向等检测。
- 示例：安全报警器 https://w2.oh-code.com/anquan_baojingqi/

## 地磁传感器（MMC5983M）

- 位于背面，检测环境各方向磁力强度，可实现指南针功能、识别方向。

## 星闪（NearLink）

- 华为开发的中国原生新一代无线短距通信技术，功耗、速度、覆盖范围、连接性能优于传统短距方案。
- 源师兄自主设计的 "NearRadio" 星闪广播可实现快速组网。
- 示例：星闪台灯 https://w2.oh-code.com/near-link-light/

## WiFi & 蓝牙

- 板载 BLE + WiFi，支持 HID 及 WiFi-6，可实现物联网、网络时间、天气预报等功能。

## 编程方式

- 源师兄官方编程环境 **OHCode**：国产自主可控，图形化 + Python 双模式。官网称有在线版与 Windows/mac/麒麟/统信离线版，但**公开下载页目前只有 Windows 与 macOS**（详见 [05](./05-software-and-programming.md)）。
- 在线：https://ide.oh-code.com/v2
- 离线下载：https://w2.oh-code.com/download/
