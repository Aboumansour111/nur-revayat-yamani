package ir.tafsirrivai.app.ui.components

import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Shader
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.ShaderBrush
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.ui.theme.TafsirColors
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import java.util.Random
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/*
 * تزئینات «نسخه خطی مدرن»: همه با Canvas و Path کشیده می‌شوند (بدون تصویر و بدون کتابخانه).
 * خط‌ها مویی (hairline)، فقط جوهر و شنگرفی؛ بدون سایه، بدون قاب سنگین، بدون سبز/طلایی.
 */

/** ضخامت خط مویی تزئینات. */
val Hairline: Dp = 0.8.dp

private const val INNER = 0.76537f // cos45/cos22.5: شعاع رأس‌های فرورفته‌ی ستاره‌ی هشت‌پر

/** مسیر ستاره‌ی هشت‌پر «خاتم» (دو مربع روی هم با ۴۵ درجه اختلاف) به‌صورت یک خط پیرامونی ۱۶ رأسی. */
fun khatamPath(cx: Float, cy: Float, r: Float, path: Path = Path()): Path {
    path.reset()
    for (i in 0 until 16) {
        val a = Math.toRadians(-90.0 + i * 22.5)
        val rr = if (i % 2 == 0) r else r * INNER
        val x = cx + (rr * cos(a)).toFloat()
        val y = cy + (rr * sin(a)).toFloat()
        if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
    }
    path.close()
    return path
}

// ---------------------------------------------------------------- کاغذ

/**
 * زمینه‌ی کاغذی: رنگ کاغذ + بافت دانه و الیاف بسیار ملایم (یک کاشی ۱۶۰px که یک‌بار به‌صورت
 * رویه‌ای ساخته و تکرار می‌شود؛ هیچ فایل تصویری به APK اضافه نمی‌شود) + سایه‌روشن خیلی کم لبه‌ها.
 */
fun Modifier.paperBackground(color: Color? = null, vignette: Boolean = true): Modifier = composed {
    val c = TafsirTheme.colors
    val density = LocalDensity.current.density
    val brush = remember(c.isDark, density) { paperGrainBrush(c, density) }
    val base = color ?: c.paper
    drawBehind {
        drawRect(base)
        drawRect(brush)
        if (vignette) {
            drawRect(
                Brush.radialGradient(
                    0.55f to Color.Transparent,
                    1f to (if (c.isDark) Color.Black.copy(alpha = 0.22f) else Color(0xFF5A4320).copy(alpha = 0.07f)),
                    center = Offset(size.width / 2, size.height * 0.42f),
                    radius = max(size.width, size.height) * 0.78f,
                ),
            )
        }
    }
}

private fun paperGrainBrush(c: TafsirColors, density: Float): ShaderBrush {
    val n = 160
    val rnd = Random(1405)
    val px = IntArray(n * n)
    // روز: لکه‌های قهوه‌ای-جوهری و روشن؛ شب: ذرات کرم خیلی کم‌رنگ و تیره.
    val darkSpeck = if (c.isDark) 0x000000 else 0x4A3A22
    val lightSpeck = if (c.isDark) 0xE8DFCB else 0xFFFDF6
    val k = if (c.isDark) 7.0 else 9.0
    for (i in px.indices) {
        val g = rnd.nextGaussian()
        val a = min(255, (abs(g) * k).toInt())
        px[i] = (a shl 24) or (if (g > 0) darkSpeck else lightSpeck)
    }
    val bmp = Bitmap.createBitmap(n, n, Bitmap.Config.ARGB_8888)
    bmp.setPixels(px, 0, n, 0, 0, n, n)
    // الیاف: منحنی‌های کوتاه مویی؛ هر کدام در ۹ جابه‌جایی کشیده می‌شود تا کاشی بی‌درز تکرار شود.
    val canvas = android.graphics.Canvas(bmp)
    val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 0.6f
        color = (if (c.isDark) Color(0xFFE8DFCB) else Color(0xFF6B5532)).copy(alpha = if (c.isDark) 0.05f else 0.07f).toArgb()
    }
    val path = android.graphics.Path()
    repeat(26) {
        val x = rnd.nextFloat() * n
        val y = rnd.nextFloat() * n
        val len = 10f + rnd.nextFloat() * 34f
        val ang = rnd.nextFloat() * Math.PI.toFloat()
        val bend = (rnd.nextFloat() - 0.5f) * 10f
        val ex = x + cos(ang) * len
        val ey = y + sin(ang) * len
        for (dx in -1..1) for (dy in -1..1) {
            path.reset()
            path.moveTo(x + dx * n, y + dy * n)
            path.quadTo((x + ex) / 2 + dx * n + bend, (y + ey) / 2 + dy * n - bend, ex + dx * n, ey + dy * n)
            canvas.drawPath(path, paint)
        }
    }
    val shader = BitmapShader(bmp, Shader.TileMode.REPEAT, Shader.TileMode.REPEAT)
    // کاشی کمی بزرگ‌تر از پیکسل واقعی تا دانه روی صفحه‌های پرتراکم هم (به‌شکل نرم) دیده شود.
    val scale = (density / 1.6f).coerceAtLeast(1f)
    shader.setLocalMatrix(Matrix().apply { setScale(scale, scale) })
    return ShaderBrush(shader)
}

// ---------------------------------------------------------------- گره‌چینی (سرلوح مینیمال)

/**
 * نوار گره‌چینی: ردیفی از ستاره‌های هشت‌پر خاتم که سرهایشان به هم می‌رسد و خطوط مورب‌شان
 * روی دو خط مویی بالا و پایین به هم می‌پیوندند (الگوی ستاره و چلیپا). ستاره‌ها شنگرفی، شبکه جوهری کم‌رنگ.
 */
fun DrawScope.drawGirihBand(lattice: Color, star: Color, stroke: Float) {
    val h = size.height
    val r = h / 2f
    val cy = h / 2f
    var count = max(1, (size.width / (2 * r)).toInt())
    if (count % 2 == 0) count -= 1 // تعداد فرد تا یک ستاره دقیقاً وسط باشد
    val x0 = (size.width - count * 2 * r) / 2f + r
    // دو خط مویی بالا و پایین، سراسری
    drawLine(lattice, Offset(0f, stroke / 2), Offset(size.width, stroke / 2), stroke)
    drawLine(lattice, Offset(0f, h - stroke / 2), Offset(size.width, h - stroke / 2), stroke)
    val p = Path()
    val d = r * 0.70711f
    for (i in 0 until count) {
        val cx = x0 + i * 2 * r
        // مورب‌ها از رأس‌های ۴۵ درجه تا لبه‌ها (با همسایه در وسط فاصله به هم می‌رسند)
        for (sx in intArrayOf(-1, 1)) for (sy in intArrayOf(-1, 1)) {
            drawLine(lattice, Offset(cx + sx * d, cy + sy * d), Offset(cx + sx * r, cy + sy * r), stroke)
        }
        val emphasis = i == count / 2
        drawPath(khatamPath(cx, cy, r * 0.98f, p), star.copy(alpha = if (emphasis) 1f else 0.78f), style = Stroke(stroke))
        drawPath(khatamPath(cx, cy, r * 0.42f, p), lattice, style = Stroke(stroke))
        if (emphasis) drawCircle(star, radius = r * 0.12f, center = Offset(cx, cy))
    }
}

/** نوار گره‌چینی به‌صورت کامپوننت (ارتفاع پیش‌فرض ۲۴dp). */
@Composable
fun GirihBand(modifier: Modifier = Modifier, height: Dp = 24.dp) {
    val c = TafsirTheme.colors
    Canvas(modifier.fillMaxWidth().height(height)) {
        drawGirihBand(lattice = c.inkFaint.copy(alpha = 0.55f), star = c.vermilion, stroke = Hairline.toPx())
    }
}

/** خط مویی با یک ستاره‌ی کوچک خاتم در وسط: جداکننده‌ی بخش‌ها. */
@Composable
fun StarRule(modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Canvas(modifier.fillMaxWidth().height(14.dp)) {
        val s = Hairline.toPx()
        val cx = size.width / 2
        val cy = size.height / 2
        val r = 5.dp.toPx()
        val gap = r + 6.dp.toPx()
        // خط از دو طرف به ستاره نازک می‌شود (گرادیان شفاف در لبه‌ها)
        drawLine(
            Brush.horizontalGradient(listOf(Color.Transparent, c.rule, c.rule), startX = 0f, endX = cx - gap),
            Offset(0f, cy), Offset(cx - gap, cy), s,
        )
        drawLine(
            Brush.horizontalGradient(listOf(c.rule, c.rule, Color.Transparent), startX = cx + gap, endX = size.width),
            Offset(cx + gap, cy), Offset(size.width, cy), s,
        )
        drawPath(khatamPath(cx, cy, r), c.vermilion, style = Stroke(s))
        drawCircle(c.vermilion, radius = 1.2.dp.toPx(), center = Offset(cx, cy))
    }
}

/** نماد کوچک مکی (لوزی مویی) / مدنی (دایره با نقطه). */
@Composable
fun RevelationGlyph(meccan: Boolean, modifier: Modifier = Modifier, color: Color = TafsirTheme.colors.inkSoft) {
    Canvas(modifier.size(9.dp)) {
        val s = Hairline.toPx() * 1.1f
        val cx = size.width / 2
        val cy = size.height / 2
        val r = min(size.width, size.height) / 2 - s
        if (meccan) {
            val p = Path().apply {
                moveTo(cx, cy - r); lineTo(cx + r, cy); lineTo(cx, cy + r); lineTo(cx - r, cy); close()
            }
            drawPath(p, color, style = Stroke(s))
        } else {
            drawCircle(color, radius = r, center = Offset(cx, cy), style = Stroke(s))
            drawCircle(color, radius = r * 0.32f, center = Offset(cx, cy))
        }
    }
}
