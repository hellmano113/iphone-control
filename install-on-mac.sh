#!/bin/bash
# iPhone App 控制栈安装脚本（在 MacBook Air 上运行）
# 方案：Appium + WebDriverAgent + pymobiledevice3，全部只绑本机、USB 直连
# 安全约定：不装 storage 等多余插件；不改系统设置；每一步失败即停
set -e
echo "== 0. 前置检查 =="
if ! xcodebuild -version >/dev/null 2>&1; then
  echo "未检测到 Xcode。请先安装 Xcode：App Store 版要求最新 macOS，若你的系统装不上，"
  echo "请去 Apple Developer 官网下载历史版 Xcode 16.4（.xip），装好后打开一次同意许可，"
  echo "再在 Xcode 里下载对应 iOS 版本的平台组件，然后重跑本脚本。"
  exit 1
fi
xcodebuild -version
if ! command -v brew >/dev/null 2>&1; then
  echo "未检测到 Homebrew。请先按 https://brew.sh 的官方命令安装，再重跑本脚本。"
  exit 1
fi

echo "== 1. Node.js（Appium 运行环境） =="
command -v node >/dev/null 2>&1 || brew install node
node --version

echo "== 2. Appium 本体 + 仅装 XCUITest 驱动 =="
npm install -g appium@latest
appium driver list --installed | grep -q xcuitest || appium driver install xcuitest
appium --version

echo "== 3. pymobiledevice3（设备层工具） =="
# 注意：Homebrew 的 Python 受 PEP 668 保护，直接 pip install 会报
# externally-managed-environment。实测可行的是 pipx 路线。
command -v pipx >/dev/null 2>&1 || brew install pipx
pipx ensurepath
# pipx 自带的共享 pip 若版本过低会拒绝安装，先升上去（若路径不存在则跳过）
[ -x ~/.local/pipx/shared/bin/python ] && ~/.local/pipx/shared/bin/python -m pip install -U pip || true
pipx install pymobiledevice3
pymobiledevice3 --help >/dev/null && echo "pymobiledevice3 OK"

echo "== 4. 拉取 WebDriverAgent 源码（签名步骤在指南里手动做） =="
mkdir -p ~/iphone-control && cd ~/iphone-control
[ -d WebDriverAgent ] || git clone https://github.com/appium/WebDriverAgent.git
echo "WDA 已在 ~/iphone-control/WebDriverAgent"

echo ""
echo "安装部分完成。下一步（必须你本人操作）："
echo "1) 用数据线把 iPhone 连上 Mac，手机上点『信任此电脑』，保持解锁"
echo "2) 按指南用 Xcode 打开 WebDriverAgent 工程并签名运行到手机上"
echo "3) 回来告诉 Muse，我给你验证和启动命令（只绑 127.0.0.1）"
