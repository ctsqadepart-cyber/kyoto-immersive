# -*- coding: utf-8 -*-
"""
產生 PWA／iPhone 主畫面用的 PNG 圖示（與 assets/icons/icon.svg 同一個設計：鳥居與夕陽）。
只用 Python 標準函式庫：以「點是否在多邊形內」逐像素繪製，並做 4×4 超取樣抗鋸齒。

用法：py -3 tools/make_icons.py
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "icons")

BG = (15, 23, 32)
SUN = (255, 181, 71)
TORII = (224, 72, 58)
# 鳥居各部位（64×64 設計座標的多邊形）
TORII_PARTS = [
    [(8, 13), (56, 13), (53, 19), (11, 19)],          # 笠木
    [(14, 25), (50, 25), (50, 29), (14, 29)],         # 貫
    [(30, 19), (34, 19), (34, 25), (30, 25)],         # 額束
    [(19, 19), (24, 19), (24, 55), (19, 55)],         # 左柱
    [(40, 19), (45, 19), (45, 55), (40, 55)],         # 右柱
]


def inside(x, y, poly):
    """射線法判斷點是否在多邊形內"""
    hit = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def color_at(x, y, rounded):
    """回傳 64×64 設計座標中某點的顏色（None 代表透明）"""
    if rounded:
        r = 14
        cx = min(max(x, r), 64 - r)
        cy = min(max(y, r), 64 - r)
        if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
            return None
    if any(inside(x, y, part) for part in TORII_PARTS):
        return TORII
    if (x - 32) ** 2 + (y - 40) ** 2 <= 169:
        return SUN
    return BG


def render(size, rounded=True):
    ss = 4
    rows = []
    for py in range(size):
        row = bytearray([0])  # 每列開頭的濾波類型（0 = None）
        for px in range(size):
            acc = [0, 0, 0, 0]
            for sy in range(ss):
                for sx in range(ss):
                    x = (px + (sx + 0.5) / ss) * 64 / size
                    y = (py + (sy + 0.5) / ss) * 64 / size
                    c = color_at(x, y, rounded)
                    if c:
                        acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; acc[3] += 255
            n = ss * ss
            a = acc[3] / n
            if a:
                row += bytes([int(acc[0] / (acc[3] / 255)), int(acc[1] / (acc[3] / 255)), int(acc[2] / (acc[3] / 255)), int(a)])
            else:
                row += bytes(4)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    os.makedirs(OUT, exist_ok=True)
    # iPhone 主畫面圖示不要透明圓角（系統會自行裁切），所以 180 用方形
    for size, rounded in ((180, False), (192, True), (512, True)):
        path = os.path.join(OUT, f"icon-{size}.png")
        with open(path, "wb") as fh:
            fh.write(render(size, rounded))
        print("已產生", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
