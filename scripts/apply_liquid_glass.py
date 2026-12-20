import pathlib
import re

ROOT = pathlib.Path(".")

# Liquid Glass rang xaritasi (ARGB formatda: 0xAA RRGGBB)
GLASS_COLORS = {
    "windowBackgroundWhite": "#CC0B1320",
    "windowBackgroundGray": "#B309101C",
    "actionBarDefault": "#99111D30",
    "actionBarDefaultSubmenuBackground": "#B80F1929",
    "chat_inBubble": "#A6162438",
    "chat_outBubble": "#B81D4E89",
    "dialogBackground": "#CC0E1726",
    "divider": "#33FFFFFF",
}

# Theme.java ichidagi ARGB int qiymatlarni shaffofroq qilish uchun niqob
ALPHA_KEYS = [
    "actionBarDefault",
    "windowBackgroundWhite",
    "windowBackgroundGray",
    "chat_inBubble",
    "chat_outBubble",
    "dialogBackground",
]

def patch_xml_colors():
    xml_files = list(ROOT.rglob("TMessagesProj/src/main/res/values*/*.xml"))
    changed = 0
    for path in xml_files:
        if "attrs" in path.name or "styles" in path.name:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        original = text
        for name, hex_val in GLASS_COLORS.items():
            pattern = rf'(<color\s+name="{re.escape(name)}"[^>]*>)(#[0-9A-Fa-f]{{6,8}})(</color>)'
            text = re.sub(pattern, rf"\g<1>{hex_val}\g<3>", text)
        if text != original:
            path.write_text(text, encoding="utf-8")
            changed += 1
            print(f"[XML OVERWRITE] {path}")
    print(f"XML o'zgardi: {changed} ta fayl")

def patch_theme_java():
    theme_files = list(ROOT.rglob("TMessagesProj/src/main/java/**/Theme.java"))
    if not theme_files:
        print("[WARN] Theme.java topilmadi")
        return
    for path in theme_files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        original = text

        # key_actionBarDefault / key_chat_outBubble kabi satrlarda 0xFF ni 0xB0 ga almashtirish (faqat mos kalitlar yaqinida)
        for key in ALPHA_KEYS:
            # Masalan: defaultColors.put(key_chat_outBubble, 0xff...);
            pattern = rf'(key_{key}\s*,\s*0x)(?:FF|ff)([0-9A-Fa-f]{{6}})'
            text = re.sub(pattern, r"\g<1>B0\2", text)

        # Shisha chegara / overlay uchun yordamchi konstantani faqat bir marta qo'shish
        marker = "public static final int LIQUID_GLASS_ALPHA = 0xB0;"
        if marker not in text and "public class Theme" in text:
            text = text.replace(
                "public class Theme {",
                f"public class Theme {{\n    {marker}",
                1,
            )

        if text != original:
            path.write_text(text, encoding="utf-8")
            print(f"[JAVA OVERWRITE] {path}")
        else:
            print(f"[NO MATCH] {path} (kalitlar boshqa nomda bo'lishi mumkin)")

if __name__ == "__main__":
    patch_xml_colors()
    patch_theme_java()
