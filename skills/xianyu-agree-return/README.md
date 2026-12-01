# xianyu-agree-return

闲鱼一件代发（货源在 1688）的“同意退货”技能。对 AI 说 **“同意退货”**，它会：

1. 用闲管家 API 找出买家刚申请、等你同意的退货；
2. 用每单的发货单号在 1688 查出是哪个厂家发的货；
3. 在 1688 申请退款，选「与卖家协商一致」和「自行寄回」；
4. 在闲管家软件里同意闲鱼退货，并选择**这个厂家**的退货地址（不同商品退给不同厂家）；
5. 回读确认，并列表汇报。

地址规则：
- 厂家在地址表里有地址：直接用。
- 没有地址：不点同意，先告诉店主。
- 1688 厂家给的地址和表里对不上：不点同意。

它绝不会把钱退给买家，也不会拒绝退款。

日常对账（补申请退款、填退货单号）请用 [xianyu-1688-sync](https://github.com/yaohaoliang141-max/xianyu-1688-sync)，触发词是“同步”。

## 文件

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 技能本体，包括步骤、地址硬规则和禁止事项 |
| `addresses.example.md` | 厂家 → 退货地址对照表模板，复制成 `addresses.md` 后填写（不提交） |
| `scripts/pending_returns.py` | 列出待同意的退货申请 |
| `scripts/goofish_api.py` | 闲管家开放平台 API 调用 |

## 使用

- **Claude**：把文件夹放到 `~/.claude/skills/xianyu-agree-return/`，再写好 `addresses.md`。
- **其他 AI**：把 `SKILL.md` 和你的 `addresses.md` 一起交给它。它需要能操作桌面软件（闲管家），也需要能操作浏览器（已登录 1688）。

环境变量 `GF_KEY` 和 `GF_SECRET` 的设置方法同 xianyu-1688-sync。
