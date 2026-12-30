"""Offline benchmark for an isolated Chromium instance. No remote requests or JS injection."""
import argparse
import base64
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
from statistics import median
import time

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    # query, sound, paused
    "bay": ("", False, False),
    "music": ("", True, False),
    "fuji": ("scene=fuji", False, False),
    "orbit": ("scene=orbit", False, False),
    "wire": ("wire=1", False, False),
    "eco": ("quality=eco", False, False),
    "paused": ("", False, True),
}
VULKAN = ["--enable-gpu", "--use-gl=angle", "--use-angle=vulkan",
          "--enable-features=Vulkan", "--disable-vulkan-surface"]


def counters(session):
    """Only the child browser's own processes. Optional Linux AMD accounting."""
    processes = session.send("SystemInfo.getProcessInfo")["processInfo"]
    cpu = {p["id"]: p["cpuTime"] for p in processes}
    engine = {}
    for proc in processes:
        if proc["type"] != "GPU":
            continue
        for fd in (Path("/proc") / str(proc["id"]) / "fdinfo").glob("*"):
            try:
                info = fd.read_text()
            except OSError:
                continue
            client = re.search(r"drm-client-id:\s+(\d+)", info)
            gfx = re.search(r"drm-engine-gfx:\s+(\d+) ns", info)
            if client and gfx:
                engine[(proc["id"], client[1])] = int(gfx[1])
    return time.monotonic(), cpu, engine


def memory(session):
    """PSS of all processes reported by this browser, excluding other applications."""
    total = 0
    for proc in session.send("SystemInfo.getProcessInfo")["processInfo"]:
        try:
            info = (Path("/proc") / str(proc["id"]) / "smaps_rollup").read_text()
        except OSError:
            return None
        match = re.search(r"^Pss:\s+(\d+) kB", info, re.M)
        if not match:
            return None
        total += int(match[1])
    return round(total / 1024, 1)


def delta(a, b):
    return sum(max(0, b[k] - a[k]) for k in a.keys() & b.keys())


def trace(session, page, seconds):
    completed = []
    session.on("Tracing.tracingComplete", completed.append)
    session.send("Tracing.start", {"categories": "-*,devtools.timeline,blink.user_timing",
                                   "transferMode": "ReturnAsStream"})
    t0, c0, gpu0 = counters(session)
    page.wait_for_timeout(seconds * 1000)
    t1, c1, gpu1 = counters(session)
    session.send("Tracing.end")
    deadline = time.monotonic() + 15
    while not completed:
        if time.monotonic() > deadline:
            raise TimeoutError("No Chromium trace received")
        page.wait_for_timeout(30)
    handle = completed[0]["stream"]
    blocks = []
    while True:
        item = session.send("IO.read", {"handle": handle})
        blocks.append(base64.b64decode(item["data"]) if item.get("base64Encoded")
                      else item["data"].encode())
        if item.get("eof"):
            break
    session.send("IO.close", {"handle": handle})
    events = json.loads(b"".join(blocks))["traceEvents"]
    submits = [e["ts"] for e in events if e["name"] == "bay.draw"]
    callbacks = [e["ts"] for e in events if e["name"] == "FireAnimationFrame" and e["ph"] == "X"]
    presents = [e["ts"] for e in events if e["name"] == "AnimationFrame::Presentation"]
    stamps = sorted(submits)
    gaps = sorted((b - a) / 1000 for a, b in zip(stamps, stamps[1:]))
    dt = t1 - t0
    return {
        "time_s": round(dt, 3),
        "draws": len(stamps), "callbacks": len(callbacks),
        "fps": round((len(stamps)-1) * 1e6 / (stamps[-1] - stamps[0]), 2) if gaps else 0,
        "p95_interval_ms": round(gaps[math.ceil(.95 * len(gaps))-1], 2) if gaps else None,
        "presentation_events": len(presents),
        "cpu_cores": round(delta(c0, c1) / dt, 3),
        "gfx_ms_per_s": round(delta(gpu0, gpu1) / 1e6 / dt, 1) if gpu0.keys() & gpu1.keys() else None,
    }


def run(pw, url, case, args):
    query, sound, paused = CASES[case]
    options = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.getenv("CHROMIUM_PATH") else {"channel": "chromium"}
    browser = pw.chromium.launch(**options, headless=True, args=[
        "--mute-audio", "--disable-background-networking", *(VULKAN if args.vulkan else [])])
    try:
        page = browser.new_page(viewport={"width": args.width, "height": args.height},
                                offline=True, locale="en-US", device_scale_factor=args.dpr,
                                reduced_motion="reduce" if paused else "no-preference")
        session = browser.new_browser_cdp_session()
        renderer = session.send("SystemInfo.getInfo")["gpu"]["auxAttributes"].get("glRenderer")
        if args.vulkan and (not renderer or any(token in renderer.lower()
                                             for token in ("swiftshader", "llvmpipe", "lavapipe"))):
            raise RuntimeError("Software renderer detected. Hardware result unavailable.")
        page.wait_for_timeout(400)
        blank = memory(session)
        errors, requests = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.resource_type))
        page.goto(url + "?bench=1" + ("&" + query if query else ""))
        expect(page.locator("html")).to_have_attribute("data-status", "ready")
        if sound:
            page.locator("#beat").click()
            expect(page.locator("#beat-text")).to_contain_text("BPM")
        if case == "eco":
            expect(page.locator("#stage")).to_have_attribute("data-eco", "true")
        page.wait_for_timeout(args.warmup * 1000)
        canvas = page.locator("#bay")
        resolution = [int(canvas.get_attribute(prop)) for prop in ("width", "height")]
        pss = memory(session)
        result = trace(session, page, args.seconds)
        assert not errors, errors
        assert requests == ["document"], requests
        assert (result["draws"] == 0) == paused, result
        if paused:
            assert result["callbacks"] == 0, "Paused page is still requesting frames"
        result.update(case=case, canvas=resolution, pss_mib=pss, blank_mib=blank, requests=len(requests))
        if paused:
            with page.expect_download() as photo:
                page.keyboard.press("p")
            result["png_bytes"] = photo.value.path().stat().st_size
        return browser.version, renderer, result
    finally:
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page", type=Path, default=ROOT / "dist/index.html")
    parser.add_argument("--vulkan", action="store_true", help="Linux Chromium with hardware Vulkan")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--dpr", type=float, default=1)
    parser.add_argument("--warmup", type=float, default=3)
    parser.add_argument("--seconds", type=float, default=8)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if min(args.width, args.height, args.dpr, args.seconds, args.rounds) <= 0 or args.warmup < 0:
        parser.error("Use positive dimensions, duration, device scale and rounds")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
    data = args.page.read_bytes()
    report = dict(system=platform.system(), viewport=[args.width, args.height],
                  dpr=args.dpr, seconds=args.seconds, warmup=args.warmup,
                  html_bytes=len(data), gzip_bytes=len(gzip.compress(data, compresslevel=9, mtime=0)),
                  sha256=hashlib.sha256(data).hexdigest(), runs=[])
    with sync_playwright() as pw:
        for k in range(args.rounds):
            # Alternate order to reduce warm-cache and thermal bias.
            for case in (args.cases if k % 2 == 0 else reversed(args.cases)):
                version, renderer, sample = run(pw, args.page.resolve().as_uri(), case, args)
                if report["runs"]:
                    assert (version, renderer) == (report["chromium"], report["renderer"])
                else:
                    print(version, renderer, flush=True)
                    report.update(chromium=version, renderer=renderer)
                sample["round"] = k + 1
                report["runs"].append(sample)
                print(json.dumps(sample), flush=True)
                if args.out:
                    args.out.write_text(json.dumps(report, indent=2) + "\n")
    for case in args.cases:
        samples = [r for r in report["runs"] if r["case"] == case]
        print(case, {key: median(r[key] for r in samples) for key in
              ("fps", "p95_interval_ms", "cpu_cores", "gfx_ms_per_s", "pss_mib", "png_bytes")
              if all(r.get(key) is not None for r in samples)})


if __name__ == "__main__":
    main()
