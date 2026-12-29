# 科技爱好者日刊（第 6 期）：电脑被悄悄查了一遍

2026年12月30日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

12 月 15 日到 27 日，Anthropic 在 Claude 桌面版里跑了一轮没人知道的检查。一位网名 WildVariable 的中国开发者把它解了出来：一个代号 Umber Finch 的加密模块，会在你的电脑上做 153 次系统查询，生成一份 136 个字段的报告。12 月 29 日，[Anthropic 把它关掉了](https://support.claude.com/en/articles/19289096-removing-a-fraud-prevention-test-from-claude)，代码从客户端移除，数据删除，同时补了一篇说明。

![Claude 桌面版的设备检查模块](https://lovehin.github.io/tech-daily/images/issue-006/claude-umber-finch.jpg)

*图：The Verge*

按官方文档，被收走的东西包括机器 ID、硬件序列号、安全芯片（TPM）里的公钥，这几样在本地哈希过；处理器、内存、显卡和磁盘型号；系统版本、磁盘有没有加密、杀毒软件的状态；网络连接类型，包括有没有用 VPN 或代理；时区、语言、国家；这台机器是不是被远程访问、是不是雇主管着的；还有装了哪些“能伪装设备”的工具。

Anthropic 说这是反欺诈测试，不到 10% 的 Free、Pro、Max、Ultra 账号被抽到，Team、企业版、API 和终端里的 Claude Code 都没跑，也没有读聊天和文档。理由听起来站得住：最近有人批量注册假号，再卖给被封过或者住在不支持地区的人。

问题在下一句。官方的措辞是，这段代码“比测试需要的范围更宽，可能让它可以接触到我们并没有收集的数据”。翻成人话：他们自己也不确定多出来的能力能碰到什么。做过安全的人会知道这句话有多重——权限扩出去以后，边界不是设计出来的，是事后发现的。

还有一层设计我一直在想。这个模块是加密的，客户端要等服务器发来密钥才会启动，本地日志里留得下属于它的痕迹，却留不下内容。[The Verge](https://www.theverge.com/ai-artificial-intelligence/1063167/anthropic-claude-umber-finch-module-device-scanner) 的报道里，用户骂的词是 spyware。一个能被远程开关的检测模块，本质上是一条随时可以打开的通道，不是一次性的业务代码。今天开它是为了查账号农场，明天开它查什么，用户既看不到，也没有退出选项。

被骂也不算冤。Hacker News 上[那条“该卸载 Claude 了”的帖子](https://de-claude.net/)拿了 1940 分，还有人[写了个 Python 脚本](https://github.com/LayoutXML/Umber-Finch-check)，读本地记录和日志，告诉你检查在你机器上走到哪一步——没启动、启动了，还是报告已经被服务器收下。

Anthropic 处理得算快。三天之内认了、停了、删了，版本号也列清楚了：稳定渠道 20.3155.2 以上就没有这段代码。这一点值得说一句。但“以后类似测试我们会想办法更透明”，放在隐私这件事上不算承诺，因为它没说清透明是指事先告诉你，还是事后补一篇文档。

我的判断是，反欺诈确实需要，查设备本身也不是错；错的是默认用户不需要知道。一个每天读你文件的桌面应用，可以安静地查你的显卡型号、杀毒软件和有没有挂代理，这条线一旦被跨过去，很难相信它下次越过去时会自己停下。

## 一句话新闻

1、[中国航天一年发射 99 次](http://www.xinhuanet.com/20261229/4e2da42ff9c748e485fbb6aececfa178/c.html)

2026 年我国航天发射 99 次，再创新高，其中商业航天发射 66 次，占全年的三分之二，海上发射完成 11 次。国家航天局说，预计 2027 年全年发射次数将突破 100 次。

2、[Google 测试环境被入侵，两份模型代码被拷走](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/)

12 月 24 日到 25 日，有人利用一名员工的凭证，从一个独立的云端测试环境里拷走 Gemini 4 Hydrogen 和 Gemini 4 Carbon 的代码副本。Google 说不存在模型被篡改、内部人员参与，也没有客户数据或训练数据被访问的迹象。

3、[PlayStation 的隐私政策，没有 AI 的退出按钮](https://www.notebookcheck.net/New-PlayStation-Privacy-Policy-lets-Sony-train-AI-on-personal-data-with-no-opt-out.1488073.0.html)

新版政策 9 月 29 日就生效了，写明可以用玩家的个人信息训练 AI 和机器学习模型，范围包括语音和文字消息的内容、客服录音、游戏录像。索尼 12 月下旬才发邮件通知，晚了将近三个月，也没有专门的退出选项，继续用就算同意。

4、[莫里斯蠕虫的源码，38 年后找回来了](https://www.stratosphereips.org/blog/2026/12/26/hunting-for-the-worm)

1988 年把互联网弄瘫的那只蠕虫，源码此前只存在反编译的版本。研究者给三十多位当事人写了信，最后从一箱磁带里拿到了约 300 个文件、六个版本的备份，现在已经公开在 Internet Archive。他还发现，人人都在讲的“七分之一的副本没查重复感染”这个解释是错的。

## 工具

1、[umber-finch-check](https://github.com/LayoutXML/Umber-Finch-check)

读 Claude Desktop 留下的本地记录和日志，告诉你那个设备检查在你这台机器上是没跑、启动过，还是报告已被服务器接收。只读文件，不联网。

2、[Decepticon](https://github.com/BitterSecurity/Decepticon)

给红队用的自主 agent，本地用 Docker 起一整套服务，终端里有 Red 和 Blue 两种模式，也能挂进 Claude Code 和 Codex。只适合自己授权的环境。

![Decepticon 项目预览](https://lovehin.github.io/tech-daily/images/issue-006/decepticon.jpg)

*图：Decepticon GitHub*

3、[Impeccable](https://github.com/pbakaus/impeccable)

给编程 agent 的一本设计说明书。把“这里再高级一点”拆成 24 条能直接说出口的话，还有 62 条规则专门扫那种一眼 AI 味的页面：Inter 字体配紫色渐变、卡片套卡片。

![Impeccable 项目预览](https://lovehin.github.io/tech-daily/images/issue-006/impeccable.jpg)

*图：Impeccable GitHub*

## 言论

> 阻止欺诈是重要的，但这次测试里，我们给应用加了一段代码，让人搞不清我们在收集什么数据、为什么收集。

—— [Anthropic 官方支持文档](https://support.claude.com/en/articles/19289096-removing-a-fraud-prevention-test-from-claude)

> 我更愿意相信，不是罗伯特弄坏了互联网，而是互联网辜负了他。

—— [研究者 Sebastian Garcia](https://www.stratosphereips.org/blog/2026/12/26/hunting-for-the-worm)
