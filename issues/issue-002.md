# 科技爱好者日刊（第 2 期）：答案不能吃掉出处

2026年12月26日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

我一直觉得，搜索引擎和内容网站之间有一笔隐形的交易：网站把文章放在网上，搜索引擎帮读者找到它。现在，AI 可以直接把答案写出来，读者连网页都不用打开。这笔交易还算数吗？

[The Verge 披露了一份诉讼文件](https://www.theverge.com/ai-artificial-intelligence/1062683/meta-entrepreneur-lawsuit-unredacted-quotes)。美国《Entrepreneur》杂志起诉 Meta，指控后者用其网站和图书内容训练模型。文件里，Meta 员工自己讨论过一个风险：AI 给出答案，可能把原本属于出版商的访问量截走。有人直说，平台从他们的内容中获益，却没有分享收益。

![网站与 AI 答案的争议](https://lovehin.github.io/tech-daily/images/issue-002/meta-publishers.jpg)

*图：The Verge*

杂志方还拿出一项内部测试：据其说法，Meta AI 的回答中，只有 0.24% 附了外部引用。这是原告在诉讼中的说法，不是法院对所有 AI 产品的测量。但这个数字提醒我，问题不只是模型有没有读文章，还在于它读完之后，有没有给读者一条回去的路。

过去，读者看见摘要，觉得有用，会点开出处核对上下文。现在，答案在搜索页或聊天框里就结束了。对于读者，这当然省事；对于写作的人，可能只剩下被引用的机会，却没有被看见的机会。文章生产需要记者、编辑、服务器，也需要时间。如果收益只流向答案的分发者，内容迟早会变薄。

我不认为解决办法是让 AI 停止总结。用户确实需要更快找到答案，网站也不该靠故意绕弯子留住点击。但至少应该把出处放在读者看得见、点得到的地方；拿别人的材料做商业产品，也该谈清楚回报。这不保证出版商一定能活下来，却比假装没有损失诚实。

更重要的是，链接不只是给网站送流量。它让读者能检查一句话有没有被断章取义。没有出处的回答，越流畅，越难质疑。

这也不只是媒体的烦恼。读者查一个医疗建议、一条法律规定，或者一项软件配置时，答案往往比原文更像结论。少了能点开的出处，就没法看到适用条件和更新日期。今天看起来正确的话，明年也许已经过期。把来源留在回答旁边，其实是在给读者保留自己判断的权利。

我的判断很简单：能回答，不等于能把来源藏起来。一个让人无法追问的答案，不算真正完成了回答。

## 一句话新闻

1、[日本居民起诉家门口的数据中心](https://www.ithome.com/1/047/762.htm)

千叶县印西市居民反对一座在建数据中心：报道说，它距离住宅楼约 11 米。诉讼争点是项目应按办公建筑还是工厂分类；算力设施需要的电、冷却与空间，正在变成街坊邻里的日常问题。

2、[从远处看地球，寻找海洋的光](https://science.nasa.gov/missions/osiris-apex/distant-view-of-earths-shining-oceans-aids-nasa-habitable-world-hunt/)

研究人员用 OSIRIS-APEX 探测器观测呈新月形的地球，发现红外波段的变化与海洋反光模型相符。未来寻找系外行星海洋，也许可以先拿地球这颗已知的“水球”校准方法；这还不是发现了外星生命。

3、[“好奇号”刷新火星地表任务时长纪录](https://www.theregister.com/science/2026/12/24/curiosity-rover-breaks-opportunitys-record-for-longest-operating-mars-surface-mission/5318410)

它的工作时间超过“机遇号”，仍在发送科学数据。工程师靠减少耗电和调整任务流程延长寿命；跑得最远与工作得最久，原来是两种不同的纪录。

4、[招商银行否认网传客户数据泄露](https://www.solidot.org/story?sid=86256)

有人声称在暗网出售招行数据，银行核查后表示样本与真实客户信息不符，不存在客户信息泄露。看到“天量数据出售”的截图，先区分卖家的宣称和机构的核查结论。

## 工具

1、[Monty](https://github.com/pydantic/monty)

Pydantic 用 Rust 写的 Python 沙箱，供 AI 运行生成的代码。默认没有网络、文件系统和环境变量，宿主机能力须明确传入；适合需要控制代理代码权限的开发者。

![Monty 项目预览](https://lovehin.github.io/tech-daily/images/issue-002/monty.jpg)

*图：Pydantic GitHub*

2、[echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist)

把部分旧款 Echo 改成 Home Assistant 本地语音终端，保留设备原有麦克风与唤醒词处理，替换 Alexa 客户端。动手前要核对型号和拆机要求。

![echo-dot-assist 项目预览](https://lovehin.github.io/tech-daily/images/issue-002/echo-dot-assist.jpg)

*图：项目 GitHub*

3、[DSH Go](https://github.com/ccch1mneyyy/dsh-Go)

把多种编程代理放进同一个客户端，支持手机上使用，也能通过 SSH 连接电脑。想在离开工位后接着看代理任务的人，可以看看它的接入方式。

## 言论

> we are disintermediating websites

—— [Meta 员工在诉讼文件中的表述，见 The Verge](https://www.theverge.com/ai-artificial-intelligence/1062683/meta-entrepreneur-lawsuit-unredacted-quotes)

> “This research was really about looking at Earth as if you had never seen it before, you didn’t know what was there.”

—— [NASA 行星科学家 Amy Simon，见 NASA 报道](https://science.nasa.gov/missions/osiris-apex/distant-view-of-earths-shining-oceans-aids-nasa-habitable-world-hunt/)
