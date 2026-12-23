package com.dem.os;

import android.annotation.SuppressLint;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.LauncherApps;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.pm.ShortcutInfo;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.net.Uri;
import android.os.Process;
import android.provider.MediaStore;
import android.provider.Settings;
import android.provider.Telephony;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.LinkedHashSet;
import java.util.List;

/** What a phone needs that a game handheld does not: the shade, the flashlight, app shortcuts, and which apps are the everyday ones. */
final class Phone {
    private static String lamp;
    private static boolean lit;

    static SharedPreferences prefs() { return Hub.app.getSharedPreferences("phone", Context.MODE_PRIVATE); }
    static String pref(String k, String d) { return prefs().getString(k, d); }
    static void keep(String k, String v) { prefs().edit().putString(k, v).apply(); }

    static void start() {
        CameraManager m = Hub.app.getSystemService(CameraManager.class);
        if (m == null) return;
        try {
            for (String id : m.getCameraIdList())
                if (Boolean.TRUE.equals(m.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) { lamp = id; break; }
            if (lamp != null) m.registerTorchCallback(new CameraManager.TorchCallback() {
                @Override public void onTorchModeChanged(String id, boolean on) { if (id.equals(lamp)) { lit = on; tell(); } }
            }, Hub.ui);
        } catch (Exception e) { Hub.log("torch", String.valueOf(e)); }
    }

    static void tell() {
        JSONObject o = Hub.msg("torch", null);
        try { o.put("on", lit); } catch (org.json.JSONException ignored) { }
        Hub.all(o);
    }

    static boolean torch(boolean on) {
        if (lamp == null) return false;
        try { Hub.app.getSystemService(CameraManager.class).setTorchMode(lamp, on); return true; } catch (Exception e) { return false; }
    }

    /** Pulls down notifications or quick settings. Android has no official way for a home app to do this; this is the one they all use. */
    @SuppressLint("WrongConstant")
    static void shade(boolean quick) {
        try {
            Object s = Hub.app.getSystemService("statusbar");
            Class.forName("android.app.StatusBarManager").getMethod(quick ? "expandSettingsPanel" : "expandNotificationsPanel").invoke(s);
        } catch (Exception e) {
            Hub.log("shade", String.valueOf(e));
            Hub.trouble("Android would not open the notifications from here. Swipe down from the very top instead");
        }
    }

    /** Phone, messages, browser, camera and pictures, in that order, as this phone has them set. */
    static String basics() {
        PackageManager pm = Hub.app.getPackageManager();
        LinkedHashSet<String> l = new LinkedHashSet<>();
        add(pm, l, new Intent(Intent.ACTION_DIAL));
        try { launcher(pm, l, Telephony.Sms.getDefaultSmsPackage(Hub.app)); } catch (Exception ignored) { }
        add(pm, l, new Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com")).addCategory(Intent.CATEGORY_BROWSABLE));
        add(pm, l, new Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA));
        add(pm, l, Intent.makeMainSelectorActivity(Intent.ACTION_MAIN, Intent.CATEGORY_APP_GALLERY));
        add(pm, l, new Intent(Settings.ACTION_SETTINGS));
        return new JSONArray(l).toString();
    }

    private static void add(PackageManager pm, LinkedHashSet<String> l, Intent i) {
        try {
            ResolveInfo r = pm.resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY);
            if (r != null && !"android".equals(r.activityInfo.packageName)) launcher(pm, l, r.activityInfo.packageName);
        } catch (Exception ignored) { }
    }

    private static void launcher(PackageManager pm, LinkedHashSet<String> l, String pkg) {
        Intent i = pkg == null ? null : pm.getLaunchIntentForPackage(pkg);
        ComponentName c = i == null ? null : i.getComponent();
        if (c != null) l.add(c.getPackageName() + "/" + c.getClassName());
    }

    // ---- what an app offers when you hold its icon. Only the home app may ask
    private static List<ShortcutInfo> list(String id) {
        LauncherApps a = Hub.app.getSystemService(LauncherApps.class);
        if (a == null || !a.hasShortcutHostPermission()) return null;
        return a.getShortcuts(new LauncherApps.ShortcutQuery().setPackage(id.split("/")[0]).setQueryFlags(
                LauncherApps.ShortcutQuery.FLAG_MATCH_DYNAMIC | LauncherApps.ShortcutQuery.FLAG_MATCH_MANIFEST), Process.myUserHandle());
    }

    static String shortcuts(String id) {
        JSONArray o = new JSONArray();
        try {
            List<ShortcutInfo> l = list(id);
            if (l != null) for (ShortcutInfo s : l)
                if (s.isEnabled() && s.getShortLabel() != null) o.put(new JSONObject().put("id", s.getId()).put("n", s.getShortLabel().toString()));
        } catch (Exception e) { Hub.log("shortcuts", String.valueOf(e)); }
        return o.toString();
    }

    static boolean shortcut(String id, String x) {
        try {
            Hub.app.getSystemService(LauncherApps.class).startShortcut(id.split("/")[0], x, null, null, Process.myUserHandle());
            return true;
        } catch (Exception e) { return false; }
    }
}
