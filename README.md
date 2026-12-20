# 闲鱼售后专员 Agent

**闲鱼一件代发（货源 1688）的售后技能。对 Claude 说一句“同步”，它去查闲鱼和 1688，把退货、退款两边对上，再给你一张汇报表。**

[看演示](#演示) · [它做什么](#它做什么) · [安装](#安装) · [使用](#使用) · [安全边界](#安全边界) · [局限](#局限)

![说一句“同步”，两边售后对上账](docs/images/cover.png)

## 解决什么问题

一件代发的每一单，在闲鱼有一份订单，在 1688 有一份采购单。买家在闲鱼退货或退款后，你还得去 1688 再申请一次退款。漏了这一步，就是闲鱼退了钱、1688 没退，货款自己承担。

这个仓库把这套核对流程写成了 Claude 能照着做的技能：用单号匹配订单，该申请的申请，该填单号的填单号，拿不准的停下来问你。

## 演示

[![演示动图，点击看高清视频](docs/demo.gif)](docs/demo.mp4)

动图看不清时，点它打开[高清视频](docs/demo.mp4)（约 1 分 13 秒，无声，有字幕）。

> 本页的截图和视频都是按技能实际流程重绘的**模拟界面**，单号、厂家、电话全是演示数据。真实的闲鱼、闲管家和 1688 页面长得不一样。

## 它做什么

```mermaid
flowchart LR
    A["你说：同步"] --> B["查闲鱼<br/>哪些单在退"]
    B --> C["查 1688<br/>找到对应采购单"]
    C --> D["补申请退款<br/>填退货单号<br/>查发货前退款"]
    D --> E["核对厂家地址<br/>同意退货"]
    E --> F["汇报<br/>要你决定的单独列出"]
```

| 遇到的情况 | Claude 怎么做 |
|---|---|
| 已发货，买家要退，1688 还没有售后 | 在 1688 申请退货退款，原因选「与卖家协商一致」，方式选「自行寄回」 |
| 买家已经寄回 | 从闲管家读出退货运单号，填到 1688；填过的逐单核对 |
| 发货前就退款，1688 还没采购 | 不用管 |
| 发货前就退款，1688 待发货 | 在 1688 申请仅退款 |
| 发货前就退款，1688 已发货 | 不操作，列出来由你决定 |
| 买家等你同意退货 | 按发货单号查出厂家，地址核对一致才同意；没有地址或对不上就停 |

### 画面

<table>
  <tr>
    <td width="50%"><img src="docs/images/02-xianyu.png" alt="查闲鱼：列出正在退货、退款的订单"><br><b>查闲鱼</b>：脚本列出正在退的单</td>
    <td width="50%"><img src="docs/images/03-lookup.png" alt="查 1688：用发货单号搜索采购单"><br><b>查 1688</b>：用发货单号找采购单</td>
  </tr>
  <tr>
    <td><img src="docs/images/04-refund.png" alt="在 1688 申请退款，退货方式改为自行寄回"><br><b>补申请退款</b>：退货方式改成自行寄回</td>
    <td><img src="docs/images/05-waybill.png" alt="把买家的退货单号填到 1688"><br><b>填退货单号</b>：填完再核对</td>
  </tr>
  <tr>
    <td><img src="docs/images/07-agree.png" alt="核对厂家地址后同意退货，没有地址则停下"><br><b>同意退货</b>：地址没核对上就不点</td>
    <td><img src="docs/images/08-report.png" alt="汇报表：处理结果和需要店主决定的单"><br><b>汇报</b>：要你决定的单独标出</td>
  </tr>
</table>

## 安装

### 先准备好

- Claude Code 或 Claude 桌面版，Chrome 里装好 Claude in Chrome 扩展
- Python 3（脚本只用标准库，不用装依赖）
- 闲管家账号，以及闲管家开放平台自研应用的 AppKey 和 AppSecret
- Chrome 已登录 1688、超级店长、闲管家网页版 <https://www.goofish.pro>（必须带 `www`）

下面的命令用于 Windows PowerShell。

### 1. 下载并放好技能

```powershell
git clone https://github.com/yaohaoliang141-max/xianyu-aftersales-agent.git
cd xianyu-aftersales-agent
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse skills\* "$HOME\.claude\skills\"
```

再把 `CLAUDE.md` 放进你平时做售后的工作文件夹，以后在那个文件夹里开对话。

### 2. 填厂家地址表

```powershell
cd "$HOME\.claude\skills\xianyu-agree-return"
Copy-Item addresses.example.md addresses.md
```

打开 `addresses.md`，写上每个 1688 厂家对应哪个退货地址。这些地址也要先存进闲管家网页版的「收发地址」，同意退货时才选得到。`addresses.md` 已在 `.gitignore` 里，不要提交。

### 3. 设置密钥

```powershell
[Environment]::SetEnvironmentVariable('GF_KEY','你的AppKey','User')
[Environment]::SetEnvironmentVariable('GF_SECRET','你的AppSecret','User')
```

设好后重新打开终端和 Claude。密钥只放在环境变量里，不要写进文件或聊天。

### 4. 检查能不能读到订单

```powershell
python "$HOME\.claude\skills\xianyu-1688-sync\scripts\pull_orders.py" 72
```

这条命令只读取订单，不做任何修改。能看到订单汇总就说明接通了。

## 使用

| 你说 | 它做什么 |
|---|---|
| **同步** | 三项对账，加上待同意的退货，最后一起汇报 |
| **同意退货** | 只处理待同意的退货申请 |

建议每天说一次“同步”，1688 退货通常要求 7 天内填单号。第一次用时在旁边看着，确认它选的地址和退款方式都对。投诉单之类的特殊单，提前告诉它跳过。

## 安全边界

**它不会做：**

- 付款，或点批量免密支付
- 把钱退给买家，或拒绝退款
- 选「上门取件」
- 订单已发货、买家只要退款不退货时，替你点同意

**它会停下来问你：**

- 厂家没有登记地址，或电话对不上
- 用发货单号搜不到 1688 采购单，或搜出多个不同厂家
- 1688 已经发货，闲鱼却在发货前退了款

**它会真的提交：** 在 1688 申请退款、填写退货运单号，在闲管家同意退货。这些都会影响真实订单。

以上边界写在技能说明里，由 Claude 遵守，不是程序层面的强制锁。涉及钱的权限，仍然建议你自己把关。

仓库里没有任何密钥、地址、电话、订单号或店铺数据。

## 局限

- 靠浏览器操作网页，闲管家或 1688 改版后，步骤可能要跟着改。
- 超级店长的页面读不到文字，只能截图逐屏看，会慢一些。
- 1688 的退货运单号每单只能改一次，所以提交前要核对。
- 要等你说“同步”才会开始，仓库里没有定时运行的功能。

## 仓库结构

```text
CLAUDE.md                     员工档案：职责、触发词、铁律、汇报格式
skills/
  xianyu-1688-sync/           “同步”：三项对账
    SKILL.md                  完整步骤和规则
    scripts/                  读取闲鱼订单
    reference/                读取 1688 页面的代码片段
  xianyu-agree-return/        “同意退货”：查厂家、核对地址、同意
    SKILL.md
    addresses.example.md      地址表模板
    scripts/                  列出待同意的退货
docs/                         本页用到的截图和视频
```

两个技能也可以单独安装：[xianyu-1688-sync](https://github.com/yaohaoliang141-max/xianyu-1688-sync)、[xianyu-agree-return](https://github.com/yaohaoliang141-max/xianyu-agree-return)。

换成其他 AI 时，把 `CLAUDE.md` 和两个 `SKILL.md` 一起交给它。它需要能操作浏览器，也能运行 Python。
