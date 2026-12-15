import os
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display

OUT_DIR = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch\mod_textures"
ORIG_DIR = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch\textures"
os.makedirs(OUT_DIR, exist_ok=True)

def make_station_sign(size=512):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = size / 512.0

    margin_x = int(24 * s)
    top_y = int(105 * s)
    bot_y = int(425 * s)
    radius = int(32 * s)

    draw.rounded_rectangle(
        [margin_x + int(6*s), top_y + int(8*s), size - margin_x + int(6*s), bot_y + int(8*s)],
        radius=radius, fill=(10, 18, 32, 210)
    )
    draw.rounded_rectangle(
        [margin_x, top_y, size - margin_x, bot_y],
        radius=radius, fill=(18, 30, 58, 255), outline=(240, 245, 252, 255), width=max(2, int(6*s))
    )

    # Split Dankal Green & Red top header bar
    bar_h = int(60 * s)
    draw.rounded_rectangle(
        [margin_x + int(10*s), top_y + int(10*s), size - margin_x - int(10*s), top_y + int(10*s) + bar_h],
        radius=int(18 * s), fill=(0, 158, 96, 255)
    )

    # Bottom Red + Purple + Orange South TLV stripes
    stripe_y = bot_y - int(26 * s)
    w_inner = size - 2 * margin_x - int(48 * s)
    x0 = margin_x + int(24 * s)
    draw.rectangle([x0, stripe_y, x0 + w_inner // 3 - 4, stripe_y + int(10*s)], fill=(214, 40, 57, 255))
    draw.rectangle([x0 + w_inner // 3 + 2, stripe_y, x0 + 2 * w_inner // 3 - 2, stripe_y + int(10*s)], fill=(255, 159, 28, 255))
    draw.rectangle([x0 + 2 * w_inner // 3 + 4, stripe_y, x0 + w_inner, stripe_y + int(10*s)], fill=(138, 43, 226, 255))

    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    f_header = ImageFont.truetype(font_path, int(30 * s))
    f_sub = ImageFont.truetype(font_path, int(30 * s))
    f_title = ImageFont.truetype(font_path, int(46 * s))
    f_eng = ImageFont.truetype(font_path, int(18 * s))

    draw.text((size // 2, top_y + int(40 * s)), get_display("דנקל • הקו האדום והירוק"), font=f_header, fill=(255, 255, 255, 255), anchor="mm")
    draw.text((size // 2, top_y + int(118 * s)), get_display("תחנת רכבת קלה אבן גבירול"), font=f_sub, fill=(180, 225, 255, 255), anchor="mm")
    draw.text((size // 2, top_y + int(192 * s)), get_display("דרום ת״א • פלורנטין"), font=f_title, fill=(255, 214, 10, 255), anchor="mm")
    draw.text((size // 2, top_y + int(256 * s)), "LEVINSKY • FLORENTIN • IBN GABIROL", font=f_eng, fill=(225, 235, 248, 255), anchor="mm")

    return img

def make_florentin_graffiti(w=512, h=220, variant=1):
    """South Tel Aviv / Florentin street art graffiti texture."""
    img = Image.new("RGBA", (w, h), (28, 32, 46, 255))
    draw = ImageDraw.Draw(img)
    # Street-art spray paint blocks
    colors = [(0, 158, 96, 255), (214, 40, 57, 255), (255, 183, 3, 255), (58, 134, 255, 255)]
    for i, c in enumerate(colors):
        x0 = i * (w // 4)
        draw.rectangle([x0, 0, x0 + w // 4, h], fill=c)
    draw.rounded_rectangle([16, 16, w - 16, h - 16], radius=24, fill=(18, 24, 42, 230), outline=(255, 214, 10, 255), width=5)

    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    f_big = ImageFont.truetype(font_path, 48)
    f_small = ImageFont.truetype(font_path, 28)
    if variant == 1:
        draw.text((w // 2, 82), get_display("פלורנטין • דרום ת״א"), font=f_big, fill=(255, 214, 10, 255), anchor="mm")
        draw.text((w // 2, 152), get_display("שוק לוינסקי • אלנבי"), font=f_small, fill=(160, 235, 200, 255), anchor="mm")
    else:
        draw.text((w // 2, 82), get_display("אבן גבירול • דנקל"), font=f_big, fill=(0, 225, 140, 255), anchor="mm")
        draw.text((w // 2, 152), get_display("תחנה מרכזית • הקו האדום"), font=f_small, fill=(255, 190, 110, 255), anchor="mm")
    return img

def make_tel_aviv_skybox(w=4, h=128):
    """Sunny Tel Aviv Mediterranean blue sky with warm golden horizon."""
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        if t < 0.65:
            u = t / 0.65
            r = int(45 + u * (135 - 45))
            g = int(145 + u * (206 - 145))
            b = int(235 + u * (248 - 235))
        else:
            u = (t - 0.65) / 0.35
            r = int(135 + u * (255 - 135))
            g = int(206 + u * (232 - 206))
            b = int(248 + u * (195 - 248))
        for x in range(w):
            px[x, y] = (r, g, b, 255)
    return img

def reskin_tel_aviv_fence(orig_img):
    """Yellow/black South TLV & Ibn Gabirol light-rail construction barrier."""
    img = orig_img.convert("RGBA")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            if ((x + y) // 24) % 2 == 0:
                px[x, y] = (int(220 + lum * 35), int(165 + lum * 45), int(15 + lum * 25), a)
            else:
                px[x, y] = (int(45 + lum * 40), int(48 + lum * 40), int(55 + lum * 40), a)
    return img

def reskin_tel_aviv_inspector(orig_img):
    """Tel Aviv Municipal / Dankal Navy-Blue Inspector."""
    img = orig_img.convert("RGBA")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r > 110 and r > g * 1.6 and r > b * 1.6:
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                px[x, y] = (int(18 + lum * 45), int(52 + lum * 75), int(115 + lum * 120), a)
    return img

def reskin_environment(orig_path, is_xmas=False):
    img = Image.open(orig_path).convert("RGBA")
    w, h = img.size
    px = img.load()

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue

            if x >= w // 2 and y < h // 2:
                cell_w = (w // 2) / 8.0
                cx = int((x - w // 2) / cell_w)
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                if cx in (0, 1):
                    # Dankal Silver-White Light Rail
                    v = int(min(255, 185 + lum * 70))
                    px[x, y] = (v, v, min(255, v + 4), a)
                elif cx in (2, 3):
                    # Dankal Emerald Green (Green Line - Ibn Gabirol)
                    px[x, y] = (int(10 + lum * 45), int(125 + lum * 125), int(75 + lum * 80), a)
                elif cx in (4, 5):
                    # Dankal Red Line (South TLV / Allenby / Levinsky)
                    px[x, y] = (int(150 + lum * 100), int(30 + lum * 45), int(40 + lum * 55), a)
                else:
                    # Florentin warm ochre/terracotta & slate
                    px[x, y] = (int(145 + lum * 85), int(105 + lum * 75), int(75 + lum * 60), a)

            elif x < w // 4 and y < h // 2:
                lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                px[x, y] = (min(255, int(lum * 1.02 + 18)), min(255, int(lum * 1.00 + 16)), min(255, int(lum * 0.94 + 10)), a)

            elif x < w // 2 and h // 2 <= y < int(h * 0.87):
                # South TLV Florentin warm sandstone/terracotta plaster
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                px[x, y] = (int(185 + lum * 65), int(148 + lum * 65), int(112 + lum * 60), a)

            elif is_xmas and x >= w // 2 and int(h * 0.49) <= y <= int(h * 0.65):
                lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                px[x, y] = (min(255, int(lum * 1.15)), min(255, int(lum * 1.05)), int(lum * 0.75), a)

    return img

def badge_app_icon(icon_bytes):
    import io
    img = Image.open(io.BytesIO(icon_bytes)).convert("RGBA")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    # Green Dankal corner pill with "TLV"
    bw, bh = int(w * 0.52), int(h * 0.24)
    draw.rounded_rectangle([w - bw - 4, h - bh - 4, w - 4, h - 4], radius=max(4, bh // 3), fill=(0, 158, 96, 245), outline=(255, 255, 255, 255), width=max(1, w // 48))
    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    f = ImageFont.truetype(font_path, max(8, int(bh * 0.68)))
    draw.text((w - bw // 2 - 4, h - bh // 2 - 4), "TLV", font=f, fill=(255, 214, 10, 255), anchor="mm")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
