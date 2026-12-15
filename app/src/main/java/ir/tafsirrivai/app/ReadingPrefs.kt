package ir.tafsirrivai.app

import android.content.Context

/**
 * آخرین جای خواندن (سوره و آیه) برای کارت «ادامهٔ خواندن» در فهرست.
 * فقط SharedPreferences (بدون DataStore) تا حجم و وابستگی اضافه نشود.
 */
object ReadingPrefs {
    private const val PREFS = "reading"
    private const val KEY_SURAH = "last_surah"
    private const val KEY_AYAH = "last_ayah"

    data class LastRead(val surahId: Int, val ayahNumber: Int)

    fun lastRead(context: Context): LastRead? {
        val p = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val s = p.getInt(KEY_SURAH, 0)
        return if (s in 1..114) LastRead(s, p.getInt(KEY_AYAH, 1).coerceAtLeast(1)) else null
    }

    fun save(context: Context, surahId: Int, ayahNumber: Int) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putInt(KEY_SURAH, surahId)
            .putInt(KEY_AYAH, ayahNumber)
            .apply()
    }
}
