# Build a 3D scene from a prompt

[Write a prompt](https://breezy.hellokaton.me/?remix=1) · [Open Air Mail](https://breezy.hellokaton.me/air-mail/) · [Read the scene skill](../.agents/skills/blood-scene/SKILL.md) · [中文](#用一句话开工)

Describe a subject and one thing a visitor should be able to do. “A clock” gives the model a shape. “Pull the dial off a brass alarm clock and watch the gears keep turning” gives it a reason to build separate parts.

[![A red mail plane with a yellow radial engine, its wings and landing gear separated from the body](air-mail.jpg)](https://breezy.hellokaton.me/air-mail/?parts=1)

## Give this to a coding agent

Use a coding agent with terminal access. [Create](https://breezy.hellokaton.me/?remix=1) assembles the prompt in your browser. The text stays on the page until you copy it. The agent writes the source and runs the build in your workspace.

```text
Start from https://github.com/hellokaton/breezy-bay in its own directory.
Read .agents/skills/blood-scene/SKILL.md and make a new scene in Blood.

Build a brass alarm clock. Let me pull the dial forward and see two gears
turning behind it. The hands keep moving while the clock is apart.

Model the pieces in code. Keep orbit, zoom and wireframe. Use the existing
WebGL renderer without Three.js, Blender, imported models or handwritten JS.
Build it, inspect desktop and mobile views, and fix anything that clips or
detaches. Give me the source and a single HTML file that opens offline.
```

Change the middle paragraph to make something else. A single brief can include several rounds of building, looking at frames and fixing the result. [The first bike](REMIX.md#what-the-first-render-got-wrong) had a scarf lying on the road.

## Try all four scenes offline

[Download the ZIP](https://breezy.hellokaton.me/breezy-bay.zip) and unzip it. Open `Breezy-Bay.html` or any of the three files inside `scenes/` in a WebGL 2 browser. Each HTML file also works by itself. The command `python tools/build.py --all` builds the same archive from the current sources.

## Follow the same steps by hand

[Set up the toolchain](../README.md#build-locally). Then run the command below from the repository root.

```sh
python tools/build.py --new alarm-clock
```

Open `dist/alarm-clock/index.html`. The first model is [Paper Sun](https://breezy.hellokaton.me/paper-sun/), a hub with twelve moving rays. Edit `scenes/alarm-clock.blood`. The first comment names the page. Keep `namespace breezy` on the next line so the model can use the shared player.

| A familiar task | Where to do it here |
| --- | --- |
| Model a part | In `sculpt()`, combine [primitives](../src/geom.blood) into an indexed mesh. Upload it once. |
| Set a pivot or parent | Define the part around its local origin. Multiply parent and child transforms with [`compose`](../src/space.blood). |
| Animate the model | In `pose()`, place the parts at time `t`. Use `split` for the transition between assembled and separated views. Name the action in `action_title()`. |
| Aim the camera | Return a shot from `lens(view, split)`. Adjust framing for tall screens with `view.compact`. |
| Change the sky | Optionally put a fragment shader beside the scene, named `alarm-clock.frag`. [Air Mail](../scenes/air-mail.frag) does this. |
| Export to the browser | The build embeds the compiled Wasm, GLSL, styles, fonts and generated adapter in one HTML file. |

The [player](../studio/player.blood) already handles camera input, pause, speed, PNG export and wireframe. You can use the same code for two gears by placing one mesh twice. The smaller gear should rotate faster, in the opposite direction.

```sh
python tools/build.py --scene alarm-clock --check
python tests/scene.py alarm-clock --screens .cache/alarm-clock
```

The second command uses [Playwright](../README.md#browser-checks). Inspect the captures at both widths. Click **Take apart**, then **Assemble** partway through the motion. The connection between parts should still make sense at the halfway point.

## How the plane comes apart

The propeller in [Air Mail](../scenes/air-mail.blood) spins around its own X axis. `split` moves it away from the nose. The plane banks in a separate transform. The propeller follows the bank even after you pull it forward.

```blood
let prop = xform(p(1.366+1.03*split,0.0,0.0),spin(t*15.107+0.54,0.0,0.0))
place(mut parts,art.prop,compose(plane,prop),0,true)
```

[See the assembled plane](https://breezy.hellokaton.me/air-mail/) · [Inspect the separated wireframe](https://breezy.hellokaton.me/air-mail/?parts=1&wire=1)

This approach works well for mechanical toys, illustrated characters and small worlds made from procedural shapes. A sculpted character with painted textures and a production rig still calls for a different set of tools. The project supplies a small renderer and a scene format. It does not import Blender scenes or run Three.js code.

## Publish

A scene has its own page at `dist/<slug>/index.html`. You can send that file directly. For GitHub Pages, choose **GitHub Actions** under **Settings → Pages** in your fork. Update the site links and social card in [the landing page](../site/index.html). Point the [shared GitHub button](../site/github.html) at your repository. The [workflow](../.github/workflows/pages.yml) tests the ride and builds each file in `scenes/` on pushes to `main`. On a project site, your page path will be `/<repo>/<slug>/`.

## 用一句话开工

打开[创作框](https://breezy.hellokaton.me/?remix=1&lang=zh)，写下你想做的东西和用户能操作的部分。复制完整提示词，交给有终端权限的编程助手。网页在本地组装文字，编程助手负责生成代码、编译和检查画面。

```text
在独立目录里使用 https://github.com/hellokaton/breezy-bay，先读
.agents/skills/blood-scene/SKILL.md，再用 Blood 做一个新场景。

做一只黄铜闹钟。按一下，表盘向前移开，露出两枚反向转动的齿轮。
拆开时指针继续走，合起来时所有零件都要回到原位。

用代码建模，沿用旋转、缩放和线框切换。不要用 Three.js、Blender、
外部模型或手写 JS。构建并测试，检查桌面和手机尺寸的实际画面。
交付源码和一个双击就能离线打开的 HTML 文件。
```

自己动手时，运行 `python tools/build.py --new alarm-clock`，打开 `scenes/alarm-clock.blood`。第一行注释是页面标题，第二行保留 `namespace breezy`，这样就能用共享播放器。`sculpt()` 做模型，`pose()` 控制运动，`lens()` 调镜头。改完运行 `python tools/build.py --scene alarm-clock --check`。作品在 `dist/alarm-clock/index.html`。

想看完整例子，可以先[拆开双翼机](https://breezy.hellokaton.me/air-mail/?lang=zh&parts=1)，再看[螺旋桨和机体如何联动](../scenes/air-mail.blood)。要改鹈鹕骑行的风景，可以从[富士山路线](REMIX.md)入手。
