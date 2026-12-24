"""Reads a question from an image with Tesseract and tidies the usual mistakes."""
import re
import shutil
from pathlib import Path

WINDOWS_EXE = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


def read_image(image):
    try:
        import pytesseract
    except ImportError:
        raise ValueError("Run:  pip install -r requirements.txt")
    if not shutil.which("tesseract"):
        if not WINDOWS_EXE.exists():
            raise ValueError("Install the Tesseract program first (see the README).")
        pytesseract.pytesseract.tesseract_cmd = str(WINDOWS_EXE)
    image = image.convert("L")
    if image.width < 1600:  # small screenshots read much better enlarged
        image = image.resize((image.width * 3, image.height * 3))
    return tidy(pytesseract.image_to_string(image, config="--psm 6"))


def tidy(text):
    """Keep grammar rules if there are any, otherwise return the plain text."""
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
    return "\n".join(rules)