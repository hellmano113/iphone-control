# iPhone Control — 用 Mac 全自动操控 iPhone（Appium + WebDriverAgent + pymobiledevice3）

在 Mac 上通过 USB 操控自己的 iPhone：打开任意 App、读界面元素、点击、输入、滑动、截图。
方案由 Appium + WebDriverAgent（WDA）+ pymobiledevice3 组成，三个开源项目均已做过静态安全审计（见 `AUDIT-REPORT.md`）。

**安全模型（务必遵守）**：Mac 本机 + USB 直连 + 所有端口只绑 `127.0.0.1` + 用完即停。
WDA / Appium 的控制通道**无认证**，绝不要把 8100 / 9100 / 4723 端口暴露到局域网或做路由器转发。

已实测环境（2026-12-09 跑通）：
- MacBook Air，macOS 15.6.1（Sequoia，Build 24G90）
- iPhone，iOS 18.5（保持不升级）
- Xcode 16.4（Build 16F6）/ Appium 4.0.2（仅 XCUITest 驱动）/ pymobiledevice3 11.72.1 / WDA 16.15.3

---

## 一、一次性安装

### 1. Xcode（注意版本坑）

- macOS 15.6.1 **装不了 App Store 最新版 Xcode**（要求 macOS 26.6+），不要尝试升级系统。
- 去 [Apple Developer Downloads](https://developer.apple.com/download/all/) 下载历史版 **Xcode 16.4**（`.xip` 约 2.83 GB），解压后把 Xcode.app 放进「应用程序」。
- 首次打开 Xcode 后，若提示某版本 iOS「not installed」，点 **Get** 下载对应平台组件——这只下载到 Mac，**不会升级手机**。iOS 18.5 正好是 Xcode 16.4 原生支持的最高版本。

### 2. 运行安装脚本

```bash
bash install-on-mac.sh
```

脚本内容：检查 Xcode/Homebrew → 装 Node（缺了才装）→ 装 Appium + 仅 XCUITest 驱动 → 用 **pipx** 装 pymobiledevice3 → 克隆 WebDriverAgent 到 `~/iphone-control/WebDriverAgent`。

已知坑：这台 Mac 的 Python 是 Homebrew 管理的，直接 pip 装会撞 PEP 668（externally-managed-environment）。脚本已改为 pipx 路线，并会先升级 pipx 的共享 pip；若 pipx 报 uv 版本过低，先升级共享 pip 再装。

### 3. 给 WebDriverAgentRunner 签名（在 Xcode 里，只做一次）

1. 打开 `~/iphone-control/WebDriverAgent/WebDriverAgent.xcodeproj`
2. 点导航器顶部**蓝色工程图标** → TARGETS 里选 **WebDriverAgentRunner** → Signing & Capabilities
   （选黄色文件夹是找不到 Signing 页的）
3. 勾选 Automatically manage signing，Team 选自己的 Personal Team
4. Bundle Identifier 改成唯一的，如 `com.hao.WebDriverAgentRunner`（与人冲突才需要改）

注意：电脑上只保留 `~/iphone-control/WebDriverAgent` 这一份工程。家目录若有第二份副本，
在错的副本里跑命令会报「requires a development team」。

---

## 二、每次使用：三条命令拉起整条链路

保持三个终端窗口/标签各跑一条，前两条是常驻进程，**不要关**：

**终端 1 — 启动 WDA（装到手机并起服务）**

```bash
cd ~/iphone-control/WebDriverAgent
xcodebuild -project WebDriverAgent.xcodeproj -scheme WebDriverAgentRunner \
  -destination 'platform=iOS,name=Hao的iPhone' -allowProvisioningUpdates test
```

- `-allowProvisioningUpdates` 必带：命令行默认关自动签名，不带会报
  `No profiles for '...xctrunner' were found`。
- 成功标志：输出 `ServerURLHere->http://<手机局域网IP>:8100<-ServerURLHere`，
  且进程不退出（WDA 靠这个 test 进程活着，属正常）。
- 手机上若提示：USB 连接点「信任此电脑」；设置 → 隐私与安全性 → 开发者模式 打开；
  设置 → 通用 → VPN与设备管理 里信任开发者证书。

> Xcode 图形界面里 Product → Test 变灰，多半是顶部工具栏的 **Scheme 没选 WebDriverAgentRunner**
> （在 TARGETS 里选对 target 不等于选对 scheme）。终端命令无此问题，优先用命令。

**终端 2 — USB 端口转发（把手机 8100 映射到 Mac 的 127.0.0.1）**

```bash
pymobiledevice3 usbmux forward 8100 8100
```

无任何输出、一直挂着 = 正常工作。

**终端 3 — 验证链路**

```bash
curl http://127.0.0.1:8100/status
```

返回 JSON 中 `"state" : "success"`、`"ready" : true` 即通。

---

## 三、操控手机（wda.py 驱动脚本）

```bash
cd <本仓库目录>
python3 wda.py launch com.meituan.imeituan        # 启动 App（包名见下）
python3 wda.py shot /tmp/shot.png                 # 截图
python3 wda.py source /tmp/source.xml             # 导出界面元素树
python3 wda.py find 搜索                           # 按文字找元素及坐标
python3 wda.py taptext 搜索                        # 点击包含该文字的元素
python3 wda.py settext 关键词 要输入的内容           # 找输入框并填字
python3 wda.py tap 200 400                        # 按坐标点击
python3 wda.py home                               # 回主屏幕
```

常用包名：美团 `com.meituan.imeituan`、大众点评 `com.dianping.dpscope`、抖音 `com.ss.android.ugc.aweme`。
查全部已装 App 的包名：`pymobiledevice3 apps list`。

Appium 用法（可选）：`appium --address 127.0.0.1 --port 4723` 启动后建会话，
capabilities 里加 `"appium:webDriverAgentUrl": "http://127.0.0.1:8100"` 即可复用已跑起来的 WDA，不重复装。

## 四、用完关停

1. 在终端 1、终端 2 分别按 `Ctrl+C`（停 WDA 与转发）
2. 拔 USB
3. （可选）删除手机上的 WebDriverAgentRunner

## 文件说明

| 文件 | 内容 |
|---|---|
| `install-on-mac.sh` | 一次性安装脚本（Appium / pymobiledevice3 / WDA 源码） |
| `RUN-GUIDE.md` | 日常运行指南（简版） |
| `AUDIT-REPORT.md` | 三个开源项目的安全审计报告与风险说明 |
| `wda.py` | 零依赖（仅标准库）的 WDA 驱动脚本 |
