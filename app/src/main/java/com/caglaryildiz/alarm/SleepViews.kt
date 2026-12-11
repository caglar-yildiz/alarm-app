package com.caglaryildiz.alarm

import android.content.Context
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.view.View
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/** [color] with its alpha channel set to [alpha] (0..1). */
private fun withAlpha(color: Int, alpha: Float) = (color and 0x00FFFFFF) or ((alpha * 255).toInt() shl 24)

/**
 * A 24-hour dial for the night: the arc runs from bedtime to wake-up and the middle says how long that is.
 * It only shows the plan; the sleep goal is changed with the buttons under it. All sizes are in a 262-unit
 * square that scales to the view, so it looks the same at any size.
 */
internal class SleepDialView(context: Context) : View(context) {
    /** Minutes after midnight. */
    var bedtimeMinute = 23 * 60 + 30
    var wakeMinute = 7 * 60
    var sleepMinutes = 7 * 60 + 30
    var hoursText = ""
    var minutesText = ""

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val moon = context.getDrawable(R.drawable.ic_bedtime)?.mutate()

    private fun point(minute: Int, radius: Float, cx: Float, cy: Float): Pair<Float, Float> {
        val angle = 2 * PI * minute / (24 * 60)
        return (cx + radius * sin(angle)).toFloat() to (cy - radius * cos(angle)).toFloat()
    }

    override fun onDraw(canvas: Canvas) {
        val theme = BengTheme.current
        val s = minOf(width, height) / 262f
        if (s <= 0f) return
        val cx = width / 2f
        val cy = height / 2f
        val (arcFrom, arcTo) = if (theme.light) theme.badgeFrom to theme.badgeTo else theme.primaryFrom to theme.primaryTo
        val ring = 112f * s

        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.BUTT
        paint.shader = null
        paint.strokeWidth = 20f * s
        paint.color = theme.dialLine
        canvas.drawCircle(cx, cy, ring, paint)

        val sweep = Math.floorMod(wakeMinute - bedtimeMinute, 24 * 60) / (24f * 60f) * 360f
        val oval = RectF(cx - ring, cy - ring, cx + ring, cy + ring)
        val start = bedtimeMinute / (24f * 60f) * 360f - 90f
        val (x1, y1) = point(bedtimeMinute, ring, cx, cy)
        val (x2, y2) = point(wakeMinute, ring, cx, cy)
        paint.strokeCap = Paint.Cap.ROUND
        paint.strokeWidth = 30f * s
        paint.color = withAlpha(arcFrom, .22f)
        canvas.drawArc(oval, start, sweep, false, paint)
        paint.strokeWidth = 20f * s
        paint.shader = LinearGradient(x1, y1, x2, y2, arcFrom, arcTo, Shader.TileMode.CLAMP)
        canvas.drawArc(oval, start, sweep, false, paint)
        paint.shader = null

        // The face, with a tick for every hour.
        val face = 90f * s
        paint.style = Paint.Style.FILL
        paint.shader = LinearGradient(cx, cy - face, cx, cy + face, theme.cardFrom, theme.cardTo, Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, face, paint)
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = 1.5f * s
        paint.color = theme.stroke
        canvas.drawCircle(cx, cy, face, paint)
        paint.strokeCap = Paint.Cap.BUTT
        paint.strokeWidth = 1.6f * s
        paint.color = theme.dialTick
        for (hour in 0 until 24) {
            val (ax, ay) = point(hour * 60, 75f * s, cx, cy)
            val (bx, by) = point(hour * 60, 81f * s, cx, cy)
            canvas.drawLine(ax, ay, bx, by, paint)
        }

        paint.style = Paint.Style.FILL
        paint.textAlign = Paint.Align.CENTER
        paint.typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        paint.textSize = 12f * s
        paint.color = theme.muted
        for (hour in intArrayOf(0, 6, 12, 18)) {
            val (lx, ly) = point(hour * 60, 66f * s, cx, cy)
            canvas.drawText(hour.toString(), lx, ly - (paint.ascent() + paint.descent()) / 2f, paint)
        }

        paint.typeface = theme.headline
        paint.textSize = 38f * s
        paint.color = theme.text
        val hoursY = if (minutesText.isEmpty()) cy - (paint.ascent() + paint.descent()) / 2f else cy - 2f * s
        canvas.drawText(hoursText, cx, hoursY, paint)
        if (minutesText.isNotEmpty()) {
            paint.typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
            paint.textSize = 16f * s
            paint.color = theme.muted
            canvas.drawText(minutesText, cx, cy + 22f * s, paint)
        }

        // Bedtime (moon) and wake-up (a lit dot) sit on the ends of the arc.
        val knob = 15f * s
        paint.style = Paint.Style.FILL
        paint.color = if (theme.light) theme.cardFrom else theme.background
        canvas.drawCircle(x1, y1, knob, paint)
        canvas.drawCircle(x2, y2, knob, paint)
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = 2.5f * s
        paint.color = arcFrom
        canvas.drawCircle(x1, y1, knob, paint)
        paint.color = arcTo
        canvas.drawCircle(x2, y2, knob, paint)
        moon?.let {
            val half = (8f * s).toInt()
            it.setBounds((x1 - half).toInt(), (y1 - half).toInt(), (x1 + half).toInt(), (y1 + half).toInt())
            it.setTint(theme.accent)
            it.draw(canvas)
        }
        paint.style = Paint.Style.FILL
        paint.color = if (theme.light) theme.accent else theme.gold
        canvas.drawCircle(x2, y2, 5f * s, paint)
    }
}

/**
 * The picture over the sleep summary: a crescent moon in Astral, a rising sun in Şafak and a cold disc in
 * Kutup. Drawn in a 300 × 230 space that scales to fit.
 */
internal class SleepHeroView(context: Context) : View(context) {
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)

    init {
        importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO
    }

    override fun onDraw(canvas: Canvas) {
        val s = minOf(width / 300f, height / 230f)
        if (s <= 0f) return
        canvas.save()
        canvas.translate((width - 300f * s) / 2f, (height - 230f * s) / 2f)
        canvas.scale(s, s)
        when (BengTheme.current.id) {
            ThemeId.ASTRAL -> moon(canvas)
            ThemeId.SAFAK -> disc(canvas, 0xFFF59A6B.toInt(), 0xFFC9466A.toInt(),
                intArrayOf(0xFFFFD8B0.toInt(), 0xFFF59A6B.toInt(), 0xFFC9466A.toInt()), 0xFFE07A45.toInt(), .7f, 4f, Paint.Cap.ROUND)
            ThemeId.KUTUP -> disc(canvas, 0xFF7C9BFF.toInt(), 0xFF1E2F8F.toInt(),
                intArrayOf(0xFFDCE7FF.toInt(), 0xFF7C9BFF.toInt(), 0xFF1E2F8F.toInt()), 0xFF2F5BFF.toInt(), .8f, 3f, Paint.Cap.BUTT)
        }
        canvas.restore()
    }

    private fun moon(canvas: Canvas) {
        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(132f, 118f, 105f, intArrayOf(0x8CC3A0FC.toInt(), 0x00C3A0FC), null, Shader.TileMode.CLAMP)
        canvas.drawCircle(132f, 118f, 105f, paint)
        val crescent = Path().apply {
            addCircle(125f, 118f, 70f, Path.Direction.CW)
            val cut = Path().apply { addCircle(168f, 92f, 62f, Path.Direction.CW) }
            op(cut, Path.Op.DIFFERENCE)
        }
        paint.shader = LinearGradient(55f, 48f, 195f, 188f,
            intArrayOf(0xFFF8F2FF.toInt(), 0xFFC5BAFF.toInt(), 0xFF9B7BE8.toInt()), floatArrayOf(0f, .55f, 1f), Shader.TileMode.CLAMP)
        canvas.drawPath(crescent, paint)
        paint.shader = null
        canvas.save()
        canvas.clipPath(crescent)
        paint.color = withAlpha(0xFF9B7BE8.toInt(), .45f)
        canvas.drawCircle(92f, 140f, 8f, paint)
        canvas.drawCircle(76f, 108f, 5f, paint)
        canvas.drawCircle(106f, 168f, 6f, paint)
        canvas.restore()
        val star = Path().apply {
            moveTo(0f, -10f); lineTo(2.2f, -2.2f); lineTo(10f, 0f); lineTo(2.2f, 2.2f)
            lineTo(0f, 10f); lineTo(-2.2f, 2.2f); lineTo(-10f, 0f); lineTo(-2.2f, -2.2f); close()
        }
        for ((x, y, size, alpha) in listOf(
            floatArrayOf(232f, 50f, .9f, .95f), floatArrayOf(262f, 128f, .6f, .8f), floatArrayOf(40f, 70f, .55f, .75f),
            floatArrayOf(200f, 176f, .5f, .7f), floatArrayOf(70f, 196f, .45f, .6f), floatArrayOf(276f, 60f, .4f, .6f)
        )) {
            canvas.save()
            canvas.translate(x, y)
            canvas.scale(size, size)
            paint.color = withAlpha(0xFFF4EEFF.toInt(), alpha)
            canvas.drawPath(star, paint)
            canvas.restore()
        }
    }

    private fun disc(canvas: Canvas, halo: Int, inner: Int, colors: IntArray, ray: Int, rayAlpha: Float, rayWidth: Float, cap: Paint.Cap) {
        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(150f, 118f, 112f, intArrayOf(withAlpha(halo, .6f), withAlpha(halo, 0f)), null, Shader.TileMode.CLAMP)
        canvas.drawCircle(150f, 118f, 112f, paint)
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = 2f
        paint.color = withAlpha(halo, .28f)
        canvas.drawCircle(150f, 118f, 96f, paint)
        paint.color = withAlpha(inner, .22f)
        canvas.drawCircle(150f, 118f, 78f, paint)
        paint.style = Paint.Style.FILL
        paint.shader = LinearGradient(0f, 60f, 0f, 176f, colors, floatArrayOf(0f, .5f, 1f), Shader.TileMode.CLAMP)
        canvas.drawCircle(150f, 118f, 58f, paint)
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = rayWidth
        paint.strokeCap = cap
        paint.color = withAlpha(ray, rayAlpha)
        val rays = floatArrayOf(
            150f, 28f, 150f, 42f, 150f, 194f, 150f, 208f, 60f, 118f, 46f, 118f, 254f, 118f, 240f, 118f,
            86f, 54f, 96f, 64f, 214f, 54f, 204f, 64f, 86f, 182f, 96f, 172f, 214f, 182f, 204f, 172f
        )
        canvas.drawLines(rays, paint)
        paint.strokeCap = Paint.Cap.BUTT
    }
}
