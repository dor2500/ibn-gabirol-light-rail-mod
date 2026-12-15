import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from bidi.algorithm import get_display

OUT_DIR = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch\mod_textures"
ORIG_DIR = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch\textures"
os.makedirs(OUT_DIR, exist_ok=True)

def make_station_sign(size=512):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = size / 512.0

    # Main modern station sign board (rounded rectangle)
    margin_x = int(28 * s)
    top_y = int(110 * s)
    bot_y = int(420 * s)
    radius = int(32 * s)

    # Outer drop shadow
    draw.rounded_rectangle(
        [margin_x + int(6*s), top_y + int(8*s), size - margin_x + int(6*s), bot_y + int(8*s)],
        radius=radius, fill=(10, 18, 32, 200)
    )
    # Dark navy station body
    draw.rounded_rectangle(
        [margin_x, top_y, size - margin_x, bot_y],
        radius=radius, fill=(18, 34, 64, 255), outline=(235, 242, 250, 255), width=max(2, int(6*s))
    )

    # Dankal Green Line top header bar (Green Line runs along Ibn Gabirol!)
    bar_h = int(64 * s)
    draw.rounded_rectangle(
        [margin_x + int(10*s), top_y + int(10*s), size - margin_x - int(10*s), top_y + int(10*s) + bar_h],
        radius=int(20 * s), fill=(0, 158, 96, 255)
    )

    # Dankal Red & Purple accent stripes at bottom
    stripe_y = bot_y - int(28 * s)
    draw.rectangle([margin_x + int(24*s), stripe_y, size//2 - int(4*s), stripe_y + int(10*s)], fill=(214, 40, 57, 255))
    draw.rectangle([size//2 + int(4*s), stripe_y, size - margin_x - int(24*s), stripe_y + int(10*s)], fill=(138, 43, 226, 255))

    # Load Hebrew bold font
    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
    f_header = ImageFont.truetype(font_path, int(34 * s))
    f_title = ImageFont.truetype(font_path, int(58 * s))
    f_sub = ImageFont.truetype(font_path, int(30 * s))

    # Header text: "דנקל • הקו הירוק"
    t_header = get_display("דנקל • הקו הירוק")
    draw.text((size // 2, top_y + int(42 * s)), t_header, font=f_header, fill=(255, 255, 255, 255), anchor="mm")

    # Main title: "תחנת רכבת קלה"
    t_line1 = get_display("תחנת רכבת קלה")
    draw.text((size // 2, top_y + int(130 * s)), t_line1, font=f_sub, fill=(180, 225, 255, 255), anchor="mm")

    # Station name: "אבן גבירול"
    t_line2 = get_display("אבן גבירול")
    draw.text((size // 2, top_y + int(202 * s)), t_line2, font=f_title, fill=(255, 214, 10, 255), anchor="mm")

    # English subtitle
    draw.text((size // 2, top_y + int(258 * s)), "IBN GABIROL • TLV LIGHT RAIL", font=ImageFont.truetype(font_path, int(20*s)), fill=(220, 230, 245, 255), anchor="mm")

    return img

def reskin_environment(orig_path):
    img = Image.open(orig_path).convert("RGBA")
    w, h = img.size
    px = img.load()

    # Subtle urban light-rail tinting:
    # 1. Top-left (0..w//4, 0..h//2): track/ground -> cooler urban asphalt/concrete look
    # 2. Top-right (w//2..w, 0..h//2): 8x8 color swatches -> keep structure/shading, shift towards silver/white/Dankal green/crimson accents
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            # Top-right swatch grid (train & prop colors)
            if x >= w // 2 and y < h // 2:
                # Calculate cell in 8x8 grid
                cell_w = (w // 2) / 8.0
                cell_h = (h // 2) / 8.0
                cx = int((x - w // 2) / cell_w)
                cy = int(y / cell_h)
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                # Make alternate rows sleek Dankal silver-white, Dankal green, crimson, and dark slate
                if cx in (0, 1):
                    # Silver-white light rail body
                    v = int(min(255, 165 + lum * 90))
                    px[x, y] = (v, v, min(255, v + 5), a)
                elif cx in (2, 3):
                    # Dankal Emerald Green (Green Line - Ibn Gabirol)
                    px[x, y] = (int(15 + lum * 45), int(110 + lum * 135), int(70 + lum * 85), a)
                elif cx in (4, 5):
                    # Dankal Red Line accent
                    px[x, y] = (int(130 + lum * 120), int(25 + lum * 45), int(35 + lum * 55), a)
                else:
                    # Cool metallic slate / window tint
                    v = int(40 + lum * 120)
                    px[x, y] = (v, int(v * 1.03), int(min(255, v * 1.12)), a)
            elif x < w // 4 and y < h // 2:
                # Ground/track area: urban concrete/asphalt grey
                lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                px[x, y] = (int(lum * 0.92), int(lum * 0.94), int(lum * 0.98), a)
    return img

sign_512 = make_station_sign(512)
sign_512.save(os.path.join(OUT_DIR, "station_sign_512.png"))
sign_1024 = make_station_sign(1024)
sign_1024.save(os.path.join(OUT_DIR, "station_sign_1024.png"))

vienna_env = os.path.join(ORIG_DIR, "themes-builtin_assets_vienna_config_196176ce82bfccd0bc0e0cdab892434d__Vienna_environment.png")
reskin_environment(vienna_env).save(os.path.join(OUT_DIR, "vienna_env_dankal.png"))
print("Generated preview textures in", OUT_DIR)
