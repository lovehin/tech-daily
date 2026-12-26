# 科技爱好者日刊（第 3 期）：没有服务器的网络

2026年12月27日

这里记录每天值得分享的科技内容，午夜发布。

## 今日话题

我越来越觉得，互联网最脆弱的地方不是网速，而是我们太习惯把一切交给别人托管。聊天记录在平台上，文章在平台上，连朋友能不能看到你的消息，也要看平台怎么安排。换一家公司当然有用，但如果结构不变，问题只是换了一个主人。

圣诞节，[Freenet 发布了 1.0 版本](https://freenet.org/about/news/freenet-1-0/)。它想做的是一种不依赖中心服务器的应用网络：参与者运行节点，贡献一点带宽、存储和算力，应用的数据由网络中的用户共同承载。作者 Ian Clarke 介绍，开发者发布应用后，其他人可以直接从网络加载。现在已经有人在上面做聊天、论坛、游戏和博客。

![Freenet 项目预览](https://lovehin.github.io/tech-daily/images/issue-003/freenet.jpg)

*图：Freenet 官网*

这件事有意思的地方，不是又多了一个“去中心化”标签。开发者说，网络已经运行了一年；这次把版本号升到 1.0，主要是对应用的向后兼容作出承诺。应用开发者最怕平台突然改接口，昨天做好的东西明天不能用。把这件事写进承诺，比喊口号实在。

但是我也不想把它写成互联网的救世主。没有公司替你买服务器，不等于成本消失；成本变成许多节点各自承担。人少时，内容能否顺利找到、数据能否及时同步，都要经受现实网络的检验。创始人也承认，仍有没解决的问题和未知的漏洞，需要更多使用者才能发现。读者看见“1.0”，不该误以为它已经像成熟商业平台一样省心。

这就是我想站队的地方：我赞成把应用控制权从单一运营者手里拿出来，但不赞成把“分布式”当成质量证明。真正的考题是，普通人能否装上、用上，离开某个开发团队之后还能继续用。一个网络即使很自由，如果只有工程师愿意维护，它对大多数人的意义仍然有限。

过去我们常拿便利换控制权：免费账户、顺手的同步、无需操心的运维，背后都是把决定权交给提供服务的人。Freenet 提醒我，另一种分工至少可以存在。它还没有赢，但只要能证明普通应用不必天然依附一台由别人掌控的服务器，这次发布就值得关注。

## 一句话新闻

1、[开源 AI 阵营准备走进华盛顿](https://www.semafor.com/article/12/23/2026/open-source-ai-backers-are-organizing-for-a-washington-fight)

Semafor 报道，研究者、非营利组织与企业正在讨论如何向美国议员解释开放模型，并反对他们认为会误伤开放社区的法案。模型能不能开放，接下来不只是技术选择，也可能是游说能力的较量。

2、[微软披露尚未修补的 SMB 风险](https://www.theregister.com/security/2026/12/24/apply-mitigations-now-for-this-unpatched-windows-smb-bug/5318418)

特定条件下，能截获 SMB 流量的攻击者可能伪造签名消息，访问已登录用户能操作的共享文件。微软称尚无已知利用，正开发补丁；管理员应先评估官方缓解措施及其性能代价。

3、[敦煌藏经洞封闭时间有了新证据](https://www.ithome.com/1/047/987.htm)

研究者测量窟门最后一道地仗层中的草本植物，并结合考古与统计模型，将最终封闭时间指向公元 1002 年至 1022 年。关键不是猜洞里最晚的一卷书写于何时，而是直接研究封门工程。

4、[仓颉输入法发明人朱邦复去世](https://www.solidot.org/story?sid=86264)

据 Solidot 报道，他于圣诞节去世，享年 89 岁。他曾放弃仓颉输入法专利权，让更多人免费使用；今天的中文输入体验，离不开这代人解决过的基础难题。

## 工具

1、[Horizon](https://github.com/Thysrael/Horizon)

自建新闻雷达，汇集资讯、过滤重复内容，按不同主题生成简报；支持中英文输出，适合想自己决定信息来源的人。

![Horizon 项目预览](https://lovehin.github.io/tech-daily/images/issue-003/horizon.jpg)

*图：Horizon GitHub*

2、[C-Portify](https://github.com/1c3d1v3r/C-Portify)

给设备的通孔 USB-B 接口换上 USB-C 的开源小板，提供制板文件和装配说明；需要拆机、焊接，并非直接插上就能转换。

![C-Portify 项目预览](https://lovehin.github.io/tech-daily/images/issue-003/c-portify.jpg)

*图：C-Portify GitHub*

3、[Tessera](https://github.com/MaxGramser/homeassistant_espscreen)

把兼容的 ESP32 彩色触屏做成 Home Assistant 房间控制面板，带可视化编辑器；动手前先核对屏幕型号。

## 言论

> some things you can’t learn about a decentralized network until enough people are using it.

—— [Freenet 创始人 Ian Clarke](https://freenet.org/about/news/freenet-1-0/)

> We’re in coalition-building mode

—— [Finney Foundation 执行董事 Conner Brown，见 Semafor](https://www.semafor.com/article/12/23/2026/open-source-ai-backers-are-organizing-for-a-washington-fight)
