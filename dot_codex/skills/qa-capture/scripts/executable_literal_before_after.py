#!/usr/bin/env python3
"""수정 전(before)·후(after) 스크린샷을 좌우로 붙이고 라벨을 단 비교 이미지를 만든다.

사용법:
  before_after.py --before <before.png> --after <after.png> --out <compare.png> [--title "<조건>"]
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

GAP = 24
LABEL_H = 72
TITLE_H = 72
BG = (255, 255, 255)
FG = (20, 20, 20)
BEFORE_COLOR = (210, 60, 60)
AFTER_COLOR = (40, 150, 80)


def font(size: int):
    for p in ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    args = ap.parse_args()

    before = Image.open(args.before).convert("RGB")
    after = Image.open(args.after).convert("RGB")

    # 높이를 큰 쪽에 맞춰 비율을 유지한 채 키운다(작은 쪽만 확대).
    h = max(before.height, after.height)
    before = before.resize((round(before.width * h / before.height), h))
    after = after.resize((round(after.width * h / after.height), h))

    title_h = TITLE_H if args.title else 0
    width = before.width + GAP + after.width
    canvas = Image.new("RGB", (width, title_h + LABEL_H + h), BG)
    draw = ImageDraw.Draw(canvas)

    if args.title:
        draw.text((GAP, title_h // 2), args.title, fill=FG, font=font(40), anchor="lm")

    y_label = title_h + LABEL_H // 2
    draw.text((before.width // 2, y_label), "BEFORE", fill=BEFORE_COLOR, font=font(44), anchor="mm")
    draw.text((before.width + GAP + after.width // 2, y_label), "AFTER", fill=AFTER_COLOR, font=font(44), anchor="mm")

    canvas.paste(before, (0, title_h + LABEL_H))
    canvas.paste(after, (before.width + GAP, title_h + LABEL_H))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    canvas.save(args.out)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
