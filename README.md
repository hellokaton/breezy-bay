<div align="center">
  <h1>Breezy Bay</h1>
  <p>Model in Blood. Animate in Blood. Share one HTML file.</p>
  <p>
    <a href="https://breezy.hellokaton.me/?scene=fuji"><strong>Ride Mount Fuji</strong></a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/breezy-bay.mp4">Watch the 15s film</a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/?remix=1"><strong>Make a scene</strong></a> &nbsp;·&nbsp;
    <a href="https://breezy.hellokaton.me/breezy-bay.zip">Download the offline ZIP</a> &nbsp;·&nbsp;
    <a href="docs/PERFORMANCE.md">Benchmarks</a> &nbsp;·&nbsp;
    <a href="README.zh-CN.md">中文</a>
  </p>
  <a href="https://breezy.hellokaton.me/breezy-bay.mp4"><img src="docs/ride.webp" width="100%" alt="Play the 1080p film. A pelican rides from Mount Fuji into space."></a>
</div>

I wanted to know if I could build a scene like this without Three.js or Blender. The bike, the bird, the coast and even the sound of the freewheel come from code. The whole ride fits in **one 248 KB HTML file**. A single 1280 × 720 PNG from its camera took 1.44 MB in [the same test](docs/PERFORMANCE.md).

Click **Play beat** and drag the speed up to 30 km/h. Press `C` to coast. The drums drop out and you can hear the freewheel. Press `B` and the pelican answers the bell.

<p align="center">
  <a href="https://breezy.hellokaton.me/?scene=fuji"><img src="docs/fuji.jpg" width="32.6%" alt="Ride under the cherry blossoms at Mount Fuji"></a>
  <a href="https://breezy.hellokaton.me/?sky=night"><img src="docs/midnight.jpg" width="32.6%" alt="Ride past the lighthouse at night"></a>
  <a href="https://breezy.hellokaton.me/?scene=orbit"><img src="docs/orbit.jpg" width="32.6%" alt="Ride around a tiny planet"></a>
</p>

## From a sentence to a 3D model

I gave a coding agent the project and a new brief. *A brass hummingbird. Let me open its wings and see the gears turning.* It built [Brasswing](https://breezy.hellokaton.me/hummingbird/), checked the first render and adjusted the wings for a phone screen. [See the first and final frames](docs/BRASSWING.md).

| [Brasswing](https://breezy.hellokaton.me/hummingbird/?parts=1) | [Air Mail](https://breezy.hellokaton.me/air-mail/) | [Paper Sun](https://breezy.hellokaton.me/paper-sun/) |
| :---: | :---: | :---: |
| [![Open the brass wings to see the gears](docs/hummingbird.jpg)](https://breezy.hellokaton.me/hummingbird/?parts=1) | [![Separate the wings and propeller](docs/air-mail.jpg)](https://breezy.hellokaton.me/air-mail/?parts=1) | [![Spread twelve rotating rays](docs/paper-sun.jpg)](https://breezy.hellokaton.me/paper-sun/) |
| [Wing hinges](scenes/hummingbird.blood) | [Exploded view](scenes/air-mail.blood) | [Starter source](scenes/paper-sun.blood) |

**With a coding agent** · [Write your brief](https://breezy.hellokaton.me/?remix=1) and copy the prompt into an agent with terminal access. The [scene skill](.agents/skills/blood-scene/SKILL.md) explains how to model it, animate it and check the result. I built the ride over many iterations. The next model starts with that work already done.

**By hand** · After [setup](#build-locally), start with a working scene. Replace the shapes in `sculpt()`, move them in `pose()` and frame the result in `lens()`.

```sh
python tools/build.py --new alarm-clock
# Edit scenes/alarm-clock.blood
python tools/build.py --scene alarm-clock --check
```

Open `dist/alarm-clock/index.html` offline or send the file to a friend. [Follow the full workflow](docs/WORKFLOW.md) or [change the pelican’s route](docs/REMIX.md).

## Under the hood

| What you see | How it works |
| --- | --- |
| [Pedals](src/ride.blood) | Two circles locate each knee. Slow to zero and watch one foot leave the pedal. |
| [Tiny Planet](src/planet.blood) | The road bends under the bike. Both tyres stay tangent as its radius changes. |
| [Wireframe](src/graphics.blood) | The line pass uses the same triangle indices as the color pass. |
| [Speed and sound](src/sound.blood) | Blood synthesizes twelve sounds. The audio clock schedules them from the actual wheel speed. |

[Blood](https://github.com/anomalyco/blood) compiles to WebAssembly. GLSL runs on WebGL 2. The build uses PScript to generate a JavaScript adapter from [typed imports](src/browser.blood) and a [Python host](tools/window.py). JavaScript must be enabled. The source tree has no handwritten JavaScript or TypeScript files.

The ride makes one document request. It downloads no models, audio or textures. [Eco mode](https://breezy.hellokaton.me/?quality=eco) draws at up to 30 fps with 75% of the usual width and height. [Compare CPU use, graphics time and memory](docs/PERFORMANCE.md).

## Build locally

The [Blood package](package.blood) lives at the repository root. Run `blood check` and `blood test --release` there to test the [ride](src/main.blood) without a browser. The web build bundles the shaders and compiles each scene into its own page.

Install [Blood 0.0.27](https://github.com/anomalyco/blood/releases/tag/v0.0.27), Python 3.10+ and LLVM. On Ubuntu 24.04 the build uses `clang-18` and `lld-18`. Put `blood` and `wasm-ld` on your path or set `BLOOD_WASM_LD` to the linker.

```sh
git clone https://github.com/hellokaton/breezy-bay.git
cd breezy-bay
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py --all --check
```

Open `dist/index.html` directly in a browser with WebGL 2, WebAssembly and gzip stream support. The other scenes appear in their own directories under `dist/`. Use `python tools/build.py --check` to build just the ride.

### Browser checks

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py
python tests/scene.py air-mail --screens .cache/air-mail
```

### Ride controls

Drag to orbit, scroll or pinch to zoom, and double-click to reset. The ride starts paused when the device requests reduced motion.

| Action | Shortcut |
| --- | --- |
| Pause, change speed, coast | `Space` · `←` `→` · `C` |
| Beat, bell, save PNG | `S` · `B` · `P` |
| Light, wireframe, next route | `L` · `W` · `R` |
| Cameras, Tiny Planet, guided tour | `1`–`6` · `O` · `T` |
| Eco mode, fullscreen, prompt editor | `E` · `F` · `M` |

[Publish your fork on GitHub Pages](docs/WORKFLOW.md#publish)

## Credits

Made by [Katon](https://hellokaton.me/). The cycling pelican idea came from [this write-up on Juejin](https://juejin.cn/post/7719481863739932710). The models, animation and audio in this repository are original.

[MIT](LICENSE) covers the project. Bay Display is a renamed subset of [Lobster](site/fonts/lobster.txt). It and [Nunito](site/fonts/nunito.txt) use the SIL Open Font License. [PScript](tools/PSCRIPT-LICENSE.txt) uses the BSD 2-Clause license.
