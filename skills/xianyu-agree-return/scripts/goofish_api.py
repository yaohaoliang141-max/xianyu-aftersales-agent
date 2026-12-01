"""闲管家开放平台 API 最小客户端。密钥只从环境变量 GF_KEY / GF_SECRET 读取。

用法:  python goofish_api.py /api/open/order/list '{"page_no":1,"page_size":100}'
"""
import hashlib
import json
import os
import sys
import time
import urllib.request

BASE = "https://open.goofish.pro"


def _creds():
    key, secret = os.environ.get("GF_KEY"), os.environ.get("GF_SECRET")
    if not key or not secret:
        sys.exit("缺少环境变量 GF_KEY / GF_SECRET（闲管家开放平台 AppKey / AppSecret）")
    return key, secret


def call(path, data):
    key, secret = _creds()
    body = json.dumps(data, separators=(",", ":"))
    ts = int(time.time())
    body_md5 = hashlib.md5(body.encode()).hexdigest()
    sign = hashlib.md5(f"{key},{body_md5},{ts},{secret}".encode()).hexdigest()
    url = f"{BASE}{path}?appid={key}&timestamp={ts}&sign={sign}"
    req = urllib.request.Request(url, body.encode(), {"content-type": "application/json;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


if __name__ == "__main__":
    print(json.dumps(call(sys.argv[1], json.loads(sys.argv[2])), ensure_ascii=False, indent=1))
