package ir.tafsirrivai.app.ui.screens

import androidx.compose.ui.draw.drawBehind
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.FlatHandle
import ir.tafsirrivai.app.ui.components.drawFlatStar
import ir.tafsirrivai.app.ui.components.drawGirihTiles
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.interaction.MutableInteractionSource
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
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import ir.tafsirrivai.app.ui.components.drawCalmFrame
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.ui.components.GoldRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.NarrationCard
import ir.tafsirrivai.app.ui.components.drawSarlowh
import ir.tafsirrivai.app.ui.components.drawShamseh
import ir.tafsirrivai.app.ui.components.gerehLatticePath
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * برگه‌ی «فضیلت سوره»: روایات فضیلت و ثواب قرائت سوره (بخش «فضلها» در آغاز هر سوره‌ی البرهان).
 * با نگه داشتن نام سوره در فهرست یا سرلوح صفحه‌ی خواندن باز می‌شود. متن روایات بدون تغییر.
 * اگر منبع دیگری (مثلاً تفسیر قمی) بخش مشابه داشته باشد، چیپ جدا می‌گیرد؛ قمی فعلاً چنین بخشی ندارد.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun VirtuesSheet(surah: QuranDb.SurahInfo, onDismiss: () -> Unit) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = false)
    val data by produceState<List<QuranDb.SourceVirtues>?>(null, surah.id) {
        value = withContext(Dispatchers.IO) {
            runCatching { QuranDb.virtues(context, surah.id) }.getOrDefault(emptyList())
        }
    }
    var picked by rememberSaveable(surah.id) { mutableIntStateOf(0) }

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
        val current = sources?.firstOrNull { it.sourceId == picked } ?: sources?.firstOrNull()
        LazyColumn(contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 40.dp)) {
            item(key = "head") {
                Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("فضیلت و ثواب قرائت سوره", style = t.sectionLabel, color = c.vermilion)
                    Box(
                        Modifier
                            .padding(top = 8.dp)
                            .fillMaxWidth()
                            .height(100.dp)
                            .drawBehind { drawCalmFrame(c) },
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            surah.nameAr,
                            style = t.surahTitle.copy(fontSize = 25.sp, lineHeight = 38.sp),
                            color = c.cartoucheInk,
                            maxLines = 1,
                        )
                    }
                    Text(
                        "سوره‌ی ${surah.id.toFaDigits()} · ${surah.nameFa}",
                        style = MaterialTheme.typography.titleSmall,
                        color = c.ink,
                        modifier = Modifier.padding(top = 10.dp),
                    )
                }
            }
            if (sources == null) {
                item(key = "loading") {
                    Text("…", color = c.inkFaint, modifier = Modifier.padding(vertical = 24.dp))
                }
                return@LazyColumn
            }
            if (current == null) {
                item(key = "empty") { EmptyVirtues() }
                return@LazyColumn
            }
            item(key = "chips") {
                Row(
                    Modifier.fillMaxWidth().padding(top = 14.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
                ) {
                    sources.forEach { s ->
                        SourceChip(s.nameFa, s.items.size, selected = s.sourceId == current.sourceId) { picked = s.sourceId }
                    }
                }
            }
            item(key = "heading") {
                Column(Modifier.fillMaxWidth().padding(top = 14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        "«${current.heading}»",
                        style = t.barTitle,
                        color = c.vermilion,
                        textAlign = TextAlign.Center,
                    )
                    FlatRule(Modifier.padding(top = 4.dp))
                }
            }
            itemsIndexed(current.items, key = { _, v -> "v-${v.id}" }) { i, v ->
                NarrationCard(
                    source = v.sourceName,
                    marker = v.marker,
                    isnad = v.isnad,
                    matn = v.matn,
                    index = i + 1,
                    ref = v.ref,
                    translation = v.translation,
                    translationLabel = v.translationLabel,
                    modifier = Modifier.padding(top = 14.dp),
                )
            }
            item(key = "end") { FlatRule(Modifier.padding(top = 24.dp)) }
        }
    }
}

@Composable
private fun EmptyVirtues() {
    val c = TafsirTheme.colors
    Column(
        Modifier.fillMaxWidth().padding(vertical = 30.dp, horizontal = 12.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Canvas(Modifier.size(40.dp)) {
            drawFlatStar(Offset(size.width / 2, size.height / 2), size.minDimension / 2, c, null)
        }
        Text(
            "برای این سوره در منابع موجود (البرهان و تفسیر قمی) روایتی دربارهٔ فضیلت قرائت ثبت نشده است.",
            style = MaterialTheme.typography.bodyMedium,
            color = c.inkSoft,
            textAlign = TextAlign.Center,
        )
        Text(
            "فضیلت هر سوره‌ی قرآن کریم بی‌پایان است؛ این بخش فقط روایات همین دو منبع را نشان می‌دهد.",
            style = TafsirTheme.type.sectionLabel,
            color = c.inkFaint,
            textAlign = TextAlign.Center,
        )
    }
}

@Composable
private fun SourceChip(name: String, count: Int, selected: Boolean, onClick: () -> Unit) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(50)
    val bg by animateColorAsState(if (selected) c.lapis else c.paperSunken, tween(200), label = "chip")
    Row(
        Modifier
            .clip(shape)
            .background(bg)
            .border(Hairline, if (selected) c.gold else c.rule, shape)
            .selectable(
                selected = selected,
                role = Role.Tab,
                interactionSource = remember { MutableInteractionSource() },
                indication = ripple(color = c.gold),
                onClick = onClick,
            )
            .padding(horizontal = 14.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(name, style = MaterialTheme.typography.labelLarge, color = if (selected) c.onLapis else c.ink)
        Text(
            "${count.toFaDigits()} روایت",
            style = TafsirTheme.type.narrationMarker,
            color = if (selected) c.goldBright else c.inkFaint,
        )
    }
}

/** دستگیره‌ی برگه: خط کوتاه طلایی با شمسه‌ی ریز. */
@Composable
internal fun GoldHandle() {
    val c = TafsirTheme.colors
    Box(Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 12.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.size(width = 56.dp, height = 10.dp)) {
            val y = size.height / 2
            drawLine(c.gold.copy(alpha = 0.8f), Offset(0f, y), Offset(size.width * 0.38f, y), 2.dp.toPx())
            drawLine(c.gold.copy(alpha = 0.8f), Offset(size.width * 0.62f, y), Offset(size.width, y), 2.dp.toPx())
            drawFlatStar(Offset(size.width / 2, y), size.height / 2, c, null)
        }
    }
}
