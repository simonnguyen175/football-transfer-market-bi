"""Draw the page background images of the Power BI report (football pitch look).

Output: 2 PNG files in Football_Market_Analyze.Report/StaticResources/RegisteredResources
  PitchSidebar2026120501.png  - pages 1-6: striped-grass header + left "half pitch" column behind the slicers
  PitchHeader2026120501.png   - page 7: header only
In Power BI the image is set with Format page -> Canvas background -> Image (Image fit = Fit, transparency 0%).
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "Football_Market_Analyze.Report/StaticResources/RegisteredResources"
W, H = 1920, 1080          # report page size
HEAD_H, SIDE_W = 100, 326  # header band height, left column width
S, FINAL = 4, 2            # draw at 4x, save at 2x (smooth lines on high-resolution screens)

GRASS_A, GRASS_B = (14, 74, 47), (19, 88, 56)  # two greens of the mown stripes
PAGE_BG = (238, 243, 239)
CHALK = (255, 255, 255)


def px(v):
    return int(round(v * S))


def chalk_layer(draw_fn, alpha, box):
    """Draw white pitch lines on a transparent layer with one alpha value, kept inside box (x1, y1, x2, y2)."""
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), CHALK + (int(255 * alpha),))
    clip = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    region = tuple(px(v) for v in box)
    clip.paste(layer.crop(region), region[:2])
    return clip


def line(d, c, x1, y1, x2, y2, w=3):
    d.line([px(x1), px(y1), px(x2), px(y2)], fill=c, width=px(w))


def circle(d, c, cx, cy, r, w=3, start=0, end=360):
    d.arc([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], start, end, fill=c, width=px(w))


def dot(d, c, cx, cy, r):
    d.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], fill=c)


def header_lines(d, c):
    # halfway line and centre circle (the band is a horizontal slice through the middle of a pitch)
    cx, cy = 1330, HEAD_H / 2
    line(d, c, cx, 0, cx, HEAD_H)
    circle(d, c, cx, cy, 118)
    dot(d, c, cx, cy, 6)
    # penalty area on the right: box edge, penalty arc, goal area, penalty spot
    box, spot = W - 190, W - 125
    line(d, c, box, 0, box, HEAD_H)
    ang = math.degrees(math.acos((spot - box) / 105))
    circle(d, c, spot, cy, 105, start=180 - ang, end=180 + ang)
    line(d, c, W - 62, 16, W, 16)
    line(d, c, W - 62, HEAD_H - 16, W, HEAD_H - 16)
    line(d, c, W - 62, 16, W - 62, HEAD_H - 16)
    dot(d, c, spot, cy, 5)


def sidebar_lines(d, c):
    # penalty area seen from above, goal line near the bottom of the page
    goal_y, cx = H - 30, SIDE_W / 2
    line(d, c, 0, goal_y, SIDE_W, goal_y)
    bw, bh = 250, 172                       # penalty area
    line(d, c, cx - bw / 2, goal_y - bh, cx + bw / 2, goal_y - bh)
    line(d, c, cx - bw / 2, goal_y - bh, cx - bw / 2, goal_y)
    line(d, c, cx + bw / 2, goal_y - bh, cx + bw / 2, goal_y)
    gw, gh = 112, 58                        # goal area
    line(d, c, cx - gw / 2, goal_y - gh, cx + gw / 2, goal_y - gh)
    line(d, c, cx - gw / 2, goal_y - gh, cx - gw / 2, goal_y)
    line(d, c, cx + gw / 2, goal_y - gh, cx + gw / 2, goal_y)
    spot_y = goal_y - 116
    dot(d, c, cx, spot_y, 5)
    r = 96                                  # penalty arc: only the part outside the box
    ang = math.degrees(math.asin((bh - 116) / r))
    circle(d, c, cx, spot_y, r, start=180 + ang, end=360 - ang)
    line(d, c, cx - 34, goal_y, cx - 34, goal_y + 16)   # goal
    line(d, c, cx + 34, goal_y, cx + 34, goal_y + 16)
    line(d, c, cx - 34, goal_y + 16, cx + 34, goal_y + 16)


def ball(img, cx, cy, r):
    """Classic black-and-white football: centre pentagon, five seams, five patches at the rim."""
    size = px(2 * r + 8)
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    c0, R, dark = size / 2, px(r), (18, 32, 25, 255)
    d.ellipse([c0 - R, c0 - R, c0 + R, c0 + R], fill=(255, 255, 255, 255))

    def pt(radius, deg):
        a = math.radians(deg - 90)
        return c0 + radius * R * math.cos(a), c0 + radius * R * math.sin(a)

    seam = max(1, int(R * 0.07))
    for k in range(5):
        a = k * 72
        d.line([pt(0.30, a), pt(0.60, a)], fill=dark, width=seam)                      # seam to the rim patch
        d.polygon([pt(0.58, a), pt(0.80, a + 19), pt(1.15, a + 14), pt(1.15, a - 14), pt(0.80, a - 19)], fill=dark)
        d.line([pt(0.80, a + 19), pt(0.80, a + 53)], fill=dark, width=seam)            # seam between two rim patches
    d.polygon([pt(0.34, k * 72) for k in range(5)], fill=dark)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([c0 - R, c0 - R, c0 + R, c0 + R], fill=255)
    tile.putalpha(Image.composite(tile.getchannel("A"), Image.new("L", (size, size), 0), mask))
    ImageDraw.Draw(tile).ellipse([c0 - R, c0 - R, c0 + R, c0 + R], outline=dark, width=max(1, int(R * 0.06)))
    img.alpha_composite(tile, (px(cx) - size // 2, px(cy) - size // 2))


def build(sidebar):
    img = Image.new("RGBA", (W * S, H * S), PAGE_BG + (255,))
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(0, W, 120)):                       # header: vertical mown stripes
        d.rectangle([px(x), 0, px(x + 120), px(HEAD_H)], fill=GRASS_A if i % 2 == 0 else GRASS_B)
    if sidebar:
        for i, y in enumerate(range(HEAD_H, H, 140)):              # left column: horizontal mown stripes
            d.rectangle([0, px(y), px(SIDE_W), px(y + 140)], fill=GRASS_B if i % 2 == 0 else GRASS_A)
        img.alpha_composite(chalk_layer(sidebar_lines, 0.34, (0, HEAD_H, SIDE_W, H)))
    img.alpha_composite(chalk_layer(header_lines, 0.22, (0, 0, W, HEAD_H)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, px(HEAD_H - 4), px(W), px(HEAD_H)], fill=CHALK + (255,))   # touchline under the header
    ball(img, 62, HEAD_H / 2 - 2, 30)
    return img.convert("RGB").resize((W * FINAL, H * FINAL), Image.LANCZOS)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, sidebar in (("PitchSidebar2026120501.png", True), ("PitchHeader2026120501.png", False)):
        build(sidebar).save(OUT / name, optimize=True)
        print(name, (OUT / name).stat().st_size // 1024, "KB")
