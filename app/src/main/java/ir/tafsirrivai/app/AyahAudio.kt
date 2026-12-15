package ir.tafsirrivai.app

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/**
 * قاریان everyayah.com. نام پوشه‌ها با درخواست HTTP واقعی بررسی شده‌اند (۲۰۲۶-۱۲-۱۵):
 * برای هر پوشه 001001.mp3، 002286.mp3 و 114006.mp3 پاسخ 200 داده‌اند.
 */
object Reciters {
    data class Reciter(val folder: String, val nameFa: String)

    val all = listOf(
        Reciter("Alafasy_128kbps", "مشاری راشد العفاسی"),
        Reciter("Abdul_Basit_Murattal_192kbps", "عبدالباسط عبدالصمد (ترتیل)"),
        Reciter("Husary_128kbps", "محمود خلیل الحصری"),
        Reciter("Minshawy_Murattal_128kbps", "محمد صدیق المنشاوی (ترتیل)"),
        Reciter("Parhizgar_48kbps", "شهریار پرهیزگار"),
    )

    val default = all.first()

    fun byFolder(folder: String?): Reciter = all.firstOrNull { it.folder == folder } ?: default

    /** نشانی فایل یک آیه: https://everyayah.com/data/<قاری>/SSSAAA.mp3 */
    fun url(folder: String, surah: Int, ayah: Int): String =
        "https://everyayah.com/data/$folder/%03d%03d.mp3".format(java.util.Locale.US, surah, ayah)
}

/**
 * پخش آنلاین آیه‌ها با MediaPlayer خود اندروید (بدون کتابخانه‌ی اضافه). اینترنت فقط برای همین صوت است.
 * همه‌ی متدها و فراخوان‌ها روی رشته‌ی اصلی اجرا می‌شوند؛ وضعیت با state کامپوز خوانده می‌شود.
 * [release] را هنگام ترک صفحه صدا بزنید.
 */
class AyahAudio(context: Context) {
    private val app = context.applicationContext

    enum class Status { Idle, Loading, Playing, Paused, Error }

    /** وضعیت فعلی؛ [ayah] شماره‌ی آیه در سوره (۰ = بسمله‌ی آغاز سوره). */
    data class State(
        val status: Status = Status.Idle,
        val surah: Int = 0,
        val ayah: Int = 0,
        val continuous: Boolean = false,
        val message: String? = null,
    )

    var state by mutableStateOf(State())
        private set

    private var player: MediaPlayer? = null
    private var generation = 0
    private var queue: List<Int> = emptyList()   // شماره‌ی آیه‌ها؛ ۰ = بسمله (فایل 001001)
    private var queueIndex = 0
    private var folder = Reciters.default.folder

    /** فقط همین یک آیه. */
    fun playSingle(reciterFolder: String, surah: Int, ayah: Int) =
        start(reciterFolder, surah, listOf(ayah), continuous = false)

    /** از [ayah] تا پایان سوره؛ اگر از آیه‌ی ۱ شروع شود (جز فاتحه و توبه) اول بسمله پخش می‌شود. */
    fun playFrom(reciterFolder: String, surah: Int, ayah: Int, ayahCount: Int) {
        val from = ayah.coerceIn(1, ayahCount.coerceAtLeast(1))
        val list = buildList {
            if (from == 1 && surah != 1 && surah != 9) add(0)
            addAll(from..ayahCount)
        }
        start(reciterFolder, surah, list, continuous = true)
    }

    fun pause() {
        val p = player ?: return
        if (state.status == Status.Playing) {
            runCatching { p.pause() }
            state = state.copy(status = Status.Paused)
        }
    }

    fun resume() {
        val p = player
        if (state.status == Status.Paused && p != null) {
            runCatching { p.start() }.onSuccess { state = state.copy(status = Status.Playing) }
                .onFailure { fail() }
        } else if (state.status == Status.Error && queue.isNotEmpty()) {
            if (!online()) { offline(); return }
            playIndex(queueIndex)
        }
    }

    fun stop() {
        generation++
        releasePlayer()
        queue = emptyList()
        state = State()
    }

    fun release() = stop()

    private fun start(reciterFolder: String, surah: Int, list: List<Int>, continuous: Boolean) {
        generation++
        releasePlayer()
        folder = reciterFolder
        queue = list
        queueIndex = 0
        state = State(Status.Loading, surah, list.firstOrNull() ?: 0, continuous)
        if (!online()) { offline(); return }
        playIndex(0)
    }

    private fun playIndex(i: Int) {
        val gen = ++generation
        releasePlayer()
        if (i !in queue.indices) { stop(); return }
        queueIndex = i
        val ayah = queue[i]
        val surah = state.surah
        state = state.copy(status = Status.Loading, ayah = ayah, message = null)
        val url = if (ayah == 0) Reciters.url(folder, 1, 1) else Reciters.url(folder, surah, ayah)
        val mp = MediaPlayer()
        player = mp
        try {
            mp.setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build(),
            )
            mp.setOnPreparedListener {
                if (gen != generation) return@setOnPreparedListener
                runCatching { it.start() }.onSuccess { state = state.copy(status = Status.Playing) }.onFailure { fail() }
            }
            mp.setOnCompletionListener {
                if (gen != generation) return@setOnCompletionListener
                if (state.continuous && queueIndex + 1 < queue.size) playIndex(queueIndex + 1) else stop()
            }
            mp.setOnErrorListener { _, _, _ ->
                if (gen == generation) fail()
                true
            }
            mp.setDataSource(url)
            mp.prepareAsync()
        } catch (e: Exception) {
            fail()
        }
    }

    private fun fail() {
        generation++
        releasePlayer()
        state = state.copy(
            status = Status.Error,
            message = if (online()) "پخش این آیه ممکن نشد. کمی بعد دوباره امتحان کنید."
            else "اتصال اینترنت برقرار نیست. پخش صوت به اینترنت نیاز دارد.",
        )
    }

    private fun offline() {
        state = state.copy(status = Status.Error, message = "اتصال اینترنت برقرار نیست. پخش صوت به اینترنت نیاز دارد.")
    }

    private fun releasePlayer() {
        val p = player ?: return
        player = null
        runCatching { p.setOnPreparedListener(null) }
        runCatching { p.setOnCompletionListener(null) }
        runCatching { p.setOnErrorListener(null) }
        runCatching { p.reset() }
        runCatching { p.release() }
    }

    private fun online(): Boolean = runCatching {
        val cm = app.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val caps = cm.getNetworkCapabilities(cm.activeNetwork ?: return false) ?: return false
        caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
    }.getOrDefault(true)
}
