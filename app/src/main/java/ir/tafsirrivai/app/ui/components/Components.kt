package ir.tafsirrivai.app.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.remember
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onLongClick
import androidx.compose.ui.semantics.semantics
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.InlineTextContent
import androidx.compose.foundation.text.appendInlineContent
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.Placeholder
import androidx.compose.ui.text.PlaceholderVerticalAlign
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.max
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.ui.theme.TafsirTheme

/** ارقام فارسی (۰–۹). */
fun Int.toFaDigits(): String = toString().toFaDigits()

fun String.toFaDigits(): String = buildString(length) {
    for (c in this@toFaDigits) append(if (c in '0'..'9') '۰' + (c - '0') else c)
}

/** خط افقی نازک (حداقل یک پیکسل). جای قاب و سایه. */
@Composable
fun ThinRule(modifier: Modifier = Modifier) {
    val color = TafsirTheme.colors.rule
    val px = with(LocalDensity.current) { 1f.toDp() }
    val thickness = max(px, 0.5.dp)
    Canvas(modifier.fillMaxWidth().height(thickness)) {
        drawLine(color, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), strokeWidth = size.height)
    }
}

/** نقطه‌ی کوچک شنگرفی: «این آیه/سوره روایت دارد». */
@Composable
fun NarrationDot(modifier: Modifier = Modifier, size: Dp = 5.dp) {
    val color = TafsirTheme.colors.vermilion
    Canvas(modifier.size(size)) { drawCircle(color) }
}

/**
 * شماره آیه (نئوپرشین تخت): ستاره‌ی هشت‌پر خطی آرام (پیش‌تر: شمسه‌ی طلایی تذهیب) با مرکز کاغذی و رقم فارسی لاجوردی‌ـجوهری (خوانا).
 * آیه‌ی دارای روایت: حلقه‌ی درونی و نقطه‌ی کوچک شنگرفی بالای شمسه و رقم شنگرفی (نشانگر «اینجا نگه دار»).
 */
@Composable
fun AyahNumberMarker(number: Int, hasNarrations: Boolean, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Box(modifier, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            drawFlatAyahMarker(
                center = Offset(size.width / 2, size.height / 2),
                r = minOf(size.width, size.height) / 2,
                c = c,
                hasNarrations = hasNarrations,
            )
        }
        Text(
            number.toFaDigits(),
            style = TafsirTheme.type.ayahNumber.let { if (number >= 100) it.copy(fontSize = 9.sp) else it.copy(fontSize = 10.5.sp) },
            color = if (hasNarrations) c.vermilion else c.ink,
            maxLines = 1,
            softWrap = false,
        )
    }
}

/** یک آیه برای نمایش پیوسته. */
data class AyahLine(val number: Int, val text: String, val hasNarrations: Boolean)

/**
 * متن پیوسته‌ی چند آیه (مثل مصحف) با شماره‌ی هر آیه به‌صورت inline در انتهای آن.
 * خروجی را به `Text(text, inlineContent = …)` بدهید.
 */
fun ayahParagraph(ayahs: List<AyahLine>, scale: Float = 1f): Pair<AnnotatedString, Map<String, InlineTextContent>> {
    val inline = HashMap<String, InlineTextContent>()
    val text = buildAnnotatedString {
        ayahs.forEachIndexed { i, a ->
            if (i > 0) append(' ')
            append(a.text)
            append('\u00A0')
            val id = "ayah-${a.number}"
            appendInlineContent(id, "(${a.number})")
            val side = (if (a.number >= 100) 34f else 31f).times(scale).sp
            inline[id] = InlineTextContent(
                Placeholder(width = side, height = side, placeholderVerticalAlign = PlaceholderVerticalAlign.TextCenter),
            ) { AyahNumberMarker(a.number, a.hasNarrations, Modifier.fillMaxSize()) }
        }
    }
    return text to inline
}

/** سرفصل سوره: نام خیلی بزرگ و ساده به شنگرفی، یک خط توضیح، و یک خط نازک. بدون کادر. */
@Composable
fun SurahHeader(name: String, meta: String, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Column(modifier.fillMaxWidth()) {
        Text(name, style = TafsirTheme.type.surahTitle, color = c.vermilion)
        Text(meta, style = TafsirTheme.type.surahMeta, color = c.inkSoft)
        ThinRule(Modifier.padding(top = 16.dp))
    }
}

/** برچسب کوچک بخش (مثلاً «البرهان · ۱۲ روایت»). */
@Composable
fun SectionLabel(text: String, modifier: Modifier = Modifier) {
    Text(text, style = TafsirTheme.type.sectionLabel, color = TafsirTheme.colors.inkFaint, modifier = modifier)
}

/**
 * کارت روایت: کارت گرد نرم با سایه‌ی ملایم، نوار شنگرفی در لبه‌ی شروع (راست)، شماره‌ی روایت در
 * شمسه‌ی طلایی کوچک، نام منبع اولیه شنگرفی، سند کوچک‌تر و کم‌رنگ، متن حدیث پررنگ و درشت.
 * [ref] ارجاع منبع (مثلاً در فضایل سوره) زیر متن، کوچک. متن روایت هیچ تغییری نمی‌کند.
 */
@Composable
fun NarrationCard(
    source: String?,
    marker: String?,
    isnad: String,
    matn: String,
    modifier: Modifier = Modifier,
    index: Int? = null,
    ref: String? = null,
    container: Color? = null,
    translation: String? = null,
    translationLabel: String? = null,
    onCopy: (() -> Unit)? = null,
    onShare: (() -> Unit)? = null,
) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val shape = RoundedCornerShape(8.dp)
    val bg = container ?: if (c.isDark) c.paperSunken else c.paper
    Box(
        modifier
            .fillMaxWidth()
            .clip(shape)
            .background(bg)
            .border(Hairline, c.rule, shape)
            .drawBehind {
                val bar = 2.dp.toPx()
                val x = if (layoutDirection == LayoutDirection.Rtl) size.width - bar else 0f
                drawRect(
                    c.vermilion,
                    topLeft = Offset(x, 0f),
                    size = androidx.compose.ui.geometry.Size(bar, size.height),
                )
            }
            .padding(start = 16.dp, end = 14.dp, top = 12.dp, bottom = 14.dp),
    ) {
        Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(
                Modifier.fillMaxWidth().height(28.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                if (index != null) {
                    Box(Modifier.size(28.dp), contentAlignment = Alignment.Center) {
                        Canvas(Modifier.fillMaxSize()) {
                            drawFlatStar(Offset(size.width / 2, size.height / 2), size.minDimension / 2, c, null)
                        }
                        Text(index.toFaDigits(), style = t.ayahNumber.copy(fontSize = 10.sp), color = c.ink, maxLines = 1, softWrap = false)
                    }
                }
                if (!source.isNullOrBlank()) {
                    Text(source, style = t.narrationSource, color = c.vermilion, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false))
                }
                Box(Modifier.weight(1f))
                if (!marker.isNullOrBlank() && marker != "-") Text(marker.toFaDigits(), style = t.narrationMarker, color = c.inkFaint, maxLines = 1)
            }
            if (isnad.isNotBlank()) Text(isnad, style = t.isnad, color = c.inkSoft)
            if (matn.isNotBlank()) Text(matn, style = t.matn, color = c.ink)
            if (!translation.isNullOrBlank()) {
                // ترجمه‌ی فارسی چاپ‌شده، آرام و زیر متن عربی (Vazirmatn، رنگ ملایم، بدون تزئین)
                Box(Modifier.padding(top = 6.dp).fillMaxWidth().height(Hairline).background(c.rule))
                Text(
                    translation,
                    style = t.narrationTranslation,
                    color = c.inkSoft,
                    modifier = Modifier.padding(top = 4.dp),
                )
                if (!translationLabel.isNullOrBlank()) {
                    Text(translationLabel, style = t.sectionLabel.copy(fontSize = 11.sp), color = c.inkFaint)
                }
            }
            if (!ref.isNullOrBlank()) {
                Text("مأخذ: ${ref.toFaDigits()}", style = t.sectionLabel.copy(fontSize = 11.sp), color = c.inkFaint, modifier = Modifier.padding(top = 2.dp))
            }
            if (onCopy != null || onShare != null) {
                Row(
                    Modifier.fillMaxWidth().padding(top = 2.dp),
                    horizontalArrangement = Arrangement.spacedBy(4.dp, Alignment.End),
                ) {
                    if (onCopy != null) CardTextAction("رونوشت", onCopy)
                    if (onShare != null) CardTextAction("هم‌رسانی", onShare)
                }
            }
        }
    }
}

/** ارقام فارسی با جداکننده‌ی هزارگان «٬». */
fun Int.toFaGrouped(): String = "%,d".format(java.util.Locale.US, this).replace(',', '٬').toFaDigits()

/** شماره‌ی سوره: کاشی خاتم هشت‌پر (لاجوردی/شنگرفی/فیروزه‌ای به‌ترتیب) با خط طلایی و رقم سفید. */
@Composable
fun SurahNumberBadge(number: Int, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    val tone = c.tileTone(number)
    Box(modifier.size(44.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val r = size.minDimension / 2
            val cx = size.width / 2
            val cy = size.height / 2
            val star = khatamPath(cx, cy, r * 0.98f)
            drawPath(star, tone.deep)
            drawPath(star, c.gold, style = Stroke(1.2.dp.toPx()))
            drawPath(khatamPath(cx, cy, r * 0.8f), tone.bg.copy(alpha = 0.75f), style = Stroke(0.8.dp.toPx()))
        }
        Text(
            number.toFaDigits(),
            style = TafsirTheme.type.narrationMarker.copy(fontWeight = FontWeight.Bold, fontSize = if (number >= 100) 11.sp else 12.5.sp),
            color = tone.on,
            maxLines = 1,
            softWrap = false,
        )
    }
}

/** نشان کوچک «فضایل» کنار سوره‌هایی که روایت فضیلت قرائت دارند: شمسه‌ی ریز + برچسب طلایی. */
@Composable
fun VirtueBadge(modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Row(
        modifier
            .clip(RoundedCornerShape(4.dp))
            .background(c.gold.copy(alpha = if (c.isDark) 0.14f else 0.12f))
            .border(Hairline, c.gold.copy(alpha = 0.8f), RoundedCornerShape(4.dp))
            .padding(start = 4.dp, end = 6.dp, top = 0.dp, bottom = 0.dp)
            .semantics { contentDescription = "دارای روایت فضیلت سوره" },
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(3.dp),
    ) {
        Canvas(Modifier.size(7.dp)) {
            val p = androidx.compose.ui.graphics.Path().apply {
                moveTo(size.width / 2, 0f); lineTo(size.width, size.height / 2); lineTo(size.width / 2, size.height); lineTo(0f, size.height / 2); close()
            }
            drawPath(p, c.turquoise)
        }
        Text("فضایل", style = TafsirTheme.type.sectionLabel.copy(fontSize = 10.sp, lineHeight = 14.sp), color = c.goldText, maxLines = 1)
    }
}

/**
 * سرلوح تخت نئوپرشین بالای هر سوره (نوار کاشی گره + بلوک لاجوردی با نام سوره؛ پیش‌تر تذهیب: کنگره و تاج، لوح لاجوردی با گره، جدول طلایی و شنگرفی، دو اسلیمی،
 * و نام سوره در کتیبه. نگه داشتن روی سرلوح (یا زدن چیپ «فضیلت سوره») برگه‌ی فضایل را باز می‌کند.
 */
@Composable
fun Sarlowh(
    nameAr: String,
    number: Int,
    nameFa: String,
    meccan: Boolean,
    ayahCount: Int,
    juz: Int,
    modifier: Modifier = Modifier,
    virtueCount: Int = 0,
    onShowVirtues: (() -> Unit)? = null,
) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val haptic = LocalHapticFeedback.current
    val show by rememberUpdatedState(onShowVirtues)
    val band = 58.dp
    Column(modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            Modifier
                .padding(horizontal = 6.dp)
                .fillMaxWidth()
                .height(132.dp)
                .drawBehind { drawIlluminatedPanel(c) }
                .pointerInput(Unit) {
                    detectTapGestures(onLongPress = {
                        show?.let { f -> haptic.performHapticFeedback(HapticFeedbackType.LongPress); f() }
                    })
                }
                .semantics {
                    if (onShowVirtues != null) onLongClick(label = "فضیلت سوره") { show?.invoke(); true }
                },
            contentAlignment = Alignment.Center,
        ) {
            Text(
                nameAr,
                style = t.surahTitle.copy(fontSize = 30.sp, lineHeight = 44.sp),
                color = c.cartoucheInk,
                textAlign = TextAlign.Center,
                maxLines = 1,
            )
        }
        Row(
            Modifier.padding(top = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Text("سوره‌ی ${number.toFaDigits()} · $nameFa", style = t.sectionLabel, color = c.inkSoft)
            Text("·", style = t.sectionLabel, color = c.inkFaint)
            RevelationGlyph(meccan, color = c.vermilion)
            Text(if (meccan) "مکی" else "مدنی", style = t.sectionLabel, color = c.inkSoft)
            Text("·", style = t.sectionLabel, color = c.inkFaint)
            Text("${ayahCount.toFaDigits()} آیه", style = t.sectionLabel, color = c.inkSoft)
            Text("·", style = t.sectionLabel, color = c.inkFaint)
            Text("جزء ${juz.toFaDigits()}", style = t.sectionLabel, color = c.inkSoft)
        }
        if (onShowVirtues != null) {
            Row(
                Modifier
                    .padding(top = 10.dp)
                    .clip(RoundedCornerShape(6.dp))
                    .background(c.turquoise.copy(alpha = if (c.isDark) 0.16f else 0.1f))
                    .border(Hairline, c.gold, RoundedCornerShape(6.dp))
                    .clickable(role = Role.Button, onClickLabel = "فضیلت سوره") { onShowVirtues() }
                    .padding(horizontal = 12.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Canvas(Modifier.size(14.dp)) {
                    val k = khatamPath(size.width / 2, size.height / 2, size.minDimension / 2)
                    drawPath(k, c.turquoise)
                    drawPath(k, c.gold, style = Stroke(0.8.dp.toPx()))
                    drawCircle(c.vermilion, radius = size.minDimension * 0.12f)
                }
                Text(
                    if (virtueCount > 0) "فضیلت سوره · ${virtueCount.toFaDigits()} روایت" else "فضیلت سوره",
                    style = t.sectionLabel,
                    color = c.goldText,
                )
            }
        }
        FlatRule(Modifier.padding(top = 14.dp))
    }
}

/** کنش متنی کوچک و آرام پایین کارت روایت (ناحیه‌ی لمس دست‌کم ۴۰dp). */
@Composable
private fun CardTextAction(label: String, onClick: () -> Unit) {
    val c = TafsirTheme.colors
    Box(
        Modifier
            .height(40.dp)
            .clip(RoundedCornerShape(6.dp))
            .clickable(role = Role.Button, onClick = onClick)
            .padding(horizontal = 10.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, style = TafsirTheme.type.sectionLabel, color = c.goldText, maxLines = 1)
    }
}
