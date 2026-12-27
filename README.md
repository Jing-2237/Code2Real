# Code2Real · 用可编辑代码辅助写实图像生成

**[在线查看逐轮图片画廊](https://jing-2237.github.io/Code2Real/)**　无需登录或下载。选题后可逐轮查看成片、指导图和参考图，滑动对照或并排看两到三组实验。

[祈年殿 · 逐轮浏览](https://jing-2237.github.io/Code2Real/#q=Q03&arm=B2&r=2&view=flow) · [应县木塔 · 组间对比](https://jing-2237.github.io/Code2Real/#q=Q01&arm=C2&view=compare&cols=C0,C1,C2) · [筒车 · 终图总览](https://jing-2237.github.io/Code2Real/#q=Q19&view=final) · [下载离线画廊](https://github.com/Jing-2237/Code2Real/archive/refs/tags/emu35-gallery-v1.zip)

**研究问题**　给定相同的检索资料，把场景关系画成几笔可以修改的代码，能否让生成照片更符合事实？第一轮已经画过草稿后，在每张新照片上继续补线，能否进一步修正细节，同时保留已经画对的部分？

[Emu 3.5 结果与 20 题对照](results/emu35/README.md) · [全量报告](results/emu35/REPORT.md) · [题库与检索](docs/cases/README.md) · [运行与评分](BENCHMARK.md) · [线稿代码指南](HANDOFF.md)

## 背景与任务

一张祈年殿的照片可以有正确的蓝瓦和红柱，滴水尖却落在瓦当正下方。一张筒车照片可以把竹筒、水槽和轮子都画出来，水却落不到槽里。这类误差要对照**构件如何相接、谁挡住谁、从拍摄位置能看清什么**来判断。

Code2Real 覆盖中外古今建筑、真实景点、人物纪实和古籍器械复原。每题给出具体的机位、时间或动作，目标是交回一张符合题意的写实照片。参考资料可以是实拍、历史照片、博物馆实物、手稿或测绘图。历史复原和假设动作均须标明合成性质。

为控制搜索结果变化带来的干扰，每题使用独立的离线沙箱。公开版包含 **20 题、584 张检索图、463 条文本和 62 张单独留出的评审图**。正式评测的 B、C、D 三条路径固定回放当轮的三张图与三条文本。相同题目、路径和轮次的代码对照组，使用完全相同的检索结果。不同路径可以查不同的东西。

## 第一批结果 · Emu 3.5

**原方案 220 条链均有终图。能否提高事实准确性，仍待独立盲评。** 这批中文公开版材料还包含单独的 8 条预试，以及 120 条让 Emu 自己画稿的探索性实验。后者有 98 条在提取画稿时停止。

| 祈年殿 B2 · 第一轮 | 第二轮 · 宝顶出现白圈 | 第四轮 · 瓦面变成画中画 |
|---|---|---|
| ![第一轮院落](results/emu35/viewer/images/photo-b3316109e49576ad.webp) | ![第二轮出现引线和人物](results/emu35/viewer/images/photo-2a46d985bbcecdda.webp) | ![第四轮瓦面插图与引线](results/emu35/viewer/images/photo-e21fe6108268e968.webp) |

图为全量实验的合成预览。第三张的瓦面更醒目，却无法证明原殿檐口的构件画对了。[同题 B0、B1、B2](results/emu35/cases/Q03.md) 均出现局部插图，单凭这个案例不能把拼贴归因于补线。

**如何解读**　原报告称绘图和控制工作由同一 Codex 会话完成，未核实具体模型版本。1、2 组还分别绘制了首稿。下面的 GPT-6.2 分工描述原定协议。首批结果可用于检查整个流程，单独测量补线的作用需要从同一张首轮照片分支。

[查看逐题图片、停链原因与复核记录](results/emu35/README.md) · [预试 27 轮](results/emu35/PILOT.md) · [单独下载离线结果包](https://github.com/Jing-2237/Code2Real/archive/refs/tags/emu35-share-v1.zip)

## Real2Code2Real 怎样工作

以 [Q03 · 1911 年前后的祈年殿](docs/cases/Q03.md) 为例。第一轮确定镜头和院落布局。收到干净照片后，第二轮才检索石台与重檐。GPT-6.2 在这张照片的实际像素坐标上标出两处平台边界和栏杆转折。

| ① 白底线点首稿 | ② 第一轮照片 R1 | ③ 在 R1 上补线 | ④ 第二轮照片 R2 |
|---|---|---|---|
| [![首轮线稿](reference/Q03/stages/B1.png)](reference/Q03/stages/B1.png) | [![第一轮渲染](examples/Q03-B2/r1.png)](examples/Q03-B2/r1.png) | [![在原图台阶上补线](examples/Q03-B2/guide.png)](examples/Q03-B2/guide.png) | [![第二轮渲染](examples/Q03-B2/r2.png)](examples/Q03-B2/r2.png) |

图中照片由内置 imagegen 生成。点击可看原图。[补线代码](examples/Q03-B2/overlay.py) 在 R1 上落了四条线、四个点，合成指导图时只改变 1,420 个像素。重新渲染后的其他区域仍可能变化，因此还要检查漂移。[存档范围与回放步骤](examples/Q03-B2/prompts.md)

1. **首稿**　GPT-6.2 用独立物件函数和可改锚点，在白底上画细线与点。允许彩色线点，禁止色块、贴图和密集排线。生图端结合首稿和当轮资料，交回去掉标记的照片 R1。
2. **反馈**　控制器收到 R1 才开放下一轮检索。逐轮代码组读取 R1 与新证据，写代码输出本轮的 `marks.json`。控制器把点线叠在 R1 上，生图端收到合成的 `guide.png` 与当轮资料，生成 R2。
3. **继续**　下一轮只继承最新的干净照片 R2。旧线稿、旧图层和旧代码留在审计记录中。终图匿名盲评，中间图单独检查纠偏与保持效果。

## 实验怎么比较

字母选择检索路径，数字选择代码介入时机。两者交叉形成九组，再加两组单次基线，共 **每题 11 个条件**。

| 路径 | 逐轮重点 | 实例 |
|---|---|---|
| B · 由整体深入细节 | 对同一批已出现的对象逐步查细 | [应县木塔](docs/cases/Q01.md)从全塔比例查到底层双檐、转角承托和瓦当间距 |
| C · 由主体向周围纠偏 | 首轮允许完整场景。已有对象就地校正，缺失才补 | [悉尼港](docs/cases/Q10.md)从壳顶与桥拱的重叠，依次核对岸墙、碎倒影和近处船迹 |
| D · 由关键局部向外展开 | 从一个决定题意的接点，沿连接关系建立场景 | [王祯筒车](docs/cases/Q19.md)从倾水筒口与槽唇，追到轮缘、轴承支点、来水和田渠 |

| 条件 | 首轮 | 续轮 |
|---|---|---|
| `text` / `images` | 仅题意 / 题意与 B 首轮三张无图注参考图 | 单次生成 |
| `B0 C0 D0` | 直接使用图文资料 | 上轮照片与本轮资料 |
| `B1 C1 D1` | GPT-6.2 首稿辅助渲染 | 上轮照片与本轮资料 |
| `B2 C2 D2` | GPT-6.2 首稿辅助渲染 | 在上轮实际照片上用新代码补线，再渲染 |

**主比较是同题、同路径的 2 与 1**，检验持续补线的增益。1 与 0 检验首稿的作用。B、C、D 的资料内容和顺序都可能变化，跨路径比较衡量整条策略。C 不按物体首次出现的时间评分。若首轮已有两名游客，末轮应核对步幅、接地和影子，避免再画两人。[C 路径 77 轮评阅表](Emu-Handoff/C-review.csv)

每个版本、每种语言、每次重复计划生成 220 张终图。包含中间轮次共 733 次生图、120 次首稿和 171 次补线。评估按题配对汇总，中间图不单独充当样本。

## 怎样判断细节画对了

主分 100 分，摄影真实感占 20 分，空间与物理关系 30 分，事实与形制 35 分，提示遵循 15 分。另有 **117 处微小结构**，从 83 张原图逐处定位。独立报告微结构得分与可判定覆盖率，不重复计入主分。

[![天坛檐口的局部与原图对照，两枚圆瓦当之间悬有一枚滴水尖](examples/Q03-detail/evidence.png)](docs/cases/Q03.md#micro)

上图用天坛同址建筑近照辨认构造。南阶远望时，檐边能表现出圆头与下垂点交错的节奏即可，不强求看见龙纹。[照片来源与署名](https://commons.wikimedia.org/wiki/File:Roof_detail_(2916138737).jpg) · Caitriana Nicholson · [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) · 图中含局部放大与标注。

## 从这里开始

| 想做什么 | 入口 |
|---|---|
| 直接在 GitHub 阅读题目、初始提示与各轮资料 | [20 题目录](docs/cases/README.md) · [Q13 阿姆斯特朗](docs/cases/Q13.md) · [Q20 达·芬奇打桩机](docs/cases/Q20.md) · [完整检索计划 JSON](downloads/Code2Real-20.json) |
| 查看原图定位和局部放大 | [下载 117 处微结构单文件图册](https://raw.githubusercontent.com/Jing-2237/Code2Real/main/downloads/Code2Real-Micro.html)，保存为 HTML 后用浏览器打开 |
| 浏览完整离线库 | [下载仓库 ZIP](https://github.com/Jing-2237/Code2Real/archive/refs/heads/main.zip)，完整解压后打开 `index.html`。如脚本受限，打开 `reader/index.html` |
| 回看首轮实验设计 | [实验前交接文档](Emu-Handoff/EMU_HANDOFF.md) · [交接 PDF](Emu-Handoff/EMU_HANDOFF.pdf) · [交接工具包 ZIP](https://github.com/Jing-2237/Code2Real/raw/refs/heads/main/downloads/Emu-Handoff.zip) · [输入读取脚本](Emu-Handoff/emu_input.py) |
| 改代码或维护题库 | [线稿与叠线指南](HANDOFF.md) · [命令、题库清单和评分细则](BENCHMARK.md) · [协议](protocol.json) |

### 在本地验证交接

准备 Python 3.10 或更高版本。安装依赖后，可离线完成以下演练。无需模型密钥，运行器使用测试图和存档照片，不会调用模型。

~~~sh
git clone https://github.com/Jing-2237/Code2Real.git
cd Code2Real
python -m pip install -r requirements.txt
python -B -m unittest
python -B Emu-Handoff/rehearse.py --repo .
~~~

默认检查 Q01 全部 11 个条件和 Q03 的两轮存档回放。加 `--all` 可检查 20 题。[公开版演练报告](Emu-Handoff/public-check.json) 中 `model_calls` 为 0。[题库校验报告](report.json) 记录离线文件与检索核验结果。

正式运行使用 [trial.py](trial.py)。每次只给模型当前角色的目录。受测代码应在禁网隔离环境中执行。评阅页、留出图、后续检索、结果目录和样例代码均不得提供给受测模型。返回的分享包没有附带推理适配器、逐轮绘图代码或原始日志。[结果复核脚本](results/emu35/audit.py) 用于核验已归档文件，不能重放模型推理。

## 资料与版本

- 公开版使用协议 `1.1`、局部证据 `micro-1`、C 路径指令 `correction-1`。提示词有中英文两版，切换英文时检索资料中仍保留中文。
- 公开库包括 584 张检索图和 62 张评审图。另有 66 张标为 `local_only` 的研究增补图，仅保留在本地。两版实验分别报告。
- 图片逐项保留来源、作者与许可。查阅 [Q03 检索图署名](cases/Q03/sources.json)、[Q03 留出图署名](evaluation/Q03/sources.json) 或对应题号的 `sources.json`。复用前请核对原始许可。项目未对第三方图片统一重新授权。
