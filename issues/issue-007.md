# 科技爱好者日刊（第 7 期）：老代码不会自己变安全

2026年12月31日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

12 月 29 日，[Wakefield 的四位研究者](https://wakefield.co/research/glibc-local-privilege-escalation)公布了一个编号 CVE-2026-136270 的漏洞：在绝大多数 Linux 上，任何本地用户都能在**输入密码之前**拿到 root。这个洞在 glibc 里躺了 26 年。

![su 的报错信息被 OUTPUT_CHARSET 改写](https://lovehin.github.io/tech-daily/images/issue-007/glibc-su.jpg)

*图：Wakefield*

起因很不起眼。他们用 `LANGUAGE=de OUTPUT_CHARSET=UTF-7` 跑了一次 `su -Z`，看非法选项的报错长什么样。德语的 “Ungültige Option” 变成 `Ung+APw-ltige Option`，正常；但第二行多出来一串东西：`+AA56.02657...`，那是他们自己塞进 `OUTPUT_CHARSET` 里的记号，本来不该出现在报错里。

顺着查下去，是格式化字符串漏洞。glibc 的 `gettext` 拿到翻译后要转成终端用的字符集，这一步受 `OUTPUT_CHARSET` 控制。UTF-7 转换器不把字符串结尾的空字节原样送出去，而是照 Base64 编码成 `+AA`，于是 `printf` 找不到结尾，继续往后面的内存读——刚好读到那个记号。攻击者控制了这段输入，也就控制了 `fprintf` 的格式化参数。

根子在 1999 年 8 月 22 日的一行代码。Ulrich Drepper 把 `gettext` 迁到 `gconv`，一年前他刚给 `LANGUAGE` 加过 setuid 检查，这里没加。2000 年 9 月，glibc 建了一张「启动 setuid 程序前要删掉的环境变量」清单，也漏了它；到 glibc 2.44，清单涨到 34 个名字，还是没有 `OUTPUT_CHARSET`。两次机会，两次漏掉。

打起来比听起来脏。官方镜像、默认设置下：Debian 12 的 `su` 大约两次成功一次；Ubuntu 22.04 桌面用 `sudo`，两次一次；Fedora 45 和 Arch 是二十五分之一、三十五分之一的量级，失败只是程序崩掉，重跑就行。RHEL 9 真实虚拟机最慢，平均要试一千五百次、半小时。Alpine 这些 musl 系统不受影响，没装语言包的 Ubuntu 服务器镜像也不受影响；但官方 `postgres` 镜像装了翻译，容器里的数据库用户就能变 root。

还有一个背景值得记住。2023 年 Qualys 的 Looney Tunables，2024 年 Lexfo 的 iconv，走的都是 glibc 环境变量这条路。同一个位置，四年里被反复翻出来。补丁 12 月 8 日就发了，作者的原话是，多数系统到现在仍然没打。

我的判断是：安全从来不是一次写对，而是每一处都列清单，再把清单检查一遍。大家总以为老代码经过了时间考验，[bcrypt 的作者说得很直白](https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/)，Anthropic 的 Mythos 模型在 OpenBSD 里挖出一个 27 年前的洞，正好是他 1998 年提交的。「一年没人发现」不叫安全，只叫还没人查。何况现在自动化的 agent 写一个能用的利用脚本，只要几分钱的算力。今晚花两分钟升级 glibc，比读这篇长文划算。

## 一句话新闻

1、[AI 四分钟「破解」MH370？是假的](https://www.ithome.com/1/050/058.htm)

X 上有人说 GPT-6.3 Astra 用 3 分 51 秒找到了失联 12 年的客机，浏览量过了 56 万。事实核查发现，能查到的唯一成果，是 12 月 22 日发布的一次明确标注为「模拟」的声呐演示；那个 97.4% 出自澳大利亚运输安全局 2017 年报告，原本只是搜寻面积的覆盖质量统计。真进展也有：12 月 6 日 Ocean Infinity 已恢复深海搜寻，找到残骸马方付 7000 万美元。

2、[三星季度跌幅 34%，26 年最差](https://www.ithome.com/1/050/054.htm)

12 月 30 日是韩国股市今年最后一个交易日，三星电子第四季度累计跌 34%，是 2000 年以来最差单季；SK 海力士创 2008 年以来最大单季跌幅。KOSPI 季度跌 24%，全球垫底，但全年仍涨 23%。跌的理由不是当下利润，是存储芯片价格和 AI 基建还能撑多久。有分析师说，不到 3 倍的远期市盈率看着便宜，前提是盈利兑现。

3、[二维码的灵感来自围棋](https://www.solidot.org/story?sid=86296)

日本工程师原昌宏 1994 年做出 QR 码。为了让人眼和机器都知道码在哪，他找到印刷品里很少见的一种黑白宽度比 1:1:3:1:1；为了平衡黑白分布，他用了类似围棋棋盘的排布，畸变校正也借了围棋对弈的思路。条形码只能装约 20 位数字，二维码最多 7089 位数字或约 1800 个汉字，电装没有收专利费。

4、[AI 音乐人的听众半年掉 66%](https://www.solidot.org/story?sid=86295)

对 Spotify 上 18 位 AI 音乐人的跟踪显示，听众从 6 月的 1430 万跌到 12 月的 490 万；同期人类音乐人的平均降幅只有 19%。Spotify 月活从 7.77 亿涨到 7.88 亿。AI 歌越来越多，听众并没有跟着换台。

## 工具

1、[Marlin-4B](https://github.com/simeronAI/marlin)

4B 底模加一套「循环 KV 记忆」结构，Q4 量化后只要 2.6 GB，六项考试平均 66.0%，超过 Devstral 2 24B 的 65.1%，M4 Max 上 115 tok/s。Apache-2.0，顺便开源了 256K 上下文。

![Marlin 项目预览](https://lovehin.github.io/tech-daily/images/issue-007/marlin.jpg)

*图：Marlin GitHub*

2、[TypingVE](https://sspai.com/post/121562)

让字母键在任意应用里当方向键用：按 Caps Lock 进命令模式，IJKL 移动，ASDF 选步长，也可以像 Emacs 那样直接按组合键。系统级接管，不用给每个应用装插件。

![TypingVE 的光标键位](https://lovehin.github.io/tech-daily/images/issue-007/typingve.jpg)

*图：少数派*

3、[VoxCPM2](https://github.com/OpenBMB/VoxCPM)

OpenBMB 的语音合成模型，不用分词器，直接生成连续的语音表示。2B 参数，200 万小时语料，30 种语言，48kHz 输出，能设计音色、也能克隆，Apache-2.0。

![VoxCPM2 项目预览](https://lovehin.github.io/tech-daily/images/issue-007/voxcpm.jpg)

*图：VoxCPM GitHub*

## 言论

> 他们那个很棒的新模型找到的一个关键漏洞，恰好是我负责的代码。这太离谱了。

—— [Niels Provos，bcrypt 作者](https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/)

> 也许未来的世界，看起来就跟挪威差不多。

—— [Meta 首席 AI 官 Alexandr Wang](https://techcrunch.com/2026/12/29/meta-has-been-selling-a-sunny-story-about-ai-but-in-private-its-chief-ai-officer-painted-a-different-picture/)，夏天一次闭门会上谈 AI 创造的财富会被重新分配
