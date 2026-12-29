import os, json, asyncio, urllib.request
import websockets
APPID=os.environ["QQ_APPID"]; SECRET=os.environ["QQ_SECRET"]
VERSION="V1.9.3"; WEB="http://42.194.194.77:8989/play/"
def handle(text):
    t=(text or "").strip().lower()
    if t.startswith("/"): t=t[1:]
    m={"help":"指令：掼蛋 / 安卓 / 苹果 / 网页","帮助":"指令：掼蛋 / 安卓 / 苹果 / 网页",
    "android":"一起来掼蛋 V1.9.3 安卓下载：https://qian.baqian.space/download/V1.9.3/YiQiLaiGuanDan-V1.9.3.apk",
    "安卓":"一起来掼蛋 V1.9.3 安卓下载：https://qian.baqian.space/download/V1.9.3/YiQiLaiGuanDan-V1.9.3.apk",
    "ios":"一起来掼蛋 V1.9.3 苹果下载：https://qian.baqian.space/download/V1.9.3/YiQiLaiGuanDan-V1.9.3.ipa",
    "苹果":"一起来掼蛋 V1.9.3 苹果下载：https://qian.baqian.space/download/V1.9.3/YiQiLaiGuanDan-V1.9.3.ipa",
    "web":"网页直接玩："+WEB,"网页":"网页直接玩："+WEB,
    "guandan":"一起来掼蛋 V1.9.3\n网页直接玩："+WEB+"\n发 安卓 或 苹果 拿下载",
    "掼蛋":"一起来掼蛋 V1.9.3\n网页直接玩："+WEB+"\n发 安卓 或 苹果 拿下载"}
    return m.get(t)
def token():
    req=urllib.request.Request("https://bots.qq.com/app/getAppAccessToken",data=json.dumps({"appId":APPID,"clientSecret":SECRET}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(req))["access_token"]
def send(path,payload):
    req=urllib.request.Request("https://api.sgroup.qq.com"+path,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"QQBot "+token()})
    print(urllib.request.urlopen(req).read().decode()[:200])
async def main():
    while True:
        try:
            req=urllib.request.Request("https://api.sgroup.qq.com/gateway",headers={"Authorization":"QQBot "+token()})
            url=json.load(urllib.request.urlopen(req))["url"]
            async with websockets.connect(url) as ws:
                hello=json.loads(await ws.recv()); interval=hello["d"]["heartbeat_interval"]/1000
                await ws.send(json.dumps({"op":2,"d":{"token":"QQBot "+token(),"intents":(1<<25)|(1<<26),"shard":[0,1]}}))
                async def hb():
                    while True:
                        await asyncio.sleep(interval); await ws.send(json.dumps({"op":1,"d":None}))
                asyncio.create_task(hb())
                async for raw in ws:
                    e=json.loads(raw)
                    if e.get("t") in ("GROUP_AT_MESSAGE_CREATE","C2C_MESSAGE_CREATE"):
                        d=e["d"]; reply=handle(d.get("content",""))
                        if not reply: continue
                        if e["t"]=="GROUP_AT_MESSAGE_CREATE":
                            send(f"/v2/groups/{d['group_openid']}/messages",{"content":reply,"msg_type":0,"msg_id":d["id"]})
                        else:
                            send(f"/v2/users/{d['author']['user_openid']}/messages",{"content":reply,"msg_type":0,"msg_id":d["id"]})
        except Exception as ex:
            print("reconnect",ex); await asyncio.sleep(5)
asyncio.run(main())
