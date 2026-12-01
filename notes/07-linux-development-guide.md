# 07 在 Linux 上开发源师兄

研究对象：源师兄 L1（WS63 + OpenHarmony）。结论基于官方文档（WS63 开发者中心、润和 OH-SDK、源师兄官网）与社区实践。

> 标记约定：⬜ 已核实（有出处或实测）｜🔶 待实测 / 待确认。**本文属工程推断类资料，转述的命令未逐条本机复现**，执行前对照标记判断风险。

## 0. 支持矩阵（先看结论）

| 开发环节 | Linux 支持情况 | 把握度 | 说明 |
| --- | --- | --- | --- |
| 图形化/Python 编程（OHCode） | ⚠️ 部分支持 | 🔶 | 官方离线版公开下载页只有 Windows / macOS（V1.0.3）；官网称另有麒麟、统信版。在线版 `ide.oh-code.com/v2` 走浏览器 **Web Serial**，Linux Chrome 理论上可用，但官方只验证过 Windows/macOS。 |
| 固件编译（C / OpenHarmony） | ✅ 官方推荐 | ⬜ | WS63 OpenHarmony SDK 明确要求 **在 Linux 环境解压、编译**；推荐 Ubuntu 18.04 / 20.04（20.04 更佳）。 |
| 固件烧录（源师兄官方工具） | ❌ 仅 Windows | ⬜ | OHCode 在线烧录与 BurnTool 要求 Win7+（推荐 Win10/11）。源师兄的固件出厂恢复也走这条路。 |
| 固件烧录（海思 fbb 官方链路） | ✅ Linux 原生 | ⬜ | **已实测**：`fbb` 自带 `hsflash`（x86-64 Linux 静态二进制），SDK 目标配置 `flash.backend=hsflash`，官方文档给出 Linux 的 `fbb flash` 步骤。见 [09](./09-local-environment-setup.md) §5.3 |
| 固件烧录（社区工具） | ✅ 可行 | 🔶 | `ws63flash`；与 fbb 的 `hsflash` 是两条独立链路，格式兼容性均未在源师兄实物上验证。 |
| 串口驱动（CH341） | ✅ 免驱 | ⬜ | Linux 内核自带 `ch341` 驱动，通常自动识别为 `/dev/ttyUSB*`，无需安装官方驱动。 |

> 一句话：**写 Python/图形化程序可以在 Linux 上试（在线 OHCode）；做固件/二次开发，Linux 是官方主力平台；烧录用海思 fbb 链路的 `hsflash` 即可，不必再用虚拟机。但源师兄自己的出厂固件恢复仍然只有 Windows 一条路。**
>
> ⚠️ 2026-11 修订：本条旧版写「官方烧录 ❌ 仅 Windows」。这句对**源师兄官方工具（OHCode/BurnTool）**成立，对**海思 fbb 链路不成立**——后者的烧录器是原生 Linux 二进制。两者别混。详见 [09](./09-local-environment-setup.md) §2。

---

## 1. 方案 A：用 OHCode 在 Linux 上编程（图形化 / Python）

### 1.1 在线版（推荐先试）

打开 <https://ide.oh-code.com/v2>（推荐 Chrome / Edge），点击左下角"下载到大师兄 / 将程序下载到源师兄"，选择串口连接。该方式基于浏览器 **Web Serial API**：

- Chrome/Edge 在 Linux 上支持 Web Serial，通常可用；
- 若系统未识别串口，先看设备属组（`ls -l /dev/ttyUSB*`），再把用户加进该组：Arch 系是 `uucp`（`sudo usermod -aG uucp $USER`），Debian/Ubuntu 系是 `dialout`（`sudo usermod -aG dialout $USER`），重新登录生效；
- 设备一般为 `/dev/ttyUSB0`（CH341），可用 `ls /dev/ttyUSB*` 或拔插对比确认。

### 1.2 离线版（国产系统）

- 官方离线版最新版本 V1.0.3，公开下载页（<https://w2.oh-code.com/download/>）提供 Windows 与 macOS；
- 官网 OHCode 介绍页声称提供 **麒麟、统信** 离线版，但下载页未直接列出，需从官方渠道（客服/淘宝/销售）获取；
- 通用 Ubuntu/Debian 无官方离线包。可尝试在线版，或用 1.3 节替代工具。

### 1.3 替代：microPython 工具链

源师兄固件支持标准 **microPython**（官方 FAQ 提到可用与 ESP32 相同的代码取 MAC），因此可像开发 ESP32 一样在 Linux 上：

- 用 `mu-editor` / `thonny` / `mpremote` / `rshell` 连接串口；
- 用 `mpremote` 或 `ampy` 上传 `.py`；
- 也可用 OpenHarmony 原生 microPython（OHCode 即基于此）。

> 注意：具体驱动/固件是否开放 microPython REPL 串口，需按实际固件版本实测。可用 `mpremote connect list` 列设备，再 `mpremote connect /dev/ttyUSB0` 直接试，能进 REPL 即通（实测记录见 [09](./09-local-environment-setup.md) §4.2）。

---

## 2. 方案 B：固件 / 二次开发（OpenHarmony + WS63）

这是 Linux 真正的主场。两条路线：**海思官方 fbb_ws63（新，CLI 自动化）** 和 **润和 OH-SDK（源师兄/WS63E，文档最全）**。

### 2.1 获取 SDK

| SDK | 获取方式 | 备注 |
| --- | --- | --- |
| 润和 WS63 OpenHarmony SDK | 需联系润和客服/淘宝获取（未完全公开） | 解压后约 9GB，基于 OpenHarmony 5.0+，含星闪代码 |
| 海思 fbb_ws63 | GitCode 公开仓库 <https://gitcode.com/HiSpark/fbb_ws63> | 提供 CLI、WSL 镜像、Docker 镜像、XTS 指南 |
| 海思 ohos_ws63 | <https://gitee.com/hisi-opensource/ohos_ws63> | WS63/WS63E 方案仓，基于 OpenHarmony 5.1.0 裁减 |

> 源师兄 L1 标称 OpenHarmony **4.1**，而 WS63 星闪 SDK 普遍基于 **5.0/5.1**，注意版本与例程差异。

### 2.2 润和 OH-SDK：Ubuntu 环境搭建（官方文档步骤）

```bash
# 1) 解压 SDK（要求 Linux 环境）
tar -xvf oh_sdk_XXXXXX.tar.gz

# 2) 安装依赖（Ubuntu 20.04，建议先换国内 apt/pip 源）
sudo apt-get update && sudo apt-get install cmake binutils binutils-dev git git-lfs gnupg \
  flex bison gperf build-essential zip curl zlib1g-dev gcc-multilib g++-multilib \
  gcc-arm-linux-gnueabi libc6-dev-i386 libc6-dev-amd64 lib32ncurses5-dev x11proto-core-dev \
  libx11-dev lib32z1-dev ccache libgl1-mesa-dev libxml2-utils xsltproc unzip m4 bc \
  gnutls-bin python3.8 python3-pip ruby genext2fs device-tree-compiler make libffi-dev \
  e2fsprogs pkg-config perl openssl libssl-dev libelf-dev libdwarf-dev u-boot-tools \
  mtd-utils cpio doxygen liblz4-tool openjdk-8-jre gcc g++ texinfo dosfstools mtools \
  default-jre default-jdk libncurses5 apt-utils wget scons python3.8-distutils tar rsync \
  git-core libxml2-dev lib32z-dev grsync xxd libglib2.0-dev libpixman-1-dev kmod jfsutils \
  reiserfsprogs xfsprogs squashfs-tools pcmciautils quota ppp libtinfo-dev libtinfo5 \
  libncurses5-dev libncursesw5 libstdc++6 gcc-arm-none-eabi vim ssh locales \
  libxinerama-dev libxcursor-dev libxrandr-dev libxi-dev
```

注意事项（官方 README）：

- 出现依赖冲突时，把 `gcc-multilib`、`g++-multilib`、`gcc-arm-linux-gnueabi`、`libc6-dev-i386`、`libc6-dev-amd64`、`lib32ncurses5-dev` 单独安装；
- **Ubuntu 20 及以上：`gcc-multilib` 与 `gcc-arm-linux-gnueabi` 互斥，不要装 `gcc-arm-linux-gnueabi`**；
- 需将 **Python 3.8 设为默认**：

```bash
which python3.8
sudo update-alternatives --install /usr/bin/python  python  $(which python3.8) 1
sudo update-alternatives --install /usr/bin/python3 python3 $(which python3.8) 1
```

### 2.3 安装编译工具与编译（润和 OH-SDK）

```bash
# 1) 下载 prebuilts
./build/prebuilts_download.sh

# 2) 安装 hb（OpenHarmony 构建工具）
python3 -m pip install --user build/hb        # 失败则先 python3 -m pip uninstall ohos-build 再装

# 3) 配置环境变量（{工程根目录} 换成实际路径，写入 ~/.bashrc）
export PATH=/{工程根目录}/device/soc/hisilicon/ws63v100/sdkv100/tools/bin/compiler/riscv/cc_riscv32_musl_b090/cc_riscv32_musl/bin:$PATH
export PATH=~/.local/bin:$PATH
source ~/.bashrc

# 4) Python 依赖
python3 -m pip install pycparser

# 5) 编译（NearLink DK 3863 为例）
hb set -p nearlink_dk_3863
hb build -f
# 产物：out/nearlink_dk_3863/nearlink_dk_3863/ws63-liteos-app/
```

XTS 版本：

```bash
hb set -p nearlink_dk_3863_xts
hb build -f -b debug --gn-args build_xts=true
# 产物：out/nearlink_dk_3863/nearlink_dk_3863_xts/ws63-liteos-xts/
```

### 2.4 新版海思 fbb CLI（官方推荐，自动化）

文档：<https://docs.hisilicon.com/projects/fbb_ws63/master/guides/sdk-development/environment-setup/linux.html>

```bash
sudo apt-get update
sudo apt-get install -y curl ca-certificates git make
# 建议先把脚本下载下来看一眼再执行，而不是直接 curl | sh
curl -fsSL https://dl.hispark.hisilicon.com/bootstrap.sh -o /tmp/fbb-bootstrap.sh
less /tmp/fbb-bootstrap.sh && sh /tmp/fbb-bootstrap.sh    # 安装 fbb CLI
# 重开终端后
fbb -V                                                       # 需 >= 1.1.0
fbb sdk install ws63                                         # 自动获取 SDK
cd "<SDK安装目录>/src"
fbb setup --sdk-dir .                                        # 准备工具链和构建依赖
fbb doctor
fbb describe --json
```

手动配置（已有 SDK 时）：CMake ≥ 3.14.1、Python ≥ 3.8，建议 venv：

```bash
sudo apt install cmake python3 python3-pip python3-venv
python3 -m venv ~/.venvs/ws63
source ~/.venvs/ws63/bin/activate
python -m pip install setuptools "kconfiglib>=14.1,<15" "pycparser>=2.21,<3"
```

### 2.5 源师兄硬件资料

- 原理图 / PCB：<https://gitee.com/Open-Brother/ws63_hw>（v1.0，2025-04-18）
- 源师兄开源组织：<https://gitee.com/Open-Brother>
- `OH4OB`（<https://gitee.com/Open-Brother/oh4ob>）是 **L0（Hi3861）** 的 OpenHarmony 文档，说明"Linux/Windows 均可编译，**仅 Windows 烧录**"，可作 Linux 编译流程参考。

---

## 3. 烧录与串口调试（Linux）

> **先分清两套产物目录**，两套 SDK 的 `out` 路径不同，别照抄混用：
> - 润和 OH-SDK / `hb build` → `out/<board>/<board>/ws63-liteos-app/*.fwpkg`（见 §2.3）
> - 海思 `fbb` CLI → `output/ws63/fwpkg/ws63-liteos-app/*.fwpkg`（见 §3.2 示例）
>
> 以自己编译完终端打印的实际产物路径为准。

### 3.0 首选：走海思 fbb 链路（`fbb flash` + `hsflash`）

这是目前 Linux 上**唯一官方支持**的烧录路径，工具随 `fbb` 一起装好：

```bash
# 工具位置（fbb 安装后自带，无需单独获取）
fbb describe | grep hsflash
#   hsflash : ~/.hs-fbb/tools/hs-flash/<ver>/hsflash     ← x86-64 Linux 静态二进制

# 烧录完整固件（首次）
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --baud 921600 --manual-reset
# 终端提示时按一下板子的 RST

# 只烧应用负载
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --load-only

# 不接板也能看固件包结构
hsflash parse -f output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg
```

依据是 SDK 自己的目标配置 `src/build/config/target_config/ws63/ws63.json`：

```json
"flash": {"backend": "hsflash", "transport": "serial", "chiptype": "WS63", "signalbaud": 921600}
```

> 💥 但要注意「能烧」与「该烧」是两件事：`_all.fwpkg` 会整片覆盖 flashboot + 分区表。**源师兄的出厂固件没有公开恢复包**，在备份之前不要拿源师兄当实验板。见 [09](./09-local-environment-setup.md) §8。

### 3.1 确认串口设备

```bash
ls /dev/ttyUSB*          # 或拔插对比
# CH341 通常免驱识别为 /dev/ttyUSB0
```

权限：把用户加入串口组，避免每次 `sudo`：

```bash
sudo usermod -aG uucp $USER   # 重新登录生效（Arch 系；Debian/Ubuntu 系是 dialout）
```

> ⚠️ **组名随发行版变**：Arch / Omarchy / Manjaro 的串口设备属 **`uucp`**，多数 Arch 系系统甚至不存在 `dialout` 组——照抄 `dialout` 会静默新建一个空组、什么也没解决。Debian/Ubuntu 才是 `dialout`。先看一眼实际属主：`ls -l /dev/ttyUSB0`。

### 3.2 社区烧录工具 ws63flash（WS63 LiteOS fwpkg）

仓库：<https://github.com/goodspeed34/ws63flash>（Arch 系可用 AUR：`yay -S ws63flash-git`）

```bash
# 编译时需把 C 编译器换成 musl-gcc
CC="musl-gcc" ./configure
make

# 全板烧录（含 Bootloader，首次烧录用）
sudo ws63flash -b921600 --flash /dev/ttyUSB0 \
  ./output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_all.fwpkg

# 仅烧录应用负载（日常开发用）
sudo ws63flash -b921600 --flash /dev/ttyUSB0 \
  ./output/ws63/fwpkg/ws63-liteos-app/ws63-liteos-app_load_only.fwpkg
```

> 该工具面向 WS63 LiteOS 的 `.fwpkg`；源师兄官方 OpenHarmony 固件是否同格式需实测。官方源师兄固件烧录仍以 Windows 在线烧录为准。

### 3.3 串口调试

```bash
# Debian / Ubuntu
sudo apt install minicom
sudo minicom -D /dev/ttyUSB0

# Arch 系
sudo pacman -S minicom
sudo minicom -D /dev/ttyUSB0
```

也可以直接用 `fbb monitor`（见 §3.0），不必额外装终端。

常用键：`Ctrl+A; Z` 菜单，`Ctrl+A; C` 清屏，`Ctrl+A; X` 退出，`Ctrl+A; S` 发送文件。

---

## 4. Linux 开发流程 Checklist

1. **确定目标**：只是写应用（Python/图形化）→ 方案 A；改固件/二次开发 → 方案 B。
2. **硬件**：Type-C 连接，确认 `/dev/ttyUSB*`，用户加入串口组（Arch 系 `uucp`，Debian 系 `dialout`）。
3. **编程**：浏览器打开 <https://ide.oh-code.com/v2>；或安装 `thonny`/`mu-editor`/`mpremote` 走 microPython。
4. **固件开发**：Ubuntu 20.04 + 依赖 + Python 3.8 + `hb`（润和 SDK）或 `fbb`（海思 SDK）。
5. **编译**：`hb set -p ...` → `hb build -f`（或 `fbb` CLI）。
6. **烧录**：先试 `fbb flash`（官方链路，Linux 原生 `hsflash`，见 §3.0）；再不行才退回社区 `ws63flash`。**源师兄自己的出厂固件恢复**仍只能用 Windows 虚拟机/双系统或官方客服渠道。
7. **调试**：`minicom` 或 `fbb monitor` 看串口日志；OHCode 内置串口控制台（Windows 离线版）。

---

## 5. 坑与注意事项

- **"官方烧录仅 Windows"要拆开看**：源师兄的 OHCode 在线烧录与 BurnTool 确实只有 Windows，**恢复出厂也走这条**；但海思 fbb 链路的烧录器 `hsflash` 本身就是 Linux 二进制，`fbb flash` 在 Linux 上是一等公民。两者不是一回事，别因为前者就以为 Linux 不能烧。
- **能烧 ≠ 该烧**：`_all.fwpkg` 整片覆盖分区表。源师兄无公开恢复包，备份前不要拿实物板实验（[09](./09-local-environment-setup.md) §8）。
- **SDK 未完全公开**：润和 WS63 OpenHarmony SDK 需联系客服获取；源师兄板级支持包（BSP）**经实测不在任何公开仓里**（[09](./09-local-environment-setup.md) §6），必须索取。
- **OpenHarmony 版本差异**：源师兄标称 4.1，WS63 星闪 SDK 基于 5.0/5.1，例程与 API 可能有差异。公开 fork 的 4.1 分支里甚至还没有 WS63 板级。
- **Python 版本只对 `hb` 路线是硬约束**：润和 OH-SDK + `hb` 需要 Python 3.8；海思 `fbb` 自带构建 venv（实测 3.12），与系统 Python 无关，不受 PEP 668 影响。
- **路径不要有中文和空格**；润和 SDK 解压后约 9GB，预留 ≥ 40GB 空间；海思 fbb SDK 实测 1.5GB，另算。
- **CH341 驱动**：Linux 内核自带，一般无需安装；若识别异常，检查串口组权限（`ls -l /dev/ttyUSB0`）或换数据线。
- **WSL2 备选**：若在原生 Linux 上遇到工具链问题，可用 WSL + Ubuntu 22.04，海思官方明确支持 WSL 编译及烧录。

---

## 6. 参考链接

- WS63 开发者中心（Linux 环境）：<https://docs.hisilicon.com/projects/fbb_ws63/master/guides/sdk-development/environment-setup/linux.html>
- fbb_ws63 仓库：<https://gitcode.com/HiSpark/fbb_ws63>
- ohos_ws63 仓库：<https://gitee.com/hisi-opensource/ohos_ws63>
- 润和 NearLink OH-SDK README（GitCode）：<https://gitcode.com/hihope/NearLink/tree/master/OH-SDK>
- 社区 Linux 烧录：<https://github.com/goodspeed34/ws63flash>
- 中文实战（Linux 搭建 WS63）：<https://robomico.cn/posts/ws63-dev-on-linux-zh-CN/>
- 源师兄 Linux 可编译说明（L0/OH4OB）：<https://gitee.com/Open-Brother/oh4ob>
- 源师兄固件烧录（官方，Windows）：<https://w2.oh-code.com/burn-firmware/>
- 源师兄驱动安装：<https://w2.oh-code.com/how-to-install-drive-win/>（含 Mac 版；统信 UOS 方法见"开始使用"）
