package ir.tafsirrivai.app.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.RoundRect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.ui.theme.TafsirColors
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin

/*
 * تذهیب برداری: سرلوح، کتیبه، شمسه، اسلیمی، گره‌چینی، کنگره و جدول (کادر صفحه).
 * همه با Path و Canvas کشیده می‌شوند (بدون تصویر بیت‌مپی) تا حجم APK ثابت بماند.
 * رنگ‌ها: طلایی، لاجوردی، شنگرفی و فیروزه‌ای از TafsirColors.
 */

// ---------------------------------------------------------------- مسیرها

/** ستاره‌ی n‌پر (رأس اول رو به بالا). */
fun starPath(cx: Float, cy: Float, rOuter: Float, rInner: Float, points: Int, path: Path = Path()): Path {
    path.reset()
    for (i in 0 until points * 2) {
        val a = Math.toRadians(-90.0 + i * 180.0 / points)
        val r = if (i % 2 == 0) rOuter else rInner
        val x = cx + (r * cos(a)).toFloat()
        val y = cy + (r * sin(a)).toFloat()
        if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
    }
    path.close()
    return path
}

/** دایره‌ی کنگره‌دار (لبه‌ی گلبرگی شمسه): [petals] قوس بیرون‌زده روی دایره‌ی r. */
fun scallopPath(cx: Float, cy: Float, r: Float, petals: Int, depth: Float = 0.18f, path: Path = Path()): Path {
    path.reset()
    val step = 2 * Math.PI / petals
    for (i in 0..petals) {
        val a = -Math.PI / 2 + i * step
        val x = cx + (r * cos(a)).toFloat()
        val y = cy + (r * sin(a)).toFloat()
        if (i == 0) {
            path.moveTo(x, y)
        } else {
            val m = a - step / 2
            val rc = r * (1 + 2 * depth)
            path.quadraticBezierTo(cx + (rc * cos(m)).toFloat(), cy + (rc * sin(m)).toFloat(), x, y)
        }
    }
    path.close()
    return path
}

/**
 * کتیبه (کارتوش) افقی با دو سر ترنجی نوک‌دار: لبه‌های بالا و پایین صاف، دو سر با منحنی
 * دوقوسی (ogee) به یک نوک می‌رسند.
 */
fun cartouchePath(r: Rect, path: Path = Path()): Path {
    path.reset()
    val h = r.height
    val cy = r.center.y
    val e = min(h * 0.62f, r.width * 0.2f) // طول سرها
    path.moveTo(r.left + e, r.top)
    path.lineTo(r.right - e, r.top)
    path.cubicTo(r.right - e * 0.35f, r.top, r.right - e * 0.55f, cy - h * 0.18f, r.right, cy)
    path.cubicTo(r.right - e * 0.55f, cy + h * 0.18f, r.right - e * 0.35f, r.bottom, r.right - e, r.bottom)
    path.lineTo(r.left + e, r.bottom)
    path.cubicTo(r.left + e * 0.35f, r.bottom, r.left + e * 0.55f, cy + h * 0.18f, r.left, cy)
    path.cubicTo(r.left + e * 0.55f, cy - h * 0.18f, r.left + e * 0.35f, r.top, r.left + e, r.top)
    path.close()
    return path
}

/** طاق نوک‌دار پیازی (برای کنگره‌ی بالای سرلوح). پایه از x0 تا x1 روی baseY. */
fun archPath(x0: Float, x1: Float, baseY: Float, height: Float, path: Path = Path()): Path {
    path.reset()
    val w = x1 - x0
    val cx = (x0 + x1) / 2
    val top = baseY - height
    path.moveTo(x0, baseY)
    path.cubicTo(x0 - w * 0.12f, baseY - height * 0.55f, cx - w * 0.06f, top + height * 0.22f, cx, top)
    path.cubicTo(cx + w * 0.06f, top + height * 0.22f, x1 + w * 0.12f, baseY - height * 0.55f, x1, baseY)
    path.close()
    return path
}

/** برگ بادامی (برای اسلیمی): از نقطه‌ی (x,y) به جهت [angleDeg] به طول [len]. */
fun leafPath(x: Float, y: Float, angleDeg: Float, len: Float, width: Float = 0.38f, path: Path = Path()): Path {
    path.reset()
    val a = Math.toRadians(angleDeg.toDouble())
    val ux = cos(a).toFloat()
    val uy = sin(a).toFloat()
    val nx = -uy
    val ny = ux
    val tx = x + ux * len
    val ty = y + uy * len
    val w = len * width
    path.moveTo(x, y)
    path.quadraticBezierTo(x + ux * len * 0.45f + nx * w, y + uy * len * 0.45f + ny * w, tx, ty)
    path.quadraticBezierTo(x + ux * len * 0.45f - nx * w, y + uy * len * 0.45f - ny * w, x, y)
    path.close()
    return path
}

// ---------------------------------------------------------------- گره‌چینی

/**
 * مسیر شبکه‌ی گره «ستاره و چلیپا»: ستاره‌های هشت‌پر خاتم روی شبکه‌ی مربعی با فاصله‌ی [cell]
 * که سرهایشان به هم می‌رسد (چلیپاها خودبه‌خود میان آن‌ها پیدا می‌شوند) + خاتم کوچک درونی.
 * یک حاشیه‌ی یک‌خانه‌ای اضافه دارد تا با جابه‌جایی (انیمیشن) لبه‌ها خالی نشوند.
 */
fun gerehLatticePath(size: Size, cell: Float): Path {
    val p = Path()
    val tmp = Path()
    val r = cell / 2f
    var y = -cell
    while (y <= size.height + cell) {
        var x = -cell
        while (x <= size.width + cell) {
            p.addPath(khatamPath(x, y, r, tmp))
            p.addPath(khatamPath(x, y, r * 0.42f, tmp))
            x += cell
        }
        y += cell
    }
    return p
}

/** شبکه‌ی گره را با جابه‌جایی قطری [phase] (۰..۱ = یک خانه) می‌کشد؛ حلقه‌ی بی‌درز برای انیمیشن. */
fun DrawScope.drawGerehLattice(lattice: Path, cell: Float, phase: Float, color: Color, stroke: Float) {
    val d = phase * cell
    translate(d, d * 0.5f) {
        drawPath(lattice, color, style = Stroke(stroke, join = StrokeJoin.Miter))
    }
}

// ---------------------------------------------------------------- اسلیمی

/**
 * یک اسلیمی ساقه‌ای (دو شاخه‌ی بالا و پایین که در یک پیچ به هم می‌رسند) در جعبه‌ی [box].
 * [mirror] = برای سمت مقابل قرینه می‌شود. ساقه طلایی، برگ‌ها طلایی پر، غنچه‌ها شنگرفی/فیروزه‌ای.
 */
fun DrawScope.drawEslimi(box: Rect, mirror: Boolean, c: TafsirColors, onDark: Boolean) {
    val w = box.width
    val h = box.height
    fun px(fx: Float) = if (mirror) box.right - fx * w else box.left + fx * w
    fun py(fy: Float) = box.top + fy * h
    val stemColor = if (onDark) c.goldBright else c.gold
    val stroke = (h * 0.035f).coerceIn(1f, 3.2f)
    val stem = Path()
    for (sgn in intArrayOf(-1, 1)) {
        fun y(f: Float) = py(0.5f + sgn * (f - 0.5f))
        stem.reset()
        stem.moveTo(px(0.02f), y(0.5f))
        stem.cubicTo(px(0.12f), y(0.18f), px(0.32f), y(0.06f), px(0.48f), y(0.2f))
        stem.cubicTo(px(0.64f), y(0.34f), px(0.66f), y(0.5f), px(0.8f), y(0.42f))
        // پیچ (حلزونی کوتاه) در انتهای شاخه
        stem.cubicTo(px(0.92f), y(0.35f), px(0.95f), y(0.22f), px(0.85f), y(0.2f))
        stem.cubicTo(px(0.78f), y(0.19f), px(0.76f), y(0.28f), px(0.82f), y(0.3f))
        drawPath(stem, stemColor, style = Stroke(stroke, cap = StrokeCap.Round, join = StrokeJoin.Round))
        val dir = if (mirror) -1f else 1f
        val leaf = Path()
        // برگ‌ها: بیرون از ساقه
        drawPath(leafPath(px(0.48f), y(0.2f), if (mirror) 180f - (-sgn * 70f) else -sgn * 70f, h * 0.2f, path = leaf), stemColor)
        drawPath(leafPath(px(0.3f), y(0.1f), if (mirror) 180f - (-sgn * 150f) else -sgn * 150f, h * 0.16f, path = leaf), stemColor.copy(alpha = 0.85f))
        drawPath(leafPath(px(0.64f), y(0.38f), if (mirror) 180f - (sgn * 35f) else sgn * 35f, h * 0.15f, path = leaf), stemColor.copy(alpha = 0.85f))
        // غنچه‌ها
        drawCircle(c.vermilion.copy(alpha = if (onDark) 0.95f else 0.9f), radius = h * 0.035f, center = Offset(px(0.83f), y(0.26f)))
        drawCircle(if (onDark) c.goldBright else c.turquoise, radius = h * 0.025f, center = Offset(px(0.16f) + dir * 0f, y(0.3f)))
    }
    // گل میانی کوچک در محل اتصال دو شاخه
    val cx = px(0.04f)
    val cy = py(0.5f)
    drawPath(scallopPath(cx, cy, h * 0.07f, 8, 0.2f), stemColor)
    drawCircle(c.vermilion, radius = h * 0.03f, center = Offset(cx, cy))
}

// ---------------------------------------------------------------- شمسه

/**
 * شمسه‌ی طلایی (نشانگر شماره‌ی آیه و نشان‌ها): لبه‌ی گلبرگی طلایی با گرادیان، حلقه‌ی لاجوردی،
 * و مرکز کاغذی برای خوانایی رقم. [accent] (مثلاً شنگرفی) برای آیه‌های دارای روایت: حلقه‌ی درونی و
 * نقطه‌ی کوچک بالای شمسه.
 */
fun DrawScope.drawShamseh(center: Offset, r: Float, c: TafsirColors, accent: Color?, petals: Int = 12) {
    val gold = Brush.radialGradient(
        listOf(c.goldBright, c.gold, c.gold.copy(alpha = 0.92f)),
        center = Offset(center.x - r * 0.25f, center.y - r * 0.3f),
        radius = r * 1.5f,
    )
    val outer = scallopPath(center.x, center.y, r * 0.84f, petals, 0.09f)
    drawPath(outer, gold)
    drawPath(outer, c.goldText.copy(alpha = if (c.isDark) 0.5f else 0.55f), style = Stroke((r * 0.06f).coerceAtLeast(0.8f)))
    drawCircle(c.lapis, radius = r * 0.7f, center = center)
    drawCircle(c.paperRaised, radius = r * 0.6f, center = center)
    if (accent != null) {
        drawCircle(accent, radius = r * 0.6f, center = center, style = Stroke((r * 0.07f).coerceAtLeast(0.8f)))
        drawCircle(accent, radius = r * 0.11f, center = Offset(center.x, center.y - r * 1.02f))
    }
}

// ---------------------------------------------------------------- سرلوح

/**
 * سرلوح کامل: ردیف کنگره‌ی طلایی و یک تاج میانی (طاق لاجوردی) بالای یک لوح لاجوردی با
 * گرادیان، شبکه‌ی گره کم‌رنگ، جدول دوخطی طلایی و خط مویی شنگرفی، دو اسلیمی و کتیبه‌ی وسط
 * با دو شمسه‌ی کوچک در دو سر. خروجی: مستطیل کتیبه (برای جای‌گذاری نام سوره).
 */
fun DrawScope.drawSarlowh(
    c: TafsirColors,
    crestHeight: Float,
    cartoucheWidthFraction: Float = 0.6f,
    cartoucheHeightFraction: Float = 0.54f,
    lattice: Path? = null,
    latticeCell: Float = 0f,
    latticePhase: Float = 0f,
): Rect {
    val w = size.width
    val gold = c.gold
    val hair = 1.dp.toPx()
    val panel = Rect(0f, crestHeight, w, size.height)
    // ── کنگره‌ها و تاج ──
    val n = ((w / (crestHeight * 1.1f)).toInt() / 2) * 2 + 1
    val step = w / n
    val arch = Path()
    for (i in 0 until n) {
        val x0 = i * step + step * 0.2f
        val x1 = (i + 1) * step - step * 0.2f
        val mid = i == n / 2
        if (mid) continue
        drawPath(archPath(x0, x1, crestHeight + hair, crestHeight * 0.48f, arch), gold.copy(alpha = 0.95f))
        drawCircle(c.lapis, radius = step * 0.06f, center = Offset((x0 + x1) / 2, crestHeight * 0.74f))
    }
    val domeW = step * 2.2f
    val cx = w / 2
    drawPath(archPath(cx - domeW / 2, cx + domeW / 2, crestHeight + hair * 2, crestHeight * 0.98f, arch), c.lapis)
    drawPath(arch, gold, style = Stroke(hair * 1.4f))
    drawCircle(gold, radius = crestHeight * 0.16f, center = Offset(cx, crestHeight * 0.58f))
    drawCircle(c.vermilion, radius = crestHeight * 0.07f, center = Offset(cx, crestHeight * 0.58f))

    // ── لوح ──
    val rr = RoundRect(panel, CornerRadius(hair * 3))
    val panelPath = Path().apply { addRoundRect(rr) }
    drawPath(
        panelPath,
        Brush.linearGradient(
            listOf(c.lapisDeep, c.lapis, c.lapisDeep),
            start = Offset(panel.left, panel.top),
            end = Offset(panel.right, panel.bottom),
        ),
    )
    if (lattice != null && latticeCell > 0f) {
        clipPath(panelPath) {
            drawGerehLattice(lattice, latticeCell, latticePhase, c.goldBright.copy(alpha = 0.13f), hair * 0.8f)
        }
    }
    // جدول: طلایی پهن، فاصله، طلایی مویی، شنگرفی مویی
    drawRoundRect(gold, panel.topLeft, panel.size, CornerRadius(hair * 3), style = Stroke(hair * 2.2f))
    val in1 = hair * 4.5f
    drawRect(gold.copy(alpha = 0.9f), Offset(panel.left + in1, panel.top + in1), Size(panel.width - 2 * in1, panel.height - 2 * in1), style = Stroke(hair))
    val in2 = in1 + hair * 2.2f
    drawRect(c.vermilion.copy(alpha = 0.85f), Offset(panel.left + in2, panel.top + in2), Size(panel.width - 2 * in2, panel.height - 2 * in2), style = Stroke(hair * 0.8f))

    // ── کتیبه ──
    val cw = w * cartoucheWidthFraction
    val ch = panel.height * cartoucheHeightFraction
    val cRect = Rect(cx - cw / 2, panel.center.y - ch / 2, cx + cw / 2, panel.center.y + ch / 2)
    val cart = cartouchePath(cRect)
    drawPath(cart, c.cartouche)
    drawPath(cart, gold, style = Stroke(hair * 2f))
    val inner = cartouchePath(Rect(cRect.left + hair * 5, cRect.top + hair * 3.5f, cRect.right - hair * 5, cRect.bottom - hair * 3.5f))
    drawPath(inner, c.vermilion.copy(alpha = 0.7f), style = Stroke(hair * 0.8f))
    // شمسه‌های دو سر کتیبه
    val sr = ch * 0.24f
    drawShamseh(Offset(cRect.left - sr * 0.2f, cRect.center.y), sr, c, null, petals = 10)
    drawShamseh(Offset(cRect.right + sr * 0.2f, cRect.center.y), sr, c, null, petals = 10)

    // ── اسلیمی‌ها دو طرف ──
    val margin = in2 + hair * 4
    val ew = (cRect.left - sr * 1.4f) - (panel.left + margin)
    if (ew > hair * 20) {
        val eh = panel.height - 2 * margin
        drawEslimi(Rect(panel.left + margin, panel.top + margin, panel.left + margin + ew, panel.top + margin + eh), mirror = false, c = c, onDark = true)
        drawEslimi(Rect(panel.right - margin - ew, panel.top + margin, panel.right - margin, panel.top + margin + eh), mirror = true, c = c, onDark = true)
    }
    return cRect
}

// ---------------------------------------------------------------- جدول صفحه

/**
 * کادر ظریف صفحه‌ی خواندن (جدول): طلایی، لاجوردی مویی و طلایی مویی، با شمسه‌ی کوچک در گوشه‌ها.
 * فقط کشیده می‌شود (لمس را نمی‌گیرد).
 */
@Composable
fun PageBorder(modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    Canvas(modifier) {
        val hair = 1.dp.toPx()
        val o = hair * 1.5f
        val w = size.width
        val h = size.height
        drawRect(c.gold.copy(alpha = 0.85f), Offset(o, o), Size(w - 2 * o, h - 2 * o), style = Stroke(hair * 1.6f))
        val i1 = o + hair * 3.2f
        drawRect(c.lapis.copy(alpha = if (c.isDark) 0.9f else 0.55f), Offset(i1, i1), Size(w - 2 * i1, h - 2 * i1), style = Stroke(hair * 0.8f))
        val i2 = i1 + hair * 2.4f
        drawRect(c.gold.copy(alpha = 0.6f), Offset(i2, i2), Size(w - 2 * i2, h - 2 * i2), style = Stroke(hair * 0.6f))
        val r = hair * 6.5f
        for (p in listOf(Offset(i1, i1), Offset(w - i1, i1), Offset(i1, h - i1), Offset(w - i1, h - i1))) {
            drawCircle(c.paper, radius = r * 1.05f, center = p)
            drawShamseh(p, r, c, null, petals = 8)
        }
    }
}

/** جداکننده‌ی تذهیبی: خط طلایی که از دو طرف محو می‌شود با یک شمسه‌ی کوچک در وسط. */
@Composable
fun GoldRule(modifier: Modifier = Modifier, height: Dp = 18.dp) {
    val c = TafsirTheme.colors
    Canvas(modifier.fillMaxWidth().height(height)) {
        val cy = size.height / 2
        val cx = size.width / 2
        val r = size.height * 0.42f
        val gap = r * 1.6f
        val s = 1.dp.toPx()
        drawLine(Brush.horizontalGradient(listOf(Color.Transparent, c.gold), 0f, cx - gap), Offset(0f, cy), Offset(cx - gap, cy), s)
        drawLine(Brush.horizontalGradient(listOf(c.gold, Color.Transparent), cx + gap, size.width), Offset(cx + gap, cy), Offset(size.width, cy), s)
        drawShamseh(Offset(cx, cy), r, c, null, petals = 8)
    }
}

// ---------------------------------------------------------------- آیکون‌های نوار پایین

/** آیکون‌های برداری نوار پایین (بدون کتابخانه‌ی آیکون). */
enum class BarIcon { Index, Bookmark, Settings, Sources, Search }

fun DrawScope.drawBarIcon(icon: BarIcon, color: Color) {
    val w = size.width
    val h = size.height
    val s = (min(w, h) * 0.085f).coerceAtLeast(1.2f)
    val st = Stroke(s, cap = StrokeCap.Round, join = StrokeJoin.Round)
    when (icon) {
        BarIcon.Index -> {
            // سه سطر فهرست با شمسه‌ی کوچک (نقطه) در سر هر سطر (RTL: نقطه سمت راست)
            for (i in 0..2) {
                val y = h * (0.26f + i * 0.24f)
                drawCircle(color, radius = s * 0.95f, center = Offset(w * 0.82f, y))
                drawLine(color, Offset(w * 0.14f, y), Offset(w * 0.64f, y), s, cap = StrokeCap.Round)
            }
        }
        BarIcon.Bookmark -> {
            val p = Path().apply {
                moveTo(w * 0.26f, h * 0.12f)
                lineTo(w * 0.74f, h * 0.12f)
                lineTo(w * 0.74f, h * 0.88f)
                lineTo(w * 0.5f, h * 0.68f)
                lineTo(w * 0.26f, h * 0.88f)
                close()
            }
            drawPath(p, color, style = st)
            drawPath(khatamPath(w * 0.5f, h * 0.38f, w * 0.11f), color, style = Fill)
        }
        BarIcon.Settings -> {
            drawPath(khatamPath(w / 2, h / 2, min(w, h) * 0.4f), color, style = st)
            drawCircle(color, radius = min(w, h) * 0.13f, center = Offset(w / 2, h / 2), style = st)
        }
        BarIcon.Search -> {
            // ذره‌بین تخت
            drawCircle(color, radius = min(w, h) * 0.26f, center = Offset(w * 0.44f, h * 0.44f), style = st)
            drawLine(color, Offset(w * 0.63f, h * 0.63f), Offset(w * 0.84f, h * 0.84f), s * 1.2f, cap = StrokeCap.Round)
        }
        BarIcon.Sources -> {
            // کتاب باز
            val p = Path().apply {
                moveTo(w * 0.5f, h * 0.28f)
                cubicTo(w * 0.38f, h * 0.18f, w * 0.22f, h * 0.18f, w * 0.1f, h * 0.24f)
                lineTo(w * 0.1f, h * 0.8f)
                cubicTo(w * 0.22f, h * 0.74f, w * 0.38f, h * 0.74f, w * 0.5f, h * 0.84f)
                cubicTo(w * 0.62f, h * 0.74f, w * 0.78f, h * 0.74f, w * 0.9f, h * 0.8f)
                lineTo(w * 0.9f, h * 0.24f)
                cubicTo(w * 0.78f, h * 0.18f, w * 0.62f, h * 0.18f, w * 0.5f, h * 0.28f)
                close()
            }
            drawPath(p, color, style = st)
            drawLine(color, Offset(w * 0.5f, h * 0.28f), Offset(w * 0.5f, h * 0.84f), s)
        }
    }
}
