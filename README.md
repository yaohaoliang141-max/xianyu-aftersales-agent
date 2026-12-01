# 闲鱼售后专员 Agent（xianyu-aftersales-agent）

这是一个给闲鱼一件代发店用的 AI 售后专员，货源来自 1688。它负责退货、退款，并把闲鱼和 1688 两边对上，保证店主不会“闲鱼退了钱、1688 没退”。

仓库分三部分：

| 部分 | 文件 | 作用 |
|---|---|---|
| 员工档案 | `CLAUDE.md` | 身份、职责、触发词、铁律、工作环境、汇报格式 |
| 岗位手册 1 | `skills/xianyu-1688-sync/` | **“同步”**：补申请 1688 退款、填和核对退货单号、查发货前退款的单 1688 有没有采购 |
| 岗位手册 2 | `skills/xianyu-agree-return/` | **“同意退货”**：按发货单号查出厂家，在 1688 申请退款，在闲管家同意退货并选对厂家的退货地址 |

## 怎么用

对它说：
- **“同步”**：先做三项对账，再自动处理待同意的退货，最后汇报。
- **“同意退货”**：只处理待同意的退货。

## 安装（Claude Code / Claude 桌面版）

1. 把 `CLAUDE.md` 放进你的工作文件夹，以后在这个文件夹里开对话。
2. 把 `skills/` 下的两个文件夹复制到 `~/.claude/skills/`。
3. 复制 `skills/xianyu-agree-return/addresses.example.md` 为 `addresses.md`，填上：
   - 你闲鱼里存的退货地址；
   - 每个厂家对应哪个地址。

   这个文件不要提交到仓库。
4. 设置闲管家开放平台密钥：

   ```powershell
   [Environment]::SetEnvironmentVariable('GF_KEY','你的AppKey','User')
   [Environment]::SetEnvironmentVariable('GF_SECRET','你的AppSecret','User')
   ```

5. 在 Chrome 里登录 1688、超级店长和闲管家网页版（https://www.goofish.pro），并安装 Claude in Chrome 扩展。

换成其他 AI 时，把 `CLAUDE.md` 和两个 `SKILL.md` 一起交给它。它需要能操作浏览器，也需要能运行 Python。

## 安全

- 不付款，不把钱退给买家，不拒绝退款。
- 退货地址必须和厂家的地址核对一致（电话完全相同）才会同意，否则停下来问店主。
- 仓库里没有任何密钥、地址、电话、订单号或店铺数据。
