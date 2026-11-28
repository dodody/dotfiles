#!/usr/bin/env python3
"""연결된 두 Android 기기의 현재 화면을 동시에 캡처해 좌우로 붙인 비교 이미지를 만든다.

사용법:
  capture_pair.py --out <폴더> --name <파일 이름> \
    --left <기기 serial>:<라벨> --right <기기 serial>:<라벨>

예:
  capture_pair.py --out ./shots --name settings-dark \
    --left R3CX10S88FR:crushpop --right R5CT82AA0CB:offblank

결과: <폴더>/<이름>-<라벨>.png 두 장과 <폴더>/<이름>-compare.png 한 장.
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont


def capture(serial: str, path: str) -> str:
    data = subprocess.run(
        ["adb", "-s", serial, "exec-out", "screencap", "-p"], capture_output=True, check=True
    ).stdout
    # 폴더블처럼 화면이 여러 개인 기기는 PNG 앞에 경고 문구가 섞여 나온다. PNG 시작부터 저장한다.
    start = data.find(b"\x89PNG")
    if start < 0:
        raise RuntimeError(f"{serial} 캡처 실패: {data[:200]!r}")
    with open(path, "wb") as f:
        f.write(data[start:])
    return path


def label_font(size: int):
    for p in ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--left", required=True, help="serial:라벨")
    ap.add_argument("--right", required=True, help="serial:라벨")
    ap.add_argument("--height", type=int, default=1600, help="비교 이미지 높이(px)")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    sides = [s.split(":", 1) for s in (a.left, a.right)]
    paths = [os.path.join(a.out, f"{a.name}-{label}.png") for _, label in sides]

    # 두 기기를 동시에 캡처해 시점 차이를 줄인다.
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda x: capture(*x), [(serial, p) for (serial, _), p in zip(sides, paths)]))

    # 기기 해상도가 달라도 같은 높이로 맞춰 나란히 붙인다.
    imgs = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        w = round(im.width * a.height / im.height)
        imgs.append(im.resize((w, a.height)))

    gap, top = 24, 72
    canvas = Image.new("RGB", (sum(i.width for i in imgs) + gap * 3, a.height + top + gap), "white")
    draw = ImageDraw.Draw(canvas)
    font = label_font(40)
    x = gap
    for im, (serial, label) in zip(imgs, sides):
        draw.text((x, 16), f"{label} ({serial})", fill="black", font=font)
        canvas.paste(im, (x, top))
        x += im.width + gap

    out = os.path.join(a.out, f"{a.name}-compare.png")
    canvas.save(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
