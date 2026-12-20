"""SVG helpers: subset-and-embed JetBrains Mono, wrap a body in a standalone SVG.

GitHub serves README images from a host that blocks external requests, so the
font travels inside the SVG as base64 WOFF2, cut down to the characters used.
"""

from __future__ import annotations

import base64
import html
import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_FONTS = {"JB": 400, "JBB": 700}  # family alias -> JetBrains Mono weight
_CLASS_FAMILY = {"m": "JB", "mb": "JBB"}

BASE_CSS = """
.m{font-family:JB,ui-monospace,SFMono-Regular,Menlo,monospace}
.mb{font-family:JBB,ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def _font_face(family: str, chars: str) -> str:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    font = instantiateVariableFont(TTFont(ROOT / "fonts" / "JetBrainsMono.ttf"), {"wght": _FONTS[family]})
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern"]
    opts.hinting = False
    opts.name_IDs = []
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(font)
    name = font["name"]  # the subset carries its own family name
    name.names = []
    for nid, val in ((1, family), (2, "Regular"), (4, family), (6, family)):
        name.setName(val, nid, 3, 1, 0x409)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


def svg(width: int, height: int, body: str, css: str = "", title: str = "") -> str:
    """Standalone SVG with only the font weights it uses embedded."""
    text = html.unescape("".join(re.findall(r">([^<]+)<", body)))
    chars = "".join(sorted(set(text) | set(" .")))
    used = {fam for cls, fam in _CLASS_FAMILY.items() if re.search(rf'class="(?:[^"]*\s)?{cls}(?:\s[^"]*)?"', body)}
    faces = "".join(_font_face(f, chars) for f in sorted(used))
    t = f"<title>{esc(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" fill="none">{t}<style>{faces}{BASE_CSS}{css}</style>{body}</svg>'
    )


def write(name: str, content: str) -> None:
    out = ROOT / "assets" / name
    out.parent.mkdir(exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print(f"assets/{name}: {len(content.encode()) / 1024:.1f} KB")
