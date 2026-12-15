#!/usr/bin/env bash
# اسکرین‌شات واقعی از اپ روی شبیه‌ساز (فقط برای workflow «screenshots»). نیاز: adb، APK نصب‌شده.
# خروجی (روز): 01-surah-list، 02-surah-virtues (نگه داشتن روی سوره در فهرست)، 03-reading (سرلوح)،
#   04-narrations-sheet (کارت حدیث)، 05-reading-virtues (چیپ «فضیلت سوره» در سرلوح)
# (شب): 06-reading-night، 07-narrations-sheet-night، 08-reading-scrolled-night، 09-surah-list-night،
#   10-surah-virtues-night، 11-sources-tab-night، 12-settings-night؛ (روز) 13-narration-translation، 14-bookmarks،
#   15-reading-translation-on، 16-reading-translation-off
set -euo pipefail
PKG=ir.tafsirrivai.app
OUT=${1:-shots}
mkdir -p "$OUT"
shot() { adb exec-out screencap -p > "$OUT/$1.png"; echo "saved $OUT/$1.png"; }
# مرکز اولین گره‌ی uiautomator که متنش شامل الگو است (اعراب و کشیده نادیده گرفته می‌شوند).
# دیالوگ «… isn't responding» شبیه‌ساز (مثلاً Pixel Launcher) را با «Wait» می‌بندد.
dismiss_anr() {
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null
  adb pull /sdcard/ui.xml /tmp/ui.xml >/dev/null
  local xy
  xy=$(python3 - <<'PY'
import re, xml.etree.ElementTree as ET
nodes = list(ET.parse("/tmp/ui.xml").iter("node"))
if any("isn't responding" in n.get("text", "") for n in nodes):
    for n in nodes:
        if n.get("text", "") == "Wait":
            x1, y1, x2, y2 = map(int, re.findall(r"\d+", n.get("bounds"))); print((x1 + x2) // 2, (y1 + y2) // 2); break
PY
)
  if [ -n "$xy" ]; then echo "ANR dialog: Wait"; adb shell input tap $xy; sleep 2; fi
}
center_of() {
  dismiss_anr >&2
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null
  adb pull /sdcard/ui.xml /tmp/ui.xml >/dev/null
  python3 - "$1" <<'PY'
import re, sys, unicodedata, xml.etree.ElementTree as ET
def norm(s): return "".join(ch for ch in s if not unicodedata.combining(ch) and ch not in "\u0640\u06df\u06e5\u06e6")
pat = norm(sys.argv[1])
for n in ET.parse("/tmp/ui.xml").iter("node"):
    t = norm(n.get("text", "") + " " + n.get("content-desc", ""))
    if pat in t:
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", n.get("bounds")))
        print((x1 + x2) // 2, (y1 + y2) // 2); break
else:
    sys.exit("not found: " + sys.argv[1])
PY
}
adb shell settings put system screen_off_timeout 600000 || true
hold() { read X Y < <(center_of "$1"); adb shell input swipe $X $Y $X $Y 1300; }   # نگه داشتن انگشت
tap()  { read X Y < <(center_of "$1"); adb shell input tap $X $Y; }
adb shell cmd uimode night no
adb shell am start -W -n $PKG/.MainActivity
sleep 12                       # کپی اولیه‌ی دیتابیس
dismiss_anr
shot 01-surah-list
hold "البقرة"                  # فضیلت سوره از فهرست
sleep 4
shot 02-surah-virtues
adb shell input keyevent KEYCODE_BACK
sleep 3
tap "البقرة"
sleep 5
shot 03-reading
# آیه‌ی ۲ بقره: «ذلك الكتاب لا ريب فيه…»
hold "ذَٰلِكَ ٱلْكِتَٰبُ"
sleep 4
shot 04-narrations-sheet
adb shell input keyevent KEYCODE_BACK    # بستن برگه
sleep 3
tap "فضیلت سوره"                # چیپ زیر سرلوح
sleep 4
shot 05-reading-virtues
adb shell input keyevent KEYCODE_BACK
sleep 3
adb shell cmd uimode night yes
sleep 6
shot 06-reading-night
hold "ذَٰلِكَ ٱلْكِتَٰبُ"
sleep 4
shot 07-narrations-sheet-night
adb shell input keyevent KEYCODE_BACK
sleep 2
adb shell input swipe 540 1800 540 700 700  # اسکرول تا نوار بالا و پیشرفت دیده شود
sleep 3
shot 08-reading-scrolled-night
adb shell input keyevent KEYCODE_BACK    # بازگشت به فهرست (کارت «ادامهٔ خواندن» حالا بقره را نشان می‌دهد)
sleep 4
shot 09-surah-list-night
hold "آل عمران"
sleep 4
shot 10-surah-virtues-night
adb shell input keyevent KEYCODE_BACK
sleep 3
tap "منابع"
sleep 3
shot 11-sources-tab-night
tap "تنظیمات"
sleep 3
shot 12-settings-night
adb shell cmd uimode night no
sleep 4
tap "فهرست"
sleep 3
tap "الفاتحة"
sleep 5
# آیه‌ی ۲ فاتحه: روایت با ترجمه‌ی فارسی؛ نشانک بزن و برگه را بالا بکش تا ترجمه دیده شود
hold "ٱلْحَمْدُ لِلَّهِ"
sleep 4
tap "نشانک"
sleep 2
adb shell input swipe 540 2000 540 700 800
sleep 3
shot 13-narration-translation
adb shell input keyevent KEYCODE_BACK    # بستن برگه
sleep 3
# به‌جای بازگشت دوم (که در اجرای قبلی صفحه را نامعلوم گذاشت) اپ را از نو باز می‌کنیم؛
# نشانک در SharedPreferences مانده است. صفحه‌ی آغاز = فهرست با نوار پایین.
adb shell am force-stop $PKG
sleep 2
adb shell am start -W -n $PKG/.MainActivity
sleep 6
adb shell uiautomator dump /sdcard/ui.xml >/dev/null && adb pull /sdcard/ui.xml "$OUT/ui-before-14.xml" >/dev/null || true
tap "نشانک"
sleep 3
shot 14-bookmarks
# ترجمه‌ی فولادوند زیر آیه‌ها (پیش‌فرض روشن، در تصویر ۰۳ هم دیده می‌شود)؛ خاموش کردن با دکمه‌ی «ترجمه» در نوار بالا
tap "فهرست"
sleep 3
tap "الفاتحة"
sleep 5
shot 15-reading-translation-on
tap "ترجمه روشن"
sleep 2
shot 16-reading-translation-off
tap "ترجمه خاموش"
sleep 1
