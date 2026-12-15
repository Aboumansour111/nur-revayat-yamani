package ir.tafsirrivai.app.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import ir.tafsirrivai.app.ui.theme.TafsirColors
import ir.tafsirrivai.app.ui.theme.TafsirTheme
import kotlin.math.ceil
import kotlin.math.min

/*
 * کاشی مسجد (۲۰۲۶-۱۲-۱۵): نقش «ستاره و چلیپا» (خاتم هشت‌پر) به شیوه‌ی کاشی‌کاری مسجدهای ایران
 * با لاجوردی، فیروزه‌ای، سفیدِ شیری و خط طلایی؛ حاشیه‌ی کاشی (نوار باریک فیروزه‌ای با لوزی) و
 * لبه‌ی کنگره‌ای آویز. همه با Canvas و Path، بدون هیچ تصویر بیت‌مپی.
 */

/**
 * شبکه‌ی ستاره و چلیپا: ستاره‌های هشت‌پر خاتم در خانه‌های مربعی [cell] که سرهایشان به هم می‌رسد؛
 * چلیپاها (زمینه‌ی لاجوردی) میانشان پیدا می‌شوند. ستاره‌ها یک‌درمیان فیروزه‌ای و شیری‌اند.
 */
fun DrawScope.drawKhatamTiles(c: TafsirColors, area: Rect, cell: Float) {
    val line = (cell * 0.035f).coerceIn(0.8.dp.toPx(), 1.6.dp.toPx())
    val cols = ceil(area.width / cell).toInt() + 2
    val rows = ceil(area.height / cell).toInt().coerceAtLeast(1)
    val mid = cols / 2
    val p = Path()
    val q = Path()
    clipRect(area.left, area.top, area.right, area.bottom) {
        drawRect(c.tileLapis, area.topLeft, area.size)
        for (row in 0 until rows) for (col in 0 until cols) {
            val cx = area.center.x + (col - mid) * cell
            val cy = area.top + cell / 2 + row * cell
            val r = cell / 2
            val alt = Math.floorMod(col - mid + row, 2) == 0
            khatamPath(cx, cy, r, p)
            if (alt) {
                drawPath(p, c.tileTurquoise)
                drawPath(khatamPath(cx, cy, r * 0.52f, q), c.tileCream)
                drawPath(starPath(cx, cy, r * 0.3f, r * 0.15f, 8, q), c.gold)
            } else {
                drawPath(p, c.tileCream)
                drawPath(starPath(cx, cy, r * 0.56f, r * 0.3f, 8, q), c.tileLapis)
                drawCircle(c.tileTurquoise, radius = r * 0.13f, center = Offset(cx, cy))
            }
            drawPath(p, c.gold, style = Stroke(line))
            // مرکز چلیپا (گوشه‌ی خانه): لوزی کوچک فیروزه‌ای
            val dx = cx + cell / 2
            val dy = cy + cell / 2
            val d = cell * 0.1f
            q.reset(); q.moveTo(dx, dy - d); q.lineTo(dx + d, dy); q.lineTo(dx, dy + d); q.lineTo(dx - d, dy); q.close()
            drawPath(q, c.tileTurquoise)
        }
    }
}

/** حاشیه‌ی کاشی: نوار باریک فیروزه‌ای تیره با خط طلایی دو لبه و ردیف لوزی شیری و نقطه‌ی طلایی. */
fun DrawScope.drawTileBorder(c: TafsirColors, area: Rect) {
    val h = area.height
    if (h <= 0f) return
    val line = (h * 0.09f).coerceIn(0.6.dp.toPx(), 1.2.dp.toPx())
    clipRect(area.left, area.top, area.right, area.bottom) {
        drawRect(c.tileTurquoiseDeep, area.topLeft, area.size)
        drawLine(c.gold, Offset(area.left, area.top + line / 2), Offset(area.right, area.top + line / 2), line)
        drawLine(c.gold, Offset(area.left, area.bottom - line / 2), Offset(area.right, area.bottom - line / 2), line)
        val step = h * 1.5f
        val n = ceil(area.width / step).toInt() + 2
        val cy = area.center.y
        val d = h * 0.3f
        val p = Path()
        for (i in -n / 2..n / 2) {
            val x = area.center.x + i * step
            p.reset(); p.moveTo(x, cy - d); p.lineTo(x + d * 1.25f, cy); p.lineTo(x, cy + d); p.lineTo(x - d * 1.25f, cy); p.close()
            drawPath(p, c.tileCream)
            drawCircle(c.gold, radius = h * 0.09f, center = Offset(x + step / 2, cy))
        }
    }
}

/**
 * لبه‌ی کنگره‌ای آویز زیر نوار کاشی (مثل لبه‌ی کتیبه‌ی سردر): ردیف قوس‌های نوک‌دار رو به پایین
 * به رنگ [fill] با خط طلایی و نقطه‌ی شیری.
 */
fun DrawScope.drawPendantFringe(c: TafsirColors, area: Rect, fill: Color) {
    val h = area.height
    if (h <= 0f) return
    val w = h * 1.7f
    val n = ceil(area.width / w).toInt() + 2
    val p = Path()
    val line = 1.dp.toPx()
    clipRect(area.left, area.top, area.right, area.bottom) {
        for (i in -n / 2..n / 2) {
            val cx = area.center.x + i * w
            val x0 = cx - w / 2
            val x1 = cx + w / 2
            val top = area.top
            val bottom = area.bottom - line
            p.reset()
            p.moveTo(x0, top)
            p.cubicTo(x0 + w * 0.02f, top + h * 0.55f, cx - w * 0.16f, bottom - h * 0.2f, cx, bottom)
            p.cubicTo(cx + w * 0.16f, bottom - h * 0.2f, x1 - w * 0.02f, top + h * 0.55f, x1, top)
            p.close()
            drawPath(p, fill)
            drawPath(p, c.gold, style = Stroke(line))
            drawCircle(c.tileCream, radius = h * 0.1f, center = Offset(cx, top + h * 0.38f))
        }
        drawRect(fill, Offset(area.left, area.top), androidx.compose.ui.geometry.Size(area.width, line))
    }
}

/** نوار کاشی کامل: حاشیه + [rows] ردیف ستاره و چلیپا + حاشیه. ارتفاع: ۲×[border] + rows×[cell]. */
fun DrawScope.drawMosqueBand(c: TafsirColors, area: Rect, cell: Float, border: Float) {
    drawTileBorder(c, Rect(area.left, area.top, area.right, area.top + border))
    drawKhatamTiles(c, Rect(area.left, area.top + border, area.right, area.bottom - border), cell)
    drawTileBorder(c, Rect(area.left, area.bottom - border, area.right, area.bottom))
}

/** نوار باریک حاشیه‌ی کاشی به‌صورت یک ویجت (برای زیر نوارها). */
@Composable
fun TileTrim(modifier: Modifier = Modifier, height: Dp = 7.dp) {
    val c = TafsirTheme.colors
    Canvas(modifier.fillMaxWidth().height(height)) { drawTileBorder(c, Rect(0f, 0f, size.width, size.height)) }
}

/**
 * سرلوح مذهّب با کاشی: قاب طلایی، زمینه‌ی ستاره و چلیپا میان دو حاشیه‌ی کاشی، و در وسط کتیبه‌ی
 * ترنجی‌سر شیری (شب: تیره) با دو خط طلایی برای عنوان. متن عنوان را رویش با [TafsirColors.cartoucheInk] بنویسید.
 */
fun DrawScope.drawIlluminatedPanel(c: TafsirColors, cartoucheWidth: Float = 0.64f, cartoucheHeight: Float = 0.5f) {
    val w = size.width
    val h = size.height
    val s = 1.2.dp.toPx()
    drawRect(c.gold, Offset(s / 2, s / 2), androidx.compose.ui.geometry.Size(w - s, h - s), style = Stroke(s))
    val g = 3.dp.toPx()
    val inner = Rect(g, g, w - g, h - g)
    val b = (h * 0.075f).coerceIn(5.dp.toPx(), 8.dp.toPx())
    val tilesArea = Rect(inner.left, inner.top + b, inner.right, inner.bottom - b)
    drawMosqueBand(c, inner, cell = tilesArea.height / 2f, border = b)
    drawRect(c.gold, inner.topLeft, inner.size, style = Stroke(0.8.dp.toPx()))
    val cw = min(inner.width * cartoucheWidth, 300.dp.toPx())
    val ch = h * cartoucheHeight
    val box = Rect(w / 2 - cw / 2, h / 2 - ch / 2, w / 2 + cw / 2, h / 2 + ch / 2)
    val halo = box.inflate(5.dp.toPx())
    drawPath(cartouchePath(halo), c.tileLapisDeep)
    drawPath(cartouchePath(halo), c.gold, style = Stroke(1.dp.toPx()))
    drawPath(cartouchePath(box), c.cartouche)
    drawPath(cartouchePath(box), c.gold, style = Stroke(1.4.dp.toPx()))
    drawPath(cartouchePath(box.deflate(3.5.dp.toPx())), c.gold.copy(alpha = 0.6f), style = Stroke(0.8.dp.toPx()))
}
