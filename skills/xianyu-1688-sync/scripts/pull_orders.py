"""拉取全部闲鱼订单，列出同步要处理的单。

输出两段：
  1. 已发货且有退货退款的单（任务 1、2）：订单号、refund_status、正向运单号
  2. 最近 N 小时（默认 72）发货前退款的单（任务 3）
用法:  python pull_orders.py [hours] [--json out.json]
"""
import datetime
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from goofish_api import call  # noqa: E402

STATUS = {1: "待处理", 2: "待买家退货", 3: "已寄回", 4: "关闭", 5: "退款成功", 6: "拒绝", 8: "待确认地址"}


def fetch_all():
    orders, page = [], 1
    while True:
        r = call("/api/open/order/list", {"page_no": page, "page_size": 100})
        batch = (r.get("data") or {}).get("list") or []
        orders += batch
        if len(batch) < 100 or page > 50:
            return orders
        page += 1


def fmt(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%m-%d %H:%M") if ts else "-"


def main():
    args = sys.argv[1:]
    hours = int(args[0]) if args and args[0].isdigit() else 72
    orders = fetch_all()
    if "--json" in args:
        json.dump(orders, open(args[args.index("--json") + 1], "w", encoding="utf-8"), ensure_ascii=False)
    now = time.time()
    print(f"共 {len(orders)} 单\n")
    print("== 发货后退货退款（任务1/2）==")
    for o in orders:
        if o.get("consign_time") and o["refund_status"] in (1, 2, 3, 8):
            print(o["order_no"], STATUS.get(o["refund_status"]), "发货", fmt(o["consign_time"]),
                  o.get("express_name"), o.get("waybill_no"), o["goods"]["title"][:16])
    print(f"\n== 最近 {hours}h 发货前退款（任务3）==")
    for o in orders:
        t = o.get("refund_time") or 0
        if not o.get("consign_time") and o.get("pay_time") and o["refund_status"] in (1, 5, 8) and t > now - hours * 3600:
            print(o["order_no"], STATUS.get(o["refund_status"]), "付款", fmt(o["pay_time"]),
                  "退款", fmt(t), o["goods"]["title"][:16])


if __name__ == "__main__":
    main()
