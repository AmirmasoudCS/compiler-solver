"""Creates 100 synthetic grammar/regex images with ground truth (seeded).
Usage:  python ocr_eval/generate.py"""
import io
import json
import random
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DATA = Path(__file__).parent / "data"
FONTS = Path(matplotlib.get_data_path()) / "fonts" / "ttf"  # same on every OS
FAMILY = {"sans": "DejaVuSans.ttf", "serif": "DejaVuSerif.ttf", "mono": "DejaVuSansMono.ttf",
          "times": "STIXGeneral.ttf", "times-bold": "STIXGeneralBol.ttf"}
EFFECTS = ["clean", "clean", "blur", "gray", "jpeg"]

# $A $B $C are nonterminals, $x $y $z terminals, $o $p operators
TEMPLATES = {
    "expression": ["$A -> $A $o $B | $B", "$B -> $B $p $C | $C", "$C -> ( $A ) | id"],
    "ll1_epsilon": ["$A -> $B $A'", "$A' -> $o $B $A' | ε", "$B -> ( $A ) | id"],
    "dangling_else": ["$A -> i $B t $A | i $B t $A e $A | $x", "$B -> $y"],
    "ambiguous": ["$A -> $A $o $A | $A $p $A | ( $A ) | $x"],
    "left_recursion": ["$A -> $B $x | $y", "$B -> $B $z | $A $y | ε"],
    "left_factoring": ["$A -> $x $y $B | $x $y $C", "$B -> $z | ε", "$C -> $x $C | $y"],
    "nested": ["$A -> $x $A $y $A | $B", "$B -> $z $B | ε"],
    "words": ["expr -> expr $o term | term", "term -> term $p factor | factor",
              "factor -> digit | ( expr )"],
    "statements": ["stmt -> if expr then stmt | other", "expr -> id | num"],
}


def fill(template, rng):
    names = dict(zip("ABC", rng.sample("SEATBFRXY", 3)))
    names.update(zip("xyz", rng.sample("abcd", 3)))
    names.update(zip("op", rng.sample("+-*/", 2)))
    for key, value in names.items():
        template = template.replace("$" + key, value)
    return template


def regex(rng):
    a, b = rng.sample("abcd01", 2)
    return rng.choice([f"({a}|{b})*{a}{b}{b}", f"{a}({a}|{b})*{b}", f"({a}{b}|{b})*{a}?",
                       f"{a}+{b}*({a}|{b})", f"({a}*|{b}*)*", f"{a}({b}{a})*{b}?"])


def render(lines, style):
    font = ImageFont.truetype(str(FONTS / FAMILY[style["font"]]), style["size"])
    italic = ImageFont.truetype(str(FONTS / "STIXGeneralItalic.ttf"), style["size"])
    size, rows = style["size"], []
    for line in lines:
        if "->" in line:
            head, body = [s.strip() for s in line.split("->")]
            if style["arrow"] == "→":
                head, body = head.replace("'", "′"), body.replace("'", "′")
            rows.append((head, style["arrow"], body))
        else:
            rows.append(("", "", line))
    face = italic if style["category"] in ("words", "statements") else font
    head_w = max(face.getlength(r[0]) for r in rows)
    body_x = 20 + head_w + (size * 2.4 if head_w else 0)
    width = int(body_x + max(face.getlength(r[2]) for r in rows) + 30)
    image = Image.new("L", (width, int(len(rows) * size * 1.6) + 20), 255)
    draw = ImageDraw.Draw(image)
    for i, (head, arrow, body) in enumerate(rows):
        y = 10 + i * size * 1.6
        draw.text((20 + head_w - face.getlength(head), y), head, font=face, fill=0)
        draw.text((20 + head_w + size * 0.6, y), arrow, font=font, fill=0)
        draw.text((body_x, y), body, font=face, fill=0)
    if style["effect"] == "blur":
        image = image.filter(ImageFilter.GaussianBlur(0.7))
    elif style["effect"] == "gray":
        image = image.point(lambda v: 40 + v * 190 // 255)
    elif style["effect"] == "jpeg":
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=45)
        image = Image.open(buffer).convert("L")
    return image


def main(total=100, seed=7):
    rng = random.Random(seed)
    (DATA / "images").mkdir(parents=True, exist_ok=True)
    categories = list(TEMPLATES) + ["regex"]
    cases = []
    for i in range(total):
        category = categories[i % len(categories)]
        lines = ([regex(rng)] if category == "regex"
                 else [fill(t, rng) for t in TEMPLATES[category]])
        style = {"category": category, "font": rng.choice(list(FAMILY)),
                 "size": rng.choice([15, 18, 22, 28]), "arrow": rng.choice(["->", "→"]),
                 "effect": rng.choice(EFFECTS)}
        name = f"case_{i + 1:03d}.png"
        render(lines, style).save(DATA / "images" / name)
        cases.append({"image": name, "text": "\n".join(lines), **style})
    (DATA / "ground_truth.json").write_text(
        json.dumps(cases, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {total} images and ground_truth.json to {DATA}")


if __name__ == "__main__":
    main()