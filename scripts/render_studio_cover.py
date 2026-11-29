"""Render a seamless autumn-night GitHub cover (macOS, Pillow).

Run from any directory: python3 scripts/render_studio_cover.py
The original background artwork is in assets/autumn-studio-art.png.
Only leaves and water move. Typography, stars and window lights stay steady.
"""
from pathlib import Path
import math
import random
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageFilter

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONTS = Path("/System/Library/Fonts")
ART = Image.open(ASSETS / "autumn-studio-art.png").convert("RGB")
FRAMES = 112
FRAME_MS = 80
IVORY = (255, 245, 230)
SUBTITLE = (244, 225, 211)


def font(size, display=False):
    # A natural editorial serif and a neutral, legible sans — never a tech mono font.
    file = "NewYork.ttf" if display else "HelveticaNeue.ttc"
    return ImageFont.truetype(str(FONTS / file), size, index=0)


def add_type(image, mobile=False):
    image = image.convert("RGBA")
    text_layer = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(text_layer)
    x = 40 if mobile else 57
    draw.text((x, 44 if mobile else 107), "Om Sawkare", font=font(74 if mobile else 82, True), fill=IVORY)
    size = 28 if mobile else 31
    top = 140 if mobile else 220
    draw.text((x + 3, top), "I build software that makes", font=font(size), fill=SUBTITLE)
    draw.text((x + 3, top + 37 if mobile else top + 41), "complex things feel simple.", font=font(size), fill=SUBTITLE)
    shadow = Image.new("RGBA", image.size, (14, 10, 27, 255))
    shadow.putalpha(text_layer.getchannel("A").filter(ImageFilter.GaussianBlur(3 if mobile else 5)).point(lambda v: int(v * .42)))
    return Image.alpha_composite(Image.alpha_composite(image, shadow), text_layer).convert("RGB")


def desktop_base():
    w, h = 1280, 426
    image = ART.resize((w, h), Image.Resampling.LANCZOS)
    # Preserve the painted sky; apply only a subtle atmospheric scrim under the type.
    veil = Image.new("RGBA", (w, h))
    mask = Image.new("L", (w, 1))
    for x in range(w):
        mask.putpixel((x, 0), round(43 * max(0, 1 - x / 670) ** 1.35))
    veil.paste((15, 12, 29, 255), (0, 0, w, h))
    veil.putalpha(mask.resize((w, h), Image.Resampling.NEAREST))
    image = Image.alpha_composite(image.convert("RGBA"), veil).convert("RGB")
    return add_type(image)


def mobile_base():
    w, h = 680, 575
    # Recompose the scenery instead of squeezing the wide banner into phone width.
    sky = ImageOps.fit(ART.crop((0, 0, 930, 360)), (w, 265), method=Image.Resampling.LANCZOS, centering=(0.15, 0))
    image = Image.new("RGB", (w, h), (38, 28, 60))
    image.paste(sky, (0, 0))
    scene = ImageOps.fit(ART.crop((905, 0, ART.width, ART.height)), (w, 405), method=Image.Resampling.LANCZOS, centering=(0.55, 0.5))
    fade = Image.new("L", (w, scene.height), 255)
    d = ImageDraw.Draw(fade)
    for y in range(100):
        t = y / 100
        d.line((0, y, w, y), fill=round(255 * t * t * (3 - 2 * t)))
    image.paste(scene, (0, 170), fade)
    # Slight darkening of the top keeps the natural lettering readable.
    veil = Image.new("RGBA", (w, h), (12, 11, 25, 0))
    grad = Image.new("L", (1, h))
    for y in range(h):
        grad.putpixel((0, y), round(45 * max(0, 1 - y / 265)))
    veil.putalpha(grad.resize((w, h), Image.Resampling.NEAREST))
    image = Image.alpha_composite(image.convert("RGBA"), veil).convert("RGB")
    return add_type(image, mobile=True)


def palette_index(palette, color):
    return min(range(255), key=lambda i: sum((palette[i * 3 + j] - color[j]) ** 2 for j in range(3)))


def leaves_for(w, h, mobile):
    rng = random.Random(28 if mobile else 16)
    # Each leaf follows a periodic path, wrapping only outside its visible region.
    count = 11 if mobile else 15
    leaves = []
    for i in range(count):
        leaves.append({
            "x": rng.uniform(w * (.20 if mobile else .58), w * 1.08),
            "phase": (i / count + rng.uniform(0, .06)) % 1,
            "drift": rng.uniform(55, 130) if mobile else rng.uniform(85, 220),
            "wave": rng.uniform(9, 24),
            "size": rng.choice([1, 1, 2, 2]),
            "shade": rng.randrange(3),
            "turn": rng.uniform(-math.pi, math.pi),
            "y0": 252 if mobile else -18,
        })
    return leaves


LEAF_MASK = (
    "   X   ",
    " X XXX ",
    "  XXX X",
    "XXXXXX ",
    " XXXXX ",
    "   XX  ",
    "    X  ",
)

def draw_leaf(frame, x, y, scale, turn, color, highlight, start):
    if x < -18 or x > frame.width + 18 or y < start - 12 or y > frame.height + 12:
        return
    # Rotate the simple pixel-cluster on the pixel grid rather than blurring it.
    shape = Image.new("L", (7, 7))
    pixels = shape.load()
    for j, line in enumerate(LEAF_MASK):
        for i, bit in enumerate(line):
            if bit == "X":
                pixels[i, j] = 255
    shape = shape.resize((7 * scale, 7 * scale), Image.Resampling.NEAREST)
    shape = shape.rotate(turn, resample=Image.Resampling.NEAREST, expand=True)
    leaf_x, leaf_y = round(x - shape.width / 2), round(y - shape.height / 2)
    # Mobile leaves enter behind the canopy; nothing crosses the heading.
    if leaf_y < start:
        crop = start - leaf_y
        if crop >= shape.height:
            return
        shape = shape.crop((0, crop, shape.width, shape.height))
        leaf_y = start
    frame.paste(color, (leaf_x, leaf_y, leaf_x + shape.width, leaf_y + shape.height), shape)
    if scale == 2:
        # A tiny fixed highlight follows the leaf rather than flashing.
        cx, cy = round(x), round(y)
        if 0 <= cx < frame.width and start <= cy < frame.height:
            frame.putpixel((cx, cy), highlight)


def water_strips(mobile):
    if mobile:
        return [(46, 528, 265, 2), (88, 546, 320, 2), (4, 564, 235, 2)]
    return [(70, 344, 370, 2), (203, 357, 525, 2), (397, 372, 789, 2),
            (115, 391, 657, 2), (665, 385, 875, 2), (230, 411, 790, 2)]


def render(base, stem, mobile=False):
    base.save(ASSETS / (stem + ".png"), optimize=True)
    # A common palette keeps static details stable from frame to frame.
    indexed = base.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    palette = indexed.getpalette()
    # Reserve one palette entry for GIF transparency, keeping the base opaque.
    palette = (palette + [0] * 768)[:765] + [1, 2, 3]
    indexed.putpalette(palette)
    colors = [(200, 83, 41), (239, 145, 57), (168, 60, 43)]
    palette_colors = [(palette_index(palette, color), palette_index(palette, (255, 171, 82))) for color in colors]
    w, h = indexed.size
    leaves = leaves_for(w, h, mobile)
    frames = []
    for n in range(FRAMES):
        t = n / FRAMES
        angle = math.tau * t
        frame = indexed.copy()
        for i, (x0, y, x1, thickness) in enumerate(water_strips(mobile)):
            dx = round(2 * math.sin(angle * 2 + i * 0.68))
            if not dx:
                continue
            strip = indexed.crop((x0 + 4, y, x1 - 4, y + thickness))
            frame.paste(strip, (x0 + 4 + dx, y))
        for leaf in leaves:
            u = (t + leaf["phase"]) % 1
            # Slow fall with a smooth serpentine course; the wrap is off-screen.
            y0 = leaf["y0"]
            y = y0 - 16 + (h - y0 + 34) * u
            x = leaf["x"] - leaf["drift"] * u + leaf["wave"] * math.sin(math.tau * u * 1.8 + leaf["turn"])
            turn = 45 * math.sin(math.tau * u * 2 + leaf["turn"]) + 12
            color, highlight = palette_colors[leaf["shade"]]
            draw_leaf(frame, x, y, leaf["size"], turn, color, highlight, y0 if mobile else 0)
        frames.append(frame)
    # Encode only changed pixels after the first frame. Static stars, type and
    # scenery use the same palette throughout, with no repeated full-screen frames.
    deltas = [frames[0]]
    prev = Image.frombytes("L", indexed.size, frames[0].tobytes())
    for current in frames[1:]:
        indices = Image.frombytes("L", indexed.size, current.tobytes())
        mask = ImageChops.difference(indices, prev).point(lambda value: 255 if value else 0)
        delta = Image.new("P", indexed.size, 255)
        delta.putpalette(palette)
        delta.paste(current, (0, 0), mask)
        deltas.append(delta)
        prev = indices
    # Loop forever, with no duplicated endpoint and no brightness pulses.
    output = ASSETS / (stem + ".gif")
    deltas[0].save(output, save_all=True, append_images=deltas[1:],
                   transparency=255, duration=FRAME_MS, loop=0, disposal=1, optimize=False)
    # Decode the actual output and verify every frame matches the intended image.
    gif = Image.open(output)
    assert gif.n_frames == len(frames), (gif.n_frames, len(frames))
    for n, intended in enumerate(frames):
        gif.seek(n)
        assert ImageChops.difference(gif.convert("RGB"), intended.convert("RGB")).getbbox() is None, ("delta mismatch", n)
    print(f"{stem}: {FRAMES} frames, {FRAMES * FRAME_MS / 1000:.2f}s loop, {w}x{h}")


if __name__ == "__main__":
    render(desktop_base(), "autumn-studio-cover")
    render(mobile_base(), "autumn-studio-cover-mobile", mobile=True)
