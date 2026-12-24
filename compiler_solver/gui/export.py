"""Saves the open result tab: diagrams and trees as PNG, tables as CSV or Markdown.
PNG needs Pillow. The canvas is redrawn item by item, so the whole picture is
saved, not only the visible part."""
import csv
import math
from tkinter import filedialog, messagebox

SCALE = 2


def curve(pts):
    """Same shape as Tk's smooth=True line: quadratic pieces."""
    if len(pts) < 3:
        return pts
    out, start = [pts[0]], pts[0]
    for i in range(1, len(pts) - 1):
        c, n = pts[i], pts[i + 1]
        end = n if i == len(pts) - 2 else ((c[0] + n[0]) / 2, (c[1] + n[1]) / 2)
        for k in range(1, 17):
            t = k / 16
            out.append(tuple((1 - t) ** 2 * start[j] + 2 * t * (1 - t) * c[j]
                             + t * t * end[j] for j in (0, 1)))
        start = end
    return out


def load_font(size):
    from PIL import ImageFont
    for name in ("DejaVuSans.ttf", "arial.ttf", "Arial Unicode.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def to_hex(widget, color):
    """Tk knows system names such as SystemButtonText; Pillow does not."""
    if not color:
        return None
    return "#%02x%02x%02x" % tuple(v // 257 for v in widget.winfo_rgb(color))


def save_png(canvas, path):
    from PIL import Image, ImageChops, ImageDraw
    x0, y0, x1, y1 = canvas.bbox("all")
    pad = 20
    img = Image.new("RGB", ((x1 - x0 + 2 * pad) * SCALE, (y1 - y0 + 2 * pad) * SCALE), "white")
    draw, font = ImageDraw.Draw(img), load_font(13 * SCALE)
    for item in canvas.find_all():
        kind = canvas.type(item)
        nums = canvas.coords(item)
        pts = [((nums[i] - x0 + pad) * SCALE, (nums[i + 1] - y0 + pad) * SCALE)
               for i in range(0, len(nums), 2)]
        opt = lambda name: canvas.itemcget(item, name)
        color = lambda name: to_hex(canvas, opt(name))
        if kind == "text":
            draw.text(pts[0], opt("text"), fill=color("fill") or "black", font=font, anchor="mm")
            continue
        width = int(float(opt("width")) * SCALE)
        if kind in ("oval", "rectangle"):
            shape = draw.ellipse if kind == "oval" else draw.rectangle
            shape(pts, fill=color("fill"), outline=color("outline"), width=width)
        elif kind == "line":
            if opt("smooth") not in ("0", "false", ""):
                pts = curve(pts)
            draw.line(pts, fill="black", width=width, joint="curve")
            if opt("arrow") == "last":
                (ax, ay), (bx, by) = pts[-2], pts[-1]
                angle = math.atan2(by - ay, bx - ax)
                draw.polygon([(bx, by)] + [
                    (bx - 10 * SCALE * math.cos(angle + d), by - 10 * SCALE * math.sin(angle + d))
                    for d in (0.4, -0.4)], fill="black")
    # trim the blank margin left by curve control points
    box = ImageChops.invert(img).getbbox()
    if box:
        m = pad * SCALE
        img = img.crop((max(box[0] - m, 0), max(box[1] - m, 0),
                        min(box[2] + m, img.width), min(box[3] + m, img.height)))
    img.save(path)


def save_table(table, path):
    if path.lower().endswith(".md"):
        row = lambda r: "| " + " | ".join(str(v).replace("|", "\\|") for v in r) + " |\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# {table.title}\n\n" + row(table.header) + row(["---"] * len(table.header)))
            f.writelines(map(row, table.rows))
    else:  # utf-8-sig so Excel shows ε correctly
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([table.header] + table.rows)


def save_tab(notebook):
    if not notebook.select():
        messagebox.showinfo("Nothing to save", "Build some results first.")
        return
    frame = notebook.nametowidget(notebook.select())
    title = notebook.tab(frame, "text")
    name = "".join(c if c.isalnum() else "_" for c in title).strip("_") or "result"
    is_picture = hasattr(frame, "canvas")
    types = [("PNG image", "*.png")] if is_picture else [("CSV", "*.csv"), ("Markdown", "*.md")]
    path = filedialog.asksaveasfilename(initialfile=name, filetypes=types,
                                        defaultextension=types[0][1][1:])
    if not path:
        return
    try:
        save_png(frame.canvas, path) if is_picture else save_table(frame.table, path)
    except ImportError:
        messagebox.showerror("Pillow needed", "Run:  pip install pillow")
    except OSError as e:
        messagebox.showerror("Could not save", str(e))