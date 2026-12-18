# Ink Character · 二次元角色建模

**简体中文** ｜ [English](README_EN.md)　 ·　 Original Edition

这里保留最初的制作流程和工程参数。制作新角色或修正已有模型，推荐使用 [Ink Character 优化版](https://github.com/fengran025-star/ink-character-enhanced)。

从角色参考到 Blender 控制网和 Three.js 实机，用相同机位检查五官、发束、校服和动作。

<!-- local-gallery:start -->
[![高木同学校服全身、斜侧与闭眼笑，成图、网格与灰模](gallery/showcase.png)](gallery/showcase.png)

[更多角度与全身背侧](gallery/views.png) · R20 校服模型。每行同一机位、同一时刻。灰模关闭了眼睛与口腔的着色。

高木同学校服案例为《擅长捉弄人的高木同学》（原作山本崇一朗）的非官方建模练习。图片仅作效果展示，相关权利归各自权利人。本项目与官方无关联，不提供该角色模型或素材下载。

<!-- local-gallery:end -->
适用于 Codex 和能读取本地技能文件的 AI。让 AI 先对齐参考姿势，再查“正面像、转头就不像”“发束突然折进去”“闭眼笑时嘴太扁”等问题。原版保留了当时的参数、失败案例和回退办法。

[技能入口](skills/ink-character-original/SKILL.md) · [完整流程](skills/ink-character-original/references/process.md) · [外观与比例](skills/ink-character-original/references/aesthetic.md) · [工具用法](skills/ink-character-original/references/tools.md) · [历史案例](skills/ink-character-original/references/evidence.md)

## 怎么一起看图

**看到哪张不舒服，直接说图号就行。** 也可以把图圈起来，画出希望的轮廓和发流。AI 要先说明这种反馈方式，给图片标上编号，保留你喜欢的部分，再回到同一帧查原因。

先把参考按角度、表情、姿势和局部分类。正面不足以确定侧脸和后脑。AI 应主动列出缺图。需要补图时，按你的指令生成，逐张确认哪些可用于定形、哪些只借动作。未经确认的补图不参与锁定外形。

[看图、圈画与参考分类](skills/ink-character-original/references/feedback.md)

## 安装

下载并解压仓库。在仓库根目录使用 Python 3.10 及以上版本执行下列命令。

```sh
python tools/install.py
```

默认安装到用户的 `.codex/skills`，设置 `CODEX_HOME` 时优先使用它。指定 `--to 目录` 可改用其他技能根目录。同名目录存在时停止，不覆盖。也可以手动复制 `skills/ink-character-original`，保留目录名。在新的 Codex 会话中按名称调用。其他 AI 从 [SKILL.md](skills/ink-character-original/SKILL.md) 开始，按相对路径读文档。

## 第一个任务

```text
使用 $ink-character-original。保留我认可的正面和闭眼笑。
先复现参考的头倾和眼线，再定位转头时远眼被鼻梁切直的问题。
保存修改前后的同机位截图，列出需要回退的条件。
```

## 按已有材料选工具

|已有输入|可做的事|工具|
|---|---|---|
|视频与多角度站姿|选定时间点取帧，对齐头身和肩线|`reference-frames.mjs`、`proportions.py`|
|参考与角色局部点位|同姿配准、远眼重现、侧发折角|`review.mjs`、`plates.py`|
|头部图纸或发束截面|创建可编辑控制网、体积引导线和减环副本|`author.py`|
|可评估的 Blender 工程|查邻束相交、投影可见性与肩部相对跳动|`check.py`|
|脸部图纸与头部曲面|转头修形、眉眼、笑口与连续表情|`orbit.mjs`、`perform.mjs`、`acting.mjs`|
|衣片、手部关节和发束|衣领、袖口、裙褶、手势与动态接触|`blouse.py`、`dress.mjs`、`fingers.py`、`contact.mjs`|
|实际运行端|查明暗、同机位输出三种画面、导出独立表情板|`luma.mjs`、`capture.mjs`、`bake.mjs`、`acting_board.py`|

先按任务选择模块。无需启动整套软件。只处理点位时，进入 `skills/ink-character-original`，复制 `examples/shots.json` 为 `shots.json`，替换为实际读数，用 Node.js 执行 `node scripts/review.mjs shots.json review.json`。

[浏览器和 Blender 接入](skills/ink-character-original/references/runtime.md)列出输入格式、坐标与导出顺序。只需量比例可直接用标准 Python。下面按任务选用，在工作项目内安装。取帧也可以直接设置 `FFMPEG` 环境变量。使用浏览器依赖时将模块放进能解析同一份 Three.js 的项目。Blender 工具需另备对应版本。

```sh
python -m pip install "Pillow>=10" imageio-ffmpeg
npm install three@0.178.0 playwright-core@1.55.0
```

## 文件范围

这些方法来自实作。已有图纸、控制网或展示页时，可以按模块接入。新项目仍要为角色制作自己的图纸、发束截面、校服纸样、骨架、材质输入与镜头。工具没有附带成品角色或完整运行环境。先用成图判断是否神似，再核对网格和动作。工具检查通过不等于用户认可。

## 打包

`python tools/package.py` 在 dist 生成项目包和独立技能包，默认不附展示板。加入自有图片时使用 `--with-gallery`。

[来源和范围](NOTICE.md) · [许可](LICENSE)
