package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.StatusBarIconsForPaperBackground
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.Bookmarks
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.SurahNumberBadge
import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** زبانه‌ی «نشانک»: آیه‌های نشانک‌شده، جدیدترین اول؛ زدن ← صفحه‌ی خواندن همان آیه. */
@Composable
fun BookmarksScreen(bottomPadding: Dp, onOpen: (surahId: Int, ayahNumber: Int) -> Unit) {
    StatusBarIconsForPaperBackground()
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    val items by produceState<List<QuranDb.BookmarkItem>?>(null) {
        value = withContext(Dispatchers.IO) {
            runCatching { QuranDb.ayahsByIds(context, Bookmarks.list(context)) }.getOrDefault(emptyList())
        }
    }
    LazyColumn(
        Modifier.fillMaxSize().flatBackground(),
        contentPadding = PaddingValues(
            top = insets.calculateTopPadding() + 24.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding + 16.dp,
        ),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "head") { TabHeader("نشانک") }
        val list = items
        if (list != null && list.isEmpty()) {
            item(key = "empty") {
                Text(
                    "هنوز نشانکی ندارید. روی هر آیه انگشت نگه دارید و در برگه‌ی روایات «نشانک» را بزنید.",
                    style = MaterialTheme.typography.bodyMedium, color = c.inkSoft, textAlign = TextAlign.Center,
                    modifier = Modifier.fillMaxWidth().padding(top = 18.dp, start = 8.dp, end = 8.dp),
                )
            }
        }
        if (list != null) items(list, key = { "b-${it.ayahId}" }) { b ->
            val shape = RoundedCornerShape(10.dp)
            Row(
                Modifier.fillMaxWidth().clip(shape).background(c.paperRaised).border(Hairline, c.rule, shape)
                    .clickable { onOpen(b.surahId, b.number) }.padding(14.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                SurahNumberBadge(b.surahId)
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("${b.surahNameFa} · آیه‌ی ${b.number.toFaDigits()}", style = MaterialTheme.typography.titleSmall, color = c.ink)
                    Text(
                        b.text,
                        style = TafsirTheme.type.ayah.copy(fontSize = 18.sp, lineHeight = 36.sp),
                        color = c.inkSoft, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        item(key = "end") { FlatRule(Modifier.padding(top = 12.dp, start = 40.dp, end = 40.dp)) }
    }
}
