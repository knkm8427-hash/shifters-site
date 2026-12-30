"""쉬프터즈 칼럼용 이미지 6장 (1600x1200, 4:3). 모노톤 · 그레인 · 손글씨 주석."""
import math, random
import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 1200
OUT = "/home/claude/shifters-site/src-next/image/column"
POST = "/home/claude/shifters-site/media/posters"
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
NOTO_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
PEN = "/tmp/fnt/NanumPen.ttf"
TELE = "/home/claude/shifters-site/src/fonts/PPTelegraf-Regular.otf"
TELE_B = "/home/claude/shifters-site/src/fonts/PPTelegraf-Ultrabold.otf"
INK = (22, 22, 22)
RED = (178, 34, 28)
BLUE = (34, 64, 168)
random.seed(7)
np.random.seed(7)


def ko(size, bold=False):
    return ImageFont.truetype(NOTO_B if bold else NOTO, size, index=1)  # index 1 = KR


def paper(tone=238):
    base = np.full((H, W), tone, np.uint8)
    n = np.zeros((H // 4, W // 4), np.uint8)
    cv2.randn(n, 0, 10)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 3), (W, H))
    base = cv2.subtract(base, n // 3)
    return Image.fromarray(cv2.cvtColor(base, cv2.COLOR_GRAY2RGB))


def grain(img, amt=14):
    a = np.array(img)
    n = np.zeros(a.shape[:2], np.uint8)
    cv2.randn(n, 128, amt)
    n = cv2.merge([n, n, n])
    return Image.fromarray(cv2.addWeighted(a, 1, n, 1, -128))


def stroke(draw_ctx, pts, width, color, jitter=1.5):
    """손으로 그은 듯한 선 (cairo)."""
    ctx = draw_ctx
    ctx.set_source_rgba(color[0] / 255, color[1] / 255, color[2] / 255, 0.92)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for i in range(1, len(pts)):
        x, y = pts[i]
        ctx.line_to(x + random.uniform(-jitter, jitter), y + random.uniform(-jitter, jitter))
    ctx.stroke()


def hand_circle(cx, cy, rx, ry, turns=1.08, steps=120):
    pts = []
    start = random.uniform(0, math.pi * 2)
    for i in range(steps + 1):
        t = start + turns * 2 * math.pi * i / steps
        wob = 1 + 0.04 * math.sin(3 * t) + random.uniform(-0.006, 0.006)
        pts.append((cx + rx * wob * math.cos(t), cy + ry * wob * math.sin(t)))
    return pts


def overlay_cairo(img, fn):
    """PIL 이미지 위에 cairo 로 선을 그려 합칩니다."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    fn(ctx)
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
    rgba = buf[:, :, [2, 1, 0, 3]].copy()
    layer = Image.fromarray(rgba, "RGBA")
    out = img.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def tape_strip(img, xy, text, font, pad=(26, 14), angle=0.0, alpha=225):
    """종이 띠 + 테이프 느낌 텍스트 조각."""
    d0 = ImageDraw.Draw(img)
    tw = d0.textlength(text, font=font)
    asc, desc = font.getmetrics()
    w, h = int(tw + pad[0] * 2), int(asc + desc + pad[1] * 2)
    strip = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    sd.rectangle([5, 6, w + 5, h + 6], fill=(0, 0, 0, 28))  # 그림자
    strip = strip.filter(ImageFilter.GaussianBlur(3))
    sd = ImageDraw.Draw(strip)
    tone = random.randint(248, 253)
    sd.rectangle([0, 0, w, h], fill=(tone, tone, tone - 2, alpha), outline=(205, 205, 203, 200))
    for _ in range(14):
        x = random.randint(0, w)
        sd.line([(x, 0), (x + random.randint(-6, 6), h)], fill=(190, 190, 188, 35), width=1)
    tw2 = random.randint(34, 60)  # 양 끝 테이프
    sd.rectangle([-2, -4, tw2, h + 4], fill=(210, 210, 206, 120))
    sd.rectangle([w - tw2, -4, w + 2, h + 4], fill=(210, 210, 206, 110))
    sd.text((pad[0], pad[1]), text, font=font, fill=INK + (255,))
    strip = strip.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.paste(strip, xy, strip)
    return (xy[0], xy[1], xy[0] + strip.width, xy[1] + strip.height)


def save(img, name):
    img.save(f"{OUT}/{name}.jpg", quality=86)
    print("saved", name)


# ---------- 01-hero: 하프톤 SHIFT 키캡 ----------
def keycap():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_source_rgb(1, 1, 1)
    c.paint()

    def rr(x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        c.close_path()

    x, y, w, h = 470, 330, 660, 500
    # 그림자와 옆면
    rr(x + 40, y + 60, w, h, 70)
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgb(0, 0.55, 0.55, 0.55)
    g.add_color_stop_rgb(1, 0.12, 0.12, 0.12)
    c.set_source(g)
    c.fill()
    # 윗면
    rr(x, y, w - 40, h - 60, 60)
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgb(0, 0.97, 0.97, 0.97)
    g.add_color_stop_rgb(1, 0.80, 0.80, 0.80)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgb(0.62, 0.62, 0.62)
    c.set_line_width(14)
    c.stroke()
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)[:, :, 0].copy()
    buf = cv2.GaussianBlur(buf, (0, 0), 6)
    # 하프톤: 점 격자
    out = np.full((H, W), 255, np.uint8)
    step = 7
    for yy in range(0, H, step):
        for xx in range(0, W, step):
            v = buf[yy, xx] / 255.0
            r = (1 - v) * step * 0.72
            if r > 0.4:
                cv2.circle(out, (xx + (yy // step % 2) * step // 2, yy), int(round(r)), 0, -1, cv2.LINE_AA)
    img = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_GRAY2RGB))
    # 글자도 하프톤으로
    txt = Image.new("L", (W, H), 255)
    ImageDraw.Draw(txt).text((x + 90, y + 90), "shift", font=ImageFont.truetype(TELE, 120), fill=0)
    t = np.array(txt.filter(ImageFilter.GaussianBlur(1.2)))
    ht = np.full((H, W), 255, np.uint8)
    for yy in range(0, H, 4):
        for xx in range(0, W, 4):
            v = t[yy, xx] / 255
            if v < 0.8:
                cv2.circle(ht, (xx, yy), 2, 0, -1, cv2.LINE_AA)
    img = Image.fromarray(np.minimum(np.array(img), cv2.cvtColor(ht, cv2.COLOR_GRAY2RGB)))
    bg = paper(244)
    img = Image.fromarray(np.minimum(np.array(bg), np.array(img)))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 1040), "NO KEY WORKS ALONE.", font=ImageFont.truetype(TELE, 26), fill=INK, anchor="mm")
    save(grain(img, 10), "01-shift-key")


# ---------- 01-mid: 테이프 띠 문장 ----------
def tape_quote():
    img = paper(242)
    f = ko(46)
    lines = [("누군가 우리 브랜드를", (300, 300), -1.2), ("잘 이해하고 있었으면", (430, 410), 0.8),
             ("좋겠다.", (690, 520), -0.6), ("매번 처음부터", (360, 720), 0.5), ("설명하지 않아도.", (520, 830), -1.0)]
    boxes = [tape_strip(img, xy, t, f, angle=a) for t, xy, a in lines]
    # 겹친 띠 몇 장
    tape_strip(img, (980, 300), "", f, pad=(90, 30), angle=3, alpha=120)
    tape_strip(img, (250, 900), "", f, pad=(160, 24), angle=-2, alpha=110)

    def marks(c):
        x0, y0, x1, y1 = boxes[1]
        stroke(c, [(x0 + 60 + i * 14, y1 - 12 + math.sin(i) * 2) for i in range(22)], 6, INK)
        stroke(c, [(x0 + 60 + i * 14, y1 - 4 + math.sin(i + 1) * 2) for i in range(20)], 4, INK)
    img = overlay_cairo(img, marks)
    d = ImageDraw.Draw(img)
    d.text((1180, 1080), "SHIFTERS — NOTE 01", font=ImageFont.truetype(TELE, 22), fill=INK)
    save(grain(img, 13), "01-tape-quote")


# ---------- 02-hero: 하고 싶은 말 / 듣고 싶은 말 ----------
def two_voices():
    img = paper(240)
    fb = ko(44, True)
    fs = ko(30)
    left = ["하고 싶은 말", "원료를 고르는 기준", "공정에 들인 시간", "우리가 시작한 이유"]
    right = ["듣고 싶은 말", "그래서 나한테", "뭐가 좋은데?"]
    lb = [tape_strip(img, (150 + random.randint(-10, 30), 280 + i * 120), t, fb if i == 0 else fs,
                     angle=random.uniform(-2.5, 2.5)) for i, t in enumerate(left)]
    rb = [tape_strip(img, (980 + random.randint(-10, 30), 330 + i * 120), t, fb if i == 0 else fs,
                     angle=random.uniform(-2, 2)) for i, t in enumerate(right)]

    def marks(c):
        # 두 덩어리를 잇는 손그림 화살표
        pts = [(700 + i * 12, 640 - 40 * math.sin(i / 22 * math.pi)) for i in range(23)]
        stroke(c, pts, 4, BLUE)
        ex, ey = pts[-1]
        stroke(c, [(ex - 26, ey - 20), (ex, ey), (ex - 30, ey + 12)], 4, BLUE)
        stroke(c, hand_circle(800, 760, 150, 70), 5, RED)
    img = overlay_cairo(img, marks)
    d = ImageDraw.Draw(img)
    d.text((800, 760), "이 사이", font=ImageFont.truetype(PEN, 64), fill=RED, anchor="mm")
    d.text((150, 1080), "BRAND", font=ImageFont.truetype(TELE, 22), fill=INK)
    d.text((1380, 1080), "PEOPLE", font=ImageFont.truetype(TELE, 22), fill=INK)
    save(grain(img, 13), "02-two-voices")


# ---------- 공통: 포스터를 흑백 모션블러 배경으로 ----------
def blurred_poster(code, blur=60, dark=0.0, angle_h=True):
    p = cv2.imread(f"{POST}/{code}.jpg", cv2.IMREAD_GRAYSCALE)
    h, w = p.shape
    # 4:3 가로로 크롭 (가운데 위쪽)
    ch = int(w * 3 / 4)
    y0 = max(0, int(h * 0.28) - ch // 2)
    p = p[y0:y0 + ch, :]
    p = cv2.resize(p, (W, H), interpolation=cv2.INTER_CUBIC)
    k = np.zeros((1, blur), np.float32) if angle_h else np.zeros((blur, 1), np.float32)
    k[:] = 1.0 / blur
    p = cv2.filter2D(p, -1, k)
    p = cv2.GaussianBlur(p, (0, 0), 6)
    if dark:
        p = cv2.convertScaleAbs(p, alpha=1 - dark, beta=0)
    p = cv2.convertScaleAbs(p, alpha=0.8, beta=30)
    return Image.fromarray(cv2.cvtColor(p, cv2.COLOR_GRAY2RGB))


# ---------- 02-mid: 흐린 인물 + 빨간 원 + 손글씨 ----------
def annotated():
    img = blurred_poster("DeJEGyROK6o", blur=70)

    def marks(c):
        stroke(c, hand_circle(800, 600, 330, 300), 6, RED)
        stroke(c, [(650 + i * 15, 668 + math.sin(i * 0.7) * 2) for i in range(21)], 4, (250, 250, 250))
    img = overlay_cairo(img, marks)
    d = ImageDraw.Draw(img)
    pen = ImageFont.truetype(PEN, 74)
    d.text((800, 560), "좋은 이유를", font=pen, fill=(250, 250, 250), anchor="mm")
    d.text((800, 640), "선택할 이유로", font=pen, fill=(250, 250, 250), anchor="mm")
    save(grain(img, 22), "02-reason")


# ---------- 03-hero: 어두운 블러 + Discover — Interpret — Express — Verify ----------
def method():
    img = blurred_poster("DfWZtB7P3NW", blur=110, dark=0.45)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(TELE, 30)
    words = ["Discover", "Interpret", "Express", "Verify"]
    gap, line = 36, 90
    widths = [d.textlength(wd, font=f) for wd in words]
    total = sum(widths) + (len(words) - 1) * (gap * 2 + line)
    x = (W - total) / 2
    y = H / 2
    for i, wd in enumerate(words):
        d.text((x, y), wd, font=f, fill=(238, 238, 236), anchor="lm")
        x += widths[i]
        if i < len(words) - 1:
            d.line([(x + gap, y + 2), (x + gap + line, y + 2)], fill=(220, 220, 218), width=2)
            x += gap * 2 + line
    save(grain(img, 18), "03-method")


# ---------- 03-mid: 연구 노트 (다섯 가지 질문) ----------
def notes():
    img = paper(236)
    d = ImageDraw.Draw(img)
    pen = ImageFont.truetype(PEN, 60)
    small = ImageFont.truetype(PEN, 46)
    qs = [("Believe", "무엇을 믿는가?"), ("Make", "어떻게 구현하는가?"), ("Live", "소비자는 어떻게 사는가?"),
          ("Value", "어떤 가치를 만드는가?"), ("Express", "어떻게 보여줄 것인가?")]
    y = 230
    pos = []
    for i, (en, q) in enumerate(qs):
        x = 300 + (i % 2) * 40
        d.text((x, y), f"{i + 1}.  {en}", font=pen, fill=INK)
        d.text((x + 380, y + 10), q, font=small, fill=(60, 60, 60))
        pos.append((x, y))
        y += 150

    def marks(c):
        # Value 에 동그라미, 세로 측정선
        vx, vy = pos[3]
        stroke(c, hand_circle(vx + 140, vy + 34, 140, 52), 4, RED)
        stroke(c, [(220, 200 + i * 20) for i in range(41)], 2, INK, jitter=0.6)
        for i in range(5):
            stroke(c, [(205, 262 + i * 150), (235, 262 + i * 150)], 2, INK, jitter=0.4)
    img = overlay_cairo(img, marks)
    d = ImageDraw.Draw(img)
    d.text((1150, 820), "← 이게 핵심!", font=ImageFont.truetype(PEN, 54), fill=RED)
    d.text((300, 1060), "SHIFTERS RESEARCH NOTE", font=ImageFont.truetype(TELE, 22), fill=INK)
    save(grain(img, 13), "03-notes")


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    keycap(); tape_quote(); two_voices(); annotated(); method(); notes()
