"""Shared palette for the profile assets (hero card and data cards).

The colors come from the GitHub avatar: coral red, warm cream and a dark
warm brown, with a little sage green as the secondary accent. Each theme
keeps the same keys, so the light and dark variants stay in sync.
"""

SANS = (
    '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", '
    '"Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC", sans-serif'
)
MONO = (
    'ui-monospace, "SF Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", '
    '"Liberation Mono", monospace'
)

# Light mode: cream paper with deep coral accents.
LIGHT = {
    # hero
    "bg0": "#FBF1EA", "bg1": "#FFFCFA",
    "shadow": "#B5413A", "shadow_op": "0.12",
    "win": "#FFFFFF", "win_stroke": "#E6D3C8",
    "title": "#A08C82", "code": "#3A2E2A", "kw": "#B5413A",
    "str": "#5E7249", "comment": "#A08C82",
    "prompt": "#B5413A", "ink": "#322A28", "accent": "#B5413A", "sub": "#6B564E",
    "moon": "#CB5951", "star": "#CB5951",
    # data cards
    "card": "#FAF1EB", "line": "#E6D3C8",
}

# Dark mode: warm near-black with lighter coral accents.
DARK = {
    # hero
    "bg0": "#1E1816", "bg1": "#2E2422",
    "shadow": "#E0736B", "shadow_op": "0.16",
    "win": "#171211", "win_stroke": "#4A3A35",
    "title": "#9A857C", "code": "#EFE2D9", "kw": "#E0736B",
    "str": "#A9BC93", "comment": "#9A857C",
    "prompt": "#E0736B", "ink": "#F4EAE3", "accent": "#E0736B", "sub": "#C6A9A0",
    "moon": "#E6C88F", "star": "#E9D9CF",
    # data cards
    "card": "#241D1B", "line": "#4A3A35",
}

THEMES = {"light": LIGHT, "dark": DARK}