package com.dem.os;

import android.app.Notification;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.HashSet;

/**
 * Android only lets an app see what is playing, or which apps have something new, if it is on the notification access list.
 * This looks at which app a notification belongs to and nothing else. It never reads what one says, and keeps nothing.
 */
public class MediaAccess extends NotificationListenerService {
    private static MediaAccess me;
    private static final Runnable later = MediaAccess::tell;

    @Override public void onListenerConnected() { me = this; Hub.ui.post(Media::check); soon(); }
    @Override public void onListenerDisconnected() { me = null; Hub.ui.post(Media::check); soon(); }
    @Override public void onNotificationPosted(StatusBarNotification n) { soon(); }
    @Override public void onNotificationRemoved(StatusBarNotification n) { soon(); }

    private static void soon() {
        Hub.ui.removeCallbacks(later);
        Hub.ui.postDelayed(later, 400);
    }

    /** Which apps get a dot. Things that are always there, like music or a download, do not count. */
    static void tell() {
        HashSet<String> l = new HashSet<>();
        if (me != null && !Phone.pref("dots", "").isEmpty()) try {
            for (StatusBarNotification n : me.getActiveNotifications())
                if (n.isClearable() && (n.getNotification().flags & Notification.FLAG_GROUP_SUMMARY) == 0) l.add(n.getPackageName());
        } catch (RuntimeException e) { Hub.log("dots", String.valueOf(e)); }
        JSONObject o = Hub.msg("dots", null);
        try { o.put("l", new JSONArray(l)); } catch (org.json.JSONException ignored) { }
        Hub.all(o);
    }
}
