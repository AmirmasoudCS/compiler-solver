"""Reads a question from an image with Tesseract and tidies the usual mistakes."""
import re
import shutil
from pathlib import Path

WINDOWS_EXE = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


def runs(flags):
    """(start, end) of each stretch of True."""
    out, start = [], None
    for i, on in enumerate(list(flags) + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            out.append((start, i))
            start = None
    return out


def split_lines(image):
    from PIL import Image
    """[(line image, had an arrow)]. OCR misreads arrows, so find them by shape
    (the second word of a line, wide and low) and paint them out."""
    ink = image.point(lambda v: 255 if v < 160 else 0)
    w, h = ink.size
    lines = []
    for top, bottom in runs(ink.crop((0, y, w, y + 1)).getbbox() for y in range(h)):
        height = bottom - top
        if height < 8:
            continue
        band = ink.crop((0, top, w, bottom))
        words = []
        for a, b in runs(band.crop((x, 0, x + 1, height)).getbbox() for x in range(w)):
            if words and a - words[-1][1] < height * 0.22:
                words[-1][1] = b
            else:
                words.append([a, b])
        line = image.crop((0, max(top - 2, 0), w, min(bottom + 2, h)))
        arrow = False
        if len(words) > 2:
            a, b = words[1]
            box = band.crop((a, 0, b, height)).getbbox()
            tall, wide = box[3] - box[1], box[2] - box[0]
            if tall < height * 0.65 and wide > tall:
                arrow = True
                line.paste(255, (a, 0, b, line.height))
        padded = Image.new("L", (w + 40, line.height + 30), 255)
        padded.paste(line, (20, 15))
        lines.append((padded, arrow))
    return lines


def find_tesseract():
    """Return pytesseract, pointed at the program even if it is not on PATH."""
    try:
        import pytesseract
    except ImportError:
        raise ValueError("Run:  pip install -r requirements.txt")
    if not shutil.which("tesseract"):
        if not WINDOWS_EXE.exists():
            raise ValueError("Install the Tesseract program first (see the README).")
        pytesseract.pytesseract.tesseract_cmd = str(WINDOWS_EXE)
    return pytesseract


def find_bars(line):
    """(left, right) of each '|': very thin, taller than most glyphs, dips below
    the baseline. OCR often reads it as l, I or ]."""
    ink = line.point(lambda v: 255 if v < 160 else 0)
    w, h = ink.size
    glyphs = []
    for a, b in runs(ink.crop((x, 0, x + 1, h)).getbbox() for x in range(w)):
        _, top, _, bottom = ink.crop((a, 0, b, h)).getbbox()
        glyphs.append((a, b, top, bottom))
    if len(glyphs) < 3:
        return []
    middle = lambda values: sorted(values)[len(values) // 2]
    base = middle([g[3] for g in glyphs])
    usual = middle([g[3] - g[2] for g in glyphs])
    return [(a, b) for a, b, top, bottom in glyphs
            if b - a < (bottom - top) * 0.16 and bottom - top > usual * 1.15
            and bottom > base + usual * 0.08]


def read_line(tesseract, line):
    """OCR the pieces between the bars and join them with ' | '."""
    bars = find_bars(line)
    whole = " ".join(tesseract.image_to_string(line, config="--psm 7").split())
    if len(re.findall(r"\||/ ?(?=[ε€∈])", whole)) >= len(bars):  # no bar was lost, so trust the full line
        return whole
    edges = [0] + [x for bar in bars for x in bar] + [line.width]
    parts = []
    for left, right in zip(edges[::2], edges[1::2]):
        piece = line.crop((left, 0, right, line.height))
        if bars:
            framed = piece.point(lambda v: v)
            piece = framed.crop((-20, 0, framed.width + 20, framed.height))
            piece.paste(255, (0, 0, 20, piece.height))
            piece.paste(255, (piece.width - 20, 0, piece.width, piece.height))
        text = " ".join(tesseract.image_to_string(piece, config="--psm 7").split())
        if bars and not text:  # a lone symbol
            text = tesseract.image_to_string(piece, config="--psm 10").strip()
        if bars and text in ("e", "€", "∈"):  # an alternative on its own
            text = "ε"
        parts.append(text)
    return " | ".join(parts).strip()


def read_image(image):
    pytesseract = find_tesseract()
    image = image.convert("L")
    if image.width < 1600:  # small screenshots read much better enlarged
        scale = min(6, max(3, 1600 // image.width))
        image = image.resize((image.width * scale, image.height * scale), 1)  # smooth
    read = [(read_line(pytesseract, line), arrow)
            for line, arrow in split_lines(image)]
    grammar = any(arrow for _, arrow in read)
    return tidy("\n".join(add_arrow(text, erased) if grammar else text
                          for text, erased in read))


def add_arrow(text, erased):
    """Put '->' after the head. If the arrow was not erased, drop its misreading."""
    if "->" in text or "→" in text:
        return text
    junk = "" if erased else r"(?:[-–—=>»›]{1,2} ?)?"
    # the head is one capital (E') or a whole word (expr, Stmt)
    head = r"^([A-Z]['’′]*(?![a-z_])|[A-Za-z_]+['’′]*) ?"
    return re.sub(head + junk, r"\1 -> ", text).replace("\\*", "*")


def fix_words(rules):
    """For word grammars (expr, term): space out brackets and repair a misread head."""
    split = [r.split("->", 1) for r in rules]
    if not all(len(p) == 2 and len(p[0].strip().rstrip("'")) > 1 for p in split):
        return rules
    heads = [h.strip() for h, _ in split]
    bodies = [" ".join(re.sub(r"([()|])", r" \1 ", b).split()) for _, b in split]
    used = [w for b in bodies for w in b.split()]
    for i, head in enumerate(heads):
        if head in used:
            continue
        close = [w for w in used if w not in heads and len(w) == len(head)
                 and sum(x != y for x, y in zip(w, head)) == 1]
        if close:
            heads[i] = max(close, key=close.count)  # ferm -> term
    return [f"{h} -> {b}" for h, b in zip(heads, bodies)]


def tidy(text):
    """Keep grammar rules if there are any, otherwise return the plain text."""
    text = re.sub(r"/ ?(?=[ε€∈])", "| ", text)
    text = re.sub(r"→|⟶|[-–—=~]+ ?[>»›]", " -> ", text)
    for bad, good in (("’", "'"), ("‘", "'"), ("′", "'"), ("¦", "|"), ("€", "ε"), ("∈", "ε")):
        text = text.replace(bad, good)
    rules = []
    for line in text.splitlines():
        line = " ".join(line.split())
        line = re.sub(r"^\(?\d+[.)]\s*", "", line)  # question or rule numbers
        if "->" not in line:  # an arrow read as >, » or =
            line = re.sub(r"^([A-Z]'*) ?(?:>|»|›|=) ?", r"\1 -> ", line)
        if "->" in line:
            rules.append(line)
        elif line.startswith("|") and rules:
            rules[-1] += " " + line
        elif re.search(r"[|>+*]", line):  # probably a rule: keep it to be fixed by hand
            rules.append(line)
    if not any("->" in r for r in rules):
        return text.strip()
    # a lone capital I between symbols is almost always a misread |
    if not any(r.startswith("I ") for r in rules):  # I is not a nonterminal here
        rules = [re.sub(r"(?<=[A-Za-z')*+ ])I(?=[A-Z( ])", "|", r) for r in rules]
    return "\n".join(fix_words(rules))