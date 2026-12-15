import zipfile, UnityPy, os

apk_path = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\base.apk"
out_dir = r"C:\Users\Dorp\.gemini\antigravity\brain\c2996d01-e2a7-4f8c-9f27-b101d4d8acfa\scratch\textures"
os.makedirs(out_dir, exist_ok=True)

with zipfile.ZipFile(apk_path, "r") as z:
    # Check all theme config bundles
    theme_bundles = [n for n in z.namelist() if n.startswith("assets/aa/Android/3.73.0/themes-builtin_assets_")]
    for tb in sorted(theme_bundles):
        env = UnityPy.load(z.read(tb))
        texs = []
        for obj in env.objects:
            if obj.type.name == "Texture2D":
                d = obj.read()
                texs.append((d.m_Name, d.m_Width, d.m_Height))
                if any(k in d.m_Name.lower() for k in ["train", "environment", "env"]):
                    img = d.image
                    safe_name = tb.split("/")[-1].replace(".bundle", "") + "__" + d.m_Name + ".png"
                    img.save(os.path.join(out_dir, safe_name))
        print(tb.split("/")[-1], "->", texs)

    # Also check split_config.arm64_v8a.apk contents
split_path = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\split_config.arm64_v8a.apk"
with zipfile.ZipFile(split_path, "r") as zs:
    print("\nsplit_config.arm64_v8a.apk entries:", zs.namelist())
