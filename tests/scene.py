"""Exercise a standalone scene on desktop and phone layouts, entirely offline."""
import argparse
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check(slug, url, output):
    errors = []
    output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or None, headless=True,
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--mute-audio"])
        for w, h, language in [(1280, 720, "en-US"), (390, 844, "zh-CN")]:
            page = browser.new_page(viewport={"width": w, "height": h}, locale=language,
                                    reduced_motion="reduce", offline=url.startswith("file:"))
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            requests = []
            page.on("request", lambda req: requests.append(req.resource_type))
            page.goto(url)
            expect(page.locator("html")).to_have_attribute("data-status", "ready")
            expect(page.locator("#stage")).to_have_attribute("data-paused", "true")
            expect(page.locator("html")).to_have_attribute("lang", "zh-Hans" if w < 400 else "en")
            repo = page.locator("header #github")
            expect(repo).to_have_attribute("href", "https://github.com/hellokaton/breezy-bay")
            expect(repo).to_have_attribute("target", "_blank")
            expect(repo).to_have_attribute("rel", "noopener")
            expect(page.locator("#photo")).to_have_count(0)
            for key in ("expand", "wire", "github", "speed", "language"):
                box = page.locator("#" + key).bounding_box()
                assert box and box["x"] >= 0 and box["x"] + box["width"] <= w
                assert box["y"] >= 0 and box["y"] + box["height"] <= h

            def snap(suffix):
                page.wait_for_timeout(300)
                path = output / f"{slug}-{w}-{suffix}.png"
                return page.screenshot(path=str(path), animations="disabled")

            base = snap("model")
            page.locator("#expand").click()
            expect(page.locator("#expand")).to_have_attribute("aria-pressed", "true")
            parts = snap("parts")
            page.keyboard.press("w")
            expect(page.locator("#wire")).to_have_attribute("aria-pressed", "true")
            wire = snap("wire")
            assert len({base, parts, wire}) == 3
            page.keyboard.press("w")
            page.keyboard.press("x")
            page.mouse.move(w / 2, h / 2)
            page.mouse.down()
            page.mouse.move(w / 2 + 83, h / 2 + 24, steps=3)
            page.mouse.up()
            assert snap("orbit") != base
            page.keyboard.press("r")
            page.locator("#dusk").click()
            expect(page.locator("#dusk")).to_have_attribute("aria-pressed", "true")
            snap("sunset")
            page.locator("#language").click()
            expect(page.locator("html")).to_have_attribute("lang", "en" if w < 400 else "zh-Hans")
            with page.expect_download() as image:
                page.keyboard.press("p")
            assert image.value.path().read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
            page.locator("#speed").press("End")
            expect(page.locator("#value")).to_have_text("200%")
            expect(page.locator("#stage")).to_have_attribute("data-paused", "false")
            a = page.locator("canvas").screenshot()
            page.wait_for_timeout(430)
            assert page.locator("canvas").screenshot() != a, "Animation did not advance"
            page.locator("#pause").click()
            expect(page.locator("#stage")).to_have_attribute("data-paused", "true")
            assert requests == ["document"], requests
            assert not errors, errors
            page.close()
        browser.close()
    print(f"{slug} passed model, motion, parts, wireframe, camera, PNG and language checks")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("slug", type=str)
    cli.add_argument("--url", help="Optional URL of the published scene")
    cli.add_argument("--screens", type=Path, help="Keep PNG captures in this directory")
    args = cli.parse_args()
    if not re.fullmatch("[a-z][a-z0-9-]{0,47}", args.slug):
        cli.error("Invalid scene name")
    with TemporaryDirectory() as tmp:
        check(args.slug, args.url or (ROOT / f"dist/{args.slug}/index.html").as_uri(),
              args.screens or Path(tmp))
