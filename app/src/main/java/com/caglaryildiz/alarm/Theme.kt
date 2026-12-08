package com.caglaryildiz.alarm

import android.content.Context
import android.graphics.Typeface

/** The app's looks, picked in Tools. Astral is the original night sky; Şafak and Kutup are light. */
internal enum class ThemeId(val title: String, val descriptionRes: Int) {
    ASTRAL("Astral", R.string.theme_astral_description),
    SAFAK("Şafak", R.string.theme_safak_description),
    KUTUP("Kutup", R.string.theme_kutup_description)
}

/**
 * Every color, corner and typeface the screens use, by role. Astral's values are the app's original
 * literals, so the default look is unchanged.
 */
internal class Palette(
    val id: ThemeId,
    val light: Boolean,
    /** Activity theme (window background, system bars) and the dialog theme. */
    val style: Int,
    val dialogStyle: Int,
    val background: Int,
    val text: Int,
    val muted: Int,
    val accent: Int,
    val gold: Int,
    val goldFill: Int,
    val goldStroke: Int,
    val success: Int,
    val successFill: Int,
    val successStroke: Int,
    val info: Int,
    val infoFill: Int,
    val infoStroke: Int,
    val error: Int,
    /** A soft secondary text color, e.g. the next ring under an alarm's time. */
    val soft: Int,
    val cardFrom: Int,
    val cardTo: Int,
    val stroke: Int,
    /** Cards that call for attention (a pending wake check, a skipped alarm). */
    val warmFrom: Int,
    val warmTo: Int,
    val warmText: Int,
    val inputFrom: Int,
    val inputTo: Int,
    val hint: Int,
    val primaryFrom: Int,
    val primaryTo: Int,
    val primaryText: Int,
    val secondaryFrom: Int,
    val secondaryTo: Int,
    val secondaryText: Int,
    val destructiveFrom: Int,
    val destructiveTo: Int,
    val destructiveText: Int,
    val ripple: Int,
    val trackOn: Int,
    val trackOff: Int,
    val thumbOn: IntArray,
    val thumbOnStroke: Int,
    val thumbOff: IntArray,
    val pillText: Int,
    val pillFill: Int,
    val pillStroke: Int,
    /** A tag the user can tap, e.g. "skipped until …". */
    val actionText: Int,
    val actionFill: Int,
    val actionStroke: Int,
    val navBar: Int,
    val navSelected: Int,
    val badgeFrom: Int,
    val badgeTo: Int,
    val badgeTint: Int,
    val badgeStroke: Int,
    /** The orbit time picker. */
    val dialLine: Int,
    val dialText: Int,
    val dialTick: Int,
    val dialCenter: Int,
    val dialHand: Int,
    val dialGlow: Int,
    /** Multiplies every corner radius: Kutup is sharper. */
    val radiusScale: Float,
    /** Big times; headlines use [headline]. */
    val timeTypeface: Typeface,
    val headline: Typeface,
    /** Only Astral draws the starry sky and the planet. */
    val stars: Boolean,
    val reminderGradient: IntArray,
    val reminderText: Int,
    val reminderMuted: Int,
    val reminderDoneFill: Int,
    val reminderDoneText: Int,
    val reminderSnooze: Int
)

internal object BengTheme {
    private const val KEY = "theme"

    private val astral = Palette(
        id = ThemeId.ASTRAL, light = false,
        style = R.style.AppTheme, dialogStyle = R.style.AstralDialogTheme,
        background = 0xFF0B1021.toInt(), text = 0xFFFFFFFF.toInt(), muted = 0xFFC0C4E1.toInt(),
        accent = 0xFFC5BAFF.toInt(),
        gold = 0xFFFFD98C.toInt(), goldFill = 0x40FFD98C, goldStroke = 0x99FFD98C.toInt(),
        success = 0xFF9BE8C0.toInt(), successFill = 0x403A8A64, successStroke = 0x889BE8C0.toInt(),
        info = 0xFFB8F0EA.toInt(), infoFill = 0x403AA6A0, infoStroke = 0x883AA6A0.toInt(),
        error = 0xFFFFB4C4.toInt(), soft = 0xFFD9DCF5.toInt(),
        cardFrom = 0xDD242F58.toInt(), cardTo = 0xD137204F.toInt(), stroke = 0x748C8CD8,
        warmFrom = 0xEE6B4A2A.toInt(), warmTo = 0xEE4A2A5E.toInt(), warmText = 0xFFF1E6D6.toInt(),
        inputFrom = 0xDA11192F.toInt(), inputTo = 0xD6231C37.toInt(), hint = 0x80C0C4E1.toInt(),
        primaryFrom = 0xFF9BDFFF.toInt(), primaryTo = 0xFFC3A0FC.toInt(), primaryText = 0xFF0B1021.toInt(),
        secondaryFrom = 0xA6253152.toInt(), secondaryTo = 0xA42F2149.toInt(), secondaryText = 0xFFC5BAFF.toInt(),
        destructiveFrom = 0xE65E213E.toInt(), destructiveTo = 0xE6461B36.toInt(), destructiveText = 0xFFFFC4D1.toInt(),
        ripple = 0x35FFFFFF,
        trackOn = 0xFF6969BD.toInt(), trackOff = 0xFF494264.toInt(),
        thumbOn = intArrayOf(0xFFF4FFFF.toInt(), 0xFF91D7FF.toInt(), 0xFF7566EA.toInt()), thumbOnStroke = 0xFFC5ECFF.toInt(),
        thumbOff = intArrayOf(0xFFD3CCE9.toInt(), 0xFF74658F.toInt()),
        pillText = 0xFFE7DFFF.toInt(), pillFill = 0x604E407B, pillStroke = 0x668C8CD8,
        actionText = 0xFFC5BAFF.toInt(), actionFill = 0x30A0D8FF, actionStroke = 0x669BDFFF,
        navBar = 0xFF161B34.toInt(), navSelected = 0xFF29264C.toInt(),
        badgeFrom = 0xFF5B4BC4.toInt(), badgeTo = 0xFF2B3C86.toInt(), badgeTint = 0xFFFFFFFF.toInt(),
        badgeStroke = 0x66FFFFFF,
        dialLine = 0x70626EBC, dialText = 0xFFF2F2FF.toInt(), dialTick = 0x876CA7F1.toInt(),
        dialCenter = 0xFFD6D9FF.toInt(), dialHand = 0xB09BDFFF.toInt(), dialGlow = 0xA6B3A8FF.toInt(),
        radiusScale = 1f,
        timeTypeface = Typeface.create("sans-serif-light", Typeface.NORMAL),
        headline = Typeface.create("sans-serif-medium", Typeface.NORMAL),
        stars = true,
        reminderGradient = intArrayOf(0xFF1B1A4E.toInt(), 0xFF4A3591.toInt(), 0xFF9A5BA8.toInt(), 0xFFE7929A.toInt()),
        reminderText = 0xFFFFFFFF.toInt(), reminderMuted = 0xFFF3ECFF.toInt(),
        reminderDoneFill = 0xFFFFFFFF.toInt(), reminderDoneText = 0xFF1E1B4B.toInt(), reminderSnooze = 0xFFFFFFFF.toInt()
    )

    private val safak = Palette(
        id = ThemeId.SAFAK, light = true,
        style = R.style.AppTheme_Safak, dialogStyle = R.style.SafakDialogTheme,
        background = 0xFFFBF6F0.toInt(), text = 0xFF2A1E17.toInt(), muted = 0xFF6E5848.toInt(),
        accent = 0xFFC4501B.toInt(),
        gold = 0xFF94600F.toInt(), goldFill = 0x26B7791F, goldStroke = 0x88B7791F.toInt(),
        success = 0xFF2E6B47.toInt(), successFill = 0x222E7D4F, successStroke = 0x882E7D4F.toInt(),
        info = 0xFF1F6460.toInt(), infoFill = 0x223AA6A0, infoStroke = 0x883AA6A0.toInt(),
        error = 0xFFB3261E.toInt(), soft = 0xFF5C4636.toInt(),
        cardFrom = 0xFFFFFFFF.toInt(), cardTo = 0xFFFFFFFF.toInt(), stroke = 0xFFEADCCD.toInt(),
        warmFrom = 0xFFF6E3D2.toInt(), warmTo = 0xFFF6E3D2.toInt(), warmText = 0xFF5C3A1E.toInt(),
        inputFrom = 0xFFFBF6F0.toInt(), inputTo = 0xFFFBF6F0.toInt(), hint = 0x996E5848.toInt(),
        primaryFrom = 0xFF2A1E17.toInt(), primaryTo = 0xFF2A1E17.toInt(), primaryText = 0xFFFBF6F0.toInt(),
        secondaryFrom = 0xFFF6E3D2.toInt(), secondaryTo = 0xFFF6E3D2.toInt(), secondaryText = 0xFF2A1E17.toInt(),
        destructiveFrom = 0xFFFBE3E0.toInt(), destructiveTo = 0xFFFBE3E0.toInt(), destructiveText = 0xFFB3261E.toInt(),
        ripple = 0x22000000,
        trackOn = 0xFFD9581F.toInt(), trackOff = 0xFFE6D8CB.toInt(),
        thumbOn = intArrayOf(0xFFFFFFFF.toInt(), 0xFFFFFFFF.toInt()), thumbOnStroke = 0xFFD9581F.toInt(),
        thumbOff = intArrayOf(0xFFFFFFFF.toInt(), 0xFFFFFFFF.toInt()),
        pillText = 0xFF8A4A22.toInt(), pillFill = 0xFFF6E3D2.toInt(), pillStroke = 0xFFEADCCD.toInt(),
        actionText = 0xFF8A4A22.toInt(), actionFill = 0x26D9581F, actionStroke = 0x88D9581F.toInt(),
        navBar = 0xFFFFFFFF.toInt(), navSelected = 0xFFF6E3D2.toInt(),
        badgeFrom = 0xFFE07A45.toInt(), badgeTo = 0xFFC9466A.toInt(), badgeTint = 0xFFFFFFFF.toInt(),
        badgeStroke = 0x33FFFFFF,
        dialLine = 0xFFEADCCD.toInt(), dialText = 0xFF2A1E17.toInt(), dialTick = 0xFFC9B5A3.toInt(),
        dialCenter = 0xFF2A1E17.toInt(), dialHand = 0xFFD9581F.toInt(), dialGlow = 0x66F59A6B,
        radiusScale = 1.1f,
        timeTypeface = Typeface.create(Typeface.SERIF, Typeface.NORMAL),
        headline = Typeface.create(Typeface.SERIF, Typeface.BOLD),
        stars = false,
        reminderGradient = intArrayOf(0xFFFFD8B0.toInt(), 0xFFF59A6B.toInt(), 0xFFC9466A.toInt()),
        reminderText = 0xFF2A1012.toInt(), reminderMuted = 0xFF3E1418.toInt(),
        reminderDoneFill = 0xFF2A1012.toInt(), reminderDoneText = 0xFFFFF1E6.toInt(), reminderSnooze = 0xFF2A1012.toInt()
    )

    private val kutup = Palette(
        id = ThemeId.KUTUP, light = true,
        style = R.style.AppTheme_Kutup, dialogStyle = R.style.KutupDialogTheme,
        background = 0xFFF4F5F7.toInt(), text = 0xFF0E1116.toInt(), muted = 0xFF555C68.toInt(),
        accent = 0xFF2F5BFF.toInt(),
        gold = 0xFF8A6D00.toInt(), goldFill = 0x268A6D00, goldStroke = 0x888A6D00.toInt(),
        success = 0xFF1B6E44.toInt(), successFill = 0x221B7A4A, successStroke = 0x881B7A4A.toInt(),
        info = 0xFF145E68.toInt(), infoFill = 0x22148A96, infoStroke = 0x88148A96.toInt(),
        error = 0xFFC62828.toInt(), soft = 0xFF3A404B.toInt(),
        cardFrom = 0xFFFFFFFF.toInt(), cardTo = 0xFFFFFFFF.toInt(), stroke = 0xFFE3E5EA.toInt(),
        warmFrom = 0xFFFFF6E0.toInt(), warmTo = 0xFFFFF6E0.toInt(), warmText = 0xFF5A4500.toInt(),
        inputFrom = 0xFFF4F5F7.toInt(), inputTo = 0xFFF4F5F7.toInt(), hint = 0x99555C68.toInt(),
        primaryFrom = 0xFF2F5BFF.toInt(), primaryTo = 0xFF2F5BFF.toInt(), primaryText = 0xFFFFFFFF.toInt(),
        secondaryFrom = 0xFFE8ECFF.toInt(), secondaryTo = 0xFFE8ECFF.toInt(), secondaryText = 0xFF1E3FD0.toInt(),
        destructiveFrom = 0xFFFDE7E7.toInt(), destructiveTo = 0xFFFDE7E7.toInt(), destructiveText = 0xFFC62828.toInt(),
        ripple = 0x22000000,
        trackOn = 0xFF2F5BFF.toInt(), trackOff = 0xFFD5D8DF.toInt(),
        thumbOn = intArrayOf(0xFFFFFFFF.toInt(), 0xFFFFFFFF.toInt()), thumbOnStroke = 0xFF2F5BFF.toInt(),
        thumbOff = intArrayOf(0xFFFFFFFF.toInt(), 0xFFFFFFFF.toInt()),
        pillText = 0xFF1E3FD0.toInt(), pillFill = 0xFFE8ECFF.toInt(), pillStroke = 0xFFC9D3FF.toInt(),
        actionText = 0xFF1E3FD0.toInt(), actionFill = 0x222F5BFF, actionStroke = 0x882F5BFF.toInt(),
        navBar = 0xFFFFFFFF.toInt(), navSelected = 0xFFE8ECFF.toInt(),
        badgeFrom = 0xFF4F7BFF.toInt(), badgeTo = 0xFF1E2F8F.toInt(), badgeTint = 0xFFFFFFFF.toInt(),
        badgeStroke = 0x33FFFFFF,
        dialLine = 0xFFD5D8DF.toInt(), dialText = 0xFF0E1116.toInt(), dialTick = 0xFFB4BAC5.toInt(),
        dialCenter = 0xFF0E1116.toInt(), dialHand = 0xFF2F5BFF.toInt(), dialGlow = 0x552F5BFF,
        radiusScale = .6f,
        timeTypeface = Typeface.create("sans-serif-medium", Typeface.NORMAL),
        headline = Typeface.create("sans-serif-medium", Typeface.NORMAL),
        stars = false,
        reminderGradient = intArrayOf(0xFFDCE7FF.toInt(), 0xFF7C9BFF.toInt(), 0xFF1E2F8F.toInt()),
        reminderText = 0xFF0A1033.toInt(), reminderMuted = 0xFF101A4D.toInt(),
        reminderDoneFill = 0xFFFFFFFF.toInt(), reminderDoneText = 0xFF0A1033.toInt(), reminderSnooze = 0xFFFFFFFF.toInt()
    )

    /** The look in use; read by every screen as it draws. */
    @Volatile
    var current: Palette = astral
        private set

    private fun prefs(context: Context) = context.createDeviceProtectedStorageContext()
        .getSharedPreferences("theme", Context.MODE_PRIVATE)

    fun of(id: ThemeId) = when (id) {
        ThemeId.ASTRAL -> astral
        ThemeId.SAFAK -> safak
        ThemeId.KUTUP -> kutup
    }

    fun load(context: Context): Palette {
        val id = prefs(context).getString(KEY, null)?.let { name -> ThemeId.entries.firstOrNull { it.name == name } }
        current = of(id ?: ThemeId.ASTRAL)
        return current
    }

    fun set(context: Context, id: ThemeId) {
        prefs(context).edit().putString(KEY, id.name).apply()
        current = of(id)
    }
}
