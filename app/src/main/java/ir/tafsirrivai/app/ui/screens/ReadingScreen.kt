package ir.tafsirrivai.app.ui.screens

import ir.tafsirrivai.app.ui.components.flatBackground
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.TileTrim
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.onLongClick
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.ripple
import androidx.compose.runtime.derivedStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import ir.tafsirrivai.app.AppSettings
import ir.tafsirrivai.app.AyahAudio
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.TextButton
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import kotlinx.coroutines.launch
import ir.tafsirrivai.app.Reciters
import androidx.compose.runtime.DisposableEffect
import androidx.compose.ui.platform.LocalView
import ir.tafsirrivai.app.QuranDb
import ir.tafsirrivai.app.QuranMeta
import ir.tafsirrivai.app.ReadingPrefs
import ir.tafsirrivai.app.ui.components.GoldRule
import ir.tafsirrivai.app.ui.components.PageBorder
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.draw.clipToBounds
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.collectLatest
import ir.tafsirrivai.app.ui.components.AyahLine
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.Sarlowh
import ir.tafsirrivai.app.ui.components.StarRule
import ir.tafsirrivai.app.ui.components.SurahNumberBadge
import ir.tafsirrivai.app.ui.components.paperBackground
import ir.tafsirrivai.app.ui.components.ayahParagraph
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import ir.tafsirrivai.app.ui.theme.DefaultTafsirType
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * صفحه خواندن یک سوره. هر آیه یک آیتم LazyColumn است تا نگه داشتن انگشت دقیقاً روی همان آیه
 * تشخیص داده شود. نگه داشتن ← لرزش ملایم ← برگه‌ی روایات ([NarrationSheet]).
 */
@Composable
fun ReadingScreen(surah: QuranDb.SurahInfo, onBack: () -> Unit, initialAyah: Int = 1) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val ayahs by produceState<List<QuranDb.AyahItem>?>(null, surah.id) {
        value = withContext(Dispatchers.IO) {
            runCatching { QuranDb.ayahs(context, surah.id) }.getOrDefault(emptyList())
        }
    }
    // شناسه‌ی سراسری آیه‌ای که برگه‌اش باز است (۰ = بسته). با چرخش صفحه حفظ می‌شود.
    var sheetAyahId by rememberSaveable(surah.id) { mutableIntStateOf(0) }
    var showVirtues by rememberSaveable(surah.id) { mutableStateOf(false) }
    var showJump by rememberSaveable(surah.id) { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    // ترجمه‌ی فارسی زیر آیه‌ها (دکمه‌ی «ترجمه» در نوار بالا)؛ در AppSettings ذخیره می‌شود.
    var showTranslation by remember { mutableStateOf(AppSettings.ayahTranslation(context)) }
    val listState = rememberLazyListState()
    // پخش آنلاین آیه‌ها (everyayah.com)؛ با ترک صفحه یا بسته شدن اپ آزاد می‌شود.
    val audio = remember { AyahAudio(context) }
    DisposableEffect(audio) { onDispose { audio.release() } }
    val audioState = audio.state
    val audioActive = audioState.status != AyahAudio.Status.Idle && audioState.surah == surah.id
    val playingAyah = if (audioActive && audioState.status != AyahAudio.Status.Error) audioState.ayah else -1
    val view = LocalView.current
    val keepOn = audioState.status == AyahAudio.Status.Playing || audioState.status == AyahAudio.Status.Loading
    DisposableEffect(keepOn) {
        view.keepScreenOn = keepOn
        onDispose { view.keepScreenOn = false }
    }
    fun playFrom(n: Int) = audio.playFrom(AppSettings.reciter(context), surah.id, n, surah.ayahCount)
    // بازگشت به آخرین آیه (کارت «ادامهٔ خواندن»): پس از بارگذاری آیات یک‌بار اسکرول می‌شود.
    var restored by remember(surah.id) { mutableStateOf(initialAyah <= 1) }
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    val ld = LocalLayoutDirection.current

    // آیه‌ی بالای صفحه (برای نوار بالا و پیشرفت): اولین آیتم دیدنی که کلیدش شناسه‌ی آیه است.
    val currentNumber by remember(surah.id) {
        derivedStateOf {
            val list = ayahs ?: return@derivedStateOf 1
            val visible = listState.layoutInfo.visibleItemsInfo
            val firstId = visible.firstOrNull { it.key is Int && it.offset + it.size / 2 > 0 }?.key as? Int
            val lastFull = listState.layoutInfo.let { li ->
                li.visibleItemsInfo.lastOrNull()?.let { it.index == li.totalItemsCount - 1 && it.offset + it.size <= li.viewportEndOffset } ?: false
            }
            if (lastFull) surah.ayahCount
            else list.firstOrNull { it.id == firstId }?.number ?: 1
        }
    }
    val barHeight = 58.dp

    LaunchedEffect(ayahs) {
        val list = ayahs ?: return@LaunchedEffect
        if (!restored) {
            val headerItems = 1 + if (surah.bismillahPrefixed && list.isNotEmpty()) 1 else 0
            listState.scrollToItem(headerItems + (initialAyah - 1).coerceIn(0, list.lastIndex.coerceAtLeast(0)))
            restored = true
        }
    }
    // آیه‌ی در حال پخش اگر کامل دیده نمی‌شود، آرام به بالای صفحه می‌آید.
    LaunchedEffect(playingAyah, ayahs) {
        val list = ayahs ?: return@LaunchedEffect
        if (playingAyah < 0) return@LaunchedEffect
        val prefixed = surah.bismillahPrefixed && list.isNotEmpty()
        val index = if (playingAyah == 0) (if (prefixed) 1 else return@LaunchedEffect)
        else 1 + (if (prefixed) 1 else 0) + (playingAyah - 1).coerceIn(0, list.lastIndex.coerceAtLeast(0))
        val info = listState.layoutInfo
        val item = info.visibleItemsInfo.firstOrNull { it.index == index }
        val fully = item != null && item.offset >= info.viewportStartOffset && item.offset + item.size <= info.viewportEndOffset
        if (!fully) listState.animateScrollToItem(index)
    }
    // ذخیره‌ی آخرین جای خواندن (با کمی تأخیر تا هنگام اسکرول سریع پشت سر هم نوشته نشود).
    LaunchedEffect(surah.id) {
        snapshotFlow { if (restored && ayahs != null) currentNumber else -1 }.collectLatest { n ->
            if (n > 0) {
                delay(700)
                withContext(Dispatchers.IO) { ReadingPrefs.save(context, surah.id, n) }
            }
        }
    }

    Box(Modifier.fillMaxSize().flatBackground()) {
        // متن فقط داخل جدول (کادر صفحه) اسکرول می‌شود تا روی خطوط کادر نیفتد (اصلاح پس از اسکرین‌شات).
        LazyColumn(
            state = listState,
            modifier = Modifier
                .fillMaxSize()
                .padding(
                    start = insets.calculateStartPadding(ld) + 18.dp,
                    end = insets.calculateEndPadding(ld) + 18.dp,
                    top = insets.calculateTopPadding() + barHeight + 20.dp,
                    bottom = if (audioActive) 0.dp else insets.calculateBottomPadding() + 20.dp,
                )
                .clipToBounds(),
            contentPadding = PaddingValues(
                start = 8.dp, end = 8.dp, top = 6.dp,
                bottom = if (audioActive) AudioBarHeight + insets.calculateBottomPadding() + 36.dp else 36.dp,
            ),
        ) {
            item(key = "header") {
                Sarlowh(
                    nameAr = surah.nameAr,
                    number = surah.id,
                    nameFa = surah.nameFa,
                    meccan = surah.meccan,
                    ayahCount = surah.ayahCount,
                    juz = QuranMeta.juzOf(surah.id),
                    modifier = Modifier.padding(bottom = 6.dp),
                    virtueCount = surah.virtueCount,
                    onShowVirtues = { showVirtues = true },
                )
            }
            val list = ayahs
            if (list != null) {
                if (surah.bismillahPrefixed && list.isNotEmpty()) {
                    item(key = "basmala") {
                        Text(
                            splitBasmala(list.first().text).first,
                            style = TafsirTheme.type.ayah,
                            color = c.ink,
                            textAlign = TextAlign.Center,
                            modifier = Modifier
                                .padding(top = 4.dp, bottom = 8.dp)
                                .fillMaxWidth()
                                .background(if (playingAyah == 0) c.playingWash else Color.Transparent, RoundedCornerShape(6.dp))
                                .padding(top = 6.dp, bottom = 6.dp),
                        )
                    }
                }
                items(list, key = { it.id }) { a ->
                    val shown = if (surah.bismillahPrefixed && a.number == 1) splitBasmala(a.text).second else a.text
                    AyahItemRow(
                        ayah = a,
                        text = shown,
                        selected = a.id == sheetAyahId,
                        playing = a.number == playingAyah,
                        onLongPress = { sheetAyahId = a.id },
                        translation = if (showTranslation) a.translation else null,
                        tanzil = ir.tafsirrivai.app.TanzilNotes.of(surah.id, a.number),
                    )
                    if (a.pageEnd) PageEndMark(a.page)
                }
                item(key = "end") { FlatRule(Modifier.padding(top = 24.dp)) }
            }
        }
        // (نئوپرشین تخت: کادر تذهیبی PageBorder حذف از صفحه؛ خود تابع در Illumination.kt مانده است.)
        ReadingTopBar(
            surah = surah,
            current = currentNumber,
            topInset = insets.calculateTopPadding(),
            height = barHeight,
            onBack = onBack,
            translationOn = showTranslation,
            onToggleTranslation = {
                showTranslation = !showTranslation
                AppSettings.setAyahTranslation(context, showTranslation)
            },
            onJump = { showJump = true },
            audioPlaying = audioActive && keepOn,
            onAudio = {
                when {
                    audioActive && keepOn -> audio.pause()
                    audioActive && audioState.status == AyahAudio.Status.Paused -> audio.resume()
                    else -> playFrom(currentNumber)
                }
            },
        )
        if (audioActive) {
            AudioBar(
                state = audioState,
                reciterName = Reciters.byFolder(AppSettings.reciter(context)).nameFa,
                onPause = { audio.pause() },
                onResume = { audio.resume() },
                onStop = { audio.stop() },
                modifier = Modifier.align(Alignment.BottomCenter),
            )
        }
    }

    if (showVirtues) {
        VirtuesSheet(surah = surah, onDismiss = { showVirtues = false })
    }
    if (showJump) {
        JumpToAyahDialog(
            ayahCount = surah.ayahCount,
            onDismiss = { showJump = false },
            onGo = { n ->
                showJump = false
                val list = ayahs
                if (list != null) {
                    val prefixed = surah.bismillahPrefixed && list.isNotEmpty()
                    scope.launch { listState.scrollToItem(1 + (if (prefixed) 1 else 0) + (n - 1).coerceIn(0, list.lastIndex.coerceAtLeast(0))) }
                }
            },
        )
    }
    if (sheetAyahId != 0) {
        val a = ayahs?.firstOrNull { it.id == sheetAyahId }
        if (a != null) {
            NarrationSheet(
                surah = surah,
                ayah = a,
                onDismiss = { sheetAyahId = 0 },
                onPlayAyah = {
                    audio.playSingle(AppSettings.reciter(context), surah.id, a.number)
                    sheetAyahId = 0
                },
                onPlayFrom = {
                    playFrom(a.number)
                    sheetAyahId = 0
                },
            )
        }
    }
}

/**
 * متن Tanzil آیه‌ی ۱ (به‌جز فاتحه و توبه) با بسمله شروع می‌شود. متن تغییر نمی‌کند؛ فقط برای نمایش،
 * چهار کلمه‌ی اول (بسمله) جدا و بالای سوره نشان داده می‌شود.
 */
private fun splitBasmala(text: String): Pair<String, String> {
    var idx = -1
    var spaces = 0
    for (i in text.indices) {
        if (text[i] == ' ') {
            spaces++
            if (spaces == 4) { idx = i; break }
        }
    }
    return if (idx <= 0) "" to text else text.substring(0, idx) to text.substring(idx + 1)
}

@Composable
private fun AyahItemRow(
    ayah: QuranDb.AyahItem,
    text: String,
    selected: Boolean,
    onLongPress: () -> Unit,
    translation: String? = null,
    playing: Boolean = false,
    tanzil: String? = null,
) {
    val c = TafsirTheme.colors
    val haptic = LocalHapticFeedback.current
    val currentOnLongPress by rememberUpdatedState(onLongPress)
    // مقیاس قلم کاربر (تنظیمات) روی اندازه‌ی شماره‌ی آیه هم اعمال می‌شود.
    val scale = TafsirTheme.type.ayah.fontSize.value / DefaultTafsirType.ayah.fontSize.value
    val (annotated, inline) = remember(ayah.id, text, scale) {
        ayahParagraph(listOf(AyahLine(ayah.number, text, ayah.narrationCount > 0)), scale)
    }
    val bg by animateColorAsState(
        when {
            selected -> c.vermilionWash
            playing -> c.playingWash
            else -> Color.Transparent
        },
        animationSpec = tween(220),
        label = "ayahSelection",
    )
    Box(
        Modifier
            .fillMaxWidth()
            .background(bg, RoundedCornerShape(6.dp))
            .pointerInput(Unit) {
                detectTapGestures(
                    onLongPress = {
                        haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                        currentOnLongPress()
                    },
                )
            }
            .semantics {
                onLongClick(label = "روایات این آیه") {
                    currentOnLongPress()
                    true
                }
            }
            .padding(horizontal = 6.dp, vertical = 6.dp),
    ) {
        Column {
            Text(annotated, inlineContent = inline, style = TafsirTheme.type.ayah, color = c.ink, modifier = Modifier.fillMaxWidth())
            if (!translation.isNullOrBlank()) {
                // ترجمه‌ی فولادوند (Tanzil) عیناً، زیر متن عربی و جدا از آن (بدون هم‌پوشانی، بدون تزئین).
                Text(
                    translation,
                    style = TafsirTheme.type.ayahTranslation,
                    color = c.inkSoft,
                    modifier = Modifier.fillMaxWidth().padding(top = 2.dp, bottom = 4.dp),
                )
            }
            if (!tanzil.isNullOrBlank()) {
                // قرائت «علی التنزیل»: جدا از متن مصحف، با برچسب شنگرفی.
                Column(
                    Modifier
                        .fillMaxWidth()
                        .padding(top = 6.dp, bottom = 4.dp)
                        .border(1.dp, c.vermilion.copy(alpha = 0.5f), RoundedCornerShape(8.dp))
                        .padding(horizontal = 10.dp, vertical = 8.dp),
                ) {
                    Text(ir.tafsirrivai.app.TanzilNotes.LABEL, style = TafsirTheme.type.sectionLabel, color = c.vermilion)
                    Text(
                        tanzil,
                        style = TafsirTheme.type.ayah.copy(fontSize = TafsirTheme.type.ayah.fontSize * 0.85f),
                        color = c.ink,
                        modifier = Modifier.fillMaxWidth().padding(top = 2.dp),
                    )
                }
            }
        }
    }
}

/**
 * نوار بالای صفحه خواندن: دکمه‌ی بازگشت (پیکان به راست در RTL)، نام سوره، «جزء · آیه x از y»
 * و یک خط مویی پیشرفت شنگرفی در پایین که با خواندن پر می‌شود.
 */
@Composable
private fun ReadingTopBar(
    surah: QuranDb.SurahInfo,
    current: Int,
    topInset: Dp,
    height: Dp,
    onBack: () -> Unit,
    translationOn: Boolean = false,
    onToggleTranslation: () -> Unit = {},
    onJump: () -> Unit = {},
    audioPlaying: Boolean = false,
    onAudio: () -> Unit = {},
) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val juz = remember(surah.id, current) { QuranMeta.juzOf(surah.id, current) }
    val progress by animateFloatAsState(
        if (surah.ayahCount <= 1) 1f else current.toFloat() / surah.ayahCount,
        animationSpec = tween(260),
        label = "progress",
    )
    // نوار بالا: لوح لاجوردی با نام سوره، جای خواندن، خط پیشرفت طلایی و حاشیه‌ی کاشی در پایین.
    Column(Modifier.fillMaxWidth().background(c.lapis)) {
        Row(
            Modifier.fillMaxWidth().padding(top = topInset).height(height).padding(horizontal = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                Modifier
                    .size(48.dp)
                    .clip(CircleShape)
                    .clickable(
                        interactionSource = remember { MutableInteractionSource() },
                        indication = ripple(color = c.onLapis),
                        role = Role.Button,
                        onClickLabel = "بازگشت به فهرست",
                        onClick = onBack,
                    )
                    .semantics { contentDescription = "بازگشت به فهرست" },
                contentAlignment = Alignment.Center,
            ) {
                Canvas(Modifier.size(20.dp)) {
                    // پیکان رو به راست (بازگشت در RTL)
                    val s = 1.6.dp.toPx()
                    val y = size.height / 2
                    val tip = size.width * 0.86f
                    drawLine(c.onLapis, Offset(size.width * 0.12f, y), Offset(tip, y), s, cap = StrokeCap.Round)
                    drawLine(c.onLapis, Offset(tip, y), Offset(tip - size.width * 0.32f, y - size.height * 0.32f), s, cap = StrokeCap.Round)
                    drawLine(c.onLapis, Offset(tip, y), Offset(tip - size.width * 0.32f, y + size.height * 0.32f), s, cap = StrokeCap.Round)
                }
            }
            Column(
                Modifier
                    .weight(1f)
                    .clip(RoundedCornerShape(8.dp))
                    .clickable(role = Role.Button, onClickLabel = "رفتن به آیه", onClick = onJump),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(surah.nameAr, style = t.barTitle, color = c.goldBright, maxLines = 1)
                Text(
                    "جزء ${juz.toFaDigits()} · آیه‌ی ${current.toFaDigits()} از ${surah.ayahCount.toFaDigits()}",
                    style = t.sectionLabel,
                    color = c.onLapis,
                    maxLines = 1,
                )
            }
            TranslationToggle(on = translationOn, onToggle = onToggleTranslation)
            Box(
                Modifier
                    .size(48.dp)
                    .clip(CircleShape)
                    .clickable(
                        interactionSource = remember { MutableInteractionSource() },
                        indication = ripple(color = c.onLapis),
                        role = Role.Button,
                        onClickLabel = if (audioPlaying) "مکث تلاوت" else "پخش تلاوت",
                        onClick = onAudio,
                    )
                    .semantics { contentDescription = if (audioPlaying) "مکث تلاوت" else "پخش تلاوت از آیه‌ی بالای صفحه" },
                contentAlignment = Alignment.Center,
            ) {
                Box(
                    Modifier.size(34.dp).clip(CircleShape).border(Hairline * 1.5f, c.gold, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Canvas(Modifier.size(12.dp)) { drawMediaGlyph(if (audioPlaying) MediaGlyph.Pause else MediaGlyph.Play, c.onLapis) }
                }
            }
        }
        Canvas(Modifier.fillMaxWidth().height(2.dp)) {
            drawLine(c.lapisDeep, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), size.height)
            val w = size.width * progress.coerceIn(0f, 1f)
            val rtl = layoutDirection == LayoutDirection.Rtl
            val (x0, x1) = if (rtl) size.width - w to size.width else 0f to w
            drawLine(c.gold, Offset(x0, size.height / 2), Offset(x1, size.height / 2), size.height)
        }
        TileTrim(height = 7.dp)
    }
}

/** پایان صفحه‌ی مصحف مدینه (عثمان طه): خط مویی و «صفحه‌ی n» آرام در وسط؛ روی متن آیه نمی‌افتد. */
@Composable
private fun PageEndMark(page: Int) {
    val c = TafsirTheme.colors
    Row(
        Modifier.fillMaxWidth().padding(vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(Modifier.weight(1f).height(Hairline).background(c.rule))
        Text(
            "صفحه‌ی ${page.toFaDigits()}",
            style = TafsirTheme.type.narrationMarker,
            color = c.inkFaint,
            modifier = Modifier.padding(horizontal = 12.dp),
        )
        Box(Modifier.weight(1f).height(Hairline).background(c.rule))
    }
}

/**
 * دکمه‌ی روشن/خاموش ترجمه در نوار بالا: قرص تخت؛ روشن = فیروزه‌ای پر، خاموش = فقط خط دور.
 * ناحیه‌ی لمس ۴۸dp.
 */
@Composable
private fun TranslationToggle(on: Boolean, onToggle: () -> Unit) {
    val c = TafsirTheme.colors
    val shape = RoundedCornerShape(6.dp)
    val fill by animateColorAsState(if (on) c.goldBright else Color.Transparent, tween(200), label = "trFill")
    Box(
        Modifier
            .height(48.dp)
            .clip(shape)
            .clickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = ripple(color = c.onLapis),
                role = Role.Switch,
                onClickLabel = if (on) "پنهان کردن ترجمه" else "نمایش ترجمه",
                onClick = onToggle,
            )
            .semantics { contentDescription = if (on) "ترجمه روشن است" else "ترجمه خاموش است" }
            .padding(horizontal = 4.dp),
        contentAlignment = Alignment.Center,
    ) {
        Box(
            Modifier
                .clip(shape)
                .background(fill, shape)
                .border(Hairline * 1.5f, if (on) c.gold else c.onLapis.copy(alpha = 0.8f), shape)
                .padding(horizontal = 10.dp, vertical = 4.dp),
        ) {
            Text("ترجمه", style = TafsirTheme.type.sectionLabel, color = if (on) c.lapisDeep else c.onLapis, maxLines = 1)
        }
    }
}

/** «رفتن به آیه»: شماره‌ی آیه با رقم فارسی، عربی یا لاتین؛ خارج از بازه پیام روشن می‌دهد. */
@Composable
private fun JumpToAyahDialog(ayahCount: Int, onDismiss: () -> Unit, onGo: (Int) -> Unit) {
    val c = TafsirTheme.colors
    var text by rememberSaveable { mutableStateOf("") }
    val digits = text.map { ch ->
        when (ch) {
            in '۰'..'۹' -> '0' + (ch - '۰')
            in '٠'..'٩' -> '0' + (ch - '٠')
            else -> ch
        }
    }.filter { it in '0'..'9' }.joinToString("")
    val n = digits.toIntOrNull()
    val valid = n != null && n in 1..ayahCount
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = c.paperRaised,
        shape = RoundedCornerShape(12.dp),
        title = { Text("رفتن به آیه", style = TafsirTheme.type.barTitle, color = c.ink) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(
                    value = text,
                    onValueChange = { text = it.take(4) },
                    singleLine = true,
                    placeholder = { Text("شماره‌ی آیه (۱ تا ${ayahCount.toFaDigits()})", color = c.inkFaint) },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number, imeAction = ImeAction.Go),
                    keyboardActions = KeyboardActions(onGo = { if (valid) onGo(n!!) }),
                    shape = RoundedCornerShape(8.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = c.tileLapis, unfocusedBorderColor = c.rule,
                        focusedTextColor = c.ink, unfocusedTextColor = c.ink, cursorColor = c.tileLapis,
                        focusedContainerColor = c.paper, unfocusedContainerColor = c.paper,
                    ),
                    modifier = Modifier.fillMaxWidth(),
                )
                if (digits.isNotEmpty() && !valid) {
                    Text(
                        "این سوره ${ayahCount.toFaDigits()} آیه دارد؛ عددی از ۱ تا ${ayahCount.toFaDigits()} بنویسید.",
                        style = TafsirTheme.type.sectionLabel,
                        color = c.vermilion,
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = { if (valid) onGo(n!!) }, enabled = valid) {
                Text("برو", color = if (valid) c.lapis.let { if (c.isDark) c.goldText else it } else c.inkFaint)
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("انصراف", color = c.inkSoft) }
        },
    )
}
