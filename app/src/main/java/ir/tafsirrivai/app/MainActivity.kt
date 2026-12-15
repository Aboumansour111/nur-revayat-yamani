package ir.tafsirrivai.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.ui.components.paperBackground
import ir.tafsirrivai.app.ui.components.StatusBarIconsFor
import ir.tafsirrivai.app.ui.screens.HomeBottomBar
import ir.tafsirrivai.app.ui.screens.PlaceholderTab
import ir.tafsirrivai.app.ui.screens.SearchScreen
import ir.tafsirrivai.app.ui.screens.ReadingScreen
import ir.tafsirrivai.app.ui.screens.SourcesScreen
import ir.tafsirrivai.app.ui.screens.SettingsScreen
import ir.tafsirrivai.app.ui.screens.BookmarksScreen
import androidx.compose.foundation.isSystemInDarkTheme
import ir.tafsirrivai.app.ui.screens.SurahListScreen
import ir.tafsirrivai.app.ui.screens.VirtuesSheet
import ir.tafsirrivai.app.ui.screens.bottomBarSpace
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import ir.tafsirrivai.app.ui.theme.TafsirRivaiTheme
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // همه‌ی صفحه‌ها زمینه‌ی کاغذی دارند؛ رنگ آیکون‌های نوار وضعیت را AppRoot از روی روز/شب تعیین می‌کند.
        enableEdgeToEdge(statusBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT))
        setContent {
            val ctx = LocalContext.current
            var themeMode by remember { mutableIntStateOf(AppSettings.themeMode(ctx)) }
            var fontScale by remember { mutableStateOf(AppSettings.fontScale(ctx)) }
            var faScale by remember { mutableStateOf(AppSettings.faFontScale(ctx)) }
            val dark = when (themeMode) {
                AppSettings.THEME_LIGHT -> false
                AppSettings.THEME_DARK -> true
                else -> isSystemInDarkTheme()
            }
            TafsirRivaiTheme(darkTheme = dark, fontScale = fontScale, faScale = faScale) {
                AppRoot(
                    settings = Settings(themeMode, fontScale, faScale),
                    onThemeMode = { themeMode = it; AppSettings.setThemeMode(ctx, it) },
                    onFontScale = { fontScale = it; AppSettings.setFontScale(ctx, it) },
                    onFaScale = { faScale = it; AppSettings.setFaFontScale(ctx, it) },
                )
            }
        }
    }
}

private data class Settings(val themeMode: Int, val fontScale: Float, val faScale: Float)

private sealed interface SurahsState {
    data object Loading : SurahsState
    data class Ready(val surahs: List<QuranDb.SurahInfo>) : SurahsState
    data class Failed(val message: String) : SurahsState
}

/**
 * ناوبری ساده‌ی مبتنی بر state (بدون Navigation-Compose برای کم ماندن حجم):
 * `openSurah == 0` ← فهرست سوره‌ها، وگرنه صفحه خواندن همان سوره. دکمه‌ی بازگشت سیستم از
 * صفحه خواندن به فهرست برمی‌گردد (برگه‌ی روایات بازگشت را خودش می‌بندد).
 */
@Composable
private fun AppRoot(
    settings: Settings,
    onThemeMode: (Int) -> Unit,
    onFontScale: (Float) -> Unit,
    onFaScale: (Float) -> Unit,
) {
    val context = LocalContext.current
    val c = TafsirTheme.colors
    val state by produceState<SurahsState>(SurahsState.Loading) {
        value = withContext(Dispatchers.IO) {
            try {
                SurahsState.Ready(QuranDb.surahs(context))
            } catch (e: Exception) {
                SurahsState.Failed(e.toString())
            }
        }
    }
    var openSurah by rememberSaveable { mutableIntStateOf(0) }
    var openAyah by rememberSaveable { mutableIntStateOf(1) }
    var tab by rememberSaveable { mutableIntStateOf(0) }
    var virtueSurah by rememberSaveable { mutableIntStateOf(0) }
    var surahQuery by rememberSaveable { mutableStateOf("") }
    var lastRead by remember { mutableStateOf<ReadingPrefs.LastRead?>(null) }
    // وضعیت اسکرول فهرست در سطح ریشه تا بعد از بازگشت از سوره همان‌جا بماند.
    val listState = rememberLazyListState()

    LaunchedEffect(openSurah) {
        if (openSurah == 0) lastRead = withContext(Dispatchers.IO) { ReadingPrefs.lastRead(context) }
    }
    StatusBarIconsFor(darkTop = openSurah != 0 || tab == 0)
    BackHandler(enabled = openSurah != 0) { openSurah = 0 }
    BackHandler(enabled = openSurah == 0 && tab != 0) { tab = 0 }

    Box(Modifier.fillMaxSize().paperBackground()) {
        when (val s = state) {
            SurahsState.Loading -> Unit // کپی اولیه‌ی دیتابیس کوتاه است؛ کاغذ خالی کافی است.
            is SurahsState.Failed -> Text(
                "خطا در باز کردن دیتابیس:\n${s.message}",
                style = MaterialTheme.typography.bodyMedium,
                color = c.vermilion,
                modifier = Modifier.safeDrawingPadding().padding(24.dp),
            )
            is SurahsState.Ready -> AnimatedContent(
                targetState = openSurah,
                transitionSpec = {
                    // RTL: صفحه‌ی جلوتر از چپ می‌آید؛ بازگشت از راست. حرکت کوتاه و آرام همراه محو شدن.
                    val dir = if (targetState != 0) -1 else 1
                    (fadeIn(tween(260, delayMillis = 60)) + slideInHorizontally(tween(340, easing = FastOutSlowInEasing)) { dir * it / 12 }) togetherWith
                        (fadeOut(tween(180)) + slideOutHorizontally(tween(340, easing = FastOutSlowInEasing)) { -dir * it / 16 })
                },
                label = "nav",
            ) { id ->
                val surah = s.surahs.firstOrNull { it.id == id }
                if (surah == null) {
                    val space = bottomBarSpace()
                    Box(Modifier.fillMaxSize()) {
                        if (tab == 0) {
                            SurahListScreen(
                                s.surahs, listState,
                                lastRead = lastRead,
                                bottomPadding = space,
                                onOpen = { su, ayah -> openAyah = ayah; openSurah = su.id },
                                onVirtues = { virtueSurah = it.id },
                                query = surahQuery,
                                onQuery = { surahQuery = it },
                            )
                        } else if (tab == 3) {
                            SourcesScreen(space)
                        } else if (tab == 1) {
                            BookmarksScreen(space, onOpen = { su, ayah -> openAyah = ayah; openSurah = su })
                        } else if (tab == 2) {
                            SettingsScreen(
                                settings.themeMode, settings.fontScale, onThemeMode, onFontScale, space,
                                faScale = settings.faScale, onFaScale = onFaScale,
                            )
                        } else if (tab == 4) {
                            SearchScreen(space, onOpen = { su, ayah -> openAyah = ayah; openSurah = su })
                        } else {
                            PlaceholderTab(tab, space)
                        }
                        HomeBottomBar(tab, onSelect = { tab = it }, modifier = Modifier.align(Alignment.BottomCenter))
                    }
                } else {
                    ReadingScreen(surah, onBack = { openSurah = 0 }, initialAyah = openAyah)
                }
            }
        }
        val vs = (state as? SurahsState.Ready)?.surahs?.firstOrNull { it.id == virtueSurah }
        if (vs != null) VirtuesSheet(surah = vs, onDismiss = { virtueSurah = 0 })
    }
}
