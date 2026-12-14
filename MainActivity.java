package com.fastrac.mousepro;

import android.app.Activity;
import android.app.ActivityManager;
import android.os.Bundle;
import android.os.Build;
import android.content.Intent;
import android.content.IntentFilter;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebSettings;

/** Local-only WebView. No INTERNET, overlay, root, or accessibility permission. */
public class MainActivity extends Activity {
    @Override public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(1);
        getWindow().setStatusBarColor(0xff10141d);
        getWindow().setNavigationBarColor(0xff10141d);
        WebView w = new WebView(this);
        w.setBackgroundColor(0xff10141d);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        w.setWebChromeClient(new WebChromeClient());
        w.addJavascriptInterface(this, "FastracAndroid");
        setContentView(w);
        w.loadUrl("file:///android_asset/index.html");
    }
    @JavascriptInterface public String deviceModel() { return Build.MODEL; }
    @JavascriptInterface public String androidVersion() { return Build.VERSION.RELEASE; }
    @JavascriptInterface public int batteryPercent() {
        Intent i = registerReceiver(null, new IntentFilter("android.intent.action.BATTERY_CHANGED"));
        if (i == null) return -1;
        int level = i.getIntExtra("level", -1), scale = i.getIntExtra("scale", 100);
        return scale > 0 ? level * 100 / scale : -1;
    }
    @JavascriptInterface public float refreshRate() { return getWindowManager().getDefaultDisplay().getRefreshRate(); }
    private ActivityManager.MemoryInfo memory() {
        ActivityManager m = (ActivityManager)getSystemService("activity");
        ActivityManager.MemoryInfo info = new ActivityManager.MemoryInfo();
        m.getMemoryInfo(info); return info;
    }
    @JavascriptInterface public int availableMemoryMb() { return (int)(memory().availMem / 1048576L); }
    @JavascriptInterface public int totalMemoryMb() { return (int)(memory().totalMem / 1048576L); }
    @JavascriptInterface public boolean launch(String pkg) {
        try { Intent i = getPackageManager().getLaunchIntentForPackage(pkg); if (i == null) return false; startActivity(i); return true; } catch (RuntimeException e) { return false; }
    }
    @JavascriptInterface public boolean openSettings(String action) {
        if (!"android.settings.SETTINGS".equals(action) && !"android.settings.BLUETOOTH_SETTINGS".equals(action) && !"android.settings.DISPLAY_SETTINGS".equals(action)) return false;
        try { startActivity(new Intent(action)); return true; } catch (RuntimeException e) { return false; }
    }
    @JavascriptInterface public boolean shareProfile(String json) {
        try { Intent i = new Intent("android.intent.action.SEND"); i.setType("text/plain"); i.putExtra("android.intent.extra.TEXT", json); startActivity(Intent.createChooser(i, "Ekspor profil Fastrac")); return true; } catch (RuntimeException e) { return false; }
    }
}
