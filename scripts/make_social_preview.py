#!/usr/bin/env python3
"""生成 GitHub 社交预览图 1280x640。

用法::

    python scripts/make_social_preview.py

输出 ``assets/social-preview.png``。只依赖 Pillow。
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2560, 1280  # 2x 画布，最后缩到 1280x640
OUT = Path(__file__).resolve().parents[1] / "assets" / "social-preview.png"

FONT_ZH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

INK = (7, 12, 20)
INK_2 = (14, 25, 39)
PANEL = (11, 21, 32, 238)
LINE = (47, 70, 88, 110)
TEXT = (235, 242, 248)
MUTED = (139, 160, 178)
ACCENT = (49, 220, 151)
RED = (255, 92, 108)
GREEN = (43, 217, 138)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, index=0)


def gradient() -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(INK[i] + (INK_2[i] - INK[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def glow(base: Image.Image) -> Image.Image:
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([int(W * 0.52), int(-H * 0.35), int(W * 1.22), int(H * 0.96)], fill=120)
    mask = mask.filter(ImageFilter.GaussianBlur(190))
    tint = Image.new("RGB", (W, H), (16, 150, 112))
    return Image.composite(tint, base, mask.point(lambda v: int(v * 0.40)))


def grid(base: Image.Image) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(62, 88, 106, 22), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(62, 88, 106, 22), width=1)
    # 左上角一束斜光
    d.line([(-100, 280), (720, -80)], fill=(49, 220, 151, 26), width=2)
    d.line([(-100, 360), (920, -180)], fill=(49, 220, 151, 12), width=1)
    return Image.alpha_composite(base.convert("RGBA"), layer)


def panel(base: Image.Image) -> Image.Image:
    box = (1470, 132, 2460, 1128)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(box, radius=34, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    base = Image.alpha_composite(base.convert("RGBA"), shadow)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, radius=34, fill=PANEL, outline=LINE, width=2)
    # 顶部高光
    d.line([(box[0] + 30, box[1] + 1), (box[2] - 30, box[1] + 1)],
           fill=(120, 160, 175, 70), width=2)
    return Image.alpha_composite(base, layer)


def candlesticks(base: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(base)
    x0, y0, x1, y1 = 1565, 438, 2385, 905
    # 网格
    for i in range(5):
        y = y0 + (y1 - y0) * i / 4
        d.line([(x0, y), (x1, y)], fill=(50, 72, 88, 70), width=1)
    for i in range(6):
        x = x0 + (x1 - x0) * i / 5
        d.line([(x, y0), (x, y1)], fill=(50, 72, 88, 45), width=1)

    rnd = random.Random(14)
    price = 100.0
    bars = []
    for _ in range(18):
        o = price
        c = o * (1 + rnd.uniform(-0.045, 0.055))
        hi = max(o, c) * (1 + rnd.uniform(0.004, 0.022))
        lo = min(o, c) * (1 - rnd.uniform(0.004, 0.022))
        bars.append((o, c, hi, lo))
        price = c

    lo = min(b[3] for b in bars)
    hi = max(b[2] for b in bars)
    step = (x1 - x0) / len(bars)

    def y_of(v: float) -> float:
        return y1 - (v - lo) / (hi - lo) * (y1 - y0)

    for i, (o, c, h, l) in enumerate(bars):
        cx = x0 + step * (i + 0.5)
        color = GREEN if c >= o else RED
        d.line([(cx, y_of(h)), (cx, y_of(l))], fill=color, width=3)
        top, bottom = sorted((y_of(o), y_of(c)))
        body_w = step * 0.48
        if bottom - top < 4:
            bottom = top + 4
        d.rounded_rectangle([cx - body_w / 2, top, cx + body_w / 2, bottom],
                            radius=4, fill=color)

    # 最后一根加一点光晕
    cx = x0 + step * (len(bars) - 0.5)
    d.ellipse([cx - 10, y_of(bars[-1][2]) - 10, cx + 10, y_of(bars[-1][2]) + 10],
              fill=(49, 220, 151, 80))
    return base


def draw_text(d: ImageDraw.ImageDraw, xy, text, fnt, fill, anchor=None):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def main() -> None:
    img = glow(gradient())
    img = grid(img)
    img = panel(img)
    img = candlesticks(img)
    d = ImageDraw.Draw(img)

    # 左侧文案
    over = font(FONT_BOLD, 30)
    title = font(FONT_BOLD, 260)
    sub = font(FONT_ZH, 64)
    badge = font(FONT_ZH, 34)
    mono = font(FONT_MONO, 42)
    small = font(FONT_MONO, 30)
    tag = font(FONT_BOLD, 22)

    draw_text(d, (118, 112), "TDX / 2026 PROTOCOL", over, ACCENT)
    d.rectangle([118, 164, 310, 168], fill=ACCENT)
    draw_text(d, (102, 200), "tdxdata", title, TEXT)
    draw_text(d, (122, 526), "通达信 A股行情数据", sub, TEXT)
    draw_text(d, (124, 618), "纯 Python · 免客户端 · 免 API key", badge, ACCENT)

    # 安装命令
    pill = (120, 726, 780, 826)
    d.rounded_rectangle(pill, radius=18, fill=(8, 17, 26), outline=(40, 72, 84), width=2)
    draw_text(d, (148, 766), "$", mono, ACCENT)
    draw_text(d, (196, 766), "pip install -U tdxdata", mono, TEXT)

    draw_text(d, (122, 882), "github.com/ShanNing-YU/a-share-tdxdata", small, MUTED)

    # 右侧面板标题
    draw_text(d, (1565, 176), "MARKET DATA", tag, MUTED)
    draw_text(d, (1565, 218), "LHB  /  MARGIN  /  FIN", font(FONT_ZH, 44), TEXT)

    # 图例
    lx = 1565
    ly = 300
    d.rounded_rectangle([lx, ly, lx + 26, ly + 26], radius=6, fill=GREEN)
    draw_text(d, (lx + 38, ly + 1), "UP", tag, MUTED)
    d.rounded_rectangle([lx + 128, ly, lx + 154, ly + 26], radius=6, fill=RED)
    draw_text(d, (lx + 166, ly + 1), "DOWN", tag, MUTED)
    draw_text(d, (lx + 300, ly + 1), "2026-09 protocol", tag, (91, 116, 132))

    # 底部数据条
    chip_y = 960
    chips = [("LHB", "76"), ("MARGIN", "725"), ("BS", "113")]
    cx = 1565
    for name, val in chips:
        box = (cx, chip_y, cx + 250, chip_y + 92)
        d.rounded_rectangle(box, radius=14, fill=(14, 28, 38), outline=(43, 68, 80), width=1)
        draw_text(d, (cx + 20, chip_y + 15), name, tag, MUTED)
        draw_text(d, (cx + 20, chip_y + 43), val, font(FONT_BOLD, 34), TEXT)
        cx += 270

    # 右下角小标记
    draw_text(d, (2385, 1060), "0.2.14", small, ACCENT, anchor="ra")

    final = img.convert("RGB").resize((1280, 640), Image.Resampling.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    final.save(OUT, "PNG", optimize=True)
    print(OUT)
    print(final.size)


if __name__ == "__main__":
    main()
