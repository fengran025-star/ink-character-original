# Ink Character · Original Edition

<!-- local-gallery:start -->
[![高木同学校服全身、斜侧与闭眼笑，成图、网格与灰模](gallery/showcase.png)](gallery/showcase.png)

[更多角度与全身背侧](gallery/views.png) · R20 校服模型。每行同一机位、同一时刻。灰模关闭了眼睛与口腔的着色。

<!-- local-gallery:end -->
面向 Codex 和可读取技能目录的 AI。根据参考图制作二次元校服角色，在 Blender 调整网格，在实际镜头里检查转面、表情、头发和服装。保留原工程的算法、有效参数和回退办法。仓库提供方法和工具，不包含示例角色的模型文件。

[技能入口](skills/ink-character-original/SKILL.md) · [工具用法](skills/ink-character-original/references/tools.md) · [历史案例](skills/ink-character-original/references/evidence.md)

## 开始前

**看到哪张不舒服，直接说图号就行。** 也可以把图圈起来，画出希望的轮廓和发流。AI 要先说明这种反馈方式，给图片标上编号，保留你喜欢的部分，再回到同一帧查原因。

先把参考按角度、表情、姿势和局部分类。正面不足以确定侧脸和后脑。AI 应主动列出缺图。需要补图时，按你的指令生成，逐张确认哪些可用于定形、哪些只借动作。未经确认的补图不参与锁定外形。

[看图、圈画与参考分类](skills/ink-character-original/references/feedback.md)

## 安装

下载仓库并解压，在包含本说明的目录执行安装命令。Python 3.10+ 可运行安装脚本。读手册无需安装 Blender。

将 `skills/ink-character-original` 整个目录复制到 Codex 的技能目录，保留文件夹名。也可直接将技能入口和相对路径下的文件交给能读 Markdown、运行命令的 AI。重新打开会话后按名称调用。

```sh
python tools/install.py
```

默认安装到用户的 `.codex/skills`，设置 `CODEX_HOME` 时优先使用它。指定 `--to 目录` 可改用其他技能根目录。同名目录存在时停止，不覆盖。只读手册不需要额外依赖。

## 开始

```text
使用 $ink-character-original。保留我认可的正面和闭眼笑。
先复现参考的头倾和眼线，再定位转头时远眼被鼻梁切直的问题。
保存修改前后的同机位截图，列出需要回退的条件。
```

|已有输入|可做的事|工具|
|---|---|---|
|参考与角色局部点位|同姿配准、远眼重现、侧发折角|`review.mjs`、`plates.py`|
|头部图纸或发束截面|创建可编辑控制网、体积引导线和减环副本|`author.py`|
|可评估的 Blender 工程|查邻束相交、投影可见性与肩部相对跳动|`check.py`|
|实际运行端|接入眼睑裁切、连续袖口、椅沿截面和头发动态|`eyes.mjs`、`uniform.mjs`、`dynamics.mjs`|

先按任务选择模块。无需启动整套软件。只处理点位时，进入 `skills/ink-character-original`，复制 `examples/shots.json` 为 `shots.json`，替换为实际读数，用 Node.js 执行 `node scripts/review.mjs shots.json review.json`。

## 打包

`python tools/package.py` 在 dist 生成项目包和独立技能包，默认不附展示板。加入自有图片时使用 `--with-gallery`。

[来源和范围](NOTICE.md) · [许可](LICENSE)
