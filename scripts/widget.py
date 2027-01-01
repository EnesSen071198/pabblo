import os,re
from PIL import Image
base='android/app/src/main'
pkg='com.enessen.pabblo'
jdir=f'{base}/java/'+pkg.replace('.','/')
res=f'{base}/res'
os.makedirs(jdir,exist_ok=True)
for d in ('drawable','drawable-nodpi','layout','xml'):os.makedirs(f'{res}/{d}',exist_ok=True)
Image.open('www/icon-192.png').convert('RGBA').resize((160,160),Image.LANCZOS).save(f'{res}/drawable-nodpi/pabblo_face.png')

open(f'{jdir}/MainActivity.java','w').write(f'''package {pkg};

import android.app.Activity;
import android.content.Context;
import android.os.Bundle;
import android.os.PowerManager;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.IntentSenderRequest;
import androidx.activity.result.contract.ActivityResultContracts;
import com.getcapacitor.BridgeActivity;
import com.google.android.play.core.appupdate.AppUpdateManager;
import com.google.android.play.core.appupdate.AppUpdateManagerFactory;
import com.google.android.play.core.appupdate.AppUpdateOptions;
import com.google.android.play.core.install.model.AppUpdateType;
import com.google.android.play.core.install.model.UpdateAvailability;

public class MainActivity extends BridgeActivity {{
    private AppUpdateManager appUpdateManager;
    private ActivityResultLauncher<IntentSenderRequest> updateLauncher;

    @Override
    public void onCreate(Bundle savedInstanceState) {{
        registerPlugin(WidgetPlugin.class);
        registerPlugin(AdsPlugin.class);
        super.onCreate(savedInstanceState);
        takeStart(getIntent());
        // v2.8: geri tuşu önce uygulamanın içinde geri gitsin (ayarlar, mağaza, sekmeler)
        getOnBackPressedDispatcher().addCallback(this, new androidx.activity.OnBackPressedCallback(true) {{
            @Override
            public void handleOnBackPressed() {{
                final androidx.activity.OnBackPressedCallback self = this;
                try {{
                    getBridge().getWebView().evaluateJavascript(
                        "(window.pabbloBack&&window.pabbloBack())?'1':'0'",
                        value -> {{
                            if (value == null || !value.contains("1")) {{
                                self.setEnabled(false);
                                getOnBackPressedDispatcher().onBackPressed();
                                self.setEnabled(true);
                            }}
                        }});
                }} catch (Exception e) {{
                    self.setEnabled(false);
                    getOnBackPressedDispatcher().onBackPressed();
                    self.setEnabled(true);
                }}
            }}
        }});
        try {{
            android.view.Window w = getWindow();
            androidx.core.view.WindowCompat.getInsetsController(w, w.getDecorView()).setAppearanceLightStatusBars(true);
        }} catch (Exception ignored) {{ }}
        appUpdateManager = AppUpdateManagerFactory.create(this);
        updateLauncher = registerForActivityResult(
            new ActivityResultContracts.StartIntentSenderForResult(),
            result -> {{
                if (result.getResultCode() != Activity.RESULT_OK) {{
                    checkMandatoryUpdate();
                }}
            }}
        );
        checkMandatoryUpdate();
    }}

    // v2.6: Odaklan widget'ı seansı başlatma isteği bırakır, JS pending() ile alır
    private void takeStart(android.content.Intent it) {{
        if (it == null) return;
        int m = it.getIntExtra("pabblo_start", 0);
        if (m <= 0) return;
        it.removeExtra("pabblo_start");
        getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).edit()
            .putInt("start_min", m).putLong("start_at", System.currentTimeMillis()).apply();
    }}

    @Override
    public void onNewIntent(android.content.Intent intent) {{
        super.onNewIntent(intent);
        setIntent(intent);
        takeStart(intent);
    }}

    // Derin Odak: arka plana geçerken ekran kapalı mıydı? (kilit = seans bozulmaz)
    @Override
    public void onPause() {{
        boolean screenOff = false;
        try {{
            PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
            screenOff = pm != null && !pm.isInteractive();
        }} catch (Exception e) {{}}
        getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).edit()
            .putBoolean("pause_screen_off", screenOff)
            .putLong("pause_at", System.currentTimeMillis()).apply();
        try {{ getBridge().getWebView().evaluateJavascript("window.pabbloAudioPause&&window.pabbloAudioPause()", null); }} catch (Exception ignored) {{ }}
        super.onPause();
    }}

    @Override
    public void onResume() {{
        super.onResume();
        try {{ Mood.opened(this); }} catch (Exception ignored) {{ }}
        try {{ getBridge().getWebView().evaluateJavascript("window.pabbloAudioResume&&window.pabbloAudioResume()", null); }} catch (Exception ignored) {{ }}
        if (appUpdateManager == null) return;
        appUpdateManager.getAppUpdateInfo().addOnSuccessListener(info -> {{
            if (info.updateAvailability() == UpdateAvailability.DEVELOPER_TRIGGERED_UPDATE_IN_PROGRESS
                    || (info.updateAvailability() == UpdateAvailability.UPDATE_AVAILABLE
                        && info.isUpdateTypeAllowed(AppUpdateType.IMMEDIATE))) {{
                try {{
                    appUpdateManager.startUpdateFlowForResult(
                        info,
                        updateLauncher,
                        AppUpdateOptions.newBuilder(AppUpdateType.IMMEDIATE).build()
                    );
                }} catch (Exception ignored) {{ }}
            }}
        }});
    }}

    private void checkMandatoryUpdate() {{
        if (appUpdateManager == null) return;
        appUpdateManager.getAppUpdateInfo().addOnSuccessListener(info -> {{
            if (info.updateAvailability() == UpdateAvailability.UPDATE_AVAILABLE
                    && info.isUpdateTypeAllowed(AppUpdateType.IMMEDIATE)) {{
                try {{
                    appUpdateManager.startUpdateFlowForResult(
                        info,
                        updateLauncher,
                        AppUpdateOptions.newBuilder(AppUpdateType.IMMEDIATE).build()
                    );
                }} catch (Exception ignored) {{ }}
            }}
        }});
    }}
}}
''')

open(f'{jdir}/WidgetPlugin.java','w').write(f'''package {pkg};

import android.content.Context;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "PabbloWidget")
public class WidgetPlugin extends Plugin {{
    @PluginMethod
    public void update(PluginCall call) {{
        Context c = getContext();
        c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE)
            .edit().putString("json", call.getString("json", "{{}}")).apply();
        PabbloWidgetProvider.refreshAll(c);
        call.resolve();
    }}

    // v2.14: Pabblo'nun güncel görünümü (renk + aksesuar) widget'ta
    @PluginMethod
    public void setLook(PluginCall call) {{
        try {{
            String b64 = call.getString("png", "");
            int k = b64.indexOf(',');
            if (k >= 0) b64 = b64.substring(k + 1);
            byte[] data = android.util.Base64.decode(b64, android.util.Base64.DEFAULT);
            java.io.File f = new java.io.File(getContext().getFilesDir(), "pabblo_look.png");
            java.io.FileOutputStream os = new java.io.FileOutputStream(f);
            os.write(data); os.close();
            PabbloWidgetProvider.refreshAll(getContext());
        }} catch (Exception e) {{ }}
        call.resolve();
    }}

    @PluginMethod
    public void pending(PluginCall call) {{
        android.content.SharedPreferences sp = getContext().getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE);
        int m = sp.getInt("start_min", 0);
        long at = sp.getLong("start_at", 0);
        sp.edit().remove("start_min").remove("start_at").apply();
        com.getcapacitor.JSObject r = new com.getcapacitor.JSObject();
        r.put("min", (m > 0 && System.currentTimeMillis() - at < 120000) ? m : 0);
        call.resolve(r);
    }}

    // Durum çubuğu: açık temada koyu simgeler, gece temasında açık simgeler
    @PluginMethod
    public void statusBar(PluginCall call) {{
        final boolean dark = Boolean.TRUE.equals(call.getBoolean("dark", false));
        final String color = call.getString("color", "#F1F6FF");
        final android.app.Activity a = getActivity();
        if (a == null) {{ call.resolve(); return; }}
        a.runOnUiThread(() -> {{
            try {{
                android.view.Window w = a.getWindow();
                try {{ w.setStatusBarColor(android.graphics.Color.parseColor(color)); w.setNavigationBarColor(android.graphics.Color.parseColor(color)); }} catch (Exception ignored) {{ }}
                androidx.core.view.WindowInsetsControllerCompat ctl = androidx.core.view.WindowCompat.getInsetsController(w, w.getDecorView());
                ctl.setAppearanceLightStatusBars(!dark);
                ctl.setAppearanceLightNavigationBars(!dark);
            }} catch (Exception ignored) {{ }}
        }});
        call.resolve();
    }}

    @PluginMethod
    public void pauseInfo(PluginCall call) {{
        android.content.SharedPreferences sp = getContext().getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE);
        com.getcapacitor.JSObject r = new com.getcapacitor.JSObject();
        r.put("screenOff", sp.getBoolean("pause_screen_off", false));
        r.put("at", sp.getLong("pause_at", 0));
        call.resolve(r);
    }}

    // Odak sırasında tam ekran (durum ve gezinme çubukları gizli) ve ekran açık kalsın
    @PluginMethod
    public void immersive(PluginCall call) {{
        final boolean on = Boolean.TRUE.equals(call.getBoolean("on", false));
        final android.app.Activity a = getActivity();
        if (a == null) {{ call.resolve(); return; }}
        a.runOnUiThread(() -> {{
            android.view.Window w = a.getWindow();
            if (on) w.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            else w.clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            androidx.core.view.WindowInsetsControllerCompat ctl = androidx.core.view.WindowCompat.getInsetsController(w, w.getDecorView());
            if (on) {{
                ctl.setSystemBarsBehavior(androidx.core.view.WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                ctl.hide(androidx.core.view.WindowInsetsCompat.Type.systemBars());
            }} else {{
                ctl.show(androidx.core.view.WindowInsetsCompat.Type.systemBars());
            }}
        }});
        call.resolve();
    }}

    @PluginMethod
    public void openNotificationSettings(PluginCall call) {{
        Context c = getContext();
        try {{
            android.content.Intent i = new android.content.Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS);
            i.putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, c.getPackageName());
            i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
            c.startActivity(i);
            call.resolve();
        }} catch (Exception e) {{
            try {{
                android.content.Intent j = new android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                j.setData(android.net.Uri.parse("package:" + c.getPackageName()));
                j.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                c.startActivity(j);
                call.resolve();
            }} catch (Exception e2) {{ call.reject("settings"); }}
        }}
    }}
}}
''')


# v2.15: AdMob ödüllü reklam + UMP (GDPR) onayı
ADS_APP='ca-app-pub-8961924009605741~9319781654'
open(f'{jdir}/AdsPlugin.java','w').write("""package PKG;

import android.app.Activity;
import androidx.annotation.NonNull;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;
import java.util.concurrent.atomic.AtomicBoolean;

@CapacitorPlugin(name = "PabbloAds")
public class AdsPlugin extends Plugin {
    private RewardedAd rewarded;
    private boolean loading = false;
    private final AtomicBoolean started = new AtomicBoolean(false);
    private String unit = "";

    private JSObject st() {
        JSObject r = new JSObject();
        ConsentInformation ci = UserMessagingPlatform.getConsentInformation(getContext());
        r.put("canAds", ci.canRequestAds());
        r.put("ready", rewarded != null);
        r.put("privacy", ci.getPrivacyOptionsRequirementStatus() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED);
        return r;
    }

    private void startSdk() {
        if (started.getAndSet(true)) { loadAd(); return; }
        final Activity a = getActivity();
        new Thread(() -> {
            MobileAds.initialize(a, s -> a.runOnUiThread(this::loadAd));
        }).start();
    }

    private void loadAd() {
        final Activity a = getActivity();
        if (a == null || loading || rewarded != null || unit.isEmpty()) return;
        loading = true;
        a.runOnUiThread(() -> RewardedAd.load(a, unit, new AdRequest.Builder().build(), new RewardedAdLoadCallback() {
            @Override public void onAdLoaded(@NonNull RewardedAd ad) { rewarded = ad; loading = false; notifyListeners("adState", st()); }
            @Override public void onAdFailedToLoad(@NonNull LoadAdError e) { rewarded = null; loading = false; notifyListeners("adState", st()); }
        }));
    }

    @PluginMethod
    public void init(PluginCall call) {
        unit = call.getString("unit", "");
        final Activity a = getActivity();
        if (a == null) { call.resolve(new JSObject()); return; }
        final ConsentInformation ci = UserMessagingPlatform.getConsentInformation(a);
        ConsentRequestParameters p = new ConsentRequestParameters.Builder().build();
        a.runOnUiThread(() -> ci.requestConsentInfoUpdate(a, p,
            () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(a, err -> {
                if (ci.canRequestAds()) startSdk();
                call.resolve(st());
            }),
            err -> { if (ci.canRequestAds()) startSdk(); call.resolve(st()); }));
        // önceki oturumdan onay varsa beklemeden başla
        if (ci.canRequestAds()) startSdk();
    }

    @PluginMethod
    public void status(PluginCall call) { loadAd(); call.resolve(st()); }

    @PluginMethod
    public void show(PluginCall call) {
        final Activity a = getActivity();
        final RewardedAd ad = rewarded;
        if (a == null || ad == null) { JSObject r = new JSObject(); r.put("earned", false); r.put("err", "notready"); call.resolve(r); loadAd(); return; }
        rewarded = null;
        final AtomicBoolean earned = new AtomicBoolean(false);
        final AtomicBoolean done = new AtomicBoolean(false);
        ad.setFullScreenContentCallback(new FullScreenContentCallback() {
            @Override public void onAdDismissedFullScreenContent() {
                if (!done.getAndSet(true)) { JSObject r = new JSObject(); r.put("earned", earned.get()); call.resolve(r); }
                loadAd();
            }
            @Override public void onAdFailedToShowFullScreenContent(@NonNull AdError e) {
                if (!done.getAndSet(true)) { JSObject r = new JSObject(); r.put("earned", false); r.put("err", "show"); call.resolve(r); }
                loadAd();
            }
        });
        a.runOnUiThread(() -> ad.show(a, item -> earned.set(true)));
    }

    @PluginMethod
    public void privacy(PluginCall call) {
        final Activity a = getActivity();
        if (a == null) { call.resolve(); return; }
        a.runOnUiThread(() -> UserMessagingPlatform.showPrivacyOptionsForm(a, err -> call.resolve(st())));
    }
}
""".replace('PKG',pkg))

open(f'{jdir}/PabbloWidgetProvider.java','w').write(f'''package {pkg};

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import org.json.JSONObject;

public class PabbloWidgetProvider extends AppWidgetProvider {{
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {{
        for (int id : ids) m.updateAppWidget(id, build(c));
    }}

    static android.graphics.Bitmap look(Context c) {{
        try {{
            java.io.File f = new java.io.File(c.getFilesDir(), "pabblo_look.png");
            if (!f.exists()) return null;
            return android.graphics.BitmapFactory.decodeFile(f.getAbsolutePath());
        }} catch (Exception e) {{ return null; }}
    }}

    static String fmt(int min, boolean en) {{
        String dk = en ? " min" : " dk", sa = en ? " h" : " sa";
        if (min < 60) return min + dk;
        int h = min / 60, r = min % 60;
        return r == 0 ? h + sa : h + sa + " " + r + dk;
    }}

    static RemoteViews build(Context c) {{
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_pabblo);
        int min = 0, goal = 120, streak = 0, marbles = 0;
        boolean en = false;
        try {{
            String js = c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).getString("json", "");
            if (js.length() > 0) {{
                JSONObject o = new JSONObject(js);
                min = o.optInt("min", 0);
                goal = Math.max(1, o.optInt("goal", 120));
                streak = o.optInt("streak", 0);
                marbles = o.optInt("marbles", 0);
                en = "en".equals(o.optString("lang", "tr"));
                String today = new SimpleDateFormat("yyyy-M-d", Locale.US).format(new Date());
                if (!today.equals(o.optString("day", today))) min = 0;
            }}
        }} catch (Exception e) {{ }}
        v.setTextViewText(R.id.w_streak, "\\uD83D\\uDD25 " + streak + (en ? " day streak" : " gün seri"));
        v.setTextViewText(R.id.w_marbles, marbles + (en ? " marbles" : " bilye"));
        v.setTextViewText(R.id.w_goal, (en ? "Today " : "Bugün ") + fmt(min, en) + " / " + fmt(goal, en));
        v.setProgressBar(R.id.w_bar, 100, Math.min(100, min * 100 / goal), false);
        String msg = en ? (min >= goal ? "Goal done!" : (min == 0 ? "Waiting for you" : "Keep going!"))
                        : (min >= goal ? "Hedef tamam!" : (min == 0 ? "Seni bekliyor" : "Devam et!"));
        boolean happy = c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).getBoolean("happy", true);
        android.graphics.Bitmap lk = happy ? PabbloWidgetProvider.look(c) : null;
        if (lk != null) v.setImageViewBitmap(R.id.w_face, lk);
        else v.setImageViewResource(R.id.w_face, happy ? R.drawable.pabblo_face : R.drawable.pabblo_face_sad);
        if (!happy) msg = en ? "I missed you..." : "Seni özledim...";
        v.setTextViewText(R.id.w_msg, msg);
        Intent i = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
        if (i != null) {{
            PendingIntent p = PendingIntent.getActivity(c, 0, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            v.setOnClickPendingIntent(R.id.w_root, p);
        }}
        return v;
    }}

    static void refreshAll(Context c) {{
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, PabbloWidgetProvider.class));
        for (int id : ids) m.updateAppWidget(id, build(c));
        try {{ FocusWidget.refresh(c); }} catch (Exception ignored) {{ }}
        try {{ ExamWidget.refresh(c); }} catch (Exception ignored) {{ }}
    }}
}}
''')

open(f'{res}/drawable/widget_bg.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FFF5EE"/>
    <stroke android:width="1dp" android:color="#E5DBFF"/>
    <corners android:radius="20dp"/>
</shape>
''')
open(f'{res}/layout/widget_pabblo.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/w_root"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:paddingStart="10dp"
    android:paddingEnd="12dp"
    android:paddingTop="8dp"
    android:paddingBottom="8dp"
    android:background="@drawable/widget_bg">
    <ImageView
        android:layout_width="44dp"
        android:layout_height="44dp"
        android:id="@+id/w_face"
        android:src="@drawable/pabblo_face"
        android:contentDescription="Pabblo"/>
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:layout_marginStart="10dp"
        android:orientation="vertical">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:gravity="center_vertical">
            <TextView
                android:id="@+id/w_streak"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:textColor="#2B2A6B"
                android:textSize="13sp"
                android:textStyle="bold"
                android:maxLines="1"
                android:ellipsize="end"/>
            <TextView
                android:id="@+id/w_marbles"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:textColor="#5B63D6"
                android:textSize="11sp"
                android:textStyle="bold"
                android:maxLines="1"/>
        </LinearLayout>
        <ProgressBar
            android:id="@+id/w_bar"
            style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="match_parent"
            android:layout_height="6dp"
            android:layout_marginTop="4dp"
            android:max="100"
            android:progress="0"
            android:progressTint="#12C25A"
            android:progressBackgroundTint="#E3DCF5"/>
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:orientation="horizontal"
            android:gravity="center_vertical">
            <TextView
                android:id="@+id/w_goal"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:textColor="#4B4F8A"
                android:textSize="11sp"
                android:maxLines="1"
                android:ellipsize="end"/>
            <TextView
                android:id="@+id/w_msg"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:textColor="#0A9C6B"
                android:textSize="11sp"
                android:textStyle="bold"
                android:maxLines="1"/>
        </LinearLayout>
    </LinearLayout>
</LinearLayout>
''')
open(f'{res}/xml/pabblo_widget_info.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="180dp"
    android:minHeight="40dp"
    android:minResizeWidth="140dp"
    android:minResizeHeight="40dp"
    android:targetCellWidth="4"
    android:targetCellHeight="1"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/widget_pabblo"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen"/>
''')
open(f'{jdir}/Mood.java','w').write(f'''package {pkg};

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;

/** Duolingo tarzı ikon: uygulamaya 24 saat girilmezse ana ekrandaki Pabblo üzülür, girince sevinir. */
public class Mood {{
    static final long SAD_AFTER = 24L * 60 * 60 * 1000;

    static SharedPreferences sp(Context c) {{
        return c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE);
    }}

    static void opened(Context c) {{
        sp(c).edit().putLong("last_open", System.currentTimeMillis()).apply();
        set(c, true);
        schedule(c);
    }}

    static void check(Context c) {{
        long last = sp(c).getLong("last_open", 0);
        if (last > 0 && System.currentTimeMillis() - last > SAD_AFTER) set(c, false);
    }}

    static void set(Context c, boolean happy) {{
        SharedPreferences p = sp(c);
        if (p.contains("happy") && p.getBoolean("happy", true) == happy) return;
        PackageManager pm = c.getPackageManager();
        ComponentName h = new ComponentName(c.getPackageName(), "{pkg}.HappyIcon");
        ComponentName s = new ComponentName(c.getPackageName(), "{pkg}.SadIcon");
        try {{
            pm.setComponentEnabledSetting(happy ? h : s, PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
            pm.setComponentEnabledSetting(happy ? s : h, PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
        }} catch (Exception ignored) {{ }}
        p.edit().putBoolean("happy", happy).apply();
        try {{ PabbloWidgetProvider.refreshAll(c); }} catch (Exception ignored) {{ }}
    }}

    static void schedule(Context c) {{
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        PendingIntent pi = PendingIntent.getBroadcast(c, 7, new Intent(c, MoodReceiver.class),
            PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        long every = AlarmManager.INTERVAL_HOUR * 2;
        am.setInexactRepeating(AlarmManager.RTC, System.currentTimeMillis() + SAD_AFTER, every, pi);
    }}
}}
''')
open(f'{jdir}/MoodReceiver.java','w').write(f'''package {pkg};

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class MoodReceiver extends BroadcastReceiver {{
    @Override
    public void onReceive(Context c, Intent i) {{
        if (Intent.ACTION_BOOT_COMPLETED.equals(i.getAction())) {{
            long last = Mood.sp(c).getLong("last_open", 0);
            if (last > 0) Mood.schedule(c);
        }}
        Mood.check(c);
    }}
}}
''')

# ---------- v2.6: two more widgets ----------
open(f'{jdir}/FocusWidget.java','w').write(f"""package {pkg};

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;
import org.json.JSONObject;

public class FocusWidget extends AppWidgetProvider {{
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {{
        for (int id : ids) m.updateAppWidget(id, build(c));
    }}

    static RemoteViews build(Context c) {{
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_focus);
        int dur = 25, streak = 0; boolean en = false;
        android.content.SharedPreferences sp = c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE);
        try {{
            String js = sp.getString("json", "");
            if (js.length() > 0) {{
                JSONObject o = new JSONObject(js);
                dur = Math.max(5, o.optInt("dur", 25));
                streak = o.optInt("streak", 0);
                en = "en".equals(o.optString("lang", "tr"));
            }}
        }} catch (Exception e) {{ }}
        boolean happy = sp.getBoolean("happy", true);
        android.graphics.Bitmap lk = happy ? PabbloWidgetProvider.look(c) : null;
        if (lk != null) v.setImageViewBitmap(R.id.f_face, lk);
        else v.setImageViewResource(R.id.f_face, happy ? R.drawable.pabblo_face : R.drawable.pabblo_face_sad);
        v.setTextViewText(R.id.f_streak, "\\uD83D\\uDD25 " + streak);
        String d = PabbloWidgetProvider.fmt(dur, en);
        v.setTextViewText(R.id.f_btn, (en ? "\\u25B6 Focus \\u00B7 " : "\\u25B6 Odaklan \\u00B7 ") + d);
        Intent i = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
        if (i != null) {{
            i.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            i.putExtra("pabblo_start", dur);
            PendingIntent p = PendingIntent.getActivity(c, 11, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            v.setOnClickPendingIntent(R.id.f_root, p);
        }}
        return v;
    }}

    static void refresh(Context c) {{
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, FocusWidget.class));
        for (int id : ids) m.updateAppWidget(id, build(c));
    }}
}}
""")
open(f'{jdir}/ExamWidget.java','w').write(f"""package {pkg};

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;
import org.json.JSONObject;

public class ExamWidget extends AppWidgetProvider {{
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {{
        for (int id : ids) m.updateAppWidget(id, build(c));
    }}

    static RemoteViews build(Context c) {{
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_exam);
        String name = "", date = ""; int min = 0; boolean en = false;
        try {{
            String js = c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).getString("json", "");
            if (js.length() > 0) {{
                JSONObject o = new JSONObject(js);
                name = o.optString("exName", ""); date = o.optString("exDate", "");
                min = o.optInt("min", 0);
                en = "en".equals(o.optString("lang", "tr"));
                String today = new SimpleDateFormat("yyyy-M-d", Locale.US).format(new Date());
                if (!today.equals(o.optString("day", today))) min = 0;
            }}
        }} catch (Exception e) {{ }}
        long days = -1;
        try {{
            if (date.length() == 10) {{
                Date ex = new SimpleDateFormat("yyyy-MM-dd", Locale.US).parse(date);
                Calendar t = Calendar.getInstance();
                t.set(Calendar.HOUR_OF_DAY, 0); t.set(Calendar.MINUTE, 0); t.set(Calendar.SECOND, 0); t.set(Calendar.MILLISECOND, 0);
                days = Math.round((ex.getTime() - t.getTimeInMillis()) / 86400000.0);
            }}
        }} catch (Exception e) {{ }}
        if (days < 0) {{
            v.setTextViewText(R.id.e_name, en ? "Exam countdown" : "Sınav sayacı");
            v.setTextViewText(R.id.e_days, "+");
            v.setTextViewText(R.id.e_lbl, en ? "Tap to add your exam" : "Sınavını eklemek için dokun");
        }} else if (days == 0) {{
            v.setTextViewText(R.id.e_name, name);
            v.setTextViewText(R.id.e_days, "\\uD83C\\uDF40");
            v.setTextViewText(R.id.e_lbl, en ? "Today! Good luck" : "Bugün! Bol şans");
        }} else {{
            v.setTextViewText(R.id.e_name, name);
            v.setTextViewText(R.id.e_days, String.valueOf(days));
            v.setTextViewText(R.id.e_lbl, en ? (days == 1 ? "day left" : "days left") : "gün kaldı");
        }}
        v.setTextViewText(R.id.e_today, (en ? "Today " : "Bugün ") + PabbloWidgetProvider.fmt(min, en));
        Intent i = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
        if (i != null) {{
            PendingIntent p = PendingIntent.getActivity(c, 12, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            v.setOnClickPendingIntent(R.id.e_root, p);
        }}
        return v;
    }}

    static void refresh(Context c) {{
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, ExamWidget.class));
        for (int id : ids) m.updateAppWidget(id, build(c));
    }}
}}
""")
open(f'{res}/drawable/widget_bg2.xml','w').write("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:startColor="#B9C4FF" android:endColor="#FFD3E6" android:angle="315"/>
    <corners android:radius="24dp"/>
</shape>
""")
open(f'{res}/drawable/widget_btn.xml','w').write("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#2B2F73"/>
    <corners android:radius="999dp"/>
</shape>
""")
open(f'{res}/drawable/widget_exam_bg.xml','w').write("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:startColor="#5B6CFF" android:endColor="#9B6CFF" android:angle="315"/>
    <corners android:radius="24dp"/>
</shape>
""")
open(f'{res}/layout/widget_focus.xml','w').write("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/f_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="10dp"
    android:background="@drawable/widget_bg2">
    <FrameLayout
        android:layout_width="wrap_content"
        android:layout_height="wrap_content">
        <ImageView
            android:id="@+id/f_face"
            android:layout_width="64dp"
            android:layout_height="64dp"
            android:src="@drawable/pabblo_face"
            android:contentDescription="Pabblo"/>
        <TextView
            android:id="@+id/f_streak"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_gravity="top|end"
            android:layout_marginStart="44dp"
            android:textColor="#2B2F73"
            android:textSize="12sp"
            android:textStyle="bold"/>
    </FrameLayout>
    <TextView
        android:id="@+id/f_btn"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="6dp"
        android:background="@drawable/widget_btn"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingTop="7dp"
        android:paddingBottom="7dp"
        android:textColor="#FFFFFF"
        android:textSize="13sp"
        android:textStyle="bold"
        android:maxLines="1"
        android:text="Odaklan"/>
</LinearLayout>
""")
open(f'{res}/layout/widget_exam.xml','w').write("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/e_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="10dp"
    android:background="@drawable/widget_exam_bg">
    <TextView
        android:id="@+id/e_name"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textColor="#E8EAFF"
        android:textSize="13sp"
        android:textStyle="bold"
        android:maxLines="1"
        android:ellipsize="end"
        android:text="Sınav"/>
    <TextView
        android:id="@+id/e_days"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textColor="#FFFFFF"
        android:textSize="40sp"
        android:textStyle="bold"
        android:maxLines="1"
        android:text="0"/>
    <TextView
        android:id="@+id/e_lbl"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textColor="#FFFFFF"
        android:textSize="12sp"
        android:maxLines="1"
        android:ellipsize="end"
        android:text="gün kaldı"/>
    <TextView
        android:id="@+id/e_today"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:textColor="#D6DAFF"
        android:textSize="11sp"
        android:maxLines="1"/>
</LinearLayout>
""")
for nm,lay in (('focus','widget_focus'),('exam','widget_exam')):
    open(f'{res}/xml/pabblo_{nm}_info.xml','w').write(f"""<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="110dp"
    android:minHeight="110dp"
    android:minResizeWidth="80dp"
    android:minResizeHeight="80dp"
    android:targetCellWidth="2"
    android:targetCellHeight="2"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/{lay}"
    android:previewLayout="@layout/{lay}"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen"/>
""")

mp=f'{base}/AndroidManifest.xml'
m=open(mp).read()
if 'xmlns:tools' not in m:
    m=m.replace('<manifest ','<manifest xmlns:tools="http://schemas.android.com/tools" ',1)
for perm in ('SCHEDULE_EXACT_ALARM','USE_EXACT_ALARM'):
    tag=f'    <uses-permission android:name="android.permission.{perm}" tools:node="remove"/>\n'
    if perm not in m:
        m=m.replace('</manifest>',tag+'</manifest>',1)
if 'HappyIcon' not in m:
    # LAUNCHER girişini MainActivity'den alıp iki takma ada (mutlu / üzgün ikon) taşı
    m2=re.sub(r'\s*<intent-filter>\s*<action android:name="android.intent.action.MAIN"\s*/>\s*<category android:name="android.intent.category.LAUNCHER"\s*/>\s*</intent-filter>','',m,count=1)
    assert m2!=m,'launcher intent-filter bulunamadı'
    m=m2
    def alias(name,icon,on):
        return f'''
        <activity-alias android:name=".{name}" android:targetActivity=".MainActivity" android:exported="true"
            android:enabled="{'true' if on else 'false'}" android:icon="@mipmap/{icon}" android:roundIcon="@mipmap/{icon}_round" android:label="@string/app_name">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity-alias>
'''
    rcv2=alias('HappyIcon','ic_launcher',True)+alias('SadIcon','ic_sad',False)+'''
        <receiver android:name=".MoodReceiver" android:exported="false">
            <intent-filter>
                <action android:name="android.intent.action.BOOT_COMPLETED"/>
            </intent-filter>
        </receiver>
'''
    m=m.replace('</application>',rcv2+'    </application>',1)
    if 'RECEIVE_BOOT_COMPLETED' not in m:
        m=m.replace('</manifest>','    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>\n</manifest>',1)
if 'PabbloWidgetProvider' not in m:
    rcv='''
        <receiver android:name=".PabbloWidgetProvider" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE"/>
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/pabblo_widget_info"/>
        </receiver>
'''
    assert '</application>' in m
    m=m.replace('</application>',rcv+'    </application>',1)
for cls,info in (('FocusWidget','pabblo_focus_info'),('ExamWidget','pabblo_exam_info')):
    if cls not in m:
        m=m.replace('</application>',f'''
        <receiver android:name=".{cls}" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE"/>
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/{info}"/>
        </receiver>
    </application>''',1)
if 'gms.ads.APPLICATION_ID' not in m:
    m=m.replace('</application>',f'        <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="{ADS_APP}"/>\n    </application>',1)
open(mp,'w').write(m)
gp='android/app/build.gradle'
if os.path.exists(gp):
    gg=open(gp).read()
    dep='    implementation "com.google.android.play:app-update:2.1.0"\n    implementation "com.google.android.gms:play-services-ads:25.6.0"\n    implementation "com.google.android.ump:user-messaging-platform:4.0.0"\n'
    if 'com.google.android.play:app-update' not in gg and "project(':capacitor-android')" in gg:
        gg=gg.replace("    implementation project(':capacitor-android')",dep+"    implementation project(':capacitor-android')",1)
        open(gp,'w').write(gg)
print('widget ok')
