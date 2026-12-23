package com.dem.os;

import android.app.Activity;
import android.app.ActivityOptions;
import android.app.role.RoleManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.hardware.input.InputManager;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.net.wifi.WifiManager;
import android.os.BatteryManager;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.util.Log;
import android.view.Display;
import android.view.InputDevice;
import android.view.KeyEvent;

import org.json.JSONException;
import org.json.JSONObject;

/** Holds the menu together: what is showing, who gets told what, and how it comes back. */
final class Hub {
    static final String TAG = "DEMOS";
    static final Handler ui = new Handler(Looper.getMainLooper());
    static App app;
    static ScreenActivity top, bottom;
    static long freshAt;                                 // when a check-up last restarted both screens
    private static boolean asked;
    private static boolean tiltOn;
    private static float bx, by, sx = 9, sy = 9;

    static void log(String who, String m) {
        Log.i(TAG, who + ": " + m);
    }

    static JSONObject msg(String e, String w) {
        JSONObject o = new JSONObject();
        try {
            o.put("e", e);
            if (w != null) o.put("w", w);
        } catch (JSONException ignored) { }
        return o;
    }

    static void all(JSONObject o) {
        ui.post(() -> {
            if (top != null) top.tell(o);
            if (bottom != null) bottom.tell(o);
        });
    }

    static void trouble(String m) {
        JSONObject o = msg("trouble", null);
        try { o.put("m", m); } catch (JSONException ignored) { }
        ui.postDelayed(() -> { ScreenActivity a = main(); if (a != null) a.tell(o); }, 3000);
    }

    /** The window that runs the menu: the bottom one, or the only one. */
    static ScreenActivity main() {
        return bottom != null ? bottom : top;
    }

    static void press(String k) {
        ScreenActivity a = main();
        if (a == null) return;
        JSONObject o = msg("key", null);
        try { o.put("p", k); } catch (JSONException ignored) { }
        a.tell(o);
    }

    static void panic() {
        log("hub", "L and R held, rebuilding both");
        if (top != null) top.build();
        if (bottom != null) bottom.build();
        trouble("L and R were held, so the menu was rebuilt");
    }

    /** The menu lives on the main screen. On a phone plugged into a monitor, that is the phone. */
    static int displayOf(String w) {
        return Display.DEFAULT_DISPLAY;
    }

    static void attach(ScreenActivity a) {
        top = a;
    }

    static void detach(ScreenActivity a) {
        if (bottom == a) bottom = null;
        if (top == a) top = null;
    }

    /** Puts our own menu window on a screen, over whatever is there. */
    static void home(String w, boolean quiet) {
        go(w, quiet, false);
        settle(w, 3, false);
    }

    private static final Runnable[] waiting = new Runnable[2];

    /** You opened something yourself, so there is nothing left to bring back on that screen. */
    static void leave(String w) {
        int n = "bot".equals(w) ? 1 : 0;
        if (waiting[n] != null) ui.removeCallbacks(waiting[n]);
        waiting[n] = null;
    }

    /**
     * Now and then Android agrees to bring a window back and then leaves the other app in front, or an app that was
     * still opening puts itself on top again. So look, ask again if need be, and look once more after it came back.
     */
    static void settle(String w, int tries, boolean came) {
        leave(w);
        Runnable r = () -> {
            ScreenActivity a = "bot".equals(w) ? bottom : top;
            if (tries <= 0 || !awake() || locked()) return;
            if (a != null && a.shown && a.resumed) {
                if (!came) settle(w, 1, true);
                return;
            }
            log("hub", "the " + w + " window did not come back, asking again");
            go(w, true, tries == 1);
            settle(w, tries - 1, false);
        };
        waiting["bot".equals(w) ? 1 : 0] = r;
        ui.postDelayed(r, 2200);
    }

    static boolean locked() {
        return app.getSystemService(android.app.KeyguardManager.class).isKeyguardLocked();
    }

    private static void go(String w, boolean quiet, boolean plain) {
        Intent i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)
                .setClass(app, TopActivity.class).putExtra("quiet", quiet)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        Context from = top != null ? top : app;
        if (plain && isHome()) { i.setComponent(null); from = app; }        // the last try goes the way the Home button does
        try {
            from.startActivity(i, ActivityOptions.makeBasic().setLaunchDisplayId(displayOf(w)).toBundle());
        } catch (Exception e) {
            log("hub", "could not go home on " + w + ": " + e);
        }
    }

    // ---- after waking, Android sometimes gives neither window the buttons. Then they go nowhere until a touch
    private static long wokeAt;
    private static int noFocus;

    static void guard() {
        wokeAt = System.currentTimeMillis();
        noFocus = 0;
        ui.removeCallbacks(focus);
        ui.postDelayed(focus, 1500);
    }

    private static final Runnable focus = new Runnable() {
        @Override
        public void run() {
            if (System.currentTimeMillis() - wokeAt > 25_000 || !awake()) return;
            ui.postDelayed(this, 1500);
            boolean t = top != null && top.shown, b = bottom != null && bottom.shown;
            // an app on either screen may rightly have them, and so may the lock screen
            if (locked()) { noFocus = 0; return; }
            // on show, but Android never gave it its turn: a window that can't hear buttons
            boolean st = t && !top.resumed, sb = b && !bottom.resumed;
            if (st || sb) {
                if (++noFocus == 2 || noFocus == 5) {
                    log("hub", "asleep after waking: " + (st ? "top " : "") + (sb ? "bot" : ""));
                    if (st) go("top", true, false);
                    if (sb) go("bot", true, false);
                }
                return;
            }
            if (!t) { noFocus = 0; return; }
            if (top.hasWindowFocus() || (b && bottom.hasWindowFocus())) { noFocus = 0; return; }
            if (++noFocus < 2) return;
            log("hub", "no window has the buttons, taking them back (" + noFocus + ")");
            if (noFocus == 2) trouble("The buttons had gone quiet after waking, so the menu took them back");
            go("top", true, false);
            if (b) ui.postDelayed(() -> go("bot", true, false), 250);
        }
    };

    // ---- the same can happen after Home. Once either window had the buttons it stops looking, so it never gets in the way of anything pulled down over the menu
    static volatile long focusAt;
    private static long homeAt;
    private static int looks;

    static void guardHome() {
        homeAt = System.currentTimeMillis();
        looks = 0;
        ui.removeCallbacks(homeFocus);
        ui.postDelayed(homeFocus, 1500);
    }

    private static final Runnable homeFocus = new Runnable() {
        @Override
        public void run() {
            boolean two = false;
            if (++looks > 5 || focusAt >= homeAt || !awake() || locked()) return;
            if (top == null || (two && bottom == null) || top.hasWindowFocus() || (two && bottom.hasWindowFocus())) return;
            ui.postDelayed(this, 1500);
            // still on its way back, or something was opened: not our turn
            if (!top.shown || !top.resumed || (two && (!bottom.shown || !bottom.resumed))) return;
            log("hub", "no window has the buttons after Home, taking them back");
            go("top", true, false);
            if (two) ui.postDelayed(() -> go("bot", true, false), 250);
        }
    };

    static boolean isHome() {
        RoleManager r = app.getSystemService(RoleManager.class);
        return r != null && r.isRoleAvailable(RoleManager.ROLE_HOME) && r.isRoleHeld(RoleManager.ROLE_HOME);
    }

    /** Asks once. If Android ever drops the menu as the Home app by itself, as it does after a crash, it asks once more. */
    static void askToBeHome(Activity a) {
        android.content.SharedPreferences p = app.getSharedPreferences("crash", 0);
        if (isHome()) { p.edit().putBoolean("was", true).putBoolean("asked", true).apply(); return; }
        if (asked || (p.getBoolean("asked", false) && !p.getBoolean("was", false))) return;
        asked = true;
        ui.postDelayed(() -> { if (!a.isDestroyed() && !isHome()) { p.edit().putBoolean("asked", true).putBoolean("was", false).apply(); role(a); } }, 2500);
    }

    static void role(Activity a) {
        RoleManager r = app.getSystemService(RoleManager.class);
        try {
            if (r != null && r.isRoleAvailable(RoleManager.ROLE_HOME) && !r.isRoleHeld(RoleManager.ROLE_HOME))
                a.startActivityForResult(r.createRequestRoleIntent(RoleManager.ROLE_HOME), 8);
        } catch (Exception e) {
            log("hub", "home role: " + e);
        }
    }

    // ---- what is covering what
    static boolean awake() {
        return app.getSystemService(PowerManager.class).isInteractive();
    }

    static void shown(ScreenActivity a) {
        all(msg("shown", name(a)));
        status();
    }

    static void hidden(ScreenActivity a) {
        String n = name(a);
        // A screen that goes to sleep also hides its window. Wait a moment to tell the two apart
        ui.postDelayed(() -> { if (awake() && !a.shown && !a.isDestroyed()) all(msg("covered", n)); }, 250);
    }

    static String name(ScreenActivity a) {
        return "top";
    }

    static void homeKey(ScreenActivity a, boolean was) {
        guardHome();
        JSONObject o = msg("homekey", name(a));
        try { o.put("was", was).put("top", top != null && top.shown).put("bot", bottom != null && bottom.shown); } catch (JSONException ignored) { }
        all(o);
    }

    static void picked(ScreenActivity a, Uri u) {
        JSONObject o = msg("picked", null);
        if (u != null) try { o.put("url", "/picked/" + Files_.keep(u)); o.put("name", Files_.nameOf(app, u)); } catch (JSONException ignored) { }
        ui.post(() -> { ScreenActivity m = main(); if (m != null) m.tell(o); });
    }

    // ---- battery, network, sleep, installed apps
    static void start(App a) {
        app = a;
        IntentFilter f = new IntentFilter(Intent.ACTION_BATTERY_CHANGED);
        f.addAction(Intent.ACTION_SCREEN_ON);
        f.addAction(Intent.ACTION_SCREEN_OFF);
        a.registerReceiver(new BroadcastReceiver() {
            @Override
            public void onReceive(Context c, Intent i) {
                String s = String.valueOf(i.getAction());
                if (s.equals(Intent.ACTION_SCREEN_OFF)) { Keys.reset(); all(msg("sleep", null)); }
                else if (s.equals(Intent.ACTION_SCREEN_ON)) { all(msg("wake", null)); status(); guard(); }
                else status();
            }
        }, f);
        IntentFilter p = new IntentFilter(Intent.ACTION_PACKAGE_ADDED);
        p.addAction(Intent.ACTION_PACKAGE_REMOVED);
        p.addAction(Intent.ACTION_PACKAGE_CHANGED);
        p.addDataScheme("package");
        a.registerReceiver(new BroadcastReceiver() {
            @Override
            public void onReceive(Context c, Intent i) {
                ui.removeCallbacks(apps);
                ui.postDelayed(apps, 800);
            }
        }, p);
        try {
            a.getSystemService(ConnectivityManager.class).registerDefaultNetworkCallback(new ConnectivityManager.NetworkCallback() {
                @Override public void onCapabilitiesChanged(Network n, NetworkCapabilities c) { ui.post(Hub::status); }
                @Override public void onLost(Network n) { ui.post(Hub::status); }
            });
        } catch (Exception ignored) { }
        a.getSystemService(InputManager.class).registerInputDeviceListener(new InputManager.InputDeviceListener() {
            private void look() { ui.postDelayed(() -> { status(); if (top != null) top.turn(); }, 300); }
            @Override public void onInputDeviceAdded(int id) { look(); }
            @Override public void onInputDeviceRemoved(int id) { look(); }
            @Override public void onInputDeviceChanged(int id) { }
        }, ui);
        Phone.start();
    }

    /** Is there a controller, built in or plugged in? */
    static boolean pad() {
        for (int id : InputDevice.getDeviceIds()) {
            InputDevice d = InputDevice.getDevice(id);
            if (d == null || d.isVirtual() || (d.getSources() & InputDevice.SOURCE_GAMEPAD) != InputDevice.SOURCE_GAMEPAD) continue;
            boolean[] k = d.hasKeys(KeyEvent.KEYCODE_BUTTON_A, KeyEvent.KEYCODE_BUTTON_B);
            if (k[0] && k[1]) return true;
        }
        return false;
    }

    private static final Runnable apps = () -> { Files_.icons.evictAll(); all(msg("apps", null)); };

    private static String last = "";

    static void status() {
        Intent b = app.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        JSONObject o = msg("status", null);
        try {
            int lv = b == null ? 100 : b.getIntExtra(BatteryManager.EXTRA_LEVEL, 100) * 100 / Math.max(1, b.getIntExtra(BatteryManager.EXTRA_SCALE, 100));
            o.put("bat", lv);
            o.put("chg", b != null && b.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0);
            ConnectivityManager cm = app.getSystemService(ConnectivityManager.class);
            NetworkCapabilities c = cm.getNetworkCapabilities(cm.getActiveNetwork());
            boolean wifi = c != null && c.hasTransport(NetworkCapabilities.TRANSPORT_WIFI);
            o.put("net", c == null ? "Offline" : wifi ? "Wi-Fi" : c.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) ? "Wired" : "Online");
            int sig = c == null ? 0 : 4;
            if (wifi) {
                @SuppressWarnings("deprecation") int rssi = app.getSystemService(WifiManager.class).getConnectionInfo().getRssi();
                if (rssi > -127) sig = 1 + WifiManager.calculateSignalLevel(rssi, 4);
            }
            o.put("sig", sig).put("pad", pad());
        } catch (Exception ignored) { }
        all(o);
    }

    // ---- how the device is being held, for the light on the glass
    private static final SensorEventListener tilt = new SensorEventListener() {
        @Override
        public void onSensorChanged(SensorEvent e) {
            float x = e.values[0], y = e.values[1];
            if (sx > 8 && sy > 8) { bx = x; by = y; }
            bx += (x - bx) * .01f;                       // slowly take however it is held as level
            by += (y - by) * .01f;
            float nx = Math.max(-1, Math.min(1, (x - bx) / -4)), ny = Math.max(-1, Math.min(1, (y - by) / 4));
            if (Math.abs(nx - sx) + Math.abs(ny - sy) < .05f) return;
            sx = nx;
            sy = ny;
            if (top != null && top.shown) top.js("self.demNative&&demNative({e:'tilt',x:" + nx + ",y:" + ny + "})");
        }

        @Override public void onAccuracyChanged(Sensor s, int a) { }
    };

    static volatile boolean lean;

    /** Optimization: no tilt sensor, a slower monitor, and the icons kept in memory go. */
    static void lean(boolean v) {
        lean = v;
        Sys.slow = v;
        if (v) Files_.icons.evictAll();
        ui.post(() -> { if (top != null) tilt(top, top.resumed); });
    }

    static void tilt(ScreenActivity a, boolean on) {
        on &= !lean;
        if (on == tiltOn) return;
        SensorManager m = app.getSystemService(SensorManager.class);
        Sensor s = m == null ? null : m.getDefaultSensor(Sensor.TYPE_GRAVITY);
        if (s == null) return;
        tiltOn = on;
        if (on) m.registerListener(tilt, s, 40_000); else m.unregisterListener(tilt);
    }
}
