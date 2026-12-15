package ir.tafsirrivai.app.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.AyahAudio
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.toFaDigits
import ir.tafsirrivai.app.ui.theme.TafsirTheme

/** ارتفاع نوار پخش (بدون فاصله‌ی نوار ناوبری سیستم). */
val AudioBarHeight: Dp = 60.dp

/** شکل آیکون‌های پخش (برداری و ساده؛ آیکون پخش طبق قرارداد رسانه آینه نمی‌شود). */
enum class MediaGlyph { Play, Pause, Stop, Retry }

fun DrawScope.drawMediaGlyph(glyph: MediaGlyph, color: Color) {
    val w = size.width
    val h = size.height
    when (glyph) {
        MediaGlyph.Play -> drawPath(
            Path().apply { moveTo(w * 0.24f, h * 0.14f); lineTo(w * 0.88f, h * 0.5f); lineTo(w * 0.24f, h * 0.86f); close() },
            color,
        )
        MediaGlyph.Pause -> {
            drawRect(color, Offset(w * 0.2f, h * 0.15f), Size(w * 0.2f, h * 0.7f))
            drawRect(color, Offset(w * 0.6f, h * 0.15f), Size(w * 0.2f, h * 0.7f))
        }
        MediaGlyph.Stop -> drawRect(color, Offset(w * 0.2f, h * 0.2f), Size(w * 0.6f, h * 0.6f))
        MediaGlyph.Retry -> {
            val s = w * 0.11f
            drawArc(
                color, startAngle = -60f, sweepAngle = 300f, useCenter = false,
                topLeft = Offset(w * 0.18f, h * 0.18f), size = Size(w * 0.64f, h * 0.64f),
                style = androidx.compose.ui.graphics.drawscope.Stroke(s, cap = StrokeCap.Round),
            )
            drawPath(
                Path().apply { moveTo(w * 0.62f, h * 0.06f); lineTo(w * 0.84f, h * 0.24f); lineTo(w * 0.58f, h * 0.34f); close() },
                color,
            )
        }
    }
}

/**
 * نوار پخش آرام پایین صفحه‌ی خواندن: یک سطر کاغذی با خط مویی بالا، وضعیت و نام قاری،
 * دکمه‌ی پخش/مکث و توقف. هنگام خطا پیام فارسی و دکمه‌ی «دوباره».
 */
@Composable
fun AudioBar(
    state: AyahAudio.State,
    reciterName: String,
    onPause: () -> Unit,
    onResume: () -> Unit,
    onStop: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val nav = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    val where = if (state.ayah == 0) "بسمله" else "آیه‌ی ${state.ayah.toFaDigits()}"
    val line1 = when (state.status) {
        AyahAudio.Status.Loading -> "در حال دریافت $where…"
        AyahAudio.Status.Playing -> (if (state.continuous) "پخش پیوسته · " else "پخش · ") + where
        AyahAudio.Status.Paused -> "مکث · $where"
        AyahAudio.Status.Error -> state.message ?: "پخش ممکن نشد."
        AyahAudio.Status.Idle -> ""
    }
    Column(
        modifier
            .fillMaxWidth()
            .background(c.paperRaised),
    ) {
        Box(Modifier.fillMaxWidth().height(Hairline).background(c.rule))
        Row(
            Modifier
                .fillMaxWidth()
                .padding(bottom = nav)
                .height(AudioBarHeight)
                .padding(start = 18.dp, end = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    line1,
                    style = t.surahMeta,
                    color = if (state.status == AyahAudio.Status.Error) c.vermilion else c.ink,
                    maxLines = if (state.status == AyahAudio.Status.Error) 2 else 1,
                    overflow = TextOverflow.Ellipsis,
                )
                if (state.status != AyahAudio.Status.Error) {
                    Text("تلاوت $reciterName", style = t.sectionLabel, color = c.inkFaint, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
            val primary = when (state.status) {
                AyahAudio.Status.Playing, AyahAudio.Status.Loading -> MediaGlyph.Pause
                AyahAudio.Status.Error -> MediaGlyph.Retry
                else -> MediaGlyph.Play
            }
            MediaButton(
                glyph = primary,
                label = when (primary) {
                    MediaGlyph.Pause -> "مکث"
                    MediaGlyph.Retry -> "دوباره"
                    else -> "ادامه‌ی پخش"
                },
                filled = true,
                onClick = {
                    when (state.status) {
                        AyahAudio.Status.Playing, AyahAudio.Status.Loading -> onPause()
                        else -> onResume()
                    }
                },
            )
            MediaButton(glyph = MediaGlyph.Stop, label = "توقف پخش", filled = false, onClick = onStop)
        }
    }
}

@Composable
fun MediaButton(glyph: MediaGlyph, label: String, filled: Boolean, onClick: () -> Unit, tint: Color? = null) {
    val c = TafsirTheme.colors
    Box(
        Modifier
            .size(48.dp)
            .clip(CircleShape)
            .clickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = ripple(color = c.tileLapis),
                role = Role.Button,
                onClickLabel = label,
                onClick = onClick,
            )
            .semantics { contentDescription = label },
        contentAlignment = Alignment.Center,
    ) {
        Box(
            Modifier
                .size(38.dp)
                .clip(CircleShape)
                .background(if (filled) c.tileLapis else Color.Transparent)
                .border(Hairline, if (filled) c.tileLapis else c.rule, CircleShape),
            contentAlignment = Alignment.Center,
        ) {
            Canvas(Modifier.size(14.dp)) { drawMediaGlyph(glyph, tint ?: if (filled) c.onLapis else c.ink) }
        }
    }
}
