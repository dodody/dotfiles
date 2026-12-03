#!/usr/bin/env python3
"""조건별 스크린샷을 한 장의 표 이미지로 묶는다.

행 = 브랜드, 열 = 테마·성인인증 조합. 파일 이름이 <브랜드>-<테마>-<인증>.png 형식이어야 한다.
  예: crushpop-light-adult.png, offblank-dark-minor.png
  테마: light | dark, 인증: adult(성인인증) | minor(미인증)

사용법:
  capture_grid.py --dir <캡처 폴더> --out <grid.png> [--title "<화면 이름>"]

없는 조합은 회색 칸에 "없음"으로 표시한다.
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BRANDS = ["crushpop", "offblank"]
COLUMNS = [("light", "adult"), ("light", "minor"), ("dark", "adult"), ("dark", "minor")]
COL_LABEL = {"light": "라이트", "dark": "다크", "adult": "성인인증", "minor": "미인증"}

CELL_H = 900
GAP = 16
HEAD_H = 64
SIDE_W = 200
TITLE_H = 72
BG = (255, 255, 255)
FG = (20, 20, 20)
EMPTY = (225, 225, 225)


def font(size: int):
    for p in ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    args = ap.parse_args()

    cells = {}
    widths = []
    for b in BRANDS:
        for theme, adult in COLUMNS:
            path = os.path.join(args.dir, f"{b}-{theme}-{adult}.png")
            if os.path.exists(path):
                img = Image.open(path).convert("RGB")
                img = img.resize((round(img.width * CELL_H / img.height), CELL_H))
                cells[(b, theme, adult)] = img
                widths.append(img.width)
    if not cells:
        print(f"{args.dir}에 <브랜드>-<테마>-<인증>.png 파일이 없습니다.", file=sys.stderr)
        return 1
    cell_w = max(widths)

    title_h = TITLE_H if args.title else 0
    width = SIDE_W + len(COLUMNS) * (cell_w + GAP)
    height = title_h + HEAD_H + len(BRANDS) * (CELL_H + GAP)
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)

    if args.title:
        draw.text((GAP, title_h // 2), args.title, fill=FG, font=font(40), anchor="lm")
    for i, (theme, adult) in enumerate(COLUMNS):
        x = SIDE_W + i * (cell_w + GAP) + cell_w // 2
        draw.text((x, title_h + HEAD_H // 2), f"{COL_LABEL[theme]} · {COL_LABEL[adult]}", fill=FG, font=font(34), anchor="mm")
    for r, b in enumerate(BRANDS):
        y = title_h + HEAD_H + r * (CELL_H + GAP)
        draw.text((SIDE_W // 2, y + CELL_H // 2), b, fill=FG, font=font(36), anchor="mm")
        for i, (theme, adult) in enumerate(COLUMNS):
            x = SIDE_W + i * (cell_w + GAP)
            img = cells.get((b, theme, adult))
            if img:
                canvas.paste(img, (x + (cell_w - img.width) // 2, y))
            else:
                draw.rectangle([x, y, x + cell_w, y + CELL_H], fill=EMPTY)
                draw.text((x + cell_w // 2, y + CELL_H // 2), "없음", fill=FG, font=font(36), anchor="mm")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    canvas.save(args.out)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
