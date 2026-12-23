"""Editable 3D components for Excalidraw figures (standard library only).

Every function appends native, grouped Excalidraw elements to a Canvas, so each part stays editable by hand.
Depth must carry meaning: say in the figure what each axis is.
    from components3d import Canvas, PALETTE
"""
import base64, hashlib, json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent
INK = "#1e1e1e"
# name: (light tint, fill, dark side, stroke)
PALETTE = {
    "purple": ("#f3f0ff", "#d0bfff", "#b197fc", "#6741d9"),
    "yellow": ("#fff9db", "#ffec99", "#ffd43b", "#e67700"),
    "green":  ("#ebfbee", "#b2f2bb", "#8ce99a", "#2f9e44"),
    "blue":   ("#e7f5ff", "#a5d8ff", "#74c0fc", "#1971c2"),
    "red":    ("#fff5f5", "#ffc9c9", "#ffa8a8", "#e03131"),
    "orange": ("#fff4e6", "#ffd8a8", "#ffc078", "#e8590c"),
    "grey":   ("#f8f9fa", "#e9ecef", "#ced4da", "#868e96"),
}

class Canvas:
    def __init__(self, prefix="c3d"):
        self.els, self.files, self.n, self.g, self.prefix = [], {}, 0, [], prefix

    # ---------- primitives ----------
    def add(self, t, x, y, w, h, **k):
        self.n += 1
        e = dict(id=f"{self.prefix}{self.n:05d}", type=t, x=x, y=y, width=w, height=h, angle=0, strokeColor=INK,
                 backgroundColor="transparent", fillStyle="solid", strokeWidth=2, strokeStyle="solid", roughness=1,
                 opacity=100, groupIds=list(self.g), frameId=None, roundness=None, seed=1000 + self.n, version=1,
                 versionNonce=2000 + self.n, isDeleted=False, boundElements=None, updated=1, link=None, locked=False)
        e.update(k); self.els.append(e); return e

    def group(self, name):
        c = self
        class G:
            def __enter__(s): c.g.insert(0, f"{name}{c.n:05d}")
            def __exit__(s, *a): c.g.pop(0)
        return G()

    def rect(self, x, y, w, h, fill="#ffffff", stroke=INK, sw=2, round=True, **k):
        return self.add("rectangle", x, y, w, h, backgroundColor=fill, strokeColor=stroke, strokeWidth=sw,
                        roundness={"type": 3} if round else None, **k)

    def text(self, x, y, w, s, size=26, align="left", color=INK, **k):
        return self.add("text", x, y, w, size * 1.25 * (s.count("\n") + 1), text=s, originalText=s, rawText=s,
                        fontSize=size, fontFamily=8, textAlign=align, verticalAlign="top", containerId=None,
                        lineHeight=1.25, autoResize=False, strokeColor=color, **k)

    def poly(self, pts, fill="transparent", stroke=INK, sw=2, closed=True, **k):
        x0, y0 = pts[0]; p = [[a - x0, b - y0] for a, b in pts] + ([[0, 0]] if closed else [])
        xs, ys = zip(*p)
        return self.add("line", x0, y0, max(xs) - min(xs), max(ys) - min(ys), points=p, backgroundColor=fill,
                        strokeColor=stroke, strokeWidth=sw, startBinding=None, endBinding=None, startArrowhead=None,
                        endArrowhead=None, lastCommittedPoint=None, **k)

    def arrow(self, pts, color=INK, sw=2, **k):
        x0, y0 = pts[0]; p = [[a - x0, b - y0] for a, b in pts]; xs, ys = zip(*p)
        return self.add("arrow", x0, y0, max(xs) - min(xs), max(ys) - min(ys), points=p, strokeColor=color,
                        strokeWidth=sw, startBinding=None, endBinding=None, startArrowhead=None, endArrowhead="arrow",
                        lastCommittedPoint=None, **k)

    def icon(self, rel, x, y, s, **k):
        b = (ASSETS / rel).read_bytes(); fid = hashlib.sha1(b).hexdigest()
        self.files[fid] = dict(id=fid, mimeType="image/png", created=1,
                               dataURL="data:image/png;base64," + base64.b64encode(b).decode())
        return self.add("image", x, y, s, s, fileId=fid, status="saved", scale=[1, 1], strokeColor="transparent", **k)

    def latex(self, x, y, w, h, tex, color=INK):
        return self.add("image", x, y, w, h, fileId=hashlib.sha1(tex.encode()).hexdigest(), status="pending",
                        scale=[1, 1], strokeColor=color, customData={"latex": tex})

    # ---------- 3D components ----------
    def grid_plane(self, x, y, cols, rows, cw, dx, dy, color="purple", on=(), grey=(), hot_row=None, sw=1):
        """Tilted plane. (x, y) is the front-left corner; columns run right, rows recede by (dx, -dy).
        on: {(row, col)} filled strongly; grey: columns drawn in grey. Row 0 is the front row."""
        light, fill, dark, stroke = PALETTE[color]
        P = lambda c, r: (x + c * cw + r * dx, y - r * dy)
        with self.group("plane"):
            W, th = cols * cw, 7
            self.poly([P(0, 0), P(cols, 0), (P(cols, 0)[0], y + th), (x, y + th)], dark, INK, 1)
            self.poly([P(cols, 0), P(cols, rows), (P(cols, rows)[0], P(cols, rows)[1] + th), (P(cols, 0)[0], y + th)], dark, INK, 1)
            self.poly([P(0, 0), P(cols, 0), P(cols, rows), P(0, rows)], "#ffffff", INK, 2)
            for r in range(rows - 1, -1, -1):
                for c in range(cols):
                    hit = (r, c) in on
                    f = (PALETTE["grey"][2] if c in grey else dark) if hit else light
                    self.poly([P(c, r), P(c + 1, r), P(c + 1, r + 1), P(c, r + 1)], f, stroke if hit else "#ced4da", 2 if hit else sw)
            if hot_row is not None:
                self.poly([P(0, hot_row), P(cols, hot_row), P(cols, hot_row + 1), P(0, hot_row + 1)], "transparent", stroke, 4)
        return P

    def cone(self, near, far, color="purple", opacity=35):
        """Projection cone: near=(x, y_top, y_bottom) of the detail, far=(x, y_top, y_bottom) of the enlarged view."""
        _, fill, _, stroke = PALETTE[color]; (a, b, c), (d, e, f) = near, far
        with self.group("cone"):
            self.poly([(a, b), (d, e), (d, f), (a, c)], fill, "transparent", 1, opacity=opacity, roughness=0)
            self.poly([(a, b), (d, e)], stroke=stroke, closed=False, strokeStyle="dotted")
            self.poly([(a, c), (d, f)], stroke=stroke, closed=False, strokeStyle="dotted")

    def card_stack(self, x, y, w, h, colors=("purple", "yellow", "green"), off=(16, -16), sw=3):
        """Stacked cards, first colour in front. Depth = more instances of the same thing."""
        with self.group("stack"):
            for i in range(len(colors) - 1, -1, -1):
                light, fill, _, stroke = PALETTE[colors[i]]
                self.rect(x + i * off[0], y + i * off[1], w, h, light if i == 0 else fill, stroke, sw if i == 0 else 2)

    def cube(self, x, y, s, color="purple", label=("K", "V"), ghost=False, d=None):
        """Box with a front face at (x, y), size s. label=(left, right) draws a split K|V face. ghost = empty, dashed."""
        light, fill, dark, stroke = PALETTE[color]; d = d or s * .3
        k = dict(strokeStyle="dashed", opacity=70) if ghost else {}
        with self.group("cube"):
            self.poly([(x, y), (x + d, y - d), (x + s + d, y - d), (x + s, y)], "#ffffff" if ghost else light, stroke, 2, **k)
            self.poly([(x + s, y), (x + s + d, y - d), (x + s + d, y + s - d), (x + s, y + s)], light if ghost else dark, stroke, 2, **k)
            self.rect(x, y, s, s, light if ghost else fill, stroke, 2, round=False, **k)
            if label:
                fs = s * .46
                self.poly([(x + s / 2, y), (x + s / 2, y + s)], stroke=stroke, sw=1, closed=False, **k)
                for i, t in enumerate(label):
                    self.text(x + i * s / 2, y + s / 2 - fs * .625, s / 2, t, fs, "center", stroke if ghost else INK)

    def slab(self, x, y, w, dx, dy, th=12, color="blue", label=None, size=26):
        """Thick platform; (x, y) is the front-left corner of the top face. Things stand on it.
        label is written on the front edge, so give it th >= size * 1.5."""
        light, fill, dark, stroke = PALETTE[color]
        with self.group("slab"):
            self.poly([(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)], "#ffffff", stroke, 2)
            self.poly([(x, y), (x + w, y), (x + w, y + th), (x, y + th)], fill, stroke, 2)
            self.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + th), (x + w, y + th)], dark, stroke, 2)
            if label: self.text(x, y + th / 2 - size * .625, w, label, size, "center")

    def block_arrow(self, x, y, length, color="red", th=26, left=False, label=None, size=24):
        """Thick arrow with a striped tail, centred on y. x is the tail end; left=True points left."""
        _, fill, _, stroke = PALETTE[color]; s = -1 if left else 1; h, head = th / 2, th * .95
        with self.group("barrow"):
            for a in (0, 9):
                self.poly([(x + s * a, y - h), (x + s * (a + 4), y - h), (x + s * (a + 4), y + h), (x + s * a, y + h)], fill, stroke, 1)
            b, e = x + s * 18, x + s * length; n = e - s * head
            self.poly([(b, y - h), (n, y - h), (n, y - th), (e, y), (n, y + th), (n, y + h), (b, y + h)], fill, stroke, 2)
            if label: self.text(min(b, n), y - size * .625, abs(n - b), label, size, "center", stroke)

    # ---------- output ----------
    def save(self, path):
        Path(path).write_text(json.dumps(dict(type="excalidraw", version=2, source="https://excalidraw.com",
            elements=self.els, appState=dict(viewBackgroundColor="#ffffff", gridSize=None), files=self.files)))

def _samples():
    """name, one-line use, draw function: shared by the preview sheet and the .excalidrawlib."""
    return [
        ("grid_plane", "tokens x heads, one plane per layer", lambda c, x, y: c.grid_plane(x, y + 110, 5, 3, 52, 18, 26, on={(0, 1), (1, 3), (2, 4), (1, 0)}, grey={0}, hot_row=1)),
        ("cone", "zoom from a part to its detail", lambda c, x, y: c.cone((x + 20, y + 60, y + 80), (x + 260, y, y + 140))),
        ("card_stack", "several instances of one agent", lambda c, x, y: c.card_stack(x + 20, y + 35, 230, 105)),
        ("cube", "one stored state, or one message", lambda c, x, y: c.cube(x + 80, y + 45, 80)),
        ("cube_ghost", "a missing or unreadable state", lambda c, x, y: c.cube(x + 80, y + 45, 80, "grey", ghost=True)),
        ("slab", "one level, with things on it", lambda c, x, y: c.slab(x, y + 90, 230, 45, 50, 38, label="level")),
        ("block_arrow", "main flow, or gradient in red", lambda c, x, y: c.block_arrow(x + 10, y + 75, 250, "red", 40)),
    ]

def build_library(folder):
    folder = Path(folder); sheet, items = Canvas("sht"), []
    for i, (name, use, draw) in enumerate(_samples()):
        x, y = 40 + (i % 4) * 420, 40 + (i // 4) * 270
        draw(sheet, x, y); sheet.text(x - 10, y + 160, 400, name, 26); sheet.text(x - 10, y + 194, 410, use, 18, color="#495057")
        one = Canvas(f"l{i}x"); draw(one, 0, 0)
        items.append(dict(id=f"c3d-{name}", status="published", created=1, name=name, elements=one.els))
    sheet.save(folder / "components3d.excalidraw")
    (folder / "components3d.excalidrawlib").write_text(json.dumps(dict(type="excalidrawlib", version=2, source="https://excalidraw.com", libraryItems=items)))

if __name__ == "__main__":
    build_library(Path(__file__).resolve().parent)
