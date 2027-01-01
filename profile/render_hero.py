#!/usr/bin/env python3
"""Render the hero card (light + dark) shown under the banner.

Usage: python3 profile/render_hero.py
Output: assets/profile/hero-light.svg, assets/profile/hero-dark.svg

Edit the text below and re-run to change the card. The README picks the
variant with a <picture> element, so each file only needs its own colors.
"""
import os

from theme import MONO, SANS, THEMES

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "profile")

# Text on the left side.
PROMPT = "$ whoami"
GREETING = "Hi there,"
NAME_PREFIX = "I'm "
NAME = "Hozuki"

# Code window on the right. Each line is a list of (token kind, text);
# an empty list is a blank line. Indentation uses non-breaking spaces so
# it survives every SVG renderer.
WINDOW_TITLE = "main.rs"
NB = "\u00a0" * 4
CODE = [
    [("kw", "fn"), ("code", " main() {")],
    [("code", NB + "println!("), ("str", '"Hello, world!"'), ("code", ");")],
    [("code", "}")],
]


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def crescent(cx, cy, radius, inner, rot, color):
    """A crescent moon: outer circle minus an inner arc, horns to the right."""
    return (
        f'<path d="M {cx} {cy - radius} A {radius} {radius} 0 0 0 {cx} {cy + radius} '
        f'A {inner} {inner} 0 0 1 {cx} {cy - radius} Z" fill="{color}" '
        f'transform="rotate({rot} {cx} {cy})"/>'
    )


def sparkle(cx, cy, size, color, opacity):
    """A four-point star."""
    return (
        f'<path d="M {cx} {cy - size} Q {cx} {cy} {cx + size} {cy} Q {cx} {cy} {cx} {cy + size} '
        f'Q {cx} {cy} {cx - size} {cy} Q {cx} {cy} {cx} {cy - size} Z" fill="{color}" opacity="{opacity}"/>'
    )


def render(t):
    win_x, win_y, win_w, win_h = 462, 46, 326, 228
    code_x, code_y, code_step = win_x + 21, 165, 21
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="832" height="320" viewBox="0 0 832 320" '
        f'role="img" aria-label="{esc(GREETING)} {esc(NAME)}">',
        f'role="img" aria-label="{esc(GREETING)} {esc(NAME_PREFIX)}{esc(NAME)}">',
        f"<title>{esc(GREETING)} {esc(NAME_PREFIX)}{esc(NAME)}</title>",
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/>'
        "</linearGradient></defs>",
        f"<style>.sans{{font-family:{SANS}}}.mono{{font-family:{MONO};white-space:pre}}</style>",
        '<rect width="832" height="320" rx="18" fill="url(#bg)"/>',
        # Moon and stars, upper right of the text column.
        crescent(410, 64, 16, 20, -35, t["moon"]),
        sparkle(356, 42, 5, t["star"], "0.85"),
        sparkle(322, 74, 3, t["star"], "0.6"),
        sparkle(436, 104, 4, t["star"], "0.7"),
        sparkle(392, 106, 2.5, t["star"], "0.5"),
        # Code window.
        f'<rect x="{win_x + 5}" y="{win_y + 7}" width="{win_w}" height="{win_h}" rx="18" '
        f'fill="{t["shadow"]}" opacity="{t["shadow_op"]}"/>',
        f'<rect x="{win_x}" y="{win_y}" width="{win_w}" height="{win_h}" rx="18" '
        f'fill="{t["win"]}" stroke="{t["win_stroke"]}"/>',
        '<circle cx="490" cy="67" r="6" fill="#FF5F56"/>'
        '<circle cx="509" cy="67" r="6" fill="#FFBD2E"/>'
        '<circle cx="528" cy="67" r="6" fill="#27C93F"/>',
        f'<text x="{win_x + 85}" y="72" class="mono" font-size="14" fill="{t["title"]}">{esc(WINDOW_TITLE)}</text>',
    ]
    for i, line in enumerate(CODE):
        y = code_y + i * code_step
        if not line:
            continue
        spans = "".join(f'<tspan fill="{t[kind]}">{esc(text)}</tspan>' for kind, text in line)
        out.append(f'<text x="{code_x}" y="{y}" class="mono" font-size="14">{spans}</text>')
    out += [
        # Text column.
        f'<text x="48" y="108" class="mono" font-size="20" font-weight="700" fill="{t["prompt"]}">{esc(PROMPT)}</text>',
        f'<text x="48" y="170" class="sans" font-size="46" font-weight="800" fill="{t["ink"]}">{esc(GREETING)}</text>',
        f'<text x="48" y="227" class="sans" font-size="46" font-weight="800" fill="{t["ink"]}">{esc(NAME_PREFIX)}<tspan fill="{t["accent"]}">{esc(NAME)}</tspan></text>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, theme in THEMES.items():
        path = os.path.join(OUT, f"hero-{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(theme))
        print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    main()
