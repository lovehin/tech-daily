# 科技爱好者日刊（第 8 期）：椭圆曲线要提前退役

2027年1月1日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

12 月 30 日，美国五个联邦机构发了一份联合声明：国家情报总监办公室、国家网络总监办公室、NSA、CISA 和 NIST。意思是 AI 实验室分享了「对部分传统公钥密码构成风险的新发现」，往后量子密码（PQC）这件事得提速，现在就该当成优先事项办。

![联合声明配图](https://lovehin.github.io/tech-daily/images/issue-008/pqc.jpg)

*图：BleepingComputer*

要点名替换的算法有四类：DSA；已弃用的 Diffie-Hellman 参数组，比如 IKE 第 22、23、24 组；基于配对的椭圆曲线密码；以及除 P-384、P-521 之外的素数域椭圆曲线，也就是 EC DH P-256、EC DSA P-256 和 Ed25519。前三类被形容为「最脆弱」，要立刻缓解。影响最大的却是椭圆曲线这一类：P-256 是大量 TLS 连接和数字证书的底座，Ed25519 常用来做 SSH 密钥和软件签名。你昨天连过的每一个 https，可能都用着它。

弱点到底是什么，五家都没讲。声明没解释数学原理，没评估攻击可行性，没说谁已经被利用，甚至连 RSA 都没提。能确认的是 Anthropic 和 OpenAI 都承认过：是它们各自在测试未发布的模型时发现了这些弱点，问题出在数学基础，不在实现。12 月 2 日 ONCD、NSA 和 CISA 还说这不算「立即而普遍的威胁」；评估没变，口气变了。

NIST 已经把时间表贴到了网页上：小于 384 位的椭圆曲线（含 P-256、Ed25519）从「现在」起算弃用，建议马上迁；2027 年 12 月 31 日之后禁用，只留「验证旧签名、重算旧密钥」这一个例外；2028 年 12 月 31 日之后，RSA 和 P-384 以上的曲线也进弃用名单；2032 年 12 月 31 日之后，抗不住量子的公钥算法计划全面禁用。6 月 25 日的第 14412 号行政令，标题就叫《让国家免受先进密码攻击》。

浏览器跑得比文档快。Google 宣布 2027 年 3 月 15 日起，证书链上只要有一个 CA 用 ECDSA P-256 密钥，Chrome 就不认。按 Google 12 月 2 日的统计，这类 CA 占 Chrome 信任的未过期 TLS 证书约 25%，不过其中 99% 以上会在截止前自然过期。暂时不会大面积断网，但信任链的底子在换。

我的判断是：量子计算机还没造出来，理由先到了；找漏洞的人也换了一批，不再是密码学会议上那几篇论文，而是 AI 实验室的前沿模型。ML-KEM、ML-DSA、SLH-DSA 三套标准 2024 年就定稿，一直被当成「2030 年代的作业」，现在写成了 2027 年。NIST 说仍对自己这三套标准有信心。

个人能做的还不多：留意你的 SSH 客户端和证书商有没有开始支持 ML-KEM，也别把一把 ed25519 密钥当成还能再用十年的东西。真正要动的是机构——先把清单列出来，哪台机器上还有 P-256，哪个签名用 Ed25519，再排顺序。旧代码不会自己变安全，上一期说过；旧算法也不会。

## 一句话新闻

1、[朗兰兹纲领被 AI 做掉了大部分](https://www.solidot.org/story?sid=86305)

12 月 29 日，MIT 的 Andrew Sutherland 挂出一页独立验证：[constantterm/gln](https://github.com/constantterm/gln/tree/main) 有 129,496 个 Lean 文件、18,164,373 行，挑战文件列了 3,858 条定理。8 项检查过了 6 项，2 项没给结论（导出文件 99.7 GB、17 亿行，con-ron 装不下），没有一项被拒。上传者是匿名的，从行文被猜是 Anthropic 的数学家 Levent Alpoge。页脚写了一行：检查是用 Claude Code 跑的。

2、[SpaceX 拿 Claude 蒸馏训练 Grok](https://www.solidot.org/story?sid=86303)

纽约时报 12 月 30 日采访了 SpaceX 的现员工和前员工：工程师日常写代码重度依赖 Claude 等工具，其中两人说公司还悄悄拿 Anthropic 的模型训练自家 Grok。Anthropic 高层知情后向 SpaceX 投诉，对方随即切断访问权限，特斯拉员工连坐，一个牵涉数百人的项目被叫停。一年多来这种拉锯反复上演，每次被断就找新的变通办法。Anthropic 的服务条款禁止这么干。

3、[896 核的 GTX 1650 被开成 2304 核](https://www.ithome.com/1/050/665.htm)

12 月 31 日，GitHub 用户 ZuzeTt 提交了首份 TU106 版 GTX 1650 的解锁报告：用开源工具 [nv-uefi-unlocker](https://github.com/physicsdolphin/nv-uefi-unlocker) 把 SM 从 14 个加到 36 个，CUDA 核心涨 157%，还激活了 RT 和 Tensor 核心，FP32 累加的矩阵乘从 0.79 TFLOPS 涨到 44.75。跑《赛博朋克 2077》，1080p 中等画质、DLSS 第二代 Transformer 模型，平均帧率从 20.19 到 71.39。显存还是 4GB、功耗墙 90W，纸面追平 RTX 2070 而已。

4、[WhatsApp 给每次聊天记 198 个字段](https://symbolic.software/blog/2026-12-30-whatsapp/)

Symbolic Software 逆向了 Mac 版 WhatsApp 27.1.19：单个会话有 198 个字段上了统计，包括你开始打字和清空输入框的时间、录语音时的音量和背景噪声、截 View Once 图的尝试、Locked Chats 文件夹被打开过几次。七组上报共用同一个月度会话标识，能互相对上号。他们没找到端到端加密被破的证据，破掉的是「元数据不重要」这个假设。

![WhatsApp 分析记录示意](https://lovehin.github.io/tech-daily/images/issue-008/whatsapp.jpg)

*图：Symbolic Software*

## 工具

1、[mattpocock/skills](https://github.com/mattpocock/skills)

Matt Pocock 把自己 .agents 目录里的技能开了源：grill-me 让 agent 先把你拷问到底，tdd 卡住红绿循环，还有 diagnosing-bugs、improve-codebase-architecture。MIT。

![mattpocock/skills](https://lovehin.github.io/tech-daily/images/issue-008/skills.jpg)

*图：GitHub*

2、[maigret](https://github.com/soxoj/maigret)

给一个用户名，去一万多个站点查它注册了哪些账号，再把主页里抠出来的资料、相关的其它账号一起串起来，支持递归查。`pip install maigret`，MIT。

![maigret](https://lovehin.github.io/tech-daily/images/issue-008/maigret.jpg)

*图：GitHub*

3、[shannon](https://github.com/KeygraphHQ/shannon)

AI 渗透测试 agent：读源码找攻击路径，再真刀真枪打一遍，只写有 PoC 的漏洞，口号是「没有利用，就没有报告」。一次 1 到 1.5 小时，AGPL 3.0。

## 言论

> 朝一台有密码分析价值的量子计算机的持续进展，加上美国前沿 AI 实验室最近披露的、影响传统公钥算法的密码分析成果，让向后量子密码的迁移变得更加紧迫。

—— [NIST《Cryptographic Algorithm Transitions》](https://csrc.nist.gov/projects/crypto-transitions)

> 就算你把整段对话的抄本交出去，对方也看不出你把另一个人的主页点开了多少次。

—— [Symbolic Software](https://symbolic.software/blog/2026-12-30-whatsapp/)
