تو برنامه‌نویس ارشد اندروید هستی و ادامه ساخت این پروژه با توئه.

مخزن: https://github.com/Aboumansour111/tafsir-rivai-android (شاخه main، عمومی)
اول این فایل‌ها رو بخون: README.md، docs/PROGRESS.md، docs/DATA_SOURCES.md

هدف اپ
یه اپ اندروید فارسی که متن کامل قرآن رو نشون میده. کاربر انگشتش رو روی هر آیه نگه می‌داره و یه برگه باز میشه با روایات اهل بیت (ع) درباره همون آیه، از تفاسیر روایی. نسخه اول: البرهان (بحرانی) و تفسیر قمی. بعداً نور الثقلین و بقیه.

قوانین ثابت
• کاملاً غیرتجاری: هیچ تبلیغ، SDK تبلیغاتی، پرداخت، آنالیتیکس یا ردیاب نباشه.
• Kotlin + Jetpack Compose، minSdk 24، targetSdk 35، کاملاً راست‌به‌چپ.
• آفلاین. حجم APK تا حد ممکن کم (هدف زیر ۲۵ مگ).
• ساخت فقط با GitHub Actions. هیچ keystore، رمز یا کلیدی داخل مخزن نره؛ فقط GitHub Secrets.
• کامیت‌های کوچک و جدا. هیچ فایلی رو بدون اجازه پاک نکن.
• بعد از هر کامیت docs/PROGRESS.md و در صورت نیاز همین فایل رو به‌روز کن.
• متن قرآن از Tanzil بدون هیچ تغییری. متن روایات رو ویرایش یا خلاصه نکن؛ فقط HTML رو تمیز کن.
• صفحه «منابع» با نام Tanzil.net، altafsir.com (مؤسسه آل‌البیت)، ThaqalaynTafsirData و مجوز فونت‌ها.
• جواب‌ها و متن رابط کاربری فارسی.

داده
• تفسیرها: https://raw.githubusercontent.com/narmafraz/ThaqalaynTafsirData/main/ar.burhan/{1..114}.json و همین برای ar.qummi
  قالب: {"edition","surah","blocks":[html...],"ayahs":[{"ayah":n,"block":i}]}. چند آیه ممکنه به یه block اشاره کنن؛ تو برگه بگو «این روایات درباره آیات x تا y است».
• یه اسکریپت tools/build_db.py بنویس که این‌ها و متن Tanzil رو بگیره و یه SQLite بسازه (surah، ayah، tafsir_source، tafsir_block، ayah_block، و FTS برای جستجو). این اسکریپت توی workflow اجرا بشه و خروجی بره توی assets؛ خود دیتابیس کامیت نشه.
• هر روایت رو جدا کن (پاراگراف‌هایی که با شماره مثل «268/ [1]-» شروع میشن) تا تو برگه به‌شکل کارت جدا نمایش داده بشن، با نام منبع اولیه (مثلاً «العیاشی»، «محمد بن یعقوب») اگه اول متن اومده.

طراحی (مهم‌ترین بخش؛ باید کاملاً با اپ‌های قرآن بازار فرق داشته باشه)
اپ‌های رایج سبز و طلایی‌ان، با قاب اسلیمی، گنبد، تذهیب شلوغ و دکمه‌های براق. هیچ‌کدوم از این‌ها رو استفاده نکن.
جهت پیشنهادی: «نسخه خطی مدرن»
• پس‌زمینه کاغذی گرم و مات (نه سفید خالص)، متن به رنگ جوهر تیره‌ی آبی‌مشکی، و فقط یه رنگ تأکیدی: قرمز شنگرفی که تو نسخه‌های خطی برای سرفصل‌ها به کار می‌رفت. حالت شب: کاغذ تیره‌ی زغالی با جوهر کرم.
• تایپوگرافی بزرگ و نفس‌دار. نام سوره خیلی بزرگ و ساده، نه داخل کادر تزئینی. شماره آیه به‌شکل یه نقطه یا دایره‌ی کوچک شنگرفی، نه گل‌های تذهیب.
• فهرست سوره‌ها مثل فهرست یه کتاب: خط‌های نازک، شماره، نام، تعداد آیات، و یه نوار کوچک که نشون میده چند روایت برای اون سوره هست.
• برگه روایات: از پایین بالا میاد، مثل یه برگه کاغذ روی کتاب. بالاش آیه کوتاه‌شده، زیرش «چیپ» منابع (البرهان، قمی) با تعداد روایت. هر روایت یه کارت با حاشیه‌ی شنگرفی سمت راست، سلسله سند کم‌رنگ‌تر و کوچک‌تر، و متن حدیث پررنگ‌تر.
• نشانگر کوچک کنار آیه‌هایی که روایت دارن، تا کاربر بدونه کجا نگه داره.
• انیمیشن‌ها آرام و کم. بدون سایه‌های سنگین؛ فقط خط و فاصله.
• فونت رابط: Vazirmatn. فونت قرآن: یه فونت آزاد مثل Amiri Quran. فونت روایات: یه فونت نسخ خوانا با مجوز آزاد.
• اگه پیشنهاد بهتری داری که همین‌قدر متفاوت باشه، اول توضیح بده و بعد پیاده کن.

مراحل (هر مرحله یه یا چند کامیت کوچک)
۱. tools/build_db.py و تست اینکه همه‌ی ۶۲۳۶ آیه و همه‌ی blockها درست وصل شدن.
۲. اسکلت پروژه Compose + workflow بیلد debug APK به‌عنوان artifact.
۳. تم و تایپوگرافی طبق بخش طراحی.
۴. فهرست سوره‌ها، صفحه خواندن، نگه داشتن روی آیه ← برگه روایات.
۵. صفحه منابع، تنظیمات (حالت شب، اندازه قلم)، نشانک، ادامه از آخرین آیه.
۶. جستجو در آیات و روایات.
۷. workflow نسخه release با امضا از Secrets.

بعد از هر مرحله کوتاه گزارش بده چی انجام شد، لینک کامیت، و قدم بعدی.


---

## وضعیت فعلی / Current state (به‌روز: ۲۰۲۶-۱۲-۱۴، بعد از ۴٫۵ (بخش اصلی) و مرحله ۵)

> **توجه: بخش «طراحی» بالای این فایل (نسخه‌ی خطی مدرن، بدون طلایی/قاب) لغو شده است.** قانون طراحی معتبر همان «قوانین زبان طراحی» در همین بخش است.

**انجام‌شده / Done:** مراحل ۱–۵ (۵ = منابع، تنظیمات، نشانک)، ترجمه‌ی فارسی البرهان (۴٫۵، جلدهای ۲–۹، ۳٬۹۹۹ روایت)، بازطراحی ۴٫۱، **۴٫۲ فضایل سوره** (جدول `surah_virtue` از بخش «فضلها»ی البرهان؛ برگه‌ی `VirtuesSheet` با نگه داشتن روی نام سوره در فهرست یا سرلوح) و **۴٫۳ بازطراحی ترکیبی تذهیب + لوکس مدرن** و **۴٫۴ بازطراحی نئوپرشین مدرن فلت** (جایگزین ۴٫۳). جزئیات، SHAها و نتیجه‌ی CI: `docs/PROGRESS.md`.

**نقشه‌ی کد / Code map** (`app/src/main/java/ir/tafsirrivai/app/`):
- `MainActivity.kt` — ناوبری state-based: `tab` (۰ فهرست، ۱ نشانک، ۲ تنظیمات، ۳ منابع)، `openSurah`/`openAyah`، `virtueSurah`؛ `AnimatedContent` با لغزش RTL؛ نوار وضعیت با آیکون روشن.
- `QuranDb.kt` — `surahs()` (با `virtueCount`)، `ayahs()`، `narrations()` (+ `translation`/`translationLabel`)، `virtues()`، `translationSources()`، `tafsirCounts()`، `ayahsByIds()`؛ `AppSettings.kt` (حالت نمایش، اندازه‌ی قلم)، `Bookmarks.kt` (نشانک)؛ `ReadingPrefs.kt` — آخرین سوره/آیه (SharedPreferences)؛ `QuranMeta.kt` — `juzOf`.
- `ui/theme/` — `TafsirTheme.colors.*` (paper, ink…, vermilion, gold, goldBright, goldText, lapis, lapisDeep, turquoise, onLapis, cartouche, cartoucheInk, bronze, shadow)، `TafsirTheme.type.*`.
- `ui/components/Illumination.kt` — تذهیب برداری: `drawSarlowh`, `cartouchePath`, `drawShamseh`, `scallopPath`, `starPath`, `archPath`, `leafPath`, `drawEslimi`, `gerehLatticePath`/`drawGerehLattice`, `PageBorder`, `GoldRule`, `BarIcon`/`drawBarIcon`؛ `Ornament.kt` — `paperBackground()`, `khatamPath()` (+ قدیمی‌های بی‌استفاده)؛ `Components.kt` — `AyahNumberMarker` (شمسه)، `ayahParagraph`، `Sarlowh` (تذهیب + `onShowVirtues`)، `SurahNumberBadge`، `VirtueBadge`، `NarrationCard(ref=)`.
- `ui/screens/` — `SurahListScreen` (سرلوح متحرک + پارالاکس، «ادامهٔ خواندن»، کارت سوره با نگه داشتن ← فضایل)، `ReadingScreen` (+`ReadingTopBar`، جدول صفحه، بازگشت به آخرین آیه)، `NarrationSheet`، `VirtuesSheet` (+`GoldHandle`)، `HomeShell` (`HomeBottomBar`، `TabHeader`، `PlaceholderTab` دیگر استفاده نمی‌شود)، `SourcesScreen`، `SettingsScreen`، `BookmarksScreen`.
- داده‌ی فضایل: `tools/extract_burhan_virtues.py` ← `tools/data/burhan_virtues.json` (کامیت‌شده؛ CI به سایت منبع وابسته نیست).
- داده‌ی ترجمه: `tools/extract_burhan_fa.py` ← `tools/data/burhan_fa.json` (کامیت‌شده) ← جدول‌های `translation_source` و `narration_translation` در `build_db.py` (schema_version=3). اجرای دوباره: HTML جلدهای ۲–۹ (`show-book/502512`…`502519`، دومین لینک `library/download/…` هر صفحه، curl با User-Agent مرورگر) و `python3 tools/extract_burhan_fa.py --html V2.html … --html V9.html --burhan-cache tools/.cache/ar.burhan --out tools/data/burhan_fa.json`.
- اسکرین‌شات: Actions ← **screenshots** ← Run workflow؛ `tools/screenshots.sh` (۱۴ تصویر) گره‌ها را با متن روی صفحه پیدا می‌کند («البقرة»، «آل عمران»، آیه‌ی ۲ بقره، «فضیلت سوره»، «منابع»). اگر برچسب‌ها عوض شد، selectorها را به‌روز کن.

**قوانین زبان طراحی / Design rules (از ۲۰۲۶-۱۲-۱۴، مرحله ۴٫۴؛ قانون «تذهیب + لوکس مدرن» ۴٫۳ لغو شد):**
- سبک **«نئوپرشین مدرن فلت»** (شبیه Material You): بلوک‌های رنگی تخت و پررنگ فیروزه‌ای، لاجوردی و شنگرفی ملایم (الهام از کاشی اصفهان)؛ شکل‌های گره‌ی ساده‌شده و تخت (ستاره‌ی هشت‌پر، لوزی، نیم‌دایره، مثلث) به‌عنوان هنر سرصفحه؛ کارت‌های گرد کرم پاستلی؛ کاشی‌های رنگی هندسی برای شماره‌ی سوره؛ نوار پایین مدرن. بدون گرادیان سنگین، بدون طلایی/اسلیمی/شمسه/کادر صفحه.
- رنگ‌های پررنگ فقط در فهرست، سرصفحه‌ها و سرلوح سوره. **صفحه‌ی خواندن آرام**: کاغذ کرم ساده، نشانگر آیه = ستاره‌ی هشت‌پر خطی آرام. برگه‌ی فضایل و کارت‌های حدیث تخت ولی آرام.
- شب: همان پالت، تیره‌تر و کم‌اشباع روی لاجوردی تیره (`#121A33`)؛ کنتراست متن ≥ ۴٫۵:۱.
- کد: `ui/components/NeoFlat.kt` (`drawGirihTiles`، `octagramPath`، `drawFlatStar`، `drawFlatAyahMarker`، `tileTone`، `flatBackground`، `FlatRule`، `FlatHandle`) و رنگ‌های `tile*`/`onTile` در `Color.kt`. نام‌های قدیمی `gold`/`goldBright`/`goldText` مانده‌اند ولی مقدارشان حالا فیروزه‌ای/کرم/فیروزه‌ای تیره است. `Illumination.kt` (تذهیب قدیم) بی‌استفاده مانده است.
- همه‌ی تزئینات با Canvas/Path یا وکتور؛ **هیچ تصویر بیت‌مپی**؛ APK زیر ۲۵ مگ.
- تزئین هرگز زیر یا روی متن آیه/حدیث نیفتد. انیمیشن‌ها ظریف (چرخش آرام ستاره‌های کاشی).
- فونت‌ها ثابت: Vazirmatn (رابط)، Amiri Quran (فقط قرآن)، Noto Naskh Arabic (روایات و نام سوره).
- متن قرآن و روایات هرگز تغییر یا خلاصه نشود. بدون کتابخانه‌ی سنگین جدید. ساخت فقط با GitHub Actions؛ کامیت کوچک از طریق REST API؛ هیچ فایلی بدون اجازه پاک نشود؛ بعد از هر کامیت `docs/PROGRESS.md` به‌روز شود. هیچ‌چیز هنوز روی گوشی واقعی آزمایش نشده — ادعا نکن.

**قدم‌های بعدی / Next steps:** (به‌روز ۲۰۲۶-۱۲-۱۴، بعد از b912294 / 13b6bb6)
- انجام شد: ترجمه‌ی فولادوند (Tanzil) زیر آیه + دکمه‌ی «ترجمه»، البرهان جلد ۹ («n)» و `BOOK_END`)، ترجمه‌ی قمی (`tools/extract_qummi_fa.py`، تطبیق سرآیه)، ترجمه‌ی فضایل (`tools/extract_burhan_virtues_fa.py`)، FTS ترجمه‌ها (`ayah_tr_fts`، `narration_tr_fts`)، workflow `release.yml`. جزئیات و پوشش: `docs/PROGRESS.md`.
- داده‌های ترجمه کامیت‌شده‌اند (`tools/data/*_fa.json` و لاگ‌ها)؛ اجرای دوباره‌ی استخراج به HTML قائمیه نیاز دارد (دومین لینک `library/download/…` هر صفحه، curl با User-Agent مرورگر). خروجی البرهان برای سوره‌های ۱–۸۷ نباید عوض شود.
1. ~~مرحله ۷~~ انجام شد (c5aecb2): Secrets ثبت‌اند، workflow «release» با Run workflow APK امضاشده می‌دهد (گواهی SHA-256 e112bfd4…a1d7). برای نسخه‌ی بعد versionCode/versionName را بالا ببر. مالک APK دیباگ را روی گوشی خودش تست کرده و مشکلی ندیده.
2. پوشش بیشتر ترجمه‌ها بدون حدس (لاگ‌ها: `tools/data/burhan_fa_log.txt`، `qummi_fa_log.txt`، `burhan_virtues_fa_log.txt`).
3. اجازه‌ی کتبی ناشران (کتاب صبح، بنی‌الزهراء) و قائمیه پیش از انتشار؛ شرط Tanzil برای ترجمه: فقط غیرتجاری.
4. حجم APK نزدیک ۲۵ مگ است؛ اگر بیشتر شد، اول متن FTS را بررسی کن (نه حذف متن).

**English summary:** Persian RTL Quran narrative-tafsir reader (Kotlin/Compose, minSdk 24, targetSdk 35, offline, no ads/analytics/payments, APK < 25 MB). Done: steps 1–4, 4.1, 4.2 (surah virtues «فضلها» from al-Burhan → `surah_virtue`, long-press surah name → VirtuesSheet; Qummi has no such section) and 4.3 (hybrid redesign: vector manuscript illumination — sarlowh, cartouche, gold shamseh ayah markers, eslimi/gereh, page border — plus modern luxury UI: rounded soft-shadow cards, lapis→turquoise / vermilion→bronze gradients, animated gereh hero with parallax, continue-reading card, floating bottom bar). Step 4.4 (2026-12-14) replaced the illumination look with a "neo-Persian modern flat" design: flat turquoise/lapis/soft-vermilion blocks, simplified flat girih tile header art (NeoFlat.kt), coloured geometric surah-number tiles, cream cards, Material-You-like bottom bar; calm cream reading page with quiet octagram ayah markers; night = dimmed dark-lapis palette. The 4.3 illumination rule is revoked. Verified only by CI builds and emulator screenshots, never on a physical phone. Step 4.5 (main part): verbatim Persian translation of al-Burhan (Nazemian, Ganjian, Khorsha; via Ghaemiyeh) for 3,999 narrations (vols 2–9), shown under the Arabic in NarrationCard with source label. Step 5: real Sources tab, Settings (system/day/night, 4 font sizes), ayah bookmarks. Next: rest of 4.5 (vol 9 short surahs, Qummi translation), step 6 search, step 7 signed release.

---

## تحویل ۲۰۲۶-۱۲-۱۴ (بعد از نسخه‌ی 0.2.0) — برای ادامه‌دهنده‌ی بعدی

**انجام‌شده در این دور (همه روی main، CI سبز):**
- a84b572 — `tools/extract_burhan_fa.py`: جلد ۹ البرهان. از سوره‌ی ۸۸ به بعد: «n-» مثل «n)»، عنوان «فصلی در/درباره …» پایان روایت، و هم‌ترازی روایت‌به‌روایت با لنگرهای محتوایی (تابع `content_align`/`_content_pairs`، توضیح در کد). خروجی سوره‌های ۱–۸۷ بایت‌به‌بایت ثابت ماند. ردیف‌ها ۴٬۷۸۱ → ۴٬۸۶۱؛ دیتابیس بعد از بررسی محتوا ۳٬۷۷۱ → ۳٬۸۴۱. (CI android 49243008326، build-db 49243008542)
- b5928df — `tools/extract_burhan_virtues_fa.py`: غلط چاپی «فضلیت»، بندهای شماره‌دار ۱..k، یادداشت ارجاعی آغاز بخش. ۳۰۵ → ۵۱۳ ردیف؛ دیتابیس ۲۰۹ → ۳۴۵ از ۵۱۳. (CI android 49243459036، build-db 49243459071)
- 84281d3 — versionCode 2 / versionName 0.2.0. (CI android 49243694353)
- release 49243913208 ✅: APK 13,228,445 بایت، SHA-256 90cfb0c8259f8007c9813045c70822abdcb1927d8e1fbbe78aab3a42e94a9569. اسکرین‌شات 49243725981 ✅ (بعد از یک Re-run به خاطر خطای شبیه‌ساز).

**روش کار در این محیط:** مخزن با `GET /repos/{o}/{r}/tarball/main`؛ کامیت با Git Data API (blob ← tree با base_tree ← commit ← PATCH ref)؛ HTML قائمیه با curl و User-Agent مرورگر (البرهان: show-book/502512…502519، دومین لینک library/download؛ قمی: 6008699، 6008744، 6008794، 6008839، 6008889). قبل از هر تغییر در استخراج‌گر، خروجی فعلی را بازتولید کن (`cmp` با فایل کامیت‌شده) و بعد diff بگیر.

**مانده:**
1. (نیاز به اجازه‌ی مالک) شناختن «فضلیت» در `FADL_HEAD` در `extract_burhan_fa.py`: آزمایش‌شده، ۲۱ ردیف تازه می‌دهد و هیچ ردیف موجودی عوض نمی‌شود، ولی خروجی سوره‌های ۱–۸۷ را تغییر می‌دهد (برخلاف قانون فعلی).
2. البرهان جلد ۹، روایت‌های هنوز بی‌ترجمه (لاگ `burhan_fa_log.txt`): ۱۱۱ (۱۰)، ۱۱۳ (۷)، ۱۱۴ (۶)، ۱۱۰ (۳)، ۸۹ (۲)، ۹۶ (۱). علت اصلی: داده‌ی عربی ThaqalaynTafsirData ناقص یا بریده است.
3. تفسیر قمی: ۱٬۸۶۰ از ۲٬۵۶۵ block. لاگ: ۵۳۹ «no translation section»، ۱۳۸ «could not be split»، ۵۸ «touch no block». راه امنی بدون حدس پیدا نشد.
4. حدود ۵٪ از ردیف‌های قبلیِ البرهان (سوره‌های ۸۸–۱۱۴) ترجمه‌ای دارند که بیش از ۴ برابر متن عربی است؛ بیشترشان چون داده‌ی عربی بدنه‌ی حدیث را ندارد. ارزش یک بازبینی دستی را دارد.
5. پیش از انتشار عمومی: اجازه‌ی کتبی کتاب صبح، بنی‌الزهراء و قائمیه. Tanzil فقط برای استفاده‌ی غیرتجاری. هیچ ادعای تست روی گوشی نکن.

---

## تحویل ۲۰۲۶-۱۲-۱۴ (بعد از نسخه‌ی 0.3.0) — برای ادامه‌دهنده‌ی بعدی

**انجام‌شده (همه روی main، CI سبز):**
- 669f800 — «فضلیت» در `FADL_HEAD` (`extract_burhan_fa.py`) با اجازه‌ی مالک: +۲۱ ردیف (سوره‌های ۲۲ و ۲۵)، هیچ ردیف موجودی عوض نشد (diff). ردیف‌ها ۴٬۸۸۲؛ دیتابیس ۳٬۸۵۴ (قبلاً ۳٬۸۴۱). **قانون از این به بعد:** خروجی سوره‌های ۱–۸۷ = همین فایل کامیت‌شده‌ی 669f800.
- 3db4f17 — `DATA_SOURCES.md`: اعلام حقوق قائمیه (ghbook.ir، «حقوق مولفان و ناشران»: عرضه‌ی رایگان با اجازه‌ی کتبی ناشران/مؤلفان). این توزیع خودِ قائمیه را پوشش می‌دهد؛ برای بازنشر در اپ، اجازه‌ی صریح همچنان توصیه می‌شود.
- 20dde32 — `tools/make_review_lists.py` و `docs/review/` (۱٬۰۲۸ رد‌شده‌ی البرهان، ۱۶۸ رد‌شده‌ی فضایل، ۹۹ پذیرفته‌ی با نسبت طول > ۴) برای بازبینی دستی مالک.
- 4f1a2d7 — نسخه 0.3.0 (versionCode 3)؛ release 49253210473 ✅، APK ‏13,233,809 بایت، SHA-256 `e031c78e5fba1de32a57ad50ba88fe0f61f55fda12dc7237c1f38b5701a8716c`.

**مانده / نیاز به تصمیم مالک:**
1. قمی (۱٬۸۶۰ از ۲٬۵۶۵): اصلاح ساختاری آماده‌ی تصمیم — (الف) در `verse_heading` واژه‌ی w را وقتی «و»+w یا «ف»+w در آیه‌ی Tanzil هست هم شمرده شود («وَ» جدا نوشته شده)، (ب) خط تمام‌عربیِ اعراب‌دار بی «(n)» که خط بعدش «n-» است سرآیه‌ی n شود. آزمایش: +۱۶ ردیف، ولی ۵۷ ردیف موجود عوض و ۲۷ حذف می‌شود (تقسیم درست‌تر). بدون اجازه‌ی مالک اعمال نشود.
2. اگر مالک ردیف‌هایی از `docs/review/*.tsv` را درست دانست: فهرست سفید صریح با شناسه‌ی روایت در فایل جدا؛ بررسی محتوای کلی `build_db` شل نشود.
3. البرهان جلد ۹ (۱۱۱، ۱۱۳، ۱۱۴، ۱۱۰، ۸۹، ۹۶) و فضایل: علت اصلی داده‌ی عربی ناقص ThaqalaynTafsirData؛ راه قطعی پیدا نشد.
4. پیش از انتشار عمومی: اجازه‌ی صریح بازنشر از قائمیه/کتاب صبح/بنی‌الزهراء؛ Tanzil فقط غیرتجاری. هیچ ادعای تست روی گوشی نکن.

**روش کار:** tarball API برای دانلود؛ Git Data API برای کامیت (blob ← tree با base_tree ← commit ← PATCH ref)؛ HTML قائمیه با curl و User-Agent مرورگر؛ پیش از تغییر استخراج‌گر، خروجی فعلی را بازتولید و `cmp` کن، بعد diff ردیف‌ها.

---

## تحویل ۲۰۲۶-۱۲-۱۴ (بعد از نسخه‌ی 0.3.1) — برای ادامه‌دهنده‌ی بعدی

**انجام‌شده (همه روی main، CI سبز):**
- 29a208c — اصلاح سرآیه‌های قمی با تأیید مالک: «وَ/فَ» جدا نوشته‌شده در سنجش ۶۰٪؛ خط عربیِ اعراب‌دار بی «(n)» با خط بعدی «n-». diff: +۱۸، ۵۹ تغییر، ۲۷ حذف (فقط قمی؛ فهرست: `docs/review/qummi_fix_diff.tsv`). دیتابیس قمی ۱٬۸۶۰ → **۱٬۸۷۳ از ۲٬۵۶۵**. **قانون از این به بعد:** خروجی قمی = فایل کامیت‌شده‌ی 29a208c؛ هر تغییر بعدی دوباره با diff و اجازه‌ی مالک.
- 16132a5 — نسخه 0.3.1 (versionCode 4)؛ release 49266693307 ✅، APK ‏13,241,801 بایت، SHA-256 `7c9f7f4bfca79a8eb38eb03a4d85c0c396784a62bc119d6381ddc3b2c9feb357`.

**مانده:** همان موارد ۲–۴ تحویل قبلی (فهرست سفید بازبینی با تأیید مالک، البرهان جلد ۹ و فضایل، اجازه‌ی بازنشر). قمی: لاگ هنوز «no translation section» و «could not be split» دارد؛ تقسیم بدون نشانه‌ی آیه حدس است. هیچ ادعای تست روی گوشی نکن.

## تحویل ۲۰۲۶-۱۲-۱۴ (بعد از پیش‌بازبینی) — برای ادامه‌دهنده‌ی بعدی

**انجام‌شده (فقط docs، main سبز؛ android run 49283748515 ✅ روی c622e36):**
- 349bbf4 — اجازه‌ی قائمیه (۲۰۲۶-۱۲-۱۴، ۱۵:۳۱ تهران، تلگرام): «به صورت رایگان و باذکر منبع بلامانع است». اجازه‌ی کتاب صبح و بنی‌الزهراء هنوز نیامده.
- 107a6fb — پیش‌بازبینی خودکار سه فهرست `docs/review` (فایل‌های تازه‌ی `prereview_*.tsv` + `prereview_SUMMARY.md` + اسکریپت `docs/review/prereview/prereview_make.py`؛ اجرا: `QURAN_DB=… python3 docs/review/prereview/prereview_make.py docs/review`). پیشنهادها فقط راهنمای مالک‌اند، نه تأیید.
- c622e36 — گزارش جلد ۹: `docs/review/vol9_untranslated_REPORT.md` (اعمال نشد).

**منتظر تصمیم مالک:**
1. کار ۲: فهرست سفید صریح شناسه‌ی روایت‌ها (مثلاً از ردیف‌های «احتمالاً درست» که مالک خودش مرور و تأیید کند) در یک فایل جدا؛ `build_db` فقط همان شناسه‌ها را از بررسی محتوا معاف کند و بقیه‌ی بررسی سخت‌گیر بماند. پیش از آن هیچ ردیفی وارد دیتابیس نشود. توجه: ۶۸ ردیف «احتمالاً درست» البرهان با آیه‌ی چسبیده (سرآیه‌ی بعدی) تمام می‌شوند (`trailing_verse=yes`).
2. دو ردیف پذیرفته‌شده‌ی فعلی احتمالاً نادرست‌اند: 5158 (پایانش روایت 5159 است) و 8459 (عربی خودش بی‌بدنه است و متن در داده‌ی عربی زیر 8460 آمده). حذف یا نگه‌داشتن آن‌ها هم فقط با فهرست صریح و اجازه‌ی مالک.
3. جلد ۹: سه پیشنهاد گزارش (اصلاح `names_agree` به زودترین نام، لنگر نام سند از سوره‌ی ۸۸، بازه‌ی نسبت طول برای عربیِ بی‌بدنه/خلاصه) — هر کدام با diff کامل و اثبات بی‌تغییر ماندن ردیف‌های قبلی.
4. صفحه‌ی منابع: کارت‌های ترجمه الان «نسخه‌ی دیجیتال: کتابخانه دیجیتال قائمیه (ghaemiyeh.com)» و لینک صفحه‌ی کتاب در ghaemiyeh.com را دارند و برچسب کارت روایت «ترجمه: … — قائمیه» است؛ ghbook.ir و متن اجازه در اپ نیامده؛ صفحه‌ی «درباره» جدا وجود ندارد. تغییر UI فقط با درخواست مالک.

قوانین قبلی پابرجاست: هیچ ادعای تست روی گوشی نکن؛ docs فقط افزودنی؛ هیچ فایلی حذف نشود.

## تحویل ۲۰۲۶-۱۲-۱۴ (بعد از نسخه‌ی 0.3.2) — برای ادامه‌دهنده‌ی بعدی

**انجام‌شده (همه روی main، CI سبز):**
- 09a7289 — بازبینی واگذارشده (مالک، ۱۶:۰۴: «نمیخواد، خودت همه رو تست کن»): `docs/review/owner_delegated_review.tsv` برای همه‌ی ۱٬۱۹۶ ردیف دو فهرست پیش‌بازبینی؛ اسکریپت‌ها در `docs/review/owner_delegated/` (`review.py` ← `finalize.py`؛ اجرا: `QURAN_DB=… python3 review.py && QURAN_DB=… python3 finalize.py`، خروجی بایت‌به‌بایت بازتولید می‌شود).
- 73f6208 — `tools/data/review_whitelist.tsv` (۳۰۴ البرهان + ۲۶ فضایل) + سازوکار در `build_db.py` (تطبیق کامل id، سوره/seq و هش عربی و فارسی). diff دیتابیس: فقط +۳۰۴/+۲۶، بی تغییر و حذف (`docs/review/owner_delegated/whitelist_diff.tsv`). build-db 49289184040 ✅.
- d8994d6 — جلد ۹: زودترین نام + لنگر نام سند فقط در هم‌ترازی محتوایی (سوره ≥۸۸)؛ +۱۱ ردیف JSON، صفر تغییر/حذف؛ ۹ تا وارد دیتابیس (`docs/review/vol9_fix_diff.tsv`). build-db 49289906584 ✅.
- 4abcf00 — 0.3.2 / versionCode 5؛ release 49290590569 ✅، APK ‏13,655,893 بایت، SHA-256 `eb3d949a4a0dd21bc1771cc69a43066b639a37664c4d44c0b4c7feb1961f3a3c`، گواهی همان `e112bfd4…a1d7`.
- پوشش: البرهان ۴٬۱۶۷ (قبلاً ۳٬۸۵۴)، فضایل ۳۷۱/۵۱۳ (قبلاً ۳۴۵)، قمی ۱٬۸۷۳/۲٬۵۶۵.

**قانون‌های تازه:** هر ورود ردیف ردشده فقط با سطر صریح در `review_whitelist.tsv` (و دلیل در `owner_delegated_review.tsv`)؛ بررسی محتوا شل نشود. خروجی `extract_burhan_fa.py` = فایل کامیت‌شده‌ی d8994d6؛ هر تغییر بعدی با بازتولید `cmp` و diff ردیف‌ها. اگر ThaqalaynTafsirData عوض شود و شناسه‌ها/متن‌ها جابه‌جا شوند، سطرهای فهرست سفید خودبه‌خود اعمال نمی‌شوند (هش)؛ `build-stats.json` → `translations.whitelisted` را با ۳۰۴ و `virtue_translations.whitelisted` را با ۲۶ مقایسه کن.

**منتظر مالک:**
1. 5158 (نادرست: پایانش روایت 5159 است) و 8459 (عربی بی‌بدنه؛ ترجمه قابل سنجش نیست) هنوز در دیتابیس‌اند؛ حذف فقط با فهرست صریح و اجازه‌ی مالک (در واگذاری نبود).
2. `prereview_long_accepted.tsv` (۹۹ پذیرفته‌ی طولانی؛ ۲ «احتمالاً نادرست») بازبینی نشد (در واگذاری نبود).
3. جلد ۹ مانده: ۱۱۰ (۳)، ۱۱۳ (۷)، ۸۹/۲، ۹۶/۱، ۱۱۱/۸–۱۱، ۱۱۴/۹–۱۰؛ ۸۹/۲، ۹۶/۱، ۱۱۰/۱ فقط با شل کردن بازه‌ی نسبت طول (تصمیم مالک)؛ بقیه بی‌حدس راهی ندارند.
4. اجازه‌ی بازنشر کتاب صبح و بنی‌الزهراء؛ Tanzil فقط غیرتجاری. هیچ ادعای تست روی گوشی نکن.

**روش کار:** مثل قبل (tarball/Git Data API؛ HTML قائمیه با curl و UA مرورگر: show-book/502512…502519 ← دومین لینک library/download). دیتابیس پایه برای diff: artifact «quran-db» اجرای build-db قبلی.

---
## یادداشت تحویل — ۲۰۲۶-۱۲-۱۴ (پس از 0.3.4)
- آخرین ریلیز: 0.3.4 (versionCode 7)، اجرای release ‏49344306445 روی 0f8fa73؛ گواهی امضا باید همیشه `e112bfd4…a1d7` بماند.
- ورود ردیف‌ها فقط از سه راه: `tools/data/review_whitelist.tsv` (۳۰۴+۲۶)، `tools/data/review_blacklist.tsv` (۵)، `tools/data/manual_pairs.json` (۱۲، متن عینی از HTML قائمیه). هر سه با id، سوره و هش هر دو متن قفل‌اند؛ اگر سطری اعمال نشود ساخت می‌ایستد. بررسی محتوای build_db را شل نکن.
- عدد مرجع build-stats: translations.matched ۴٬۱۷۷، whitelisted ۳۰۴، blacklisted ۵، manual ۱۲؛ virtue_translations ۳۷۱.
- گزارش‌ها: docs/review/long_accepted_REVIEW.md، wrong_rows_RELOCATE.md، wrong_rows_APPLIED.tsv، vol9_fix2_diff.tsv.
- باز: 8459 (احتمالاً درست، دست نخورده)؛ `_content_tokens` («عباس،» در برابر «عباس») بدون اجازه تغییر نکند؛ ۱۱۰/۵، ۱۱۳، ۱۱۱/۸–۱۱ بی‌حدس راهی ندارند؛ اجازه‌ی کتاب صبح و بنی‌الزهراء.
- قوانین مالک بی‌تغییر: پاسخ فارسی، کد و کامیت انگلیسی؛ متن قرآن و حدیث عینی؛ فقط workflowهای موجود؛ PROGRESS فقط افزودنی؛ بدون حذف بی‌اجازه، رمز، تبلیغ، آمار یا INTERNET؛ هرگز ادعای تست روی گوشی نکن.

---
## پرامپت ادامه‌ی کار — ۲۰۲۶-۱۲-۱۴ (۲۱:۲۰ تهران، پس از e997110)
وضعیت: main = آخرین کامیت این بخش؛ CI سبز. آخرین ریلیز 0.3.4 (اجرای 49344306445). از آن به بعد روی main: کارت اجازه‌ی ناشران (e966051)، هم‌ترازی محتوایی برای همه‌ی سوره‌ها (d3a296c)، اصلاح سرعنوان فضیلت (e997110). پوشش البرهان ۴٬۱۷۷ در 0.3.4 → ۷٬۳۴۷ روی main. ریلیز تازه هنوز ساخته نشده.

کارهای بعدی به ترتیب:
1. **سوره‌های ۲۱ و ۳۷–۳۹ (و احتمالاً ۱۸، ۲۵، ۲۶، ۲۷)**: ترجمه روایت‌ها را «n)» شماره می‌زند (مثل جلد ۹) و تجزیه‌گر فارسی فقط «n.» را می‌شناسد (NUM_PAREN فقط برای سوره ≥ PAREN_FROM_SURAH = 88). آزمایش شد: اگر NUM_PAREN برای {21, 37, 38, 39} هم فعال شود، +۳۰۰ ردیف JSON می‌آید ولی ۲۳ ردیف موجود عوض می‌شوند. بیشترشان ردیف‌هایی بودند که چند روایت را با هم بلعیده بودند و حالا کوتاه‌تر و درست‌ترند، ولی چند ردیف هم جابه‌جا شدند. جفت دستی 7113 و سطر 7113 در فهرست سیاه هم دیگر برقرار نبودند و build_db متوقف شد. راه پیشنهادی: هر ۲۳ ردیف را تک‌به‌تک بخوان، در docs/review گزارش کن، فقط وقتی همه درست‌تر شده‌اند اعمال کن، و سطرهای فهرست سیاه/جفت دستیِ بی‌اثر را با دلیل در PROGRESS به‌روز کن. اگر لازم شد، فعال‌سازی را فقط به runهای تازه محدود کن تا ردیف‌های موجود دست نخورند.
2. V2:5307 «فضیلت آیة الکرسی» سرعنوان کوتاهی وسط تفسیر بقره است. FADL_HEAD آن را آغاز بخش فضیلت می‌گیرد و احتمالاً بقیه‌ی روایت‌های آن بخش از بقره را می‌اندازد. بررسی کن (معیار: ردیف‌های موجود یکسان بمانند).
3. پس از هر تغییر: بازتولید با `python3 tools/extract_burhan_fa.py --html ../html/V2.html … --html ../html/V9.html --burhan-cache ../cache/ar.burhan --out /tmp/x.json`، بعد `cmp` با فایل کامیت‌شده پیش از تغییر و diff ردیف‌ها (ردیف‌های قبلی باید یکسان و به همان ترتیب بمانند)، `build_db.py --offline`، diff دیتابیس (صفر تغییر/حذف)، `test_build_db.py`، و بازبینی دستی نمونه‌ی تصادفی ردیف‌های تازه (عربی و فارسی، آغاز و پایان).
4. وقتی مالک گفت «ریلیز کن»: versionCode 8 / 0.3.5، اجرای workflow release، و بررسی حجم، SHA-256، نسخه در manifest، نبود INTERNET و گواهی `e112bfd4…a1d7`.

قوانین مالک بی‌تغییر می‌مانند (بخش بالا). مالک اجازه‌ی کلی داده است که خطاها را بی‌پرسش اصلاح کنی، ولی هر تغییر را با SHA و CI در PROGRESS ثبت کن. ادعای تست روی گوشی ممنوع است.

---
## پرامپت ادامه‌ی کار — ۲۰۲۶-۱۲-۱۴ (۲۲:۱۵ تهران، پس از b749f6d)
وضعیت: main سبز. البرهان ۸٬۳۹۵ از ۱۰٬۹۲۴، قمی ۱٬۸۷۳ از ۲٬۵۶۵، فضایل ۳۷۱ از ۵۱۳. آخرین ریلیز 0.3.4؛ ریلیز بعدی 0.3.5 / versionCode 8 فقط با «ریلیز کن» (گواهی باید e112bfd4…a1d7 بماند).
ابزار این دور (فقط‌خواندنی): docs/review/owner_delegated/review.py (`check()` سخت‌گیر)، docs/review/unaligned_round2/glob.py و map.py. ورودی محلی: HTML جلدهای ۲–۹ قائمیه و کش ThaqalaynTafsirData؛ build_db با `--cache <dir> --offline`؛ test_build_db با `--cache`.
کارهای باز:
1. البرهان: حدود ۱٬۲۸۰ روایت ردیف JSON دارند ولی رد می‌شوند و حدود ۱٬۲۵۰ اصلاً ردیف ندارند (بیشتر سوره‌های ۴، ۲، ۱۸، ۵، ۱۲، ۲۱، ۲۵، ۲۸، ۳۳). جستجوی سراسری سخت‌گیر دیگر تقریباً چیزی نمی‌دهد؛ گام بعد بررسی ساختاری تجزیه‌گر فارسی در همان سوره‌هاست (مثلاً سوره‌ی ۴: ۸۰۴ بند فارسی در برابر ۵۶۱ عربی؛ سوره‌های ۲۵ و ۲۸ بلوک‌های بی‌ردیف). هر تغییر extract_*: ردیف‌های قبلی بایت‌به‌بایت (cmp/diff)، diff دیتابیس، test_build_db، نمونه‌خوانی دستی.
2. قمی (۶۹۲ بی‌ترجمه، ۱۳۸ ردشده): سازوکار فهرست سفید/جفت دستی فقط برای burhan/fadail است؛ گسترش آن به قمی تغییر build_db است و باید با مالک هماهنگ شود.
3. فضایل (۱۴۲ ردشده): دور ۱ بازبینی شده (۲۶ پذیرش)؛ دور ۲ با همان روش ممکن است.
4. باز از قبل: 8459؛ `_content_tokens`؛ جلد ۹: ۸۹/۲، ۸۹/۴، ۱۱۰/۵، ۱۱۱/۸–۱۱، ۱۱۳ (۷ روایت)، ۱۱۴ (یکی) — بندهای فارسی ادغام‌شده، راه بی‌حدس ندارند؛ 9181 و 9263 (سوره‌ی ۳۹).
5. هیچ نسخه‌ای روی گوشی آزمایش نشده؛ هرگز ادعای آزمایش نکن.
قوانین مالک بی‌تغییر (بخش بالا). اگر گامی بیش از دو بار تکرار شد، بایست و گزارش بده.

---
## پرامپت ادامه‌ی کار — ۲۰۲۶-۱۲-۱۴ (۲۳:۰۰ تهران، پس از 9cf5633)
وضعیت: main سبز. البرهان ۸٬۶۴۱ از ۱۰٬۹۲۴، قمی ۱٬۸۷۶ از ۲٬۵۶۵، فضایل ۳۷۱ از ۵۱۳. آخرین ریلیز 0.3.4؛ 0.3.5 / versionCode 8 فقط با «ریلیز کن».
اجازه‌ی تازه‌ی مالک (۲۲:۱۸): فهرست سفید / جفت دستی برای قمی مجاز است (اعمال شد: 9b98518، ۳ سطر در 9cf5633).
قانون تازه: خروجی `extract_burhan_fa.py` = فایل کامیت‌شده‌ی 210e35c (تجزیه‌ی اصلی + V2 افزوده). V2 فقط ردیف می‌افزاید؛ ردیف‌های V2 با `pos` فقط به روایت بی‌شماره‌ی همان block وصل می‌شوند. اجرای دوباره: `python3 tools/extract_burhan_fa.py --html V2.html … --html V9.html --burhan-cache <cache>/ar.burhan --out /tmp/x.json` و مقایسه‌ی ترتیبی همه‌ی ردیف‌های قبلی (هر ردیف قبلی بایت‌به‌بایت، به همان ترتیب، ردیف تازه فقط پس از ردیف‌های قبلی همان سوره).
کارهای باز به ترتیب:
1. تصمیم مالک درباره‌ی ۱۱ ردیف پذیرفته‌ی «بلعنده» (docs/review/burhan_parser_diag/old_rows_swallowing.tsv): برش در «n)» بعدی یا حذف پاورقی، مثل ۱۲ برش 57362b0.
2. البرهان، گام‌های بعدی تشخیص (README همان پوشه): تقسیم رشته‌ی فارسی در سرآیه وقتی شماره ادامه می‌یابد (۱۲، ۳۳)، و جفت یک رشته‌ی عربی با چند رشته‌ی فارسی پیاپی با شمار برابر (۲۸) — هر دو به‌صورت افزوده و با بررسی محتوای دست‌نخورده.
3. قمی: جستجوی عینی بندهای فارسی برای ۶۹۲ block بی‌ردیف (مثل docs/review/unaligned_round2/) و جفت دستی فقط با سنجش سخت‌گیر `review.py` و خواندن دستی؛ ابزار: docs/review/qummi_round1/review_qummi.py.
4. کار ۳ قبلی: 9181 و 9263 (سوره‌ی ۳۹)؛ جلد ۹: ۸۹/۲، ۸۹/۴، ۱۱۰/۵، ۱۱۱/۸–۱۱، هفت روایت ۱۱۳، یکی از ۱۱۴. به `_content_tokens` (8459) دست نزن.
5. هیچ نسخه‌ای روی گوشی آزمایش نشده؛ هرگز ادعای آزمایش نکن. قوانین مالک بی‌تغییر؛ اگر گامی بیش از دو بار تکرار شد، بایست و گزارش بده.

---
## پرامپت ادامه‌ی کار — ۲۰۲۶-۱۲-۱۴ (حدود ۲۳:۳۰ تهران، پس از 89fd0ee)
وضعیت: main سبز. البرهان ۸٬۶۵۶ از ۱۰٬۹۲۴ (فهرست سفید ۶۱۷، سیاه ۵، دستی ۳۸۰)، قمی ۱٬۸۷۶ از ۲٬۵۶۵، فضایل ۳۷۱ از ۵۱۳. آخرین ریلیز 0.3.4؛ 0.3.5 / versionCode 8 فقط با «ریلیز کن».
انجام‌شده در این دور: کار ۳ (docs/review/open_items_round1/: ۷ جفت، ۱۴ مورد با دلیل رد)؛ برش ۱۸ ردیف بلعنده با اجازه‌ی مالک ۲۳:۰۱ (`SWALLOW_CUTS` در extract_burhan_fa، docs/review/swallowing_fix/) و ۳ ردیف جدا از دم‌ها.
قانون تازه: خروجی `extract_burhan_fa.py` = فایل کامیت‌شده‌ی 7906ca8 (تجزیه‌ی اصلی + V2 افزوده + ۱۸ برش فهرست‌شده). هر سطر `SWALLOW_CUTS` با هش متن قدیم قفل است؛ اگر اعمال نشود استخراج می‌ایستد.
کارهای باز:
1. گام بعدی تجزیه‌گر البرهان (docs/review/burhan_parser_diag/README.md، «Next steps»): سوره‌های ۱۲ و ۳۳ (شماره‌ی فارسی در سرآیه‌ها ادامه می‌یابد؛ رشته را در سرآیه بشکن و فقط با برابری دقیق شمار جفت کن) و ۲۸ (یک رشته‌ی عربی ↔ چند رشته‌ی فارسی پیاپی با جمع برابر) — فقط افزوده، ردیف‌های موجود بایت‌به‌بایت.
2. موارد باز که سنجش سخت‌گیر را نمی‌گذرانند ولی بند فارسی درست پیدا شده (open_items_round1/items.tsv: 9258، 11651، 11949، 11950، 11953، 11995، 11997) — فقط با تصمیم مالک (شبیه فهرست سفید)؛ عربیِ بی‌بدنه (11941، 11996، 12011) و عربیِ کوتاه‌شده در داده (11658، 11993، 11998) راه عینی ندارند.
3. قمی: جستجوی عینی برای ۶۹۲ block بی‌ردیف (docs/review/qummi_round1/review_qummi.py).
4. نکته‌ی تجزیه‌گر: سرآیه‌ی کوتاه «…...…» که بعدش سرآیه‌ی کامل «…» می‌آید (نه «[…]») را `is_verse_heading` نمی‌شناسد و به روایت قبلی می‌چسبد (9181، 11648، 11652)؛ اصلاح کلی آن تغییر ردیف‌های موجود است و اجازه می‌خواهد.
قوانین مالک بی‌تغییر؛ هرگز ادعای آزمایش روی گوشی نکن؛ اگر گامی بیش از دو بار تکرار شد، بایست و گزارش بده.

---
## پرامپت ادامه‌ی کار — ۲۰۲۶-۱۲-۱۴ (۲۳:۴۰ تهران، پس از ff4e51c)
وضعیت: main سبز. البرهان ۸٬۶۶۰ از ۱۰٬۹۲۴ (فهرست سفید ۶۱۷، سیاه ۵، دستی ۳۸۰)، قمی ۱٬۸۹۲ از ۲٬۵۶۵ (سفید ۳، دستی ۱۶)، فضایل ۳۷۱ از ۵۱۳. آخرین ریلیز 0.3.4؛ 0.3.5 / versionCode 8 فقط با «ریلیز کن» (گواهی e112bfd4…a1d7).
قانون تازه: خروجی `extract_burhan_fa.py` = فایل کامیت‌شده‌ی ff23ad4 (اصلی + V2 + ۱۸ برش + V3 گروه‌ها). ورودی‌ها: HTML قائمیه البرهان `library/download/5995458, …63, …68, …73, …78, …83, …88, …93` و قمی `6008699, 6008744, 6008794, 6008839, 6008889`.
انجام‌شده: کار «سرآیه‌ی سوره‌های ۱۲/۳۳» آزموده شد و بی‌اثر بود (سرآیه‌ای در رشته‌ها نیست؛ docs/review/v3_groups/README.md)؛ کار «۲۸» به‌صورت `group_align` عمومی شد (+۴). قمی دور ۲: +۱۶ (docs/review/qummi_round2/).
کارهای باز:
1. قمی: ۱۰۱ block با چند بازه‌ی گذرنده (passes.tsv، unique=no) — فقط با خواندن کامل دستی؛ سنجش سخت‌گیر برای قمی ضعیف است (۳۷ از ۵۳ نامزد یکتا نادرست بودند: بازه به آیه‌ی بعد می‌رسید یا بخشی از عربی نبود).
2. البرهان ۱۲، ۳۳، ۲۸، ۴، ۱۸: باقی‌مانده‌ها اختلاف واقعی شمار کتاب و داده است؛ فقط هم‌ترازی محتوایی یا دستی.
3. منتظر تصمیم مالک (بی‌اجازه نه): 11651، 11995، 11997، 9258، 11949، 11950، 11953؛ اصلاح کلی سرآیه‌ی کوتاه + کامل در تجزیه‌گر؛ 8459 و `_content_tokens`.
نکته‌ی ابزار push: پیش از push مرجع `origin/main` محلی را با main گیت‌هاب برابر کن و شاخه‌ای به نام `origin/main` نساز (یک کامیت خالی تکراری 3d36883 از همین اشتباه ماند).
قوانین مالک بی‌تغییر؛ هرگز ادعای آزمایش روی گوشی نکن؛ اگر گامی بیش از دو بار تکرار شد، بایست و گزارش بده.

## Handoff 2026-12-15 00:30 (after b94d366)

تو ادامه‌دهنده‌ی پروژه‌ی «تفسیر روایی» هستی: یک اپ اندروید فارسی (قرآن + روایات تفسیری با ترجمه‌ی فارسی).
مخزن: github.com/Aboumansour111/tafsir-rivai-android، شاخه‌ی main، آخرین کامیت: b94d366.
پیش از هر کاری این فایل‌ها را کامل بخوان: docs/PROGRESS.md، docs/HANDOFF_PROMPT.md، و پوشه‌های docs/review/heading_fix و docs/review/qummi_round2.

قانون‌های ثابت (نقض‌نشدنی):
• با من فارسی حرف بزن. کد و پیام کامیت انگلیسی باشد.
• متن قرآن و حدیث فقط عیناً از منبع آورده شود. هیچ حدسی نزن و هیچ متنی نساز.
• تغییر در tools/extract_* نباید ردیف‌های موجود را تغییر دهد، مگر با اجازه‌ی صریح من.
• بررسی‌های محتوایی build_db را شُل نکن. ردیف ردشده فقط از راه tools/data/review_whitelist.tsv، review_blacklist.tsv یا manual_pairs.json وارد شود. هر ورود باید با خواندن دستی و نوشتن دلیل باشد.
• ساخت فقط با workflowهای موجود: android، build-db، screenshots و release.
• کامیت‌ها کوچک باشند. بعد از هر کامیت، SHA و نتیجه‌ی CI را به انتهای docs/PROGRESS.md اضافه کن و هیچ‌وقت از آن حذف نکن.
• هیچ چیزی را بدون دلیل مستند حذف نکن. کلید یا رمز در مخزن نگذار. تبلیغ، آنالیتیکس و مجوز INTERNET ممنوع است.
• اگر یک مرحله بیش از دو بار تکرار شد، بایست و گزارش بده.
• هرگز ادعا نکن روی گوشی تست شده.
• خطاها را بدون پرسیدن درست کن، ولی مستندشان کن.
• نزدیک سقف مصرف، روی یک کامیت تمیز بایست، به docs/HANDOFF_PROMPT.md یادداشت تحویل اضافه کن و یک پرامپت ادامه بده.
• ریلیز 0.3.5 با versionCode 8 فقط وقتی ساخته شود که بگویم «ریلیز کن». گواهی امضا باید e112bfd4…a1d7 بماند. بعد از ریلیز حجم، SHA-256، نسخه‌ی manifest و نبودن INTERNET را بررسی کن.

روال بعد از هر تغییر داده:
۱. استخراج را دوباره اجرا کن.
۲. با cmp یا diff مطمئن شو ردیف‌های قبلی تغییر نکرده‌اند و ترتیبشان همان است.
۳. python3 tools/build_db.py --offline را اجرا کن.
۴. دیتابیس جدید را با قبلی diff کن و تعداد افزوده، تغییرکرده و حذف‌شده را گزارش بده.
۵. tools/test_build_db.py را اجرا کن.
۶. یک نمونه را دستی بخوان.
۷. push کن و منتظر سبز شدن CI بمان.

وضعیت فعلی:
• البرهان ۸٬۷۸۴ از ۱۰٬۹۲۴ روایت را ترجمه‌دار کرده است.
• فضائل ۳۷۱ از ۵۱۳ است.
• القمی ۱٬۸۹۲ از ۲٬۵۶۵ است.
• در کل حدود ۷۹٪ از ۱۴٬۰۰۲ روایت ترجمه دارند.
• آخرین کارها:
  - 68c43bb: سرآیه‌ی چسبیده از انتهای ترجمه‌های البرهان بریده شد.
  - 4d41da1: ۸۴ ردیف نگه‌داشته دستی خوانده شد؛ ۷۰ ردیف وارد شد و ۱۴ ردیف با دلیل در بلک‌لیست ماند.
  - هر دو CI سبز بودند.

کارهای باقی‌مانده، به ترتیب اولویت:
۱. القمی: ۱۰۱ بلوک که چند بازه‌ی قبول‌شده دارند (unique=no) باید کامل دستی خوانده شوند. چک سخت‌گیر برای قمی ضعیف است (در دور قبل ۳۷ مورد از ۵۳ غلط بود)، پس فقط جفت‌های عین‌به‌عین را از راه manual_pairs.json وارد کن.
۲. شکاف‌های البرهان در سوره‌های ۴، ۱۲، ۱۸، ۲۸ و ۳۳ اختلاف واقعی در تعداد است و هم‌ترازی محتوایی یا کار دستی می‌خواهد. تقسیم در سرآیه قبلاً امتحان شده و اثری نداشته است.
۳. در یک ردیف سوره‌ی ۱۸ پیش از بریدگی یک «1)» سرگردان مانده است (در docs/review/heading_fix/README.md آمده).
۴. منتظر تصمیم من: روایت 8459 (عربی‌اش در متن منبع نیست؛ نگه داشته شود یا حذف؟) و تغییر _content_tokens (اول گزارش اثرش را بده و بعد بپرس).
۵. ریلیز فقط با دستور «ریلیز کن».

مجوزها:
• از قائمیه با ذکر منبع استفاده‌ی آزاد مجاز است و مجوز ناشران تأمین شده است.
• ترجمه‌ی تنزیل (fa.fooladvand) فقط برای استفاده‌ی غیرتجاری است.

اول وضعیت مخزن و آخرین CI را بررسی کن، بعد از کار ۱ شروع کن و پیش از هر تغییر بزرگ، طرحت را کوتاه به من بگو.

---
## Handoff 2026-12-15 01:25 Tehran (after 6e73f0d)
Done: stray «1)» (0934570), al-Burhan round 5 +19 (6e73f0d), both CI green. Counts: fa.burhan 8,803 / 10,924, fa.qummi 1,941 / 2,565, virtues 371 / 513.
Next, carefully: (1) the 165 round-5 candidates that fail the strict check (docs/review/burhan_round5/strict.py, rerun to list them): only those whose failures are weak (chain of one name, shared with a neighbour, Arabic body cut at «:») may be read by hand and added through manual_pairs.json with evidence; (2) same gap method for other surahs; (3) ask the owner about narration 8459 and `_content_tokens` (report effect first). Release 0.3.5 / versionCode 8 only on «ریلیز کن»; signing cert e112bfd4…a1d7. Rules: verbatim text only, existing rows change only with permission, never loosen build_db checks, only existing workflows, append-only PROGRESS, never claim phone testing.

---
## Handoff 2026-12-15 07:20 Tehran (after 8cc6388)
Round 5 done for surahs 4, 12, 18, 28, 33 (+19 then +89; 73 strong-signal failures left out on purpose). fa.burhan 8,892 / 10,924, fa.qummi 1,941 / 2,565, virtues 371 / 513. Next: same gap method (docs/review/burhan_round5/dump.py, change TARGET) for the other surahs, strict check, hand reading, manual_pairs.json with evidence; then ask the owner about narration 8459 and `_content_tokens`. Release only on «ریلیز کن». All earlier rules hold.

---
## Handoff 2026-12-15 07:45 Tehran (after fdc6657)
Gap method now run on every surah (rounds 5 and 6). fa.burhan 9,083 / 10,924, fa.qummi 1,941 / 2,565, virtues 371 / 513. What is left for al-Burhan is mostly gaps with unequal counts (merges/splits in the book) and strong-signal failures; these need different handling (e.g. one Persian item covering two Arabic narrations is NOT allowed; only exact one-to-one). Next candidates: fadail (142) and al-Qummi (624) with their own tools; ask the owner about narration 8459 and `_content_tokens`. Release only on «ریلیز کن». All earlier rules hold.

---
## Handoff 2026-12-15 08:20 Tehran (HEAD 7e2c385)
State: fa.burhan 9,083 / 10,924; fa.qummi 1,941 / 2,565; virtues 371 / 513 (11,395 / 14,002 = 81.4%).
Done since last handoff: al-Qummi gap check (docs/review/qummi_round4, 0 usable); `_content_tokens` punctuation change measured and NOT applied (PROGRESS 08:15: +407 / −551 rows, virtues +41, net −103).
Open: narration 8459 (Arabic in data is only the chain opener; Persian is the full hadith; currently kept); remaining Burhan gaps with unequal counts (merges/splits in the book; exact one-to-one only); release 0.3.5 / versionCode 8 only on the owner's «ریلیز کن», signing cert e112bfd4…a1d7.

---
## Handoff 2026-12-15 09:20 Tehran (after 0e1b930)
State: fa.burhan 9,122 / 10,924; fa.qummi 1,941 / 2,565; virtues 371 / 513 (11,434 / 14,002 = 81.7%).
Done: round 7 (docs/review/burhan_round7): unequal-count gaps, unique in-gap one-to-one candidates only, +39. Reproducing burhan_fa.json needs the manual_pairs.json of 0934570 (see README there).
Left in unequal gaps: non-unique candidates (9), one order-conflict gap, strict/weak failures with a non-distinctive chain, and 46 narrations with no unused Persian item. One Persian item for two narrations stays forbidden.
Open for the owner: narration 8459; `_content_tokens` (measured, rejected). Release 0.3.5 / versionCode 8 only on «ریلیز کن», cert e112bfd4…a1d7. 0934570 changed one existing row (surah 18, 6691). All earlier rules hold.
