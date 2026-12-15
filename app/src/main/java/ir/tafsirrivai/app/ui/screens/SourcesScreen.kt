package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.StatusBarIconsForPaperBackground
import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.Reciters
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.components.toFaGrouped
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** یک مجوز فونت از assets/licenses. */
private data class FontLicense(val name: String, val license: String, val asset: String)

private val FontLicenses = listOf(
    FontLicense("Vazirmatn (رابط)", "SIL Open Font License 1.1", "licenses/OFL-Vazirmatn.txt"),
    FontLicense("Amiri Quran (متن قرآن)", "SIL Open Font License 1.1", "licenses/OFL-AmiriQuran.txt"),
    FontLicense("Noto Naskh Arabic (روایات و نام سوره)", "SIL Open Font License 1.1", "licenses/OFL-NotoNaskhArabic.txt"),
)

private data class SourcesData(
    val tafsirs: List<Pair<String, Int>>,
    val translations: List<QuranDb.TranslationSourceInfo>,
    val quranTranslations: List<QuranDb.QuranTranslationInfo> = emptyList(),
)

/** زبانه‌ی «منابع»: متن قرآن، تفاسیر، فضایل، ترجمه‌ها و مجوز فونت‌ها. */
@Composable
fun SourcesScreen(bottomPadding: Dp) {
    StatusBarIconsForPaperBackground()
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    val data by produceState<SourcesData?>(null) {
        value = withContext(Dispatchers.IO) {
            runCatching {
                SourcesData(
                    QuranDb.tafsirCounts(context), QuranDb.translationSources(context),
                    runCatching { QuranDb.quranTranslationSources(context) }.getOrDefault(emptyList()),
                )
            }
                .getOrDefault(SourcesData(emptyList(), emptyList()))
        }
    }
    val counts = data?.tafsirs.orEmpty().toMap()
    LazyColumn(
        Modifier.fillMaxSize().flatBackground(),
        contentPadding = PaddingValues(
            top = insets.calculateTopPadding() + 24.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding + 16.dp,
        ),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item(key = "head") { TabHeader("منابع") }
        item(key = "intro") {
            Text(
                "این اپ رایگان است و تبلیغ، ردیاب یا پرداخت ندارد. متن قرآن و روایات بدون هیچ تغییری از منابع زیر آمده است.",
                style = MaterialTheme.typography.bodyMedium, color = c.inkSoft,
                modifier = Modifier.padding(top = 8.dp, start = 4.dp, end = 4.dp),
            )
        }
        item(key = "quran") {
            SourceCard(
                label = "متن قرآن",
                title = "Tanzil.net — رسم‌الخط عثمانی، مطابق مصحف مدینه",
                body = "متن قرآن کریم از پروژه‌ی Tanzil (مجوز Creative Commons Attribution 3.0)، بدون هیچ تغییری؛ «عثمانی» یعنی املای قرآنی (رسم‌الخط مصحف عثمانی) مطابق مصحف مدینه. شماره‌ی صفحه‌ها مطابق مصحف ۶۰۴ صفحه‌ای مدینه به خط عثمان طه است (داده‌ی صفحه‌ها از همان Tanzil). متن با قلم Amiri Quran نمایش داده می‌شود، نه دست‌خط عثمان طه. جستجو از متن ساده‌ی همان پروژه استفاده می‌کند.",
                url = "https://tanzil.net",
            )
        }
        data?.quranTranslations.orEmpty().forEachIndexed { i, qt ->
            item(key = "qtr-$i") {
                SourceCard(
                    label = "ترجمه‌ی فارسی قرآن",
                    title = "${qt.nameFa} — Tanzil.net",
                    body = "ترجمه‌ی ${qt.translatorFa}، برای ${qt.ayahCount.toFaGrouped()} آیه، کلمه‌به‌کلمه و بدون هیچ تغییری از ${qt.viaFa}" +
                        (if (qt.lastUpdate.isNotBlank()) " (به‌روزرسانی Tanzil: ${qt.lastUpdate})" else "") +
                        ". شرایط Tanzil: ترجمه‌ها فقط برای استفاده‌ی غیرتجاری‌اند و برای هر استفاده‌ی دیگر اجازه‌ی مترجم یا ناشر لازم است؛ " +
                        "هیچ ترجمه‌ای جایگزین متن قرآن نیست. با دکمه‌ی «ترجمه» بالای صفحه‌ی خواندن روشن و خاموش می‌شود.",
                    url = qt.url,
                )
            }
        }
        item(key = "yamani") {
            val y = counts["تفسیر سید احمدالحسن ع"]
            SourceCard(
                label = "تفسیر سید احمدالحسن ع",
                title = "الجواب المنير عبر الأثير (۷ جلد) · المتشابهات (۴ جلد)",
                body = buildString {
                    append("پرسش و پاسخ‌هایی از این کتاب‌ها که آیه یا آیاتی در متن پرسش آمده است")
                    if (y != null) append(" (").append(y.toFaGrouped()).append(" بخش)")
                    append("؛ متن کامل پرسش و پاسخ، عربی و ترجمه‌ی فارسیِ رسمی، بی‌تغییر. جای هر بخش با تطبیق خودکار متن آیه با قرآن پیدا شده است. ")
                    append("در برگه‌ی هر آیه پیش از روایات می‌آید. منبع: کتابخانه‌ی هوشمند دعوت یمانی، انتشارات انصار امام مهدی ع.")
                },
                url = "https://books.ahmadalhassan.com/readbooks",
            )
        }
        item(key = "tafsir") {
            val b = counts["البرهان"]
            val q = counts["تفسیر قمی"]
            SourceCard(
                label = "تفاسیر روایی",
                title = "البرهان في تفسير القرآن · تفسير القمي",
                body = buildString {
                    append("البرهان، سید هاشم بحرانی")
                    if (b != null) append(" (").append(b.toFaGrouped()).append(" روایت)")
                    append("؛ تفسیر قمی، علی بن ابراهیم قمی")
                    if (q != null) append(" (").append(q.toFaGrouped()).append(" بخش)")
                    append(". متن عربی از altafsir.com (مؤسسه‌ی آل‌البیت) به‌واسطه‌ی مجموعه‌داده‌ی ThaqalaynTafsirData؛ فقط HTML و پاورقی پاک شده است.")
                },
                url = "https://github.com/narmafraz/ThaqalaynTafsirData",
            )
        }
        item(key = "virtues") {
            SourceCard(
                label = "فضیلت سوره‌ها",
                title = "بخش «فضلها»ی البرهان",
                body = "روایات فضیلت قرائت هر سوره از بخش «فضلها»ی البرهان، چاپ مؤسسة البعثة (قم)، که در مجموعه‌داده‌ی بالا نیامده است.",
                url = null,
            )
        }
        data?.translations.orEmpty().forEachIndexed { i, tr ->
            if (tr.tafsirNameFa.contains("احمدالحسن")) return@forEachIndexed // کارت جدا در بالا
            if (tr.viaFa.contains("ماشینی")) {
                item(key = "tr-$i") {
                    SourceCard(
                        label = "ترجمه‌ی ماشینی · ${tr.tafsirNameFa}",
                        title = tr.titleFa,
                        body = "${tr.narrationCount.toFaGrouped()} روایت که ترجمه‌ی چاپی‌شان پیدا نشد یا با متن عربی جور نبود، با هوش مصنوعی (ماشین) از متن عربی ترجمه شده‌اند. " +
                            "این ترجمه‌ها مفهومی‌اند و ممکن است خطا داشته باشند؛ زیر هر کدام برچسب «ترجمه‌ی ماشینی» آمده است. آیه‌های قرآن داخل روایت عیناً عربی مانده‌اند.",
                        url = null,
                    )
                }
                return@forEachIndexed
            }
            item(key = "tr-$i") {
                SourceCard(
                    label = "ترجمه‌ی فارسی · ${tr.tafsirNameFa}",
                    title = tr.titleFa,
                    body = "ترجمه‌ی ${tr.translatorsFa}؛ ${tr.publisherFa}. نسخه‌ی دیجیتال: ${tr.viaFa}. " +
                        (if (tr.tafsirNameFa.contains("قمی")) "ترجمه‌ی ${tr.narrationCount.toFaGrouped()} بخش، کلمه‌به‌کلمه از همین منبع، جداشده با سرآیه‌ها؛ فقط بخش‌هایی که با اطمینان با متن عربی تطبیق شدند ترجمه دارند. حق نشر ترجمه با ناشر است."
                        else "ترجمه‌ی ${tr.narrationCount.toFaGrouped()} روایت، کلمه‌به‌کلمه از همین منبع؛ فقط روایت‌هایی که با اطمینان با متن عربی تطبیق شدند ترجمه دارند. حق نشر ترجمه با ناشر است."),
                    url = tr.url,
                )
            }
        }
        item(key = "virtues-tr") {
            SourceCard(
                label = "ترجمه‌ی فارسی · فضیلت سوره‌ها",
                title = "ترجمه تفسیر روایی البرهان، بخش «فضیلت و ثواب قرائت سوره»",
                body = "ترجمه‌ی رضا ناظمیان، علی گنجیان، صادق خورشا؛ کتاب صبح / نهاد کتابخانه‌های عمومی کشور. " +
                    "نسخه‌ی دیجیتال: کتابخانه دیجیتال قائمیه. کلمه‌به‌کلمه از همین منبع؛ فقط روایت‌هایی که با اطمینان با متن عربی تطبیق شدند ترجمه دارند. حق نشر ترجمه با ناشر است.",
                url = "https://www.ghaemiyeh.com/show-book/502511",
            )
        }
        item(key = "ghaemiyeh") {
            SourceCard(
                label = "اجازه‌ی استفاده",
                title = "کتابخانه دیجیتال قائمیه (ghaemiyeh.com · ghbook.ir)",
                body = "متن ترجمه‌های فارسی این اپ (البرهان، فضایل و تفسیر قمی) از کتابخانه‌ی دیجیتال قائمیه برداشته شده است؛ " +
                    "قائمیه این آثار را با اجازه‌ی کتبی ناشرانشان (کتاب صبح، بنی‌الزهراء) رایگان عرضه می‌کند و درباره‌ی استفاده در این اپ نوشته است: " +
                    "«به صورت رایگان و باذکر منبع بلامانع است». شرط قائمیه: بدون تبلیغ؛ این اپ تبلیغ ندارد.",
                url = "https://www.ghbook.ir",
            )
        }
        item(key = "audio") {
            SourceCard(
                label = "تلاوت صوتی",
                title = "EveryAyah.com — فایل صوتی آیه‌به‌آیه",
                body = "صوت آیه‌ها هنگام پخش، به‌صورت آنلاین از everyayah.com دریافت می‌شود و روی گوشی ذخیره نمی‌شود. قاریان: " +
                    Reciters.all.joinToString("، ") { it.nameFa } +
                    ". اینترنت فقط برای همین صوت به کار می‌رود؛ متن قرآن، روایات و ترجمه‌ها بدون اینترنت در دسترس‌اند.",
                url = "https://everyayah.com",
            )
        }
        item(key = "fonts-label") {
            Text("فونت‌ها", style = TafsirTheme.type.sectionLabel, color = c.vermilion, modifier = Modifier.padding(top = 8.dp, start = 4.dp))
        }
        FontLicenses.forEach { f -> item(key = "font-${f.asset}") { LicenseCard(f) } }
        item(key = "end") { FlatRule(Modifier.padding(top = 12.dp, start = 40.dp, end = 40.dp)) }
    }
}

@Composable
private fun SourceCard(label: String, title: String, body: String, url: String?) {
    val c = TafsirTheme.colors
    val uri = LocalUriHandler.current
    val shape = RoundedCornerShape(10.dp)
    Column(
        Modifier.fillMaxWidth().clip(shape).background(c.paperRaised).border(Hairline, c.rule, shape).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(label, style = TafsirTheme.type.sectionLabel, color = c.vermilion)
        Text(title, style = MaterialTheme.typography.titleSmall, color = c.ink)
        Text(body, style = MaterialTheme.typography.bodyMedium, color = c.inkSoft)
        if (url != null) {
            Text(
                url.removePrefix("https://"),
                style = TafsirTheme.type.narrationMarker.copy(textDirection = TextDirection.Ltr),
                color = c.goldText,
                modifier = Modifier.clickable { runCatching { uri.openUri(url) } }.padding(vertical = 4.dp),
            )
        }
    }
}

@Composable
private fun LicenseCard(f: FontLicense) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(10.dp)
    var open by rememberSaveable(f.asset) { mutableStateOf(false) }
    val text by produceState<String?>(null, open) {
        if (open) value = withContext(Dispatchers.IO) {
            runCatching { context.assets.open(f.asset).bufferedReader().use { it.readText() } }.getOrNull()
        }
    }
    Column(
        Modifier.fillMaxWidth().clip(shape).background(c.paperRaised).border(Hairline, c.rule, shape)
            .clickable { open = !open }.padding(16.dp).animateContentSize(),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Text(f.name, style = MaterialTheme.typography.titleSmall, color = c.ink)
        Text(
            f.license + if (open) "" else " · برای دیدن متن مجوز بزنید",
            style = MaterialTheme.typography.bodySmall, color = c.inkFaint,
        )
        if (open && text != null) {
            Box(Modifier.padding(top = 8.dp)) {
                Text(
                    text!!,
                    style = TafsirTheme.type.narrationMarker.copy(fontSize = 11.sp, lineHeight = 17.sp, textDirection = TextDirection.Ltr),
                    color = c.inkSoft,
                )
            }
        }
    }
}
