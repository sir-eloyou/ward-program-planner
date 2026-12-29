package com.wardqa.signingprobe;

import android.app.Activity;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.security.MessageDigest;
import java.util.Locale;

// Disposable standalone platform probe, no Ward Planner code or data access.
// Copies an exact public APK into its own private app cache and only inspects it.
public class ProbeActivity extends Activity {
  private static final String TAG = "WardSigningProbe";
  private static final String PACKAGE = "com.angelocaringal.wardplanner.nativepreview";
  private static final String SIGNER = "fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c";
  private static final String TARGET_SHA = "f73d9a04e7271e3c0d45190fcd57ef775dea1a7be9eb6037193b6766dfb70909";
  private static final long TARGET_SIZE = 67097015L;
  private static String hex(byte[] a) {
    StringBuilder s=new StringBuilder();for(byte b:a)s.append(String.format(Locale.US,"%02x",b&255));return s.toString();
  }
  private static String sha(byte[] data) throws Exception {
    return hex(MessageDigest.getInstance("SHA-256").digest(data));
  }
  private static String fileSha(File file) throws Exception {
    MessageDigest digest=MessageDigest.getInstance("SHA-256");
    try(InputStream in=new FileInputStream(file)){
      byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)if(n>0)digest.update(b,0,n);
    }
    return hex(digest.digest());
  }
  @SuppressWarnings("deprecation")
  private static boolean inspect(String label,PackageInfo p,int code,String version) throws Exception {
    if(p==null){Log.i(TAG,label+" result=null expectedIdentity=false currentSignerCount=0 currentSha256=NONE");return false;}
    Signature[] current=Build.VERSION.SDK_INT>=28&&p.signingInfo!=null?p.signingInfo.getApkContentsSigners():null;
    int count=current==null?0:current.length;
    StringBuilder digests=new StringBuilder();if(current!=null)for(Signature s:current){if(digests.length()>0)digests.append(',');digests.append(sha(s.toByteArray()));}
    boolean identity=PACKAGE.equals(p.packageName)&&p.getLongVersionCode()==code&&version.equals(p.versionName);
    boolean signer=count==1&&SIGNER.equals(digests.toString());
    int legacy=p.signatures==null?0:p.signatures.length;
    Log.i(TAG,label+" package="+p.packageName+" code="+p.getLongVersionCode()+" version="+p.versionName+
      " expectedIdentity="+identity+" signingInfoPresent="+(p.signingInfo!=null)+" currentSignerCount="+count+
      " currentSha256="+(count==0?"NONE":digests.toString())+" legacySignerCount="+legacy+" strictMatch="+(identity&&signer));
    return identity&&signer;
  }
  private void runProbe(TextView text) {
    try {
      File target=new File(getCacheDir(),"ward-public-v0213.apk");
      try(InputStream in=getAssets().open("ward-public-v0213.apk");FileOutputStream out=new FileOutputStream(target)){
        byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)if(n>0)out.write(b,0,n);out.getFD().sync();
      }
      if(target.length()!=TARGET_SIZE||!TARGET_SHA.equals(fileSha(target)))throw new IllegalStateException("Exact private cache APK bytes mismatch");
      Log.i(TAG,"API="+Build.VERSION.SDK_INT+" verifiedCacheBytes="+target.length()+" verifiedCacheSHA="+TARGET_SHA);
      int modern=PackageManager.GET_SIGNING_CERTIFICATES;
      int combined=PackageManager.GET_SIGNATURES|PackageManager.GET_SIGNING_CERTIFICATES;
      PackageManager pm=getPackageManager();
      boolean old=inspect("installed_old_modern",pm.getPackageInfo(PACKAGE,modern),15,"0.2.12");
      boolean oldBoth=inspect("installed_old_both",pm.getPackageInfo(PACKAGE,combined),15,"0.2.12");
      boolean only=inspect("archive_modern_only",pm.getPackageArchiveInfo(target.getAbsolutePath(),modern),16,"0.2.13");
      boolean both=inspect("archive_both_flags",pm.getPackageArchiveInfo(target.getAbsolutePath(),combined),16,"0.2.13");
      Log.i(TAG,"SUMMARY api="+Build.VERSION.SDK_INT+" installedOldStrict="+old+" installedOldBothStrict="+oldBoth+" modernOnlyStrict="+only+" bothFlagsStrict="+both);
      if(!old||!oldBoth||!both)throw new IllegalStateException("Strict expected current signer/identity missing");
      Log.i(TAG,"RESULT PASS");
      runOnUiThread(new Runnable(){public void run(){text.setText("Platform certificate probe passed");}});
    } catch(Exception e) {
      Log.e(TAG,"RESULT FAIL "+e.getClass().getSimpleName()+": "+e.getMessage());
      runOnUiThread(new Runnable(){public void run(){text.setText("Platform certificate probe failed");}});
    }
  }
  @Override public void onCreate(Bundle state){
    super.onCreate(state);TextView text=new TextView(this);text.setText("Running platform certificate probe");setContentView(text);
    new Thread(new Runnable(){public void run(){runProbe(text);}},"ward-signature-probe").start();
  }
}
