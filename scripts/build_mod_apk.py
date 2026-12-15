import os, struct, zipfile, UnityPy
from PIL import Image
from build_textures import make_station_sign, reskin_environment

BASE_APK = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\base.apk"
ARM64_APK = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\split_config.arm64_v8a.apk"
SCRATCH = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch"
ORIG_TEX_DIR = os.path.join(SCRATCH, "textures")
UNALIGNED_APK = os.path.join(SCRATCH, "IbnGabirol_unaligned.apk")

NEW_APP_NAME = "תחנת רכבת קלה אבן גבירול"

def encode_utf8_len(n):
    if n < 0x80:
        return bytes([n])
    return bytes([0x80 | (n >> 8), n & 0xff])

def patch_arsc_app_name(arsc_data, target_str="Subway Surf", new_str=NEW_APP_NAME):
    # ResTable_header: type(2)=2, headerSize(2)=12, size(4), packageCount(4)
    tbl_type, tbl_hsize, tbl_size, pkg_count = struct.unpack_from("<HHII", arsc_data, 0)
    assert tbl_type == 0x0002 and tbl_hsize == 12

    # StringPool starts at offset 12
    sp_off = 12
    sp_type, sp_hsize, sp_size = struct.unpack_from("<HHI", arsc_data, sp_off)
    assert sp_type == 0x0001
    scount, style_count, flags, strings_start, styles_start = struct.unpack_from("<IIIII", arsc_data, sp_off + 8)
    is_utf8 = (flags & (1 << 8)) != 0
    assert is_utf8, "Expected UTF-8 string pool in resources.arsc"

    offsets = list(struct.unpack_from(f"<{scount}I", arsc_data, sp_off + sp_hsize))
    style_offsets = list(struct.unpack_from(f"<{style_count}I", arsc_data, sp_off + sp_hsize + scount * 4))

    str_base = sp_off + strings_start
    str_end = sp_off + (styles_start if style_count > 0 else sp_size)
    old_styles_blob = arsc_data[sp_off + styles_start : sp_off + sp_size] if style_count > 0 else b""

    # Decode all strings raw
    raw_strings = []
    replaced = 0
    for i, off in enumerate(offsets):
        p = str_base + off
        # read u16len
        l1 = arsc_data[p]; p += 1
        if l1 & 0x80:
            l1 = ((l1 & 0x7f) << 8) | arsc_data[p]; p += 1
        # read u8len
        l2 = arsc_data[p]; p += 1
        if l2 & 0x80:
            l2 = ((l2 & 0x7f) << 8) | arsc_data[p]; p += 1
        s_bytes = arsc_data[p:p+l2]
        if s_bytes.decode("utf-8", errors="replace") == target_str:
            new_b = new_str.encode("utf-8")
            u16_len = len(new_str.encode("utf-16-le")) // 2
            entry = encode_utf8_len(u16_len) + encode_utf8_len(len(new_b)) + new_b + b"\x00"
            raw_strings.append(entry)
            replaced += 1
            print(f"Replaced string[{i}] {target_str!r} -> {new_str!r}")
        else:
            raw_strings.append(arsc_data[str_base + off : p + l2 + 1])

    assert replaced > 0, "Target app name not found in resources.arsc!"

    # Rebuild strings data + offsets
    new_offsets = []
    buf = bytearray()
    for entry in raw_strings:
        new_offsets.append(len(buf))
        buf.extend(entry)
    while len(buf) % 4 != 0:
        buf.append(0)

    new_strings_start = sp_hsize + scount * 4 + style_count * 4
    new_styles_start = (new_strings_start + len(buf)) if style_count > 0 else 0
    new_sp_size = new_strings_start + len(buf) + len(old_styles_blob)
    delta = new_sp_size - sp_size

    new_sp = bytearray()
    new_sp.extend(struct.pack("<HHIIIIII", sp_type, sp_hsize, new_sp_size, scount, style_count, flags, new_strings_start, new_styles_start))
    new_sp.extend(struct.pack(f"<{scount}I", *new_offsets))
    if style_count > 0:
        new_sp.extend(struct.pack(f"<{style_count}I", *style_offsets))
    new_sp.extend(buf)
    new_sp.extend(old_styles_blob)

    new_tbl_size = tbl_size + delta
    out = bytearray()
    out.extend(struct.pack("<HHII", tbl_type, tbl_hsize, new_tbl_size, pkg_count))
    out.extend(new_sp)
    out.extend(arsc_data[sp_off + sp_size:])
    print(f"resources.arsc patched: delta={delta} bytes, new total={len(out)} bytes")
    return bytes(out)

def patch_theme_bundle(bundle_bytes, sign_512, sign_1024):
    env = UnityPy.load(bundle_bytes)
    modified = False
    for obj in env.objects:
        if obj.type.name == "Texture2D":
            d = obj.read()
            name = d.m_Name
            if name.endswith("_train_start"):
                new_img = sign_1024 if (d.m_Width == 1024) else sign_512
                if (d.m_Width, d.m_Height) != new_img.size:
                    new_img = new_img.resize((d.m_Width, d.m_Height), Image.LANCZOS)
                d.image = new_img
                d.save()
                modified = True
                print(f"  Patched Texture2D {name} ({d.m_Width}x{d.m_Height})")
            elif name.endswith("_environment"):
                # Save orig to temp or reskin in memory
                orig_img = d.image
                tmp_p = os.path.join(ORIG_TEX_DIR, f"_tmp_{name}.png")
                orig_img.save(tmp_p)
                new_img = reskin_environment(tmp_p)
                d.image = new_img
                d.save()
                modified = True
                print(f"  Reskinned Texture2D {name} ({d.m_Width}x{d.m_Height})")
    if modified:
        return env.file.save(packer="lz4")
    return bundle_bytes

def main():
    sign_512 = make_station_sign(512)
    sign_1024 = make_station_sign(1024)

    theme_prefixes = (
        "assets/aa/Android/3.73.0/themes-builtin_assets_vienna_config_",
        "assets/aa/Android/3.73.0/themes-builtin_assets_subwaycityxmas_config_",
        "assets/aa/Android/3.73.0/themes-builtin_assets_northpolenight_config_",
        "assets/aa/Android/3.73.0/themes-builtin_assets_subwaycityfloorislava_config_",
        "assets/aa/Android/3.73.0/themes-builtin_assets_subwaycityplantinvasion_config_",
        "assets/aa/Android/3.73.0/themes-builtin_assets_cosmiccrossroads_config_",
    )

    with zipfile.ZipFile(BASE_APK, "r") as z_base, \
         zipfile.ZipFile(ARM64_APK, "r") as z_arm, \
         zipfile.ZipFile(UNALIGNED_APK, "w") as z_out:

        for info in z_base.infolist():
            fn = info.filename
            if fn.startswith("META-INF/") or fn == "stamp-cert-sha256":
                continue
            data = z_base.read(fn)
            if fn == "resources.arsc":
                data = patch_arsc_app_name(data)
                z_out.writestr(fn, data, compress_type=zipfile.ZIP_STORED)
            elif fn.startswith(theme_prefixes) and fn.endswith(".bundle"):
                print("Patching bundle:", fn.rsplit("/", 1)[-1])
                data = patch_theme_bundle(data, sign_512, sign_1024)
                z_out.writestr(fn, data, compress_type=info.compress_type)
            else:
                z_out.writestr(fn, data, compress_type=info.compress_type)

        # Merge arm64-v8a native libraries (must be ZIP_STORED for extractNativeLibs=false)
        for info in z_arm.infolist():
            if info.filename.startswith("lib/"):
                print("Adding native lib:", info.filename)
                z_out.writestr(info.filename, z_arm.read(info.filename), compress_type=zipfile.ZIP_STORED)

    print("Wrote unaligned APK:", UNALIGNED_APK)

if __name__ == "__main__":
    main()
