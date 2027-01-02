package com.wardborderprobe;
import android.app.Activity;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import android.print.*;
import android.webkit.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

public class ProbeActivity extends Activity {
 WebView web; String[] cases; int index=0; boolean loading=false; File out; StringBuilder results=new StringBuilder();
 @Override public void onCreate(Bundle state) {
  super.onCreate(state);
  out=new File(getFilesDir(),"pdf");out.mkdirs();
  web=new WebView(this);web.getSettings().setJavaScriptEnabled(false);
  web.getSettings().setUseWideViewPort(true);web.getSettings().setLoadWithOverviewMode(true);
  setContentView(web);
  try { cases=getAssets().list(""); Arrays.sort(cases); cases=Arrays.stream(cases).filter(x->x.endsWith(".html")).toArray(String[]::new); }
  catch(Exception e){finish();return;}
  web.setWebViewClient(new WebViewClient() {
   @Override public void onPageFinished(WebView view,String url) {
    if(loading){loading=false;view.postDelayed(()->printCurrent(),500);}
   }
  });
  web.post(()->next());
 }
 void next() {
  if(index>=cases.length) {
   try {write(new File(getFilesDir(),"results.txt"),results.toString());write(new File(getFilesDir(),"done"),"done "+index);}
   catch(Exception ignored){} return;
  }
  try(InputStream in=getAssets().open(cases[index])) {
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] buf=new byte[8192];int n;
   while((n=in.read(buf))!=-1)bytes.write(buf,0,n);
   loading=true;web.loadDataWithBaseURL("file:///android_asset/",bytes.toString("UTF-8"),"text/html","UTF-8",null);
  } catch(Exception e){results.append(cases[index]).append(" load ").append(e).append("\n");index++;next();}
 }
 static void write(File file,String text)throws IOException {try(FileOutputStream o=new FileOutputStream(file)){o.write(text.getBytes(StandardCharsets.UTF_8));}}
 void finishCase(String status) {
  results.append(cases[index]).append(" ").append(status).append("\n");index++;web.postDelayed(()->next(),100);
 }
 void printCurrent() {
  final String name=cases[index];final boolean half=name.contains("-half-"),letter=name.contains("-Letter-");
  PrintAttributes.MediaSize media=letter?PrintAttributes.MediaSize.NA_LETTER:PrintAttributes.MediaSize.ISO_A4;
  if(half)media=media.asLandscape();
  PrintAttributes attrs=new PrintAttributes.Builder().setMediaSize(media)
   .setResolution(new PrintAttributes.Resolution("pdf","PDF",600,600))
   .setMinMargins(PrintAttributes.Margins.NO_MARGINS)
   .setColorMode(PrintAttributes.COLOR_MODE_COLOR).build();
  PrintDocumentAdapter adapter=web.createPrintDocumentAdapter("Ward border");
  try{
   adapter.onStart();
   adapter.onLayout(null,attrs,null,new PrintDocumentAdapter.LayoutResultCallback(){
    @Override public void onLayoutFinished(PrintDocumentInfo info,boolean changed) {
     try {
      File file=new File(out,name.replace(".html",".pdf"));
      ParcelFileDescriptor fd=ParcelFileDescriptor.open(file,ParcelFileDescriptor.MODE_CREATE|ParcelFileDescriptor.MODE_TRUNCATE|ParcelFileDescriptor.MODE_READ_WRITE);
      adapter.onWrite(new PageRange[]{PageRange.ALL_PAGES},fd,null,new PrintDocumentAdapter.WriteResultCallback(){
       @Override public void onWriteFinished(PageRange[] pages){try{fd.close();}catch(Exception ignored){}adapter.onFinish();finishCase("ok");}
       @Override public void onWriteFailed(CharSequence error){try{fd.close();}catch(Exception ignored){}adapter.onFinish();finishCase("write failed "+error);}
       @Override public void onWriteCancelled(){try{fd.close();}catch(Exception ignored){}adapter.onFinish();finishCase("write cancelled");}
      });
     }catch(Exception e){adapter.onFinish();finishCase("write exception "+e);}
    }
    @Override public void onLayoutFailed(CharSequence error){adapter.onFinish();finishCase("layout failed "+error);}
    @Override public void onLayoutCancelled(){adapter.onFinish();finishCase("layout cancelled");}
   },null);
  }catch(Exception e){adapter.onFinish();finishCase("layout exception "+e);}
 }
}
