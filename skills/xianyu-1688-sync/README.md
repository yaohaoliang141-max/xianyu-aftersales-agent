# xianyu-1688-sync

闲鱼一件代发（上游 1688）的售后“同步”对账技能。目的是防止闲鱼退了钱、1688 却没退。

对 AI 说 **“同步”**，它会依次完成三件事：

1. 闲鱼买家发货后申请退货、1688 还没申请的 → 在 1688 申请退款（「与卖家协商一致」+「自行寄回」）
2. 买家已经寄回的 → 把退货运单号填到 1688，已填的逐单核对，填错的改掉
3. 闲鱼发货前就退款的 → 查 1688 是否已采购，已付款未发货的申请仅退款，已发货的交给店主决定

完整流程、规则和坑都写在 [SKILL.md](SKILL.md) 里。

## 文件

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 技能本体：触发词、三个任务、数据入口、注意事项 |
| `scripts/goofish_api.py` | 闲管家开放平台 API 签名与调用 |
| `scripts/pull_orders.py` | 拉取闲鱼订单，列出需要同步的单 |
| `reference/1688-snippets.js` | 1688 页面（shadow DOM）读取、运单号批量映射、退款详情批量核对 |

## 使用

- **Claude Code / Claude 桌面版**：把整个文件夹放进 `~/.claude/skills/xianyu-1688-sync/`。
- **其他 AI**：把 `SKILL.md` 当作说明书交给它，再给它浏览器自动化能力（需已登录 1688）和 Python 环境。

需要的环境变量（闲管家开放平台 → 自研应用）：

```powershell
[Environment]::SetEnvironmentVariable('GF_KEY','你的AppKey','User')
[Environment]::SetEnvironmentVariable('GF_SECRET','你的AppSecret','User')
```

```powershell
python scripts/pull_orders.py 72
```

## 安全

- 仓库里不包含任何密钥或订单数据。
- 技能禁止 AI 付款，也禁止 AI 选择「上门取件」。
