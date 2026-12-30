"""Optional headless smoke test for a local build or a deployed URL."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def check(url):
    problems = []
    with sync_playwright() as pw, TemporaryDirectory() as scratch:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or None,
            headless=True,
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--mute-audio"],
        )
        page = browser.new_page(
            viewport={"width": 1100, "height": 700},
            reduced_motion="reduce",
            locale="en-US",
            offline=url.startswith("file:"),
        )
        page.on("pageerror", lambda error: problems.append(str(error)))
        page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
        page.goto(url)
        stage = page.locator("#stage")
        expect(page.locator("html")).to_have_attribute("data-status", "ready")
        expect(stage).to_have_attribute("data-paused", "true")
        repo = page.locator("#tools #github")
        expect(repo).to_have_attribute("href", "https://github.com/hellokaton/breezy-bay")
        expect(repo).to_have_attribute("target", "_blank")
        expect(repo).to_have_attribute("rel", "noopener")
        expect(page.locator("#photo")).to_have_count(0)
        page.keyboard.press("e")
        expect(page.locator("#stage")).to_have_attribute("data-eco", "true")
        expect(page.locator("#bay")).to_have_attribute("width", "825")
        page.keyboard.press("e")
        expect(page.locator("#bay")).to_have_attribute("width", "1100")
        page.locator("#wire").click()
        expect(page.locator("#wire")).to_have_attribute("aria-pressed", "true")
        page.keyboard.press("w")
        expect(page.locator("#wire")).to_have_attribute("aria-pressed", "false")
        for scene, n in [("fuji", 1), ("planet", 2), ("bay", 0)]:
            page.locator(f"#{scene}-route").click()
            expect(stage).to_have_attribute("data-route", str(n))
        for n in [1, 2, 0]:
            page.keyboard.press("l")
            expect(stage).to_have_attribute("data-light", str(n))
        page.locator("#views").click()
        page.locator("#mode-3").click()
        expect(page.locator("#camera-name")).to_have_text("Pedals")
        page.keyboard.press("1")
        page.mouse.move(520, 320)
        page.mouse.down()
        page.mouse.move(615, 350, steps=3)
        page.mouse.up()
        expect(page.locator("#camera-name")).to_have_text("Orbit")
        page.mouse.dblclick(400, 330)
        expect(page.locator("#camera-name")).to_have_text("Follow")
        with page.expect_download() as event:
            page.keyboard.press("p")
        shot = Path(scratch) / "postcard.png"
        event.value.save_as(shot)
        assert shot.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" and shot.stat().st_size > 30000
        page.locator("#beat").click()
        expect(page.locator("#beat-text")).to_contain_text("BPM")
        page.locator("#bell").click()
        page.locator("#coast").click()
        expect(page.locator("#beat-text")).to_have_text("Coasting")
        page.locator("#language").click()
        expect(page.locator("html")).to_have_attribute("lang", "zh-Hans")
        expect(page.locator("#beat-text")).to_have_text("滑行中")
        expect(page.locator("#coast")).to_have_attribute("aria-pressed", "true")
        page.locator("#beat").click()
        page.locator("#pace").focus()
        page.keyboard.press("Home")
        expect(page.locator("#pace")).to_have_value("0")
        page.locator("#pause").click()
        expect(stage).to_have_attribute("data-paused", "true")
        page.locator("#remix-button").click()
        expect(page.locator("#idea")).to_be_visible()
        page.locator("#brief summary").click()
        expect(page.locator("#prompt")).to_contain_text("黄铜蜂鸟")
        idea = "张开萤火虫翅膀，露出一枚齿轮。 <glow>"
        page.locator("#idea").fill(idea)
        page.locator("#remix-lang").click()
        expect(page.locator("#prompt")).to_contain_text(idea)
        expect(page.locator("#prompt")).to_contain_text("SKILL.md")
        expect(page.locator("#subject")).to_have_text(idea)
        page.locator("#idea").fill("    ")
        expect(page.locator("#prompt")).to_contain_text("hummingbird")
        page.keyboard.press("Escape")
        expect(page.locator("#remix")).not_to_be_visible()
        for width, height in [(390, 844), (320, 640), (375, 812), (696, 460), (844, 390)]:
            page.set_viewport_size({"width": width, "height": height})
            dock = page.locator("#dock").bounding_box()
            routes = page.locator("#route").bounding_box()
            assert routes["y"] + routes["height"] <= dock["y"] or dock["x"]+dock["width"] <= routes["x"]
            for name in ("beat", "bell", "remix-button", "wire", "language", "github", "planet-route"):
                box = page.locator("#" + name).bounding_box()
                assert box and box["x"] >= 0 and box["y"] >= 0, (width, name, box)
                assert box["x"]+box["width"] <= width and box["y"]+box["height"] <= height
            bell = page.locator("#bell").bounding_box()
            assert bell["x"] + bell["width"] <= dock["x"] + dock["width"]
        page.goto(url+"?scene=orbit&sky=night&lang=zh")
        expect(stage).to_have_attribute("data-route", "2")
        expect(stage).to_have_attribute("data-light", "2")
        expect(page.locator("#camera-name")).to_have_text("跟拍")
        page.locator("#language").click()
        page.reload()
        expect(page.locator("html")).to_have_attribute("lang", "en")
        expect(stage).to_have_attribute("data-route", "2")
        expect(stage).to_have_attribute("data-light", "2")
        assert not problems, problems
        browser.close()
    print("Passed keyboard, orbit, audio, PNG, routes, language, prompt, Eco, layout and deep links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default=(ROOT / "dist/index.html").as_uri())
    check(parser.parse_args().url)
