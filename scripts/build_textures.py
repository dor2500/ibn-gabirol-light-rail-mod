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

    margin_x = int(28 * s)
    top_y = int(110 * s)
    bot_y = int(420 * s)
    radius = int(32 * s)

    draw.rounded_rectangle(
        [margin_x + int(6*s), top_y + int(8*s), size - margin_x + int(6*s), bot_y + int(8*s)],
        radius=radius, fill=(10, 18, 32, 200)
    )
    draw.rounded_rectangle(
        [margin_x, top_y, size - margin_x, bot_y],
        radius=radius, fill=(18, 34, 64, 255), outline=(235, 242, 250, 255), width=max(2, int(6*s))
    )

    bar_h = int(64 * s)
    draw.rounded_rectangle(
        [margin_x + int(10*s), top_y + int(10*s), size - margin_x - int(10*s), top_y + int(10*s) + bar_h],
        radius=int(20 * s), fill=(0, 158, 96, 255)
    )

    stripe_y = bot_y - int(28 * s)
    draw.rectangle([margin_x + int(24*s), stripe_y, size//2 - int(4*s), stripe_y + int(10*s)], fill=(214, 40, 57, 255))
    draw.rectangle([size//2 + int(4*s), stripe_y, size - margin_x - int(24*s), stripe_y + int(10*s)], fill=(138, 43, 226, 255))

    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    f_header = ImageFont.truetype(font_path, int(34 * s))
    f_title = ImageFont.truetype(font_path, int(58 * s))
    f_sub = ImageFont.truetype(font_path, int(30 * s))

    draw.text((size // 2, top_y + int(42 * s)), get_display("דנקל • הקו הירוק"), font=f_header, fill=(255, 255, 255, 255), anchor="mm")
    draw.text((size // 2, top_y + int(130 * s)), get_display("תחנת רכבת קלה"), font=f_sub, fill=(180, 225, 255, 255), anchor="mm")
    draw.text((size // 2, top_y + int(202 * s)), get_display("אבן גבירול"), font=f_title, fill=(255, 214, 10, 255), anchor="mm")
    draw.text((size // 2, top_y + int(258 * s)), "IBN GABIROL • TLV LIGHT RAIL", font=ImageFont.truetype(font_path, int(20*s)), fill=(220, 230, 245, 255), anchor="mm")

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
    """Turn dark fence into yellow/amber Ibn Gabirol light-rail construction barrier."""
    img = orig_img.convert("RGBA")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            # Diagonal hazard stripe pattern (yellow & dark charcoal)
            if ((x + y) // 24) % 2 == 0:
                px[x, y] = (int(220 + lum * 35), int(165 + lum * 45), int(15 + lum * 25), a)
            else:
                px[x, y] = (int(45 + lum * 40), int(48 + lum * 40), int(55 + lum * 40), a)
    return img

def reskin_tel_aviv_inspector(orig_img):
    """Turn red Santa Guard suit into Tel Aviv Municipal / Dankal Navy-Blue Inspector."""
    img = orig_img.convert("RGBA")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            # Detect red coat/hat pixels
            if r > 110 and r > g * 1.6 and r > b * 1.6:
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                # Navy blue inspector uniform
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

            # 1. Top-right 8x8 swatch grid (train & building colors)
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
                    # Tel Aviv Bauhaus Cream / Warm Sandstone
                    px[x, y] = (int(195 + lum * 55), int(185 + lum * 55), int(160 + lum * 55), a)
                else:
                    # Sleek Dark Slate / Tinted Tram Windows
                    v = int(42 + lum * 105)
                    px[x, y] = (v, int(v * 1.05), int(min(255, v * 1.15)), a)

            # 2. Top-left ground/tracks: Tel Aviv sunny concrete & urban grey asphalt (remove blue/purple snow!)
            elif x < w // 4 and y < h // 2:
                lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                # Warm Tel Aviv sidewalk/asphalt grey
                px[x, y] = (min(255, int(lum * 1.02 + 18)), min(255, int(lum * 1.00 + 16)), min(255, int(lum * 0.94 + 10)), a)

            # 3. Left-bottom wood/wall panels -> Tel Aviv Bauhaus white-cream plaster
            elif x < w // 2 and h // 2 <= y < int(h * 0.87):
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                px[x, y] = (int(195 + lum * 55), int(186 + lum * 55), int(165 + lum * 50), a)

            # 4. In SubwayCityXmas, replace colorful Christmas string lights (x>=w//2, 256..330) with warm Tel Aviv streetlights
            elif is_xmas and x >= w // 2 and int(h * 0.49) <= y <= int(h * 0.65):
                lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                px[x, y] = (min(255, int(lum * 1.15)), min(255, int(lum * 1.05)), int(lum * 0.75), a)

    return img

if __name__ == "__main__":
    sign_512 = make_station_sign(512)
    sign_512.save(os.path.join(OUT_DIR, "station_sign_512.png"))
    make_tel_aviv_skybox().save(os.path.join(OUT_DIR, "tel_aviv_skybox.png"))
    print("Preview textures updated.")
