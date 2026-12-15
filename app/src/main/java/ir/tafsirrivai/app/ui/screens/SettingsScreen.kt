package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.StatusBarIconsForPaperBackground
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.AppSettings
import ir.tafsirrivai.app.Reciters
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.theme.TafsirTheme

/** زبانه‌ی «تنظیمات»: حالت نمایش (سیستم/روز/شب) و اندازه‌ی قلم، با پیش‌نمایش زنده. */
@Composable
fun SettingsScreen(
    themeMode: Int,
    fontScale: Float,
    onThemeMode: (Int) -> Unit,
    onFontScale: (Float) -> Unit,
    bottomPadding: Dp,
    faScale: Float = fontScale,
    onFaScale: (Float) -> Unit = {},
) {
    StatusBarIconsForPaperBackground()
    var showAbout by rememberSaveable { mutableStateOf(false) }
    if (showAbout) {
        BackHandler { showAbout = false }
        AboutScreen(bottomPadding, onBack = { showAbout = false })
        return
    }
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    LazyColumn(
        Modifier.fillMaxSize().flatBackground(),
        contentPadding = PaddingValues(
            top = insets.calculateTopPadding() + 24.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding + 16.dp,
        ),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        item(key = "head") { TabHeader("تنظیمات") }
        item(key = "theme") {
            SettingCard("حالت نمایش") {
                Segments(
                    labels = listOf("مثل گوشی", "روز", "شب"),
                    selected = themeMode,
                    onSelect = onThemeMode,
                )
            }
        }
        item(key = "scale") {
            val sizes = listOf("کوچک", "معمولی", "بزرگ", "خیلی بزرگ")
            fun idx(v: Float) = AppSettings.FontScales.indexOfFirst { it == v }.let { if (it < 0) 1 else it }
            SettingCard("اندازه‌ی قلم") {
                Text("متن عربی (آیه‌ها و روایات)", style = t.sectionLabel, color = c.inkSoft)
                Segments(
                    labels = sizes,
                    selected = idx(fontScale),
                    onSelect = { onFontScale(AppSettings.FontScales[it]) },
                )
                Text("متن فارسی (ترجمه‌ها)", style = t.sectionLabel, color = c.inkSoft, modifier = Modifier.padding(top = 4.dp))
                Segments(
                    labels = sizes,
                    selected = idx(faScale),
                    onSelect = { onFaScale(AppSettings.FontScales[it]) },
                )
                Box(Modifier.padding(top = 6.dp).fillMaxWidth().height(Hairline).background(c.rule))
                Text("پیش‌نمایش", style = t.sectionLabel, color = c.inkFaint)
                Text("بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ", style = t.ayah, color = c.ink, modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
                // ترجمه‌ی فولادوند همین آیه، عیناً
                Text("به نام خداوند رحمتگر مهربان", style = t.ayahTranslation, color = c.inkSoft, modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
                // نمونه‌ی خنثی (نه متن حدیث ساختگی): فقط اندازه‌ی قلم روایت و ترجمه‌اش را نشان می‌دهد
                Text("نمونه‌ی اندازه‌ی متن روایت", style = t.matn, color = c.ink)
                Text("نمونه‌ی اندازه‌ی ترجمه‌ی روایت", style = t.narrationTranslation, color = c.inkSoft)
            }
        }
        item(key = "reciter") { ReciterCard() }
        item(key = "about") {
            val shape = RoundedCornerShape(10.dp)
            Row(
                Modifier
                    .fillMaxWidth()
                    .clip(shape)
                    .background(c.paperRaised)
                    .border(Hairline, c.rule, shape)
                    .clickable(role = Role.Button, onClickLabel = "باز کردن درباره‌ی برنامه") { showAbout = true }
                    .padding(horizontal = 16.dp, vertical = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f)) {
                    Text("درباره‌ی برنامه", style = MaterialTheme.typography.titleSmall, color = c.ink)
                    Text("نسخه، منابع متن و ترجمه، منبع صوت", style = MaterialTheme.typography.bodySmall, color = c.inkSoft)
                }
                Canvas(Modifier.size(14.dp)) {
                    val sw = 1.5.dp.toPx()
                    val y = size.height / 2
                    drawLine(c.inkSoft, Offset(size.width * 0.7f, size.height * 0.15f), Offset(size.width * 0.3f, y), sw)
                    drawLine(c.inkSoft, Offset(size.width * 0.3f, y), Offset(size.width * 0.7f, size.height * 0.85f), sw)
                }
            }
        }
        item(key = "note") {
            Text(
                "اندازه‌ی متن عربی روی آیه‌ها و روایات، و اندازه‌ی متن فارسی روی ترجمه‌ها و برچسب‌ها اثر می‌گذارد. همه‌ی این انتخاب‌ها فقط روی همین گوشی ذخیره می‌شوند.",
                style = MaterialTheme.typography.bodySmall, color = c.inkSoft,
                modifier = Modifier.padding(horizontal = 4.dp),
            )
        }
        item(key = "end") { FlatRule(Modifier.padding(top = 8.dp, start = 40.dp, end = 40.dp)) }
    }
}

@Composable
private fun SettingCard(title: String, content: @Composable () -> Unit) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(10.dp)
    Column(
        Modifier.fillMaxWidth().clip(shape).background(c.paperRaised).border(Hairline, c.rule, shape).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Text(title, style = TafsirTheme.type.sectionLabel, color = c.vermilion)
        content()
    }
}

/** گزینه‌های تخت کنار هم؛ گزینه‌ی فعال لاجوردی. */
@Composable
private fun Segments(labels: List<String>, selected: Int, onSelect: (Int) -> Unit) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(8.dp)
    Row(
        Modifier.fillMaxWidth().clip(shape).background(c.paper).border(Hairline, c.rule, shape).selectableGroup(),
        horizontalArrangement = Arrangement.spacedBy(0.dp),
    ) {
        labels.forEachIndexed { i, label ->
            val on = i == selected
            Box(
                Modifier
                    .weight(1f)
                    .height(44.dp)
                    .padding(3.dp)
                    .clip(RoundedCornerShape(6.dp))
                    .background(if (on) c.tileLapis else androidx.compose.ui.graphics.Color.Transparent)
                    .selectable(selected = on, role = Role.RadioButton, onClick = { onSelect(i) }),
                contentAlignment = Alignment.Center,
            ) {
                Text(label, style = MaterialTheme.typography.labelLarge, color = if (on) c.onLapis else c.inkSoft, maxLines = 1)
            }
        }
    }
}

/** انتخاب قاری برای پخش آنلاین آیه‌ها (everyayah.com)؛ در AppSettings ذخیره می‌شود. */
@Composable
private fun ReciterCard() {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    var current by remember { mutableStateOf(AppSettings.reciter(context)) }
    SettingCard("قاری تلاوت") {
        Column(Modifier.fillMaxWidth().selectableGroup()) {
            Reciters.all.forEachIndexed { i, r ->
                val on = r.folder == current
                if (i > 0) Box(Modifier.fillMaxWidth().height(Hairline).background(c.rule))
                Row(
                    Modifier
                        .fillMaxWidth()
                        .height(48.dp)
                        .selectable(selected = on, role = Role.RadioButton, onClick = {
                            current = r.folder
                            AppSettings.setReciter(context, r.folder)
                        }),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Canvas(Modifier.size(18.dp)) {
                        val sw = 1.5.dp.toPx()
                        drawCircle(if (on) c.tileLapis else c.inkFaint, radius = size.minDimension / 2 - sw / 2, style = Stroke(sw))
                        if (on) drawCircle(c.tileLapis, radius = size.minDimension * 0.24f, center = Offset(size.width / 2, size.height / 2))
                    }
                    Text(r.nameFa, style = MaterialTheme.typography.bodyMedium, color = if (on) c.ink else c.inkSoft, maxLines = 1)
                }
            }
        }
        Text(
            "پخش صوت به اینترنت نیاز دارد و فایل‌ها از everyayah.com دریافت می‌شوند. برای پخش، روی آیه نگه دارید یا دکمه‌ی پخش بالای صفحه‌ی خواندن را بزنید.",
            style = MaterialTheme.typography.bodySmall, color = c.inkSoft,
        )
    }
}
