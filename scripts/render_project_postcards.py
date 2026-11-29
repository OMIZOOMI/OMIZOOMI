"""Render compact, dark-first project postcards using the existing artwork and real project assets.

Run: python3 scripts/render_project_postcards.py
Requires Pillow. No network or external artwork is needed.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent / "assets"
ART = Image.open(ROOT / "autumn-studio-art.png").convert("RGB")
W, H = 1280, 350
INK = (25, 24, 34)
PAPER = (214, 197, 178)


def gradient_mask(width, height, end):
    line = Image.new("L", (width, 1))
    for x in range(width):
        f = min(1, max(0, (x - end[0]) / (end[1] - end[0])))
        line.putpixel((x, 0), round(255 * (1 - f * f * (3 - 2*f))))
    return line.resize((width, height), Image.Resampling.NEAREST)


def rounded_mask(size, radius):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0]-1, size[1]-1), radius, fill=255)
    return mask


def glass_frame(canvas, rect, radius=17):
    x, y, w, h = rect
    # Glass reflects a small amount of the colors it sits on, while an opaque
    # preview inside remains faithful and readable. There is just one frame.
    region = canvas.crop((x, y, x+w, y+h)).filter(ImageFilter.GaussianBlur(12)).convert("RGBA")
    tint = Image.new("RGBA", region.size, (43, 37, 46, 185))
    region = Image.alpha_composite(region, tint)
    mask = rounded_mask(region.size, radius)
    canvas.paste(region, (x, y), mask)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x, y, x+w-1, y+h-1), radius, outline=(118, 99, 94), width=1)
    d.line((x+radius+7, y+1, x+w-radius-7, y+1), fill=(146, 119, 97), width=1)


def paste_rounded(canvas, image, xy, radius=10):
    mask = rounded_mask(image.size, radius)
    canvas.paste(image.convert("RGB"), xy, mask)


def project(name, crop, icon_file, preview_file, preview_crop=None):
    # Each scene is a tiny different "view" into the same illustrated world.
    # The surrounding dark ink makes the real preview less jarring in GitHub dark mode.
    canvas = Image.new("RGB", (W, H), INK)
    scene_width = 600
    scene = ImageOps.fit(ART.crop(crop), (scene_width, H), Image.Resampling.LANCZOS, centering=(.5, .52))
    scene = ImageEnhance.Brightness(scene).enhance(.79)
    canvas.paste(scene, (0,0), gradient_mask(scene_width,H,(285,595)))
    # Fine warm edge, without strong shadows or glowing neon accents.
    shadow = Image.new("RGBA", canvas.size)
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((569, 21, 1248, 329), 23, fill=(0,0,0,102))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    canvas = Image.alpha_composite(canvas.convert("RGBA"),shadow).convert("RGB")
    frame_x, frame_y, fw, fh = 535, 25, 705, 300
    glass_frame(canvas, (frame_x, frame_y, fw, fh))
    preview = Image.open(ROOT / preview_file).convert("RGB")
    if preview_crop:
        preview = preview.crop(preview_crop)
    # Preserve the real project content. A very light warm tint softens white
    # page chrome against the surrounding dark profile.
    inner_w, inner_h = fw-26, fh-26
    if name == "postcard-portfolio":
        # The portfolio identity artwork includes a footer; don't crop it.
        preview = ImageOps.contain(preview, (inner_w, inner_h), Image.Resampling.LANCZOS)
    else:
        preview = ImageOps.fit(preview, (inner_w, inner_h), Image.Resampling.LANCZOS, centering=(.5, .54))
    preview = Image.blend(preview, Image.new("RGB", preview.size, (40,34,46)), .14)
    paste_rounded(canvas, preview,
      (frame_x+13+(inner_w-preview.width)//2,frame_y+13+(inner_h-preview.height)//2), 10)

    icon = Image.open(ROOT / icon_file).convert("RGBA").resize((108,108),Image.Resampling.LANCZOS)
    # Small translucent shelf around the native project icon, not a clickable facade.
    ix, iy=41, H-137
    glass_frame(canvas,(ix-7,iy-7,122,122),radius=27)
    canvas.paste(icon,(ix,iy),icon.getchannel("A"))
    out=canvas.convert("RGBA")
    out.putalpha(rounded_mask(out.size,19))
    out.save(ROOT / (name + ".webp"), quality=92, method=6)


project("postcard-portfolio", (1110, 195, 1820, 655), "portfolio.png", "portfolio-preview.png", (0, 0, 1200, 630))
project("postcard-veyra", (650, 420, 1450, 724), "veyra.png", "veyra-home.png", (260, 390, 2660, 1510))
project("postcard-adobe", (1640, 115, 2172, 655), "adobe-brand-audit.png", "adobe-report.webp", (30, 85, 1170, 545))

# A narrow, unobtrusive visual bookend showing the warm reflection on the pond.
footer = ImageOps.fit(ART.crop((0, 465, 2172, 724)), (W, 130), Image.Resampling.LANCZOS, centering=(.5,.67))
footer = ImageEnhance.Brightness(footer).enhance(.79).convert("RGBA")
footer.putalpha(rounded_mask(footer.size,16))
footer.save(ROOT / "autumn-lake-footer.webp", quality=90, method=6)
