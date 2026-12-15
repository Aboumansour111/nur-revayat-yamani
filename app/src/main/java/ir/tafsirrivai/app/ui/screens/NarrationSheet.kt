package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.FlatHandle
import ir.tafsirrivai.app.ui.components.drawFlatStar
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.material3.ripple
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.style.TextAlign
import ir.tafsirrivai.app.ui.components.AyahNumberMarker
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.GoldRule
import ir.tafsirrivai.app.ui.components.drawShamseh
import ir.tafsirrivai.app.ui.components.khatamPath
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.Bookmarks
import ir.tafsirrivai.app.ShareText
import ir.tafsirrivai.app.ui.components.NarrationCard
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** حداکثر کلمه‌های آیه در بالای برگه (بقیه «…»). */
private const val SHORT_AYAH_WORDS = 14

/**
 * برگه‌ی روایات: مثل یک برگ کاغذ از پایین روی کتاب می‌آید. بالا آیه‌ی کوتاه‌شده، بعد چیپ منابع
 * با تعداد روایت، و کارت هر روایت. بدون سایه‌ی سنگین؛ فقط خط و فاصله.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NarrationSheet(
    surah: QuranDb.SurahInfo,
    ayah: QuranDb.AyahItem,
    onDismiss: () -> Unit,
    onPlayAyah: (() -> Unit)? = null,
    onPlayFrom: (() -> Unit)? = null,
) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = false)
    val data by produceState<List<QuranDb.SourceNarrations>?>(null, ayah.id) {
        value = withContext(Dispatchers.IO) {
            runCatching { QuranDb.narrations(context, ayah.id) }.getOrDefault(emptyList())
        }
    }
    // منبع انتخاب‌شده (۰ = هنوز انتخاب نشده ← اولین منبعی که روایت دارد).
    var picked by rememberSaveable(ayah.id) { mutableIntStateOf(0) }

    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = sheetState,
        // برگه‌ی کاملاً بازشده زیر ساعت و نوار وضعیت نرود.
        modifier = Modifier.windowInsetsPadding(WindowInsets.statusBars),
        shape = RoundedCornerShape(topStart = 16.dp, topEnd = 16.dp),
        containerColor = c.paperRaised,
        contentColor = c.ink,
        tonalElevation = 0.dp,
        scrimColor = Color.Black.copy(alpha = 0.32f),
        dragHandle = { Box(Modifier.fillMaxWidth().padding(vertical = 8.dp), contentAlignment = Alignment.Center) { FlatHandle() } },
    ) {
        val sources = data
        val current = sources?.let { list ->
            list.firstOrNull { it.sourceId == picked && it.blocks.isNotEmpty() }
                ?: list.firstOrNull { it.count > 0 }
                ?: list.firstOrNull { it.blocks.isNotEmpty() }
        }
        LazyColumn(
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 40.dp),
            verticalArrangement = Arrangement.spacedBy(0.dp),
        ) {
            item(key = "head") {
                Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        AyahNumberMarker(ayah.number, hasNarrations = true, modifier = Modifier.size(40.dp))
                        Column(Modifier.weight(1f)) {
                            Text("روایات آیه", style = TafsirTheme.type.sectionLabel, color = c.vermilion)
                            Text(
                                "سوره‌ی ${surah.nameFa} · آیه‌ی ${ayah.number.toFaDigits()}",
                                style = MaterialTheme.typography.titleSmall,
                                color = c.ink,
                            )
                        }
                        BookmarkToggle(ayah.id)
                    }
                    Text(
                        shorten(ayah.text),
                        style = TafsirTheme.type.ayah.copy(fontSize = 21.sp, lineHeight = 42.sp),
                        color = c.ink,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (onPlayAyah != null || onPlayFrom != null) {
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            if (onPlayAyah != null) SheetAction("پخش این آیه", MediaGlyph.Play, onPlayAyah)
                            if (onPlayFrom != null) SheetAction("پخش تا پایان سوره", MediaGlyph.Play, onPlayFrom)
                        }
                    }
                    val ayahText = remember(ayah.id) { ShareText.ayah(surah.nameFa, ayah.number, ayah.text, ayah.translation) }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        SheetAction("رونوشت آیه", null) { ShareText.copy(context, ayahText) }
                        SheetAction("هم‌رسانی آیه", null) { ShareText.share(context, ayahText) }
                    }
                }
            }
            if (sources == null) {
                item(key = "loading") {
                    Text(
                        "…",
                        style = MaterialTheme.typography.bodyLarge,
                        color = c.inkFaint,
                        modifier = Modifier.padding(vertical = 24.dp),
                    )
                }
                return@LazyColumn
            }
            item(key = "chips") {
                SourceSegments(
                    sources = sources,
                    selectedId = current?.sourceId,
                    onPick = { picked = it },
                    modifier = Modifier.padding(top = 14.dp, bottom = 6.dp),
                )
            }
            if (current == null) {
                item(key = "empty") {
                    Text(
                        "برای این آیه در البرهان و تفسیر قمی روایتی ثبت نشده است.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = c.inkSoft,
                        modifier = Modifier.padding(vertical = 28.dp),
                    )
                }
                return@LazyColumn
            }
            var counter = 0
            current.blocks.forEach { block ->
                if (block.ayahFrom != block.ayahTo) {
                    item(key = "range-${block.blockId}") {
                        RangeNote(block.ayahFrom, block.ayahTo, Modifier.padding(top = 16.dp))
                    }
                }
                val numbered = block.items.map { n -> n to (if (n.isHeading) null else ++counter) }
                items(numbered, key = { "n-${it.first.id}" }) { (n, index) ->
                    if (n.isHeading) {
                        Text(
                            (n.isnad + " " + n.matn).trim(),
                            style = TafsirTheme.type.narrationSource,
                            color = c.inkSoft,
                            textAlign = TextAlign.Center,
                            modifier = Modifier.fillMaxWidth().padding(top = 20.dp),
                        )
                    } else {
                        val shareText = {
                            ShareText.narration(
                                current.nameFa, surah.nameFa, ayah.number, n.sourceName, n.isnad, n.matn,
                                n.translation, n.translationLabel,
                            )
                        }
                        NarrationCard(
                            onCopy = { ShareText.copy(context, shareText()) },
                            onShare = { ShareText.share(context, shareText()) },
                            source = n.sourceName,
                            marker = n.marker,
                            isnad = n.isnad,
                            matn = n.matn,
                            translation = n.translation,
                            translationLabel = n.translationLabel,
                            index = index,
                            modifier = Modifier.padding(top = 14.dp),
                        )
                    }
                }
            }
            item(key = "end") { FlatRule(Modifier.padding(top = 24.dp)) }
        }
    }
}

private fun shorten(text: String): String {
    val words = text.split(' ')
    return if (words.size <= SHORT_AYAH_WORDS) text else words.take(SHORT_AYAH_WORDS).joinToString(" ") + " …"
}

/** دستگیره‌ی برگه: یک خط کوتاه نازک، نه دکمه. */
@Composable
private fun SheetHandle() {
    val color = TafsirTheme.colors.rule
    Box(Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 14.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.width(36.dp).height(3.dp)) {
            drawLine(color, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), strokeWidth = size.height)
        }
    }
}

/**
 * انتخاب منبع به‌شکل کنترل بخش‌بندی‌شده: یک نوار فرورفته با قاب مویی؛ بخش انتخاب‌شده برگه‌ای روشن
 * با قاب مویی شنگرفی و تعداد روایت در یک نشان کوچک. منبع بدون روایت کم‌رنگ و غیرفعال است.
 */
@Composable
private fun SourceSegments(
    sources: List<QuranDb.SourceNarrations>,
    selectedId: Int?,
    onPick: (Int) -> Unit,
    modifier: Modifier = Modifier,
) {
    val c = TafsirTheme.colors
    val outer = RoundedCornerShape(50)
    val inner = RoundedCornerShape(50)
    Row(
        modifier
            .fillMaxWidth()
            .height(48.dp)
            .clip(outer)
            .background(c.paperSunken)
            .border(Hairline, c.rule, outer)
            .padding(3.dp)
            .selectableGroup(),
        horizontalArrangement = Arrangement.spacedBy(3.dp),
    ) {
        sources.forEach { s ->
            val selected = s.sourceId == selectedId
            val enabled = s.blocks.isNotEmpty()
            val bg by animateColorAsState(if (selected) c.lapis else c.paperSunken, tween(200), label = "seg")
            val edge by animateColorAsState(if (selected) c.gold else Color.Transparent, tween(200), label = "segEdge")
            val fg = when {
                selected -> c.onLapis
                enabled -> c.ink
                else -> c.inkFaint
            }
            Row(
                Modifier
                    .weight(1f)
                    .fillMaxHeight()
                    .clip(inner)
                    .background(bg)
                    .border(Hairline, edge, inner)
                    .selectable(
                        selected = selected,
                        enabled = enabled,
                        role = Role.Tab,
                        interactionSource = remember { MutableInteractionSource() },
                        indication = ripple(color = c.vermilion),
                        onClick = { onPick(s.sourceId) },
                    ),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Center,
            ) {
                Text(s.nameFa, style = MaterialTheme.typography.labelLarge, color = fg, maxLines = 1)
                Box(
                    Modifier
                        .padding(start = 8.dp)
                        .clip(RoundedCornerShape(50))
                        .background(if (selected) c.goldBright.copy(alpha = 0.22f) else c.paper.copy(alpha = 0.6f))
                        .padding(horizontal = 7.dp, vertical = 1.dp),
                ) {
                    Text(s.count.toFaDigits(), style = TafsirTheme.type.narrationMarker, color = if (selected) c.goldBright else c.inkFaint)
                }
            }
        }
    }
}

/** یادداشت بازه: «این روایات درباره آیات x تا y است» در نواری بسیار کم‌رنگ شنگرفی با ستاره‌ی کوچک. */
@Composable
private fun RangeNote(from: Int, to: Int, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Row(
        modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(8.dp))
            .background(c.gold.copy(alpha = if (c.isDark) 0.12f else 0.1f))
            .border(Hairline, c.gold.copy(alpha = 0.5f), RoundedCornerShape(8.dp))
            .padding(horizontal = 12.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Canvas(Modifier.size(14.dp)) {
            drawFlatStar(Offset(size.width / 2, size.height / 2), size.minDimension / 2, c, null)
        }
        Text(
            "این روایات درباره آیات ${from.toFaDigits()} تا ${to.toFaDigits()} است",
            style = TafsirTheme.type.sectionLabel,
            color = c.goldText,
        )
    }
}

/** دکمه‌ی «نشانک» در سر برگه: روشن = لاجوردی تخت. */
@Composable
private fun BookmarkToggle(ayahId: Int) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    var on by rememberSaveable(ayahId) { androidx.compose.runtime.mutableStateOf(Bookmarks.has(context, ayahId)) }
    val shape = RoundedCornerShape(50)
    Box(
        Modifier
            .clip(shape)
            .background(if (on) c.tileLapis else Color.Transparent)
            .border(Hairline, if (on) c.tileLapis else c.rule, shape)
            .selectable(selected = on, role = Role.Checkbox, onClick = { on = Bookmarks.toggle(context, ayahId) })
            .padding(horizontal = 12.dp, vertical = 6.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            if (on) "نشانک‌شده" else "نشانک",
            style = TafsirTheme.type.sectionLabel,
            color = if (on) c.onLapis else c.inkSoft,
            maxLines = 1,
        )
    }
}

/** دکمه‌ی کوچک تخت در سر برگه (پخش، رونوشت، هم‌رسانی): خط مویی، بدون سایه. */
@Composable
internal fun SheetAction(label: String, glyph: MediaGlyph?, onClick: () -> Unit) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(10.dp)
    Row(
        Modifier
            .height(40.dp)
            .clip(shape)
            .border(Hairline, c.rule, shape)
            .clickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = ripple(color = c.tileLapis),
                role = Role.Button,
                onClick = onClick,
            )
            .padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(7.dp),
    ) {
        if (glyph != null) Canvas(Modifier.size(10.dp)) { drawMediaGlyph(glyph, c.tileLapis.let { if (c.isDark) c.goldText else it }) }
        Text(label, style = TafsirTheme.type.sectionLabel, color = c.ink, maxLines = 1)
    }
}
