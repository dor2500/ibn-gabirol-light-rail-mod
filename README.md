# תחנת רכבת קלה אבן גבירול (Ibn Gabirol Light Rail Mod)

מוד מותאם אישית למשחק **Subway Surfers (גרסה 3.73.0)** בהשראת **הרכבת הקלה בתל אביב (דנקל – הקו הירוק, תחנת אבן גבירול)**.

## טריילר עם קריינות בעברית (Hebrew TTS Trailer)
🎬 [צפו/הורידו את טריילר גרסה 2.0 בעברית (MP4)](media/IbnGabirol_Trailer_HE_v2.mp4) — זמין גם בלשונית **Releases (`v2.0.0`)**.

## תמונות מתוך המשחק עצמו (In-Game Screenshots)

| מסך הפתיחה – תחנת אבן גבירול | ריצה בין רכבות הקו הירוק (דנקל) |
| :---: | :---: |
| ![In-Game Station Sign](images/ingame_station_sign.png) | ![In-Game Dankal Run](images/ingame_dankal_run.png) |

## תמונות לפני ואחרי (Textures Before & After)

### שלט התחנה בפתיחת המשחק
| לפני (מקורי) | אחרי (תחנת אבן גבירול – דנקל) |
| :---: | :---: |
| ![Original Train Start](images/orig_train_start.png) | ![Ibn Gabirol Station Sign](images/station_sign_512.png) |

### פלטת הרכבות והמסילה (`Environment Atlas`)
| לפני (מקורי) | אחרי (צבעי דנקל והקו הירוק) |
| :---: | :---: |
| ![Original Environment](images/orig_environment.png) | ![Dankal Light Rail Environment](images/vienna_env_dankal.png) |

---

## מה כלול במוד?
1. **שינוי שם האפליקציה באנדרואיד** ל-`תחנת רכבת קלה אבן גבירול` (באמצעות עריכת `resources.arsc`).
2. **עיצוב מחדש של שלטי ההתחלה (`*_train_start`) וטקסטורות הרכבות והמסילה (`*_environment`)** ב-6 באנדלי העיצוב (`vienna`, `subwaycityxmas`, `northpolenight`, `subwaycityfloorislava`, `subwaycityplantinvasion`, `cosmiccrossroads`).
3. **איחוד וחתימה ל-APK עצמאי (`arm64-v8a`)** המוכן להתקנה ישירה על מכשירי אנדרואיד מודרניים (כולל `zipalign -p 4` וחתימת `apksigner` v2/v3).

---

## מחקר טכני: מה נדרש לתרגום מלא של טקסט המשחק לעברית?
במהלך בדיקת ה-APK אותרו הממצאים הבאים:
1. **הצפנת קבצי השפה (`SYBO.Core.Crypt`)**:
   - קבצי המחרוזות (`sybo.localization-builtin_assets_localization_strings_*.bundle`) מוצפנים באמצעות `Aes128CounterMode` / `EncryptedCTRStream` / `SimpleAES` (`"HasEncryptedStorage": true` ב-`global-metadata.dat`).
   - מפתח ההצפנה מקומפל בתוך ספריית ה-IL2CPP הנייטיבית (`libil2cpp.so`), ולכן נדרש חילוץ המפתח (למשל בעזרת `Il2CppDumper` + `Ghidra`) כדי לפענח ולהצפין מחדש את קובץ ה-JSON.
2. **תמיכה בגופנים עבריים (`TextMeshPro SDF`)**:
   - נכסי הגופנים במשחק (`LilitaOne-Regular SDF`, `TitanOne-Regular SDF`) הם אטלסים בגודל `1024x1024` (Alpha8) המכילים **0 תווים בעברית** (167 תווים לטיניים בלבד).
   - ניתן להזריק תווים עבריים (`U+05D0–U+05EA`) ל-`m_GlyphTable` ו-`m_CharacterTable` באמצעות `UnityPy`, ולסדר כיווניות RTL עם `python-bidi`.

---

## מבנה הפרויקט
- `scripts/build_textures.py` — יצירת שלט התחנה בעברית וצביעה מחדש של אטלס הרכבות והמסילה.
- `scripts/build_mod_apk.py` — עדכון `resources.arsc`, הזרקת הטקסטורות לבאנדלים ואיחוד ספריות `arm64-v8a`.
- `scripts/inspect_*.py` — סקריפטים לבדיקת באנדלים, גופנים ומטא-דאטה של Unity/IL2CPP.
