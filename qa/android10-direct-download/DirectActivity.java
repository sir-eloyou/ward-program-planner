package com.wardqa.directdownload;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.util.Log;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.InputStream;
import java.security.MessageDigest;
import java.util.Locale;

// Test-only direct-download source, analogous to a browser: Android's own
// HTTPS DownloadManager obtains the public file; Package Installer remains in
// charge of permission, signature verification and actual install confirmation.
public class DirectActivity extends Activity {
 private static final String URL="https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.13-rn-preview.1/Ward-Planner-React-Native.apk";
 private static final String SHA="f73d9a04e7271e3c0d45190fcd57ef775dea1a7be9eb6037193b6766dfb70909";
 private static final long SIZE=67097015L;
 private Uri verified;
 private TextView state;
 private Button open;
 private static String hex(byte[] a){StringBuilder s=new StringBuilder();for(byte b:a)s.append(String.format(Locale.US,"%02x",b&255));return s.toString();}
 @Override public void onCreate(Bundle b){
  super.onCreate(b);LinearLayout frame=new LinearLayout(this);frame.setOrientation(LinearLayout.VERTICAL);frame.setPadding(20,30,20,20);state=new TextView(this);state.setTextSize(20);state.setText("Downloading official Ward Planner APK");frame.addView(state);
  open=new Button(this);open.setText("Open verified official APK");open.setEnabled(false);frame.addView(open);setContentView(frame);
  open.setOnClickListener(new android.view.View.OnClickListener(){public void onClick(android.view.View v){if(verified!=null){Intent i=new Intent(Intent.ACTION_VIEW);i.setDataAndType(verified,"application/vnd.android.package-archive");i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivity(i);}}});
  new Thread(new Runnable(){public void run(){download();}},"official-direct-download").start();
 }
 private void download(){
  try {
   DownloadManager dm=(DownloadManager)getSystemService(DOWNLOAD_SERVICE);
   DownloadManager.Request req=new DownloadManager.Request(Uri.parse(URL));
   req.setTitle("Official Ward Planner APK");req.setMimeType("application/vnd.android.package-archive");
   req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS,"Ward-Planner-v0.2.13.apk");
   req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
   long id=dm.enqueue(req);
   long deadline=System.currentTimeMillis()+180000;
   while(System.currentTimeMillis()<deadline){
    try(Cursor c=dm.query(new DownloadManager.Query().setFilterById(id))){
     if(c.moveToFirst()){
      int status=c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS));
      if(status==DownloadManager.STATUS_FAILED)throw new IllegalStateException("DownloadManager status failed reason="+c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_REASON)));
      if(status==DownloadManager.STATUS_SUCCESSFUL){
       Uri uri=dm.getUriForDownloadedFile(id);if(uri==null)throw new IllegalStateException("DownloadManager URI absent");
       MessageDigest digest=MessageDigest.getInstance("SHA-256");long bytes=0;
       try(InputStream in=getContentResolver().openInputStream(uri)){
        if(in==null)throw new IllegalStateException("Download content unavailable");
        byte[] buffer=new byte[65536];int n;while((n=in.read(buffer))!=-1)if(n>0){bytes+=n;digest.update(buffer,0,n);}
       }
       String observed=hex(digest.digest());if(bytes!=SIZE||!SHA.equals(observed))throw new SecurityException("Downloaded public bytes failed exact digest");
       Log.i("WardDirectQA","PASS official HTTPS DownloadManager bytes="+bytes+" sha256="+observed);
       runOnUiThread(new Runnable(){public void run(){verified=uri;state.setText("Verified official APK");open.setEnabled(true);}});return;
      }
     }
    }
    Thread.sleep(500);
   }
   throw new IllegalStateException("Download not completed");
  } catch(Exception e){Log.e("WardDirectQA","FAIL "+e.getClass().getSimpleName()+": "+e.getMessage());runOnUiThread(new Runnable(){public void run(){state.setText("Official APK download failed");}});}
 }
}
