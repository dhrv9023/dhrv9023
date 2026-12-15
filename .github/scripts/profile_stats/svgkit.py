"""Palette and small SVG helpers shared by the Action and the design-time asset builder."""
import base64
from xml.sax.saxutils import escape

# approved palette (+ two derived tints)
CREAM, PEACH, ORANGE, SKY, DEEP = "#F7F0E5", "#E8B18B", "#D9825B", "#91B9D0", "#34495D"
PAPER, MID = "#EDE3D2", "#6F8CA3"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "Consolas,'SFMono-Regular',Menlo,monospace"


def svg(wd, ht, body, title, desc, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{wd}" height="{ht}" viewBox="0 0 {wd} {ht}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>\n'
        f"<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


def lin(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>" for o, c, op in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(id_, stops, cx=0.5, cy=0.5, r=0.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>" for o, c, op in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def text(x, y, s, size, fill=DEEP, family=SANS, weight="400", ls=0, anchor="start", style="", extra=""):
    st = f' font-style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}"{st}{extra}>{escape(s)}</text>')


def corner_ticks(x, y, wd, ht, col=ORANGE, n=14, sw=2):
    return (f'<g stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round">'
            f'<path d="M{x},{y+n} L{x},{y} L{x+n},{y}"/><path d="M{x+wd-n},{y} L{x+wd},{y} L{x+wd},{y+n}"/>'
            f'<path d="M{x},{y+ht-n} L{x},{y+ht} L{x+n},{y+ht}"/><path d="M{x+wd-n},{y+ht} L{x+wd},{y+ht} L{x+wd},{y+ht-n}"/></g>')


def plate(wd, ht, rx=18):
    return (f'<rect x="1" y="1" width="{wd-2}" height="{ht-2}" rx="{rx}" fill="{CREAM}" stroke="{PAPER}" stroke-width="2"/>')
