package ir.tafsirrivai.app.ui.components

import android.app.Activity
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

/**
 * برای صفحه‌هایی که پشت نوار وضعیت زمینه‌ی کاغذی (روشن) دارند: در حالت روز آیکون‌های
 * نوار وضعیت تیره می‌شوند تا دیده شوند؛ با خروج از صفحه به آیکون‌های روشن
 * (پیش‌فرض اپ برای سرلوح لاجوردی) برمی‌گردد.
 */
@Composable
fun StatusBarIconsForPaperBackground() {
    val view = LocalView.current
    val lightBackground = MaterialTheme.colorScheme.background.luminance() > 0.5f
    DisposableEffect(view, lightBackground) {
        val window = (view.context as? Activity)?.window
        val controller = window?.let { WindowCompat.getInsetsController(it, view) }
        controller?.isAppearanceLightStatusBars = lightBackground
        // همه‌ی صفحه‌ها حالا زمینه‌ی کاغذی دارند؛ با خروج از صفحه چیزی برنمی‌گردد (ترتیب dispose در انیمیشن‌ها مهم نیست).
        onDispose { }
    }
}

/**
 * آیکون‌های نوار وضعیت بر اساس زمینه‌ی بالای صفحه: [darkTop] = لوح لاجوردی کاشی (فهرست سوره‌ها و
 * صفحه‌ی خواندن) ← آیکون روشن؛ وگرنه مثل زمینه‌ی کاغذی.
 */
@Composable
fun StatusBarIconsFor(darkTop: Boolean) {
    val view = LocalView.current
    val lightBackground = !darkTop && MaterialTheme.colorScheme.background.luminance() > 0.5f
    DisposableEffect(view, lightBackground) {
        val window = (view.context as? Activity)?.window
        val controller = window?.let { WindowCompat.getInsetsController(it, view) }
        controller?.isAppearanceLightStatusBars = lightBackground
        onDispose { }
    }
}
