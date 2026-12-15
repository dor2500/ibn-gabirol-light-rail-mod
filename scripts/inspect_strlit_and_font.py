import zipfile, struct, UnityPy

BASE_APK = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\base.apk"

with zipfile.ZipFile(BASE_APK, "r") as z:
    meta = z.read("assets/bin/Data/Managed/Metadata/global-metadata.dat")
    # Header v31: magic(4), version(4), stringLiteralOffset(4), stringLiteralSize(4), stringLiteralDataOffset(4), stringLiteralDataSize(4)
    magic, ver, sl_off, sl_sz, sld_off, sld_sz = struct.unpack_from("<6I", meta, 0)
    print(f"v{ver}: stringLiteral count={sl_sz//8}, data_size={sld_sz}")
    count = sl_sz // 8
    # Search string literals for localization / crypt / key hints
    for i in range(count):
        length, data_off = struct.unpack_from("<II", meta, sl_off + i * 8)
        s = meta[sld_off + data_off : sld_off + data_off + length]
        if any(k in s for k in [b"HasEncryptedStorage", b"localization_strings_", b"SimpleAES", b"Aes128"]):
            print(f"  strLit[{i}] (len={length}): {s[:160]}")
            # Print nearby string literals!
            for j in range(max(0, i-3), min(count, i+4)):
                if j != i:
                    l2, do2 = struct.unpack_from("<II", meta, sl_off + j * 8)
                    s2 = meta[sld_off + do2 : sld_off + do2 + l2]
                    print(f"    nearby[{j}]: {s2[:100]}")

    # Inspect LilitaOne-Regular SDF
    fb = "assets/aa/Android/3.73.0/fonts-builtin_assets_tmp_lilita_one_regular_c3e5143f3d22e0d3c470483c9ccde7fe.bundle"
    env = UnityPy.load(z.read(fb))
    for obj in env.objects:
        if obj.type.name == "MonoBehaviour":
            t = obj.read_typetree()
            if "m_GlyphTable" in t:
                print("\nTMP_FontAsset:", t["m_Name"])
                print("  m_AtlasWidth x Height:", t["m_AtlasWidth"], "x", t["m_AtlasHeight"])
                print("  m_FaceInfo:", t["m_FaceInfo"])
                print("  sample glyph[0]:", t["m_GlyphTable"][0])
                print("  sample char[0]:", t["m_CharacterTable"][0])
        elif obj.type.name == "Texture2D":
            d = obj.read()
            print("  Font Atlas Texture2D:", d.m_Name, d.m_Width, "x", d.m_Height, d.m_TextureFormat)
