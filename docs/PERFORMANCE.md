# What does the ride cost?

[Open the ride](https://breezy.hellokaton.me/) · [Try Eco](https://breezy.hellokaton.me/?quality=eco) · [720p data](bench-720.json) · [1080p data](bench-1080.json) · [中文](#实测摘要)

**The ride is smaller than one of its photos.** I opened the standalone file offline, paused at the bay and pressed `P` to save a 1280 × 720 PNG. The PNG was 1,442,734 bytes. The playable file was 248,220 bytes, including all three routes, the audio synthesizer, fonts and browser adapter. That particular photo took **5.81×** as many bytes as the page. A different camera angle, resolution, browser or encoder can change the result.

| File | Bytes | What was measured |
| --- | ---: | --- |
| Standalone ride | 248,220 | The complete HTML file on disk, about 248 KB |
| Compressed ride | 155,269 | Local gzip level 9 for reference. Servers can use different compression. |
| Saved PNG | 1,442,734 | The same size on all three paused runs, about 1.44 MB |

KB and MB are decimal. The [file and photo measurements](bench-export.json) use the current build. The runtime tables below describe an earlier 249,979-byte build, before the toolbar and package layout changed. Each report includes the hash of the page it tested.

## Runtime on one laptop-class integrated GPU

On this machine, pressing **E** at 720p cut CPU use by **54%** and graphics-engine time by **54%**. Eco renders at up to 30 frames per second and 75% of the usual width and height. At a 1280 × 720 viewport, the scene is drawn at 960 × 540. The controls stay at the original resolution.

### 1280 × 720 viewport

| Mode | Draws/s | p95 interval | CPU cores | Graphics ms/s | Browser PSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bay | 60 | 16.85 ms | 0.593 | 268.4 | 386.8 MiB |
| Bay with sound | 60 | 17.16 ms | 0.617 | 268.3 | 426.1 MiB |
| [Fuji](https://breezy.hellokaton.me/?scene=fuji) | 60 | 17.10 ms | 0.559 | 298.0 | 388.7 MiB |
| [Tiny Planet](https://breezy.hellokaton.me/?scene=orbit) | 60 | 16.88 ms | 0.578 | 211.9 | 388.5 MiB |
| [Wireframe](https://breezy.hellokaton.me/?wire=1) | 60 | 17.54 ms | 0.540 | 362.5 | 389.0 MiB |
| Eco | 30 | 33.74 ms | 0.275 | 122.7 | 377.6 MiB |
| Paused on load | 0 | — | 0.001 | 0.0 | 377.7 MiB |

Wireframe used **35% more graphics time** than the shaded bay. The renderer draws the geometry and a separate line pass. Turning on the beat raised median browser memory by 39.3 MiB. Pausing stopped all animation callbacks after the initial frame, but the browser kept its scene in memory.

### 1920 × 1080 viewport

| Mode | Draws/s | p95 interval | CPU cores | Graphics ms/s | Browser PSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bay | 60 | 17.42 ms | 0.981 | 414.7 | 424.8 MiB |
| Bay with sound | 60 | 16.91 ms | 0.973 | 413.4 | 448.1 MiB |
| Eco at 1440 × 810 | 30 | 33.96 ms | 0.445 | 179.4 | 398.2 MiB |

## How to read the numbers

Measured on 30 December 2026, with an AMD Ryzen AI 9 HX 470, Radeon 890M integrated graphics, Ubuntu 24.04.5, RADV 25.2.8 and headless Chromium 159.0.8154.6 using ANGLE Vulkan. Blood 0.0.27 compiled the release build. The raw reports include the HTML hash and renderer string.

Each cell is the median of three runs at device scale factor 1. Each run used a fresh browser, opened the local file offline, warmed up for three seconds and traced eight seconds. The middle round ran in reverse order. Every run requested just one document. The sound case enabled the Web Audio graph with the browser's speaker output muted.

- **Draws/s** counts the application's completed draw submissions via the `bay.draw` trace marker enabled by `?bench=1`. A browser can still request 60 callbacks per second while Eco draws 30 times. These numbers describe submitted frames. They cannot measure what a physical display showed.
- **p95 interval** is the 95th percentile of the time between consecutive submissions. It includes the frame cap.
- **CPU cores** is CPU seconds across the dedicated Chromium processes divided by elapsed seconds. A value of 1.0 represents one logical core continuously busy.
- **Graphics ms/s** comes from Linux DRM `drm-engine-gfx` counters for Chromium's GPU process, deduplicated by client ID. It measures engine time. It cannot tell you watts, battery life or total GPU utilization.
- **Browser PSS** sums the proportional resident memory of Chromium processes after warmup, just before tracing. The median blank browser used 321.5 MiB at 720p and 328.1 MiB at 1080p. The median *paired* increase from each blank browser to the silent bay was 64.7 MiB and 94.0 MiB respectively. These figures include browser overhead and do not isolate the Wasm heap or video memory.

This is a comparison of settings within the same application. We did not rebuild the scene in Three.js or measure a physical phone. Tracing, hardware, graphics drivers and display settings all affect results.

## Reproduce

[Build the ride and install Playwright](../README.md#browser-checks), then run the [benchmark](../tests/benchmark.py). The following commands use hardware Vulkan on Linux. Draw rates in the tables are rounded to the nearest whole frame.

```sh
python tests/benchmark.py --vulkan --cases paused --warmup 1 --seconds 1 --out .cache/export.json
python tests/benchmark.py --vulkan --out .cache/720.json
python tests/benchmark.py --vulkan --width 1920 --height 1080 \
  --cases bay eco music --out .cache/1080.json
```

Set `CHROMIUM_PATH` to use a particular Chromium executable. Omit `--vulkan` to use the default backend and check the renderer string before comparing results. Missing Linux memory or GPU counters appear as `null`. Software rendering has a very different cost.

## 实测摘要

这份离线网页有 248,220 字节。把画面停在海湾，按 `P` 导出一张 1280 × 720 的 PNG，得到 1,442,734 字节，是网页的 5.81 倍。图片大小会随取景、分辨率和浏览器变化。

这次调整包结构后，我重新测了[文件大小和图片导出](bench-export.json)。下方的运行数据来自之前的 249,979 字节版本，当时还没更换工具栏和调整包结构。每份报告都记录了测试页面的文件哈希。

在这台搭载 Radeon 890M 核显的机器上，720p 海湾每秒提交约 60 帧。按 `E` 后，画面按 960 × 540 渲染，最高 30 帧。CPU 从 0.593 核降到 0.275 核，图形引擎每秒忙碌时间从 268.4 毫秒降到 122.7 毫秒。开启节拍后，整组浏览器进程的内存中位数从 386.8 MiB 增至 426.1 MiB。暂停后不再请求动画帧，场景仍留在内存里。

表中每项取三轮测试的中位数，每轮预热 3 秒、采样 8 秒。这里只比较本项目的不同设置，未测耗电量、实体手机或同场景的 Three.js 实现。
