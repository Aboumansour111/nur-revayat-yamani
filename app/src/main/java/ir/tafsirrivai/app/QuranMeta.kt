package ir.tafsirrivai.app

/**
 * فراداده‌ی ثابت تقسیم‌بندی قرآن (فقط برای نمایش؛ متن قرآن دست نمی‌خورد).
 * آغاز ۳۰ جزء طبق تقسیم مشهور (همان quran-data.js تنزیل): (سوره، آیه).
 */
object QuranMeta {
    private val JUZ_START = arrayOf(
        1 to 1, 2 to 142, 2 to 253, 3 to 93, 4 to 24, 4 to 148, 5 to 82, 6 to 111, 7 to 88, 8 to 41,
        9 to 93, 11 to 6, 12 to 53, 15 to 1, 17 to 1, 18 to 75, 21 to 1, 23 to 1, 25 to 21, 27 to 56,
        29 to 46, 33 to 31, 36 to 28, 39 to 32, 41 to 47, 46 to 1, 51 to 31, 58 to 1, 67 to 1, 78 to 1,
    )

    /** شماره‌ی جزء (۱..۳۰) برای آیه‌ی [ayah] از سوره‌ی [surah]. */
    fun juzOf(surah: Int, ayah: Int = 1): Int {
        var juz = 1
        for (i in JUZ_START.indices) {
            val (s, a) = JUZ_START[i]
            if (surah > s || (surah == s && ayah >= a)) juz = i + 1 else break
        }
        return juz
    }
}
