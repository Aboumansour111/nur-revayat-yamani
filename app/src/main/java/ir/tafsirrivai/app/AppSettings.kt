package ir.tafsirrivai.app

import android.content.Context

/**
 * تنظیمات کاربر (مرحله ۵): حالت نمایش و اندازه‌ی قلم. فقط SharedPreferences، بدون وابستگی اضافه.
 */
object AppSettings {
    private const val PREFS = "settings"
    private const val KEY_THEME = "theme_mode"
    private const val KEY_SCALE = "font_scale"
    private const val KEY_AYAH_TRANSLATION = "ayah_translation"
    private const val KEY_RECITER = "reciter"
    private const val KEY_FA_SCALE = "fa_font_scale"

    const val THEME_SYSTEM = 0
    const val THEME_LIGHT = 1
    const val THEME_DARK = 2

    /** گام‌های اندازه‌ی قلم (متن عربی با کلید قدیمی font_scale؛ فارسی جدا): کوچک، معمولی، بزرگ، خیلی بزرگ. */
    val FontScales = listOf(0.88f, 1f, 1.14f, 1.3f)

    fun themeMode(context: Context): Int =
        prefs(context).getInt(KEY_THEME, THEME_SYSTEM).takeIf { it in THEME_SYSTEM..THEME_DARK } ?: THEME_SYSTEM

    fun fontScale(context: Context): Float {
        val v = prefs(context).getFloat(KEY_SCALE, 1f)
        return FontScales.minByOrNull { kotlin.math.abs(it - v) } ?: 1f
    }

    /** اندازه‌ی متن فارسی (ترجمه‌ها و برچسب‌ها)؛ اگر هنوز جدا تنظیم نشده، همان اندازه‌ی قبلی قلم. */
    fun faFontScale(context: Context): Float {
        val p = prefs(context)
        val v = if (p.contains(KEY_FA_SCALE)) p.getFloat(KEY_FA_SCALE, 1f) else fontScale(context)
        return FontScales.minByOrNull { kotlin.math.abs(it - v) } ?: 1f
    }
    fun setFaFontScale(context: Context, scale: Float) = prefs(context).edit().putFloat(KEY_FA_SCALE, scale).apply()

    /** ترجمه‌ی فارسی زیر هر آیه (دکمه‌ی «ترجمه» بالای صفحه‌ی خواندن)؛ پیش‌فرض روشن. */
    fun ayahTranslation(context: Context): Boolean = prefs(context).getBoolean(KEY_AYAH_TRANSLATION, true)
    fun setAyahTranslation(context: Context, on: Boolean) =
        prefs(context).edit().putBoolean(KEY_AYAH_TRANSLATION, on).apply()

    /** پوشه‌ی قاری در everyayah.com (فهرست در [Reciters]). */
    fun reciter(context: Context): String = Reciters.byFolder(prefs(context).getString(KEY_RECITER, null)).folder
    fun setReciter(context: Context, folder: String) = prefs(context).edit().putString(KEY_RECITER, folder).apply()

    fun setThemeMode(context: Context, mode: Int) = prefs(context).edit().putInt(KEY_THEME, mode).apply()
    fun setFontScale(context: Context, scale: Float) = prefs(context).edit().putFloat(KEY_SCALE, scale).apply()

    private fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
}
