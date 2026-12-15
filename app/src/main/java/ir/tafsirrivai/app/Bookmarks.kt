package ir.tafsirrivai.app

import android.content.Context

/**
 * نشانک آیه‌ها (مرحله ۵): شناسه‌ی سراسری آیه‌ها (۱..۶۲۳۶) به ترتیب افزودن، جدیدترین اول.
 * فقط SharedPreferences روی همین گوشی.
 */
object Bookmarks {
    private const val PREFS = "bookmarks"
    private const val KEY = "ayah_ids"

    fun list(context: Context): List<Int> =
        prefs(context).getString(KEY, "").orEmpty().split(',').mapNotNull { it.toIntOrNull() }
            .filter { it in 1..6236 }.distinct()

    fun has(context: Context, ayahId: Int): Boolean = ayahId in list(context)

    /** نشانک را روشن/خاموش می‌کند و وضعیت جدید را برمی‌گرداند. */
    fun toggle(context: Context, ayahId: Int): Boolean {
        val cur = list(context)
        val now = ayahId !in cur
        val next = if (now) listOf(ayahId) + cur else cur - ayahId
        prefs(context).edit().putString(KEY, next.joinToString(",")).apply()
        return now
    }

    private fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
}
