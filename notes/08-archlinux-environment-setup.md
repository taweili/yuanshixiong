# 08 Arch Linux 下搭建源师兄 / WS63 开发环境

面向 Arch Linux（含 Omarchy/Manjaro 等 Arch 系）原生环境 + Docker/Distrobox 方案。前置阅读：[07-linux-development-guide.md](./07-linux-development-guide.md)。

> 标记约定：⬜ 已核实 / 可复现｜🔶 待实测。包名与仓库归属按 Arch 官方仓库 2026-11 状态核对。

## 0. 先讲清楚：Arch 和 Ubuntu 的关键差异

源师兄/WS63 官方文档几乎都以 Ubuntu 20.04 为基准，**不能直接照抄**，原因：

| 差异点 | Ubuntu 20.04 | Arch Linux（rolling） | 影响 |
| --- | --- | --- | --- |
| glibc | 2.31 | 2.4x（很新） | **注意方向**：glibc 向后兼容，旧二进制在新系统上通常能跑；`version GLIBC_2.3x not found` 是"老系统跑新二进制"的报错，Arch 上反而少见。真正的坑是构建脚本按发行版/版本号选分支，以及个别 pip 轮子只提供旧 ABI |
| Python | 系统自带 3.8，可直接 `pip` | 默认 3.13，且 **PEP 668** `externally-managed-environment` 禁止系统级 pip | WS63/OH-SDK 要 Python 3.8/3.9，必须另建环境 |
| 基础包 | `build-essential` | `base-devel` | 包名不同 |
| python3.8 | apt 有 | **官方仓库无**，需 AUR/pyenv/conda/Docker | 必须换方案 |
| 串口驱动 | 需装 CH341SER | **内核自带 `ch341`**，即插即用 | Arch 反而更省事 |
| WSL2 | 不适用 | 不适用 | 用 Docker/Distrobox 模拟 Ubuntu |

**结论：在 Arch 上做 WS63 固件编译，最稳的是 Docker/Distrobox（Ubuntu 20.04）；原生 Arch 可行，但主要障碍是 Python 版本（3.13 vs 3.8/3.9）与 PEP 668，不是 glibc。**

---

## 1. 方案一（推荐）：Docker / Distrobox 跑 Ubuntu 编译环境

Arch 官方仓库有 `docker` / `podman` / `distrobox` / `toolbox`。用容器隔离 Ubuntu 20.04，宿主只负责挂载源码和串口。

### 1.1 用 Distrobox（最贴合 Arch 工作流）

```bash
sudo pacman -S distrobox
distrobox create --name ws63 --image ubuntu:20.04
distrobox enter ws63
```

进入容器后就是标准 Ubuntu 20.04，按 [07 指南](./07-linux-development-guide.md) 的 Ubuntu 步骤装依赖、编译。容器默认挂载整个 `$HOME`；源码放在宿主家目录下的任意路径（如 `~/work/ws63`）即可直接访问。

串口：Distrobox 默认把宿主机 `/dev` 带进容器，一般能直接看到 `/dev/ttyUSB0`。若看不到，注意 `--additional-flags` 是 **create 阶段**的参数，`distrobox enter` 不接受它，必须删掉重建：

```bash
distrobox rm ws63
distrobox create --name ws63 --image ubuntu:20.04 --additional-flags "--device /dev/ttyUSB0"
```

### 1.2 用 Docker（可复现、可分享）

```bash
sudo pacman -S docker
sudo systemctl enable --now docker
sudo usermod -aG docker $USER    # 重新登录生效

# 官方 OpenHarmony 编译镜像（mini/small 系统）
docker pull swr.cn-south-1.myhuaweicloud.com/openharmony-docker/docker_oh_mini:3.2
docker pull swr.cn-south-1.myhuaweicloud.com/openharmony-docker/docker_oh_small:3.2

# 进入编译环境（源码目录挂载到容器 /home/openharmony）
cd /path/to/ws63/src
docker run -it --rm \
  --device /dev/ttyUSB0 \
  -v "$PWD":/home/openharmony \
  swr.cn-south-1.myhuaweicloud.com/openharmony-docker/docker_oh_mini:3.2
```

### 1.3 社区 WS63 Dockerfile（Ubuntu 20.04 + Python 3.8 + Node）

来自 HiHope 社区实践，可直接改成 Arch 可用（Docker 与发行版无关）：

```dockerfile
FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /workspace
COPY oh_sdk_latest.tar.gz /workspace

RUN echo 'deb http://mirrors.aliyun.com/ubuntu/ focal main restricted universe multiverse\n\
deb http://mirrors.aliyun.com/ubuntu/ focal-security main restricted universe multiverse\n\
deb http://mirrors.aliyun.com/ubuntu/ focal-updates main restricted universe multiverse\n' \
  > /etc/apt/sources.list

RUN mkdir -p /root/.pip && printf '[global]\nindex-url = https://mirrors.aliyun.com/pypi/simple/\ntrusted-host = mirrors.aliyun.com\n' > /root/.pip/pip.conf

RUN apt-get update && apt-get install -y \
      curl wget git vim python3.8 python3.8-dev python3.8-distutils python3-pip cmake \
    && ln -sf /usr/bin/python3.8 /usr/bin/python3 \
    && ln -sf /usr/bin/python3.8 /usr/bin/python

WORKDIR /workspace/sdk
CMD ["bash", "-l"]
```

`docker-compose.yml` 关键点：`network_mode: host`、`privileged: true`（用于串口）、挂载 `./sdk:/workspace/sdk` 与 `./src:/workspace/src`。

> 说明：官方 OpenHarmony Docker 镜像 tag `3.2` 偏旧；WS63 星闪 SDK 基于 OpenHarmony 5.0/5.1，**建议直接用 Ubuntu 22.04 / 20.04 自建容器**（1.3 的 Dockerfile），或拉取海思/润和提供的 WS63 镜像包（需向官方索取）。

---

## 2. 方案二：原生 Arch 编译环境

### 2.1 基础依赖（除注明外均在官方仓库）

```bash
sudo pacman -S --needed base-devel git git-lfs cmake ninja gn scons ccache \
               libusb minicom picocom
```

| 包 | 用途 |
| --- | --- |
| `base-devel` | gcc/make 等（替代 Ubuntu `build-essential`） |
| `git` `git-lfs` | 拉源码/大文件 |
| `cmake` `ninja` `gn` | OpenHarmony 构建（GN + Ninja） |
| `scons` | 旧版构建脚本 |
| `ccache` | 加速重编译 |
| `libusb` | hdc/设备连接 |
| `minicom` `picocom` | 串口调试 |
| `kconfiglib` | Kconfig 解析。**官方仓库没有**（2026-11 核对），不要写进 pacman 行，按 2.2 在 venv 里 `pip install` |

> 上表包名均已在 Arch 官方仓库核对存在。**`thonny`、`mpremote`、`kconfiglib` 三者均不在官方仓库**，需走 pipx / venv（见 3.3）。

### 2.2 Python 3.8 / 3.9（关键难点）

Arch 默认 Python 3.13，且 PEP 668 禁止系统 pip。三种可行做法，按推荐度排序：

**A. pyenv（官方仓库，最干净）**

```bash
sudo pacman -S pyenv
pyenv install 3.9              # 装 3.9 系列最新补丁版，别钉死小版本号
pyenv virtualenv 3.9 ws63
pyenv activate ws63
pip install setuptools "kconfiglib>=14.1,<15" "pycparser>=2.21,<3"
```

**B. micromamba / conda（社区验证可行）**

```bash
# micromamba（AUR）
paru -S micromamba
micromamba create -n ohos python=3.9 -c conda-forge
micromamba activate ohos
pip install jinja2 "ohos-build==0.4.6" \
  -i https://mirrors.aliyun.com/pypi/simple
```

> 社区在 Arch（Python 3.13 宿主）用 conda 建 py39 环境 + `ohos-build==0.4.6` 成功编译过 OpenHarmony。

**C. AUR python39**

```bash
paru -S python39
python3.9 -m venv ~/.venvs/ws63
source ~/.venvs/ws63/bin/activate
pip install setuptools kconfiglib pycparser
```

> `python39` 依赖 `openssl-1.1` 等旧库，构建可能较慢/有坑；优先 A/B。

### 2.3 获取源码 / SDK

三条路（详见 07 指南）：

1. **海思 fbb_ws63**：`git clone https://gitcode.com/HiSpark/fbb_ws63.git`
2. **海思 ohos_ws63**：用 repo 拉取 manifest
   ```bash
   mkdir -p ~/bin
   curl https://gitee.com/oschina/repo/raw/fork_flow/repo-py3 -o ~/bin/repo
   chmod +x ~/bin/repo
   echo 'export PATH=$HOME/bin:$PATH' >> ~/.zshrc   # Arch 默认 zsh，注意别写死 bashrc
   mkdir ws63_ohos && cd ws63_ohos
   repo init -u https://gitee.com/HiSpark/manifest.git -b OpenHarmony-5.1.0-Release -m default-ws63-without-xts.xml --no-repo-verify
   repo sync -c
   repo forall -c 'git lfs pull'
   ```
3. **润和 OH-SDK**：联系客服获取 `oh_sdk_XXXXXX.tar.gz`（Artifactory：`http://webapp.hoperun.com:48082/.../hihope-sparklink-artifactory/`），`tar -xvf` 解压。

### 2.4 编译

```bash
# 1) 下载 prebuilts（含 riscv musl 交叉工具链）
./build/prebuilts_download.sh

# 2) 安装 hb
python -m pip install --user build/hb

# 3) 环境变量（路径按实际 SDK 版本，如 cc_riscv32_musl_100）
export PATH="$PWD/device/soc/hisilicon/ws63v100/sdk/tools/bin/compiler/riscv/cc_riscv32_musl_100/cc_riscv32_musl/bin:$PATH"
export PATH="$HOME/.local/bin:$PATH"
echo "export PATH=$PWD/device/soc/hisilicon/ws63v100/sdk/tools/bin/compiler/riscv/cc_riscv32_musl_100/cc_riscv32_musl/bin:\$PATH" >> ~/.zshrc

# 4) 编译
hb set        # 选 mini → nearlink_dk_3863
hb build -f
```

**新版 fbb CLI 路线（官方推荐，自动准备工具链）**

```bash
sudo pacman -S --needed curl ca-certificates git make
# 先下载再执行，别直接 curl | sh
curl -fsSL https://dl.hispark.hisilicon.com/bootstrap.sh -o /tmp/fbb-bootstrap.sh
less /tmp/fbb-bootstrap.sh && sh /tmp/fbb-bootstrap.sh
fbb -V                 # >= 1.1.0
fbb sdk install ws63
cd "<SDK目录>/src"
fbb setup --sdk-dir .
fbb doctor
```

### 2.5 交叉工具链别乱换

- **用 SDK 自带的 prebuilts riscv musl 工具链**（`prebuilts_download.sh` 下载）。
- Arch 的 `riscv-gnu-toolchain-bin`（AUR）或 `riscv32-elf-gcc` 可装，但社区明确反馈：**编译 OpenHarmony 源码时会报错**（ohos_arch_guide 经验），不要替换官方工具链。
- `gn` / `ninja` 用 Arch 官方包即可。

### 2.6 原生 Arch 编译常见报错

| 报错 | 原因 | 解法 |
| --- | --- | --- |
| `externally-managed-environment` | PEP 668 | 用 venv/conda/pyenv，别用系统 pip |
| `hb env` / `ohos-build` 异常 | hb 版本旧/环境不匹配 | `pip install "ohos-build==0.4.6"`，或重装 |
| `version GLIBC_2.34/2.35 not found` | 该二进制按更新的 glibc 构建（**多见于老系统**；Arch glibc 新，反而少见） | 先确认报错来自哪个产物；Arch 上出现多半是拿错了预编译包，换 Docker/Ubuntu 20.04 最干净 |
| Python 版本不满足 | Arch 3.13 | pyenv/conda/AUR python39 |
| 编译报 `No such file or directory` | 路径过长（Windows 常见，Linux 少见） | 源码放短路径、无空格无中文 |

---

## 3. 在 Arch 上写程序（图形化 / Python）

### 3.1 在线 OHCode（推荐）

```bash
sudo pacman -S chromium        # 或 google-chrome（官方仓库）
```

浏览器打开 <https://ide.oh-code.com/v2>，点"下载到大师兄"→"快速连接"选串口。基于 **Web Serial API**，Chromium 在 Arch 上支持。

- 用户加入串口组：`sudo usermod -aG uucp $USER`（重新登录）。**Arch 系是 `uucp`，不是 `dialout`**，见 §4.2。
- 设备：`ls /dev/ttyUSB*`（CH341 内核免驱）。
- 若浏览器看不到端口，确认网站已获授权、`chrome://device-log` 有无报错。

### 3.2 离线 OHCode（麒麟/统信 .deb）

官方称有麒麟/统信离线版，但公开下载页只放 Windows/macOS。拿到 `.deb` 后：

```bash
# 方式一：debtap 转 Arch 包
paru -S debtap
sudo debtap -u
debtap ohcode_xxx.deb && sudo pacman -U ohcode-*.pkg.tar.zst

# 方式二：直接解包提取（Electron 应用）
bsdtar -xf ohcode_xxx.deb
# 解出 data.tar.* 后再解，找 usr/share/ohcode 或 opt/ohcode
```

Electron 应用可能缺库，用 `electron`（官方仓库）兜底或加 `--no-sandbox`。**不保证稳定，优先用在线版或 3.3。**

### 3.3 microPython 工具链（Arch 原生体验最好）

源师兄固件支持标准 microPython，可像 ESP32 一样开发：

```bash
sudo pacman -S --needed python-pipx
pipx install mpremote          # mpremote 不在官方仓库，pipx 装机最干净
pipx install thonny            # thonny 已不在官方仓库；或用 paru -S thonny 走 AUR
mpremote connect /dev/ttyUSB0
mpremote fs ls
mpremote run main.py
```

串口终端：`minicom -D /dev/ttyUSB0` 或 `picocom -b115200 /dev/ttyUSB0`。

---

## 4. 在 Arch 上烧录固件

### 4.1 ws63flash（AUR，最省事）

```bash
paru -S ws63flash-git        # 或 yay -S ws63flash-git
```

AUR 的 PKGBUILD 已处理好 Arch 特有点：`makedepends=('musl')`，构建时 `CC="musl-gcc" ./configure`，无需手动折腾。

```bash
ls /dev/ttyUSB*
# 全板烧录（首次）
sudo ws63flash -b921600 --flash /dev/ttyUSB0 \
  ./out/nearlink_dk_3863/nearlink_dk_3863/ws63-liteos-app/ws63-liteos-app_all.fwpkg
# 日常只刷应用负载
sudo ws63flash -b921600 --flash /dev/ttyUSB0 \
  ./out/nearlink_dk_3863/nearlink_dk_3863/ws63-liteos-app/ws63-liteos-app_load_only.fwpkg
```

> 仅适用于 WS63 的 `.fwpkg`（LiteOS app）。**更省事的是海思 fbb 自带的 `fbb flash`**（原生 Linux `hsflash`，见 §4.3）。源师兄官方固件仍只提供 Windows 在线烧录。

### 4.2 串口权限

```bash
sudo usermod -aG uucp $USER      # 重新登录。Arch 系串口属 uucp
# 若仍无权限，检查 udev：CH341 一般自动创建 /dev/ttyUSB0，属主 root:uucp
ls -l /dev/ttyUSB0
```

> 💥 **别照抄 Ubuntu 教程的 `dialout`**。Arch/Omarchy/Manjaro 上 `dialout` 组默认不存在，`usermod -aG dialout` 会静默创建一个空组并把人加进去，串口权限一点没变——报错还看不出来。判断方法就是看 `ls -l /dev/ttyUSB0` 的组名列。
>
> 附带一条：`uucp` 组的成员资格还会影响 `adb`、部分调试器；实测机上的 `david` 已在 `uucp`、`adbusers` 内，插上板子即可用，无需任何操作。

### 4.3 官方烧录链路（海思 fbb）：Arch 上可用

这一条是 2026-11 实测补充，旧版本文没有：

```bash
# fbb 装好后自带 hsflash，是 x86-64 Linux 静态二进制，不需要 musl、不需要 AUR
fbb describe | grep hsflash
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --baud 921600 --manual-reset
fbb monitor --chip ws63 --port /dev/ttyUSB0 --baud 115200
```

因此 §4.1 的 AUR `ws63flash-git`（要 `musl` 编 C）在实测机上**已经没必要**——除非遇到 fbb 烧不进去的情况，再拿它当备选。

### 4.4 官方 BurnTool / OHCode 烧录

官方 BurnTool（Windows）与 OHCode 在线烧录（Windows 验证）在 Arch 原生不可用。备选：

- VirtualBox/VMware 建 Windows 虚拟机，USB 直通源师兄；
- 双系统；
- Docker 里跑 Windows 不现实，不推荐。

---

## 5. Arch 命令速查

```bash
# ---- 一次性环境 ----
sudo pacman -S --needed base-devel git git-lfs cmake ninja gn scons ccache libusb minicom picocom
sudo pacman -S pyenv && pyenv install 3.9 && pyenv virtualenv 3.9 ws63
sudo usermod -aG uucp $USER      # Arch 系；Ubuntu 系才是 dialout

# ---- 烧录（首选：海思 fbb 官方链路，Linux 原生）----
fbb flash ws63-liteos-app --port /dev/ttyUSB0 --baud 921600 --manual-reset
fbb monitor --chip ws63 --port /dev/ttyUSB0 --baud 115200

# ---- 烧录（备选：社区 ws63flash，AUR）----
paru -S ws63flash-git
sudo ws63flash -b921600 --flash /dev/ttyUSB0 <xxx_all.fwpkg>

# ---- 编译（最省事：海思 fbb CLI，无需容器、无需 pyenv）----
fbb sdk install ws63 && fbb build ws63-liteos-app

# ---- 编译（润和 OH-SDK + hb 时，才需要 Ubuntu 容器）----
sudo pacman -S distrobox
distrobox create --name ws63 --image ubuntu:20.04
distrobox enter ws63
# 容器内按 Ubuntu 教程：装依赖 → prebuilts_download.sh → pip install build/hb → hb set → hb build -f

# ---- 编程 ----
sudo pacman -S chromium           # 在线 OHCode
uv tool install mpremote          # microPython（pipx 亦可；thonny 走 AUR）
```

> 实测机（Omarchy 4.5）的实际状态与哪些步骤可以跳过，见 [09](./09-local-environment-setup.md) §1、§5。**docker/distrobox/pyenv/python3.8 在这台机器上都不需要装**——fbb 自带工具链和 venv。

---

## 6. 选型建议

| 你的目标 | 推荐方案 | 把握度 |
| --- | --- | --- |
| 只是写 Python/图形化程序 | Arch 原生：Chromium 在线 OHCode + `mpremote`/`thonny` | 🔶 |
| 编译 WS63 固件 | **海思 `fbb` CLI（原生 Arch，实测通过）** | ⬜ |
| 编译 WS63 固件、要 Ubuntu 原味工具链 | Distrobox/Docker Ubuntu 20.04 | ⬜ |
| 编译润和 OH-SDK（`hb` 路线） | Distrobox Ubuntu 20.04（需要 Python 3.8） | ⬜ |
| 编译固件、想原生 Arch 跑 `hb` | pyenv/conda py39 + 官方 prebuilts 工具链（准备踩 Python 坑） | 🔶 |
| 烧录 WS63 `.fwpkg` | **`fbb flash`（自带 Linux 原生 `hsflash`）**，备选 AUR `ws63flash-git` | ⬜ |
| 烧录/恢复源师兄官方固件 | Windows 虚拟机/双系统（官方工具）——**无 Linux 路径** | ⬜ |
| 编译源师兄自己的固件 | **无方案**：BSP 未公开（见 09 §6） | ⬜ |

> 把握度：⬜ 已核实 / 可复现；🔶 待实测。
> 2026-11 修订：本表旧版把「Distrobox Ubuntu」当作编译 WS63 的首选，是因为不知道 `fbb` 自带完整工具链。实测后 fbb 原生路线更短——没有 Python 3.8、没有 PEP 668、没有容器。容器路线现在只为**润和 OH-SDK（`hb`）**保留。
> `ws63flash` 与 `hsflash` 的行都是按 WS63 LiteOS 固件核实的，**能否烧源师兄官方 OpenHarmony 固件仍待验证**。

---

## 7. 参考链接

- OpenHarmony 官方 Docker 环境文档：<https://gitee.com/openharmony/docs/blob/master/en/device-dev/get-code/gettools-acquire.md>
- WS63 开发者中心（Linux 环境/fbb CLI）：<https://docs.hisilicon.com/projects/fbb_ws63/master/guides/sdk-development/environment-setup/linux.html>
- fbb_ws63 仓库：<https://gitcode.com/HiSpark/fbb_ws63> ｜ ohos_ws63：<https://gitee.com/hisi-opensource/ohos_ws63>（WSL/虚拟机编译烧录文档在 `tools/`）
- 润和 NearLink OH-SDK README：<https://gitcode.com/hihope/NearLink/tree/master/OH-SDK>
- WS63E Docker 实践（含 Dockerfile）：<https://bbs.elecfans.com/jishu_2464190_1_1.html>
- ws63flash（GitHub）：<https://github.com/goodspeed34/ws63flash> ｜ AUR：<https://aur.archlinux.org/packages/ws63flash-git>
- Arch 编译 HarmonyOS 环境旧指南（思路参考）：<https://github.com/kaiza-hikaru-del/ohos_arch_guide>
- Arch OpenHarmony 源码移植实践（conda py39）：<https://downmars.github.io/zh/posts/2025_03_27-openharmony_source/>
- debtap（deb 转 Arch）：<https://aur.archlinux.org/packages/debtap>
- 中文 WS63 Linux 实战：<https://robomico.cn/posts/ws63-dev-on-linux-zh-CN/>
