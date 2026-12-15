package ir.tafsirrivai.app

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.os.Build
import java.io.File

/**
 * دیتابیس فقط‌خواندنی قرآن و روایات.
 *
 * فایل `assets/quran.db` در زمان بیلد با tools/build_db.py ساخته می‌شود (با `--fts 4`
 * تا SQLite داخلی اندروید بتواند جدول‌های جستجو را هم باز کند). در اولین اجرا، یا بعد از
 * هر نصب/به‌روزرسانی APK (lastUpdateTime تغییر کند)، به پوشه databases کپی می‌شود.
 */
object QuranDb {
    private const val ASSET_NAME = "quran.db"
    private const val PREFS = "quran_db"
    private const val KEY_STAMP = "copied_stamp"

    @Volatile
    private var db: SQLiteDatabase? = null

    fun get(context: Context): SQLiteDatabase {
        db?.let { return it }
        return synchronized(this) {
            db ?: open(context.applicationContext).also { db = it }
        }
    }

    private fun open(context: Context): SQLiteDatabase {
        val file = context.getDatabasePath(ASSET_NAME)
        val stamp = installStamp(context)
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (!file.exists() || prefs.getLong(KEY_STAMP, -1L) != stamp) {
            copyFromAssets(context, file)
            prefs.edit().putLong(KEY_STAMP, stamp).apply()
        }
        return SQLiteDatabase.openDatabase(
            file.path, null,
            SQLiteDatabase.OPEN_READONLY or SQLiteDatabase.NO_LOCALIZED_COLLATORS,
        )
    }

    private fun installStamp(context: Context): Long {
        val pm = context.packageManager
        val info = if (Build.VERSION.SDK_INT >= 33) {
            pm.getPackageInfo(context.packageName, android.content.pm.PackageManager.PackageInfoFlags.of(0))
        } else {
            @Suppress("DEPRECATION")
            pm.getPackageInfo(context.packageName, 0)
        }
        return info.lastUpdateTime
    }

    private fun copyFromAssets(context: Context, target: File) {
        target.parentFile?.mkdirs()
        val tmp = File(target.path + ".tmp")
        context.assets.open(ASSET_NAME).use { input ->
            tmp.outputStream().use { output -> input.copyTo(output, 64 * 1024) }
        }
        File(target.path + "-journal").delete()
        File(target.path + "-wal").delete()
        File(target.path + "-shm").delete()
        if (!tmp.renameTo(target)) {
            target.delete()
            check(tmp.renameTo(target)) { "rename failed" }
        }
    }

    data class Stats(val surahs: Int, val ayahs: Int, val narrations: Int, val ftsOk: Boolean)

    fun stats(context: Context): Stats {
        val d = get(context)
        fun count(sql: String): Int = d.rawQuery(sql, null).use { c -> if (c.moveToFirst()) c.getInt(0) else 0 }
        val fts = try {
            count("SELECT count(*) FROM ayah_fts WHERE ayah_fts MATCH 'الله'") > 0
        } catch (e: Exception) {
            false
        }
        return Stats(
            surahs = count("SELECT count(*) FROM surah"),
            ayahs = count("SELECT count(*) FROM ayah"),
            narrations = count("SELECT count(*) FROM narration WHERE kind = 'narration'"),
            ftsOk = fts,
        )
    }

    /** داده‌ی نمونه برای صفحه‌ی پیش‌نمایش سبک‌ها (مرحله ۳). */
    data class SampleAyah(val number: Int, val text: String, val narrationCount: Int)
    data class SampleNarration(
        val sourceFa: String, val sourceName: String?, val marker: String?, val isnad: String, val matn: String,
    )
    data class Sample(
        val surahName: String, val surahNameFa: String, val revelation: String, val ayahCount: Int,
        val ayahs: List<SampleAyah>, val narration: SampleNarration?,
    )

    fun sample(context: Context, surahId: Int = 1, narrationAyahId: Int = 2): Sample {
        val d = get(context)
        val (name, nameFa, rev, count) = d.rawQuery(
            "SELECT name_ar, name_fa, revelation, ayah_count FROM surah WHERE id = ?", arrayOf(surahId.toString()),
        ).use { c ->
            c.moveToFirst()
            listOf(c.getString(0), c.getString(1), c.getString(2), c.getInt(3).toString())
        }
        val ayahs = d.rawQuery(
            "SELECT number, text, narration_count FROM ayah WHERE surah_id = ? ORDER BY number LIMIT 7",
            arrayOf(surahId.toString()),
        ).use { c ->
            buildList { while (c.moveToNext()) add(SampleAyah(c.getInt(0), c.getString(1), c.getInt(2))) }
        }
        val narration = d.rawQuery(
            """SELECT s.name_fa, n.source_name, n.marker, n.text, n.isnad_len
               FROM narration n
               JOIN tafsir_block b ON b.id = n.block_id
               JOIN ayah_block ab ON ab.block_id = b.id
               JOIN tafsir_source s ON s.id = b.source_id
               WHERE ab.ayah_id = ? AND n.kind = 'narration' AND n.isnad_len > 0
               ORDER BY b.source_id, n.seq LIMIT 1""",
            arrayOf(narrationAyahId.toString()),
        ).use { c ->
            if (!c.moveToFirst()) null else {
                val text = c.getString(3)
                // isnad_len در پایتون بر حسب code point است؛ متن عربی در BMP است پس با UTF-16 برابر است.
                val cut = c.getInt(4).coerceIn(0, text.length)
                SampleNarration(
                    sourceFa = c.getString(0),
                    sourceName = c.getString(1),
                    marker = c.getString(2),
                    isnad = text.substring(0, cut).trim(),
                    matn = text.substring(cut).trim(),
                )
            }
        }
        return Sample(name, nameFa, rev, count.toInt(), ayahs, narration)
    }
    // ───────────── مرحله ۴: فهرست، صفحه خواندن، برگه روایات ─────────────
    // همه‌ی این توابع کار دیسک انجام می‌دهند؛ فقط از Dispatchers.IO صدا زده شوند.

    data class SurahInfo(
        val id: Int,
        val nameAr: String,
        val nameFa: String,
        val ayahCount: Int,
        val meccan: Boolean,
        val narrationCount: Int,
        val bismillahPrefixed: Boolean,
        /** تعداد روایات «فضلها» (فضیلت قرائت سوره) در جدول surah_virtue. */
        val virtueCount: Int = 0,
    )

    fun surahs(context: Context): List<SurahInfo> =
        get(context).rawQuery(
            "SELECT id, name_ar, name_fa, ayah_count, revelation, narration_count, bismillah_prefixed, virtue_count FROM surah ORDER BY id",
            null,
        ).use { c ->
            buildList(114) {
                while (c.moveToNext()) add(
                    SurahInfo(
                        id = c.getInt(0), nameAr = c.getString(1), nameFa = c.getString(2), ayahCount = c.getInt(3),
                        meccan = c.getString(4) == "meccan", narrationCount = c.getInt(5), bismillahPrefixed = c.getInt(6) == 1,
                        virtueCount = c.getInt(7),
                    ),
                )
            }
        }

    /** [id] شناسه‌ی سراسری آیه (۱..۶۲۳۶)، [number] شماره در سوره. */
    /** [page] صفحه‌ی مصحف مدینه (۱..۶۰۴، خط عثمان طه)؛ [pageEnd] = آخرین آیه‌ی آن صفحه. */
    /** [translation] ترجمه‌ی فارسی Tanzil (فولادوند)، عیناً از فایل منبع؛ null اگر نباشد. */
    data class AyahItem(
        val id: Int, val number: Int, val text: String, val narrationCount: Int,
        val page: Int = 0, val pageEnd: Boolean = false, val translation: String? = null,
    )

    /** شناسه‌ی ترجمه‌ی قرآن در `quran_translation_source` (۱ = fa.fooladvand). */
    const val QURAN_TRANSLATION_ID = 1

    fun ayahs(context: Context, surahId: Int): List<AyahItem> =
        get(context).rawQuery(
            """SELECT a.id, a.number, a.text, a.narration_count, a.page, a.page_end, t.text
               FROM ayah a LEFT JOIN ayah_translation t ON t.ayah_id = a.id AND t.source_id = $QURAN_TRANSLATION_ID
               WHERE a.surah_id = ? ORDER BY a.number""",
            arrayOf(surahId.toString()),
        ).use { c ->
            buildList {
                while (c.moveToNext()) add(
                    AyahItem(
                        c.getInt(0), c.getInt(1), c.getString(2), c.getInt(3), c.getInt(4), c.getInt(5) == 1,
                        if (c.isNull(6)) null else c.getString(6),
                    ),
                )
            }
        }

    data class QuranTranslationInfo(
        val nameFa: String, val translatorFa: String, val viaFa: String, val url: String,
        val lastUpdate: String, val ayahCount: Int,
    )

    /** منبع ترجمه‌ی قرآن برای زبانه‌ی «منابع». */
    fun quranTranslationSources(context: Context): List<QuranTranslationInfo> =
        get(context).rawQuery(
            "SELECT name_fa, translator_fa, via_fa, url, last_update, ayah_count FROM quran_translation_source ORDER BY id",
            null,
        ).use { c ->
            buildList {
                while (c.moveToNext()) add(
                    QuranTranslationInfo(c.getString(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4), c.getInt(5)),
                )
            }
        }

    /** یک ردیف جدول narration؛ [isHeading] برای سرفصل‌های «قوله تعالی…» البرهان. */
    data class NarrationItem(
        val id: Long,
        val isHeading: Boolean,
        val marker: String?,
        val sourceName: String?,
        val isnad: String,
        val matn: String,
        /** ترجمه‌ی فارسی چاپ‌شده (کلمه‌به‌کلمه از منبع؛ جدول narration_translation) یا null. */
        val translation: String? = null,
        /** برچسب منبع ترجمه، مثلاً «ترجمه: ناظمیان، گنجیان، خورشا — قائمیه». */
        val translationLabel: String? = null,
    )

    /** روایات یک block؛ اگر [ayahFrom] != [ayahTo] روایات درباره‌ی بازه‌ای از آیات است (شماره‌ها در سوره). */
    data class BlockNarrations(val blockId: Int, val ayahFrom: Int, val ayahTo: Int, val items: List<NarrationItem>)

    /** روایات یک منبع برای یک آیه؛ [count] فقط روایت‌ها (بدون سرفصل). منبعِ بدون روایت هم با blocks خالی برمی‌گردد. */
    data class SourceNarrations(val sourceId: Int, val nameFa: String, val count: Int, val blocks: List<BlockNarrations>)

    fun narrations(context: Context, ayahId: Int): List<SourceNarrations> {
        val d = get(context)
        val sources = d.rawQuery("SELECT id, name_fa FROM tafsir_source ORDER BY id", null).use { c ->
            buildList { while (c.moveToNext()) add(c.getInt(0) to c.getString(1)) }
        }
        // source_id → (block_id → block)
        val bySource = LinkedHashMap<Int, LinkedHashMap<Int, Triple<Int, Int, MutableList<NarrationItem>>>>()
        d.rawQuery(
            """SELECT b.source_id, b.id, b.ayah_from, b.ayah_to, n.id, n.kind, n.marker, n.source_name, n.isnad_len, n.text,
                      t.text, ts.translators_fa, ts.via_fa
               FROM ayah_block ab
               JOIN tafsir_block b ON b.id = ab.block_id
               JOIN narration n ON n.block_id = b.id
               LEFT JOIN narration_translation t ON t.narration_id = n.id
               LEFT JOIN translation_source ts ON ts.id = t.source_id
               WHERE ab.ayah_id = ?
               ORDER BY b.source_id, b.block_index, n.seq""",
            arrayOf(ayahId.toString()),
        ).use { c ->
            while (c.moveToNext()) {
                val blocks = bySource.getOrPut(c.getInt(0)) { LinkedHashMap() }
                val block = blocks.getOrPut(c.getInt(1)) { Triple(c.getInt(2), c.getInt(3), ArrayList()) }
                val text = c.getString(9) ?: ""
                // isnad_len در پایتون بر حسب code point است؛ متن عربی در BMP است پس با UTF-16 برابر است.
                val cut = c.getInt(8).coerceIn(0, text.length)
                block.third.add(
                    NarrationItem(
                        id = c.getLong(4),
                        isHeading = c.getString(5) == "heading",
                        marker = c.getString(6),
                        sourceName = c.getString(7),
                        isnad = text.substring(0, cut).trim(),
                        matn = text.substring(cut).trim(),
                        translation = c.getString(10),
                        translationLabel = if (c.isNull(10)) null else translationLabel(c.getString(11), c.getString(12)),
                    ),
                )
            }
        }
        return sources.map { (id, name) ->
            val blocks = bySource[id].orEmpty().map { (blockId, b) -> BlockNarrations(blockId, b.first, b.second, b.third) }
            SourceNarrations(id, name, blocks.sumOf { b -> b.items.count { !it.isHeading } }, blocks)
        }
    }

    /** «رضا ناظمیان، علی گنجیان، صادق خورشا» + «کتابخانه دیجیتال قائمیه (…)» → «ترجمه: ناظمیان، گنجیان، خورشا — قائمیه». */
    private fun translationLabel(translators: String?, via: String?): String {
        if (via.orEmpty().contains("ماشینی")) return "ترجمه‌ی ماشینی (هوش مصنوعی) — ممکن است دقیق نباشد"
        val names = translators.orEmpty().split('،', ',').map { it.trim() }.filter { it.isNotEmpty() }
            .joinToString("، ") { it.substringAfterLast(' ') }
        val site = if (via.orEmpty().contains("قائمیه")) "قائمیه" else via.orEmpty().substringBefore('(').trim()
        return buildString {
            append("ترجمه")
            if (names.isNotEmpty()) append(": ").append(names)
            if (site.isNotEmpty()) append(" — ").append(site)
        }
    }

    // ───────────── مرحله ۴٫۲: فضایل سوره («فضلها») ─────────────

    /** یک روایت فضیلت سوره؛ [ref] ارجاع منبعِ محقق کتاب (مثلاً «ثواب الأعمال: 111.»). */
    data class VirtueItem(
        val id: Long,
        val marker: String?,
        val sourceName: String?,
        val isnad: String,
        val matn: String,
        val ref: String?,
        val translation: String? = null,
        val translationLabel: String? = null,
    )

    /** روایات فضیلت یک سوره از یک منبع؛ [heading] عنوان بخش در کتاب (مثلاً «فضلها»). */
    data class SourceVirtues(val sourceId: Int, val nameFa: String, val heading: String, val items: List<VirtueItem>)

    /** فضایل سوره به تفکیک منبع (فقط منابعی که روایت دارند؛ فعلاً فقط البرهان). فهرست خالی = روایتی ثبت نشده. */
    fun virtues(context: Context, surahId: Int): List<SourceVirtues> {
        val bySource = LinkedHashMap<Int, Triple<String, String, MutableList<VirtueItem>>>()
        get(context).rawQuery(
            """SELECT v.source_id, s.name_fa, v.heading, v.id, v.marker, v.source_name, v.isnad_len, v.text, v.ref,
                      t.text, ts.translators_fa, ts.via_fa
               FROM surah_virtue v JOIN tafsir_source s ON s.id = v.source_id
               LEFT JOIN surah_virtue_translation t ON t.virtue_id = v.id
               LEFT JOIN translation_source ts ON ts.id = t.source_id
               WHERE v.surah_id = ?
               ORDER BY v.source_id, v.seq""",
            arrayOf(surahId.toString()),
        ).use { c ->
            while (c.moveToNext()) {
                val group = bySource.getOrPut(c.getInt(0)) { Triple(c.getString(1), c.getString(2), ArrayList()) }
                val text = c.getString(7) ?: ""
                val cut = c.getInt(6).coerceIn(0, text.length)
                group.third.add(
                    VirtueItem(
                        id = c.getLong(3),
                        marker = c.getString(4),
                        sourceName = c.getString(5),
                        isnad = text.substring(0, cut).trim(),
                        matn = text.substring(cut).trim(),
                        ref = c.getString(8),
                        translation = c.getString(9),
                        translationLabel = if (c.isNull(9)) null else translationLabel(c.getString(10), c.getString(11)),
                    ),
                )
            }
        }
        return bySource.map { (id, g) -> SourceVirtues(id, g.first, g.second, g.third) }
    }

    // ───────────── مرحله ۵: صفحه‌ی منابع ─────────────

    /** یک ترجمه (چاپی یا ماشینی؛ جدول translation_source) با تعداد روایت‌های ترجمه‌دار. */
    data class TranslationSourceInfo(
        val titleFa: String,
        val translatorsFa: String,
        val publisherFa: String,
        val viaFa: String,
        val url: String,
        val tafsirNameFa: String,
        val narrationCount: Int,
    )

    fun translationSources(context: Context): List<TranslationSourceInfo> =
        try {
            get(context).rawQuery(
                """SELECT t.title_fa, t.translators_fa, t.publisher_fa, t.via_fa, t.url, s.name_fa, t.narration_count
                   FROM translation_source t JOIN tafsir_source s ON s.id = t.tafsir_source_id ORDER BY t.id""",
                null,
            ).use { c ->
                buildList {
                    while (c.moveToNext()) add(
                        TranslationSourceInfo(c.getString(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4), c.getString(5), c.getInt(6)),
                    )
                }
            }
        } catch (e: Exception) {
            emptyList() // دیتابیس قدیمی بدون جدول ترجمه
        }

    /** تعداد روایات (بدون سرفصل) هر تفسیر، برای صفحه‌ی منابع. */
    fun tafsirCounts(context: Context): List<Pair<String, Int>> =
        get(context).rawQuery("SELECT name_fa, narration_count FROM tafsir_source ORDER BY id", null).use { c ->
            buildList { while (c.moveToNext()) add(c.getString(0) to c.getInt(1)) }
        }

    // ───────────── مرحله ۵: نشانک ─────────────

    data class BookmarkItem(val ayahId: Int, val surahId: Int, val surahNameFa: String, val surahNameAr: String, val number: Int, val text: String)

    /** آیه‌های نشانک‌شده به همان ترتیب [ids]. */
    fun ayahsByIds(context: Context, ids: List<Int>): List<BookmarkItem> {
        if (ids.isEmpty()) return emptyList()
        val byId = HashMap<Int, BookmarkItem>()
        get(context).rawQuery(
            """SELECT a.id, s.id, s.name_fa, s.name_ar, a.number, a.text FROM ayah a JOIN surah s ON s.id = a.surah_id
               WHERE a.id IN (${ids.joinToString(",")})""",
            null,
        ).use { c ->
            while (c.moveToNext()) byId[c.getInt(0)] = BookmarkItem(c.getInt(0), c.getInt(1), c.getString(2), c.getString(3), c.getInt(4), c.getString(5))
        }
        return ids.mapNotNull { byId[it] }
    }

    // ---------------------------------------------------------------- جستجو

    private val harakat = Regex("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
    private val normMap = mapOf(
        'ٱ' to "ا", 'أ' to "ا", 'إ' to "ا", 'آ' to "ا", 'ٲ' to "ا", 'ٳ' to "ا",
        'ى' to "ي", 'ی' to "ي", 'ئ' to "ي", 'ک' to "ك", 'ؤ' to "و", 'ة' to "ه", 'ۀ' to "ه",
        'ء' to "", '\u200c' to " ",
    )

    /** همان normalize_search در tools/build_db.py (نمایه‌ی FTS)؛ فقط برای جستجو، هرگز برای نمایش. */
    fun normalizeSearch(s: String): String {
        val sb = StringBuilder()
        for (ch in harakat.replace(s, "")) sb.append(normMap[ch] ?: ch)
        return sb.toString().replace(Regex("\\s+"), " ").trim()
    }

    /** عبارت MATCH امن: هر واژه جدا (AND)، واژه‌ی آخر پیشوندی. null یعنی چیزی برای جستجو نیست. */
    fun ftsQuery(raw: String): String? {
        val words = normalizeSearch(raw).split(' ')
            .map { w -> w.filter { it.isLetterOrDigit() } }
            .filter { it.isNotEmpty() }
        if (words.isEmpty() || words.last().length < 2 && words.size == 1) return null
        return words.mapIndexed { i, w -> if (i == words.lastIndex) "$w*" else w }.joinToString(" ")
    }

    /** [isTranslation]: یافته در ترجمه‌ی فارسی (آیه: فولادوند؛ روایت: ترجمه‌ی البرهان/قمی)؛ [text] همان ترجمه است. */
    data class SearchHit(
        val surahId: Int, val surahNameFa: String, val ayahNumber: Int,
        val text: String, val isNarration: Boolean, val isTranslation: Boolean = false,
    )

    fun search(context: Context, raw: String, limit: Int = 60): List<SearchHit> {
        val q = ftsQuery(raw) ?: return emptyList()
        val db = get(context)
        val out = ArrayList<SearchHit>()
        db.rawQuery(
            """SELECT s.id, s.name_fa, a.number, a.text FROM ayah_fts f
               JOIN ayah a ON a.id = f.rowid JOIN surah s ON s.id = a.surah_id
               WHERE ayah_fts MATCH ? ORDER BY a.id LIMIT ?""",
            arrayOf(q, limit.toString()),
        ).use { c -> while (c.moveToNext()) out += SearchHit(c.getInt(0), c.getString(1), c.getInt(2), c.getString(3), false) }
        db.rawQuery(
            """SELECT s.id, s.name_fa, b.ayah_from, n.text FROM narration_fts f
               JOIN narration n ON n.id = f.rowid JOIN tafsir_block b ON b.id = n.block_id
               JOIN surah s ON s.id = b.surah_id
               WHERE narration_fts MATCH ? AND n.kind = 'narration' ORDER BY n.id LIMIT ?""",
            arrayOf(q, limit.toString()),
        ).use { c -> while (c.moveToNext()) out += SearchHit(c.getInt(0), c.getString(1), c.getInt(2), c.getString(3), true) }
        // ترجمه‌های فارسی: جدول‌های FTS جدا (ayah_tr_fts، narration_tr_fts)؛ دیتابیس قدیمی بدون آن‌ها = بی‌نتیجه
        runCatching {
            db.rawQuery(
                """SELECT s.id, s.name_fa, a.number, t.text FROM ayah_tr_fts f
                   JOIN ayah a ON a.id = f.rowid JOIN surah s ON s.id = a.surah_id
                   JOIN ayah_translation t ON t.ayah_id = a.id AND t.source_id = $QURAN_TRANSLATION_ID
                   WHERE ayah_tr_fts MATCH ? ORDER BY a.id LIMIT ?""",
                arrayOf(q, limit.toString()),
            ).use { c -> while (c.moveToNext()) out += SearchHit(c.getInt(0), c.getString(1), c.getInt(2), c.getString(3), false, true) }
            db.rawQuery(
                """SELECT s.id, s.name_fa, b.ayah_from, t.text FROM narration_tr_fts f
                   JOIN narration_translation t ON t.narration_id = f.rowid
                   JOIN narration n ON n.id = t.narration_id JOIN tafsir_block b ON b.id = n.block_id
                   JOIN surah s ON s.id = b.surah_id
                   WHERE narration_tr_fts MATCH ? ORDER BY n.id LIMIT ?""",
                arrayOf(q, limit.toString()),
            ).use { c -> while (c.moveToNext()) out += SearchHit(c.getInt(0), c.getString(1), c.getInt(2), c.getString(3), true, true) }
        }
        return out
    }
}
