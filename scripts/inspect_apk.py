import zipfile, json

apk_path = r"C:\Users\Dorp\Desktop\com.kiloo.subwaysurf_3.73.0-99100_2arch_b1dfeca6e5db362ecbd669c0ca84afc1_apkmirror.com\base.apk"
with zipfile.ZipFile(apk_path, "r") as z:
    names = z.namelist()
    print("Total entries:", len(names))
    
    # Check train / rail / subway / city bundles
    train_bundles = [n for n in names if any(k in n.lower() for k in ["train", "wagon", "metro", "tram", "rail", "city", "track", "runtimesettings", "localization"])]
    print(f"\nMatching bundles ({len(train_bundles)}):")
    for b in sorted(train_bundles)[:60]:
        print(" ", b)
    if len(train_bundles) > 60:
        print(f"  ... and {len(train_bundles) - 60} more")

    # Check data.unity3d or other Data files
    data_files = [n for n in names if n.startswith("assets/bin/Data/") and "/" not in n[len("assets/bin/Data/"):]]
    print("\nTop-level assets/bin/Data/:", data_files)

    # Search catalog.json fast
    cat_raw = z.read("assets/aa/catalog.json").decode("utf-8", errors="replace")
    print("\ncatalog.json len:", len(cat_raw))
    for kw in ["LocalizationRuntimeSettings", "sybo.localization", "localization_strings"]:
        idx = cat_raw.find(kw)
        print(f"catalog.json find '{kw}':", idx)
        if idx != -1:
            print("  snippet:", cat_raw[max(0, idx-80):idx+180])
