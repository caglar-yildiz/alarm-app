package com.caglaryildiz.alarm

import android.app.ActivityManager
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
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
 * home screen checks them every time it is shown.
 */
internal class RingAccess(private val context: Context) {
    private val notifications = context.getSystemService(NotificationManager::class.java)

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

    val complete get() = !notificationsOff && !channelQuiet && !fullScreenOff && !overlayOff

    fun channelSettings(): Intent = Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS)
        .putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
        .putExtra(Settings.EXTRA_CHANNEL_ID, RingService.CHANNEL)

    /** Since Android 11 this opens the list of apps instead of the app's own switch. */
    fun overlaySettings(): Intent =
        Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.fromParts("package", context.packageName, null))
}
