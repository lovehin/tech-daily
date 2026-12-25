# 科技爱好者日刊（第 1 期）：摄像头眼镜被禁售

2026年12月25日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

本周四，[荷兰阿姆斯特丹法院下达了一项判决](https://www.ithome.com/1/047/332.htm)：Meta 必须停止在荷兰销售智能眼镜。这起诉讼由荷兰消费者协会和两家隐私权益组织提起，[法院认定](https://www.theverge.com/tech/1062676/meta-glasses-ban-sales-court-netherlands)，这种内置摄像头的眼镜让隐蔽拍摄变得太容易，对公众隐私构成"不可接受的威胁"，Meta 处理眼镜拍到的影像也违反了 GDPR。

![Ray-Ban Meta 智能眼镜](https://lovehin.github.io/tech-daily/images/issue-001/glasses.jpg)

*图：The Verge*

若到 1 月 18 日还未执行判决，Meta 将面临每天 10 万欧元、最高 1000 万欧元的罚款。Meta 表示要上诉，说自己的产品符合欧洲的监管规定，隐私保护措施比任何智能手机都好。

判决里最值得注意的，是法院对那盏录制提示灯的看法。Meta 一直说，眼镜开始录像时会亮灯，周围的人能看见。但法院认为这不够：灯太小、太容易被忽略，一个人站在地铁里，根本没法判断对面那位戴的到底是普通眼镜，还是正在录像的智能眼镜。更要命的是，按照这套设计，被拍的人得先自己发现问题、自己举证，才谈得上"被侵权"。

手机拍照有举起的动作，至少给了别人警觉的机会。智能眼镜把拍摄藏进了日常穿戴，让不知情的人成了素材。

而且法院没有要求 Meta 加装更强的提示灯，也没有规定哪些场所可以戴——它直接叫停了销售。这个口径很硬：如果一件产品没法保证旁人的知情权，那它就不该卖。

所以这不只是一场官司。它其实给所有立法者递了一把尺子：判断一项技术是否侵犯隐私，不能只看厂商有没有加提示，而要看被拍的人有没有"说不"的权利。

从 [IT之家 的汇总](https://www.ithome.com/1/047/332.htm)看，澳大利亚、英国、欧盟、法国、德国、挪威、韩国都在讨论或已经出台限制措施——荷兰的这份判决，可能是目前走得最远的一步。Meta 说智能眼镜"带来了社会益处"，但这句话回答不了一个问题：你戴着它走进咖啡馆的时候，其他人有没有同意？

规则总是慢于技术。智能手机用了十几年，人们才慢慢接受"公共场合随时被拍"；智能眼镜可能正在逼我们重新回答那个问题：在公共场合，我们还有多少不被记录的自由？

## 一句话新闻

1、[黄仁勋：英伟达将成为前沿 AI 模型公司](https://vectorwire.ai/article/jensen-huang-says-nvidia-will-now-be-a-frontier-ai-model-company-9abdda)

![黄仁勋](https://lovehin.github.io/tech-daily/images/issue-001/nvidia.jpg)

*图：Vector Wire*

黄仁勋在 No Priors 播客里说，英伟达不再只卖芯片，也要做"前沿 AI 模型公司"：语言（Nemotron）、物理 AI（Cosmos）、机器人（Groot）、生物（BioNeMo）、交通（Alpamayo）五条开源模型线，并称除了语言，其他四个领域英伟达都已是前沿。语言模型则走开放联盟路线，Mistral 的第五代模型就建立在 Nemotron-4 之上。他还有一个更激进的打算：芯片不再出售，而是保留所有权、按使用收租。

2、[Anthropic 新模型拒绝回答数学问题](https://www.solidot.org/story?sid=86251)

Claude Opus 5.6 / Sonnet 5.6 发布后，数学家发现它拒绝回答大量数学问题：在基准测试 MathArena 里，Opus 5.6 拒答了一半的题目；多伦多大学数学教授 Daniel Litt 提问后，甚至被自动降级到旧版 Opus 5.5。Anthropic 说这是有意的安全措施。

3、[anacron 上游被植入后门](https://www.openwall.com/lists/oss-security/2026/12/24/12)

谷歌安全团队在审计 Debian 软件包时发现，anacron 的 2.3-46 到 2.3-53 版本带有一个后门：只要 /tmp 下存在一个 4KB、SHA-256 哈希匹配的文件，就能以 root 身份执行其中的载荷。该后门藏在 2025 年 12 月一次"修 bug"的提交里。

4、[数百篇论文的数据是随机生成的](https://www.solidot.org/story?sid=86247)

两名研究者检索论文时发现，数百篇声称使用真实实验数据的论文，数据其实是用 42、0、123 这样的简单种子随机生成的。其中一篇出自诺奖得主 David Baker 的实验室，该实验室整个周末都在用真实数据重做分析。

## 工具

1、[Shellvetica](https://eieio.games/shellvetica/)

一个"用字体实现的类 Unix 操作系统"：没有 JavaScript，装上这套字体，在任意文本编辑器里键入 `$` 加命令，就能运行 `ls`、`grep`、`ed` 这些 Unix 工具。作者说，它适合做点基本的数据处理和文本编辑。

2、[reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer)

![reverse-api-engineer](https://lovehin.github.io/tech-daily/images/issue-001/reverse-api-engineer.jpg)

把任意网站逆向成一个带类型的 API 客户端，支持 Claude Code、Codex、Cursor、OpenCode 等编程代理。目前已有 1 万多颗星。

3、[Say Sans](https://adam.am/saysans/)

![Say Sans 字体](https://lovehin.github.io/tech-daily/images/issue-001/say-sans.jpg)

一款给英语标发音的字体。它把单词里每个音用颜色和小字标出来：night 的 i 写成 eye，knight 的 k 是灰色的（不发音）。装上字体，就能"看见"一个词该怎么读。

## 言论

> 时代可以一日千里，生活还得一天天过。

—— [柯洁谈 AI 焦虑](https://www.ithome.com/1/047/336.htm)

> 像 Meta 这样的私营公司，不该被允许鬼鬼祟祟地带来一个监控国家。

—— [Eric Smit，The Firewall 主席](https://www.thefirewall.eu/en/articles/offlimits-en-the-firewall-winnen-kort-geding-rechter-verbiedt-meta-bril-per-direct)
