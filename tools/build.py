"""Build the standalone page and GitHub Pages directory. No network during build."""
from base64 import b64encode
from pathlib import Path
import argparse
import gzip
import html as markup
import json
import re
import shutil
import subprocess
import tempfile
import zipfile

from bridge import generate

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
OUT = ROOT / "dist"
STUDIO = ROOT / "studio"
SCENES = ROOT / "scenes"
SHARED = ("browser", "director", "geom", "geom_tests", "graphics",
          "space", "timing", "ui")


def scene_name(slug):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", slug):
        raise argparse.ArgumentTypeError("Use a lowercase name such as paper-crane")
    return slug


def scaffold(slug):
    target = SCENES / f"{slug}.blood"
    if target.exists():
        raise SystemExit(f"{target.name} already exists. Use --scene {slug} to build it.")
    sample = (SCENES / "paper-sun.blood").read_text()
    with target.open("x") as out:
        out.write(sample.replace("Paper Sun", slug.replace("-", " ").title(), 1))
    print(f"Created scenes/{target.name}. Edit sculpt(), pose(), lens() and action_title().")


def shader(name, scene):
    path = ROOT / "shaders" / name
    if scene and name == "sky.frag":
        custom = SCENES / f"{scene}.frag"
        path = custom if custom.is_file() else STUDIO / name
    text = path.read_text()
    return re.sub(r'^#include "(\w+\.glsl)"$', lambda m: shader(m[1], scene), text, flags=re.M)


def stages(scene):
    parts = ["namespace breezy", "fn scene_shaders() -> Shaders {", "    Shaders {"]
    for program in ("sky", "model", "shadow"):
        for stage in ("vert", "frag"):
            body = shader(f"{program}.{stage}", scene)
            parts.append(f"        {program}_{stage}: {json.dumps(body)}")
    parts.extend(["    }", "}"])
    return "\n".join(parts) + "\n"


def encode(data):
    return b64encode(data).decode("ascii")


def compile_scene(check, scene):
    with tempfile.TemporaryDirectory(prefix="breezy-") as tmp:
        work = Path(tmp)
        src = work / "src"
        src.mkdir()
        sources = list((ROOT / "src").glob("*.blood"))
        if scene:
            sources = [p for p in sources if p.stem in SHARED]
            sources.append(STUDIO / "player.blood")
            shutil.copyfile(SCENES / f"{scene}.blood", src / "artwork.blood")
        sources.append(ROOT / "tools/entry.blood")
        for source in sources:
            shutil.copyfile(source, src / source.name)
        (src / "stage.blood").write_text(stages(scene))
        manifest = work / "package.blood"
        package = (ROOT / "package.blood").read_text()
        if check:
            manifest.write_text(package)
            subprocess.run(["blood", "check", "--all-errors"], check=True, cwd=work)
            subprocess.run(["blood", "test", "--release"], check=True, cwd=work)
        # The browser supplies the imports. Only wasm-ld accepts this flag.
        manifest.write_text(package.replace(
            "ffi: Ffi {", 'ffi: Ffi {\n        common: Link { ld_flags: ["--allow-undefined"] }', 1))
        wasm = work / "bay.wasm"
        subprocess.run(["blood", "build", "--target", "wasm32-unknown-unknown", "--emit",
                        "cdylib", "--release", "-o", str(wasm)], check=True, cwd=work)
        return wasm.read_bytes()


def build(check=False, scene=None):
    page = STUDIO if scene else SITE
    output = OUT / scene if scene else OUT
    html = (page / "index.html").read_text()
    css = (page / ("studio.css" if scene else "bay.css")).read_text()
    if scene:
        source = SCENES / f"{scene}.blood"
        if not source.is_file():
            raise SystemExit(f"Missing scenes/{scene}.blood. Start with --new {scene}.")
        first = source.read_text().splitlines()[0]
        title = first.removeprefix("// ").strip()
        if not first.startswith("// ") or not title or len(title) > 60:
            raise SystemExit("Start the scene with a short title, like // Air Mail")
        html = html.replace("{{TITLE}}", markup.escape(title))
    wasm = compile_scene(check, scene)
    for font in ("bay-display", "nunito"):
        data = encode((SITE / f"fonts/{font}.woff2").read_bytes())
        css = css.replace(f"fonts/{font}.woff2", "data:font/woff2;base64," + data)
    host = generate()
    assert "</script" not in host
    # PScript emits one-line string literals. Keep line breaks for diagnostics.
    if "`" not in host and "\\\n" not in host:
        host = "\n".join(line.lstrip() for line in host.splitlines())
    notices = "\n".join(p.read_text() for p in [
        ROOT / "LICENSE", ROOT / "tools/PSCRIPT-LICENSE.txt",
        SITE / "fonts/lobster.txt", SITE / "fonts/nunito.txt"
    ])
    html = html.replace("</body>", '<script type="text/plain" id="licenses">\n' + notices + '</script>\n</body>')
    assets = {
        "GITHUB": (SITE / "github.html").read_text().strip(),
        "CSS": css,
        "WASM": encode(gzip.compress(wasm, compresslevel=9, mtime=0)),
        "HOST": host,
    }
    for name, data in assets.items():
        token = "{{" + name + "}}"
        assert html.count(token) == 1, name
        html = html.replace(token, data)
    output.mkdir(exist_ok=True, parents=True)
    result = output / "index.html"
    result.write_text(html)
    if not scene:
        (OUT / ".nojekyll").touch(exist_ok=True)
        for name in ("social.jpg", "robots.txt"):
            shutil.copyfile(SITE / name, OUT / name)
    print(f"{len(wasm):,} bytes of Wasm · {len(html.encode()):,} bytes in {result.relative_to(ROOT)}")


def pack(scenes):
    # Only include files from this build, never stale pages or a local workspace.
    files = {"Breezy-Bay.html": OUT / "index.html"}
    for scene in scenes:
        files[f"scenes/{scene}.html"] = OUT / scene / "index.html"
    with zipfile.ZipFile(OUT / "breezy-bay.zip", "w") as archive:
        for name, source in files.items():
            info = zipfile.ZipInfo(name)
            archive.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="typecheck and run Blood tests")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scene", type=scene_name, help="build one file from scenes/")
    mode.add_argument("--new", type=scene_name, help="create a scene and build its first frame")
    mode.add_argument("--all", action="store_true", help="build the ride, every scene and an offline ZIP")
    args = parser.parse_args()
    if args.new:
        scaffold(args.new)
    build(args.check, args.new or args.scene)
    if args.all:
        scenes = [scene_name(p.stem) for p in sorted(SCENES.glob("*.blood"))]
        for scene in scenes:
            build(args.check, scene)
        pack(scenes)
        shutil.copyfile(SITE / "breezy-bay.mp4", OUT / "breezy-bay.mp4")
