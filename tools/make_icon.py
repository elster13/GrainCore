# -*- coding: utf-8 -*-
"""生成应用图标：罐体轮廓 + 罐内上升趋势线。

输出：
  background.png  纯色底（分层图标底层）
  foreground.png  图形本体（透明底，分层图标上层）
  startIcon.png   启动页图标（白底 + 图形）
"""
import os

from PIL import Image, ImageDraw

APP = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\app"
S = 4
SIZE = 1024
INK = (26, 26, 26, 255)
LIGHT = (226, 226, 226, 255)
WHITE = (255, 255, 255, 255)


def draw_mark(img):
    d = ImageDraw.Draw(img)
    w = img.size[0]

    # 罐体：居中，占画面约一半宽度
    tw = int(w * 0.46)
    th = int(w * 0.58)
    x0 = (w - tw) // 2
    y0 = int(w * 0.24)
    x1 = x0 + tw
    y1 = y0 + th
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(w * 0.07),
                        outline=INK, width=int(w * 0.03))

    # 内部三条液位参考线（浅灰）
    for frac in (0.30, 0.56, 0.80):
        yy = y0 + int(th * frac)
        d.line([x0 + int(tw * 0.14), yy, x1 - int(tw * 0.14), yy],
               fill=LIGHT, width=int(w * 0.02))

    # 罐内上升趋势线 + 端点
    pts = []
    for i in range(4):
        px = x0 + int(tw * (0.22 + i * 0.18))
        py = y0 + int(th * (0.46 - i * 0.09))
        pts.append((px, py))
    d.line(pts, fill=INK, width=int(w * 0.028), joint="curve")
    ex, ey = pts[-1]
    r = int(w * 0.028)
    d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=INK)
    return img


def save(path, img):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.resize((SIZE, SIZE), Image.LANCZOS).save(path)
    print(path)


if __name__ == "__main__":
    canvas = (SIZE * S, SIZE * S)

    bg = Image.new("RGBA", canvas, WHITE)
    save(os.path.join(APP, "AppScope/resources/base/media/background.png"), bg)
    save(os.path.join(APP, "entry/src/main/resources/base/media/background.png"), bg)

    fg = Image.new("RGBA", canvas, (0, 0, 0, 0))
    draw_mark(fg)
    save(os.path.join(APP, "AppScope/resources/base/media/foreground.png"), fg)
    save(os.path.join(APP, "entry/src/main/resources/base/media/foreground.png"), fg)

    start = Image.new("RGBA", canvas, WHITE)
    draw_mark(start)
    save(os.path.join(APP, "entry/src/main/resources/base/media/startIcon.png"), start)
