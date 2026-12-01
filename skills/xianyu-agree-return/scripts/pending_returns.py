"""列出闲鱼上等待商家处理的退货/退款申请。

A. 已发货 + refund_status 1/8 → 待同意退货（本技能处理）
B. 未发货 + refund_status 1/8 → 发货前退款申请（不归本技能，只列出）
"""
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from goofish_api import call  # noqa: E402


def fetch(status):
    out, page = [], 1
    while True:
        r = call("/api/open/order/list", {"page_no": page, "page_size": 100, "refund_status": status})
        batch = (r.get("data") or {}).get("list") or []
        out += batch
        if len(batch) < 100 or page > 20:
            return out
        page += 1


def fmt(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%m-%d %H:%M") if ts else "-"


def main():
    rows = fetch(1) + fetch(8)
    a = [o for o in rows if o.get("consign_time")]
    b = [o for o in rows if not o.get("consign_time")]
    print(f"== A. 待同意退货（已发货）: {len(a)} ==")
    for o in a:
        print(o["order_no"], "status", o["refund_status"], "发货", fmt(o["consign_time"]),
              o.get("express_name"), o.get("waybill_no"), o["goods"]["title"][:20])
    print(f"\n== B. 发货前退款申请（不归本技能）: {len(b)} ==")
    for o in b:
        print(o["order_no"], "status", o["refund_status"], "付款", fmt(o.get("pay_time")), o["goods"]["title"][:20])


if __name__ == "__main__":
    main()
