# Change the pelican’s route

[Build a different 3D subject](WORKFLOW.md) · [Try the ride](https://breezy.hellokaton.me/) · [中文](#最小改编路径)

[![Half wireframe, half shaded in the running renderer](../site/social.jpg)](https://breezy.hellokaton.me/?wire=1)

The easiest way to make a new ride is to keep the bike. Replace the scenery you see when you tap the mountain icon. The bay and the planet give you two working references while you build.

## A prompt to paste into a coding agent

Open a fork of the repository. Replace the bracketed place with a place you know. If it has a visual detail that only a local would notice, add that too.

```text
Take the pelican to [a place you know] in this checkout of Breezy Bay.

Replace the Fuji stop. Make the place recognizable without a text label.
Pick a distant silhouette, a small detail by the road and something that
moves in the wind. Keep the pelican's face, red scarf and both wheels clear.

Start with src/fuji.blood. Reuse the camera, bicycle, foot motion, wireframe
and sound clock. Build the new geometry in Blood and use the existing GLSL
pipeline. No external models, texture downloads or new rendering libraries.

Update the destination button, photo name and scene link. Keep the original
bay and planet playable. Give the new stop a sound that follows the pedals.

Run python tools/build.py --check. Inspect real browser frames at 1280x720
and 390x844. Show the daylight and night views, a moving wireframe and a
stopped bike. Fix any clipped subjects, floating parts or broken controls.
Leave a runnable dist/index.html and describe what you changed.
```

This is a remix prompt for the current codebase. The original project grew through a number of iterations. You can see why in the first frame below.

## What the first render got wrong

![Early browser render with a scarf on the ground, polygonal wheels and a nearly invisible sail](first-frame.jpg)

- **The scarf fell off.** Its vertices were already local to the knot. Subtracting the knot position again moved it to the ground. The anchor test now checks the first point in that local frame.
- **The tyres had corners.** The torus divided the circumference into 16 steps and the tube into 80. Swapping those counts made the wheel round without adding triangles.
- **The sail almost disappeared.** Its cross-sections described a skinny vertical column. The current version samples a triangular surface with a small billow.
- **The petals drew a line across the road.** Individual vertices wrapped at the edge of the scene. Each petal now shares one moving centre in [the vertex shader](../shaders/vertex.glsl).

The first two regressions have tests in [world_tests.blood](../src/world_tests.blood). The sail still needs eyes on it. A valid mesh can be a terrible sail.

## Where to work

| Part | Start here |
| --- | --- |
| Construct the new landmark once | [fuji_assets and the mesh builders](../src/fuji.blood) |
| Position it for the current camera | [fuji_scene](../src/fuji.blood) |
| Choose daylight, sunset and midnight colours | [sky.frag](../shaders/sky.frag) and [model.frag](../shaders/model.frag) |
| Shape a different instrument | [voice_wave and score](../src/sound.blood) |
| Rename the route and its URL | [controls.blood](../src/controls.blood), [main.blood](../src/main.blood) and [index.html](../site/index.html) |

Coordinates are in metres. Positive X points forward, positive Y points up and the rider sits near the origin. The camera starts on the positive Z side. The ocean is at Y = −0.91. Use `upload(mesh, true)` for silhouettes that should show their edges in wireframe.

If you start with a blank directory, try splitting the job in two. Get a bike moving with its feet attached before generating a world around it.

## A starting brief for a blank project

```text
Make one interactive, full-screen 3D postcard of a white pelican in a red
scarf pedaling a red touring bicycle. The bike travels right along the sea.
Build original models in Blood, compile to WebAssembly and draw with WebGL 2.
Keep application logic in Blood. Generate the small browser adapter and use
GLSL for shading. No Three.js or imported model files.

Start with two round wheels, a rigid frame and a crank. Let the wheel angle
follow distance, solve each knee from its pedal and put one foot down when
the bike stops. Show a profile frame and a close-up of the pedals first.
Then add the coast, a lamp, a boat, the sound of coasting and a real
wireframe switch. Deliver a standalone HTML file. Render it in a real
browser, compare desktop and phone, and fix the biggest visible error.
```

That brief describes the workflow. It does not promise an identical ride from a single generation.

## 最小改编路径

Fork 仓库，打开编程助手，选一个自己熟悉的地方。先想清楚远处能认出什么、近处能看见什么、风吹过来什么会动。把这三个细节交给助手，先改 [富士山这一站](../src/fuji.blood)。

让它运行 `python tools/build.py --check`，再把桌面和手机画面并排看。第一版围巾和轮胎的问题都出现在已经能跑通的程序里。验收时我会再看一遍车速归零、切线框和拖动镜头之后的画面。
