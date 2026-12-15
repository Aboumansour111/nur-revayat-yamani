package ir.tafsirrivai.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection

val LocalTafsirColors = staticCompositionLocalOf { LightTafsirColors }
val LocalTafsirType = staticCompositionLocalOf { DefaultTafsirType }

/** دسترسی کوتاه: `TafsirTheme.colors.vermilion`، `TafsirTheme.type.ayah`. */
object TafsirTheme {
    val colors: TafsirColors
        @Composable @ReadOnlyComposable get() = LocalTafsirColors.current
    val type: TafsirType
        @Composable @ReadOnlyComposable get() = LocalTafsirType.current
}

private fun TafsirColors.toMaterial(): ColorScheme {
    val base = if (isDark) darkColorScheme() else lightColorScheme()
    return base.copy(
        primary = vermilion, onPrimary = paper,
        primaryContainer = vermilionWash, onPrimaryContainer = ink,
        inversePrimary = vermilion,
        // تذهیب: secondary لاجوردی، tertiary طلایی (متن طلایی روی کاغذ = goldText).
        secondary = lapis, onSecondary = onLapis,
        secondaryContainer = paperSunken, onSecondaryContainer = ink,
        tertiary = goldText, onTertiary = paper,
        tertiaryContainer = paperSunken, onTertiaryContainer = ink,
        background = paper, onBackground = ink,
        surface = paper, onSurface = ink,
        surfaceVariant = paperSunken, onSurfaceVariant = inkSoft,
        surfaceTint = Color.Transparent, // ارتفاع رنگ‌آمیزی نشود
        inverseSurface = ink, inverseOnSurface = paper,
        outline = rule, outlineVariant = rule,
        scrim = Color.Black.copy(alpha = 0.32f),
        surfaceBright = paperRaised, surfaceDim = paperSunken,
        surfaceContainerLowest = paper, surfaceContainerLow = paper,
        surfaceContainer = paperRaised, surfaceContainerHigh = paperRaised,
        surfaceContainerHighest = paperSunken,
    )
}

/**
 * تم اصلی. فعلاً از حالت شب سیستم پیروی می‌کند (تنظیم دستی در مرحله ۵).
 * کل محتوا راست‌به‌چپ است، مستقل از زبان دستگاه.
 */
@Composable
fun TafsirRivaiTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    fontScale: Float = 1f,
    faScale: Float = fontScale,
    content: @Composable () -> Unit,
) {
    val colors = if (darkTheme) DarkTafsirColors else LightTafsirColors
    MaterialTheme(colorScheme = colors.toMaterial(), typography = TafsirMaterialTypography) {
        CompositionLocalProvider(
            LocalTafsirColors provides colors,
            LocalTafsirType provides DefaultTafsirType.scaled(fontScale, faScale),
            LocalLayoutDirection provides LayoutDirection.Rtl,
            LocalContentColor provides colors.ink,
            content = content,
        )
    }
}
