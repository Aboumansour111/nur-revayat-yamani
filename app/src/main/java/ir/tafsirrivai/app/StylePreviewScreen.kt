package ir.tafsirrivai.app

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.ui.components.AyahLine
import ir.tafsirrivai.app.ui.components.AyahNumberMarker
import ir.tafsirrivai.app.ui.components.NarrationCard
import ir.tafsirrivai.app.ui.components.NarrationDot
import ir.tafsirrivai.app.ui.components.SectionLabel
import ir.tafsirrivai.app.ui.components.SurahHeader
import ir.tafsirrivai.app.ui.components.ThinRule
import ir.tafsirrivai.app.ui.components.ayahParagraph
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private sealed interface PreviewLoadState {
    data object Loading : PreviewLoadState
    data class Ready(val stats: QuranDb.Stats, val sample: QuranDb.Sample) : PreviewLoadState
    data class Failed(val message: String) : PreviewLoadState
}

/**
 * صفحه‌ی پیش‌نمایش سبک‌ها (مرحله ۳) با داده‌ی واقعی دیتابیس. از مرحله ۴ دیگر صفحه‌ی شروع نیست
 * (شروع: فهرست سوره‌ها در [MainActivity])؛ برای بررسی تم نگه داشته شده است.
 */
@Composable
fun StylePreviewScreen() {
    val context = LocalContext.current
    var state by remember { mutableStateOf<PreviewLoadState>(PreviewLoadState.Loading) }
    LaunchedEffect(Unit) {
        state = withContext(Dispatchers.IO) {
            try {
                PreviewLoadState.Ready(QuranDb.stats(context), QuranDb.sample(context))
            } catch (e: Exception) {
                PreviewLoadState.Failed(e.toString())
            }
        }
    }
    val c = TafsirTheme.colors

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(c.paper)
            .safeDrawingPadding()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 24.dp, vertical = 32.dp),
        verticalArrangement = Arrangement.spacedBy(20.dp),
    ) {
        when (val s = state) {
            PreviewLoadState.Loading -> Text("در حال آماده‌سازی دیتابیس…", style = MaterialTheme.typography.bodyLarge)
            is PreviewLoadState.Failed -> Text("خطا در باز کردن دیتابیس:\n${s.message}", color = c.vermilion)
            is PreviewLoadState.Ready -> PreviewReady(s)
        }
    }
}

@Composable
private fun PreviewReady(s: PreviewLoadState.Ready) {
    val c = TafsirTheme.colors
    val sample = s.sample
    val rev = if (sample.revelation == "meccan") "مکی" else "مدنی"
    SurahHeader(
        name = sample.surahName,
        meta = "${sample.surahNameFa} · $rev · ${sample.ayahCount.toFaDigits()} آیه",
    )

    val (text, inline) = remember(sample) {
        ayahParagraph(sample.ayahs.map { AyahLine(it.number, it.text, it.narrationCount > 0) })
    }
    Text(text, inlineContent = inline, style = TafsirTheme.type.ayah, color = c.ink, modifier = Modifier.fillMaxWidth())

    ThinRule()
    sample.narration?.let { n ->
        SectionLabel("نمونهٔ روایت · ${n.sourceFa} · آیه ${2.toFaDigits()}")
        NarrationCard(source = n.sourceName, marker = n.marker, isnad = n.isnad, matn = n.matn)
        ThinRule()
    }

    // راهنمای نشانه‌ها
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        AyahNumberMarker(7, hasNarrations = false, modifier = Modifier.size(24.dp))
        Text("شماره آیه", style = MaterialTheme.typography.bodySmall, color = c.inkSoft)
        AyahNumberMarker(255, hasNarrations = true, modifier = Modifier.size(30.dp))
        Text("آیهٔ دارای روایت", style = MaterialTheme.typography.bodySmall, color = c.inkSoft)
        NarrationDot()
        Text("نشانگر روایت", style = MaterialTheme.typography.bodySmall, color = c.inkSoft)
    }

    Text(
        "سوره‌ها ${s.stats.surahs.toFaDigits()} · آیه‌ها ${s.stats.ayahs.toFaDigits()} · روایت‌ها ${s.stats.narrations.toFaDigits()} · " +
            if (s.stats.ftsOk) "جستجو آماده" else "جستجو در دسترس نیست",
        style = MaterialTheme.typography.labelSmall,
        color = c.inkFaint,
    )
}
