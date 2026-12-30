<div align="center">
  <h1>Breezy Bay · 鹈鹕骑行</h1>
  <p>用 Blood 建模、做动画，分享时只要一个 HTML 文件。</p>
  <p>
    <a href="https://breezy.hellokaton.me/?scene=fuji&amp;lang=zh"><strong>去富士山骑行</strong></a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/breezy-bay.mp4">看 15 秒高清演示</a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/?remix=1&amp;lang=zh"><strong>做自己的场景</strong></a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/breezy-bay.zip">下载离线包</a> &nbsp;·&nbsp;
    <a href="docs/PERFORMANCE.md">性能实测</a> &nbsp;·&nbsp;
    <a href="README.md">English</a>
  </p>
  <a href="https://breezy.hellokaton.me/breezy-bay.mp4"><img src="docs/ride.webp" width="100%" alt="点开 1080p 影片，看鹈鹕从富士山骑进太空。"></a>
</div>

起初我想试试，不用 Three.js 和 Blender，能不能让一只鹈鹕骑着自行车沿海兜风。后来我给它装了一台相机。按 `P` 拍了一张 1280 × 720 的 PNG，有 1.44 MB。整趟可以互动的骑行只有 **248 KB**。[文件大小怎么测的](docs/PERFORMANCE.md)

点一下「开启声音」，把时速拉到 30 公里，再按 `C` 滑行。鼓声退下去，能听到花鼓空转。按 `B` 响铃，鹈鹕还会回两声。

<p align="center">
  <a href="https://breezy.hellokaton.me/?scene=fuji&amp;lang=zh"><img src="docs/fuji.jpg" width="32.6%" alt="富士山下"></a>
  <a href="https://breezy.hellokaton.me/?sky=night&amp;lang=zh"><img src="docs/midnight.jpg" width="32.6%" alt="灯塔夜骑"></a>
  <a href="https://breezy.hellokaton.me/?scene=orbit&amp;lang=zh"><img src="docs/orbit.jpg" width="32.6%" alt="小星球"></a>
</p>

## 从一句话到一个能玩的 3D 模型

我把仓库交给一个没看过前面开发过程的编程助手，给了它一句创意描述。

> 一只黄铜蜂鸟。点一下，翅膀展开，能看见里面转动的齿轮。

它做出了下面这只蜂鸟。第一版在手机上差点切掉翼尖，助手看过截图后自己调了镜头。[看第一版和成品](docs/BRASSWING.md)

| [黄铜蜂鸟](https://breezy.hellokaton.me/hummingbird/?parts=1&lang=zh) | [空中邮差](https://breezy.hellokaton.me/air-mail/?lang=zh) | [纸太阳](https://breezy.hellokaton.me/paper-sun/?lang=zh) |
| :---: | :---: | :---: |
| [![展开翅膀看齿轮](docs/hummingbird.jpg)](https://breezy.hellokaton.me/hummingbird/?parts=1&lang=zh) | [![拆解双翼机](docs/air-mail.jpg)](https://breezy.hellokaton.me/air-mail/?parts=1&lang=zh) | [![转动的光芒](docs/paper-sun.jpg)](https://breezy.hellokaton.me/paper-sun/?lang=zh) |
| [翅膀铰链](scenes/hummingbird.blood) | [零件拆解](scenes/air-mail.blood) | [从这里起步](scenes/paper-sun.blood) |

**用编程助手做** · 打开[创作框](https://breezy.hellokaton.me/?remix=1&lang=zh)，描述你想做的东西和用户能操作的部分。复制完整提示词，交给有终端权限的编程助手。仓库自带[场景制作技能](.agents/skills/blood-scene/SKILL.md)，告诉它如何建模、编译和检查画面。鹈鹕骑行反复改了很多轮。做下一个模型时，已经有现成的渲染器和交互可以用。

**自己写代码** · [装好工具](#本地构建)后，用下面的命令创建一个能跑的项目。`sculpt()` 做模型，`pose()` 控制运动，`lens()` 调镜头。

```sh
python tools/build.py --new alarm-clock
# 编辑 scenes/alarm-clock.blood
python tools/build.py --scene alarm-clock --check
```

双击 `dist/alarm-clock/index.html` 就能离线打开。[从提示词到成品](docs/WORKFLOW.md#用一句话开工) · [给鹈鹕换条路线](docs/REMIX.md#最小改编路径)

## 画面背后

| 细节 | 实现 |
| --- | --- |
| [车停下来的那只脚](src/ride.blood) | 先用两个圆的交点确定膝盖的位置。车速归零时，一只脚蹼从踏板落到地面。 |
| [小星球](src/planet.blood) | 路面沿着车轮弯曲，半径在变，前后轮都要贴地。 |
| [线框](src/graphics.blood) | 从同一份三角形索引画出边线。拖动镜头可以看到另一侧。 |
| [节拍](src/sound.blood) | Blood 合成 12 种声音，用实际车速控制节拍。海湾是木琴，富士山用拨弦，小星球换成电子音色。 |

[Blood](https://github.com/anomalyco/blood) 编译成 WebAssembly，GLSL 在 WebGL 2 上绘制场景。构建工具用 PScript 根据 [Blood 的接口声明](src/browser.blood)和 [Python 宿主代码](tools/window.py) 生成浏览器适配器。仓库没有手写的 JavaScript 或 TypeScript 文件，打开网页仍需启用 JavaScript。

初次打开只请求一个 HTML 文件。模型、声音和纹理都由代码生成。按 `E` 切到[省电模式](https://breezy.hellokaton.me/?quality=eco&lang=zh)，渲染宽高各降到原来的 75%，每秒最多绘制 30 帧。[查看 CPU、显卡时间和内存实测](docs/PERFORMANCE.md)

## 本地构建

[Blood 包清单](package.blood)在仓库根目录。在这里运行 `blood check` 和 `blood test --release` 就能检查[骑行逻辑](src/main.blood)，无需打开浏览器。构建网页时，脚本会打包着色器，把每个场景编译成一个独立页面。

准备 [Blood 0.0.27](https://github.com/anomalyco/blood/releases/tag/v0.0.27)、Python 3.10+ 和 LLVM。Ubuntu 24.04 可用 `clang-18` 和 `lld-18`。把 `blood` 和 `wasm-ld` 放到 PATH，或用 `BLOOD_WASM_LD` 指定链接器。

```sh
git clone https://github.com/hellokaton/breezy-bay.git
cd breezy-bay
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py --all --check
```

用支持 WebGL 2、WebAssembly 和 gzip 流解压的新版浏览器打开 `dist/index.html`。其他作品在 `dist/` 下的同名目录。只想构建骑行页，运行 `python tools/build.py --check`。

### 浏览器检查

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py
python tests/scene.py air-mail --screens .cache/air-mail
```

### 骑行操作

拖动旋转，滚轮或双指缩放，双击回正。系统开启「减弱动态效果」时，进入页面会先暂停。

| 操作 | 快捷键 |
| --- | --- |
| 暂停、调速、滑行 | `空格` · `←` `→` · `C` |
| 节拍、按铃、保存 PNG | `S` · `B` · `P` |
| 切换时间、线框、下一站 | `L` · `W` · `R` |
| 选择镜头、小星球、自动巡游 | `1` 至 `6` · `O` · `T` |
| 省电模式、全屏、创作提示词 | `E` · `F` · `M` |

[把自己的作品发布到 GitHub Pages](docs/WORKFLOW.md#publish)

## 致谢

作者 [Katon](https://hellokaton.me/)。鹈鹕骑车的灵感来自[这篇掘金文章](https://juejin.cn/post/7719481863739932710)。本项目的模型、动画和声音均由代码制作。

项目采用 [MIT 许可](LICENSE)。Bay Display 是 [Lobster](site/fonts/lobster.txt) 的改名子集，与 [Nunito](site/fonts/nunito.txt) 一样使用 SIL 开放字体许可。[PScript](tools/PSCRIPT-LICENSE.txt) 使用 BSD 2-Clause 许可。
