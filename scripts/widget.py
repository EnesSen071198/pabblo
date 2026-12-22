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

import android.content.Context;
import android.os.Bundle;
import android.os.PowerManager;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{
    @Override
    public void onCreate(Bundle savedInstanceState) {{
        registerPlugin(WidgetPlugin.class);
        super.onCreate(savedInstanceState);
    }}

    // Derin Odak: uygulama arka plana gecerken ekran kapali miydi? (kilit = seans bozulmaz)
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
        super.onPause();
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

    @PluginMethod
    public void pauseInfo(PluginCall call) {{
        android.content.SharedPreferences sp = getContext().getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE);
        com.getcapacitor.JSObject r = new com.getcapacitor.JSObject();
        r.put("screenOff", sp.getBoolean("pause_screen_off", false));
        r.put("at", sp.getLong("pause_at", 0));
        call.resolve(r);
    }}
}}
''')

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

    static String fmt(int min) {{
        if (min < 60) return min + " dk";
        int h = min / 60, r = min % 60;
        return r == 0 ? h + " sa" : h + " sa " + r + " dk";
    }}

    static RemoteViews build(Context c) {{
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_pabblo);
        int min = 0, goal = 120, streak = 0, marbles = 0;
        try {{
            String js = c.getSharedPreferences("pabblo_widget", Context.MODE_PRIVATE).getString("json", "");
            if (js.length() > 0) {{
                JSONObject o = new JSONObject(js);
                min = o.optInt("min", 0);
                goal = Math.max(1, o.optInt("goal", 120));
                streak = o.optInt("streak", 0);
                marbles = o.optInt("marbles", 0);
                String today = new SimpleDateFormat("yyyy-M-d", Locale.US).format(new Date());
                if (!today.equals(o.optString("day", today))) min = 0;
            }}
        }} catch (Exception e) {{ }}
        v.setTextViewText(R.id.w_streak, "\\uD83D\\uDD25 " + streak + " gün seri");
        v.setTextViewText(R.id.w_goal, "Bugün " + fmt(min) + " / " + fmt(goal));
        v.setProgressBar(R.id.w_bar, 100, Math.min(100, min * 100 / goal), false);
        String msg = min >= goal ? "Hedef tamam, harikasın!" : (min == 0 ? "Pabblo seni bekliyor" : "Devam et, az kaldı");
        v.setTextViewText(R.id.w_msg, msg + "  \\u00B7  " + marbles + " bilye");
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
    }}
}}
''')

open(f'{res}/drawable/widget_bg.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FFF3EA"/>
    <corners android:radius="24dp"/>
</shape>
''')
open(f'{res}/layout/widget_pabblo.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/w_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:padding="12dp"
    android:background="@drawable/widget_bg">
    <ImageView
        android:layout_width="64dp"
        android:layout_height="64dp"
        android:src="@drawable/pabblo_face"
        android:contentDescription="Pabblo"/>
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:layout_marginStart="12dp"
        android:orientation="vertical">
        <TextView
            android:id="@+id/w_streak"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textColor="#2B2A6B"
            android:textSize="16sp"
            android:textStyle="bold"
            android:maxLines="1"/>
        <TextView
            android:id="@+id/w_goal"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:textColor="#2B2A6B"
            android:textSize="13sp"
            android:maxLines="1"/>
        <ProgressBar
            android:id="@+id/w_bar"
            style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="match_parent"
            android:layout_height="8dp"
            android:layout_marginTop="6dp"
            android:max="100"
            android:progress="0"
            android:progressTint="#12C25A"
            android:progressBackgroundTint="#E3DCF5"/>
        <TextView
            android:id="@+id/w_msg"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:textColor="#5B63D6"
            android:textSize="12sp"
            android:maxLines="1"/>
    </LinearLayout>
</LinearLayout>
''')
open(f'{res}/xml/pabblo_widget_info.xml','w').write('''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="250dp"
    android:minHeight="110dp"
    android:targetCellWidth="4"
    android:targetCellHeight="2"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/widget_pabblo"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen"/>
''')
mp=f'{base}/AndroidManifest.xml'
m=open(mp).read()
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
    open(mp,'w').write(m)
print('widget ok')
