// 在浏览器控制台 / 自动化工具的 JS 执行里使用。1688 新版订单页内容在 shadow DOM 中。

// 1) 读取页面全部文字（含 shadow DOM）
function walk(root, out) {
  for (const el of root.querySelectorAll('*')) {
    if (el.shadowRoot) { out.push(el.shadowRoot); walk(el.shadowRoot, out); }
  }
  return out;
}
const allText = () => walk(document, []).map(r => r.textContent).join(' ').replace(/\s+/g, ' ');

// 2) 售后列表（tradeStatus=dispute）：取「1688 订单号 → 退款编号 TQ…」
function disputeLinks() {
  const res = [];
  for (const r of walk(document, [])) for (const a of r.querySelectorAll('a')) {
    if (!/refundId=/.test(a.href)) continue;
    let c = a, t = '';
    for (let i = 0; i < 15 && c; i++) {
      c = c.parentElement || c.getRootNode().host;
      if (c && /订单号/.test(c.textContent)) { t = c.textContent; break; }
    }
    const m = t.match(/订单号[：:]?\s*(\d{15,})/);
    res.push((m ? m[1] : '?') + ' ' + a.href.match(/refundId=(\w+)/)[1]);
  }
  return [...new Set(res)];
}

// 3) 运单号 → 1688 采购单号 + 状态（在 air.1688.com 任意页面执行）
//    wb = { "<闲鱼单号>": "<正向运单号>", ... }
async function mapByWaybill(wb, concurrency = 4) {
  const textOf = d => walk(d, []).map(r => r.textContent).join(' ').replace(/\s+/g, ' ');
  async function one(x, w) {
    const f = document.createElement('iframe');
    f.style.cssText = 'width:1200px;height:800px;position:fixed;left:-3000px';
    f.src = '/app/ctf-page/trade-order-list/buyer-order-list.html?word=' + w + '&page=1&pageSize=10';
    document.body.appendChild(f);
    let txt = '';
    for (let i = 0; i < 15; i++) {
      await new Promise(r => setTimeout(r, 1000));
      try { txt = textOf(f.contentDocument); } catch (e) {}
      if (/订单号\s*51\d{17}/.test(txt)) { await new Promise(r => setTimeout(r, 1000)); txt = textOf(f.contentDocument); break; }
    }
    f.remove();
    const parts = txt.split(/订单号\s*(?=51\d{17})/).slice(1);
    return x + ' ' + w + ' -> ' + (parts.map(p => p.slice(0, 19) + ' [' +
      ((p.match(/(退款成功|交易关闭|待买家寄出|待卖家确认收货|待收货|退款中)/g) || []).slice(0, 3).join('/')) + ']').join(' ; ') || 'NONE');
  }
  const keys = Object.keys(wb), out = [];
  for (let i = 0; i < keys.length; i += concurrency)
    out.push(...await Promise.all(keys.slice(i, i + concurrency).map(k => one(k, wb[k]))));
  return out.join('\n');
}
// 「待收货」且无售后 = 还没申请退款；「待买家寄出」= 等买家寄回；「待卖家确认收货」= 已填单号

// 4) 批量读退款详情（先进入 dispute.1688.com 域下任意页面）
async function refundDetails(ids) {
  const out = [];
  for (const id of ids) {
    const t = (await (await fetch('/refund/assureRefundDetail.htm?refundId=' + id)).text())
      .replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    out.push([id,
      (t.match(/订单号[：:]?\s*(\d{15,})/) || [])[1],
      (t.match(/物流公司[：:]?\s*([^\s（(]{2,8})/) || [])[1] || '-',
      (t.match(/运单号[：:]?\s*([A-Z0-9]{8,})/) || [])[1] || '-',
      (t.match(/当前退款状态[：:]?\s*(\S+)/) || [])[1] || ''].join(' '));
  }
  return out.join('\n');
}
