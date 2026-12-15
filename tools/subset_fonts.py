#!/usr/bin/env python3
"""ساخت فونت‌های res/font از منابع رسمی google/fonts (همه OFL 1.1).

نیاز: pip install fonttools
اجرا:  python3 tools/subset_fonts.py   (خروجی: app/src/main/res/font/)

- Vazirmatn و Noto Naskh Arabic متغیرند؛ وزن‌های لازم به فونت ثابت تبدیل می‌شوند
  (minSdk 24 فونت متغیر را درست پشتیبانی نمی‌کند) و به محدوده‌های عربی/فارسی/لاتین پایه
  محدود می‌شوند. همه‌ی ویژگی‌های چیدمان (GSUB/GPOS) حفظ می‌شود.
- Amiri Quran دست‌نخورده کپی می‌شود (کوچک است و نباید ریسک خرابی علائم قرآنی را پذیرفت).
"""
import os, shutil, urllib.request, hashlib
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

REV = "97b86ff6f36da243cc5de16185f9e82eebec2970"  # google/fonts main در ۲۰۲۶-۱۲-۱۴
BASE = f"https://raw.githubusercontent.com/google/fonts/{REV}/ofl"
SRC = {
    "vazirmatn": ("vazirmatn/Vazirmatn%5Bwght%5D.ttf", "696249a2c74b39ffdef55de4df2809c5b639d3ff80d618d8160a095d2fd49dca"),
    "amiri": ("amiriquran/AmiriQuran-Regular.ttf", "e2a47644762d16bdfb6d33e0d8db8c6ff30beae84150ef5a705316bbd829455c"),
    "naskh": ("notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf", "67b5a525a661b607971fbd3f96a81b89d3a768e74534fca84f18ac97e6fab72f"),
}
UNICODES = ("U+0000-007F,U+00A0-00BB,U+00D7,U+00F7,U+0600-06FF,U+0750-077F,U+08A0-08FF,"
            "U+200B-200F,U+2010-2027,U+202A-202E,U+2066-2069,U+25CC,U+FB50-FDFF,U+FE70-FEFF")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", ".cache", "fonts")
OUT = os.path.join(ROOT, "app", "src", "main", "res", "font")


def fetch(key):
    path, sha = SRC[key]
    os.makedirs(CACHE, exist_ok=True)
    local = os.path.join(CACHE, key + ".ttf")
    if not os.path.exists(local):
        urllib.request.urlretrieve(f"{BASE}/{path}", local)
    got = hashlib.sha256(open(local, "rb").read()).hexdigest()
    assert got == sha, f"{key}: sha256 mismatch {got}"
    return local


def static_subset(src, wght, out):
    font = instancer.instantiateVariableFont(TTFont(src), {"wght": wght}, updateFontNames=True)
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.hinting = False
    opts.drop_tables += ["STAT", "DSIG"]
    s = subset.Subsetter(opts)
    s.populate(unicodes=subset.parse_unicodes(UNICODES))
    s.subset(font)
    font.save(out)
    print(out, os.path.getsize(out))


def main():
    os.makedirs(OUT, exist_ok=True)
    v, n = fetch("vazirmatn"), fetch("naskh")
    for w, name in [(400, "regular"), (500, "medium"), (700, "bold")]:
        static_subset(v, w, os.path.join(OUT, f"vazirmatn_{name}.ttf"))
    for w, name in [(400, "regular"), (600, "semibold")]:
        static_subset(n, w, os.path.join(OUT, f"noto_naskh_arabic_{name}.ttf"))
    shutil.copy(fetch("amiri"), os.path.join(OUT, "amiri_quran.ttf"))


if __name__ == "__main__":
    main()
