# 科技爱好者日刊（第 5 期）：一家出版社，半个科学界

2026年12月29日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

12 月 24 日，施普林格·自然发现自己的系统被入侵，随后主动关掉了一批系统。到 12 月 28 日，包括《自然》、SpringerLink 和 BioMed Central 在内的网站已经打不开五天，页面上只剩一行 503：后端不健康。

![施普林格·自然网站下线相关配图](https://lovehin.github.io/tech-daily/images/issue-005/springer.jpg)

*图：The Verge*

关掉的不只是网站。据 Ars Technica 的报道，投稿系统和同行评审系统一起下线，连给记者提前看论文的禁运站点也停了。论文写完投不出去，审稿人登不进去。受影响的不止《自然》一家：它和 BioMed Central 加起来约 500 种期刊停摆，Springer 那边的期刊数量还更多，作者、审稿人、编辑和等着发稿的记者都被挡在门外。

公司 12 月 27 日的通知说，预计“从下周起分阶段恢复访问”，但没有给出确切时间。Ars 的记者给《自然》新闻办发邮件，收到自动回复：人要到 1 月 4 日才上班。

我在意的是那个没有时间表的恢复。科技产品宕机几小时就要贴公告写明原因和进度，一家学术出版商给出的词是“预计”和“下周起”。它没有特别的义务做得更快：用这套系统的人不是按月付费的顾客，而是必须把论文发出去的人。

这段时间正好是圣诞到元旦之间，一年里办公室最空的一周。[Solidot 提到](https://www.solidot.org/story?sid=86274)，这是全球第二大科研出版商，旗下平台托管着大量顶级期刊，《自然》是它最值钱的那块招牌。

所以我不太想把它当成一条普通的安全新闻。开放获取、预印本、AI 写论文、论文工厂，这些话题聊了很多年，好像学术出版早就分散、透明、人人可及。一次入侵提醒人，这套系统压在少数几家公司的机房上。一个后端不健康，全世界查文献、投手稿、核对数字的人只能等。

也别把话说过头。目前没有证据显示客户数据受到影响，公司也说没有证据表明研究记录被波及，损失得等恢复以后再算。被入侵不等于数据被偷。

我的判断是，科学出版的集中度是一种没被算进风险的东西。预印本服务器、自己硬盘里的 PDF、机构内部的存档，平时看着像重复劳动，一家公司宕机五天时就变成唯一能走的路。[The Verge](https://www.theverge.com/tech/1062898/springer-nature-outage-cyberattack) 把这写成“科研人员查不到论文”，可真正被卡住的还有另一头：新论文进不了审。

## 一句话新闻

1、[OpenSSH 10.7 释出](https://www.solidot.org/story?sid=86280)

开发者说，AI 帮着找 bug 以后，安全更新要发得更勤，用户才能更快拿到补丁。新密钥的默认类型从 ECC P-256 改为 NIST P-384，也加上了后量子签名支持。他们欢迎报告 AI 找出来的 bug，条件是经过人工筛选、分析并附测试用例。

2、[给蜜蜂补上缺的固醇，幼虫多了十五倍](https://www.sciencedaily.com/releases/2026/12/261220203223.htm)

牛津大学的团队用基因改造的酵母，造出蜜蜂必须从花粉里获取的六种固醇。温室试验里，吃到完整配方的蜂群把幼虫养到蛹期的数量最多是对照组的 15 倍；相关饲料的商业田间试验中，越冬蜂群死亡率接近减半。

3、[腾讯混元发布物理智能体 Hypa](https://www.ithome.com/1/048/787.htm)

它直接复用 Claude Code、Codex 这类编程智能体的运行框架，用五个接口读取机器人状态、下发动作。在两项双臂桌面操作仿真基准上，平均任务成功率从 34.0% 升到 64.7%，单任务成本从 1.28 美元降到 0.52 美元。

4、[人造钻石比天然便宜了九成](https://www.solidot.org/story?sid=86276)

行业分析师 Paul Zimnisky 说，人造钻石价格比天然钻石低 90%–95%，十年前只低 10%；中国的人造钻石毛坯产能已占全球约 63%。价格差到这个地步，“稀缺”不太好讲了。

## 工具

1、[Agent Reach](https://github.com/Panniantong/Agent-Reach)

给 agent 装一双眼睛：一个命令行就能读小红书、B站、YouTube 字幕、Reddit、V2EX 和雪球。只读不发帖，登录状态只留在本机。

![Agent Reach 项目预览](https://lovehin.github.io/tech-daily/images/issue-005/agent-reach.jpg)

*图：Agent Reach GitHub*

2、[MinerU](https://github.com/opendatalab/MinerU)

把 PDF、扫描件和 Office 文档转成 AI 好读的 Markdown 或结构化 JSON，表格、公式、插图都能拆出来。有命令行和 agent 技能，可以本地跑。

![MinerU 项目预览](https://lovehin.github.io/tech-daily/images/issue-005/mineru.jpg)

*图：MinerU GitHub*

3、[Agent WeChat](https://github.com/thisnick/agent-wechat)

用 Rust 写的开源微信客户端，不需要跑官方客户端，有桌面端、命令行和 HTTP API，还能接进 AI agent。不过微信的条款照旧管着你的账号，非官方客户端有被限制的风险。

![Agent WeChat 项目预览](https://lovehin.github.io/tech-daily/images/issue-005/agent-wechat.jpg)

*图：Agent WeChat GitHub*

## 言论

> AI 与人类协作，能把一个世纪的科学与医学进展压缩进十年。

—— [Anthropic CEO Dario Amodei，转引自 WIRED](https://www.wired.com/story/expired-tired-wired-ai-has-made-math-spicy/)

> 拒绝执行任务可以理解，悄悄改动数据却令人无法接受。

—— [研究人员 Fang Wu，转引自爱范儿](https://www.ifanr.com/1704750)
