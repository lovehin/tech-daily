# 科技爱好者日刊（第 4 期）：旧模型会走进笔记本

2026年12月28日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

我曾经以为，本地跑大模型是一件很费力的事：下载一堆文件，忍受慢吞吞的输出，得到的回答还不如网页上的付费服务。现在，这个判断需要改一改。但也不能改得太过头。

研究机构 [Epoch AI 整理了小型开放权重模型的进步](https://epoch.ai/data-insights/laptop-open-models-eci-gap)：从它采用的综合能力指标看，参数量低于四百亿的领先开放模型，平均在大约十一个月后追上此前的前沿水平。研究人员还在一台内存为 48GB 的 MacBook Pro 上，实际运行了几款表现靠前的模型做编程任务。这里说的是过去某个时点的前沿，不是今天的最强模型已经能原样装进每台电脑。

![笔记本与开放模型研究配图](https://lovehin.github.io/tech-daily/images/issue-004/laptop-model.jpg)

*图：Epoch AI*

我觉得这个时间差比排行榜名次有用。在线模型会继续变强，可一年前还像奢侈品的能力，正逐渐变成能自己下载、放在本地使用的工具。假如你的资料不方便上传，或者常在断网环境里工作，旧一点的能力未必是缺点。把隐私和可用性放进选择题，结论可能与追逐最高分完全不同。

但“综合能力”四个字也容易骗人。Epoch AI 指出，小型开放模型在某些编程和理科推理测试中，离前沿较近；在离线事实回忆的测试中，差距却大得多。一个模型能修改代码，并不代表它能准确记住你问的每件事实。更何况，报告验证的是有足够内存的特定笔记本，不是说随手拿一台旧电脑就能获得同样体验。

这让我想到，买电脑以前我们会问：它能跑什么软件？以后还得多问一句：你打算让哪些事情留在自己的机器上？本地模型不是云端模型的低价替身，而是一种把数据、网络依赖和控制权重新分配的办法。需要最新知识和极限能力，仍然可以上云；处理私人文档、做可重复的小任务，能够留在本地就留在本地。

我的判断是，别急着宣布“本地模型赢了”。它真正改变的不是冠军是谁，而是普通人多了一个不必把每次提问都交给服务器的选项。选项一旦可用，竞争才算真正开始。

## 一句话新闻

1、[缩减轮数的 SHA-512 出现新碰撞攻击](https://eprint.iacr.org/2026/3595)

研究者给出了标准初始值下，经过三十七轮和三十八轮计算的实际碰撞样例。完整 SHA-512 使用八十轮；不要把研究缩减版本，误读成日常使用的哈希算法已被攻破。

2、[口服放射性金属清除药完成首次人体试验](https://www.michiganmedicine.org/health-lab/pill-designed-remove-radioactive-metals-well-tolerated-first-human-trial)

密歇根大学报道，试验药物 HOPO 14-1 的单次给药在四十二名健康成年人中总体耐受良好。这是安全性研究，不能当成已经证实它能治疗暴露者。

3、[支付机构回应银企直联接口遇袭](https://www.ithome.com/1/048/264.htm)

多家机构确认近期受到攻击，也有机构表示已通过防控措施确保资金安全。有关受影响机构数量及损失的说法来自行业人士；不能把“借助 AI”当成未经核实的作案技术定论。

4、[种子站链接遭篡改指向恶意程序](https://www.solidot.org/story?sid=86266)

EZTV 的部分下载入口被改指向包含 Windows 程序的压缩包。下载文件前别只看站点名，也要检查文件类型与来源；安全软件暂时没报警，不等于文件安全。

## 工具

1、[Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge)

面向二维游戏制作的开源技能和处理工具：从确认的一张角色图出发，整理动作帧、循环和可导入游戏引擎的素材；生成环节仍依赖你选用的图像与视频模型。

![二维游戏角色工具项目预览](https://lovehin.github.io/tech-daily/images/issue-004/sprite-forge.jpg)

*图：Agent Sprite Forge GitHub*

2、[toshi-markdown](https://github.com/toshicloud/markdown)

Rust 与 TypeScript 两套增量 Markdown 解析实现，专门照顾 AI 逐字输出时尚未闭合的格式；适合做终端或聊天界面的开发者参考。

![流式 Markdown 项目预览](https://lovehin.github.io/tech-daily/images/issue-004/stream-markdown.jpg)

*图：toshi-markdown GitHub*

3、[Opensky](https://github.com/saadkamal/opensky)

开源桌面代理，可用文字或语音指挥电脑跨窗口操作；支持云端模型和本地方案。启用点击、输入权限前，先看清它会接触哪些屏幕内容。

## 言论

> While ECI captures overall capability, individual benchmarks diverge sharply from this trend.

—— [Epoch AI：笔记本上的开放模型](https://epoch.ai/data-insights/laptop-open-models-eci-gap)

> In an emergency where radioactive metal exposure is involved, every minute matters.

—— [研究负责人 Sascha Goonewardena，密歇根大学医学中心](https://www.michiganmedicine.org/health-lab/pill-designed-remove-radioactive-metals-well-tolerated-first-human-trial)
