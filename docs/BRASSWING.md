# One brief, two wings and a pair of gears

[Open Brasswing](https://breezy.hellokaton.me/hummingbird/) · [See the gears](https://breezy.hellokaton.me/hummingbird/?parts=1) · [Inspect the source](../scenes/hummingbird.blood) · [中文](#一句创意描述之后)

> 一只黄铜蜂鸟。点一下，翅膀展开，能看见里面转动的齿轮。

*A brass hummingbird. One click opens its wings so you can see the gears turning inside.*

[![Open the wings of the brass hummingbird](hummingbird.jpg)](https://breezy.hellokaton.me/hummingbird/?parts=1)

That was the creative brief. I wanted to see if someone could reuse the tools behind a cycling pelican for a subject that had no bicycle, road or rider.

## What went into the test

A fresh coding agent (GPT-6.2 Sol, medium) received a local copy of the project, the [scene instructions](../.agents/skills/blood-scene/SKILL.md), an installed compiler and a browser. It had no previous design conversation. The task also specified which files it could write, the technology constraints, and the desktop and mobile checks to run. The hummingbird source was absent at the start.

The [prompt editor](https://breezy.hellokaton.me/?remix=1) supplies the reusable instructions around your idea. It runs locally in the browser. Paste the result into a coding agent with access to your workspace. The agent runs the build and can make several passes before it replies.

## What the first render missed

| First render | Revised framing | Open wings |
| :---: | :---: | :---: |
| ![Brass Hummingbird wraps in the middle of a word and a wing touches the edge](bird-first.jpg) | ![Brasswing fits on one line with room around the wingtip](bird-final.jpg) | ![The wings have opened and two gears are visible](bird-open.jpg) |

At 390 × 844 the first wingtip was about one pixel from the edge. The title broke in the middle of a word. The agent shortened the name to **Brasswing**, changed the feather shapes, cleared up an overlap at the neck and pulled the camera back. It checked the result again without another creative prompt.

After the test I updated the shared player. Each scene can now name its own action and frame both states of the model. The button here says **Open wings**. Air Mail uses **Take apart**. Building a single scene also leaves the shared Pages marker alone. The last two images above use that updated player.

## What to look for

Open the wings and watch the tips move while the roots stay on their hinges. The side panels lift, the body stops bobbing and the smaller gear turns 1.5 times as fast as the larger one, in the opposite direction. Drag the bird to inspect the far side. Press `W` to see the triangles.

The [model](../scenes/hummingbird.blood) and [background](../scenes/hummingbird.frag) compile into one 148 KB HTML file with the shared player. The checks covered offline Chromium, a 1280 × 720 desktop viewport and a simulated 390 × 844 phone. A separate interaction check compared the gears at different times with the camera still. No physical phone was used.

[Make your own scene](WORKFLOW.md) · [Browse the smaller starter](../scenes/paper-sun.blood)

## 一句创意描述之后

上面的中文是这次实验唯一的创意描述。编程助手拿到了现成的仓库、编译器、场景制作说明和验收要求，没看过之前做鹈鹕的对话。第一版里，标题断在单词中间，翼尖贴着屏幕边缘。助手看过截图后调了取景和羽片，重新构建并验收。

实验结束后，我把「展开翅膀」这样的动作名称和展开时的镜头交给每个场景自己定义。现在可以[打开蜂鸟](https://breezy.hellokaton.me/hummingbird/?lang=zh)，看两枚齿轮反向转动，也可以[写一个新点子](https://breezy.hellokaton.me/?remix=1&lang=zh)。网页负责拼好提示词，编程助手在你的项目目录里写代码、编译和看图。
