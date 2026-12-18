# 命令与格式

所有命令在含 `SKILL.md` 的目录执行。示例坐标是接口样例，不能当作成绩或成品。输出使用新文件名。只运行当前任务需要的部分。

|任务|依赖|入口|
|---|---|---|
|配准与边缘|Node.js，原工程为 24|`scripts/review.mjs`|
|现有 PNG 排版、叠图、ID 转换|Python 3.10+，Pillow 10+|`scripts/plates.py`|
|编辑网格、网格检查|Blender 自带 Python、mathutils、NumPy|`scripts/author.py`、`scripts/check.py`|
|可编辑体积工程|另需 Blender 5.2.5 中启用 HairMesh 1.2.0|`author.py --hairmesh`|
|运行端接入|ES modules，校服模块调用方传入 Three.js。历史版本 0.178.0|`eyes.mjs`、`uniform.mjs`、`dynamics.mjs`|
|从视频选帧|FFmpeg 或 Python 的 imageio-ffmpeg|`reference-frames.mjs`|
|站姿比例|Python 标准库|`proportions.py`|
|眼区图纸|Node.js|`orbit.mjs`|
|头部与十种表情|浏览器 Canvas 2D、Three.js|`sections.py`、`form-fit.mjs`、`linework.mjs`、`view-fit.mjs`、`paint.mjs`、`perform.mjs`、`acting.mjs`|
|发束、接触与明暗|Blender、Three.js、原色和 ID 缓冲|`locks.py`、`contact.mjs`、`silk.mjs`、`luma.mjs`|
|衣片、裙褶和手势|Blender、Three.js|`blouse.py`、`blouse.mjs`、`dress.mjs`、`fingers.py`|
|叠图与外缘读数|由 review.mjs 调用|`registration.mjs`、`contours.mjs`|
|烘焙与八格表情板|浏览器、Blender 4.5|`bake.mjs`、`acting_board.py`|
|本地展示页截图|Node.js、playwright-core 和 Chrome|`capture.mjs`|

脚本按需使用。调用包含 `three` 的模块时，在工作项目里准备同版本 Three.js 和 addons，并让打包器或 import map 能解析它们。可将技能目录复制到工作项目再装所需依赖，原工程用 Node.js 24、Three.js 0.178.0、playwright-core 1.55.0。Python 命令使用 3.10 及以上。Blender 用自己的 Python。安装示意见仓库说明。

## 1　参考图和候选图

```sh
node scripts/reference-frames.mjs cuts.json frames-01
python scripts/proportions.py proportions.json ratios.json
```

复制 [cuts.json](../examples/cuts.json)，每项写独立 `id`、本地 `source`、秒数 `t`。路径按配置文件所在目录解析。默认输出全帧 PNG。裁切用 `crop:[x,y,w,h]`，只裁切时仍为 PNG。若再给等比例 `scale:[W,H]`，按原项目的 BT.709 输入、BT.601 输出、Lanczos、4:4:4 质量 1 生成 JPEG。其他色彩矩阵先核片源，避免套错。设置 `FFMPEG` 指向本地可执行文件，未设时从 imageio-ffmpeg 查找。输出到新目录，`index.json` 留在工作区，勿发布含片源位置的索引。

复制 [proportions.json](../examples/proportions.json) 填 `views`。一图一项，记录唯一 `id`。图像左上为原点，Y 向下。`crown` 发顶主体、`chin` 颏底、`floor` 站立支承线上的点。`headL/R` 与 `shoulderL/R` 用于横宽，其他点算相对高度。坐姿、裁边和视角差异大的图单列。空点不参与计算。

```sh
node scripts/review.mjs examples/shots.json review.json
python scripts/plates.py overlay review.json front ref.png render.png overlay.png --marks
python scripts/plates.py sheet contact.png color.png gray.png locks.png parts.png --columns 2 --rect 120 48 510 468
```

复制 `examples/shots.json`，改成当前图的像素坐标，左上为原点。叠图需要另备与坐标对应的两张图。橙点是参考，青点是候选。并排图使用同一机位的现成图，输入顺序即输出顺序，矩形右边和下边不含。

- `shots[]` 每项给唯一字符串 `id`。配准用 `ref.eyes` 和 `raw.centres`，按画面从左到右。每点为 `[x,y]`，不可见填 `null`。`raw.yaw` 为有符号水平角。双眼不可齐见时，`ref.eyes` 只填可见的一点，`raw.centres` 仍保留两个槽。正角用索引 1，其他用 0。两图补 `nose`。
- 可选 `nose / chin / mouth / hair`，`brows` 为点数组。参考写 `iris` 和 `lids`，每个眼裂是 `[x0,y0,x1,y1]`。候选写 `irises` 和 `lifts`，后者是每眼一对上下点。明确镜像时在参考内给 `mirror:true, width:原图宽`。按像素边界坐标做 `width−x`，点位与参考图一起翻转。
- 转角扫描用同一 `sweep` 名、`angle`、`iris_px`。连续同方向、同表情、同俯仰的画面一组。`iris_px` 为该眼可见虹膜整数像素数。不可测的帧不要加进扫描组。要保留该帧的其他读数时去掉 `sweep`，不要填成 0。`returned` 是已出现、再消失、再露出的记录。
- 输出 `fit.factor`、`roll`（度）、`reading`、`loss`。定位点重合、遮挡或无独立测量项会返回 `null` 和原因，不以 0 表示成功。

## 2　分色与折角

```sh
python scripts/plates.py runs parts.png parts.json
node scripts/review.mjs shots.json edges.json
```

`parts.png` 使用整数标签或调色板索引，关闭色彩变换、抗锯齿和混色。0 背景，1 全部发束，2 脸和手，3 校服与其他遮挡。输入 `shots.json` 可只写 `{"shots":[{"id":"side","mask":"parts.json"}],"paths":true}`。相对路径以配置所在目录为准。每行从 0 开始写 `[起始横坐标,标签]`，最后一段延伸到图宽。`paths` 可省略，开启后会附外缘、贴脸线和衣物边界。`contour.left/right.peak` 为最大内凹，`short` 为短弦偏离。空值表示没有连续可测区间。

## 3　编辑控制网

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/author.py -- examples/lock.json lock.blend
blender --background --python-exit-code 1 --python scripts/author.py -- job.json edit.blend --hairmesh edit.hairmesh
blender --background --factory-startup --python-exit-code 1 --python scripts/author.py -- job.json export-copy.blend --runtime-copy --glb head.glb
```

作者脚本只在新空白后台会话生成控制网。`--hairmesh` 和 `--runtime-copy` 二选一。前者需使用已启用扩展的空启动配置，不带 --factory-startup。该命令清空本次后台会话的初始场景对象，再通过已安装扩展的 Python 接口写项目，扩展未随包提供。后者保留控制网的选定环和细分修改器。附加 `--glb` 时再把生成集合的已求值网格导出，Y 向上，含 UV 与自定义属性。该 GLB 是中间文件，显示效果还要接材质。

- `job.json` 可含 `head`、`locks` 或两者，HairMesh 需要两者。`unit_mm` 每绘图单位毫米数，默认 0.565。`origin_y` 默认 310。绘图坐标 X 向右，Y 向下，Z 向前，Blender 坐标为 `(X,−Z,origin_y−Y)×unit_mm/1000`。`hm_size` 默认 0.25。
- `head` 设 `{"profile":"profile.net","basis":"drawn","sub":1}`。每行空格分隔 `Y X0 Z0 ... X21 Z21`。从额面中线绕到后中线，首尾 X 为 0，其他 X 为正，Y 递增，至少 3 排。支持 # 注释。图纸只存半边。
- 采用原坐标时可选 `basis:fixed` 或 `live`，另给 `sockets` 文件，每行 `Y Z0 ... Z11`，横坐标为 `0 7 16 29 43 60 78 96 115 130 141 152` 或自定 `rakes`。原图 Y 排如下。`ears:true` 仅适用于与该布局对齐的侧面。默认 `ear_fit:"revised"` 用后期第 8–23 排、第 15–17 列，先调第 7–24 排接缝，再只顺耳窝内层。`ear_fit:"early"` 保留早期第 9–22 排、第 15–19 列。均从 0 编号，共 34 个边界点。原坐标模式建立 Portrait 面角 UV 和局部顶点组。其他角色先用 drawn，另按实际耳位布线。
```text
28 40 64 88 124 168 204 231 250 266 281 298 318 333 347 357 364 368 375 385 397 410 421 426 431 434 437 442 449 458 470 482 492 497 501
```
- `locks[]` 见 `examples/lock.json`。`rows` 每行为 `[中心X,中心Y,中心Z,半宽X,半宽Z,厚度]`，在正侧绘制。`side` 取 ±1。`normal` 用 radial 或固定 positive、negative。可选 `small:true`、`roll`（弧度）、`sub`、`step`。`reduce` 取 keep、framing、under-ear、back，默认 keep。
- `fibres` 每条 `[起点比例,终点比例,起始列,中间列,结束列,抬高,半径]`。列坐标沿截面循环。可用小数。`fine:true` 将四边细丝改成六边。编辑端封口和法线统一后，检查母束与细丝关系。

## 4　相交与运动

```sh
blender --background --disable-autoexec lock.blend --python-exit-code 1 --python scripts/check.py -- examples/check.json check.json
```

`pairs` 写对象名对，自己与自己检查单束，两个名字检查邻束。`frames` 写整数帧。`mm_per_unit` 默认按场景单位换算。采样评估后的三角形和世界变换，结束恢复帧号，不保存输入工程。只在可信工程中使用，依赖被禁用脚本的驱动器需另核动作。

- `pairs` 输出为 BVH 命中对数，`segments` 是提取的相交段数量。`bounds_mm` 给世界范围。共面、相切和拆点情况单独回看。
- 检查可见交线时再给 `"ids":{"A":1,"B":2},"passes":{"12":"locks12.json"}`。这里每个对象用独立正整数 ID，用 runs 转换。与第 2 节的四类掩码分开。使用活动相机、正方形像素、未裁切的同帧图，可附 `roi:[x0,y0,x1,y1]`。`visible:null` 表示无法给出投影判断。
- 运动检查增加 `"track":["A"],"anchor":"Shoulder"`。锚点是场景中跟随肩部的对象，单位缩放。用连续帧和稳定顶点顺序。前两帧没有二阶读数。`step_mm` 为最大单帧位移，`second_mm` 为二阶差分峰值，`rms_mm` 为二阶差分均方根。比较时帧率必须相同。
## 5　运行端模块

先读[接入顺序与完整命令](runtime.md)。下列三个入口适合需要局部算法的项目。

直接从 `scripts` 导入 ESM。坐标和维度要先匹配。下列片段说明接口，变量来自调用方角色。

```js
import {eyeSampler} from './scripts/eyes.mjs'
import {sleevePattern, seatedPattern, pleat} from './scripts/uniform.mjs'
import {bakeGuides, classDesk} from './scripts/dynamics.mjs'

const makeEye = eyeSampler(paths)
const eye = makeEye(1, {side: .2, shut: 0, joy: .4}, faceDepth, projectEyeX)
const white = eye.patch()
const iris = eye.patch({disc: [cx, cy, rx, ry], pad: .36, tilt: 0})

const update = sleevePattern(THREE, sleeveMesh, 1)
update(elbow, wrist, shoulder, armRotation, true)
const rings = seatedPattern(THREE, seat)

const motion = bakeGuides(guides, t => ({...restAt(t), desk: true, surface: classDesk}))
const deltaCm = motion.sample(seconds)
```

- `paths.aperture` 和 `paths['profile-aperture']` 为扁平数组，起点 x,y 后跟每段两个控制点和终点 x,y。总段数偶数，末点等于起点，上下两半由内向外读取时 X 各自递增，范围 42–130。高度相对原图 203 附近的局部原点，闭眼线用整图 Y。`faceDepth(x,y)` 返回细分头面 Z，`projectEyeX(x,sign,pose)` 默认恒等，可接现有眼窝横向映射。`side` 为有符号转头量 −1 至 1，`shut` 与 `joy` 为 0 至 1。返回 positions、uv、index，单位米，Y 向上。两眼共用视线目标，各自传局部盘心和半径。高光、描线、材质由调用者提供。
- `sleevePattern` 接收 Three.js 模块、专用空网格和方向 ±1。`elbow` 与 `wrist` 是肩为原点的厘米向量，`shoulder` 为厘米空间位置，`armRotation` 把向下的上臂转向目标，使用 Three.js 四元数。输出局部米坐标，左右分支由父节点按 side 镜像 X，避免再旋转一次。原标尺肩高 109.72、上臂长 22.06。贴图上下分区，袖口靠近中界。
- `seat` 的 z、depth、top、round 单位为米，+Z 为前。`rings` 是 21 排截面，每排为前缘 Y/Z、半宽、侧面 Y/Z、后缘 Y/Z，单位厘米。第三参数可换成自有截面，第四参数为裙口后缘 Y。`pleat` 提供 16 褶、每褶 9 段的周期采样。保留自有骨架与布料绑定。
- `guides` 每项给 `centres:[[x,y,z],…]`，单位厘米、Y 向上、由根到梢。可加 `rear,freeFace,side,seed,move,radius`。历史小束 radius 大于 0 才做相邻分离。`restAt(t)` 返回 `{rest,normalY,forwardY,A,breeze}`，rest 是同顺序的扁平三维点，A 是把位移转到目标系的 3×3 列主序旋转，默认单位阵。normalY、forwardY 来自头部方向轴。`classDesk` 只匹配原桌面，用自己的 `surface(x,z)` 返回高度，无支撑时返回负无穷。`bakeGuides` 默认 16 秒，预热 250 步，walk 模式 153 步。要能为负时间提供姿势。返回的是相对位移，按 offsets 定位后插回网格截面。肩、手、衣领避让需由角色现有接触层处理。
