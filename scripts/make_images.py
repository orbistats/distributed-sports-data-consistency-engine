"""Draw assets/banner.png (1600x500) and assets/social-preview.png (1280x640). Needs Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BG, GREEN, WHITE, MUTED, AMBER = "#0B1F17", "#00D97E", "#F4FFF9", "#8FB3A3", "#FFB547"
FONTS = "/usr/share/fonts/truetype/dejavu/"


def font(size, bold=False, mono=False):
    name = "DejaVuSansMono" if mono else "DejaVuSans"
    return ImageFont.truetype(f"{FONTS}{name}{'-Bold' if bold else ''}.ttf", size)


def canvas(w, h):
    image = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(image)
    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill="#102A20")
    for y in range(0, h, 40):
        draw.line([(0, y), (w, y)], fill="#102A20")
    return image


def cluster(image, cx, cy, radius):
    points = [(cx, cy - radius), (cx - int(radius * 1.15), cy + int(radius * .7)),
              (cx + int(radius * 1.15), cy + int(radius * .7))]
    glow = Image.new("RGB", image.size, "black")
    g = ImageDraw.Draw(glow)
    for x, y in points:
        g.ellipse([x - 62, y - 62, x + 62, y + 62], fill="#00552F")
    from PIL import ImageChops
    image.paste(ImageChops.screen(image, glow.filter(ImageFilter.GaussianBlur(30))))
    draw = ImageDraw.Draw(image)
    for i in range(3):
        a, b = points[i], points[(i + 1) % 3]
        draw.line([a, b], fill=GREEN, width=3)
        for t in (.36, .5, .64):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=AMBER)
    for n, (x, y) in enumerate(points, 1):
        draw.rounded_rectangle([x - 62, y - 44, x + 62, y + 44], 14,
                               fill="#123528", outline=GREEN, width=3)
        draw.text((x, y - 13), f"R{n}", font=font(28, True, True), fill=WHITE, anchor="mm")
        draw.text((x, y + 20), "v42 \u2713", font=font(18, mono=True), fill=GREEN, anchor="mm")
    draw.text((cx, cy + 6), "same root", font=font(17, mono=True), fill=MUTED, anchor="mm")


def banner():
    image = canvas(1600, 500)
    cluster(image, 1270, 245, 150)
    d = ImageDraw.Draw(image)
    d.text((80, 70), "ORBISTATS", font=font(26, True), fill=GREEN)
    d.text((80, 122), "Distributed Sports Data", font=font(58, True), fill=WHITE)
    d.text((80, 196), "Consistency Engine", font=font(58, True), fill=WHITE)
    d.text((80, 292), "Many replicas. Lossy networks. One answer.", font=font(27), fill=MUTED)
    x = 80
    for label in ("QUORUM", "MERKLE REPAIR", "OUTBOX", "SESSIONS"):
        width = int(d.textlength(label, font=font(19, True, True))) + 36
        d.rounded_rectangle([x, 362, x + width, 408], 8, outline=GREEN, width=2)
        d.text((x + 18, 385), label, font=font(19, True, True), fill=GREEN, anchor="lm")
        x += width + 16
    d.text((80, 442), "orbistats.com", font=font(21, mono=True), fill=MUTED)
    image.save(ASSETS / "banner.png")


def social():
    image = canvas(1280, 640)
    cluster(image, 1000, 320, 140)
    d = ImageDraw.Draw(image)
    d.text((80, 110), "ORBISTATS", font=font(28, True), fill=GREEN)
    for i, line in enumerate(("Replicas", "that agree.")):
        d.text((80, 175 + i * 90), line, font=font(76, True), fill=WHITE)
    d.text((80, 390), "Sports data consistency engine", font=font(30), fill=MUTED)
    d.text((80, 432), "Python \u00b7 quorum \u00b7 anti-entropy", font=font(26), fill=MUTED)
    d.text((80, 540), "orbistats.com", font=font(24, mono=True), fill=GREEN)
    image.save(ASSETS / "social-preview.png")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    banner()
    social()
