package ir.tafsirrivai.app.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.R
import ir.tafsirrivai.app.Reciters
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme

/**
 * «درباره‌ی برنامه» (از تنظیمات): نام و نسخه، منبع متن قرآن و روایات، منبع ترجمه‌ها، منبع صوت،
 * و یادداشت روشن درباره‌ی ترجمه‌ی ماشینی برخی روایات.
 */
@Composable
fun AboutScreen(bottomPadding: Dp, onBack: () -> Unit) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    val version = remember {
        runCatching {
            @Suppress("DEPRECATION")
            context.packageManager.getPackageInfo(context.packageName, 0).versionName
        }.getOrNull().orEmpty()
    }
    LazyColumn(
        Modifier.fillMaxSize().flatBackground(),
        contentPadding = PaddingValues(
            top = insets.calculateTopPadding() + 12.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding + 16.dp,
        ),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item(key = "back") {
            Row(
                Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .clickable(
                        interactionSource = remember { MutableInteractionSource() },
                        indication = ripple(color = c.inkFaint),
                        role = Role.Button,
                        onClick = onBack,
                    )
                    .semantics { contentDescription = "بازگشت" }
                    .padding(horizontal = 6.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Canvas(Modifier.size(16.dp)) {
                    // پیکان رو به راست (بازگشت در RTL)
                    val s = 1.5.dp.toPx()
                    val y = size.height / 2
                    drawLine(c.ink, Offset(size.width * 0.3f, size.height * 0.15f), Offset(size.width * 0.7f, y), s, cap = StrokeCap.Round)
                    drawLine(c.ink, Offset(size.width * 0.7f, y), Offset(size.width * 0.3f, size.height * 0.85f), s, cap = StrokeCap.Round)
                }
                Text("بازگشت", style = t.sectionLabel, color = c.ink)
            }
        }
        item(key = "head") { TabHeader("درباره‌ی برنامه") }
        item(key = "name") {
            Column(Modifier.fillMaxWidth().padding(top = 4.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Text(
                    context.getString(R.string.app_name),
                    style = t.barTitle.copy(fontSize = 24.sp, lineHeight = 36.sp),
                    color = c.ink,
                )
                if (version.isNotBlank()) {
                    Text("نسخه‌ی ${version.toFaDigits()}", style = t.sectionLabel, color = c.inkFaint)
                }
                Text(
                    "قرآن کریم با روایات اهل‌بیت علیهم‌السلام. رایگان، بدون تبلیغ، بدون ردیاب و بدون پرداخت.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = c.inkSoft,
                    textAlign = TextAlign.Center,
                    modifier = Modifier.padding(top = 6.dp),
                )
            }
        }
        item(key = "text") {
            AboutBlock(
                "متن قرآن و روایات",
                "متن قرآن کریم از Tanzil.net (رسم‌الخط عثمانی، بدون هیچ تغییری). روایات از «البرهان في تفسير القرآن» سید هاشم بحرانی و «تفسير القمي» علی بن ابراهیم قمی، " +
                    "با متن عربی altafsir.com (مؤسسه‌ی آل‌البیت) از مجموعه‌داده‌ی ThaqalaynTafsirData؛ فضیلت سوره‌ها از بخش «فضلها»ی البرهان، چاپ مؤسسة البعثة.",
            )
        }
        item(key = "translation") {
            AboutBlock(
                "ترجمه‌ها",
                "ترجمه‌ی فارسی آیه‌ها: محمدمهدی فولادوند، از Tanzil.net. ترجمه‌ی چاپی روایات البرهان، فضایل و تفسیر قمی: از کتابخانه‌ی دیجیتال قائمیه، با اجازه‌ی ناشران؛ " +
                    "جزئیات کامل هر منبع در زبانه‌ی «منابع» آمده است.",
            )
        }
        item(key = "machine") {
            AboutBlock(
                "ترجمه‌ی ماشینی",
                "برخی روایات که ترجمه‌ی چاپی‌شان پیدا نشد یا با متن عربی جور نبود، با هوش مصنوعی (ترجمه‌ی ماشینی) ترجمه شده‌اند. " +
                    "زیر هر کدام از این روایات برچسب «ترجمه‌ی ماشینی (هوش مصنوعی)» آمده است؛ این ترجمه‌ها ممکن است دقیق نباشند و متن عربی روایت ملاک است.",
                emphasis = true,
            )
        }
        item(key = "audio") {
            AboutBlock(
                "صوت تلاوت",
                "فایل‌های صوتی آیه‌به‌آیه هنگام پخش از everyayah.com دریافت می‌شوند و به اینترنت نیاز دارند. قاریان: " +
                    Reciters.all.joinToString("، ") { it.nameFa } + ". جز همین صوت، برنامه به اینترنت وصل نمی‌شود.",
            )
        }
        item(key = "fonts") {
            AboutBlock(
                "قلم‌ها",
                "Amiri Quran برای متن قرآن، Noto Naskh Arabic برای روایات و Vazirmatn برای متن فارسی؛ همه با مجوز SIL Open Font License.",
            )
        }
        item(key = "end") { FlatRule(Modifier.padding(top = 8.dp, start = 40.dp, end = 40.dp)) }
    }
}

@Composable
private fun AboutBlock(title: String, body: String, emphasis: Boolean = false) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(10.dp)
    Column(
        Modifier
            .fillMaxWidth()
            .clip(shape)
            .background(c.paperRaised)
            .border(Hairline, if (emphasis) c.vermilion.copy(alpha = 0.5f) else c.rule, shape)
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(title, style = TafsirTheme.type.sectionLabel, color = c.vermilion)
        Text(body, style = MaterialTheme.typography.bodyMedium, color = c.inkSoft)
    }
}
