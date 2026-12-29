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
import java.io.RandomAccessFile;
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
  private File copyAsset(String name) throws Exception {
    File file=new File(getCacheDir(),name);
    try(InputStream in=getAssets().open(name);FileOutputStream out=new FileOutputStream(file)){
      byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)if(n>0)out.write(b,0,n);out.getFD().sync();
    }return file;
  }
  private File copyFile(File source,String name) throws Exception {
    File file=new File(getCacheDir(),name);
    try(InputStream in=new FileInputStream(source);FileOutputStream out=new FileOutputStream(file)){
      byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)if(n>0)out.write(b,0,n);out.getFD().sync();
    }return file;
  }
  private void mutate(File file) throws Exception {
    try(RandomAccessFile rw=new RandomAccessFile(file,"rw")){long offset=4096;rw.seek(offset);int b=rw.read();if(b<0)throw new IllegalStateException("Mutation position outside APK");rw.seek(offset);rw.write(b^1);rw.getFD().sync();}
  }
  // Standalone reproduction of the production verification policy, never an
  // installer or acceptance fallback. Deliberately pass each negative's own
  // digest only where exercising a later identity/signer gate (a hypothetical
  // malformed manifest), not to trust any unverified APK.
  @SuppressWarnings("deprecation")
  private String strictReason(File file,long size,String expectedSha,int combined) throws Exception {
    if(!getCacheDir().getCanonicalFile().equals(file.getParentFile().getCanonicalFile())||!file.isFile()||file.length()!=size)return "LOCATION_OR_LENGTH";
    if(!expectedSha.equals(fileSha(file)))return "SHA_MISMATCH";
    PackageInfo p=getPackageManager().getPackageArchiveInfo(file.getAbsolutePath(),combined);
    if(p==null)return "ARCHIVE_NULL";
    if(!PACKAGE.equals(p.packageName))return "PACKAGE_MISMATCH";
    if(p.getLongVersionCode()!=16L||!"0.2.13".equals(p.versionName))return "VERSION_MISMATCH";
    Signature[] certs=p.signingInfo==null?null:p.signingInfo.getApkContentsSigners();
    if(certs==null||certs.length!=1||!SIGNER.equals(sha(certs[0].toByteArray())))return "SIGNER_MISMATCH";
    return "VALID";
  }
  private void reject(String name,String actual,String expected) {
    if("VALID".equals(actual)||!(actual.equals(expected)||("ARCHIVE_OR_SIGNER".equals(expected)&&("ARCHIVE_NULL".equals(actual)||"SIGNER_MISMATCH".equals(actual)))))throw new IllegalStateException(name+" expected "+expected+" observed "+actual);
    Log.i(TAG,"NEGATIVE "+name+" rejected="+actual);
  }
  private void negatives(File target,int combined) throws Exception {
    if(!"VALID".equals(strictReason(target,TARGET_SIZE,TARGET_SHA,combined)))throw new IllegalStateException("Positive strict validation failed");
    File corrupted=copyFile(target,"corrupted.apk");mutate(corrupted);
    reject("corrupted_signed_apk",strictReason(corrupted,TARGET_SIZE,TARGET_SHA,combined),"SHA_MISMATCH");
    // Independent real Android package probe confirms the mutated signed APK
    // cannot produce the exact verified current signer and target identity.
    boolean corruptArchive=inspect("corrupt_combined_archive",getPackageManager().getPackageArchiveInfo(corrupted.getAbsolutePath(),combined),16,"0.2.13");
    if(corruptArchive)throw new IllegalStateException("Corrupt APK unexpectedly produced strict archive match");
    Log.i(TAG,"NEGATIVE corrupted_archive_parse_or_signer rejected");
    File wrongPackage=copyAsset("wrong-package-signed.apk");
    reject("wrong_package",strictReason(wrongPackage,wrongPackage.length(),fileSha(wrongPackage),combined),"PACKAGE_MISMATCH");
    File unsigned=copyAsset("wrong-unsigned.apk");
    reject("unsigned_exact_identity",strictReason(unsigned,unsigned.length(),fileSha(unsigned),combined),"ARCHIVE_OR_SIGNER");
    File wrongSigner=copyAsset("wrong-signer.apk");
    reject("wrong_signer_exact_identity",strictReason(wrongSigner,wrongSigner.length(),fileSha(wrongSigner),combined),"SIGNER_MISMATCH");
    File old=copyAsset("ward-public-v0212.apk");
    String oldSha="86a6fbbe1f80184643acf955b83cae311b0b42b516abe87fb198d679dac306d7";
    if(!oldSha.equals(fileSha(old)))throw new IllegalStateException("Old fixture not exact public APK");
    reject("wrong_version_exact_old",strictReason(old,old.length(),oldSha,combined),"VERSION_MISMATCH");
    reject("wrong_length",strictReason(target,TARGET_SIZE+1,TARGET_SHA,combined),"LOCATION_OR_LENGTH");
    reject("wrong_pinned_sha",strictReason(target,TARGET_SIZE,"0000000000000000000000000000000000000000000000000000000000000000",combined),"SHA_MISMATCH");
    File staged=copyFile(target,"staged-before-install.apk");
    if(!"VALID".equals(strictReason(staged,TARGET_SIZE,TARGET_SHA,combined)))throw new IllegalStateException("Pre-mutation staging not valid");
    mutate(staged);
    reject("mutated_staged_rehash_before_install",strictReason(staged,TARGET_SIZE,TARGET_SHA,combined),"SHA_MISMATCH");
    Log.i(TAG,"NEGATIVE SUMMARY all rejected; no installer requested; verified-current-cert only");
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
      negatives(target,combined);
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
