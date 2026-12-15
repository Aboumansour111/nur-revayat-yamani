package ir.tafsirrivai.app

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.widget.Toast
import ir.tafsirrivai.app.ui.components.toFaDigits

/**
 * رونوشت و هم‌رسانی آیه و روایت. متن عربی و ترجمه‌ها عیناً همان متن نمایش‌داده‌شده‌اند؛
 * فقط نام سوره، شماره‌ی آیه و منبع به آن افزوده می‌شود.
 */
object ShareText {
    fun ayah(surahNameFa: String, number: Int, text: String, translation: String?): String = buildString {
        append(text.trim())
        if (!translation.isNullOrBlank()) append("\n\n").append(translation.trim()).append("\n(ترجمه‌ی فولادوند)")
        append("\n\n— سوره‌ی ").append(surahNameFa).append("، آیه‌ی ").append(number.toFaDigits())
    }

    fun narration(
        tafsirNameFa: String,
        surahNameFa: String,
        ayahNumber: Int,
        sourceName: String?,
        isnad: String,
        matn: String,
        translation: String?,
        translationLabel: String?,
    ): String = buildString {
        if (!sourceName.isNullOrBlank()) append(sourceName.trim()).append('\n')
        append(listOf(isnad, matn).filter { it.isNotBlank() }.joinToString(" ") { it.trim() })
        if (!translation.isNullOrBlank()) {
            append("\n\n").append(translation.trim())
            if (!translationLabel.isNullOrBlank()) append("\n(").append(translationLabel.trim()).append(')')
        }
        append("\n\n— ").append(tafsirNameFa).append("، روایت سوره‌ی ").append(surahNameFa)
            .append("، آیه‌ی ").append(ayahNumber.toFaDigits())
    }

    fun copy(context: Context, text: String) {
        runCatching {
            val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            cm.setPrimaryClip(ClipData.newPlainText("نور روایت", text))
            Toast.makeText(context, "رونوشت شد", Toast.LENGTH_SHORT).show()
        }
    }

    fun share(context: Context, text: String) {
        runCatching {
            val send = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_TEXT, text)
            }
            context.startActivity(Intent.createChooser(send, "هم‌رسانی").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        }
    }
}
