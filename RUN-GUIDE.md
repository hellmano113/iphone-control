# iPhone 控制栈运行指南（安全配置版）

架构：Mac 上跑 Appium（只绑 127.0.0.1）→ USB 直连 iPhone 上的 WebDriverAgent（USE_IP=127.0.0.1）→ 操控 App。pymobiledevice3 负责设备层（连接检查、截图、装卸）。

## 一、安装（Mac 上执行一次）
运行 `install-on-mac.sh`。前置：Xcode（App Store 装）、Homebrew。脚本只装 Appium 本体 + xcuitest 驱动 + pymobiledevice3，并把 WDA 源码拉到 `~/iphone-control/`。不装 storage 插件。

## 二、WDA 签名（只能你本人在 Xcode 里做，一次性）
1. iPhone 数据线连 Mac，手机点「信任此电脑」，设置里打开「开发者模式」（设置 → 隐私与安全性 → 开发者模式），重启后确认。
2. Xcode 打开 `~/iphone-control/WebDriverAgent/WebDriverAgent.xcodeproj`。
3. 选中 WebDriverAgentRunner target → Signing & Capabilities → 勾选 Automatically manage signing → Team 选你的个人 Apple ID（免费账号即可）。
4. 若提示 Bundle ID 冲突，把 Bundle Identifier 改成独一无二的，如 com.hao.WebDriverAgentRunner。
5. 顶部设备选你的 iPhone，点运行（▶）。首次会在手机上装一个 WebDriverAgent 应用。
6. 手机上到 设置 → 通用 → VPN 与设备管理 → 信任你的开发者 App。

## 三、启动（每次使用时）
```bash
# 终端1：端口转发（USB → 本机 8100/9100，不暴露局域网）
python3 -m pymobiledevice3 usbmux forward 8100 8100
# 终端2：启动 Appium，只绑本机
appium --address 127.0.0.1 --port 4723
```
WDA 启动时确保环境变量 USE_IP=127.0.0.1（通过 Appium 的 xcuitest 能力项 webDriverAgentUrl 或启动参数设置，验证时由 Muse 给具体命令）。

## 四、用完即停
- 退出 Appium（Ctrl+C）、断开转发、手机上划掉 WDA。
- 不用时不要让 tunneld 常驻（pymobiledevice3 的远程隧道需要 sudo，非必要不开）。

## 五、红线
- 不在公共/公司 Wi-Fi 下裸跑 WDA 和 Appium（无认证，绑了 127.0.0.1 后局域网够不到，但别改回 0.0.0.0）。
- 不把 8100/9100/4723 做任何路由器端口映射。
- 配对记录（~/Library/Lockdown 或工具导出）当密钥保管，不外发。
