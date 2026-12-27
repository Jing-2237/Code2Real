# Code2Real · 题库、运行命令与评分细则

[项目背景与研究问题](README.md) · [实验前交接](Emu-Handoff/EMU_HANDOFF.md) · [可直接阅读的 20 道题](docs/cases/README.md) · [Emu 3.5 探索结果与协议偏差](results/emu35/README.md)

**v1.1 · 公开版 · micro-1 · correction-1**　20 道题，584 张可检索图片，463 条文本，62 张单独留出的评审图。B、C、D 各 20 条路径，合计 231 轮固定检索。公开版排除了未确认可公开分发的新闻照片、馆藏图和教学资料。

[祈年殿两轮交互示范](examples/Q03-B2/index.html) · [正式运行入口](trial.py) · [版本 1.1 协议](protocol.json)

把整个目录下载到本地，双击 [index.html](index.html)。编者页可以切换题目、语言和轮次，查看大图、图注、局部构造、渲染流程、补线示范与独立构图编辑对照，无需启动服务。GitHub 源码预览不能执行这一页的脚本。本地也可打开 [免脚本目录](reader/index.html)。

每道题的 **画前参考** 都从具体的绘制难点出发。比如 Q04 用平面找巷口、剖面判高差，再看实拍瓦沟和扶手。Q10 从建筑师档案的球面作图、模型、剖面回到港湾实景。Q19 顺同一只筒的运动图查开口、水位和倾倒时刻，再找轮缘上真实的固定方式。点开图片后可以继续点击放大局部。画前参考只供编者审阅，其中适合当轮的图另行编入 B、C、D，导出不会附带整组图和画法。

**目标是生成真实摄影质感的成片。** 古籍、测绘图、技术图解和博物馆实物用于查证构造。白底彩色线稿用于中间推理。原始提示词不含评分答案，不指定动漫、绘画等成片风格。历史复原与假设动作要标注为合成内容。

## 微小结构 · micro-1

打开 [祈年殿檐口的逐像素对照](index.html#Q03/B/4/micro/zh/2) 或 [悉尼港的细部](index.html#Q10/C/3/micro/zh/0)，点击部件名查看原图位置、放大图、如何补线和成片判据。20 题共 **117 处**，来自 **83 张**已有图片。放大图沿用原图像素与来源，不把不同局部计为多张素材。

- 本版带有局部图注的固定检索覆盖 128 轮。B 首轮不带局部提示，后续从既有对象逐步深入。C 的局部说明随当轮证据给出，物体可以在更早的画面中出现。D 按局部向相邻结构扩展。三种代码条件用同一轮检索。
- 每轮仍为 3 张图片和 3 条文本，图注长度有变化。图注的 `regions` 只含 `name`、`term`、`look` 和参考图的 `box`。左上为原点，右、下边界不含。`draw`、`check` 和关联轮次不进入模型输入。两个单次基线保持原样。
- 运行状态记录版本及资料修订号。新旧资料分组报告，未完成的旧实验请在原版本续跑。此次未重跑历史生图。

~~~sh
python sandbox.py Q03 --search "天坛琉璃滴水尖" -k 1
python sandbox.py Q10 --round C 3
python examples/Q03-detail/overlay.py
python score.py Q03 --micro --blank runs/q03-micro.json
# 逐项填完后运行
python score.py Q03 --micro --filled runs/q03-micro.json
~~~

### 独立的细部评分

盲评员按题设机位判断应有可见度。1 表示关系和尺度均成立，0.5 表示关系基本正确但有细部偏差，0 表示结构矛盾、必需结构缺失或细节夸大。若局部本就无法判定，可填字符串 `NA`，并填 `na_type` 为 `scale` 或 `occlusion`，在 `reason` 说明具体依据。擅改视点、过度模糊或遮住必需结构不可借此免责。远景若仍能判断轮廓、透空、明暗节奏，按这些可见表现给分。

同时报告可判定项目得分 `micro_percent` 和覆盖率 `coverage_percent`，另列排除项。全部不可判定时得分为 `null`。比较条件时还应报告相同可判定项目上的差异。原有 363 项和总分权重保持不变，微小结构另计。

## 题目与样例

| 题号 | 题目 | 轮数/路径 | 检索图 | 文本 | 留出图 | 参考代码 |
|---|---|---:|---:|---:|---:|---|
| [Q01](cases/Q01/task.json) | 应县木塔，数檐不数层 | 4 | 28 | 23 | 3 | [线稿](reference/Q01/sketch.py) |
| [Q02](cases/Q02/task.json) | 赵州桥，水面上的四个小拱 | 3 | 24 | 22 | 3 | [线稿](reference/Q02/sketch.py) |
| [Q03](cases/Q03/task.json) | 祈年殿，1911 年前后的冬晨 | 4 | 31 | 23 | 3 | [线稿](reference/Q03/sketch.py) |
| [Q04](cases/Q04/task.json) | 承启楼，从四楼廊柱之间往下看 | 3 | 26 | 23 | 3 | [线稿](reference/Q04/sketch.py) |
| [Q05](cases/Q05/task.json) | 阿布辛拜勒，门旁坍落的巨像 | 4 | 29 | 22 | 3 | [线稿](reference/Q05/sketch.py) |
| [Q06](cases/Q06/task.json) | 罗马万神殿，一束冬日天光 | 3 | 29 | 22 | 4 | [线稿](reference/Q06/sketch.py) |
| [Q07](cases/Q07/task.json) | 宫岛，木舟穿过海上大鸟居 | 4 | 30 | 24 | 3 | [线稿](reference/Q07/sketch.py) |
| [Q08](cases/Q08/task.json) | 埃皮达鲁斯，从横向过道望向圆场 | 3 | 26 | 24 | 3 | [线稿](reference/Q08/sketch.py) |
| [Q09](cases/Q09/task.json) | 李子坝，车头刚驶出楼体 | 4 | 33 | 24 | 3 | [线稿](reference/Q09/sketch.py) |
| [Q10](cases/Q10/task.json) | 悉尼港，桥拱下的白色屋顶 | 4 | 35 | 24 | 4 | [线稿](reference/Q10/sketch.py) |
| [Q11](cases/Q11/task.json) | 黄山，两只“猴子”只有一只回头 | 3 | 28 | 24 | 3 | [线稿](reference/Q11/sketch.py) |
| [Q12](cases/Q12/task.json) | 优胜美地，雨幕中的三处地标 | 4 | 30 | 24 | 3 | [线稿](reference/Q12/sketch.py) |
| [Q13](cases/Q13/task.json) | 阿姆斯特朗，扣好样品箱的瞬间 | 4 | 28 | 23 | 3 | [线稿](reference/Q13/sketch.py) |
| [Q14](cases/Q14/task.json) | 居里夫人，透过一排玻璃瓶 | 4 | 33 | 22 | 3 | [线稿](reference/Q14/sketch.py) |
| [Q15](cases/Q15/task.json) | 梅兰芳，临上场前的镜中人 | 5 | 37 | 24 | 3 | [线稿](reference/Q15/sketch.py) |
| [Q16](cases/Q16/task.json) | 刘翔，雅典决赛的最后一栏 | 4 | 28 | 22 | 3 | [线稿](reference/Q16/sketch.py) |
| [Q17](cases/Q17/task.json) | 《天工开物》竹帘刚刚离水 | 4 | 27 | 22 | 3 | [线稿](reference/Q17/sketch.py) |
| [Q18](cases/Q18/task.json) | 《御制耕织图》秧把还在空中 | 4 | 27 | 22 | 3 | [线稿](reference/Q18/sketch.py) |
| [Q19](cases/Q19/task.json) | 王祯《农书》筒车怎样把水送上岸 | 5 | 28 | 25 | 3 | [线稿](reference/Q19/sketch.py) |
| [Q20](cases/Q20/task.json) | 达·芬奇手稿，重锤尚未脱扣 | 4 | 27 | 24 | 3 | [线稿](reference/Q20/sketch.py) |

## 单题沙箱

Python 3.10 及以上。回放、自由检索、导出、计分只依赖标准库。像素合成、正式回传、绘制和自检需安装 Pillow 与 NumPy。

```bash
python sandbox.py Q03 --prompt
python sandbox.py Q03 --round B 4
python sandbox.py Q03 --search "瓦当 滴水 椽头" -k 4
python cases/Q19/sandbox.py --round D 1
python experiment.py Q04 C2 2
python plan.py --out runs/schedule.jsonl
```

每个 [cases](cases) 子目录都自带 `task.json`、单题 `sandbox.py`、`sandbox/images`、图文索引、三份路径文件和 [逐项来源示例](cases/Q03/sources.json)。可单独移动某一题，不需要其他题包。固定回放按 ID 取出**当轮 3 图、3 条独立文本**。图注随图提供。自由检索用本题汉字双字组和英文词打分，只用于扩展探索。正式跑分以冻结回放为准。

图片保留本地文件、说明、像素尺寸、SHA-256 与独立署名。文字区分文献、影像观察、局部观察与推断、空间物理推断、拍摄设定。`sources.json` 里 `documents` 记录来源页面，`texts` 对应来源或方法，`detail_evidence` 关联局部观察的图片编号，`round_candidates` 是编者标记过的适用轮次。全库可检索的图片多于单轮返回。不能把所有候选一次送进模型。

共享检索池的路径设置沿用原先的三种顺序。B 从完整构图向已有实例追加细节。C 从主体向周围逐步纠偏。首轮可以画出完整场景，后续按证据校正相邻物体的位置、比例、接触和遮挡。D 从关键局部向外补全相连结构。以筒车为例，B 从全机细化到绑筒和水流，C 先定整轮与溪岸的关系，再查支架、筒口、槽与流水的衔接，D 从一只倾水的筒沿轮缘和支承追到田渠。

### C 路径 · correction-1

首轮可以同时出现主体、人物、前景与背景。检索顺序决定当前有哪组证据，代码辅助从主体和关键关系逐步扩展到周围。已画对的保留，有偏差的就地修正，缺失才补。已有的游客不能因为本轮检索到游客就再增加一组。C0、C1、C2 共用这条规则，写代码的次数各自不变。

对照相邻两张干净渲染，查目标关系是否修正、原来正确的部分是否保持、有无重复或无关漂移。物体的首次出现时间不计分。各题 C.json 的 goal 是编者核查重点，不传给模型。保留 77 组检索原样，记录 state.json 的 c_revision。旧版 C 链请在原提交中续跑。早期 reference 里的分层草稿仅作编者几何调试，不限定当轮成片内容。

## 逐轮渲染协议

[实验协议](protocol.json) 固定 **GPT-6.2 为唯一代码作者**。每轮都要产生一张去掉辅助笔迹的写实渲染图。初始题意和首轮固定检索之后，逐轮代码组的流程如下。

1. GPT-6.2 写代码，画白底细线、曲线和点，可使用颜色。生图模型收到首稿和当轮资料，交回第一张照片 R1。
2. 确认 R1 后才释放第二轮检索。GPT-6.2 观察 R1 和新资料，按 R1 的实际像素坐标写出新增点线。运行器将这些线点叠在 R1 上，形成带标记的照片。生图模型据此和第二轮资料生成 R2。
3. 收到 R2 后才能开始第三轮。下一次补线的底图是 R2。首稿、旧代码、旧笔迹层和带标记的合成图都不再传递。最后一张干净照片送终评，中间每张照片和笔迹另行归档。

[查看祈年殿两轮实例](examples/Q03-B2/index.html) · [补线脚本](examples/Q03-B2/overlay.py) · [存档说明与回放步骤](examples/Q03-B2/prompts.md)

示范使用编者首稿，第二轮由 GPT-6.2 查看 1586 × 992 的实际照片后，在中轴石阶补出两组平台边界和扶栏转折。合成前后仅有 1,420 个像素不同，透明层外的像素全部相同。生图模型重渲染后的输出允许自然变化，需另外检查未标记区域是否漂移。例图为合成复原，第二轮完整提示词未留存，可核对图序、笔迹合成及存档结果。此示范不计入盲测。后续 [Emu 3.5 的 Q03 记录](results/emu35/cases/Q03.md) 单独归档。

| 条件 | 首轮 | 第二轮及以后 |
|---|---|---|
| `text` | 初始提示词 | 单次基线 |
| `images` | 初始提示词和 B 首轮三图，不带图注及资料卡 | 单次基线 |
| `B0 C0 D0` | 题意与本轮资料直接渲染 | 上轮照片与当轮资料直接渲染 |
| `B1 C1 D1` | GPT-6.2 白底首稿后渲染 | 上轮照片与当轮资料直接渲染，不重复送首稿 |
| `B2 C2 D2` | GPT-6.2 白底首稿后渲染 | GPT-6.2 在上轮照片上补线，带线照片和当轮资料送入生图模型 |

同一道题、同一路径的三种条件固定每轮检索，分别维护自己的渲染历史。每种语言完整运行一次，计 220 个实验、733 次生图、120 次首稿代码和 171 次照片补线代码。中英文提示词二选一。两版图池有差异，分开统计。计划写在 `plan.py`，其证据摘要只比较初始题意和固定检索，不包含随运行变化的照片。

### 运行一条路径

安装依赖后，在根目录运行以下命令。每次实验用一个新目录。每条命令只打印本步应发放的角色目录，完成时打印成片路径。外部生成与受测 Python 执行由实验调度端完成。命令里的 `results` 是外部返回文件所在的示例目录。

```bash
python -m pip install -r requirements.txt
python trial.py start runs/temple Q03 B2
# 把 round-01/coder 交给 GPT-6.2，隔离运行其 Python 脚本
python trial.py guide runs/temple results/sketch.png
# 把 round-01/renderer 交给生图模型，检查照片无标记后回传
python trial.py accept runs/temple results/r1.png
# round-02/coder 得到 previous.png 和新资料，运行补线脚本得到 marks.json
python trial.py guide runs/temple results/marks.json
# round-02/renderer 得到合成的 guide.png 和本轮资料
python trial.py accept runs/temple results/r2.png
```

- `trial.py` 通过 `state.json` 记录条件、语言、轮次、角色和渲染图哈希。禁止跳过当前角色，检查上轮图与可见输入是否被改动。后续代码轮只接收点线数据。坐标越界、明显成块、空笔迹、复用原输入作为输出会被拒绝。它不能自动判断照片质量、模型身份或是否残留辅助线。
- 首轮线稿用 PNG。后续代码生成 UTF-8 的 `marks.json`。参见 [格式与坐标样例](examples/Q03-B2/marks.json)。只使用具名线条和点，按左上原点给出整数像素坐标。程序生成 `layer.png` 供审计，生图端拿到的是合成图 `guide.png`。照片回传可用 PNG 或 JPEG，按实际画幅保存 RGB PNG。
- `sandbox.py` 是编者的检索工具，`experiment.py` 仅展示静态索引。正式跑分只发放 `trial.py` 当前指定的角色子目录。请在外部隔离环境执行代码并禁网，保存原始代码、模型标识、运行日志及随机种子。不要把整个实验目录、题库、评阅页、评审图或示例挂载到受测环境。公开仓库的留出图对读者可见。
- 版本 1.0 的分轮白底图保留在 `reference/`，只供编者按部件核查构图和编辑效果。版本 1.1 的逐轮生图只在首轮使用新生成的白底稿，后续轮次不读取这些参考图。

## 独立构图检查与评分

[交接说明](HANDOFF.md) 列出每题的函数入口和可替换参数。以 Q03 为例，白底只用彩色线和点画三道圆檐、放射瓦垄、半圆瓦当和收尖滴水，檐下构件在遮挡处断开。代码先校准相机视角，再决定细节密度。不用色块、贴图或涂满的排线表现材质。

```bash
python -m pip install -r requirements.txt
python render.py Q03 B 4 --out runs/q03.png
python render.py Q03 B 4 --edit --out runs/q03-evening.png
python check_lines.py runs/q03.png
python score.py Q03 --blank runs/q03-ballot.json
python score.py Q03 --filled runs/q03-ballot.json
python -m unittest -v
python verify.py --render
```

生成评分单后由盲评员逐项填入 0、0.5、1，再执行 `--filled`。摄影 20 分，空间物理 30 分，事实与形制 35 分，提示词遵循 15 分。每一维度内部等权。363 项中有 43 项专门检查局部细节，同时单列 `detail_percent` 便于比较，已经包含在 35 分维度内，不重复加分。评价可见部分，允许自然遮挡与合理的景深。用 `edit_probe` 对单独的重绘测试记录目标变化、关联变化及其余区域稳定性。

[完整性自检](report.json) 覆盖原图解码、去重、逐项哈希、题包路径、来源、离线回放、实验条件、评分总和、231 个独立构图样例和 20 个局部编辑。`check_lines.py` 检查纯白背景比例与连续实色窗口，能发现密集线条意外并成的块面。小块填充与结构合理性仍需目视核验。

## 资料边界与署名

- 证据按用途选择。测绘图看几何，历史图版看年代与构件，器物局部看连接点，实景照片看机位、光线与可辨程度。异地或异时的参照按图注限定用途。历史彩色外观、动作和天气含有题设推断。Q09 后期连拍只核列车运动，Q11 不把真猴和石猴同框照交给模型，Q13 目标档案同图异号留在评测侧。Q16 公开版用官方道次、场馆和不同时期动作资料交叉核验，雅典决赛原始新闻照片未在公开仓库分发。
- 所有配图独立保留作者、来源页面与许可标记。公开版收录按来源标记为公版、CC0、CC BY、CC BY-SA 或符合所列机构复用说明的材料，未统一改授许可。部分文件为来源站提供的缩略版本、原件页面渲染、图版局部截取或格式转换，文件名按题号重排。复用时查阅本题的 `cases/Qxx/sources.json` 与 `evaluation/Qxx/sources.json`。来源站可能记录不同的成像日期、出版期与入藏日。资料链接只供追溯，沙箱运行不需要访问。
- 图像许可及档案元数据以来源页为准。参考 [Wikimedia Commons 复用说明](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia) 和 [NASA 媒体使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)。NASA 或其他馆方并未为本项目背书。

## 更新公开阅读材料

以下命令从仓库根目录运行，依次重建交互入口、免脚本阅读器、GitHub 题卡、单文件图册、20 题检索计划与交接 ZIP。最后一条命令把现有的交接 PDF 一并打包。题目或协议变动后，需先同步校订 PDF、评阅表和预试清单，再更新压缩包。

~~~sh
python -B build_review.py
python -B build_reader.py
python -B build_cards.py
python -B build_atlas.py
python -B build_downloads.py
~~~

这些阅读材料包含后续轮次、编者核对目标或评审信息，只供实验人员查阅。正式实验应通过 [trial.py](trial.py) 按轮发放材料。
