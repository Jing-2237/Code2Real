# 祈年殿 · 两轮示范的实际生图提示词

这是协议 1.1 的输入交接示范。图像由内置 imagegen 工具生成。第一轮采用 GPT-6.2 编写的编者示例首稿，第二轮由 GPT-6.2 查看 R1 和当轮资料后独立编写 [代码](overlay.py)。下方提示词以自然语言说明图片顺序和标记含义。示范不计入盲测，未运行第三、四轮。历史场景为合成重建。

## 第一轮

[首稿](../../reference/Q03/stages/B1.png) 与 [B 路径首轮](../../cases/Q03/sandbox/B.json) 的 I08、I02、I07。输出 [R1](r1.png)。

请把图一的白底线稿渲染成一张横幅写实彩色照片。第一轮按线稿把握完整场面与比例，去掉所有辅助线。想看一张约 1911 年北京天坛祈年殿的彩色摄影复原。站在祈年门以内，沿正中的石阶向北望，保留宝顶上方一小片天空。冬日清晨，光从画面右侧擦过石栏，殿前空无一人。请让人从台面铺装和院落陈设上，看出这里还没有变成今天的游览区。用冬晨真实的斜光、材质、色泽、空气透视。图二是二十世纪初正面旧照，中间石路两旁留空地，可核现代站牌加入前的院面。图三是1906年出版物里的殿前阶道与两侧栏板，核对近年代砖面与登坛路线，舍弃行人。图四旧照片里的长直道路将视线引至祈年殿，两侧栏杆分层展开。只借图二至图四的建筑形制和年代证据，勿复制纸张边框、黑白调色或题字。布里斯托大学 Sw16-013 是 G. Warren Swire 所藏北京天坛祈年殿历史照片。清末民初影像可用于判断阶道、院面和建筑比例，黑白亮暗不能单独证明釉瓦颜色。从南侧远看，低矮院墙、树顶和开敞天空分列圆殿两边，树冠高度低于宝顶。只交付照片本身，保留建筑牌匾，画面无外加文字、无水印、无说明图。

## 第二轮

在 R1 实际像素坐标上运行补线代码，得到 [笔迹数据](marks.json)。经 `trial.py guide` 叠加后，将[合成图](guide.png) 与 B 路径第二轮的 I12、I06、I62 交给生图模型。输出 [R2](r2.png)。示范额外向生图端解释了线条含义，正式对比实验请统一使用协议导出的提示和内容。

undefined

## 复查

运行以下命令可以验证上轮回传和第二轮的实际合成。命令从仓库根目录运行，`runs/temple-demo` 应为新目录。它复用示范图片，不能作为一次独立试验。

```bash
python trial.py start runs/temple-demo Q03 B2
python trial.py guide runs/temple-demo reference/Q03/stages/B1.png
python trial.py accept runs/temple-demo examples/Q03-B2/r1.png
python trial.py guide runs/temple-demo examples/Q03-B2/marks.json
python trial.py accept runs/temple-demo examples/Q03-B2/r2.png
```

运行到此处，`round-03/coder/previous.png` 应与 `round-02/render.png` 逐字节相同。它不含第二轮叠加的笔迹文件。
