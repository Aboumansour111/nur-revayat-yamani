package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.StatusBarIconsForPaperBackground
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

/**
 * زبانه‌ی «جستجو»: در متن آیه‌ها (Tanzil ساده)، روایات عربی و ترجمه‌های فارسی (FTS جدا)، با همان نرمال‌سازی نمایه‌ی FTS
 * (حذف اعراب، یکسان‌سازی ی/ك/همزه). زدن نتیجه ← صفحه‌ی خواندن همان آیه.
 */
@Composable
fun SearchScreen(bottomPadding: Dp, onOpen: (surahId: Int, ayahNumber: Int) -> Unit) {
    StatusBarIconsForPaperBackground()
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    var query by rememberSaveable { mutableStateOf("") }
    var hits by remember { mutableStateOf<List<QuranDb.SearchHit>?>(null) }
    LaunchedEffect(query) {
        if (QuranDb.ftsQuery(query) == null) { hits = null; return@LaunchedEffect }
        delay(250)
        hits = withContext(Dispatchers.IO) { runCatching { QuranDb.search(context, query) }.getOrDefault(emptyList()) }
    }
    LazyColumn(
        Modifier.fillMaxSize().flatBackground(),
        contentPadding = PaddingValues(
            top = insets.calculateTopPadding() + 24.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding + 16.dp,
        ),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "head") { TabHeader("جستجو") }
        item(key = "field") {
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                singleLine = true,
                placeholder = { Text("واژه‌ای از آیه، روایت یا ترجمه…", color = c.inkFaint) },
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                shape = RoundedCornerShape(10.dp),
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = c.tileLapis, unfocusedBorderColor = c.rule,
                    focusedContainerColor = c.paperRaised, unfocusedContainerColor = c.paperRaised,
                    focusedTextColor = c.ink, unfocusedTextColor = c.ink, cursorColor = c.tileLapis,
                ),
                modifier = Modifier.fillMaxWidth(),
            )
        }
        val list = hits
        if (list != null) {
            val ayahs = list.count { !it.isNarration && !it.isTranslation }
            val nars = list.count { it.isNarration && !it.isTranslation }
            val trs = list.count { it.isTranslation }
            item(key = "count") {
                Text(
                    if (list.isEmpty()) "چیزی پیدا نشد."
                    else "${ayahs.toFaDigits()} آیه · ${nars.toFaDigits()} روایت · ${trs.toFaDigits()} ترجمه (حداکثر ۶۰ مورد از هر کدام)",
                    style = MaterialTheme.typography.bodySmall, color = c.inkSoft, textAlign = TextAlign.Center,
                    modifier = Modifier.fillMaxWidth(),
                )
            }
            itemsIndexed(list, key = { i, _ -> "h-$i" }) { _, h ->
                val shape = RoundedCornerShape(10.dp)
                Column(
                    Modifier.fillMaxWidth().clip(shape).background(c.paperRaised).border(Hairline, c.rule, shape)
                        .clickable { onOpen(h.surahId, h.ayahNumber) }.padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    Text(
                        when {
                            h.isTranslation && h.isNarration -> "ترجمه‌ی روایت · "
                            h.isTranslation -> "ترجمه‌ی آیه · "
                            h.isNarration -> "روایت · "
                            else -> "آیه · "
                        } + "${h.surahNameFa} · آیه‌ی ${h.ayahNumber.toFaDigits()}",
                        style = MaterialTheme.typography.titleSmall, color = c.ink,
                    )
                    Text(
                        h.text,
                        style = when {
                            h.isTranslation -> TafsirTheme.type.ayahTranslation.copy(fontSize = 14.sp, lineHeight = 26.sp)
                            h.isNarration -> TafsirTheme.type.matn.copy(fontSize = 15.sp, lineHeight = 28.sp)
                            else -> TafsirTheme.type.ayah.copy(fontSize = 18.sp, lineHeight = 36.sp)
                        },
                        color = c.inkSoft, maxLines = 3, overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        item(key = "end") { FlatRule(Modifier.padding(top = 12.dp, start = 40.dp, end = 40.dp)) }
    }
}
