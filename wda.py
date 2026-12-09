#!/usr/bin/env python3
"""WDA 手机驱动小工具（只走本机 127.0.0.1:8100，需先开 usbmux forward）
用法:
  python3 wda.py launch <bundleId>     启动 App
  python3 wda.py shot <路径.png>       截图保存
  python3 wda.py source <路径.xml>     导出当前界面元素树
  python3 wda.py find <关键词>         按文字找元素（打印坐标）
  python3 wda.py taptext <关键词>      找到并点击包含该文字的元素
  python3 wda.py settext <关键词> <内容>  找到输入框并填入内容
  python3 wda.py keys <内容>           向当前焦点输入文字
  python3 wda.py tap <x> <y>           按坐标点击
  python3 wda.py home                  回主屏幕
"""
import sys, json, base64, urllib.request

BASE = "http://127.0.0.1:8100"
SID_FILE = "/tmp/wda-session.txt"

def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
                               headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as resp:
        return json.loads(resp.read().decode())

def session():
    try:
        sid = open(SID_FILE).read().strip()
        if sid:
            req("GET", f"/session/{sid}/source")  # 验活
            return sid
    except Exception:
        pass
    out = req("POST", "/session", {"capabilities": {"alwaysMatch": {}, "firstMatch": [{}]}})
    sid = out.get("sessionId") or out.get("value", {}).get("sessionId")
    open(SID_FILE, "w").write(sid)
    return sid

def eid_of(el):
    return el.get("ELEMENT") or el.get("element-6066-11e4-a52e-4f735466cecf")

def find(sid, text):
    out = req("POST", f"/session/{sid}/elements",
              {"using": "xpath", "value": f"//*[contains(@label,'{text}') or contains(@name,'{text}') or contains(@value,'{text}')]"})
    return out.get("value", [])

def rect(sid, eid):
    return req("GET", f"/session/{sid}/element/{eid}/rect").get("value", {})

def main():
    cmd = sys.argv[1]
    sid = session()
    if cmd == "launch":
        req("POST", f"/session/{sid}/app/launch", {"bundleId": sys.argv[2]})
        print("已启动", sys.argv[2])
    elif cmd == "shot":
        out = req("GET", "/screenshot")
        open(sys.argv[2], "wb").write(base64.b64decode(out["value"]))
        print("截图已存", sys.argv[2])
    elif cmd == "source":
        out = req("GET", f"/session/{sid}/source")
        open(sys.argv[2], "w").write(out["value"])
        print("元素树已存", sys.argv[2], len(out["value"]), "字节")
    elif cmd in ("find", "taptext"):
        els = find(sid, sys.argv[2])
        print("找到", len(els), "个")
        for el in els[:10]:
            eid = eid_of(el)
            rc = rect(sid, eid)
            print(" rect:", rc)
            if cmd == "taptext":
                req("POST", f"/session/{sid}/element/{eid}/click", {})
                print(" 已点击第一个匹配元素")
                break
    elif cmd == "settext":
        els = find(sid, sys.argv[2])
        if not els:
            print("没找到输入框"); return
        eid = eid_of(els[0])
        req("POST", f"/session/{sid}/element/{eid}/click", {})
        req("POST", f"/session/{sid}/element/{eid}/value", {"value": list(sys.argv[3])})
        print("已填入", sys.argv[3])
    elif cmd == "keys":
        req("POST", f"/session/{sid}/keys", {"value": list(sys.argv[2])})
        print("已输入")
    elif cmd == "tap":
        req("POST", f"/session/{sid}/wda/tap", {"x": float(sys.argv[2]), "y": float(sys.argv[3])})
        print("已点击", sys.argv[2], sys.argv[3])
    elif cmd == "home":
        req("POST", f"/session/{sid}/wda/pressButton", {"name": "home"})
        print("已回主屏幕")

if __name__ == "__main__":
    main()
