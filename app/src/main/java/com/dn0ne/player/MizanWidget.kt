package com.dn0ne.player

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import androidx.media3.session.MediaController
import androidx.media3.session.SessionToken
import com.google.common.util.concurrent.FutureCallback
import com.google.common.util.concurrent.Futures
import com.google.common.util.concurrent.ListenableFuture
import com.google.common.util.concurrent.MoreExecutors

/**
 * Home-screen widget: current title and artist plus previous / play-pause / next.
 * Buttons talk to the running playback session through a MediaController, and
 * PlaybackService pushes fresh text on every player event.
 */
object MizanWidget {

    const val ACTION_TOGGLE = "com.dn0ne.player.widget.TOGGLE"
    const val ACTION_NEXT = "com.dn0ne.player.widget.NEXT"
    const val ACTION_PREV = "com.dn0ne.player.widget.PREV"

    fun render(
        context: Context,
        title: String?,
        artist: String?,
        isPlaying: Boolean,
    ): RemoteViews {
        val views = RemoteViews(context.packageName, R.layout.widget_mizan)
        views.setTextViewText(
            R.id.widget_title,
            title?.takeIf { it.isNotBlank() } ?: context.getString(R.string.widget_idle_title),
        )
        views.setTextViewText(
            R.id.widget_artist,
            artist?.takeIf { it.isNotBlank() } ?: context.getString(R.string.widget_idle_artist),
        )
        views.setImageViewResource(
            R.id.widget_play,
            if (isPlaying) R.drawable.widget_pause else R.drawable.widget_play,
        )
        views.setOnClickPendingIntent(R.id.widget_prev, broadcast(context, ACTION_PREV, 1))
        views.setOnClickPendingIntent(R.id.widget_play, broadcast(context, ACTION_TOGGLE, 2))
        views.setOnClickPendingIntent(R.id.widget_next, broadcast(context, ACTION_NEXT, 3))
        return views
    }

    fun updateAll(context: Context, title: String?, artist: String?, isPlaying: Boolean) {
        val manager = AppWidgetManager.getInstance(context) ?: return
        val ids = manager.getAppWidgetIds(
            ComponentName(context, MizanWidgetProvider::class.java)
        )
        if (ids.isEmpty()) return
        val views = render(context, title, artist, isPlaying)
        ids.forEach { id -> manager.updateAppWidget(id, views) }
    }

    fun withController(context: Context, block: (MediaController) -> Unit) {
        val token = SessionToken(context, ComponentName(context, PlaybackService::class.java))
        val future: ListenableFuture<MediaController> =
            MediaController.Builder(context.applicationContext, token).buildAsync()
        Futures.addCallback(
            future,
            object : FutureCallback<MediaController> {
                override fun onSuccess(result: MediaController) {
                    block(result)
                }

                override fun onFailure(t: Throwable) = Unit
            },
            MoreExecutors.directExecutor(),
        )
    }

    private fun broadcast(context: Context, action: String, code: Int): PendingIntent {
        val intent = Intent(context, MizanWidgetProvider::class.java).setAction(action)
        return PendingIntent.getBroadcast(
            context,
            code,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
    }
}

class MizanWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray,
    ) {
        val views = MizanWidget.render(context, null, null, false)
        appWidgetIds.forEach { id -> appWidgetManager.updateAppWidget(id, views) }
        MizanWidget.withController(context) { controller ->
            MizanWidget.updateAll(
                context = context,
                title = controller.currentMediaItem?.mediaMetadata?.title?.toString(),
                artist = controller.currentMediaItem?.mediaMetadata?.artist?.toString(),
                isPlaying = controller.isPlaying,
            )
        }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        when (intent.action) {
            MizanWidget.ACTION_TOGGLE,
            MizanWidget.ACTION_NEXT,
            MizanWidget.ACTION_PREV -> MizanWidget.withController(context) { controller ->
                when (intent.action) {
                    MizanWidget.ACTION_TOGGLE -> if (controller.isPlaying) {
                        controller.pause()
                    } else {
                        controller.play()
                    }

                    MizanWidget.ACTION_NEXT -> controller.seekToNextMediaItem()
                    MizanWidget.ACTION_PREV -> controller.seekToPreviousMediaItem()
                }
                MizanWidget.updateAll(
                    context = context,
                    title = controller.currentMediaItem?.mediaMetadata?.title?.toString(),
                    artist = controller.currentMediaItem?.mediaMetadata?.artist?.toString(),
                    isPlaying = controller.isPlaying,
                )
            }
        }
    }
}
