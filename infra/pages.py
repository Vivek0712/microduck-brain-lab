"""Publish the page on GitHub Pages, for when the main address is down.   python infra/pages.py [--push]

Builds a copy of site/ that works from a subfolder and puts it on the gh-pages branch. site/ itself is not changed."""
import pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "infra/build-pages"; REPO = "Vivek0712/microduck-brain-lab"
NEW = {"https://microduck.sparrowdecider.com": "https://vivek0712.github.io/microduck-move-lab", "https://brain.sparrowdecider.com": "https://vivek0712.github.io/microduck-brain-lab", "https://sparrowdecider.com": "https://github.com/sparrow-decider"}
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(ROOT / "site", OUT, ignore=shutil.ignore_patterns(".DS_Store")); (OUT / ".nojekyll").touch()


def change(name, *pairs):
    f = OUT / name; s = f.read_text()
    for a, b in pairs:
        if s.count(a) != 1: raise SystemExit(f"{name}: expected once, found {s.count(a)} times: {a[:70]}")
        s = s.replace(a, b)
    f.write_text(s)


EXTRA = {}
for f in [*OUT.glob("*.html"), *OUT.glob("*/index.html"), *OUT.glob("*.js"), *OUT.glob("*.css")]:
    up = "../" * (len(f.relative_to(OUT).parts) - 1); s = f.read_text()
    for a, b in NEW.items(): s = s.replace(a, b)
    if f.suffix == ".html": s = re.sub(r'(href|src|poster)="/(?!/)', lambda m: f'{m[1]}="{up or "./"}', s)
    if f.suffix == ".css": s = s.replace("url(/", "url(")
    if f.suffix == ".js": s = re.sub(r"(['`])/(data|vendor|media)/", r"\1\2/", s)
    f.write_text(s)
for name, pairs in EXTRA.items(): change(name, *pairs)
print("built", OUT)
if "--push" in sys.argv:
    git = lambda *a: subprocess.run(["git", *a], cwd=OUT, check=True)
    git("init", "-q", "-b", "gh-pages"); git("add", "-A"); git("commit", "-qm", "The page, for GitHub Pages"); git("push", "-qf", f"https://github.com/{REPO}.git", "gh-pages"); shutil.rmtree(OUT / ".git"); print("pushed to gh-pages")
