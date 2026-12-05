package com.caglaryildiz.alarm

import android.app.ActivityManager
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.net.Uri
import android.os.Build
import android.provider.Settings

/**
 * What the phone currently lets a ringing alarm show. The alarm screen has two ways onto the display:
 *
 * - its full-screen notification, which opens the screen on a locked or dark phone but is only a banner at the
 *   top while the phone is in use;
 * - opening the screen directly, which Android allows from the background only for apps that may appear on top
 *   of other apps. This also works while the phone is in use and when notifications are off.
 *
 * The user can take either away at any moment, even from the notification of an alarm that is ringing, so the
 * home screen checks them every time it is shown and says what is missing.
 */
internal class RingAccess(private val context: Context) {
    /** One thing the user has to turn on in Settings. */
    enum class Step { EXACT_ALARM, NOTIFICATIONS, RINGING_CHANNEL, FULL_SCREEN, OVERLAY }

    private val notifications = context.getSystemService(NotificationManager::class.java)

    /** Everything that is off right now, in the order the home screen asks for it. */
    fun missing(): List<Step> = listOfNotNull(
        Step.EXACT_ALARM.takeIf { !Alarms(context).canSchedule() },
        // A blocked channel only matters while notifications as a whole are allowed.
        if (notificationsOff) Step.NOTIFICATIONS else Step.RINGING_CHANNEL.takeIf { channelQuiet },
        Step.FULL_SCREEN.takeIf { fullScreenOff },
        Step.OVERLAY.takeIf { overlayOff }
    )

    val notificationsOff get() = !notifications.areNotificationsEnabled()

    /** Only the ringing channel was blocked or made quiet: its notification no longer pops up or opens the alarm. */
    val channelQuiet
        get() = notifications.getNotificationChannel(RingService.CHANNEL)
            ?.let { it.importance < NotificationManager.IMPORTANCE_HIGH } ?: false

    val fullScreenOff get() = Build.VERSION.SDK_INT >= 34 && !notifications.canUseFullScreenIntent()

    /** Low-memory (Android Go) phones never grant this, so there is nothing to ask for on them. */
    val overlayOff
        get() = !Settings.canDrawOverlays(context) &&
            !context.getSystemService(ActivityManager::class.java).isLowRamDevice

    /**
     * Android 15 and later refuse "appear on top" to an app that was installed from a file instead of a store:
     * the switch is greyed out until the user allows restricted settings on the app's info page. The app cannot
     * read that state, only tell that it did not come from a store.
     */
    val overlayMayBeRestricted: Boolean
        get() {
            if (Build.VERSION.SDK_INT < 35) return false
            val source = runCatching {
                context.packageManager.getInstallSourceInfo(context.packageName).packageSource
            }.getOrNull()
            return source != PackageInstaller.PACKAGE_SOURCE_STORE
        }

    fun channelSettings(): Intent = Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS)
        .putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
        .putExtra(Settings.EXTRA_CHANNEL_ID, RingService.CHANNEL)

    /** Since Android 11 this opens the list of apps instead of the app's own switch. */
    fun overlaySettings(): Intent =
        Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.fromParts("package", context.packageName, null))
}
