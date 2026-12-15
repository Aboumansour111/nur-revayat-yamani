package ir.tafsirrivai.app.ui.screens

import androidx.compose.ui.draw.drawBehind
import ir.tafsirrivai.app.ui.components.FlatRule
import ir.tafsirrivai.app.ui.components.drawGirihTiles
import ir.tafsirrivai.app.ui.components.drawCalmFrame
import ir.tafsirrivai.app.ui.components.drawIlluminatedPanel
import ir.tafsirrivai.app.ui.components.TileTrim
import ir.tafsirrivai.app.ui.components.flatBackground
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ir.tafsirrivai.app.ui.components.BarIcon
import ir.tafsirrivai.app.ui.components.GoldRule
import ir.tafsirrivai.app.ui.components.Hairline
import ir.tafsirrivai.app.ui.components.drawBarIcon
import ir.tafsirrivai.app.ui.components.drawSarlowh
import ir.tafsirrivai.app.ui.components.gerehLatticePath
import ir.tafsirrivai.app.ui.components.paperBackground
import ir.tafsirrivai.app.ui.theme.TafsirTheme

/** زبانه‌های نوار پایین. */
val HomeTabs = listOf(
    "فهرست" to BarIcon.Index,
    "نشانک" to BarIcon.Bookmark,
    "تنظیمات" to BarIcon.Settings,
    "منابع" to BarIcon.Sources,
    "جستجو" to BarIcon.Search,
)

/** فاصله‌ای که محتوای زیر نوار پایین شناور باید خالی بگذارد. */
@Composable
fun bottomBarSpace(): Dp = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding() + 67.dp

/**
 * نوار پایین: سطر کاغذی تمام‌عرض با خط مویی بالا (بدون سایه و قرص شناور)؛ زبانه‌ی فعال با رنگ جوهر
 * لاجوردی و خط کوتاه زیر آیکون. آیکون‌ها برداری (Canvas).
 */
@Composable
fun HomeBottomBar(selected: Int, onSelect: (Int) -> Unit, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    val nav = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    val active = if (c.isDark) c.goldText else c.lapis
    Column(modifier.fillMaxWidth().background(c.paperRaised)) {
        TileTrim(height = 5.dp)
        Row(
            Modifier
                .fillMaxWidth()
                .padding(bottom = nav)
                .height(62.dp)
                .selectableGroup()
                .padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            HomeTabs.forEachIndexed { i, (label, icon) ->
                val sel = i == selected
                val tint by animateColorAsState(if (sel) active else c.inkFaint, tween(200), label = "tab")
                val mark by animateColorAsState(if (sel) active else Color.Transparent, tween(200), label = "mark")
                Column(
                    Modifier
                        .weight(1f)
                        .fillMaxHeight()
                        .selectable(
                            selected = sel,
                            role = Role.Tab,
                            interactionSource = remember { MutableInteractionSource() },
                            indication = ripple(color = c.inkFaint),
                            onClick = { onSelect(i) },
                        ),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Canvas(Modifier.size(20.dp)) { drawBarIcon(icon, tint) }
                    Text(
                        label,
                        style = TafsirTheme.type.sectionLabel.copy(fontSize = 11.sp, lineHeight = 16.sp),
                        color = tint,
                        maxLines = 1,
                        modifier = Modifier.padding(top = 2.dp),
                    )
                    Canvas(Modifier.padding(top = 3.dp).size(width = 22.dp, height = 5.dp)) {
                        val y = size.height / 2
                        drawLine(mark, Offset(0f, y), Offset(size.width, y), 1.5.dp.toPx())
                        val d = size.height / 2
                        val p = androidx.compose.ui.graphics.Path().apply {
                            moveTo(size.width / 2, y - d); lineTo(size.width / 2 + d * 1.3f, y); lineTo(size.width / 2, y + d); lineTo(size.width / 2 - d * 1.3f, y); close()
                        }
                        drawPath(p, if (mark.alpha > 0f) c.gold.copy(alpha = mark.alpha) else mark)
                    }
                }
            }
        }
    }
}

/**
 * صفحه‌ی موقت زبانه‌های نشانک، تنظیمات و منابع (پیاده‌سازی کامل در مرحله ۵).
 * سرلوح کوچک با نام زبانه و یک توضیح کوتاه و صادقانه.
 */
@Composable
fun PlaceholderTab(tab: Int, bottomPadding: Dp) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    val insets = WindowInsets.safeDrawing.asPaddingValues()
    val title = HomeTabs.getOrNull(tab)?.first ?: ""
    val note = when (tab) {
        1 -> "نشانه‌گذاری آیه‌ها در مرحله‌ی بعد افزوده می‌شود."
        2 -> "تنظیمات (حالت شب، اندازه‌ی قلم) در مرحله‌ی بعد افزوده می‌شود. فعلاً حالت شب از تنظیم گوشی پیروی می‌کند."
        else -> "صفحه‌ی کامل منابع و مجوزها در مرحله‌ی بعد افزوده می‌شود: متن قرآن از Tanzil.net، تفاسیر از altafsir.com (مؤسسه آل‌البیت) و ThaqalaynTafsirData، فضایل سوره از چاپ مؤسسة البعثة البرهان، و فونت‌ها با مجوز SIL OFL."
    }
    Column(
        Modifier
            .fillMaxSize()
            .flatBackground()
            .padding(top = insets.calculateTopPadding() + 24.dp, start = 20.dp, end = 20.dp, bottom = bottomPadding),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        TabHeader(title)
        Text(
            note,
            style = MaterialTheme.typography.bodyMedium,
            color = c.inkSoft,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(top = 22.dp, start = 8.dp, end = 8.dp),
        )
        FlatRule(Modifier.padding(top = 20.dp, start = 40.dp, end = 40.dp))
    }
}

/** سرصفحه‌ی زبانه‌ها: عنوان با قلم نسخ داخل قاب مویی آرام (همان قاب سرلوح سوره‌ها). */
@Composable
fun TabHeader(title: String, modifier: Modifier = Modifier) {
    val c = TafsirTheme.colors
    val t = TafsirTheme.type
    Box(
        modifier
            .fillMaxWidth()
            .height(96.dp)
            .drawBehind { drawIlluminatedPanel(c, cartoucheWidth = 0.6f, cartoucheHeight = 0.54f) },
        contentAlignment = Alignment.Center,
    ) {
        Text(title, style = t.barTitle.copy(fontSize = 22.sp, lineHeight = 34.sp), color = c.cartoucheInk, maxLines = 1)
    }
}
