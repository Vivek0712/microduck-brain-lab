"""Draw the README pictures from the result files and the recordings.   python lab/pictures.py"""
import base64, io, json
import world as W
from PIL import Image, ImageDraw, ImageFont

INK, TEXT, PAPER = "#17223F", "#3A4566", "#FFFFFF"; IMG, D = W.HOME / "docs/img", W.HOME / "docs/results"


def font(n, bold=True):
    f = ImageFont.truetype(str(W.HOME / f"site/fonts/{'Gabarito' if bold else 'AtkinsonHyperlegible-next'}.woff2"), n); f.set_variation_by_axes([750 if bold else 500]); return f


def scenes():
    page = Image.new("RGB", (1700, 470), PAPER); d = ImageDraw.Draw(page); looks = dict(ball=("Ball", "Kick", "#FF8364"), toy=("Small toy", "Pick up", "#37BFB0"), wall=("Wall", "Turn away", "#B49CFF"), duck=("Another duck", "Wait", "#69B1FF"), clear=("Clear floor", "Walk on", "#8FD07C"))
    for i, (k, (name, move, c)) in enumerate(looks.items()):
        r = json.loads((W.HOME / f"site/data/runs/{k}-{3 if k == "toy" else 1}.json").read_text()); img = Image.open(io.BytesIO(base64.b64decode(min(r["camera"], key=lambda x: abs(x[0] - 4.8))[1]))).convert("RGB").resize((272, 272), 3); x = 10 + i * 340
        d.rounded_rectangle((x, 10, x + 320, 460), 30, fill=c); mask = Image.new("L", (272, 272)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 271, 271), 20, fill=255); page.paste(img, (x + 24, 34), mask); d.text((x + 26, 322), move, font=font(46), fill=INK); d.text((x + 27, 384), name, font=font(29, False), fill=INK)
    page.save(IMG / "scenes.png", optimize=True)


def results():
    t, m, r = json.loads((D / "test-1.json").read_text()), {k: json.loads((D / f"moves-{k}.json").read_text()) for k in ("ball", "toy")}, json.loads((D / "roam-1.json").read_text()); most = 100
    pc = lambda v: (f"{v * 100:.1f}".rstrip("0").rstrip(".") + "%", v); area = lambda w: (f"{r[w]['squares'] * .0625:.1f} m²", r[w]["squares"] * .0625 / 4)
    boxes = [("Choosing", "right move, 500 rooms", "#FF8364", [("Brain-driven duck", *pc(t["tribe"]["sparrow"]["right"]), 1), ("V-JEPA 2 alone", *pc(t["vjepa"]["sparrow"]["right"]), 0), ("Always walks", *pc(t["always_walk"]), 0)]),
             ("Doing", "worked, 60 rooms for each move", "#37BFB0", [(n, str(m[k][w]), m[k][w] / 60, w == "after") for k, n1 in (("ball", "Kick"), ("toy", "Pick up")) for w, n in (("after", f"{n1}, eyes on it"), ("before", f"{n1}, from memory"))]),
             ("Roaming", "floor visited in 90 s, 24 rooms", "#8FD07C", [("Brain-driven duck", *area("tribe"), 1), ("V-JEPA 2 alone", *area("vjepa"), 0), ("Random moves", *area("random"), 0), ("Always walks", *area("walk"), 0)])]
    page = Image.new("RGB", (1700, 520), PAPER); d = ImageDraw.Draw(page)
    for i, (name, what, c, rows) in enumerate(boxes):
        x = 10 + i * 567; d.rounded_rectangle((x, 10, x + 546, 510), 30, fill="#F3F6FB"); d.rounded_rectangle((x, 10, x + 546, 122), 30, fill=c); d.rectangle((x, 80, x + 546, 122), fill=c); d.text((x + 28, 22), name, font=font(44), fill=INK); d.text((x + 29, 76), what, font=font(26, False), fill=INK)
        for j, (n, label, v, main) in enumerate(rows): y = 142 + j * 90; d.text((x + 28, y), n, font=font(26, False), fill=INK); d.text((x + 518, y - 4), label, font=font(30), fill=INK, anchor="ra"); d.rounded_rectangle((x + 28, y + 40, x + 518, y + 62), 11, fill="#DFE6F1"); d.rounded_rectangle((x + 28, y + 40, x + 28 + max(22, 490 * min(1, v)), y + 62), 11, fill="#FFD02E" if main else "#A9B6CB")
    page.save(IMG / "results.png", optimize=True)


if __name__ == "__main__": scenes(); results()
