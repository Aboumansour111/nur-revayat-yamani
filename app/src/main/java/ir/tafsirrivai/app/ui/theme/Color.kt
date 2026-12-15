package ir.tafsirrivai.app.ui.theme

import androidx.compose.runtime.Immutable
import androidx.compose.ui.graphics.Color

/**
 * رنگ‌های «نئوپرشین مدرن فلت» (قانون طراحی از ۲۰۲۶-۱۲-۱۴، جایگزین تذهیب):
 * بلوک‌های تخت فیروزه‌ای، لاجوردی و شنگرفی ملایم (کاشی اصفهان) روی کرم پاستلی؛ صفحه‌ی خواندن آرام.
 * نام‌های قدیمی (gold، goldBright، goldText…) برای سازگاری مانده‌اند ولی مقدارشان حالا تخت است:
 * gold = فیروزه‌ای تزئینی، goldBright = کرم روی لاجوردی، goldText = فیروزه‌ای تیره‌ی متن (≥ ۴٫۵:۱).
 *
 * (توضیح قدیمی، فقط برای سابقه:) «تذهیب + اپ لوکس مدرن»:
 * کاغذ عاجی گرم، جوهر لاجوردی‌ـمشکی، تذهیب طلایی، لاجوردی و شنگرفی، و فیروزه‌ای برای گرادیان‌ها.
 * طلایی فقط برای تزئین (خط، شمسه، گره) و متن‌های کوچک روی زمینه‌ی لاجوردی؛ متن روی کاغذ با
 * [goldText] (تیره‌تر) تا کنتراست ≥ ۴٫۵:۱ بماند. حالت شب: لاجوردی شب با طلایی.
 */
@Immutable
data class TafsirColors(
    val paper: Color,        // پس‌زمینه اصلی (کاغذ عاجی / لاجوردی شب)
    val paperRaised: Color,  // کارت‌ها و برگه‌ی پایین
    val paperSunken: Color,  // زمینه‌ی چیپ و بخش‌های فرورفته
    val ink: Color,          // متن اصلی (آیه، متن حدیث)
    val inkSoft: Color,      // سلسله سند، توضیحات
    val inkFaint: Color,     // شماره‌ها و برچسب‌های کم‌اهمیت (کنتراست ≥ ۴٫۵)
    val rule: Color,         // خط‌های نازک
    val vermilion: Color,    // شنگرفی: سرفصل، حاشیه کارت روایت، نشانگر روایت
    val vermilionWash: Color,// شنگرفی بسیار کم‌رنگ برای حالت انتخاب/فشردن
    val isDark: Boolean,
    // ── تذهیب و گرادیان‌ها ──
    val gold: Color = Color(0xFFC29A45),        // طلای تزئین (خط، شمسه، گره)
    val goldBright: Color = Color(0xFFE6C877),  // طلای روشن روی لاجوردی
    val goldText: Color = Color(0xFF7C5A17),    // متن طلایی روی کاغذ
    val lapis: Color = Color(0xFF1E3A7A),       // لاجوردی
    val lapisDeep: Color = Color(0xFF0E1A3E),   // لاجوردی شب (آغاز گرادیان)
    val turquoise: Color = Color(0xFF16707A),   // فیروزه‌ای (پایان گرادیان)
    val onLapis: Color = Color(0xFFF3E6C4),     // متن کرم روی لاجوردی
    val cartouche: Color = Color(0xFFFBF5E6),   // زمینه‌ی کتیبه‌ی نام سوره
    val cartoucheInk: Color = Color(0xFF12245A),// نام سوره داخل کتیبه
    val bronze: Color = Color(0xFF8A5716),      // پایان گرادیان شنگرفی→طلایی کارت «ادامهٔ خواندن»
    val shadow: Color = Color(0xFF3A2A10),      // رنگ سایه‌ی نرم کارت‌ها
    // ── کاشی‌های تخت نئوپرشین (زمینه / ستاره‌ی تیره‌تر زیر رقم / رقم) ──
    val tileLapis: Color = Color(0xFF3346B8),
    val tileLapisDeep: Color = Color(0xFF26339A),
    val tileVermilion: Color = Color(0xFFF08A72),
    val tileVermilionDeep: Color = Color(0xFFB83B26),
    val tileTurquoise: Color = Color(0xFF3CC6C0),
    val tileTurquoiseDeep: Color = Color(0xFF0B7373),
    val tileCream: Color = Color(0xFFFFF1D6),
    val onTile: Color = Color(0xFFFFFFFF),
    /** زمینه‌ی بسیار کم‌رنگ آیه‌ی در حال پخش (متن روی آن همان کنتراست کاغذ را دارد). */
    val playingWash: Color = Color(0x24B0904F),
)

val LightTafsirColors = TafsirColors(
    // کاشی مسجد (۲۰۲۶-۱۲-۱۵): کاغذ گرم، جوهر تقریباً سیاه؛ لاجوردی، فیروزه‌ای و طلای زعفرانی برای کاشی و تذهیب.
    paper = Color(0xFFF7F0E1),
    paperRaised = Color(0xFFFCF8EE),
    paperSunken = Color(0xFFEFE5D0),
    ink = Color(0xFF1E1B17),
    inkSoft = Color(0xFF4A443B),
    inkFaint = Color(0xFF655E53),
    rule = Color(0xFFDDCDAE),
    vermilion = Color(0xFFA33A22),
    vermilionWash = Color(0x1FA33A22),
    isDark = false,
    gold = Color(0xFFC9972E),
    goldBright = Color(0xFFF4DE9C),
    goldText = Color(0xFF7A5714),
    lapis = Color(0xFF1D3C8A),
    lapisDeep = Color(0xFF132A66),
    turquoise = Color(0xFF1E8F8A),
    onLapis = Color(0xFFF8EED6),
    cartouche = Color(0xFFFCF6E6),
    cartoucheInk = Color(0xFF1A3478),
    bronze = Color(0xFF8A5716),
    shadow = Color(0xFF3A3020),
    tileLapis = Color(0xFF1F429A),
    tileLapisDeep = Color(0xFF15306F),
    tileVermilion = Color(0xFFD9785B),
    tileVermilionDeep = Color(0xFF9A3A24),
    tileTurquoise = Color(0xFF2EB2AA),
    tileTurquoiseDeep = Color(0xFF0E6F6B),
    tileCream = Color(0xFFFFF5DD),
    onTile = Color(0xFFFFFFFF),
    playingWash = Color(0x2E2EB2AA),
)

/** شب: کاغذ تیره‌ی خنثی، جوهر کرم؛ کاشی‌ها کمی تیره‌تر ولی هنوز رنگی. همه‌ی متن‌ها ≥ ۴٫۵:۱. */
val DarkTafsirColors = TafsirColors(
    paper = Color(0xFF13161C),
    paperRaised = Color(0xFF1B1F27),
    paperSunken = Color(0xFF232832),
    ink = Color(0xFFECE5D5),
    inkSoft = Color(0xFFC6BEAE),
    inkFaint = Color(0xFFA19A8C),
    rule = Color(0xFF343A45),
    vermilion = Color(0xFFE79A82),
    vermilionWash = Color(0x2EE79A82),
    isDark = true,
    gold = Color(0xFFC6A052),
    goldBright = Color(0xFFF1DDA6),
    goldText = Color(0xFFD9BF84),
    lapis = Color(0xFF1C3470),
    lapisDeep = Color(0xFF12234D),
    turquoise = Color(0xFF3AA59F),
    onLapis = Color(0xFFF1E6C8),
    cartouche = Color(0xFF181D29),
    cartoucheInk = Color(0xFFF1E2B8),
    bronze = Color(0xFF8A3A2C),
    shadow = Color(0xFF000000),
    tileLapis = Color(0xFF213B80),
    tileLapisDeep = Color(0xFF172B60),
    tileVermilion = Color(0xFFB0644C),
    tileVermilionDeep = Color(0xFF8A3B28),
    tileTurquoise = Color(0xFF2A9690),
    tileTurquoiseDeep = Color(0xFF136763),
    tileCream = Color(0xFFE6D9BA),
    onTile = Color(0xFFFFFBF2),
    playingWash = Color(0x332A9690),
)
