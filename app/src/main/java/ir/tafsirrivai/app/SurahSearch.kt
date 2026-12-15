package ir.tafsirrivai.app

/**
 * جستجوی سوره در فهرست: با نام فارسی، نام عربی یا شماره (رقم فارسی، عربی یا لاتین)، همزمان با تایپ.
 * نرمال‌سازی فقط برای مقایسه است؛ متنی که نمایش داده می‌شود هرگز تغییر نمی‌کند.
 * بدون وابستگی به اندروید تا بتوان آن را جدا آزمود.
 */
object SurahSearch {
    /** نام‌ها و شماره‌ی یک سوره برای جستجو. */
    data class Entry(val id: Int, val nameFa: String, val nameAr: String)

    private val digitMap: Map<Char, Char> = buildMap {
        for (i in 0..9) {
            put('۰' + i, '0' + i) // فارسی
            put('٠' + i, '0' + i) // عربی
        }
    }

    private val letterMap: Map<Char, String> = mapOf(
        'ي' to "ی", 'ى' to "ی", 'ئ' to "ی", 'ے' to "ی",
        'ك' to "ک", 'ڪ' to "ک",
        'أ' to "ا", 'إ' to "ا", 'آ' to "ا", 'ٱ' to "ا", 'ٲ' to "ا", 'ٳ' to "ا",
        'ؤ' to "و",
        'ة' to "ه", 'ۀ' to "ه", 'ۃ' to "ه",
        'ء' to "",
        'ـ' to "", // کشیده
        '\u200c' to "", '\u200d' to "", '\u200e' to "", '\u200f' to "", '\u00a0' to " ",
    )

    /** اعراب و نشانه‌های قرآنی (U+064B–U+065F، U+0670، U+06D6–U+06ED). */
    private fun isMark(ch: Char): Boolean =
        ch in '\u064B'..'\u065F' || ch == '\u0670' || ch in '\u06D6'..'\u06ED' || ch in '\u0610'..'\u061A'

    /** نویسه‌به‌نویسه: اعراب حذف، حروف و ارقام یکسان؛ خروجی واژه‌ها (بدون فاصله و نشانه). */
    private fun words(s: String): List<String> {
        val sb = StringBuilder(s.length)
        for (ch in s) {
            if (isMark(ch)) continue
            val d = digitMap[ch]
            if (d != null) { sb.append(d); continue }
            val m = letterMap[ch]
            if (m != null) sb.append(m) else sb.append(ch.lowercaseChar())
        }
        return sb.toString().split(' ', '-', '\t', '\n', '،', ',', '.', '(', ')').filter { it.isNotEmpty() }
    }

    private fun stripAl(w: String): String = if (w.length > 2 && w.startsWith("ال")) w.substring(2) else w

    /**
     * یکسان‌سازی برای مقایسه: ی/ي/ى، ک/ك، همزه‌ها (أ إ آ ← ا، ة ← ه)، حذف اعراب، نیم‌فاصله و کشیده،
     * ارقام به لاتین، حذف فاصله‌ها و «ال» آغازین هر واژه (تا «بقره» و «البقرة» هر دو پیدا شوند).
     */
    fun normalize(s: String): String = words(s).joinToString("") { stripAl(it) }

    /** همان یکسان‌سازی ولی بدون حذف «ال» (برای وقتی کاربر هنوز در حال تایپ «الب…» است). */
    fun normalizeKeepAl(s: String): String = words(s).joinToString("")

    /** آیا [query] (خام، همان‌طور که کاربر تایپ کرده) با این سوره جور است؟ رشته‌ی خالی یعنی همه. */
    fun matches(entry: Entry, query: String): Boolean {
        val full = normalizeKeepAl(query)
        if (full.isEmpty()) return true
        if (full.all { it in '0'..'9' }) return entry.id.toString() == full.trimStart('0').ifEmpty { "0" }
        val strip = normalize(query)
        val names = listOf(entry.nameFa, entry.nameAr)
        if (names.any { normalizeKeepAl(it).contains(full) }) return true
        // «ال» آغازین حذف شد ولی چیزی کمتر از دو حرف ماند (مثلاً «الب»): فقط تطبیق کامل بالا کافی است.
        if (strip.length < 2 && strip != full) return false
        return strip.isNotEmpty() && names.any { normalize(it).contains(strip) }
    }

    /** فیلتر با حفظ ترتیب؛ سوره‌هایی که نامشان با عبارت آغاز می‌شود جلوتر می‌آیند. */
    fun <T> filter(items: List<T>, query: String, entry: (T) -> Entry): List<T> {
        val q = normalize(query)
        if (normalizeKeepAl(query).isEmpty()) return items
        val hits = items.filter { matches(entry(it), query) }
        if (q.isEmpty() || q.all { it in '0'..'9' }) return hits
        return hits.sortedBy { item ->
            val e = entry(item)
            if (normalize(e.nameFa).startsWith(q) || normalize(e.nameAr).startsWith(q)) 0 else 1
        }
    }
}
