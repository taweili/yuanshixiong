# 06 资源链接汇总

## 官方网站

| 名称 | 链接 |
| --- | --- |
| 源师兄官网 | https://w2.oh-code.com/ |
| 源师兄介绍 / 开始使用 | https://w2.oh-code.com/lets-start/ |
| 源师兄特点 | https://w2.oh-code.com/features/ |
| OHCode 介绍 | https://w2.oh-code.com/ohcode-intr/ |
| 下载（OHCode 离线版） | https://w2.oh-code.com/download/ |
| OHCode 在线 IDE | https://ide.oh-code.com/v2 |
| 润和软件官网 | https://www.hoperun.com/ |
| 源师兄 L1 产品页（HopeRun） | https://www.hoperun.com/product/detail/67d9076f4c29b51fda03d294 |
| HiHope 官网（大师兄） | http://www.hihope.org/pro/pro1.aspx?mtt=63 |

## 开源仓库

> ⚠️ **slug 已按 2026-11 实际核对改正**：以下链接均可直接访问。旧版本本文写作 `ws63_device_soc_hisilicon` 等带 `ws63_` 前缀的名字，与实际仓库名不符，访问会 404。

| 平台 | 链接 | 说明 |
| --- | --- | --- |
| Gitee 组织 | https://gitee.com/Open-Brother | 源师兄开源组织（实际只有 6 个仓） |
| 硬件资料 | https://gitee.com/Open-Brother/ws63_hw | 原理图 PDF + PCB layout（`v1.0`） |
| OpenHarmony 系统 | https://gitee.com/Open-Brother/oh4ob | 源师兄使用的 OpenHarmony 系统（L0/Hi3861，小写 slug） |
| device_soc_hisilicon | https://gitee.com/Open-Brother/device_soc_hisilicon | fork 自 OpenHarmony，无 `ws63_` 前缀 |
| vendor_hihope | https://gitee.com/Open-Brother/vendor_hihope | fork，无前缀 |
| device_board_hihope | https://gitee.com/Open-Brother/device_board_hihope | fork，无前缀 |
| hiviewdfx_hiview_lite | https://gitee.com/Open-Brother/hiviewdfx_hiview_lite | DFX-MCU 基础组件 |
| 历史固件 | https://gitee.com/Open-Brother/image | **仅 L0**（`PZS_dsx_*.bin`），无 L1 固件 |
| GitCode 项目 | https://gitcode.com/yuanshixiong | 开放原子开源基金会孵化；README 含 L1 参数与编程工具说明 |

> 关于这四个 fork 能不能拼出源师兄 L1 固件，实测结论见 [09](./09-local-environment-setup.md) §6：**4.1 分支里没有 WS63 板级，拼不出来**。

## 官方示例代码

- 您好，中国：https://w2.oh-code.com/hello-china/
- 小徽章：https://w2.oh-code.com/xiao-wei-zhang/
- 门铃：https://w2.oh-code.com/men-ling/
- 可爱的夜灯：https://w2.oh-code.com/ke-ai-ye-deng/
- 声控灯：https://w2.oh-code.com/sound-light/
- 光感路灯：https://w2.oh-code.com/auto-road-light/
- 安全报警器：https://w2.oh-code.com/anquan_baojingqi/
- 星闪台灯：https://w2.oh-code.com/near-link-light/
- 家用温湿度计、闪烁的 LED、MQTT 控制灯的开关（仅见于官网首页展示）

> ⚠️ **"家用温湿度计"存疑**：L1 板载模块中没有温湿度传感器（见 [02-hardware-specifications.md](./02-hardware-specifications.md) 板载模块表），温湿度是 **L0（大师兄，Hi3861）** 的板载功能。该示例疑为 L0 资料或首页混排，引用前需核对，或注明"需外接温湿度模块"。

## 其他

- 教学资料：Gitee 组织页提供"源师兄教学资料""固件/二次开发文档"入口
- 赛事：2025 年开源鸿蒙工程赛 / 第三届开放原子大赛"源师兄创意开发赛"
- 联系电话：400-980-0339；邮箱：contact@hoperun.com
