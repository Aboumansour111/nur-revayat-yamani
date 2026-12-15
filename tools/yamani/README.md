# استخراج تفسیرهای سید احمدالحسن ع

از ریشه‌ی مخزن اجرا شود:

1. `mkdir -p tools/yamani/work/src && cd tools/yamani/work && curl -sL https://api.alquran.cloud/v1/quran/quran-simple-clean -o simple.json && cd -`
2. `python3 tools/yamani/scrape.py 96 97 93 99 101 102 100 103 104 105 107 28 30 31 33 38 32 34 25 26 27 29`
3. `python3 tools/yamani/build_yamani.py` ← `tools/data/yamani_units.json` و `docs/yamani_review.json`

روش: کتاب‌ها به «پرسش n» بریده می‌شوند (عربی «السؤال/ n» ↔ فارسی «پرسش n»، همان شماره)؛
متن پرسش (بی‌پاورقی) با متن ساده‌ی قرآن (Tanzil simple-clean از alquran.cloud) واژه‌به‌واژه
تطبیق داده می‌شود (دست‌کم ۵ واژه‌ی پیاپی، با حذف حرکات و حروف عله). فرمول‌های رایج
(بسمله، الحمد لله رب العالمین، السلام علی من اتبع الهدی، ...) کنار گذاشته می‌شوند.
پرسش‌هایی که آیه فقط در پاسخشان آمده، در `docs/yamani_review.json` برای بازبینی‌اند.
